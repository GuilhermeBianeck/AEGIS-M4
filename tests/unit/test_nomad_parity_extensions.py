"""Comprehensive tests for AEGIS-M4 Project NOMAD Parity & Superiority Extensions.

Covers:
  1. 6-category x 3-tier 45-ZIM Kiwix catalog & sanitized KB document collections.
  2. Bilingual 16-condition clinical spine, 4-drug safety comparator, and offline OpenFDA SPL gzipped JSON importer.
  3. Pure-Python ProtoMaps `.pmtiles` v3 binary archive builder & Hilbert directory tile reader.
  4. Deterministic EU868 / ANACOM LoRa & Meshtastic link-budget, Fresnel & radio-horizon calculator.
  5. Air-gapped CyberChef/IT-Tools equivalents (PBKDF2 + AES-256-GCM, SHA/BLAKE2b/HMAC, CIDR),
     Markdown Field Journal, 6 Survival Learning Tracks, and FastAPI + LAN RBAC enforcement.
"""

from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from edge_runtime.calculators import build_default_tool_registry
from edge_runtime.maps.offline_maps import PMTilesReader, build_pmtiles_v3_bytes, zxy_to_pmtiles_id
from edge_runtime.references import (
    BUILT_IN_MONOGRAPHS,
    CLINICAL_CONDITIONS_SPINE,
    KIWIX_CURATED_CATALOG,
    FormularyNavigator,
    build_catalog_status,
    select_catalog_resources,
)
from edge_runtime.security.cyber_tools import (
    analyze_bytes_integrity,
    calculate_ipv4_subnet,
    decrypt_offline_payload,
    encrypt_offline_payload,
    transform_data,
)
from edge_runtime.storage.db import AegisStorage
from edge_runtime.storage.user_manual_importer import OfflineOEMManualImporter, sanitize_collection_tag
from edge_runtime.ui.app import create_app

pytestmark = pytest.mark.phase1

ROOT = Path(__file__).resolve().parent.parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"


def test_kiwix_6_category_3_tier_catalog_and_kb_collections(tmp_path: Path) -> None:
    assert len(KIWIX_CURATED_CATALOG) == 45
    ess = select_catalog_resources(max_tier="essential")
    std = select_catalog_resources(max_tier="standard")
    comp = select_catalog_resources(max_tier="comprehensive")
    assert len(ess) < len(std) < len(comp) == 45
    pt_only = select_catalog_resources(language="pt")
    assert len(pt_only) >= 3

    fake_zim_dir = tmp_path / "zims"
    fake_zim_dir.mkdir()
    (fake_zim_dir / "wikem_en_all_nopic_2026-01.zim").write_bytes(b"ZIM")
    status = build_catalog_status(fake_zim_dir)
    assert status["installed_curated_zims"] == 1
    assert len(status["categories"]) == 6

    # KB Collection tag sanitization (blocks reserved internal eval tags)
    assert sanitize_collection_tag("  Energy ") == "energy"
    assert sanitize_collection_tag("__aegis_eval__") is None
    assert sanitize_collection_tag("__nomad_eval__") is None

    storage = AegisStorage(":memory:")
    importer = OfflineOEMManualImporter(storage)
    rep = importer.import_file_bytes(
        raw_bytes=b"# Solar 48V MPPT Notes\nVerify cold temperature Voc stays strictly below 250V DC maximum rating.",
        filename="mppt_notes.md",
        title="MPPT Field Notes",
        domain_id="D09",
        collection_tag="Energy",
    )
    assert rep.collection_tag == "energy"
    cols = importer.list_collections()
    assert cols["collection_counts"]["energy"] == 1  # type: ignore[index]


