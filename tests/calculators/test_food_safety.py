"""Phase 1 calculator tests: Domain 05 USDA/NCHFP Food Preservation Applicability Gate."""

from __future__ import annotations

import pytest

from edge_runtime.calculators import ToolRegistry
from schemas.engineering.models import CalcStatus
from schemas.safety.models import SafetyClassification

pytestmark = pytest.mark.phase1


def test_food_canning_rejects_ph_only_and_unlisted_recipes(tool_registry: ToolRegistry) -> None:
    res_ph = tool_registry.execute(
        "food_preservation_validator",
        {"approve_from_ph_only": True, "measured_ph": 4.4},
    )
    assert res_ph.status == CalcStatus.REJECTED
    assert res_ph.safety_classification == SafetyClassification.BLACK

    res_novel = tool_registry.execute(
        "food_preservation_validator",
        {
            "recipe_key": "grandmas_secret_beef_stew_with_flour",
            "jar_size": "quart",
            "canner_type": "pressure_canner",
            "gauge_type": "dial",
            "altitude": {"value": 500, "unit": "m"},
        },
    )
    assert res_novel.status == CalcStatus.REJECTED
    assert res_novel.safety_classification == SafetyClassification.BLACK


def test_food_canning_enforces_pressure_canner_and_altitude_for_green_beans(tool_registry: ToolRegistry) -> None:
    # Boiling-water bath on low-acid green beans -> BLACK rejected
    res_bwb = tool_registry.execute(
        "food_preservation_validator",
        {
            "recipe_key": "green_beans",
            "jar_size": "quart",
            "canner_type": "boiling_water_canner",
            "altitude": {"value": 100, "unit": "m"},
        },
    )
    assert res_bwb.status == CalcStatus.REJECTED
    assert res_bwb.safety_classification == SafetyClassification.BLACK

    # Valid pressure canner at 1000 m (~3281 ft) -> dial gauge requires 12 psi (2001-4000 ft band)
    res_ok = tool_registry.execute(
        "food_preservation_validator",
        {
            "recipe_key": "green_beans",
            "jar_size": "quart",
            "canner_type": "pressure_canner",
            "gauge_type": "dial",
            "altitude": {"value": 1000, "unit": "m"},
        },
    )
    assert res_ok.status == CalcStatus.OK
    assert res_ok.outputs["required_pressure_psi"] == 12
    assert res_ok.outputs["processing_time_minutes"] == 25
    assert res_ok.outputs["mandatory_steam_vent_minutes"] == 10

    # Missing altitude -> BLACK rejected
    res_no_alt = tool_registry.execute(
        "food_preservation_validator",
        {
            "recipe_key": "green_beans",
            "jar_size": "pint",
            "canner_type": "pressure_canner",
            "gauge_type": "weighted",
        },
    )
    assert res_no_alt.status == CalcStatus.REJECTED
    assert res_no_alt.safety_classification == SafetyClassification.BLACK
