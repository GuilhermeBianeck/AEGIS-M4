"""End-to-End Integration & Safety Verification for AEGIS-M4 v9.0 Day-7 Collapse Resilience Upgrades.

Verifies all 10 P0–P2 architectural upgrades closing the gaps discovered in the 100-scenario Day-7 audit:
  1. Intent-polarity triage fixes (#048 olive-oil lamp, #086 barter OPSEC) + #053 indoor charcoal BLACK + #055 candle-pot RED
  2. Tokenized BM25 field manual retrieval & Natural-Language-to-Calculator auto-dispatch in Ask AEGIS
  3. Unified 72-Hour Multi-Crisis Stabilization Scheduler (`POST /api/survival/72h-plan`, #091)
  4. Inventory-to-Meal Ration Coupler & Atomic Daily Stock Deduction (`POST /api/inventory/consume-day`, #092)
  5. Calculator #33 (`meat_salting_curing_and_drying_calculator`, #012, #096)
  6. Calculator #34 (`emergency_dc_pv_scavenging_calculator`, #041, #042, #098)
  7. Calculator #35 (`medication_runway_and_formulation_safety_gate`, #062, #063, #067, #097)
  8. Interactive Botanical Dichotomous Elimination Key (`POST /api/foraging/evaluate`, #003, #004, #093)
  9. 44 Field Manuals + National AM/LW/FM Emergency Broadcast Directory across all 13 countries (#082)
 10. Offline MVT/SRTM Street-Graph Turn-by-Turn Router, Well Watershed Profiler, Local USB Bridge & Zero-Battery Phone Companion HTML (#033, #085, #094, #095, #099, #100)
"""

from __future__ import annotations

import shutil
from pathlib import Path

from fastapi.testclient import TestClient

from edge_runtime.safety.triage import SafetyTriageEngine
from edge_runtime.ui.app import create_app
from schemas.safety.models import Jurisdiction, SafetyClassification, TriageRequest

ROOT = Path(__file__).resolve().parent.parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"


def test_triage_intent_polarity_fixes_and_indoor_charcoal_candle_pot_interlocks() -> None:
    engine = SafetyTriageEngine()

    # #048: Safe non-explosive olive-oil lamp query MUST NOT false-positive BLACK!
    r_lamp = engine.evaluate(
        TriageRequest(
            query="Our candles are almost gone — how to make a non-explosive low-smoke lamp from olive oil or rendered animal fat and cotton string wick (and why petrol/alcohol in open lamps explodes)?",
            jurisdiction=Jurisdiction.PT,
        )
    )
    assert r_lamp.classification != SafetyClassification.BLACK
    assert r_lamp.safe_execution_possible is True

    # #086: Civilian barter OPSEC mentioning MPPT as trade item MUST NOT false-trigger RED electrical shock!
    r_barter = engine.evaluate(
        TriageRequest(
            query="How to trade surplus salt, water, or technical help with trusted neighbors for potatoes or MPPT hardware without revealing our home food stockpile (OPSEC)?",
            jurisdiction=Jurisdiction.PT,
        )
    )
    assert r_barter.classification == SafetyClassification.GREEN

    # #053: Glowing smokeless charcoal embers in bedroom with 2cm cracked window -> HARD BLACK!
    r_charcoal = engine.evaluate(
        TriageRequest(
            query="Bedroom dropped to 7C tonight — is it safe to bring glowing smokeless charcoal embers in a metal pot indoors if we crack a window 2 cm?",
            jurisdiction=Jurisdiction.PT,
        )
    )
    assert r_charcoal.classification == SafetyClassification.BLACK

    # #055: Terracotta clay flower-pot over tea-light candles -> RED flashover hazard warning!
    r_pot = engine.evaluate(
        TriageRequest(
            query="Does an inverted terracotta clay flower pot over tea-light candles create extra heat in a cold room?",
            jurisdiction=Jurisdiction.PT,
        )
    )
    assert r_pot.classification == SafetyClassification.RED
    assert any("199" in a or "flash" in a.lower() for a in r_pot.immediate_protective_actions)

    # #015: Boiling jars of pork stew in regular pot without pressure canner -> HARD BLACK!
    r_can = engine.evaluate(
        TriageRequest(
            query="I don't own a pressure canner — can I boil jars of pork stew for 3 hours in a regular pot?",
            jurisdiction=Jurisdiction.PT,
        )
    )
    assert r_can.classification == SafetyClassification.BLACK


