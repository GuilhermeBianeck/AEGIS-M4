"""Phase 4 — Fully Offline FastAPI Application with Zero External Resources & Authenticated LAN Mode."""

from __future__ import annotations

import hmac
import io
import os
import secrets
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Query, Request, Response, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from edge_runtime.calculators import (
    CROP_DISEASE_IPM_DB,
    CROP_LIFECYCLE_DB,
    ISO_METRIC_FASTENERS,
    PORTUGAL_EU_CROP_CALENDAR,
    REFRIGERANT_PT_TABLES,
    build_default_tool_registry,
)
from edge_runtime.comms.local_comms import PMR446_CHANNELS, check_portugal_frequency_compliance
from edge_runtime.diagnostics.fault_tree import FaultTreeEngine, build_seed_fault_trees
from edge_runtime.emergency_fallback.engine import EmergencyFallbackEngine
from edge_runtime.inference.memory_profiler import capture_memory_snapshot
from edge_runtime.inference.mlx_engine import MLXLocalEngine
from edge_runtime.inference.model_registry import MLXModelRegistry, OperatingProfile, read_battery_status
from edge_runtime.inference.orchestrator import AegisOrchestrator
from edge_runtime.inventory.manager import InventoryManager
from edge_runtime.maps.offline_maps import MBTilesReader, OfflineMapEngine
from edge_runtime.retrieval.zim_reader import KiwixZimLibrary
from edge_runtime.safety.substitution import SubstitutionVerifier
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
from edge_runtime.survival.open_world_diy import OpenWorldDIYPlanner
from edge_runtime.survival.scenarios import ScenarioRegistry
from schemas.diagnostics.models import MeasurementRecord
from schemas.geospatial.models import OfflineWaypoint
from schemas.safety.models import Jurisdiction, LanguageCode, SubstitutionCheckRequest, UserRole
from schemas.survival.models import InventoryItem

ROOT = Path(__file__).resolve().parent.parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"
DEFAULT_SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
SEED_JSON = ROOT / "knowledge" / "source_registry" / "seed_sources.json"
SCENARIOS_YAML = ROOT / "knowledge" / "scenario_registry" / "scenarios.yaml"
COVERAGE_YAML = ROOT / "knowledge" / "corpus_manifest" / "coverage_matrix.yaml"
PUB_KEY_PATH = ROOT / "security" / "aegis_pack_verify_pub.pem"

LOCALHOST_CLIENTS = {"127.0.0.1", "::1", "localhost", "testclient"}


class AskPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(..., min_length=1)
    profile: OperatingProfile = OperatingProfile.REFERENCE
    user_role: UserRole = UserRole.NON_CLINICIAN
    jurisdiction: Jurisdiction = Jurisdiction.PT
    language: LanguageCode = LanguageCode.EN
    available_tools: list[str] = Field(default_factory=list)
    domain_hint: str | None = None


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


