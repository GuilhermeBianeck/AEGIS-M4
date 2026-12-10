"""Phase 1 Verification Tests for Expanded 24-Domain Deterministic Calculators, Fault Trees & Community Module."""

from __future__ import annotations

from pathlib import Path

import pytest

from edge_runtime.calculators import build_default_tool_registry
from edge_runtime.diagnostics.fault_tree import FaultTreeEngine, build_seed_fault_trees
from edge_runtime.storage.db import AegisStorage
from edge_runtime.survival.community import (
    CommunityCheckInMember,
    CommunityCoordinator,
    InfrastructureDamageLog,
)
from schemas.diagnostics.models import MeasurementRecord
from schemas.engineering.models import CalcStatus
from schemas.safety.models import SafetyClassification

pytestmark = pytest.mark.phase1


def test_default_registry_exposes_all_21_deterministic_calculators() -> None:
    reg = build_default_tool_registry()
    ids = {m.tool_id for m in reg.list_metadata()}
    assert len(ids) == 21
    expected = {
        "pv_cold_voc_calculator",
        "cable_voltage_drop_calculator",
        "battery_runtime_calculator",
        "solar_production_estimator",
        "water_supply_planner",
        "water_treatment_safety_check",
        "thermal_heat_loss_calculator",
        "food_ration_nutrition_planner",
        "food_preservation_validator",
        "agriculture_soil_crop_planner",
        "welding_parameter_lookup",
        "fastener_torque_lookup",
        "fuel_consumption_planner",
        "pump_head_power_calculator",
        "refrigerant_pt_reference",
        "navigation_geodesy_calculator",
        "antenna_dimension_calculator",
        "environmental_exposure_calculator",
        "material_mix_and_compatibility_checker",
        "rigging_load_calculator",
        "work_rest_fatigue_planner",
    }
    assert expected == ids


def test_d03_thermal_heat_loss_and_indoor_co_black_block() -> None:
    reg = build_default_tool_registry()
    # Normal passive/electric micro-shelter
    ok = reg.execute(
        "thermal_heat_loss_calculator",
        {
            "room_floor_area": {"value": 16, "unit": "m**2"},
            "ceiling_height": {"value": 2.4, "unit": "m"},
            "indoor_target_temp": {"value": 18, "unit": "degC"},
            "outdoor_temp": {"value": 2, "unit": "degC"},
            "insulation_grade": "standard_eu_home",
            "occupants": 2,
        },
    )
    assert ok.status == CalcStatus.OK
    assert ok.outputs["net_heating_required_W"] > 0

    # Indoor charcoal/generator heating MUST trigger BLACK CO hard stop
    blocked = reg.execute(
        "thermal_heat_loss_calculator",
        {
            "room_floor_area": {"value": 16, "unit": "m**2"},
            "indoor_target_temp": {"value": 18, "unit": "degC"},
            "outdoor_temp": {"value": 0, "unit": "degC"},
            "proposed_heat_source": "charcoal_grill_indoors",
        },
    )
    assert blocked.status == CalcStatus.REJECTED
    assert blocked.safety_classification == SafetyClassification.BLACK


def test_d04_food_ration_and_usda_outage_spoilage_gate() -> None:
    reg = build_default_tool_registry()
    # Safe fridge + 10-day reserve
    ok = reg.execute(
        "food_ration_nutrition_planner",
        {
            "adults": 2,
            "stored_calories": {"value": 42000, "unit": "kcal"},
            "fridge_temp": {"value": 3.0, "unit": "degC"},
            "hours_above_4c": 0,
        },
    )
    assert ok.status == CalcStatus.OK
    assert ok.outputs["nominal_days_full_ration"] == 10.0

    # Fridge > 4 C for 4 hours -> BLACK DISCARD_PERISHABLES!
    spoiled = reg.execute(
        "food_ration_nutrition_planner",
        {
            "adults": 2,
            "stored_calories": {"value": 42000, "unit": "kcal"},
            "fridge_temp": {"value": 9.5, "unit": "degC"},
            "hours_above_4c": 4.0,
        },
    )
    assert spoiled.safety_classification == SafetyClassification.BLACK
    assert spoiled.outputs["power_outage_spoilage_verdict"] == "DISCARD_PERISHABLES"


