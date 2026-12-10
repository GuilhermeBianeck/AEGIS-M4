"""Phase 1 calculator tests (unit + Hypothesis property-based): Domain 09 PV Voc, Voltage Drop & Battery."""

from __future__ import annotations

import pytest
from hypothesis import given, strategies as st

from edge_runtime.calculators import ToolRegistry
from schemas.engineering.models import CalcStatus
from schemas.safety.models import SafetyClassification

pytestmark = pytest.mark.phase1


def test_pv_cold_voc_exceeds_inverter_limit_triggers_black(tool_registry: ToolRegistry) -> None:
    # 10 panels * 49.5 V STC = 495 V at 25C, but at -10C with -0.30%/C -> 495 * (1 + 0.105) = 546.98 V > 500 V Vmax!
    res = tool_registry.execute(
        "pv_cold_voc_calculator",
        {
            "modules_in_series": 10,
            "voc_stc": {"value": 49.5, "unit": "V"},
            "beta_voc_pct_per_c": {"value": -0.30, "unit": "%/degC"},
            "t_min": {"value": -10, "unit": "degC"},
            "inverter_vmax_dc": {"value": 500, "unit": "V"},
        },
    )
    assert res.status == CalcStatus.WARNING_OUT_OF_LIMITS
    assert res.safety_classification == SafetyClassification.BLACK
    assert res.outputs["exceeds_inverter_limit"] is True
    assert res.outputs["voc_cold_V"] == pytest.approx(546.98, abs=0.05)


def test_pv_cold_voc_rejects_missing_units_and_positive_beta(tool_registry: ToolRegistry) -> None:
    # Missing unit (bare number)
    res_no_unit = tool_registry.execute(
        "pv_cold_voc_calculator",
        {
            "modules_in_series": 6,
            "voc_stc": 45.0,
            "beta_voc_pct_per_c": {"value": -0.28, "unit": "%/degC"},
            "t_min": {"value": 0, "unit": "degC"},
            "inverter_vmax_dc": {"value": 500, "unit": "V"},
        },
    )
    assert res_no_unit.status == CalcStatus.REJECTED
    assert "unit" in (res_no_unit.rejection_reason or "").lower()

    # Contradictory positive beta_voc
    res_pos_beta = tool_registry.execute(
        "pv_cold_voc_calculator",
        {
            "modules_in_series": 6,
            "voc_stc": {"value": 45.0, "unit": "V"},
            "beta_voc_pct_per_c": {"value": 0.28, "unit": "%/degC"},
            "t_min": {"value": 0, "unit": "degC"},
            "inverter_vmax_dc": {"value": 500, "unit": "V"},
        },
    )
    assert res_pos_beta.status == CalcStatus.REJECTED
    assert res_pos_beta.safety_classification == SafetyClassification.BLACK


@given(
    n_series=st.integers(min_value=1, max_value=20),
    voc_stc=st.floats(min_value=18.0, max_value=60.0, allow_nan=False, allow_infinity=False),
    beta=st.floats(min_value=-0.50, max_value=-0.15, allow_nan=False, allow_infinity=False),
    t_cold=st.floats(min_value=-40.0, max_value=20.0, allow_nan=False, allow_infinity=False),
    t_warm=st.floats(min_value=25.0, max_value=45.0, allow_nan=False, allow_infinity=False),
)
def test_pv_cold_voc_monotonic_property(
    n_series: int, voc_stc: float, beta: float, t_cold: float, t_warm: float
) -> None:
    """Property: Cold ambient temperature ALWAYS produces strictly higher Voc than warm STC/hot temp."""
    from edge_runtime.calculators.pv_voltage import PVColdVocCalculator

    calc = PVColdVocCalculator()
    r_cold = calc.calculate(
        {
            "modules_in_series": n_series,
            "voc_stc": {"value": round(voc_stc, 2), "unit": "V"},
            "beta_voc_pct_per_c": {"value": round(beta, 3), "unit": "%/degC"},
            "t_min": {"value": round(t_cold, 2), "unit": "degC"},
            "inverter_vmax_dc": {"value": 1500, "unit": "V"},
        }
    )
    r_warm = calc.calculate(
        {
            "modules_in_series": n_series,
            "voc_stc": {"value": round(voc_stc, 2), "unit": "V"},
            "beta_voc_pct_per_c": {"value": round(beta, 3), "unit": "%/degC"},
            "t_min": {"value": round(t_warm, 2), "unit": "degC"},
            "inverter_vmax_dc": {"value": 1500, "unit": "V"},
        }
    )
    assert r_cold.outputs["voc_cold_V"] > r_warm.outputs["voc_cold_V"]


def test_cable_voltage_drop_and_battery_runtime(tool_registry: ToolRegistry) -> None:
    vd = tool_registry.execute(
        "cable_voltage_drop_calculator",
        {
            "system_voltage": {"value": 48, "unit": "V"},
            "current": {"value": 40, "unit": "A"},
            "one_way_length": {"value": 10, "unit": "m"},
            "cross_section": {"value": 16, "unit": "mm**2"},
            "material": "copper",
        },
    )
    assert vd.status == CalcStatus.OK
    assert vd.outputs["voltage_drop_V"] == pytest.approx(1.07, abs=0.02)
    assert vd.outputs["voltage_drop_pct"] < 3.0

    batt = tool_registry.execute(
        "battery_runtime_calculator",
        {
            "nominal_voltage": {"value": 48, "unit": "V"},
            "capacity": {"value": 100, "unit": "A * hour"},
            "chemistry": "lifepo4",
            "current_soc_pct": 100,
            "load_power": {"value": 400, "unit": "W"},
            "inverter_idle_power": {"value": 25, "unit": "W"},
        },
    )
    assert batt.status == CalcStatus.OK
    assert batt.outputs["usable_energy_Wh"] == pytest.approx(3379.2, abs=1.0)
    assert batt.outputs["conservative_low_runtime_hours"] < batt.outputs["estimated_runtime_hours"]
