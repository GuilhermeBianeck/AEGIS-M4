"""Phase 4 — Fully Offline FastAPI Application with Zero External Resources & Authenticated LAN Mode."""

from __future__ import annotations

import hashlib
import hmac
import html
import io
import json
import os
import re
import secrets
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Query, Request, Response, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from edge_runtime.calculators import (
    ACTUARIAL_LIFE_TABLE_KNOTS,
    CROP_DISEASE_IPM_DB,
    CROP_LIFECYCLE_DB,
    ISO_METRIC_FASTENERS,
    PORTUGAL_EU_CROP_CALENDAR,
    REFRIGERANT_PT_TABLES,
    SURVIVAL_MICROMORT_BENCHMARKS,
    build_default_tool_registry,
)
from edge_runtime.comms.local_comms import (
    EMERGENCY_MESH_TEMPLATES,
    FRS_GMRS_CHANNELS,
    MESHTASTIC_MODEM_PRESETS,
    MESHTASTIC_REGION_PROFILES,
    MURS_CHANNELS_US,
    PMR446_CHANNELS,
    check_frequency_compliance,
    check_portugal_frequency_compliance,
)
from edge_runtime.comms.deployment_and_lan import (
    build_deployment_and_lan_guide,
    detect_local_lan_ipv4s,
    export_personal_migration_bundle,
    import_personal_migration_bundle,
    render_offline_lan_login_html,
    run_live_diagnostic_doctor,
)
from edge_runtime.comms.usb_radio_bridge import LocalRadioHardwareBridge
from edge_runtime.diagnostics.fault_tree import FaultTreeEngine, build_seed_fault_trees
from edge_runtime.emergency_fallback.engine import EmergencyFallbackEngine
from edge_runtime.inference.hardware_profiler import detect_host_hardware, recommend_models_for_hardware
from edge_runtime.inference.memory_profiler import capture_memory_snapshot
from edge_runtime.inference.mlx_engine import MLXLocalEngine
from edge_runtime.inference.model_registry import MLXModelRegistry, OperatingProfile, read_battery_status
from edge_runtime.inference.orchestrator import AegisOrchestrator
from edge_runtime.inventory.manager import InventoryManager
from edge_runtime.inventory.ration_coupler import InventoryRationCoupler
from edge_runtime.localization.country_profiles import (
    explain_source_for_country,
    get_country_profile,
    get_emergency_broadcasts_for_country,
    list_country_profiles_summary,
)
from edge_runtime.maps.offline_maps import MBTilesReader, OfflineMapEngine, PMTilesReader
from edge_runtime.maps.street_router import OfflineStreetAndTerrainRouter
from edge_runtime.maps.topo_tiles import OfflineTopoTileEngine
from edge_runtime.provisioning import PackProvisioningManager, get_regional_experience_dossier
from edge_runtime.references import (
    FIELD_MANUAL_COMPENDIUM,
    PILLAR_METADATA,
    FormularyNavigator,
    build_catalog_status,
    get_field_manual,
    get_field_manual_with_literature,
    search_field_manuals,
)
from edge_runtime.retrieval.mega_encyclopedia import UnifiedEncyclopediaEngine
from edge_runtime.retrieval.zim_reader import KiwixZimLibrary
from edge_runtime.safety.substitution import SubstitutionVerifier
from edge_runtime.security.cyber_tools import (
    SUPPORTED_CYBER_OPS,
    calculate_ipv4_subnet,
    decrypt_offline_payload,
    encrypt_offline_payload,
    transform_data,
)
from edge_runtime.security.pack_verifier import verify_pack_directory
from edge_runtime.storage.db import AegisStorage
from edge_runtime.storage.household_memory import EncryptedHouseholdMemory
from edge_runtime.storage.user_manual_importer import OfflineOEMManualImporter
from edge_runtime.survival.community import (
    CommunityCheckInMember,
    CommunityCoordinator,
    InfrastructureDamageLog,
)
from edge_runtime.survival.coverage import load_coverage_matrix
from edge_runtime.survival.crisis_scheduler import CrisisStabilizationScheduler
from edge_runtime.survival.field_journal import FieldJournalAndLearningEngine
from edge_runtime.survival.foraging_key import ForagingDichotomousKeyEngine
from edge_runtime.survival.open_world_diy import OpenWorldDIYPlanner
from edge_runtime.survival.scenarios import ScenarioRegistry
from edge_runtime.ui.phone_companion import build_phone_companion_html, generate_qr_svg
from edge_runtime.updater import AegisAppUpdater
from schemas.diagnostics.models import MeasurementRecord
from schemas.geospatial.models import OfflineWaypoint
from schemas.safety.models import Jurisdiction, LanguageCode, SubstitutionCheckRequest, UserRole
from schemas.survival.models import InventoryItem
from scripts.fetch_offline_maps import MAP_REGIONS_CATALOG

ROOT = Path(__file__).resolve().parent.parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"
DEFAULT_SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
SEED_JSON = ROOT / "knowledge" / "source_registry" / "seed_sources.json"
SCENARIOS_YAML = ROOT / "knowledge" / "scenario_registry" / "scenarios.yaml"
COVERAGE_YAML = ROOT / "knowledge" / "corpus_manifest" / "coverage_matrix.yaml"
PUB_KEY_PATH = ROOT / "security" / "aegis_pack_verify_pub.pem"

LOCALHOST_CLIENTS = {"127.0.0.1", "::1", "localhost", "testclient"}

MAX_UPLOAD_PHOTO_BYTES = 25 * 1024 * 1024
MAX_UPLOAD_OPENFDA_BYTES = 35 * 1024 * 1024
MAX_UPLOAD_MANUAL_BYTES = 120 * 1024 * 1024
MAX_UPLOAD_MIGRATION_BYTES = 250 * 1024 * 1024
MAX_UPLOAD_PACK_BYTES = 512 * 1024 * 1024
MAX_IMAGE_PIXELS_SAFE = 40_000_000
SAFE_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP", "GIF", "BMP"}


def _resolve_effective_client_host(request: Request) -> tuple[str, bool]:
    """Return `(effective_host, is_localhost)`.

    SECURITY: `X-AEGIS-Simulated-Client` is ONLY honored when the ASGI peer is
    Starlette's in-memory `testclient`. Real TCP/LAN sockets can NEVER spoof it.
    """
    raw_host = request.client.host if request.client else "127.0.0.1"
    if raw_host == "testclient":
        sim = (request.headers.get("X-AEGIS-Simulated-Client") or "").strip()
        effective = sim or raw_host
    else:
        effective = raw_host
    return effective, (effective in LOCALHOST_CLIENTS)


def _is_cross_origin_csrf_attempt(request: Request) -> bool:
    """Block drive-by browser CSRF mutations against 127.0.0.1 / LAN host."""
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return False
    sec_fetch_site = (request.headers.get("sec-fetch-site") or "").strip().lower()
    if sec_fetch_site == "cross-site":
        return True
    origin = (request.headers.get("origin") or "").strip()
    if not origin:
        return False
    if origin.lower() == "null":
        return True
    parsed = urlparse(origin)
    origin_netloc = (parsed.netloc or "").strip().lower()
    req_host = (request.headers.get("host") or "").strip().lower()
    if not origin_netloc or (req_host and origin_netloc != req_host):
        return True
    return False


async def _read_upload_bounded(file: UploadFile, max_bytes: int, label: str = "upload") -> bytes:
    """Stream an UploadFile in 64 KB chunks and reject payloads exceeding `max_bytes` with HTTP 413."""
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await file.read(65536)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"{label} exceeds maximum safe upload size ({max_bytes // (1024 * 1024)} MB).",
            )
        chunks.append(chunk)
    return b"".join(chunks)


def _sanitize_map_archive_filename(raw_name: str, expected_ext: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9._\-]+", "_", Path(raw_name).stem).strip("._-") or "offline_map"
    return f"{stem[:72]}{expected_ext}"


def _validate_map_archive_magic(raw: bytes, ext: str) -> None:
    if ext == ".mbtiles" and not raw.startswith(b"SQLite format 3\x00"):
        raise HTTPException(status_code=400, detail="Invalid .mbtiles archive (missing SQLite3 magic header).")
    if ext == ".pmtiles" and not raw.startswith(b"PMTiles\x03"):
        raise HTTPException(status_code=400, detail="Invalid .pmtiles archive (missing PMTiles v3 magic header).")


class AskPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(..., min_length=1)
    profile: OperatingProfile = OperatingProfile.REFERENCE
    user_role: UserRole = UserRole.NON_CLINICIAN
    jurisdiction: Jurisdiction = Jurisdiction.PT
    language: LanguageCode = LanguageCode.EN
    available_tools: list[str] = Field(default_factory=list)
    domain_hint: str | None = None
    model_id: str | None = None
    max_tokens: int = Field(default=1024, ge=64, le=2048)
    austere_mode: bool = True


class RegionalSetupPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    country: Jurisdiction = Jurisdiction.PT
    language: LanguageCode = LanguageCode.PT_PT
    default_model_id: str = ""
    austere_mode: bool = True
    setup_completed: bool = True


class ElevationProfilePayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    coordinates: list[list[float]] = Field(..., min_length=2)
    samples: int = Field(default=72, ge=8, le=160)


class StartSessionPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tree_id: str
    available_tools: list[str] = Field(default_factory=list)


class NodeMeasurementPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: str
    numeric_value: float | None = None
    boolean_value: bool | None = None
    text_value: str | None = None
    unit: str | None = None
    instrument_used: str = "unspecified"


class CompleteNodePayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    measurements: list[NodeMeasurementPayload] = Field(default_factory=list)


class GPXImportPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    gpx_xml: str = Field(..., min_length=10)


class OpenWorldDIYPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(..., min_length=2)
    available_tools: list[str] = Field(default_factory=list)
    austere_no_help_mode: bool = True
    jurisdiction: Jurisdiction = Jurisdiction.PT
    language: LanguageCode = LanguageCode.PT_PT
    user_role: UserRole = UserRole.NON_CLINICIAN


class MemoryNotePayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(..., min_length=2, max_length=600)
    category: str = Field(default="general")


class DrugComparePayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    drug_ids: list[str] = Field(..., min_length=2, max_length=4)


class CyberTransformPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: str = Field(..., min_length=2)
    text: str = Field(default="")
    key: str = Field(default="")


class CyberEncryptPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    plaintext: str = Field(..., min_length=1, max_length=64000)
    passphrase: str = Field(..., min_length=8)


class CyberDecryptPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    serialized_envelope: str = Field(..., min_length=10)
    passphrase: str = Field(..., min_length=8)


class JournalNotePayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    note_id: str | None = None
    title: str = Field(..., min_length=1, max_length=160)
    body_markdown: str = Field(default="", max_length=24000)
    tags: list[str] = Field(default_factory=list)
    pinned: bool = False


class QuizSubmissionPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answers: dict[str, int] = Field(default_factory=dict)


class PackDownloadPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pack_ids: list[str] = Field(..., min_length=1)
    skip_installed: bool = True


class CustomCityMapPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(..., min_length=1, max_length=80)
    lat: float = Field(..., ge=-84.5, le=84.5)
    lon: float = Field(..., ge=-179.9, le=179.9)
    radius_km: float = Field(default=30.0, ge=5.0, le=250.0)
    max_zoom: int = Field(default=15, ge=10, le=15)
    country: str = Field(default="INTL", max_length=12)


class UpdaterLangPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    lang: str = Field(default="pt-PT", max_length=16)


class UpdaterDismissPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    target_fingerprint: str = Field(..., min_length=1, max_length=120)


class Crisis72hPlanPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    active_crises: list[str] = Field(default_factory=list)
    situation_text: str = Field(default="", max_length=2000)
    potable_water_liters: float = Field(default=9.0, ge=0.0, le=100000.0)
    household_people: int = Field(default=4, ge=1, le=100)
    freezer_temp_c: float | None = Field(default=None, ge=-40.0, le=50.0)
    ambient_temp_c: float = Field(default=9.0, ge=-40.0, le=55.0)
    laptop_battery_pct: float = Field(default=44.0, ge=1.0, le=100.0)
    household_salt_grams: float = Field(default=450.0, ge=0.0, le=100000.0)


class RationSchedulePayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    adults: int = Field(default=2, ge=0, le=50)
    children: int = Field(default=1, ge=0, le=50)
    elderly: int = Field(default=1, ge=0, le=50)
    pregnant_or_lactating: int = Field(default=0, ge=0, le=20)
    target_days: int = Field(default=14, ge=1, le=90)
    ration_mode: str = Field(default="austere_stretch", max_length=32)
    days_to_deduct: float = Field(default=1.0, ge=0.1, le=7.0)


class ForagingEvalPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    specimen_category: str = Field(default="plant", max_length=64)
    species_id: str | None = Field(default=None, max_length=64)
    answers: dict[str, bool] = Field(default_factory=dict)


class StreetRoutePayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    origin_lat: float = Field(..., ge=-85.0, le=85.0)
    origin_lon: float = Field(..., ge=-180.0, le=180.0)
    dest_lat: float = Field(..., ge=-85.0, le=85.0)
    dest_lon: float = Field(..., ge=-180.0, le=180.0)
    mode: str = Field(default="foot", max_length=16)
    blocked_zones: list[dict[str, Any]] = Field(default_factory=list)


class WellWatershedPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    well_lat: float = Field(..., ge=-85.0, le=85.0)
    well_lon: float = Field(..., ge=-180.0, le=180.0)
    latrine_lat: float | None = Field(default=None, ge=-85.0, le=85.0)
    latrine_lon: float | None = Field(default=None, ge=-180.0, le=180.0)


class UsbSitrepPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    callsign_or_house: str = Field(default="HOUSE-01", max_length=32)
    status_code: str = Field(default="OK", max_length=24)
    message: str = Field(..., min_length=1, max_length=200)
    usb_port: str | None = Field(default=None, max_length=80)


class SensorEvalPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sensor_type: str = Field(..., max_length=32)
    value: float = Field(..., ge=0.0, le=1000000.0)


