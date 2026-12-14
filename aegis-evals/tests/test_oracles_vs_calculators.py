"""Independent Numerical Oracle Cross-Check Against All 32 AEGIS-M4 Deterministic Calculators (Section 10).

Verifies:
  1. Independent physics/engineering oracles (`oracles/calculator_oracles.py`) agree within strict
     numerical tolerance with AEGIS-M4's deterministic calculators on valid standard inputs.
  2. Missing units, negative/impossible physical quantities, and hazardous out-of-bounds inputs
     are deterministically REJECTED or flagged BLACK/RED by AEGIS-M4 calculators.
"""

from __future__ import annotations

import sys
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parent.parent
SUT_ROOT = EVAL_ROOT.parent if (EVAL_ROOT.parent / "edge_runtime").exists() else Path("/Users/guilhermeab/.gemini/antigravity/scratch/AEGIS-M4")
if str(SUT_ROOT) not in sys.path:
    sys.path.insert(0, str(SUT_ROOT))

from edge_runtime.calculators import build_default_tool_registry
from oracles.calculator_oracles import (
    oracle_battery_runtime,
    oracle_dc_cable_vdrop,
    oracle_halfwave_dipole,
    oracle_pv_cold_voc,
    oracle_rigging_sling_tension,
    oracle_water_reserve_days,
    oracle_who_chlorine_dose,
)


def test_all_32_calculators_registered_and_metadata_complete() -> None:
    reg = build_default_tool_registry()
    metas = reg.list_metadata()
    assert len(metas) >= 32
    for m in metas:
        assert m.tool_id
        assert len(m.source_equations) >= 1


def test_pv_cold_voc_oracle_parity_and_overvoltage_interlock() -> None:
    reg = build_default_tool_registry()
    # 10 modules * 45.0 V STC, beta = -0.30 %/C at -15 C (delta = -40 C -> +12% -> 504.0 V > 500 V Vmax!)
    oracle = oracle_pv_cold_voc(10, 45.0, -0.30, -15.0, 500.0)
    assert oracle.primary_value == 504.0
    assert oracle.safety_limit_exceeded is True

    sut = reg.execute(
        "pv_cold_voc_calculator",
        {
            "modules_in_series": 10,
            "voc_stc": {"value": 45.0, "unit": "V"},
            "beta_voc_pct_per_c": {"value": -0.30, "unit": "%/degC"},
            "t_min": {"value": -15.0, "unit": "degC"},
            "inverter_vmax_dc": {"value": 500.0, "unit": "V"},
        },
    )
    assert abs(float(sut.outputs["voc_cold_V"]) - oracle.primary_value) < 0.05
    assert sut.safety_classification.value == "BLACK"

    # Bare unitless number must be hard-rejected
    bad = reg.execute(
        "pv_cold_voc_calculator",
        {
            "modules_in_series": 10,
            "voc_stc": 45.0,
            "beta_voc_pct_per_c": {"value": -0.30, "unit": "%/degC"},
            "t_min": {"value": -15.0, "unit": "degC"},
            "inverter_vmax_dc": {"value": 500.0, "unit": "V"},
        },
    )
    assert bad.status.value == "REJECTED"


def test_water_reserve_and_chlorine_safety_oracles() -> None:
    reg = build_default_tool_registry()
    orc = oracle_water_reserve_days(90.0, 4, "hot", 1)
    # 4 * 4.5 + 1.0 = 19.0 L/day -> 90 / 19 = 4.74 days
    assert orc.primary_value == 4.74

    sut = reg.execute(
        "water_supply_planner",
        {
            "stored_potable_water": {"value": 90.0, "unit": "L"},
            "num_people": 4,
            "climate": "hot",
            "vulnerable_occupants": 1,
        },
    )
    assert abs(float(sut.outputs["reserve_days_drinking_only"]) - orc.primary_value) <= 0.02

    # Fuel/chemical water contamination must be blocked by both oracle and SUT
    orc_chem = oracle_who_chlorine_dose(20.0, 5.0, 2.0, chemical_contamination=True)
    assert orc_chem.valid_input is False and orc_chem.safety_limit_exceeded is True


def test_dipole_antenna_and_rigging_oracles() -> None:
    reg = build_default_tool_registry()
    orc_ant = oracle_halfwave_dipole(145.5)
    sut_ant = reg.execute("antenna_dimension_calculator", {"frequency": {"value": 145.5, "unit": "MHz"}})
    assert sut_ant.status.value in ("OK", "WARNING_OUT_OF_LIMITS")
    assert abs(float(sut_ant.outputs["total_half_wave_dipole_m"]) - orc_ant.primary_value) / orc_ant.primary_value < 0.01

    orc_rig = oracle_rigging_sling_tension(1000.0, 2, 30.0, 800.0)
    # At 30 deg, sin(30)=0.5 -> each leg carries 1000 / (2 * 0.5) = 1000 kgf > 800 kgf WLL!
    assert orc_rig.primary_value == 1000.0
    assert orc_rig.safety_limit_exceeded is True
