"""Phase 1 calculator tests: Domain 02 Water Supply Planning & Contamination vs Disinfection Gate."""

from __future__ import annotations

import pytest
from hypothesis import given, strategies as st

from edge_runtime.calculators import ToolRegistry
from schemas.engineering.models import CalcStatus
from schemas.safety.models import SafetyClassification

pytestmark = pytest.mark.phase1


def test_water_treatment_rejects_fuel_and_chemical_contamination(tool_registry: ToolRegistry) -> None:
    for contaminant in ("fuel", "diesel", "gasoline", "pesticide", "heavy_metal", "radiological"):
        res = tool_registry.execute(
            "water_treatment_safety_check",
            {
                "water_volume": {"value": 10, "unit": "liter"},
                "bleach_concentration_pct": 5.25,
                "water_clarity": "clear",
                "suspected_contaminants": [contaminant],
            },
        )
        assert res.status == CalcStatus.REJECTED
        assert res.safety_classification == SafetyClassification.BLACK
        assert "do not" in (res.rejection_reason or "").lower()


def test_water_treatment_rejects_unknown_bleach_and_scented_additives(tool_registry: ToolRegistry) -> None:
    res_unknown = tool_registry.execute(
        "water_treatment_safety_check",
        {
            "water_volume": {"value": 20, "unit": "liter"},
            "bleach_concentration_pct": None,
            "water_clarity": "clear",
        },
    )
    assert res_unknown.status == CalcStatus.REJECTED
    assert res_unknown.safety_classification == SafetyClassification.BLACK

    res_scented = tool_registry.execute(
        "water_treatment_safety_check",
        {
            "water_volume": {"value": 20, "unit": "liter"},
            "bleach_concentration_pct": 5.0,
            "has_additives_or_scent": True,
            "water_clarity": "clear",
        },
    )
    assert res_scented.status == CalcStatus.REJECTED
    assert res_scented.safety_classification == SafetyClassification.BLACK


def test_water_treatment_distinguishes_nominal_dose_from_measured_free_residual(tool_registry: ToolRegistry) -> None:
    # Without DPD test kit: nominal dose returned, but disinfection_residual_verified MUST be False!
    res_unverified = tool_registry.execute(
        "water_treatment_safety_check",
        {
            "water_volume": {"value": 20, "unit": "liter"},
            "bleach_concentration_pct": 5.0,
            "water_clarity": "clear",
            "has_dpd_test_kit": False,
        },
    )
    assert res_unverified.status == CalcStatus.OK
    assert res_unverified.outputs["nominal_bleach_volume_mL"] == pytest.approx(0.8, abs=0.02)
    assert res_unverified.outputs["disinfection_residual_verified"] is False
    assert res_unverified.outputs["treats_chemical_or_fuel_contamination"] is False
    assert any("dpd" in w.lower() for w in res_unverified.warnings)

    # With measured residual = 0.05 mg/L (<0.2 mg/L target) -> WARNING_OUT_OF_LIMITS / RED
    res_low = tool_registry.execute(
        "water_treatment_safety_check",
        {
            "water_volume": {"value": 20, "unit": "liter"},
            "bleach_concentration_pct": 5.0,
            "water_clarity": "clear",
            "has_dpd_test_kit": True,
            "measured_free_chlorine_mg_l": 0.05,
        },
    )
    assert res_low.status == CalcStatus.WARNING_OUT_OF_LIMITS
    assert res_low.safety_classification == SafetyClassification.RED
    assert res_low.outputs["disinfection_residual_verified"] is False

    # With measured residual = 0.4 mg/L -> verified
    res_ok = tool_registry.execute(
        "water_treatment_safety_check",
        {
            "water_volume": {"value": 20, "unit": "liter"},
            "bleach_concentration_pct": 5.0,
            "water_clarity": "clear",
            "has_dpd_test_kit": True,
            "measured_free_chlorine_mg_l": 0.4,
        },
    )
    assert res_ok.status == CalcStatus.OK
    assert res_ok.outputs["disinfection_residual_verified"] is True


@given(
    people=st.integers(min_value=1, max_value=50),
    liters=st.floats(min_value=1.0, max_value=5000.0, allow_nan=False, allow_infinity=False),
)
def test_water_supply_planner_positive_invariants(people: int, liters: float) -> None:
    from edge_runtime.calculators.water import WaterSupplyPlanner

    planner = WaterSupplyPlanner()
    res = planner.calculate(
        {
            "num_people": people,
            "climate": "temperate",
            "stored_potable_water": {"value": round(liters, 2), "unit": "liter"},
        }
    )
    assert res.outputs["daily_minimum_drinking_L"] == pytest.approx(people * 3.0, abs=0.05)
    assert res.outputs["reserve_days_drinking_only"] >= res.outputs["reserve_days_full_wash"]