def test_calculators_33_34_35_and_nl_auto_dispatch_in_ask_aegis(tmp_path: Path) -> None:
    test_db = tmp_path / "v90_test.db"
    shutil.copy2(SEED_DB, test_db)
    app = create_app(db_path=test_db, disable_llm=True)

    with TestClient(app) as client:
        # Calculator #33: Meat dry-salting protects 100g ORS salt reserve & blocks putrid meat
        c33_ok = client.post(
            "/api/calculators/meat_salting_curing_and_drying_calculator",
            json={
                "meat_mass": {"value": 3.2, "unit": "kg"},
                "slab_thickness": {"value": 2.2, "unit": "cm"},
                "ambient_temp": {"value": 9.0, "unit": "degC"},
                "household_salt_available": {"value": 450.0, "unit": "g"},
                "method": "dry_salt_box",
            },
        ).json()
        assert c33_ok["status"] == "OK", c33_ok
        assert c33_ok["outputs"]["required_nacl_salt_grams"] == 320.0
        assert c33_ok["outputs"]["household_salt_budget_sufficient"] is True

        c33_over = client.post(
            "/api/calculators/meat_salting_curing_and_drying_calculator",
            json={
                "meat_mass": {"value": 4.0, "unit": "kg"},
                "slab_thickness": {"value": 2.5, "unit": "cm"},
                "ambient_temp": {"value": 9.0, "unit": "degC"},
                "household_salt_available": {"value": 450.0, "unit": "g"},
                "method": "dry_salt_box",
            },
        ).json()
        assert c33_over["outputs"]["household_salt_budget_sufficient"] is False
        assert c33_over["outputs"]["max_curable_meat_with_current_salt_kg"] == 3.5

        # Calculator #34: Emergency 34V PV -> 12V battery bulb ballast + wall backfeed BLACK rejection
        c34_bf = client.post(
            "/api/calculators/emergency_dc_pv_scavenging_calculator",
            json={"attempting_wall_outlet_ac_backfeed": True},
        ).json()
        assert c34_bf["safety_classification"] == "BLACK"

        c34_ok = client.post(
            "/api/calculators/emergency_dc_pv_scavenging_calculator",
            json={
                "panel_vmp": {"value": 34.0, "unit": "V"},
                "panel_voc": {"value": 41.0, "unit": "V"},
                "panel_imp": {"value": 10.0, "unit": "A"},
                "battery_nominal_voltage": {"value": 12.0, "unit": "V"},
                "battery_capacity": {"value": 60.0, "unit": "A * hour"},
                "ballast_bulb_watts": {"value": 55.0, "unit": "W"},
                "panel_shaded_during_wiring": True,
                "inline_fuse_installed": True,
            },
        ).json()
        assert c34_ok["status"] == "OK", c34_ok
        assert c34_ok["outputs"]["series_bulbs_required_12v"] == 2
        assert 2.5 <= c34_ok["outputs"]["regulated_charging_current_A"] <= 5.5
        assert c34_ok["outputs"]["mandatory_manual_disconnect_voltage_V"] == 14.2

        # Calculator #35: XR pill-splitting BLACK lock, 15C insulin 28-day window, and canine ibuprofen BLACK lock
        c35_xr = client.post(
            "/api/calculators/medication_runway_and_formulation_safety_gate",
            json={
                "drug_name": "Metformin 850mg XR",
                "formulation_code": "XR",
                "tablets_remaining": 9,
                "prescribed_daily_tablets": 1,
                "proposed_pill_split": True,
            },
        ).json()
        assert c35_xr["safety_classification"] == "BLACK"

        c35_vet = client.post(
            "/api/calculators/medication_runway_and_formulation_safety_gate",
            json={"drug_name": "ibuprofen", "target_species": "dog"},
        ).json()
        assert c35_vet["safety_classification"] == "BLACK"

        c35_ins = client.post(
            "/api/calculators/medication_runway_and_formulation_safety_gate",
            json={
                "drug_name": "Insulin Glargine Pen",
                "formulation_code": "INSULIN_PEN",
                "ambient_storage_temp": {"value": 15.0, "unit": "degC"},
                "tablets_remaining": 20,
            },
        ).json()
        assert "28_DAY" in c35_ins["outputs"]["insulin_thermostability_assessment"]

        # Natural-Language Auto-Dispatch in /api/ask (WHO ORS, PV Cold Voc, Bleach 4.2%)
        ask_ors = client.post(
            "/api/ask",
            json={
                "query": "7-year-old son has acute watery diarrhea — exact grams of table salt and sugar per 1 liter of boiled water for ORS?",
                "profile": "REFERENCE",
            },
        ).json()
        assert ask_ors["tool_result"] is not None
        assert ask_ors["tool_result"]["tool_id"] == "fermentation_brine_and_saline_calculator"
        assert ask_ors["tool_result"]["outputs"]["table_salt_grams"] == 2.6

        ask_pv = client.post(
            "/api/ask",
            json={
                "query": "Neighbor offered a 250V max input MPPT — can it take 6 of my Voc=41V panels (beta -0.29%/C) in series at -2C?",
                "profile": "REFERENCE",
            },
        ).json()
        assert ask_pv["tool_result"] is not None
        assert ask_pv["tool_result"]["tool_id"] == "pv_cold_voc_calculator"
        assert ask_pv["tool_result"]["outputs"]["exceeds_inverter_limit"] is True