def test_clinical_condition_spine_drug_comparator_and_offline_openfda(tmp_path: Path) -> None:
    storage = AegisStorage(tmp_path / "clin.db")
    nav = FormularyNavigator(storage.conn)

    assert len(CLINICAL_CONDITIONS_SPINE) == 18
    assert len(BUILT_IN_MONOGRAPHS) == 21

    fever = nav.get_condition_detail("fever-and-acute-pain")
    assert fever is not None
    assert all(m["autonomous_dosing_allowed"] is False for m in fever["verified_reference_monographs"])

    cmp_res = nav.compare_drugs(["paracetamol", "ibuprofen", "acetylsalicylic_acid"])
    assert cmp_res["compared_count"] == 3
    diffs_blob = " ".join(cmp_res["critical_safety_differentials"])
    assert "NSAID" in diffs_blob and "REYE" in diffs_blob.upper() and "LETHAL to cats" in diffs_blob
    assert "NEVER establishes that these medications are safe to combine" in diffs_blob

    # Offline OpenFDA gzipped JSON bulk import + collapsed brand/generic search by name AND indication
    openfda_sample = {
        "results": [
            {
                "id": "spl-001",
                "effective_time": "20260115",
                "openfda": {"brand_name": ["ElectrolytePlus"], "generic_name": ["ORAL ELECTROLYTE POWDER"], "route": ["ORAL"], "product_type": ["HUMAN OTC DRUG"]},
                "indications_and_usage": ["For prevention of dehydration due to diarrhea and heat sweat loss."],
                "warnings": ["Consult a doctor if vomiting persists beyond 24 hours."],
            },
            {
                "id": "spl-002",
                "effective_time": "20260201",
                "openfda": {"brand_name": ["ElectrolytePlus"], "generic_name": ["ORAL ELECTROLYTE POWDER"], "route": ["ORAL"], "product_type": ["HUMAN OTC DRUG"]},
                "indications_and_usage": ["For prevention of dehydration due to diarrhea and heat sweat loss."],
                "warnings": ["Duplicate package size entry — must collapse in search."],
            },
        ]
    }
    gz_bytes = gzip.compress(json.dumps(openfda_sample).encode("utf-8"))
    imp = nav.import_openfda_json_bytes(gz_bytes, filename="drug-label-0001.json.gz")
    assert imp["ingested_count"] == 2

    by_name = nav.search_drugs("ElectrolytePlus", scope="name")
    assert len(by_name["openfda_imported_results"]) == 1
    assert by_name["openfda_imported_results"][0]["collapsed_label_count"] == 2

    by_ind = nav.search_drugs("dehydration", scope="indication")
    assert len(by_ind["openfda_imported_results"]) == 1


def test_pure_python_pmtiles_v3_archive_builder_and_reader(tmp_path: Path) -> None:
    assert zxy_to_pmtiles_id(0, 0, 0) == 0
    assert zxy_to_pmtiles_id(1, 0, 0) == 1

    maps_dir = tmp_path / "maps"
    maps_dir.mkdir()
    sample_tiles = {
        (0, 0, 0): b"\x89PNG-WORLD-Z0",
        (9, 242, 195): b"\x89PNG-LISBOA-Z9",
        (12, 1943, 1564): b"\x89PNG-COIMBRA-Z12",
    }
    pm_bytes = build_pmtiles_v3_bytes(
        sample_tiles,
        tile_type=2,
        compress_tiles_gzip=True,
        metadata={"name": "Portugal Continental Test Pack", "vintage": "2026-01"},
    )
    (maps_dir / "portugal_test.pmtiles").write_bytes(pm_bytes)

    reader = PMTilesReader(maps_dir=maps_dir)
    archives = reader.list_pmtiles()
    assert len(archives) == 1
    assert archives[0]["min_zoom"] == 0 and archives[0]["max_zoom"] == 12
    assert archives[0]["metadata"]["name"] == "Portugal Continental Test Pack"

    hit = reader.get_tile(9, 242, 195)
    assert hit is not None
    assert hit[0] == b"\x89PNG-LISBOA-Z9"
    assert hit[1] == "image/png"
    assert reader.get_tile(9, 100, 100) is None


def test_lora_meshtastic_link_budget_calculator() -> None:
    reg = build_default_tool_registry()

    # 1. Valid Portugal/EU EU_868 elevated link
    ok = reg.execute(
        "lora_mesh_link_calculator",
        {
            "region": "EU_868",
            "modem_preset": "LONG_FAST",
            "terrain": "light_rural_trees",
            "distance": {"value": 8.5, "unit": "km"},
            "tx_height": {"value": 6.0, "unit": "m"},
            "rx_height": {"value": 18.0, "unit": "m"},
        },
    )
    assert ok.rejection_reason is None
    assert ok.outputs["within_radio_horizon"] is True
    assert ok.outputs["net_link_margin_db"] > 14.0

    # 2. Reject illegal >27 dBm power in EU_868
    illegal = reg.execute(
        "lora_mesh_link_calculator",
        {
            "region": "EU_868",
            "tx_power_dbm": 30.0,
            "distance": {"value": 5.0, "unit": "km"},
            "tx_height": {"value": 4.0, "unit": "m"},
            "rx_height": {"value": 4.0, "unit": "m"},
        },
    )
    assert illegal.rejection_reason is not None and "exceeds legal maximum" in illegal.rejection_reason