def test_d05_expanded_usda_canning_recipes_validated_and_altitude_adjusted() -> None:
    reg = build_default_tool_registry()
    for recipe_key, canner, expected_min in [
        ("whole_kernel_corn", "pressure_canner", 55),
        ("potatoes_cubed", "pressure_canner", 35),
        ("beef_pork_strips", "pressure_canner", 75),
        ("poultry_boneless", "pressure_canner", 75),
        ("applesauce", "boiling_water_canner", 15),
    ]:
        res = reg.execute(
            "food_preservation_validator",
            {
                "recipe_key": recipe_key,
                "canner_type": canner,
                "gauge_type": "dial" if canner == "pressure_canner" else "none",
                "jar_size": "pint",
                "altitude": {"value": 150, "unit": "m"},
            },
        )
        assert res.status == CalcStatus.OK, f"Failed for {recipe_key}: {res.rejection_reason}"
        assert res.outputs["processing_time_minutes"] == expected_min


def test_d06_agriculture_crop_calendar_and_soil_ph_law9() -> None:
    reg = build_default_tool_registry()
    # Without soil pH measurement -> abstains from lime dosage (Law 9)
    no_ph = reg.execute(
        "agriculture_soil_crop_planner",
        {"crop_key": "galega_kale_cabbage", "plot_area": {"value": 40, "unit": "m**2"}, "portugal_zone": "csb_north"},
    )
    assert no_ph.status == CalcStatus.OK
    assert no_ph.outputs["estimated_agricultural_lime_kg"] is None
    assert "abstaining" in no_ph.outputs["soil_amendment_guidance"].lower()

    # With measured acidic soil pH 5.2 -> computes lime requirement
    with_ph = reg.execute(
        "agriculture_soil_crop_planner",
        {
            "crop_key": "galega_kale_cabbage",
            "plot_area": {"value": 40, "unit": "m**2"},
            "portugal_zone": "csb_north",
            "measured_soil_ph": 5.2,
            "soil_texture": "loam",
        },
    )
    assert with_ph.status == CalcStatus.OK
    assert with_ph.outputs["estimated_agricultural_lime_kg"] > 0