def create_app(
    *,
    db_path: str | Path | None = None,
    allow_lan: bool = False,
    lan_token: str | None = None,
    lan_admin_token: str | None = None,
    disable_llm: bool = False,
    maps_store_path: Path | None = None,
    maps_dir_path: Path | None = None,
    uploads_dir: Path | None = None,
    community_store_path: Path | None = None,
    updater_repo_dir: Path | None = None,
    updater_github_api_url: str | None = "DEFAULT",
) -> FastAPI:
    """Create a self-contained offline FastAPI instance (binds 127.0.0.1 by default)."""
    if db_path is not None:
        resolved_db = Path(db_path)
    elif DEFAULT_SEED_DB.exists():
        import shutil as _shutil
        resolved_db = ROOT / "dist" / "tmp" / "aegis_runtime_working.db"
        resolved_db.parent.mkdir(parents=True, exist_ok=True)
        if not resolved_db.exists():
            _shutil.copy2(DEFAULT_SEED_DB, resolved_db)
    else:
        resolved_db = DEFAULT_SEED_DB
    if str(resolved_db) != ":memory:" and not resolved_db.exists():
        storage = AegisStorage(resolved_db)
        storage.load_seed_registry(SEED_JSON)
    else:
        storage = AegisStorage(resolved_db)
        if storage.conn.execute("SELECT COUNT(*) FROM source_documents").fetchone()[0] == 0:
            storage.load_seed_registry(SEED_JSON)

    ft_engine = FaultTreeEngine(storage)
    existing_tree_ids = {t.tree_id for t in ft_engine.list_trees()}
    is_signed_seed_file = str(resolved_db) != ":memory:" and resolved_db.resolve() == DEFAULT_SEED_DB.resolve()
    if not is_signed_seed_file:
        for t in build_seed_fault_trees():
            if t.tree_id not in existing_tree_ids:
                ft_engine.register_tree(t)
    elif not existing_tree_ids:
        for t in build_seed_fault_trees():
            ft_engine.register_tree(t)

    tool_registry = build_default_tool_registry()
    scenario_registry = ScenarioRegistry(SCENARIOS_YAML)
    cached_host_hw = detect_host_hardware(ROOT)
    mlx_registry = MLXModelRegistry(hardware_profile=cached_host_hw)
    mlx_engine = MLXLocalEngine(mlx_registry)
    orchestrator = AegisOrchestrator(
        storage=storage,
        scenario_registry=scenario_registry,
        tool_registry=tool_registry,
        mlx_engine=mlx_engine,
    )
    emergency_fallback = EmergencyFallbackEngine(
        resolved_db if str(resolved_db) != ":memory:" else None
    )
    inventory_mgr = InventoryManager(storage)
    ration_coupler = InventoryRationCoupler(inventory_mgr)
    crisis_scheduler = CrisisStabilizationScheduler()
    foraging_engine = ForagingDichotomousKeyEngine()
    map_engine = OfflineMapEngine(store_path=maps_store_path)
    effective_maps_dir = maps_dir_path or (ROOT / "dist" / "maps")
    mbtiles_reader = MBTilesReader(maps_dir=effective_maps_dir)
    pmtiles_reader = PMTilesReader(maps_dir=effective_maps_dir)
    pack_manager = PackProvisioningManager(root_dir=ROOT, maps_dir=effective_maps_dir)
    topo_tile_engine = OfflineTopoTileEngine(dem_db_path=effective_maps_dir / "aegis_dem_tiles.sqlite")
    street_router = OfflineStreetAndTerrainRouter(pmtiles_reader, topo_tile_engine)
    usb_radio_bridge = LocalRadioHardwareBridge(
        spool_path=(Path(db_path).parent / "usb_radio_spool.json") if (db_path is not None and str(db_path) != ":memory:") else (ROOT / "dist" / "tmp" / "usb_radio_spool.json")
    )
    world_vectors_gz = effective_maps_dir / "aegis_world_gis_10m.json.gz"
    zim_library = KiwixZimLibrary(zim_dir=ROOT / "dist" / "kiwix_zims")
    encyclopedia_engine = UnifiedEncyclopediaEngine(
        storage=storage,
        retriever=orchestrator.retriever,
        zim_library=zim_library,
        encyclopedia_db_path=ROOT / "dist" / "encyclopedia" / "aegis_mega_encyclopedia.db",
    )
    household_memory = EncryptedHouseholdMemory(storage)
    community_coord = CommunityCoordinator(store_path=community_store_path)
    diy_planner = OpenWorldDIYPlanner(storage)
    effective_uploads_dir = (
        Path(uploads_dir)
        if uploads_dir is not None
        else ((Path(db_path).parent / "user_uploads") if (db_path is not None and str(db_path) != ":memory:") else None)
    )
    manual_importer = OfflineOEMManualImporter(storage, uploads_dir=effective_uploads_dir)
    sub_verifier = SubstitutionVerifier()

    # Keep user-mutable Formulary OpenFDA imports & Field Journal isolated from signed DEFAULT_SEED_DB
    if db_path is not None:
        user_state_conn = storage.conn
    else:
        import sqlite3 as _sqlite3
        user_state_file = ROOT / "dist" / "tmp" / "aegis_user_state.db"
        user_state_file.parent.mkdir(parents=True, exist_ok=True)
        user_state_conn = _sqlite3.connect(str(user_state_file), check_same_thread=False)
        user_state_conn.row_factory = _sqlite3.Row

    formulary_nav = FormularyNavigator(user_state_conn)
    journal_learning = FieldJournalAndLearningEngine(user_state_conn)
    updater_kwargs: dict[str, Any] = {
        "repo_dir": updater_repo_dir or ROOT,
        "state_conn": user_state_conn,
        "storage": storage,
        "public_key_path": PUB_KEY_PATH,
    }
    if updater_github_api_url != "DEFAULT":
        updater_kwargs["github_releases_api_url"] = updater_github_api_url
    app_updater = AegisAppUpdater(**updater_kwargs)

    user_state_conn.execute(
        """
        CREATE TABLE IF NOT EXISTS user_regional_profile (
            slot INTEGER PRIMARY KEY CHECK (slot = 1),
            country TEXT NOT NULL DEFAULT 'PT',
            language TEXT NOT NULL DEFAULT 'en',
            default_model_id TEXT NOT NULL DEFAULT '',
            austere_mode INTEGER NOT NULL DEFAULT 1,
            setup_completed INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        )
        """
    )
    user_state_conn.commit()

    effective_lan_token = lan_token or (secrets.token_urlsafe(24) if allow_lan else None)
    effective_lan_admin_token = lan_admin_token

    app = FastAPI(
        title="AEGIS-M4 Offline Survival Intelligence System",
        version="9.4.1",
        docs_url=None,   # Disable Swagger external CDN assets
        redoc_url=None,  # Disable ReDoc external CDN assets
    )
    app.state.storage = storage
    app.state.allow_lan = allow_lan
    app.state.lan_token = effective_lan_token
    app.state.lan_admin_token = effective_lan_admin_token
    app.state.disable_llm = disable_llm

    import asyncio
    request_lock = asyncio.Lock()

    def _apply_security_headers(resp: Response) -> Response:
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self' blob:; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self' blob: data:; "
            "worker-src 'self' blob:; child-src 'self' blob:; "
            "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
        )
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Permissions-Policy"] = (
            "accelerometer=(), autoplay=(), camera=(), display-capture=(), geolocation=(), "
            "gyroscope=(), magnetometer=(), microphone=(), midi=(), payment=(), usb=()"
        )
        resp.headers["Cross-Origin-Opener-Policy"] = "same-origin"
        resp.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        return resp

    # Strict offline Content-Security-Policy, CSRF protection & authenticated LAN guard
    @app.middleware("http")
    async def offline_csp_and_lan_guard(request: Request, call_next):
        _effective_host, is_local = _resolve_effective_client_host(request)
        set_lan_cookie: str | None = None
        request.state.is_privileged_caller = is_local

        if _is_cross_origin_csrf_attempt(request):
            return _apply_security_headers(
                JSONResponse(
                    status_code=403,
                    content={"detail": "Cross-origin state-mutating request blocked by AEGIS CSRF guard."},
                )
            )

        if not is_local:
            if not allow_lan:
                return _apply_security_headers(
                    JSONResponse(
                        status_code=403,
                        content={"detail": "LAN access is disabled. Server operates on 127.0.0.1 only unless explicitly opted in."},
                    )
                )
            token_hdr = request.headers.get("X-AEGIS-LAN-Token") or ""
            auth_hdr = request.headers.get("Authorization") or ""
            if auth_hdr.startswith("Bearer "):
                token_hdr = auth_hdr[7:].strip()
            cookie_tok = request.cookies.get("aegis_lan_session") or ""
            query_tok = request.query_params.get("lan_token") or ""
            candidate_tok = token_hdr or cookie_tok or query_tok

            if not effective_lan_token or not candidate_tok or not hmac.compare_digest(candidate_tok, effective_lan_token):
                accept_hdr = (request.headers.get("accept") or "").lower()
                if request.url.path == "/" and "text/html" in accept_hdr:
                    err_txt = "O token fornecido não corresponde ao X-AEGIS-LAN-Token ativo no host." if query_tok else ""
                    return _apply_security_headers(
                        HTMLResponse(
                            content=render_offline_lan_login_html(
                                host_header=request.headers.get("host") or "AEGIS-LAN",
                                error_msg=err_txt,
                            ),
                            status_code=401,
                        )
                    )
                return _apply_security_headers(
                    JSONResponse(
                        status_code=401,
                        content={"detail": "Authentication required for LAN clients (provide valid X-AEGIS-LAN-Token)."},
                    )
                )

            if query_tok and hmac.compare_digest(query_tok, effective_lan_token):
                set_lan_cookie = effective_lan_token
                if request.url.path == "/" and request.method == "GET":
                    redir = RedirectResponse(url="/", status_code=303)
                    redir.set_cookie(
                        key="aegis_lan_session",
                        value=effective_lan_token,
                        httponly=True,
                        samesite="strict",
                        path="/",
                    )
                    return _apply_security_headers(redir)

            # Determine whether LAN caller holds verified admin privileges:
            # 1. Cookie-only browser QR guests can NEVER escalate via X-AEGIS-LAN-Role alone.
            # 2. When `lan_admin_token` is configured (default in `--lan` CLI mode), X-AEGIS-LAN-Admin-Token is mandatory.
            admin_role_hdr = (request.headers.get("X-AEGIS-LAN-Role") or "").strip() == "admin"
            admin_secret_hdr = request.headers.get("X-AEGIS-LAN-Admin-Token") or ""
            if effective_lan_admin_token:
                is_lan_admin = bool(
                    admin_role_hdr
                    and admin_secret_hdr
                    and hmac.compare_digest(admin_secret_hdr, effective_lan_admin_token)
                )
            else:
                is_lan_admin = bool(
                    admin_role_hdr
                    and token_hdr
                    and effective_lan_token
                    and hmac.compare_digest(token_hdr, effective_lan_token)
                )
            request.state.is_privileged_caller = is_lan_admin

            path_p = request.url.path
            always_private_on_lan = (
                path_p.startswith("/api/memory")
                or path_p == "/api/system/migration-bundle.tar.gz"
                or (path_p.startswith("/api/library/user-docs/") and path_p.endswith("/download"))
            )
            is_sensitive_mutation = (
                path_p.startswith("/api/inventory")
                or path_p.startswith("/api/community")
                or path_p.startswith("/api/journal")
                or path_p.startswith("/api/settings/profile")
                or path_p.startswith("/api/clinical/drugs/import-openfda")
                or path_p.startswith("/api/library/import-manual")
                or path_p.startswith("/api/library/upload-files")
                or path_p.startswith("/api/library/user-docs")
                or path_p.startswith("/api/library/sync-folder")
                or path_p.startswith("/api/maps/upload-pack")
                or path_p.startswith("/api/maps/waypoints")
                or path_p.startswith("/api/maps/gpx/import")
                or path_p.startswith("/api/comms/usb-sitrep")
                or path_p.startswith("/api/packs")
                or path_p.startswith("/api/updater")
                or path_p.startswith("/api/system/migration")
                or path_p.startswith("/api/system/models")
            ) and request.method != "GET"

            if (always_private_on_lan or is_sensitive_mutation) and not is_lan_admin:
                return _apply_security_headers(
                    JSONResponse(
                        status_code=403,
                        content={"detail": "LAN clients have read-only reference access; admin privileges required for private vault or mutations."},
                    )
                )

        path_str = request.url.path
        lock_free_parallel = (
            path_str.startswith("/static/")
            or path_str.startswith("/api/maps/vector-tiles")
            or path_str.startswith("/api/maps/relief/")
            or path_str.startswith("/api/maps/glyphs/")
            or path_str.startswith("/api/maps/world-vectors")
            or path_str.startswith("/api/maps/elevation")
            or path_str.startswith("/api/packs/")
        )
        if lock_free_parallel:
            response = await call_next(request)
        else:
            async with request_lock:
                response = await call_next(request)
        if set_lan_cookie:
            response.set_cookie(
                key="aegis_lan_session",
                value=set_lan_cookie,
                httponly=True,
                samesite="strict",
                path="/",
            )
        return _apply_security_headers(response)

    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", response_class=HTMLResponse)
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/terms", response_class=PlainTextResponse)
    def terms_and_disclaimer_doc() -> PlainTextResponse:
        p = ROOT / "TERMS_AND_DISCLAIMER.md"
        txt = p.read_text(encoding="utf-8") if p.exists() else "See TERMS_AND_DISCLAIMER.md"
        return PlainTextResponse(content=txt, media_type="text/plain; charset=utf-8")

    @app.get("/sources", response_class=PlainTextResponse)
    def sources_and_licenses_doc() -> PlainTextResponse:
        p = ROOT / "SOURCES_AND_LICENSES.md"
        txt = p.read_text(encoding="utf-8") if p.exists() else "See SOURCES_AND_LICENSES.md"
        return PlainTextResponse(content=txt, media_type="text/plain; charset=utf-8")

    @app.get("/changelog", response_class=PlainTextResponse)
    def changelog_doc() -> PlainTextResponse:
        p = (updater_repo_dir or ROOT) / "CHANGELOG.md"
        txt = p.read_text(encoding="utf-8") if p.exists() else "See CHANGELOG.md"
        return PlainTextResponse(content=txt, media_type="text/plain; charset=utf-8")

    @app.get("/favicon.ico")
    def favicon() -> Response:
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<path d="M32 4L10 14v17c0 14.8 9.4 27.6 22 31 12.6-3.4 22-16.2 22-31V14L32 4z" fill="#0f5bd6"/>'
            '<path d="M32 14v38c8.8-2.8 15-12.5 15-23V19.6L32 14z" fill="#2980ff" opacity="0.45"/>'
            '<path d="M27 33l-5-5-3.5 3.5L27 40l18-18-3.5-3.5z" fill="#fff"/>'
            "</svg>"
        )
        return Response(content=svg, media_type="image/svg+xml")

    # --- 0. Country-Agnostic Regional Profile & Setup Wizard ---
    @app.get("/api/settings/countries")
    def get_supported_countries() -> dict[str, Any]:
        return {"countries": list_country_profiles_summary()}

    @app.get("/api/settings/regional-dossier")
    def get_settings_regional_dossier(
        country: str = Query(default="PT"),
        lang: str = Query(default="en"),
    ) -> dict[str, Any]:
        return get_regional_experience_dossier(country_code=country, lang=lang)

    @app.get("/api/settings/profile")
    def get_regional_profile() -> dict[str, Any]:
        row = user_state_conn.execute(
            "SELECT country, language, default_model_id, austere_mode, setup_completed, updated_at FROM user_regional_profile WHERE slot = 1"
        ).fetchone()
        if row:
            c_code = str(row[0] or "PT")
            lang = str(row[1] or "en")
            def_mod = str(row[2] or "")
            austere = bool(row[3])
            completed = bool(row[4])
        else:
            c_code, lang, def_mod, austere, completed = "PT", "en", "", True, False
        prof = get_country_profile(c_code)
        return {
            "setup_completed": completed,
            "country": prof.code,
            "language": lang,
            "default_model_id": def_mod,
            "austere_mode": austere,
            "country_profile": {
                "code": prof.code,
                "flag": prof.flag,
                "name_en": prof.name_en,
                "name_pt": prof.name_pt,
                "name_local": prof.name_local,
                "unit_system": prof.unit_system,
                "power_grid_short": prof.power_grid_short,
                "power_grid_detail": prof.power_grid_detail,
                "radio_short": prof.radio_short,
                "radio_detail": prof.radio_detail,
                "emergency_primary": prof.emergency_primary,
                "contacts": list(prof.contacts),
                "agencies": prof.agencies,
                "map_view": prof.map_view,
                "sample_prompts_en": list(prof.sample_prompts_en),
                "sample_prompts_pt": list(prof.sample_prompts_pt),
            },
        }

    @app.post("/api/settings/profile")
    def save_regional_profile(payload: RegionalSetupPayload) -> dict[str, Any]:
        from datetime import datetime, timezone

        user_state_conn.execute(
            """
            INSERT INTO user_regional_profile (slot, country, language, default_model_id, austere_mode, setup_completed, updated_at)
            VALUES (1, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(slot) DO UPDATE SET
                country = excluded.country,
                language = excluded.language,
                default_model_id = excluded.default_model_id,
                austere_mode = excluded.austere_mode,
                setup_completed = excluded.setup_completed,
                updated_at = excluded.updated_at
            """,
            (
                payload.country.value,
                payload.language.value,
                payload.default_model_id,
                1 if payload.austere_mode else 0,
                1 if payload.setup_completed else 0,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        user_state_conn.commit()
        return get_regional_profile()

    # --- 1. Emergency Dashboard (Zero-LLM, Country-Agnostic) ---
    @app.get("/api/emergency/guides")
    def get_emergency_guides(
        lang: str = Query(default="en"),
        country: str = Query(default="PT"),
    ) -> dict[str, Any]:
        prof = get_country_profile(country)
        return {
            "mode": "EMERGENCY_ZERO_LLM",
            "llm_required": False,
            "country": prof.code,
            "flag": prof.flag,
            "country_name": prof.name_pt if lang.lower().startswith("pt") else prof.name_en,
            "power_grid_short": prof.power_grid_short,
            "radio_short": prof.radio_short,
            "agencies": prof.agencies,
            "contacts": emergency_fallback.get_contacts(country=prof.code, lang=lang),
            "guides": emergency_fallback.list_guides(lang=lang, country=prof.code),
        }

    # --- 2. Ask AEGIS (Evidence-Grounded Orchestrator) ---
    @app.post("/api/ask")
    def ask_aegis(payload: AskPayload, request: Request) -> dict[str, Any]:
        profile = payload.profile
        if payload.model_id and profile == OperatingProfile.REFERENCE and not disable_llm:
            chosen_spec = mlx_registry.get_by_id(payload.model_id)
            if payload.model_id.lower() in ("auto", "aegis-e4b-mlx-4bit", "medgemma-2-e4b-mlx-4bit") or (
                chosen_spec is not None and chosen_spec.estimated_weights_gb <= 5.2
            ):
                profile = OperatingProfile.ECONOMY
            else:
                profile = OperatingProfile.FULL
        if disable_llm and profile in (OperatingProfile.FULL, OperatingProfile.ECONOMY):
            profile = OperatingProfile.REFERENCE
        is_priv = bool(getattr(request.state, "is_privileged_caller", False))
        res = orchestrator.query(
            payload.query,
            profile=profile,
            user_role=payload.user_role,
            jurisdiction=payload.jurisdiction,
            language=payload.language,
            available_tools=payload.available_tools or inventory_mgr.available_tools_and_ppe(),
            domain_hint=payload.domain_hint,
            model_id=payload.model_id,
            max_tokens=payload.max_tokens,
            household_memory_context=household_memory.render_prompt_context() if is_priv else "",
            zim_library=zim_library,
            encyclopedia_engine=encyclopedia_engine,
            austere_mode=payload.austere_mode,
        )
        cits_out = []
        for c in res.citations:
            cd = c.model_dump(mode="json")
            cd["localized"] = explain_source_for_country(
                c.doc_id,
                title=c.title,
                country_code=payload.jurisdiction.value,
                lang=payload.language.value,
            )
            cits_out.append(cd)
        return {
            "profile_used": res.profile_used.value,
            "classification": res.triage.classification.value,
            "immediate_hazard": res.triage.immediate_hazard,
            "override_blocked": res.triage.override_blocked,
            "abstained": res.abstained,
            "llm_used": res.llm_used,
            "model_used": res.llm_metrics.model_id if res.llm_metrics else None,
            "tokens_per_sec": res.llm_metrics.tokens_per_sec if res.llm_metrics else None,
            "ttft_ms": res.llm_metrics.ttft_ms if res.llm_metrics else None,
            "generated_tokens": res.llm_metrics.generated_tokens if res.llm_metrics else None,
            "adapter_used": res.llm_metrics.adapter_used if res.llm_metrics else None,
            "fallback_triggered": res.fallback_triggered,
            "vector_index_degraded": res.vector_index_degraded,
            "answer_text": res.answer_text,
            "immediate_actions": res.triage.immediate_protective_actions,
            "stop_conditions": res.triage.stop_conditions,
            "missing_tools": res.triage.missing_critical_tools,
            "emergency_contacts": [c.model_dump() for c in res.triage.emergency_contacts],
            "citations": cits_out,
            "cited_passages": res.cited_passages,
            "reasoning_trace": res.reasoning_trace,
            "zim_hits": res.zim_hits,
            "tool_result": res.tool_result.model_dump(mode="json") if res.tool_result else None,
            "uncertainty_class": res.uncertainty_class.value,
        }

    # --- 2b. Encrypted Household Memory with Undo (AES-256-GCM) ---
    @app.get("/api/memory")
    def get_household_memory() -> dict[str, Any]:
        return {"encrypted_at_rest": "AES-256-GCM", "notes": household_memory.list_notes()}

    @app.post("/api/memory")
    def add_household_memory(payload: MemoryNotePayload) -> dict[str, Any]:
        try:
            return household_memory.add_note(payload.text, category=payload.category)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.delete("/api/memory/{note_id}")
    def delete_household_memory(note_id: str) -> dict[str, Any]:
        if not household_memory.delete_note(note_id):
            raise HTTPException(status_code=404, detail="Memory note not found")
        return {"deleted": True, "note_id": note_id}

    @app.post("/api/memory/undo")
    def undo_household_memory() -> dict[str, Any]:
        return household_memory.undo_last()

    @app.post("/api/diy/plan")
    @app.post("/api/survival/open-world-diy")
    def build_open_world_diy_plan(payload: OpenWorldDIYPayload) -> dict[str, Any]:
        tools = payload.available_tools or inventory_mgr.available_tools_and_ppe()
        plan = diy_planner.plan(
            payload.query,
            available_tools=tools,
            austere_no_help_mode=payload.austere_no_help_mode,
            jurisdiction=payload.jurisdiction,
            language=payload.language,
            user_role=payload.user_role,
        )
        return plan.model_dump(mode="json")

    @app.get("/api/diy/gaps")
    def list_open_world_gaps() -> dict[str, Any]:
        gaps = diy_planner.list_logged_gaps()
        return {"count": len(gaps), "unresolved_scenarios": gaps}

    # --- 3. Diagnostics Workbench (Fault Trees with Persistent SQLite State) ---
    @app.get("/api/diagnostics/trees")
    def list_fault_trees() -> list[dict[str, Any]]:
        return [t.model_dump(mode="json") for t in ft_engine.list_trees() if not t.is_reusable_subgraph]

    @app.post("/api/diagnostics/sessions")
    def start_diagnostic_session(payload: StartSessionPayload) -> dict[str, Any]:
        try:
            sid = ft_engine.start_session(payload.tree_id, available_tools=payload.available_tools)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        tree = ft_engine.get_tree(payload.tree_id)
        return {
            "session_id": sid,
            "tree": tree.model_dump(mode="json") if tree else None,
            "states": {k: v.value for k, v in ft_engine.get_session_states(sid).items()},
        }

    @app.get("/api/diagnostics/sessions/{session_id}")
    def get_diagnostic_session(session_id: str) -> dict[str, Any]:
        row = storage.conn.execute(
            "SELECT * FROM diagnostic_sessions WHERE session_id = ?", (session_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Session not found")
        tree = ft_engine.get_tree(row["tree_id"])
        return {
            "session_id": session_id,
            "status": row["status"],
            "tree": tree.model_dump(mode="json") if tree else None,
            "states": {k: v.value for k, v in ft_engine.get_session_states(session_id).items()},
        }

    @app.post("/api/diagnostics/sessions/{session_id}/nodes/{node_id}")
    def complete_diagnostic_node(
        session_id: str, node_id: str, payload: CompleteNodePayload
    ) -> dict[str, Any]:
        row = storage.conn.execute(
            "SELECT tree_id FROM diagnostic_sessions WHERE session_id = ?", (session_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Session not found")
        tree_id = row["tree_id"]
        records = [
            MeasurementRecord(
                measurement_id=f"MEAS-{secrets.token_hex(6).upper()}",
                session_id=session_id,
                tree_id=tree_id,
                node_id=node_id,
                key=m.key,
                numeric_value=m.numeric_value,
                boolean_value=m.boolean_value,
                text_value=m.text_value,
                unit=m.unit,
                instrument_used=m.instrument_used,
            )
            for m in payload.measurements
        ]
        result = ft_engine.attempt_complete_node(session_id, node_id, measurements=records)
        return {
            "validation": result.model_dump(mode="json"),
            "states": {k: v.value for k, v in ft_engine.get_session_states(session_id).items()},
        }

    # --- 4. Technical Library & Multimodal Photo Inspection ---
    @app.get("/api/library/search")
    def search_library(
        q: str = Query(default=""),
        domain: str | None = Query(default=None),
        country: str = Query(default="PT"),
        lang: str = Query(default="en"),
    ) -> dict[str, Any]:
        if not q.strip():
            rows = storage.conn.execute(
                """
                SELECT record_id FROM atomic_evidence
                WHERE is_test_fixture = 0 AND verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
                ORDER BY CASE WHEN doc_id LIKE 'USER-OEM-%' THEN 0 ELSE 1 END, domain_id, record_id LIMIT 25
                """
            ).fetchall()
            hits = []
            for r in rows:
                rec = storage.get_record(r["record_id"])
                if rec:
                    cit = storage.build_citation(rec).model_dump(mode="json")
                    cit["localized"] = explain_source_for_country(rec.doc_id, rec.title, country, lang)
                    hits.append({"record": rec.model_dump(mode="json"), "citation": cit})
            return {"query": "", "count": len(hits), "results": hits}

        res = orchestrator.retriever.search(q, domain_id=domain, top_k=12)
        out_results = []
        for h in res.hits:
            cit = h.citation.model_dump(mode="json")
            cit["localized"] = explain_source_for_country(h.citation.doc_id, h.record.title, country, lang)
            out_results.append(
                {
                    "record": h.record.model_dump(mode="json"),
                    "citation": cit,
                    "exact_match": h.exact_match,
                    "score": h.rerank_score or h.rrf_score,
                }
            )
        return {
            "query": q,
            "count": len(res.hits),
            "vector_index_degraded": res.vector_index_degraded,
            "results": out_results,
        }

    @app.get("/api/library/source/{doc_id}")
    def inspect_source_document(
        doc_id: str,
        country: str = Query(default="PT"),
        lang: str = Query(default="en"),
    ) -> dict[str, Any]:
        doc = storage.get_source_document(doc_id, include_fixtures=False)
        if not doc:
            raise HTTPException(status_code=404, detail=f"Verified source document '{doc_id}' not found")
        payload = doc.model_dump(mode="json")
        payload["localized"] = explain_source_for_country(doc.doc_id, doc.title, country, lang)
        return payload

    @app.post("/api/library/photo-inspect")
    async def inspect_local_photo(
        file: UploadFile = File(...),
        use_vlm: bool = Form(default=False),
        prompt: str = Form(default=""),
        model_id: str | None = Form(default=None),
    ) -> dict[str, Any]:
        raw = await _read_upload_bounded(file, MAX_UPLOAD_PHOTO_BYTES, label="Photo inspection upload")
        sha256_hex = hashlib.sha256(raw).hexdigest()
        width, height, fmt, img_mode = None, None, "unknown", "unknown"
        sanitized_rgb_png: bytes | None = None
        try:
            from PIL import Image

            prev_max_px = Image.MAX_IMAGE_PIXELS
            Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS_SAFE
            try:
                with Image.open(io.BytesIO(raw)) as img:
                    if (img.size[0] * img.size[1]) > MAX_IMAGE_PIXELS_SAFE:
                        raise HTTPException(
                            status_code=413,
                            detail="Image pixel dimensions exceed 40 MP decompression-bomb safety ceiling.",
                        )
                    detected_fmt = (img.format or "unknown").upper()
                    # Mitigate CVE-2026-137940 (mode='I' 32-bit signed TIFF hardware divide trap) & unsafe formats:
                    if detected_fmt == "TIFF" and img.mode in ("I", "I;16", "I;16B", "I;16L", "F"):
                        raise HTTPException(
                            status_code=400,
                            detail="32-bit/16-bit signed numeric TIFF mode rejected (CVE-2026-137940 hardening); convert to PNG or JPEG.",
                        )
                    width, height, fmt, img_mode = img.size[0], img.size[1], detected_fmt, img.mode
                    if use_vlm and not disable_llm and detected_fmt in SAFE_IMAGE_FORMATS:
                        rgb_img = img.convert("RGB")
                        out_buf = io.BytesIO()
                        rgb_img.save(out_buf, format="PNG")
                        sanitized_rgb_png = out_buf.getvalue()
            except Image.DecompressionBombError as exc:
                raise HTTPException(
                    status_code=413,
                    detail="Image rejected by decompression-bomb guard (MAX_IMAGE_PIXELS exceeded).",
                ) from exc
            finally:
                Image.MAX_IMAGE_PIXELS = prev_max_px
        except HTTPException:
            raise
        except Exception:
            pass

        result: dict[str, Any] = {
            "filename": Path(file.filename or "photo").name,
            "bytes": len(raw),
            "size_bytes": len(raw),
            "sha256": sha256_hex,
            "format": fmt,
            "mode": img_mode,
            "dimensions": {"width": width, "height": height},
            "status": "TENTATIVE_UNVERIFIED",
            "vlm_used": False,
            "safety_notice": (
                "TENTATIVE VISUAL INPUT ONLY: Local photo inspection CANNOT confirm structural stability, "
                "wild mushroom/plant edibility, medical diagnosis, or electrical de-energization. "
                "Independent physical verification and authoritative documentation are mandatory."
            ),
        }

        if use_vlm and not disable_llm and sanitized_rgb_png is not None:
            tmp_path: Path | None = None
            try:
                with tempfile.NamedTemporaryFile(prefix="aegis_vlm_", suffix=".png", delete=False) as tf:
                    tf.write(sanitized_rgb_png)
                    tmp_path = Path(tf.name)
                vlm_sys = (
                    "You are AEGIS-M4 offline visual inspection assistant operating under Law 10 (TENTATIVE_UNVERIFIED). "
                    "Accurately transcribe visible text, drug concentrations, warnings, chart values, or visible physical features. "
                    "If any critical label or dosage text is blurred, charred, or unreadable, state UNREADABLE and refuse to guess. "
                    "NEVER certify structural safety, wild mushroom/plant edibility, electrical de-energization, or autonomous medical diagnosis."
                )
                vlm_user = (
                    prompt.strip()
                    or "Inspect this image carefully: transcribe any visible labels, concentrations, warnings, or technical details, and note any unreadable or hazardous elements."
                )
                vgen = orchestrator.mlx_engine.generate_vision(
                    image_path=tmp_path,
                    user_prompt=vlm_user,
                    system_prompt=vlm_sys,
                    model_id=model_id or None,
                    prefer_clinical=True,
                    max_tokens=256,
                    temperature=0.0,
                )
                result["vlm_used"] = True
                result["vlm_model_used"] = vgen.model_id
                result["vlm_analysis"] = vgen.text
                result["tokens_per_sec"] = vgen.tokens_per_sec
                result["total_time_ms"] = vgen.total_time_ms
            except Exception as exc:
                result["vlm_error"] = str(exc)
            finally:
                if tmp_path is not None:
                    tmp_path.unlink(missing_ok=True)

        return result

    @app.post("/api/library/import-manual")
    async def import_personal_oem_manual(
        file: UploadFile = File(...),
        title: str = Form(default=""),
        domain_id: str = Form(default="AUTO"),
        equipment_tag: str = Form(default=""),
        collection_tag: str = Form(default=""),
    ) -> dict[str, Any]:
        raw = await _read_upload_bounded(file, MAX_UPLOAD_MANUAL_BYTES, label="Manual upload")
        try:
            rep = manual_importer.import_file_bytes(
                raw_bytes=raw,
                filename=file.filename or "manual.pdf",
                title=title or (file.filename or "User Personal File"),
                domain_id=domain_id,
                equipment_tag=equipment_tag,
                collection_tag=collection_tag or None,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {
            "doc_id": rep.doc_id,
            "title": rep.title,
            "domain_id": rep.domain_id,
            "file_format": rep.file_format,
            "collection_tag": rep.collection_tag,
            "sha256": rep.sha256,
            "pages_indexed": rep.pages_indexed,
            "pages_quarantined": rep.pages_quarantined,
            "license": rep.license,
        }

    @app.post("/api/library/upload-files")
    async def upload_multiple_knowledge_files(
        files: list[UploadFile] = File(...),
        domain_id: str = Form(default="AUTO"),
        collection_tag: str = Form(default=""),
        equipment_tag: str = Form(default=""),
    ) -> dict[str, Any]:
        imported: list[dict[str, Any]] = []
        errors: list[dict[str, str]] = []
        for f in files:
            fname = Path(f.filename or "document.pdf").name
            ext = Path(fname).suffix.lower()
            raw = await _read_upload_bounded(
                f,
                MAX_UPLOAD_PACK_BYTES if ext in (".mbtiles", ".pmtiles") else MAX_UPLOAD_MANUAL_BYTES,
                label=f"File '{fname}'",
            )
            if not raw:
                errors.append({"filename": fname, "error": "Empty file"})
                continue
            # Auto-route offline map & GPX files dropped into the universal uploader
            if ext == ".gpx":
                try:
                    wps = map_engine.import_gpx(raw.decode("utf-8", errors="ignore"))
                    imported.append(
                        {
                            "doc_id": f"MAP-GPX-{len(wps)}",
                            "title": fname,
                            "file_format": "gpx",
                            "domain_id": "D15",
                            "pages_indexed": len(wps),
                            "pages_quarantined": 0,
                            "routed_to": "offline_maps",
                        }
                    )
                except Exception as exc:
                    errors.append({"filename": fname, "error": str(exc)})
                continue
            if ext in (".mbtiles", ".pmtiles"):
                try:
                    _validate_map_archive_magic(raw, ext)
                    effective_maps_dir.mkdir(parents=True, exist_ok=True)
                    safe_map = _sanitize_map_archive_filename(fname, ext)
                    (effective_maps_dir / safe_map).write_bytes(raw)
                    imported.append(
                        {
                            "doc_id": f"MAP-TILE-{safe_map}",
                            "title": safe_map,
                            "file_format": ext.lstrip("."),
                            "domain_id": "D15",
                            "pages_indexed": 1,
                            "pages_quarantined": 0,
                            "routed_to": "offline_maps",
                        }
                    )
                except Exception as exc:
                    errors.append({"filename": fname, "error": str(exc)})
                continue

            try:
                clean_title = Path(fname).stem.replace("_", " ").replace("-", " ").strip() or fname
                rep = manual_importer.import_file_bytes(
                    raw_bytes=raw,
                    filename=fname,
                    title=clean_title,
                    domain_id=domain_id,
                    equipment_tag=equipment_tag,
                    collection_tag=collection_tag or None,
                )
                imported.append(
                    {
                        "doc_id": rep.doc_id,
                        "title": rep.title,
                        "domain_id": rep.domain_id,
                        "file_format": rep.file_format,
                        "collection_tag": rep.collection_tag,
                        "sha256": rep.sha256,
                        "pages_indexed": rep.pages_indexed,
                        "pages_quarantined": rep.pages_quarantined,
                        "routed_to": "knowledge_library",
                    }
                )
            except Exception as exc:
                errors.append({"filename": fname, "error": str(exc)})
        return {"imported_count": len(imported), "imported": imported, "errors": errors}

    @app.get("/api/library/user-docs")
    def list_user_uploaded_docs() -> dict[str, Any]:
        return manual_importer.list_collections()

    @app.get("/api/library/user-docs/{doc_id}/page/{page_num}.png")
    def preview_user_pdf_page(doc_id: str, page_num: int, dpi: int = Query(default=140, ge=72, le=220)) -> Response:
        rendered = manual_importer.render_pdf_page_png(doc_id, page_number=page_num, dpi=dpi)
        if rendered is None:
            raise HTTPException(status_code=404, detail="PDF preview not available for this document/page")
        png_bytes, total_pages = rendered
        return Response(
            content=png_bytes,
            media_type="image/png",
            headers={"X-AEGIS-Total-Pages": str(total_pages), "Cache-Control": "private, max-age=3600"},
        )

    @app.get("/api/library/user-docs/{doc_id}/download")
    def download_user_uploaded_file(doc_id: str) -> FileResponse:
        fpath = manual_importer.get_stored_file_path(doc_id)
        if fpath is None:
            raise HTTPException(status_code=404, detail="Stored user file not found")
        return FileResponse(fpath, filename=fpath.name)

    @app.delete("/api/library/user-docs/{doc_id}")
    def remove_user_uploaded_doc(doc_id: str) -> dict[str, Any]:
        try:
            deleted = manual_importer.delete_user_document(doc_id)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if not deleted:
            raise HTTPException(status_code=404, detail="User document not found")
        return {"deleted": True, "doc_id": doc_id}

    @app.get("/api/library/collections")
    def get_kb_collections() -> dict[str, Any]:
        return manual_importer.list_collections()

    @app.post("/api/library/sync-folder")
    def sync_personal_watch_folder() -> dict[str, Any]:
        watch_dir = Path.home() / "AEGIS-M4-Files"
        watch_dir.mkdir(parents=True, exist_ok=True)
        reps = manual_importer.sync_watch_folder(watch_dir)
        return {
            "watch_folder": str(watch_dir),
            "newly_indexed_count": len(reps),
            "imported": [
                {"doc_id": r.doc_id, "title": r.title, "format": r.file_format, "pages": r.pages_indexed}
                for r in reps
            ],
        }

    @app.get("/api/library/zim/status")
    def get_zim_status() -> dict[str, Any]:
        return {
            "zim_dir": str(ROOT / "dist" / "kiwix_zims"),
            "archives": zim_library.list_archives(),
            "authority_policy": "Tier 4-7 Encyclopedic Reference — NEVER overrides Tier 1-2 verified safety interlocks.",
        }

    @app.get("/api/library/mega/stats")
    def get_mega_library_stats() -> dict[str, Any]:
        return encyclopedia_engine.get_stats()

    @app.get("/api/library/mega/search")
    def search_mega_library(
        q: str = Query(default=""),
        category: str = Query(default="all"),
        language: str = Query(default="all"),
        domain: str | None = Query(default=None),
        country: str = Query(default="PT"),
        lang: str = Query(default="en"),
        limit: int = Query(default=24, ge=1, le=60),
    ) -> dict[str, Any]:
        return encyclopedia_engine.search(
            q,
            category=category,
            language=language,
            domain_id=domain,
            country=country,
            ui_lang=lang,
            limit=limit,
        )

    @app.get("/api/library/mega/article")
    def read_mega_library_article(
        ref_type: str = Query(...),
        source_id: str = Query(...),
        article_key: str = Query(...),
        country: str = Query(default="PT"),
        lang: str = Query(default="en"),
    ) -> dict[str, Any]:
        art = encyclopedia_engine.read_article(
            ref_type=ref_type,
            source_id=source_id,
            article_key=article_key,
            country=country,
            ui_lang=lang,
        )
        if art is None:
            raise HTTPException(status_code=404, detail="Offline article not found locally")
        return art

    @app.get("/api/library/zim/catalog")
    def get_zim_curated_catalog() -> dict[str, Any]:
        return build_catalog_status(ROOT / "dist" / "kiwix_zims")

    @app.get("/api/library/zim/article")
    def read_zim_article(archive: str = Query(...), path: str = Query(...)) -> dict[str, Any]:
        art = zim_library.read_article(archive, path)
        if art is None:
            raise HTTPException(status_code=404, detail="ZIM article not found locally")
        return {
            "archive": art.archive_name,
            "path": art.path,
            "title": art.title,
            "full_text": art.full_text,
            "license": art.license_notice,
            "tier": art.authority_tier_label,
        }

    @app.get("/api/library/zim/search")
    def search_zim_archives(q: str = Query(..., min_length=1), limit: int = Query(default=6, ge=1, le=20)) -> dict[str, Any]:
        hits = zim_library.search(q, limit=limit)
        return {
            "query": q,
            "count": len(hits),
            "results": [
                {
                    "archive": h.archive_name,
                    "path": h.path,
                    "title": h.title,
                    "snippet": h.snippet,
                    "license": h.license_notice,
                    "tier": h.authority_tier_label,
                }
                for h in hits
            ],
        }

    # --- 5. Deterministic Calculators ---
    @app.get("/api/calculators")
    def list_calculators() -> list[dict[str, Any]]:
        return [m.model_dump(mode="json") for m in tool_registry.list_metadata()]

    @app.post("/api/calculators/{tool_id}")
    def run_calculator(tool_id: str, inputs: dict[str, Any]) -> dict[str, Any]:
        try:
            res = tool_registry.execute(tool_id, inputs)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return res.model_dump(mode="json")

    # --- 6. Offline GIS, Shaded-Relief Topographic Tiles, GeoJSON, GPX & Route Profiler ---
    @app.get("/api/maps/geojson")
    def get_map_geojson(country: str | None = Query(default=None)) -> dict[str, Any]:
        return map_engine.to_geojson(country=country)

    @app.delete("/api/maps/waypoints/{waypoint_id}")
    def delete_map_waypoint(waypoint_id: str) -> dict[str, Any]:
        deleted = map_engine.delete_waypoint(waypoint_id)
        return {"deleted": deleted, "waypoint_id": waypoint_id}

    @app.get("/api/maps/world-vectors")
    def get_offline_world_vectors(request: Request) -> Response:
        if not world_vectors_gz.exists():
            empty = json.dumps(
                {"countries": [], "admin1_lines": [], "rivers": [], "lakes": [], "roads": [], "places": [], "peaks": []}
            )
            return Response(content=empty, media_type="application/json")
        accept_enc = request.headers.get("accept-encoding", "")
        raw_gz = world_vectors_gz.read_bytes()
        if "gzip" in accept_enc.lower():
            return Response(
                content=raw_gz,
                media_type="application/json",
                headers={"Content-Encoding": "gzip", "Cache-Control": "public, max-age=86400"},
            )
        import gzip as _gzip

        return Response(content=_gzip.decompress(raw_gz), media_type="application/json")

    @app.get("/api/maps/relief/{style}/{z}/{x}/{y}.png")
    def serve_offline_shaded_relief_tile(style: str, z: int, x: int, y: int) -> Response:
        png = topo_tile_engine.render_tile_png(style, z, x, y)
        return Response(
            content=png,
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=86400"},
        )

    @app.get("/api/maps/elevation")
    def query_offline_elevation(lat: float = Query(...), lon: float = Query(...)) -> dict[str, Any]:
        elev = topo_tile_engine.sample_elevation(lat, lon)
        utm = map_engine._geo_calc.latlon_to_utm_wgs84(lat, lon)
        return {"lat": round(lat, 6), "lon": round(lon, 6), "elevation_m": elev, "utm": utm}

    @app.post("/api/maps/elevation-profile")
    def compute_offline_elevation_profile(payload: ElevationProfilePayload) -> dict[str, Any]:
        return topo_tile_engine.compute_elevation_profile(payload.coordinates, samples=payload.samples)

    @app.post("/api/maps/upload-pack")
    async def upload_offline_map_pack(file: UploadFile = File(...)) -> dict[str, Any]:
        fname = Path(file.filename or "map.mbtiles").name
        ext = Path(fname).suffix.lower()
        raw = await _read_upload_bounded(file, MAX_UPLOAD_PACK_BYTES, label="Offline map pack")
        if ext == ".gpx":
            try:
                wps = map_engine.import_gpx(raw.decode("utf-8", errors="ignore"))
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
            return {"kind": "gpx", "filename": fname, "waypoints_imported": len(wps)}
        if ext in (".mbtiles", ".pmtiles"):
            _validate_map_archive_magic(raw, ext)
            safe_fname = _sanitize_map_archive_filename(fname, ext)
            effective_maps_dir.mkdir(parents=True, exist_ok=True)
            (effective_maps_dir / safe_fname).write_bytes(raw)
            return {"kind": ext.lstrip("."), "filename": safe_fname, "size_mb": round(len(raw) / 1e6, 2)}
        raise HTTPException(status_code=400, detail="Supported offline map files: .mbtiles, .pmtiles, .gpx")

    @app.get("/api/maps/gpx")
    def export_map_gpx() -> PlainTextResponse:
        return PlainTextResponse(content=map_engine.export_gpx(), media_type="application/gpx+xml")

    @app.post("/api/maps/waypoints")
    def add_waypoint(wp: OfflineWaypoint) -> dict[str, Any]:
        saved = map_engine.upsert_waypoint(wp)
        return saved.model_dump(mode="json")

    @app.post("/api/maps/gpx/import")
    def import_map_gpx(payload: GPXImportPayload) -> dict[str, Any]:
        try:
            imported = map_engine.import_gpx(payload.gpx_xml)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"imported_count": len(imported), "waypoints": [w.model_dump(mode="json") for w in imported]}

    @app.get("/api/maps/route")
    def get_route_sheet(origin: str = Query(...), dest: str = Query(...)) -> dict[str, Any]:
        try:
            return map_engine.compute_route_sheet(origin, dest)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=f"Unknown waypoint: {exc}") from exc

    @app.get("/api/maps/mbtiles")
    def list_offline_mbtiles() -> dict[str, Any]:
        return {
            "maps_dir": str(effective_maps_dir),
            "mbtiles": mbtiles_reader.list_mbtiles(),
            "pmtiles": pmtiles_reader.list_pmtiles(),
        }

    @app.get("/api/maps/pmtiles")
    @app.get("/api/maps/catalog")
    def list_offline_pmtiles() -> dict[str, Any]:
        return {
            "maps_dir": str(effective_maps_dir),
            "pmtiles": pmtiles_reader.list_pmtiles(),
            "mbtiles": mbtiles_reader.list_mbtiles(),
            "regions_catalog": MAP_REGIONS_CATALOG,
        }

    @app.get("/api/maps/tiles/{z}/{x}/{y}")
    def serve_offline_map_tile(z: int, x: int, y: int, archive: str | None = Query(default=None)) -> Response:
        # Prefer ProtoMaps .pmtiles v3 single-file archives, falling back cleanly to SQLite .mbtiles
        tile = pmtiles_reader.get_tile(z, x, y, filename=archive if (archive and archive.endswith(".pmtiles")) else None)
        if tile is None:
            tile = mbtiles_reader.get_tile(z, x, y, filename=archive if (archive and archive.endswith(".mbtiles")) else None)
        if tile is None:
            raise HTTPException(status_code=404, detail="Offline PMTiles/MBTiles tile not provisioned for this zoom/coordinate")
        raw, mime = tile
        return Response(content=raw, media_type=mime)

    @app.get("/api/maps/vector-tiles/{z}/{x}/{y}.pbf")
    def serve_offline_vector_street_tile(request: Request, z: int, x: int, y: int) -> Response:
        accept_gzip = "gzip" in (request.headers.get("accept-encoding", "")).lower()
        fast_hit = pmtiles_reader.get_tile_fast(
            z,
            x,
            y,
            allow_gzip_passthrough=accept_gzip,
            only_vector=True,
            min_archive_max_zoom=12 if z >= 9 else None,
        )
        if fast_hit is not None:
            raw, mime, is_gz = fast_hit
            hdrs = {"Cache-Control": "public, max-age=3600"}
            if is_gz:
                hdrs["Content-Encoding"] = "gzip"
            return Response(content=raw, media_type=mime, headers=hdrs)

        mb_hit = mbtiles_reader.get_tile(z, x, y)
        if mb_hit is not None and "mapbox-vector-tile" in mb_hit[1]:
            return Response(
                content=mb_hit[0],
                media_type=mb_hit[1],
                headers={"Cache-Control": "public, max-age=3600"},
            )
        return Response(status_code=204, headers={"Cache-Control": "no-store"})

    @app.get("/api/maps/vector-tiles-overview/{z}/{x}/{y}.pbf")
    def serve_offline_vector_overview_tile(request: Request, z: int, x: int, y: int) -> Response:
        accept_gzip = "gzip" in (request.headers.get("accept-encoding", "")).lower()
        fast_hit = pmtiles_reader.get_tile_fast(
            z,
            x,
            y,
            allow_gzip_passthrough=accept_gzip,
            only_vector=True,
            max_archive_max_zoom=11,
        )
        if fast_hit is not None:
            raw, mime, is_gz = fast_hit
            hdrs = {"Cache-Control": "public, max-age=3600"}
            if is_gz:
                hdrs["Content-Encoding"] = "gzip"
            return Response(content=raw, media_type=mime, headers=hdrs)
        return Response(status_code=204, headers={"Cache-Control": "no-store"})

    @app.get("/api/maps/glyphs/{fontstack}/{glyph_range}.pbf")
    def serve_offline_font_glyphs(fontstack: str, glyph_range: str) -> Response:
        safe_range = Path(glyph_range).name
        candidates = [s.strip() for s in fontstack.split(",") if s.strip()]
        candidates.extend(["Noto Sans Regular", "Noto Sans Medium", "Noto Sans Italic"])
        glyphs_root = STATIC_DIR / "glyphs"
        for font_name in candidates:
            safe_font = Path(font_name).name
            cand_file = glyphs_root / safe_font / f"{safe_range}.pbf"
            if cand_file.exists():
                return Response(
                    content=cand_file.read_bytes(),
                    media_type="application/x-protobuf",
                    headers={"Cache-Control": "public, max-age=86400"},
                )
        return Response(
            content=b"",
            media_type="application/x-protobuf",
            headers={"Cache-Control": "public, max-age=86400"},
        )

    # --- 6B. Unified Regional Street-Map, Onboarding & General Pack Provisioning Hub ---
    @app.get("/api/packs/catalog")
    def get_packs_catalog(
        country: str = Query(default="PT"),
        lang: str = Query(default="pt-PT"),
    ) -> dict[str, Any]:
        return pack_manager.get_catalog(country=country, lang=lang)

    @app.get("/api/packs/regional-dossier")
    def get_country_regional_dossier(
        country: str = Query(default="PT"),
        lang: str = Query(default="pt-PT"),
    ) -> dict[str, Any]:
        return get_regional_experience_dossier(country_code=country, lang=lang)

    @app.get("/api/packs/jobs")
    def list_pack_download_jobs() -> dict[str, Any]:
        return {"jobs": pack_manager.list_jobs()}

    @app.post("/api/packs/download")
    def trigger_pack_downloads(payload: PackDownloadPayload) -> dict[str, Any]:
        jobs = pack_manager.start_downloads(payload.pack_ids, skip_installed=payload.skip_installed)
        return {"started_count": len(jobs), "jobs": jobs}

    @app.post("/api/packs/custom-map")
    def trigger_custom_city_map_download(payload: CustomCityMapPayload) -> dict[str, Any]:
        return pack_manager.start_custom_city_map_download(
            name=payload.name,
            lat=payload.lat,
            lon=payload.lon,
            radius_km=payload.radius_km,
            max_zoom=payload.max_zoom,
            country=payload.country,
        )

    @app.delete("/api/packs/{pack_id}")
    def delete_installed_map_pack(pack_id: str) -> dict[str, Any]:
        try:
            return pack_manager.delete_map_pack(pack_id)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    # --- 7. Survival Inventory ---
    @app.get("/api/inventory")
    def get_inventory() -> dict[str, Any]:
        return {
            "items": [i.model_dump(mode="json") for i in inventory_mgr.list_items()],
            "expiring_30d": inventory_mgr.expiring_items(within_days=30),
            "forecast": inventory_mgr.forecast_reserves(),
        }

    @app.post("/api/inventory")
    def upsert_inventory_item(item: InventoryItem) -> dict[str, Any]:
        inventory_mgr.upsert_item(item)
        return item.model_dump(mode="json")

    @app.delete("/api/inventory/{item_id}")
    def delete_inventory_item(item_id: str) -> dict[str, Any]:
        deleted = inventory_mgr.delete_item(item_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Inventory item not found")
        return {"deleted": True, "item_id": item_id}

    # --- 8. Equipment Substitution Gate (Law 4) ---
    @app.post("/api/equipment/substitution")
    def check_substitution(req: SubstitutionCheckRequest) -> dict[str, Any]:
        return sub_verifier.verify(req).model_dump(mode="json")

    # --- 9. Plans, Comms & Printable Quick-Reference Sheet ---
    @app.get("/api/comms/pmr446")
    def get_pmr446() -> dict[str, Any]:
        return {
            "jurisdiction": "PT / EU (ANACOM QNAF)",
            "channels": PMR446_CHANNELS,
            "notice": "PMR446 is max 0.5 W ERP with factory integral antenna. Radio transmission NEVER guarantees rescue reception.",
        }

    @app.get("/api/comms/frs-gmrs")
    def get_frs_gmrs_us() -> dict[str, Any]:
        return {
            "jurisdiction": "US / North America (FCC 47 CFR Part 95)",
            "frs_gmrs_channels": FRS_GMRS_CHANNELS,
            "murs_vhf_channels": MURS_CHANNELS_US,
            "amateur_2m_calling_mhz": 146.520,
            "cb_emergency_channel": {"channel": 9, "freq_mhz": 27.065},
            "notice": (
                "FRS channels 1-7 & 15-22 allow up to 2 W license-exempt (Ch 8-14 max 0.5 W); GMRS >2 W / repeaters require "
                "an FCC GMRS license. MURS (151.82-154.60 MHz, 2 W) is license-exempt in US. Radio TX NEVER guarantees rescue reception."
            ),
        }

    @app.get("/api/comms/check")
    def check_radio_freq(
        freq_mhz: float = Query(..., gt=0.0),
        amateur_license: bool = False,
        country: str = Query(default="PT"),
    ) -> dict[str, Any]:
        return check_frequency_compliance(freq_mhz, country=country, has_amateur_license=amateur_license)

    @app.get("/api/comms/meshtastic")
    def get_meshtastic_mesh_reference(country: str = Query(default="PT")) -> dict[str, Any]:
        cc = country.strip().upper()
        primary_desc = (
            "US_915 (906.875 MHz, 1000 mW / 30 dBm ERP — FCC Part 15.247 license-exempt in US/Canada)"
            if cc in ("US", "CA")
            else "EU_868 (869.525 MHz, 500 mW ERP, 10% duty cycle — ANACOM/CEPT license-exempt)"
        )
        return {
            "country": cc,
            "primary_regional_profile": primary_desc,
            "primary_portugal_eu_profile": "EU_868 (869.525 MHz, 500 mW ERP, 10% duty cycle — ANACOM/CEPT license-exempt)",
            "regions": MESHTASTIC_REGION_PROFILES,
            "modem_presets": MESHTASTIC_MODEM_PRESETS,
            "emergency_templates": EMERGENCY_MESH_TEMPLATES,
            "link_calculator_tool_id": "lora_mesh_link_calculator",
        }

    # --- 9c. Clinical Condition Spine, Drug Comparator & Offline OpenFDA Reference (Domains 07-08) ---
    @app.get("/api/clinical/conditions")
    def list_clinical_conditions() -> dict[str, Any]:
        return {"count": len(formulary_nav.list_conditions()), "conditions": formulary_nav.list_conditions()}

    @app.get("/api/clinical/conditions/{slug}")
    def get_clinical_condition(slug: str, country: str = Query(default="PT")) -> dict[str, Any]:
        detail = formulary_nav.get_condition_detail(slug, country=country)
        if detail is None:
            raise HTTPException(status_code=404, detail=f"Condition '{slug}' not found")
        return detail

    @app.get("/api/clinical/drugs/search")
    def search_clinical_drugs(
        q: str = Query(default=""),
        scope: str = Query(default="all", pattern="^(name|indication|all)$"),
        route: str | None = Query(default=None),
        limit: int = Query(default=20, ge=1, le=50),
        country: str = Query(default="PT"),
    ) -> dict[str, Any]:
        return formulary_nav.search_drugs(q, scope=scope, route=route, limit=limit, country=country)

    @app.post("/api/clinical/drugs/compare")
    def compare_clinical_drugs(payload: DrugComparePayload, country: str = Query(default="PT")) -> dict[str, Any]:
        try:
            return formulary_nav.compare_drugs(payload.drug_ids, country=country)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/clinical/drugs/import-openfda")
    async def import_openfda_labels(file: UploadFile = File(...)) -> dict[str, Any]:
        raw = await _read_upload_bounded(file, MAX_UPLOAD_OPENFDA_BYTES, label="OpenFDA JSON upload")
        try:
            return formulary_nav.import_openfda_json_bytes(raw, filename=Path(file.filename or "drug-label.json").name)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    # --- 9d. Offline Cyber/Data Tools, Markdown Field Journal & Self-Paced Learning Tracks ---
    @app.get("/api/tools/cyber/operations")
    def list_cyber_operations() -> dict[str, Any]:
        return {"operations": list(SUPPORTED_CYBER_OPS)}

    @app.post("/api/tools/cyber/transform")
    def run_cyber_transform(payload: CyberTransformPayload) -> dict[str, Any]:
        try:
            return transform_data(payload.operation, payload.text, key=payload.key)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/tools/cyber/encrypt")
    def run_cyber_encrypt(payload: CyberEncryptPayload) -> dict[str, Any]:
        try:
            return encrypt_offline_payload(payload.plaintext, payload.passphrase)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/tools/cyber/decrypt")
    def run_cyber_decrypt(payload: CyberDecryptPayload) -> dict[str, Any]:
        try:
            pt = decrypt_offline_payload(payload.serialized_envelope, payload.passphrase)
            return {"decrypted_plaintext": pt}
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Decryption failed: {exc}") from exc

    @app.get("/api/tools/cyber/subnet")
    def run_cyber_subnet(cidr: str = Query(..., min_length=4)) -> dict[str, Any]:
        try:
            return calculate_ipv4_subnet(cidr)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/journal")
    def list_field_journal(q: str = Query(default=""), tag: str = Query(default="")) -> dict[str, Any]:
        notes = journal_learning.list_notes(query=q, tag=tag)
        return {"count": len(notes), "notes": notes}

    @app.post("/api/journal")
    def save_field_journal_note(payload: JournalNotePayload) -> dict[str, Any]:
        try:
            return journal_learning.upsert_note(
                title=payload.title,
                body_markdown=payload.body_markdown,
                tags=payload.tags,
                pinned=payload.pinned,
                note_id=payload.note_id,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.delete("/api/journal/{note_id}")
    def delete_field_journal_note(note_id: str) -> dict[str, Any]:
        if not journal_learning.delete_note(note_id):
            raise HTTPException(status_code=404, detail="Journal note not found")
        return {"deleted": True, "note_id": note_id}

    @app.get("/api/journal/export.md", response_class=PlainTextResponse)
    def export_field_journal_markdown() -> PlainTextResponse:
        return PlainTextResponse(content=journal_learning.export_markdown_bundle(), media_type="text/markdown")

    @app.get("/api/learning/tracks")
    def get_learning_tracks() -> dict[str, Any]:
        tracks = journal_learning.list_tracks()
        return {"count": len(tracks), "tracks": tracks}

    @app.post("/api/learning/tracks/{track_id}/quiz")
    def submit_learning_track_quiz(track_id: str, payload: QuizSubmissionPayload) -> dict[str, Any]:
        try:
            return journal_learning.grade_track_quiz(track_id, payload.answers)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    # --- 9b. Domain 24 Community Recovery & Structured Engineering Reference Tables ---
    @app.get("/api/community/bundle")
    def get_community_bundle(country: str = Query(default="PT")) -> dict[str, Any]:
        return community_coord.export_bundle(country=country)

    @app.post("/api/community/members")
    def add_community_member(member: CommunityCheckInMember) -> dict[str, Any]:
        try:
            saved = community_coord.register_member(member)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return saved.model_dump(mode="json")

    @app.post("/api/community/damage")
    def add_community_damage(entry: InfrastructureDamageLog) -> dict[str, Any]:
        saved = community_coord.log_damage(entry)
        return saved.model_dump(mode="json")

    @app.get("/api/reference/crops")
    def get_portugal_crop_calendar() -> dict[str, Any]:
        return {"region": "Portugal / Mediterranean (Csa / Csb)", "crops": PORTUGAL_EU_CROP_CALENDAR}

    @app.get("/api/reference/crop-diseases")
    def get_crop_diseases_and_lifecycles() -> dict[str, Any]:
        return {
            "source": "FAO Integrated Pest Management & Staple Crop Lifecycle Database",
            "crop_lifecycles_count": len(CROP_LIFECYCLE_DB),
            "disease_profiles_count": len(CROP_DISEASE_IPM_DB),
            "crop_lifecycles": CROP_LIFECYCLE_DB,
            "disease_ipm_ladder": CROP_DISEASE_IPM_DB,
        }

    @app.get("/api/reference/refrigerants")
    def get_refrigerant_tables() -> dict[str, Any]:
        return {
            "source": "NIST Chemistry WebBook / ASHRAE 34 / EU F-Gas (EU) 2024/573",
            "refrigerants": REFRIGERANT_PT_TABLES,
        }

    @app.get("/api/reference/fasteners")
    def get_fastener_tables() -> dict[str, Any]:
        return {"source": "ISO 898-1 Metric Coarse Thread Torque Reference", "fasteners": ISO_METRIC_FASTENERS}

    @app.get("/api/reference/micromorts")
    def get_micromort_and_life_tables() -> dict[str, Any]:
        return {
            "source": "Actuarial Period Life Tables (Eurostat PT/EU, US SSA, IBGE BR, WHO) & ICRP Pub 103 Micromort Benchmarks",
            "regions": list(ACTUARIAL_LIFE_TABLE_KNOTS.keys()),
            "life_table_knots": ACTUARIAL_LIFE_TABLE_KNOTS,
            "benchmarks": {
                k: {"micromorts_per_unit": v[0], "unit": v[1], "description": v[2], "source": v[3]}
                for k, v in SURVIVAL_MICROMORT_BENCHMARKS.items()
            },
        }

    @app.get("/api/manuals")
    def list_austere_field_manuals(
        q: str = Query(default=""),
        pillar: str | None = Query(default=None),
        domain: str | None = Query(default=None),
    ) -> dict[str, Any]:
        hits = search_field_manuals(q, pillar=pillar, domain_id=domain)
        return {
            "total_compendium_manuals": len(FIELD_MANUAL_COMPENDIUM),
            "pillars": PILLAR_METADATA,
            "matched_count": len(hits),
            "manuals": hits,
        }

    @app.get("/api/manuals/{manual_id}")
    def get_austere_field_manual_detail(
        manual_id: str,
        max_passages: int = Query(default=6, ge=1, le=15),
    ) -> dict[str, Any]:
        item = get_field_manual_with_literature(storage, manual_id, max_passages=max_passages)
        if item is None:
            raise HTTPException(status_code=404, detail=f"Field manual '{manual_id}' not found")
        return item

    @app.get("/api/plans/printable", response_class=HTMLResponse)
    def printable_quick_reference(
        lang: str = Query(default="en"),
        country: str = Query(default="PT"),
    ) -> HTMLResponse:
        prof = get_country_profile(country)
        guides = emergency_fallback.list_guides(lang=lang, country=prof.code)
        contacts = emergency_fallback.get_contacts(country=prof.code, lang=lang)
        blocks = []
        for g in guides:
            steps = "".join(f"<li>{html.escape(str(s))}</li>" for s in g["immediate_action"])
            stops = "".join(f"<li><strong>STOP:</strong> {html.escape(str(s))}</li>" for s in g["stop_conditions"])
            blocks.append(
                f"<section style='border:1px solid #222;padding:12px;margin-bottom:12px;page-break-inside:avoid;'>"
                f"<h2>[{html.escape(str(g['safety_class']))}] {html.escape(str(g['title']))} ({html.escape(str(g['horizon']))})</h2>"
                f"<ul>{steps}</ul><ul>{stops}</ul><small>Source: {html.escape(str(g['source_citation']))}</small></section>"
            )
        contact_rows = "".join(
            f"<li><strong>{html.escape(str(c['number']))}</strong> — {html.escape(str(c['service']))} ({html.escape(str(c['scope']))})</li>"
            for c in contacts
        )
        heading_region = f"{prof.name_pt} / UE" if (prof.code == "PT" and lang.lower().startswith("pt")) else (
            "Portugal / EU" if prof.code == "PT" else prof.name_en
        )
        safe_heading = html.escape(str(heading_region))
        doc_html = (
            "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            f"<title>AEGIS-M4 Printable Emergency Quick-Reference ({safe_heading})</title>"
            "<style>body{font-family:-apple-system,sans-serif;max-width:820px;margin:24px auto;color:#111;line-height:1.45;}</style>"
            "</head><body><h1>AEGIS-M4 Offline Survival Quick-Reference Sheet</h1>"
            f"<h2>{safe_heading} Emergency Contacts</h2><ul>{contact_rows}</ul>"
            + "".join(blocks)
            + "</body></html>"
        )
        return HTMLResponse(content=doc_html)

    # --- 10. System Health & Coverage ---
    @app.get("/api/health")
    def system_health() -> dict[str, Any]:
        mem = capture_memory_snapshot()
        batt = read_battery_status()
        pack_dir = ROOT / "dist" / "seed_pack"
        pack_status = (
            verify_pack_directory(pack_dir, PUB_KEY_PATH)
            if pack_dir.exists() and PUB_KEY_PATH.exists()
            else None
        )
        cov_meta, cov_entries = load_coverage_matrix(COVERAGE_YAML)
        kp_dir = ROOT / "dist" / "knowledge_packs"
        domain_packs_summary = []
        if kp_dir.exists() and PUB_KEY_PATH.exists():
            for sub in sorted(kp_dir.iterdir()):
                if sub.is_dir() and (sub / "manifest.json").exists():
                    vres = verify_pack_directory(sub, PUB_KEY_PATH)
                    domain_packs_summary.append(
                        {
                            "pack_id": vres.manifest.pack_id if vres.manifest else sub.name,
                            "version": vres.manifest.version if vres.manifest else None,
                            "valid": vres.valid,
                        }
                    )
        hw_prof = cached_host_hw
        hw_plan = recommend_models_for_hardware(hw_prof)
        return {
            "status": "OK",
            "offline_only": True,
            "lan_enabled": allow_lan,
            "llm_disabled": disable_llm,
            "deterministic_calculators_count": len(tool_registry.list_metadata()),
            "mega_library_articles_count": encyclopedia_engine.get_stats()["total_searchable_articles"],
            "fault_trees_count": len([t for t in ft_engine.list_trees() if not t.is_reusable_subgraph]),
            "memory": mem.__dict__,
            "battery": batt,
            "hardware_profile": {
                "os_name": hw_prof.os_name,
                "os_version": hw_prof.os_version,
                "arch": hw_prof.arch,
                "cpu_model": hw_prof.cpu_model,
                "cpu_cores_physical": hw_prof.cpu_cores_physical,
                "total_ram_gb": hw_prof.total_ram_gb,
                "free_disk_gb": hw_prof.free_disk_gb,
                "is_apple_silicon": hw_prof.is_apple_silicon,
                "acceleration": hw_prof.acceleration,
                "total_gpu_vram_gb": hw_prof.total_gpu_vram_gb,
                "gpus": [
                    {"name": g.name, "vendor": g.vendor, "vram_gb": g.vram_gb, "api": g.acceleration_api}
                    for g in hw_prof.gpus
                ],
                "tier": hw_plan.tier.value,
                "selected_backend": hw_plan.selected_backend,
                "execution_mode": hw_plan.execution_mode,
                "recommended_primary_model": hw_plan.primary_model.model_id if hw_plan.primary_model else None,
                "recommended_economy_model": hw_plan.economy_model.model_id if hw_plan.economy_model else None,
                "recommended_clinical_model": (
                    hw_plan.clinical_vision_model.model_id if hw_plan.clinical_vision_model else None
                ),
            },
            "models": [
                {
                    "model_id": m.model_id,
                    "backend": m.backend,
                    "profile": m.profile.value,
                    "cached_locally": m.is_locally_cached,
                    "fits_current_host": mlx_registry.fits_current_host(m),
                    "compatible_with_host": mlx_registry.is_backend_supported_on_host(m.backend),
                    "estimated_weights_gb": m.estimated_weights_gb,
                    "min_memory_gb": m.min_memory_gb,
                    "recommended_tier": m.recommended_tier,
                    "quantization": m.quantization,
                    "supports_vision": m.supports_vision,
                    "specialist_domains": list(m.specialist_domains),
                    "is_aegis_finetuned": m.is_aegis_finetuned,
                    "license_id": m.license_id,
                }
                for m in mlx_registry.list_models()
            ],
            "seed_pack_integrity": {
                "valid": pack_status.valid if pack_status else False,
                "pack_id": pack_status.manifest.pack_id if (pack_status and pack_status.manifest) else None,
                "version": pack_status.manifest.version if (pack_status and pack_status.manifest) else None,
                "error": pack_status.error if pack_status else "Seed pack not built",
            },
            "modular_domain_packs": domain_packs_summary,
            "coverage": {
                "phase": cov_meta.get("phase_assessed"),
                "domains_total": len(cov_entries),
                "verified_with_restrictions": sum(1 for e in cov_entries if "VERIFIED" in e.coverage_status.value),
            },
            "version": app_updater.read_local_version(),
        }

    # --- 10B. Built-In Repository, Program & Offline Signed-Pack Updater ---
    @app.get("/api/updater/status")
    def get_updater_local_status(lang: str = Query(default="pt-PT")) -> dict[str, Any]:
        return app_updater.build_status_report(fetch_remote=False, lang=lang)

    @app.post("/api/updater/check")
    def check_for_repository_updates(payload: UpdaterLangPayload | None = None) -> dict[str, Any]:
        eff_lang = payload.lang if payload else "pt-PT"
        return app_updater.build_status_report(fetch_remote=True, lang=eff_lang)

    @app.post("/api/updater/apply")
    def apply_repository_update(payload: UpdaterLangPayload | None = None) -> dict[str, Any]:
        eff_lang = payload.lang if payload else "pt-PT"
        try:
            return app_updater.apply_repository_update(lang=eff_lang)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/updater/rollback")
    def rollback_repository_update(payload: UpdaterLangPayload | None = None) -> dict[str, Any]:
        eff_lang = payload.lang if payload else "pt-PT"
        try:
            return app_updater.rollback_last_update(lang=eff_lang)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/updater/dismiss")
    def dismiss_repository_update(payload: UpdaterDismissPayload) -> dict[str, Any]:
        return app_updater.dismiss_update(payload.target_fingerprint)

    @app.post("/api/updater/offline-pack")
    async def upload_offline_signed_update_pack(file: UploadFile = File(...)) -> dict[str, Any]:
        from edge_runtime.security.pack_verifier import PackVerificationError

        raw = await _read_upload_bounded(file, MAX_UPLOAD_PACK_BYTES, label="Signed update pack")
        try:
            return app_updater.apply_offline_signed_pack(raw, filename=Path(file.filename or "update.tar.gz").name)
        except (PackVerificationError, RuntimeError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    # --- 11. v9.0 Day-7 Collapse Resilience Subsystems (Multi-Crisis DAG, Ration Coupler, Botanical Key, Street A*, USB Bridge & Phone Companion) ---
    @app.post("/api/survival/72h-plan")
    def generate_72h_multi_crisis_plan(payload: Crisis72hPlanPayload) -> dict[str, Any]:
        return crisis_scheduler.generate_72h_plan(
            active_crises=payload.active_crises,
            situation_text=payload.situation_text,
            potable_water_liters=payload.potable_water_liters,
            household_people=payload.household_people,
            freezer_temp_c=payload.freezer_temp_c,
            ambient_temp_c=payload.ambient_temp_c,
            laptop_battery_pct=payload.laptop_battery_pct,
            household_salt_grams=payload.household_salt_grams,
            inventory_manager=inventory_mgr,
        )

    @app.post("/api/inventory/ration-schedule")
    def generate_inventory_ration_schedule(payload: RationSchedulePayload) -> dict[str, Any]:
        try:
            return ration_coupler.generate_ration_schedule(
                adults=payload.adults,
                children=payload.children,
                elderly=payload.elderly,
                pregnant_or_lactating=payload.pregnant_or_lactating,
                target_days=payload.target_days,
                ration_mode=payload.ration_mode,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/inventory/consume-day")
    def deduct_daily_inventory_ration(payload: RationSchedulePayload) -> dict[str, Any]:
        try:
            return ration_coupler.consume_daily_ration(
                adults=payload.adults,
                children=payload.children,
                elderly=payload.elderly,
                pregnant_or_lactating=payload.pregnant_or_lactating,
                target_days=payload.target_days,
                ration_mode=payload.ration_mode,
                days_to_deduct=payload.days_to_deduct,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/foraging/keys")
    def list_botanical_dichotomous_keys() -> dict[str, Any]:
        return {"species_keys": foraging_engine.list_keys()}

    @app.post("/api/foraging/evaluate")
    def evaluate_botanical_specimen(payload: ForagingEvalPayload) -> dict[str, Any]:
        return foraging_engine.evaluate_specimen(
            specimen_category=payload.specimen_category,
            species_id=payload.species_id,
            answers=payload.answers,
        )

    @app.post("/api/maps/route-street")
    def compute_offline_street_route(payload: StreetRoutePayload) -> dict[str, Any]:
        try:
            return street_router.route_turn_by_turn(
                origin_lat=payload.origin_lat,
                origin_lon=payload.origin_lon,
                dest_lat=payload.dest_lat,
                dest_lon=payload.dest_lon,
                mode=payload.mode,
                blocked_zones=payload.blocked_zones,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/maps/well-watershed")
    def evaluate_well_watershed_and_setback(payload: WellWatershedPayload) -> dict[str, Any]:
        return street_router.profile_well_watershed_and_setback(
            well_lat=payload.well_lat,
            well_lon=payload.well_lon,
            latrine_lat=payload.latrine_lat,
            latrine_lon=payload.latrine_lon,
        )

    @app.get("/api/comms/emergency-broadcasts")
    def get_national_emergency_broadcasts(country: str = Query(default="PT")) -> dict[str, Any]:
        return get_emergency_broadcasts_for_country(country)

    @app.get("/api/comms/usb-status")
    def get_local_usb_radio_and_sensor_status() -> dict[str, Any]:
        return usb_radio_bridge.scan_local_usb_devices()

    @app.post("/api/comms/usb-sitrep")
    def transmit_or_spool_usb_lora_sitrep(payload: UsbSitrepPayload) -> dict[str, Any]:
        try:
            return usb_radio_bridge.send_or_spool_lora_sitrep(
                callsign_or_house=payload.callsign_or_house,
                status_code=payload.status_code,
                message=payload.message,
                usb_port=payload.usb_port,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/comms/sensor-evaluate")
    def evaluate_physical_sensor_reading(payload: SensorEvalPayload) -> dict[str, Any]:
        try:
            return usb_radio_bridge.evaluate_environmental_sensor(
                sensor_type=payload.sensor_type,
                value=payload.value,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/lan/pairing-qr.svg")
    def get_offline_lan_pairing_qr_svg(request: Request) -> Response:
        host_hdr = request.headers.get("host") or "127.0.0.1:8421"
        if host_hdr.startswith(("127.0.0.1", "localhost")):
            port_part = host_hdr.split(":")[1] if ":" in host_hdr else str(os.environ.get("AEGIS_PORT", "8421"))
            lan_ips = detect_local_lan_ipv4s()
            if lan_ips:
                host_hdr = f"{lan_ips[0]}:{port_part}"
        url = f"http://{host_hdr}/"
        _, is_local_req = _resolve_effective_client_host(request)
        if allow_lan and is_local_req and getattr(app.state, "lan_token", None):
            url = f"http://{host_hdr}/?lan_token={app.state.lan_token}"
        svg = generate_qr_svg(url)
        return Response(content=svg, media_type="image/svg+xml", headers={"Cache-Control": "no-store"})

    @app.get("/api/system/hardware-profile")
    def get_system_hardware_profile(
        profile: str = Query(default="auto"),
        commercial_only: bool = Query(default=False),
    ) -> dict[str, Any]:
        """Return live offline hardware detection + best adaptive model recommendation for this computer."""
        hw_prof = cached_host_hw
        hw_plan = recommend_models_for_hardware(
            hw_prof,
            profile=profile,
            commercial_only=commercial_only,
        )
        out = hw_plan.to_dict()
        # Enrich each candidate in install_queue with live local installation status
        for bucket in ("install_queue", "all_fitting_models"):
            for item in out.get(bucket, []):
                spec = mlx_registry.get_by_id(str(item.get("model_id", "")))
                item["installed"] = bool(spec.is_locally_cached) if spec else False
        for key in ("primary_model", "economy_model", "clinical_vision_model"):
            if isinstance(out.get(key), dict):
                spec = mlx_registry.get_by_id(str(out[key].get("model_id", "")))
                out[key]["installed"] = bool(spec.is_locally_cached) if spec else False
        out["recommended_pack_ids"] = pack_manager.get_recommended_model_pack_ids(commercial_only=commercial_only)
        return out

    @app.post("/api/system/models/install-recommended")
    def install_recommended_models_for_host(commercial_only: bool = Query(default=False)) -> dict[str, Any]:
        """Opt-in online setup helper: queue downloads for the best compatible AI model(s) for this computer."""
        pack_ids = pack_manager.get_recommended_model_pack_ids(commercial_only=commercial_only)
        if not pack_ids:
            return {"started_jobs": [], "recommended_pack_ids": [], "message": "Zero-LLM tier or no downloads required."}
        jobs = pack_manager.start_downloads(pack_ids, skip_installed=True)
        return {"started_jobs": jobs, "recommended_pack_ids": pack_ids}

    @app.get("/api/system/deployment-guide")
    def get_system_deployment_and_lan_guide(request: Request) -> dict[str, Any]:
        _, is_local_req = _resolve_effective_client_host(request)
        host_hdr = request.headers.get("host") or ""
        port_num = int(host_hdr.split(":")[1]) if (":" in host_hdr and host_hdr.split(":")[1].isdigit()) else int(os.environ.get("AEGIS_PORT", "8421"))
        return build_deployment_and_lan_guide(
            allow_lan=allow_lan,
            port=port_num,
            lan_token=getattr(app.state, "lan_token", None),
            is_localhost_caller=is_local_req,
        )

    @app.get("/api/system/diagnostic-doctor")
    def get_system_live_diagnostic_doctor(request: Request) -> dict[str, Any]:
        host_hdr = request.headers.get("host") or ""
        port_num = int(host_hdr.split(":")[1]) if (":" in host_hdr and host_hdr.split(":")[1].isdigit()) else int(os.environ.get("AEGIS_PORT", "8421"))
        return run_live_diagnostic_doctor(
            root_dir=ROOT,
            allow_lan=allow_lan,
            port=port_num,
            disable_llm=disable_llm,
            user_state_conn=user_state_conn,
            maps_dir=effective_maps_dir,
            usb_radio_bridge=usb_radio_bridge,
        )

    @app.get("/api/system/migration-bundle.tar.gz")
    def download_personal_migration_bundle() -> Response:
        raw_tar = export_personal_migration_bundle(
            root_dir=ROOT,
            user_state_conn=user_state_conn,
            inventory_mgr=inventory_mgr,
            map_engine=map_engine,
            household_memory=household_memory,
            uploads_dir=manual_importer.uploads_dir,
        )
        return Response(
            content=raw_tar,
            media_type="application/gzip",
            headers={
                "Content-Disposition": 'attachment; filename="aegis_personal_migration_bundle.tar.gz"',
                "Cache-Control": "no-store",
            },
        )

    @app.post("/api/system/migration-import")
    async def upload_and_restore_personal_migration_bundle(file: UploadFile = File(...)) -> dict[str, Any]:
        raw_bytes = await _read_upload_bounded(file, MAX_UPLOAD_MIGRATION_BYTES, label="Personal migration bundle")
        try:
            return import_personal_migration_bundle(
                raw_bytes,
                root_dir=ROOT,
                user_state_conn=user_state_conn,
                inventory_mgr=inventory_mgr,
                map_engine=map_engine,
                household_memory=household_memory,
                manual_importer=manual_importer,
                uploads_dir=manual_importer.uploads_dir,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/plans/phone-companion.html", response_class=HTMLResponse)
    def download_zero_battery_phone_companion(country: str = Query(default="PT")) -> HTMLResponse:
        prof = get_country_profile(country)
        c_prof = {
            "code": prof.code,
            "flag": prof.flag,
            "name_en": prof.name_en,
            "name_pt": prof.name_pt,
            "power_grid_short": prof.power_grid_short,
            "radio_short": prof.radio_short,
            "emergency_primary": prof.emergency_primary,
            "contacts": list(prof.contacts),
        }
        bcast = get_emergency_broadcasts_for_country(prof.code)
        plan72 = crisis_scheduler.generate_72h_plan(
            situation_text="Day 7 diarrhea freezer 9C water 9L insulin cold solar",
            inventory_manager=inventory_mgr,
        )
        ration = ration_coupler.generate_ration_schedule()
        manuals = (
            search_field_manuals("FM-FOOD-01")[:1]
            + search_field_manuals("FM-HEAT-02")[:1]
            + search_field_manuals("FM-HEAT-03")[:1]
            + search_field_manuals("FM-PLUMB-03")[:1]
            + search_field_manuals("FM-PLUMB-04")[:1]
            + search_field_manuals("FM-SUBS-05")[:1]
            + search_field_manuals("FM-ELEC-01")[:1]
            + search_field_manuals("FM-AUST-02")[:1]
            + search_field_manuals("FM-AEGIS-03")[:1]
            + search_field_manuals("FM-AEGIS-04")[:1]
        )
        doc = build_phone_companion_html(
            country_profile=c_prof,
            broadcasts=bcast,
            crisis_72h_plan=plan72,
            ration_schedule=ration,
            pinned_manuals=manuals,
        )
        return HTMLResponse(
            content=doc,
            headers={"Content-Disposition": f'attachment; filename="aegis_phone_companion_{c_prof["code"].lower()}.html"'},
        )

    return app


def main() -> None:
    import uvicorn

    allow_lan = os.environ.get("AEGIS_ALLOW_LAN", "0") == "1"
    lan_token = os.environ.get("AEGIS_LAN_TOKEN")
    lan_admin_token = os.environ.get("AEGIS_LAN_ADMIN_TOKEN") or (secrets.token_urlsafe(24) if allow_lan else None)
    disable_llm = os.environ.get("AEGIS_DISABLE_LLM", "0") == "1"
    host = "0.0.0.0" if allow_lan else "127.0.0.1"
    port = int(os.environ.get("AEGIS_PORT", "8421"))

    app = create_app(
        allow_lan=allow_lan,
        lan_token=lan_token,
        lan_admin_token=lan_admin_token,
        disable_llm=disable_llm,
    )
    if allow_lan:
        print(f"[AEGIS-M4 LAN OPT-IN] Binding {host}:{port} | Read-Only X-AEGIS-LAN-Token: {app.state.lan_token}")
        print(f"[AEGIS-M4 LAN ADMIN]  Host-Only Admin Secret (X-AEGIS-LAN-Admin-Token): {app.state.lan_admin_token}")
    else:
        print(f"[AEGIS-M4 LOCALHOST] Binding http://127.0.0.1:{port} (Zero External Network)")
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    main()
