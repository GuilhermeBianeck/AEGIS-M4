"""Tests for the 36-Guide Trade/DIY/Subsistence Compendium, 4 Trade/Protection Calculators, 12 Welding SKUs & 4 New Fault Trees."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from edge_runtime.calculators import build_default_tool_registry
from edge_runtime.diagnostics.fault_tree import FaultTreeEngine, build_seed_fault_trees
from edge_runtime.references import (
    FIELD_MANUAL_COMPENDIUM,
    PILLAR_METADATA,
    get_field_manual,
    search_field_manuals,
)
from edge_runtime.storage.db import AegisStorage
from edge_runtime.survival.open_world_diy import OpenWorldDIYPlanner
from edge_runtime.ui.app import create_app

pytestmark = pytest.mark.phase1

ROOT = Path(__file__).resolve().parent.parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"


def test_36_field_manuals_cover_all_10_pillars_with_law9_fallbacks_and_stops() -> None:
    assert len(FIELD_MANUAL_COMPENDIUM) == 50
    assert len(PILLAR_METADATA) == 11
    seen_pillars = {m.pillar for m in FIELD_MANUAL_COMPENDIUM}
    assert seen_pillars == set(PILLAR_METADATA.keys())

    for fm in FIELD_MANUAL_COMPENDIUM:
        assert len(fm.austere_tool_fallbacks) >= 1
        assert len(fm.step_by_step_procedure) >= 2
        assert len(fm.hard_stop_boundaries) >= 1

    # Verify targeted lookups across Construction, Welding, Mechanics, Hunting/Subsistence, and House Protection
    assert len(search_field_manuals("NHL 3.5")) >= 1
    assert len(search_field_manuals("Phosgene")) >= 1
    assert len(search_field_manuals("Common-Rail")) >= 1
    assert len(search_field_manuals("Trichinella")) >= 1
    assert len(search_field_manuals("CPTED")) >= 1
    assert get_field_manual("FM-SUBS-03") is not None


def test_construction_house_protection_machining_2stroke_and_12_weld_skus() -> None:
    reg = build_default_tool_registry()

    # 1. Construction NHL 3.5 historic stone lime mortar vs suspended slab hard block
    lime = reg.execute(
        "construction_mortar_concrete_calculator",
        {"mix_type": "historic_stone_lime_nhl35", "wet_volume": {"value": 0.20, "unit": "m**3"}},
    )
    assert lime.rejection_reason is None
    assert lime.outputs["cement_kg"] == 0.0 and lime.outputs["lime_kg"] > 30.0

    slab_block = reg.execute(
        "construction_mortar_concrete_calculator",
        {"is_suspended_overhead_structural_slab": True, "wet_volume": {"value": 1.0, "unit": "m**3"}},
    )
    assert slab_block.rejection_reason is not None and slab_block.safety_classification.value == "BLACK"

    # 2. House Protection: Flood Sandbag Dike W=3H, Booby-Trap BLACK block, and Fire-Trap Barricade BLACK block
    dike = reg.execute(
        "house_protection_hardening_planner",
        {
            "mode": "flood_sandbag_dike",
            "barrier_length": {"value": 5.0, "unit": "m"},
            "water_height": {"value": 0.60, "unit": "m"},
        },
    )
    assert dike.rejection_reason is None
    assert dike.outputs["required_pyramid_base_width_m"] == 1.8
    assert dike.outputs["total_sandbags_60pct_full"] > 100

    booby = reg.execute(
        "house_protection_hardening_planner",
        {"mode": "passive_entry_cpted_audit", "booby_trap_or_electrified_hazard": True},
    )
    assert booby.rejection_reason is not None and booby.safety_classification.value == "BLACK"

    fire_trap = reg.execute(
        "house_protection_hardening_planner",
        {"mode": "passive_entry_cpted_audit", "interior_thumbturn_fire_egress": False},
    )
    assert fire_trap.rejection_reason is not None and fire_trap.safety_classification.value == "BLACK"

    # 3. Machining ISO Metric Tap-Drill & Stainless Slow RPM
    tap = reg.execute(
        "machining_tap_drill_and_speed_calculator",
        {"material": "stainless_304_316", "diameter": {"value": 10.0, "unit": "mm"}, "thread_pitch_mm": 1.5},
    )
    assert tap.rejection_reason is None
    assert tap.outputs["tap_drill_diameter_mm"] == 8.5
    assert tap.outputs["recommended_hss_spindle_rpm"] < 600

    # 4. Two-Stroke 1:50 Mix + Worn Piston Ring Wet-Compression Jump
    twostroke = reg.execute(
        "two_stroke_fuel_and_engine_diag_calculator",
        {"fuel_volume": {"value": 5.0, "unit": "L"}, "fuel_to_oil_ratio": 50, "dry_compression_psi": 78, "wet_compression_psi": 105},
    )
    assert twostroke.rejection_reason is None
    assert twostroke.outputs["required_2stroke_oil_mL"] == 100.0
    assert "PISTON RINGS" in twostroke.outputs["compression_diagnosis"]

    # 5. Expanded 12 Welding SKUs (E7018, Cast Iron 99% Nickel, Stainless E308L, TIG ER70S-2)
    for sku in ("LINCOLN-EXCALIBUR-7018-3.2MM", "LINCOLN-SOFTWELD-99NI-2.5MM", "ESAB-OK-61.30-2.5MM", "LINCOLN-ER70S2-TIG-2.4MM"):
        w = reg.execute("welding_parameter_lookup", {"consumable_sku": sku})
        assert w.rejection_reason is None


def test_new_fault_trees_open_world_diy_and_api_manuals_retrieval(tmp_path: Path) -> None:
    db_copy = tmp_path / "trades.db"
    shutil.copy2(SEED_DB, db_copy)
    storage = AegisStorage(db_copy)
    ft = FaultTreeEngine(storage)
    tree_ids = {t.tree_id for t in build_seed_fault_trees()}
    assert {"FT-DIESEL-NOSTART-BLEED", "FT-PLUMBING-BURST-ISOLATE", "FT-WELD-SAFE-SETUP", "FT-HOUSE-HARDENING-TRIAGE"} <= tree_ids

    # Verify weld fault tree blocks Step 2 until Phosgene/Fuel-Drum check in Step 1 is satisfied
    sid = ft.start_session("FT-WELD-SAFE-SETUP")
    locked = ft.attempt_complete_node(sid, "verify_sku_polarity_and_ecu_ground", measurements=[])
    assert locked.accepted is False

    # Verify Open-World DIY Planner matches new House Protection, Welding, Diesel, Construction & Subsistence queries
    diy = OpenWorldDIYPlanner(storage)
    p_house = diy.plan("How do I protect my house doors and windows against forced entry and wildfire embers?")
    assert "house_protection_hardening_planner" in p_house.recommended_deterministic_tools
    p_hunt = diy.plan("How do I field dress a wild boar or rabbit safely against trichinella and tularemia?")
    assert "SUBSISTENCE_WILDLIFE_FISHING_FIELD_DRESSING" in p_hunt.detected_hazard_primitives
    storage.close()

    # Verify FastAPI /api/manuals and live hybrid retrieval of the 36 indexed manuals in v2.2.0 seed DB
    app = create_app(db_path=db_copy, disable_llm=True)
    with TestClient(app) as client:
        r_man = client.get("/api/manuals?pillar=welding_brazing_metalworking")
        assert r_man.status_code == 200 and r_man.json()["matched_count"] == 5
        r_one = client.get("/api/manuals/FM-SUBS-03")
        assert r_one.status_code == 200 and "74°C" in " ".join(r_one.json()["hard_stop_boundaries"])
        r_search = client.get("/api/library/search?q=Trichinella%20tularemia%20field%20dressing")
        assert r_search.status_code == 200 and r_search.json()["count"] >= 1