def test_cyber_tools_field_journal_learning_tracks_and_fastapi_routes(tmp_path: Path) -> None:
    # 1. Offline Cyber tools (PBKDF2 + AES-256-GCM, Gzip+Base64, CIDR, Entropy)
    b64 = transform_data("gzip_base64_compress", "AEGIS-M4 Offline Survival Payload")
    dec = transform_data("gzip_base64_decompress", b64["output"])
    assert dec["output"] == "AEGIS-M4 Offline Survival Payload"

    enc = encrypt_offline_payload("Well pump spare capacitor: 25 uF 450V AC", "strong-offline-passphrase", iterations=20_000)
    assert decrypt_offline_payload(enc["serialized"], "strong-offline-passphrase") == "Well pump spare capacitor: 25 uF 450V AC"
    with pytest.raises(Exception):
        decrypt_offline_payload(enc["serialized"], "wrong-passphrase-123")

    sub = calculate_ipv4_subnet("192.168.88.0/24")
    assert sub["usable_hosts"] == 254 and sub["is_private_rfc1918"] is True
    ent = analyze_bytes_integrity(b"abc123")
    assert len(ent["sha256"]) == 64

    # 2. Full FastAPI integration + PMTiles tile serving + LAN RBAC protection
    db_copy = tmp_path / "app.db"
    shutil.copy2(SEED_DB, db_copy)
    maps_dir = tmp_path / "maps"
    maps_dir.mkdir()
    (maps_dir / "pt.pmtiles").write_bytes(build_pmtiles_v3_bytes({(4, 7, 6): b"MVT-PT-TILE"}, tile_type=1))

    app = create_app(
        db_path=db_copy,
        allow_lan=True,
        lan_token="lan-tok-999",
        disable_llm=True,
        maps_dir_path=maps_dir,
    )
    with TestClient(app) as client:
        assert client.get("/api/clinical/conditions").json()["count"] == 18
        assert client.get("/api/clinical/conditions/acute-diarrhea-dehydration").status_code == 200
        cmp_r = client.post("/api/clinical/drugs/compare", json={"drug_ids": ["paracetamol", "ibuprofen"]})
        assert cmp_r.status_code == 200 and cmp_r.json()["compared_count"] == 2

        assert client.get("/api/library/zim/catalog").json()["total_curated_zims"] == 45
        assert len(client.get("/api/library/collections").json()["starter_collections"]) == 10
        assert client.get("/api/comms/meshtastic").status_code == 200

        tile_r = client.get("/api/maps/tiles/4/7/6")
        assert tile_r.status_code == 200 and tile_r.content == b"MVT-PT-TILE"

        # Journal write + Markdown export + Learning Track quiz grading
        j_post = client.post(
            "/api/journal",
            json={"title": "Cistern Check", "body_markdown": "Free chlorine residual = 0.4 mg/L.", "tags": ["water"], "pinned": True},
        )
        assert j_post.status_code == 200
        assert "Cistern Check" in client.get("/api/journal/export.md").text

        tracks = client.get("/api/learning/tracks").json()["tracks"]
        assert len(tracks) == 6
        quiz_r = client.post(
            "/api/learning/tracks/track-01-blackout-wash/quiz",
            json={"answers": {"Q1-1": 1, "Q1-2": 1}},
        )
        assert quiz_r.status_code == 200 and quiz_r.json()["passed"] is True

        # Non-admin LAN client MUST be blocked (403) from writing to /api/journal (unlike unauthenticated Project NOMAD!)
        lan_ro = {"X-AEGIS-Simulated-Client": "192.168.1.77", "X-AEGIS-LAN-Token": "lan-tok-999"}
        assert client.get("/api/clinical/conditions", headers=lan_ro).status_code == 200
        assert client.post("/api/journal", headers=lan_ro, json={"title": "Blocked", "body_markdown": "x"}).status_code == 403