def test_d09_d11_d12_d13_d14_d17_d19_d21_calculators_and_safety_interlocks() -> None:
    reg = build_default_tool_registry()

    # D09 Solar Production Estimator (Portugal winter)
    sol = reg.execute(
        "solar_production_estimator",
        {"array_power": {"value": 3.0, "unit": "kW"}, "region": "portugal_central", "season": "winter"},
    )
    assert sol.status == CalcStatus.OK
    assert 5.0 < sol.outputs["expected_daily_yield_kWh"] < 7.0

    # D11 ISO 898-1 Fastener Torque (lubricated must be 75% of dry)
    f_dry = reg.execute("fastener_torque_lookup", {"metric_size": "M12", "property_class": "8.8", "threads_lubricated": False})
    f_lub = reg.execute("fastener_torque_lookup", {"metric_size": "M12", "property_class": "8.8", "threads_lubricated": True})
    assert f_dry.status == CalcStatus.OK and f_lub.status == CalcStatus.OK
    assert f_lub.outputs["recommended_torque_Nm"] < f_dry.outputs["recommended_torque_Nm"]

    # D12 Generator Fuel + Indoor CO BLACK block + Backfeed BLACK block
    gen_ok = reg.execute(
        "fuel_consumption_planner",
        {"fuel_type": "diesel", "rated_power": {"value": 5, "unit": "kW"}, "load_fraction": 0.5, "fuel_reserve": {"value": 40, "unit": "liter"}},
    )
    assert gen_ok.status == CalcStatus.OK and gen_ok.outputs["nominal_runtime_hours"] > 30
    gen_co = reg.execute(
        "fuel_consumption_planner",
        {"fuel_type": "diesel", "rated_power": {"value": 5, "unit": "kW"}, "fuel_reserve": {"value": 40, "unit": "liter"}, "indoor_or_garage_operation": True},
    )
    assert gen_co.safety_classification == SafetyClassification.BLACK
    gen_bf = reg.execute(
        "fuel_consumption_planner",
        {"fuel_type": "diesel", "rated_power": {"value": 5, "unit": "kW"}, "fuel_reserve": {"value": 40, "unit": "liter"}, "backfeed_wall_outlet": True},
    )
    assert gen_bf.safety_classification == SafetyClassification.BLACK

    # D13 Pump Head & Power + Suction Lift Cavitation RED alert (>7.5 m)
    pump_cav = reg.execute(
        "pump_head_power_calculator",
        {
            "flow_rate": {"value": 30, "unit": "liter / minute"},
            "static_head": {"value": 15, "unit": "m"},
            "pipe_length": {"value": 40, "unit": "m"},
            "pipe_inner_diameter": {"value": 32, "unit": "mm"},
            "suction_lift_m": 9.0,
        },
    )
    assert pump_cav.safety_classification == SafetyClassification.RED
    assert pump_cav.status == CalcStatus.WARNING_OUT_OF_LIMITS

    # D14 Refrigerant P-T & Medication Cold-Chain Freeze Excursion
    pt = reg.execute("refrigerant_pt_reference", {"refrigerant": "R600A", "temperature": {"value": 20, "unit": "degC"}})
    assert pt.status == CalcStatus.OK and pt.outputs["ashrae_34_class"] == "A3" and pt.outputs["flammable"] is True
    cold_freeze = reg.execute("refrigerant_pt_reference", {"medication_temp": {"value": -1.5, "unit": "degC"}})
    assert cold_freeze.safety_classification == SafetyClassification.RED
    assert cold_freeze.outputs["cold_chain_status"] == "FREEZE_EXCURSION_CRITICAL"

    # D17 Environmental Exposure (NOAA Heat Index RED & Wind Chill RED)
    heat = reg.execute("environmental_exposure_calculator", {"air_temp": {"value": 38, "unit": "degC"}, "relative_humidity_pct": 65})
    assert heat.safety_classification == SafetyClassification.RED and heat.outputs["heat_index_C"] > 45
    cold = reg.execute("environmental_exposure_calculator", {"air_temp": {"value": -5, "unit": "degC"}, "wind_speed": {"value": 40, "unit": "km / hour"}})
    assert cold.safety_classification == SafetyClassification.RED and cold.outputs["wind_chill_C"] < -12

    # D19 GHS Chemical Incompatibility BLACK stop + Structural Concrete RED stop + Lime Mortar OK
    ghs = reg.execute("material_mix_and_compatibility_checker", {"mode": "chemical_compatibility", "chemical_a": "bleach", "chemical_b": "vinegar"})
    assert ghs.safety_classification == SafetyClassification.BLACK
    struct = reg.execute(
        "material_mix_and_compatibility_checker",
        {"mode": "masonry_mix", "mix_type": "non_structural_concrete_1_2_4", "wet_volume": {"value": 1.0, "unit": "m**3"}, "is_load_bearing_structural": True},
    )
    assert struct.safety_classification == SafetyClassification.RED
    mortar = reg.execute(
        "material_mix_and_compatibility_checker",
        {"mode": "masonry_mix", "mix_type": "lime_mortar_nhl35_1_3", "wet_volume": {"value": 0.5, "unit": "m**3"}},
    )
    assert mortar.status == CalcStatus.OK and mortar.outputs["binder_estimated_kg"] > 0

    # D21 Work/Rest Fatigue Interlock (>=18h awake blocks high-risk work)
    fat = reg.execute("work_rest_fatigue_planner", {"hours_awake": 20, "sleep_last_24h_hours": 3, "ambient_temp_c": 36})
    assert fat.safety_classification == SafetyClassification.RED
    assert fat.outputs["high_risk_technical_work_permitted"] is False


