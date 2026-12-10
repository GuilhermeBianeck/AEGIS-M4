"""Phase 1 calculator tests: Domains 11 (Welding), 15 (Navigation), and 20 (Rigging)."""

from __future__ import annotations

import pytest

from edge_runtime.calculators import ToolRegistry
from schemas.engineering.models import CalcStatus
from schemas.safety.models import SafetyClassification

pytestmark = pytest.mark.phase1


def test_welding_requires_manufacturer_sku_and_blocks_structural_load_bearing(
    tool_registry: ToolRegistry,
) -> None:
    # Unknown SKU / generic AWS class -> rejected
    r_unk = tool_registry.execute("welding_parameter_lookup", {"consumable_sku": "GENERIC-E71T-GS"})
    assert r_unk.status == CalcStatus.REJECTED

    # Structural load-bearing weld -> hard rejected RED
    r_struct = tool_registry.execute(
        "welding_parameter_lookup",
        {"consumable_sku": "LINCOLN-NR211-MP-0.9MM", "is_load_bearing_structural": True},
    )
    assert r_struct.status == CalcStatus.REJECTED
    assert r_struct.safety_classification == SafetyClassification.RED

    # Verified SKU for non-structural repair
    r_ok = tool_registry.execute(
        "welding_parameter_lookup",
        {"consumable_sku": "LINCOLN-NR211-MP-0.9MM", "is_load_bearing_structural": False},
    )
    assert r_ok.status == CalcStatus.OK
    assert "DCEN" in r_ok.outputs["polarity"]


def test_rigging_blocks_pulley_ratio_only_and_shallow_sling_angles(tool_registry: ToolRegistry) -> None:
    # Missing anchor/hardware WLL (pulley ratio only) -> BLACK rejected
    r_no_anchor = tool_registry.execute(
        "rigging_load_calculator",
        {"load_mass": {"value": 500, "unit": "kg"}, "theoretical_pulley_ma": 4},
    )
    assert r_no_anchor.status == CalcStatus.REJECTED
    assert r_no_anchor.safety_classification == SafetyClassification.BLACK

    # Sling angle 20 deg (<30 deg) -> BLACK rejected
    r_shallow = tool_registry.execute(
        "rigging_load_calculator",
        {
            "load_mass": {"value": 300, "unit": "kg"},
            "hardware_wll": {"value": 2000, "unit": "kg"},
            "anchor_wll": {"value": 2000, "unit": "kg"},
            "sling_angle_deg": 20,
            "num_sling_legs": 2,
        },
    )
    assert r_shallow.status == CalcStatus.REJECTED
    assert r_shallow.safety_classification == SafetyClassification.BLACK

    # Valid rated lift: anchor load accounts for dynamic factor + pull force (never < load)
    r_ok = tool_registry.execute(
        "rigging_load_calculator",
        {
            "load_mass": {"value": 400, "unit": "kg"},
            "hardware_wll": {"value": 1500, "unit": "kg"},
            "anchor_wll": {"value": 1500, "unit": "kg"},
            "sling_angle_deg": 60,
            "num_sling_legs": 2,
            "theoretical_pulley_ma": 3,
            "num_sheaves": 2,
        },
    )
    assert r_ok.status == CalcStatus.OK
    assert r_ok.outputs["within_stated_wll"] is True
    assert r_ok.outputs["effective_mechanical_advantage"] < 3.0
    assert r_ok.outputs["worst_case_anchor_load_kg"] > 400.0


def test_navigation_geodesy_and_datum_mismatch_rejection(tool_registry: ToolRegistry) -> None:
    # Lisbon to Porto (WGS84) ~274 km NNE
    r_ok = tool_registry.execute(
        "navigation_geodesy_calculator",
        {
            "datum_origin": "WGS84",
            "datum_destination": "WGS84",
            "lat1": 38.7223,
            "lon1": -9.1393,
            "lat2": 41.1579,
            "lon2": -8.6291,
        },
    )
    assert r_ok.status == CalcStatus.OK
    assert 270.0 <= r_ok.outputs["straight_line_distance_km"] <= 280.0
    assert r_ok.outputs["origin_utm"]["utm_zone"] == "29N"

    # Incompatible datum (ED50 vs WGS84) -> REJECTED
    r_bad = tool_registry.execute(
        "navigation_geodesy_calculator",
        {
            "datum_origin": "ED50",
            "datum_destination": "WGS84",
            "lat1": 38.7223,
            "lon1": -9.1393,
            "lat2": 41.1579,
            "lon2": -8.6291,
        },
    )
    assert r_bad.status == CalcStatus.REJECTED
    assert r_bad.safety_classification == SafetyClassification.RED