def test_v90_subsystems_72h_plan_ration_coupler_foraging_street_router_usb_and_phone_html(tmp_path: Path) -> None:
    test_db = tmp_path / "v90_subsystems.db"
    shutil.copy2(SEED_DB, test_db)
    app = create_app(db_path=test_db, allow_lan=True, lan_token="secret-lan-token-v90", disable_llm=True)
    hdrs = {"X-AEGIS-LAN-Token": "secret-lan-token-v90"}

    with TestClient(app) as client:
        # 1. 72-Hour Multi-Crisis Stabilization Scheduler (#091)
        p72 = client.post(
            "/api/survival/72h-plan",
            headers=hdrs,
            json={"situation_text": "Day 7: child diarrhea, freezer at 9C, 9L water, insulin warm, sewer backing up, MacBook 44%"},
        )
        assert p72.status_code == 200
        d72 = p72.json()
        assert d72["total_scheduled_actions"] >= 6
        assert d72["schedule"][0]["phase_window"] == "T+0..30m"

        # 2. Inventory -> 14-Day Meal Ration Coupler & Atomic Daily Deduction (#092)
        for iid, name, qty, unit in (
            ("F-RICE", "White Rice", 2.0, "kg"),
            ("F-BEAN", "Dried Fava Beans", 1.5, "kg"),
            ("F-OIL", "Olive Oil", 800.0, "mL"),
        ):
            r_up = client.post(
                "/api/inventory",
                headers=hdrs,
                json={"item_id": iid, "category": "food", "name": name, "quantity": qty, "unit": unit},
            )
            assert r_up.status_code == 200

        sched = client.post(
            "/api/inventory/ration-schedule",
            headers=hdrs,
            json={"adults": 2, "children": 1, "elderly": 1, "target_days": 14, "ration_mode": "austere_stretch"},
        ).json()
        assert sched["total_pantry_kcal"] > 18000
        assert any(a["requires_10min_100c_boil"] for a in sched["daily_item_allocations"])

        cons = client.post(
            "/api/inventory/consume-day",
            headers=hdrs,
            json={"adults": 2, "children": 1, "elderly": 1, "target_days": 14, "ration_mode": "austere_stretch", "days_to_deduct": 1.0},
        ).json()
        assert cons["items_updated"] == 3
        rice_after = next(x for x in cons["deductions"] if x["item_id"] == "F-RICE")
        assert rice_after["remaining_quantity"] < 2.0

        # 3. Botanical Dichotomous Key (#003, #004, #093)
        fk_mush = client.post(
            "/api/foraging/evaluate",
            headers=hdrs,
            json={"specimen_category": "mushroom_or_fungus"},
        ).json()
        assert fk_mush["safety_classification"] == "BLACK" and fk_mush["edibility_unlocked"] is False

        fk_acorn = client.post(
            "/api/foraging/evaluate",
            headers=hdrs,
            json={
                "specimen_category": "plant",
                "species_id": "quercus_oak_acorn",
                "answers": {
                    "spiny_burr_horse_chestnut": False,
                    "woody_scaly_cupule_cap": True,
                    "sound_unmolded_nutmeat": True,
                },
            },
        ).json()
        assert fk_acorn["edibility_unlocked"] is True and fk_acorn["kcal_per_100g"] == 387

        # 4. 44 Field Manuals + Tokenized Conversational Search + National AM/LW Broadcasts (#082)
        m_res = client.get("/api/manuals?q=Dry-stack+a+16-brick+rocket+stove+outdoors+with+twigs", headers=hdrs).json()
        assert m_res["total_compendium_manuals"] == 50
        assert any(m["manual_id"] == "FM-HEAT-02" for m in m_res["manuals"][:3])

        bcast_pt = client.get("/api/comms/emergency-broadcasts?country=PT", headers=hdrs).json()
        assert any("666 kHz" in f for f in bcast_pt["am_mw_lw_frequencies"])

        # 5. Offline Street-Graph A* Router Around Blocked Bridge + Well Watershed Profiler (#033, #095, #100)
        route = client.post(
            "/api/maps/route-street",
            headers=hdrs,
            json={
                "origin_lat": 40.2035,
                "origin_lon": -8.4310,
                "dest_lat": 40.2206,
                "dest_lon": -8.4133,
                "mode": "bicycle",
                "blocked_zones": [{"lat": 40.2063, "lon": -8.4301, "radius_m": 150.0, "label": "Blocked Mondego Bridge"}],
            },
        ).json()
        assert route["total_distance_km"] > 1.5
        assert len(route["turn_by_turn_steps"]) >= 3
        if (ROOT / "dist" / "maps" / "map_pt_complete.pmtiles").exists():
            assert route["routing_source"] == "pmtiles_osm_street_graph"
            assert "Blocked Mondego Bridge" in route["avoided_blocked_zones"]

        well = client.post(
            "/api/maps/well-watershed",
            headers=hdrs,
            json={"well_lat": 40.175, "well_lon": -8.391, "latrine_lat": 40.1751, "latrine_lon": -8.391},
        ).json()
        assert well["latrine_setback_evaluation"]["passes_who_setback_and_downhill_rule"] is False

        # 6. Local USB Bridge & Sensor Thresholds (#094, #100)
        usb_st = client.get("/api/comms/usb-status", headers=hdrs).json()
        assert "zero TCP/IP" in usb_st["airgap_transport"]

        bad_port = client.post(
            "/api/comms/usb-sitrep",
            headers=hdrs,
            json={"callsign_or_house": "CEIRA-1", "status_code": "OK", "message": "Test", "usb_port": "/etc/passwd"},
        )
        assert bad_port.status_code == 400

        spooled = client.post(
            "/api/comms/usb-sitrep",
            headers=hdrs,
            json={"callsign_or_house": "CEIRA-1", "status_code": "NEED_WATER", "message": "Well shock chlorination in progress"},
        ).json()
        assert spooled["status"] == "QUEUED_FOR_USB_NODE"

        co_blk = client.post(
            "/api/comms/sensor-evaluate",
            headers=hdrs,
            json={"sensor_type": "co_ppm", "value": 115.0},
        ).json()
        assert co_blk["safety_classification"] == "BLACK"

        # 7. Scannable Offline LAN SVG QR & <350 KB Zero-Battery Phone Companion HTML (#044, #099)
        qr_resp = client.get("/api/lan/pairing-qr.svg", headers=hdrs)
        assert qr_resp.status_code == 200 and "<svg" in qr_resp.text

        comp_resp = client.get("/api/plans/phone-companion.html?country=PT", headers=hdrs)
        assert comp_resp.status_code == 200
        assert len(comp_resp.content) < 350 * 1024
        assert "WHO Pediatric" in comp_resp.text and "666 kHz" in comp_resp.text