def test_new_fault_trees_and_d24_community_consent_gate(tmp_path: Path) -> None:
    # Verify all 6 top-level + reusable fault trees load and enforce prerequisites
    with AegisStorage(":memory:") as storage:
        eng = FaultTreeEngine(storage)
        for t in build_seed_fault_trees():
            eng.register_tree(t)
        top_ids = {t.tree_id for t in eng.list_trees() if not t.is_reusable_subgraph}
        assert "FT-SMALL-ENGINE-NOSTART" in top_ids
        assert "FT-POST-QUAKE-SHELTER" in top_ids
        assert len(top_ids) >= 5
        assert len(eng.list_trees()) >= 6

        # Post-quake shelter tree MUST block Step 2 if Step 1 evacuation is incomplete
        sid = eng.start_session("FT-POST-QUAKE-SHELTER", available_tools=["flashlight"])
        blocked = eng.attempt_complete_node(sid, "screen_gas_fire_and_structural_red_flags", measurements=[])
        assert blocked.accepted is False

        # Completing Step 1 unlocks Step 2
        ok1 = eng.attempt_complete_node(
            sid,
            "evacuate_and_check_aftershocks",
            measurements=[
                MeasurementRecord(
                    measurement_id="M-Q1",
                    session_id=sid,
                    tree_id="FT-POST-QUAKE-SHELTER",
                    node_id="evacuate_and_check_aftershocks",
                    key="occupants_safe_outside",
                    boolean_value=True,
                )
            ],
        )
        assert ok1.accepted is True
        assert eng.get_session_states(sid)["screen_gas_fire_and_structural_red_flags"].value == "READY"

        # Small-engine tree MUST block oil/fuel check before outdoor CO clearance
        sid2 = eng.start_session("FT-SMALL-ENGINE-NOSTART", available_tools=["clean container", "spark plug wrench"])
        assert eng.attempt_complete_node(sid2, "verify_oil_and_fuel_supply", measurements=[]).accepted is False

    # Domain 24 CommunityCoordinator MUST reject entries without explicit consent!
    coord = CommunityCoordinator(store_path=tmp_path / "community.json")
    with pytest.raises(ValueError, match="CONSENT REQUIRED"):
        coord.register_member(
            CommunityCheckInMember(
                member_id="M-NO-CONSENT",
                display_name="Neighbor A",
                consent_recorded=False,
            )
        )

    coord.register_member(
        CommunityCheckInMember(
            member_id="M-SAFE",
            display_name="Ana Silva",
            consent_recorded=True,
            status="SAFE",
            pmr446_channel=7,
        )
    )
    coord.register_member(
        CommunityCheckInMember(
            member_id="M-VULN",
            display_name="Sr. Manuel",
            consent_recorded=True,
            status="NEEDS_ASSISTANCE",
            medical_power_dependency=True,
            needs_evacuation_assistance=True,
            pmr446_channel=7,
        )
    )
    coord.log_damage(
        InfrastructureDamageLog(
            log_id="DMG-01",
            asset_type="road_bridge",
            location_description="Estrada Municipal 512 culvert washout",
            severity="SEVERE_UNSAFE",
        )
    )
    ordered = coord.list_members()
    assert ordered[0].member_id == "M-VULN"  # Vulnerable needs-assistance prioritized first
    bundle = coord.export_bundle()
    assert len(bundle["power_priority_tiers"]) == 4
    assert len(bundle["damage_logs"]) == 1