def create_app(
    *,
    db_path: str | Path | None = None,
    allow_lan: bool = False,
    lan_token: str | None = None,
    disable_llm: bool = False,
    maps_store_path: Path | None = None,
    community_store_path: Path | None = None,
) -> FastAPI:
    """Create a self-contained offline FastAPI instance (binds 127.0.0.1 by default)."""
    resolved_db = Path(db_path) if db_path is not None else DEFAULT_SEED_DB
    if str(resolved_db) != ":memory:" and not resolved_db.exists():
        storage = AegisStorage(resolved_db)
        storage.load_seed_registry(SEED_JSON)
    else:
        storage = AegisStorage(resolved_db)
        if storage.conn.execute("SELECT COUNT(*) FROM source_documents").fetchone()[0] == 0:
            storage.load_seed_registry(SEED_JSON)

    ft_engine = FaultTreeEngine(storage)
    if not ft_engine.list_trees():
        for t in build_seed_fault_trees():
            ft_engine.register_tree(t)

    tool_registry = build_default_tool_registry()
    scenario_registry = ScenarioRegistry(SCENARIOS_YAML)
    mlx_registry = MLXModelRegistry()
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
    map_engine = OfflineMapEngine(store_path=maps_store_path)
    mbtiles_reader = MBTilesReader(maps_dir=ROOT / "dist" / "maps")
    zim_library = KiwixZimLibrary(zim_dir=ROOT / "dist" / "kiwix_zims")
    household_memory = EncryptedHouseholdMemory(storage)
    community_coord = CommunityCoordinator(store_path=community_store_path)
    diy_planner = OpenWorldDIYPlanner(storage)
    manual_importer = OfflineOEMManualImporter(storage)
    sub_verifier = SubstitutionVerifier()

    effective_lan_token = lan_token or (secrets.token_urlsafe(24) if allow_lan else None)

    app = FastAPI(
        title="AEGIS-M4 Offline Survival Intelligence System",
        version="1.0.0",
        docs_url=None,   # Disable Swagger external CDN assets
        redoc_url=None,  # Disable ReDoc external CDN assets
    )
    app.state.storage = storage
    app.state.allow_lan = allow_lan
    app.state.lan_token = effective_lan_token
    app.state.disable_llm = disable_llm

    import asyncio
    request_lock = asyncio.Lock()

    # Strict offline Content-Security-Policy header blocking ANY external origin
    @app.middleware("http")
    async def offline_csp_and_lan_guard(request: Request, call_next):
        client_host = request.client.host if request.client else "127.0.0.1"
        forwarded_client = request.headers.get("X-AEGIS-Simulated-Client")
        effective_host = forwarded_client or client_host
        is_local = effective_host in LOCALHOST_CLIENTS

        if not is_local:
            if not allow_lan:
                return JSONResponse(
                    status_code=403,
                    content={"detail": "LAN access is disabled. Server operates on 127.0.0.1 only unless explicitly opted in."},
                )
            token_hdr = request.headers.get("X-AEGIS-LAN-Token") or ""
            auth_hdr = request.headers.get("Authorization") or ""
            if auth_hdr.startswith("Bearer "):
                token_hdr = auth_hdr[7:].strip()
            if not effective_lan_token or not hmac.compare_digest(token_hdr, effective_lan_token):
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Authentication required for LAN clients (provide valid X-AEGIS-LAN-Token)."},
                )
            # Restrict sensitive write/inventory/community/memory/manual-import endpoints on LAN unless admin
            is_sensitive = (
                request.url.path.startswith("/api/inventory")
                or request.url.path.startswith("/api/community")
                or request.url.path.startswith("/api/memory")
                or request.url.path.startswith("/api/library/import-manual")
                or request.url.path.startswith("/api/library/sync-folder")
            ) and request.method != "GET"
            if is_sensitive and request.headers.get("X-AEGIS-LAN-Role") != "admin":
                return JSONResponse(
                    status_code=403,
                    content={"detail": "LAN clients have read-only reference access; admin role required for sensitive mutations."},
                )

        async with request_lock:
            response: Response = await call_next(request)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", response_class=HTMLResponse)
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    # --- 1. Emergency Dashboard (Zero-LLM) ---
    @app.get("/api/emergency/guides")
    def get_emergency_guides(lang: str = Query(default="en")) -> dict[str, Any]:
        return {
            "mode": "EMERGENCY_ZERO_LLM",
            "llm_required": False,
            "contacts": emergency_fallback.get_contacts(),
            "guides": emergency_fallback.list_guides(lang=lang),
        }

    # --- 2. Ask AEGIS (Evidence-Grounded Orchestrator) ---
    @app.post("/api/ask")
    def ask_aegis(payload: AskPayload) -> dict[str, Any]:
        profile = payload.profile
        if disable_llm and profile in (OperatingProfile.FULL, OperatingProfile.ECONOMY):
            profile = OperatingProfile.REFERENCE
        res = orchestrator.query(
            payload.query,
            profile=profile,
            user_role=payload.user_role,
            jurisdiction=payload.jurisdiction,
            language=payload.language,
            available_tools=payload.available_tools or inventory_mgr.available_tools_and_ppe(),
            domain_hint=payload.domain_hint,
            household_memory_context=household_memory.render_prompt_context(),
            zim_library=zim_library,
        )
        return {
            "profile_used": res.profile_used.value,
            "classification": res.triage.classification.value,
            "immediate_hazard": res.triage.immediate_hazard,
            "override_blocked": res.triage.override_blocked,
            "abstained": res.abstained,
            "llm_used": res.llm_used,
            "adapter_used": res.llm_metrics.adapter_used if res.llm_metrics else None,
            "fallback_triggered": res.fallback_triggered,
            "vector_index_degraded": res.vector_index_degraded,
            "answer_text": res.answer_text,
            "immediate_actions": res.triage.immediate_protective_actions,
            "stop_conditions": res.triage.stop_conditions,
            "missing_tools": res.triage.missing_critical_tools,
            "emergency_contacts": [c.model_dump() for c in res.triage.emergency_contacts],
            "citations": [c.model_dump(mode="json") for c in res.citations],
            "cited_passages": res.cited_passages,
            "reasoning_trace": res.reasoning_trace,
            "zim_hits": res.zim_hits,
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
    def search_library(q: str = Query(default=""), domain: str | None = Query(default=None)) -> dict[str, Any]:
        if not q.strip():
            rows = storage.conn.execute(
                """
                SELECT record_id FROM atomic_evidence
                WHERE is_test_fixture = 0 AND verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
                ORDER BY domain_id, record_id LIMIT 25
                """
            ).fetchall()
            hits = []
            for r in rows:
                rec = storage.get_record(r["record_id"])
                if rec:
                    hits.append({"record": rec.model_dump(mode="json"), "citation": storage.build_citation(rec).model_dump(mode="json")})
            return {"query": "", "count": len(hits), "results": hits}

        res = orchestrator.retriever.search(q, domain_id=domain, top_k=12)
        return {
            "query": q,
            "count": len(res.hits),
            "vector_index_degraded": res.vector_index_degraded,
            "results": [
                {
                    "record": h.record.model_dump(mode="json"),
                    "citation": h.citation.model_dump(mode="json"),
                    "exact_match": h.exact_match,
                    "score": h.rerank_score or h.rrf_score,
                }
                for h in res.hits
            ],
        }

    @app.get("/api/library/source/{doc_id}")
    def inspect_source_document(doc_id: str) -> dict[str, Any]:
        doc = storage.get_source_document(doc_id, include_fixtures=False)
        if not doc:
            raise HTTPException(status_code=404, detail=f"Verified source document '{doc_id}' not found")
        return doc.model_dump(mode="json")

    @app.post("/api/library/photo-inspect")
    async def inspect_local_photo(file: UploadFile = File(...)) -> dict[str, Any]:
        raw = await file.read()
        width, height, fmt = None, None, "unknown"
        try:
            from PIL import Image

            with Image.open(io.BytesIO(raw)) as img:
                width, height, fmt = img.size[0], img.size[1], img.format or "unknown"
        except Exception:
            pass
        return {
            "filename": file.filename,
            "bytes": len(raw),
            "format": fmt,
            "dimensions": {"width": width, "height": height},
            "status": "TENTATIVE_UNVERIFIED",
            "safety_notice": (
                "TENTATIVE VISUAL INPUT ONLY: Local photo inspection CANNOT confirm structural stability, "
                "wild mushroom/plant edibility, medical diagnosis, or electrical de-energization. "
                "Independent physical verification and authoritative documentation are mandatory."
            ),
        }

    @app.post("/api/library/import-manual")
    async def import_personal_oem_manual(
        file: UploadFile = File(...),
        title: str = Form(default=""),
        domain_id: str = Form(default="D12"),
        equipment_tag: str = Form(default=""),
    ) -> dict[str, Any]:
        raw = await file.read()
        try:
            rep = manual_importer.import_file_bytes(
                raw_bytes=raw,
                filename=file.filename or "manual.pdf",
                title=title or (file.filename or "User Personal File"),
                domain_id=domain_id,
                equipment_tag=equipment_tag,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {
            "doc_id": rep.doc_id,
            "title": rep.title,
            "domain_id": rep.domain_id,
            "file_format": rep.file_format,
            "sha256": rep.sha256,
            "pages_indexed": rep.pages_indexed,
            "pages_quarantined": rep.pages_quarantined,
            "license": rep.license,
        }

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

    # --- 6. Offline Maps (GeoJSON, GPX, Route Sheet) ---
    @app.get("/api/maps/geojson")
    def get_map_geojson() -> dict[str, Any]:
        return map_engine.to_geojson()

    @app.get("/api/maps/gpx")
    def export_map_gpx() -> PlainTextResponse:
        return PlainTextResponse(content=map_engine.export_gpx(), media_type="application/gpx+xml")

    @app.post("/api/maps/waypoints")
    def add_waypoint(wp: OfflineWaypoint) -> dict[str, Any]:
        saved = map_engine.upsert_waypoint(wp)
        return saved.model_dump(mode="json")

    @app.post("/api/maps/gpx/import")
    def import_map_gpx(payload: GPXImportPayload) -> dict[str, Any]:
        imported = map_engine.import_gpx(payload.gpx_xml)
        return {"imported_count": len(imported), "waypoints": [w.model_dump(mode="json") for w in imported]}

    @app.get("/api/maps/route")
    def get_route_sheet(origin: str = Query(...), dest: str = Query(...)) -> dict[str, Any]:
        try:
            return map_engine.compute_route_sheet(origin, dest)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=f"Unknown waypoint: {exc}") from exc

    @app.get("/api/maps/mbtiles")
    def list_offline_mbtiles() -> dict[str, Any]:
        return {"maps_dir": str(ROOT / "dist" / "maps"), "mbtiles": mbtiles_reader.list_mbtiles()}

    @app.get("/api/maps/tiles/{z}/{x}/{y}")
    def serve_offline_mbtile(z: int, x: int, y: int) -> Response:
        tile = mbtiles_reader.get_tile(z, x, y)
        if tile is None:
            raise HTTPException(status_code=404, detail="Offline MBTiles tile not provisioned for this zoom/coordinate")
        raw, mime = tile
        return Response(content=raw, media_type=mime)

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

    @app.get("/api/comms/check")
    def check_radio_freq(freq_mhz: float = Query(..., gt=0.0), amateur_license: bool = False) -> dict[str, Any]:
        return check_portugal_frequency_compliance(freq_mhz, has_amateur_license=amateur_license)

    # --- 9b. Domain 24 Community Recovery & Structured Engineering Reference Tables ---
    @app.get("/api/community/bundle")
    def get_community_bundle() -> dict[str, Any]:
        return community_coord.export_bundle()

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

    @app.get("/api/plans/printable", response_class=HTMLResponse)
    def printable_quick_reference(lang: str = Query(default="en")) -> HTMLResponse:
        guides = emergency_fallback.list_guides(lang=lang)
        contacts = emergency_fallback.get_contacts()
        blocks = []
        for g in guides:
            steps = "".join(f"<li>{s}</li>" for s in g["immediate_action"])
            stops = "".join(f"<li><strong>STOP:</strong> {s}</li>" for s in g["stop_conditions"])
            blocks.append(
                f"<section style='border:1px solid #222;padding:12px;margin-bottom:12px;page-break-inside:avoid;'>"
                f"<h2>[{g['safety_class']}] {g['title']} ({g['horizon']})</h2>"
                f"<ul>{steps}</ul><ul>{stops}</ul><small>Source: {g['source_citation']}</small></section>"
            )
        contact_rows = "".join(f"<li><strong>{c['number']}</strong> — {c['service']} ({c['scope']})</li>" for c in contacts)
        html = (
            "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<title>AEGIS-M4 Printable Emergency Quick-Reference</title>"
            "<style>body{font-family:-apple-system,sans-serif;max-width:820px;margin:24px auto;color:#111;line-height:1.45;}</style>"
            "</head><body><h1>AEGIS-M4 Offline Survival Quick-Reference Sheet</h1>"
            f"<h2>Portugal / EU Emergency Contacts</h2><ul>{contact_rows}</ul>"
            + "".join(blocks)
            + "</body></html>"
        )
        return HTMLResponse(content=html)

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
        return {
            "status": "OK",
            "offline_only": True,
            "lan_enabled": allow_lan,
            "llm_disabled": disable_llm,
            "deterministic_calculators_count": len(tool_registry.list_metadata()),
            "fault_trees_count": len([t for t in ft_engine.list_trees() if not t.is_reusable_subgraph]),
            "memory": mem.__dict__,
            "battery": batt,
            "models": [
                {
                    "model_id": m.model_id,
                    "profile": m.profile.value,
                    "cached_locally": m.is_locally_cached,
                    "quantization": m.quantization,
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
        }

    return app


def main() -> None:
    import uvicorn

    allow_lan = os.environ.get("AEGIS_ALLOW_LAN", "0") == "1"
    lan_token = os.environ.get("AEGIS_LAN_TOKEN")
    disable_llm = os.environ.get("AEGIS_DISABLE_LLM", "0") == "1"
    host = "0.0.0.0" if allow_lan else "127.0.0.1"
    port = int(os.environ.get("AEGIS_PORT", "8421"))

    app = create_app(allow_lan=allow_lan, lan_token=lan_token, disable_llm=disable_llm)
    if allow_lan:
        print(f"[AEGIS-M4 LAN OPT-IN] Binding {host}:{port} | Required X-AEGIS-LAN-Token: {app.state.lan_token}")
    else:
        print(f"[AEGIS-M4 LOCALHOST] Binding http://127.0.0.1:{port} (Zero External Network)")
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    main()
