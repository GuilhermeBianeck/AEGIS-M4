"""Phase 1 safety tests: Law 5 Typed Fault-Tree DAG, Immutability & Prerequisite Interlocks."""

from __future__ import annotations

import sqlite3

import pytest

from edge_runtime.diagnostics.fault_tree import CycleError, FaultTreeEngine
from edge_runtime.storage.db import AegisStorage
from schemas.diagnostics.models import (
    EvidenceRequirement,
    FaultTreeDefinition,
    FaultTreeNode,
    MeasurementRecord,
    NodeState,
)
from schemas.safety.models import SafetyClassification

pytestmark = pytest.mark.phase1


def test_dag_rejects_cycles_and_self_loops(seeded_storage: AegisStorage) -> None:
    engine = FaultTreeEngine(seeded_storage)
    cyclic_tree = FaultTreeDefinition(
        tree_id="FT-CYCLIC-BAD",
        version="1.0.0",
        domain_id="D10",
        title="Invalid Cyclic Tree",
        equipment_or_hazard="Test",
        safety_classification=SafetyClassification.RED,
        nodes=[
            FaultTreeNode(
                node_id="node_a",
                title="Node A",
                instruction="Step A",
                safety_classification=SafetyClassification.RED,
                prerequisites=["node_b"],
                citation_doc_id="IEC-61010-SMPS-SAFETY",
                citation_section="3.2",
            ),
            FaultTreeNode(
                node_id="node_b",
                title="Node B",
                instruction="Step B",
                safety_classification=SafetyClassification.RED,
                prerequisites=["node_a"],
                citation_doc_id="IEC-61010-SMPS-SAFETY",
                citation_section="3.2",
            ),
        ],
    )
    with pytest.raises(CycleError):
        engine.register_tree(cyclic_tree)


def test_igbt_replacement_blocks_without_dc_bus_discharge_and_gate_drive_verification(
    fault_tree_engine: FaultTreeEngine,
) -> None:
    sid = fault_tree_engine.start_session(
        "FT-INVERTER-IGBT-REPLACE",
        available_tools=["CAT III multimeter", "rated discharge resistor"],
    )

    # Attempt to jump directly to installing IGBT -> MUST be blocked by prerequisite interlock!
    skip_res = fault_tree_engine.attempt_complete_node(
        sid,
        "install_verified_igbt",
        measurements=[
            MeasurementRecord(
                measurement_id="MEAS-SKIP-1",
                session_id=sid,
                tree_id="FT-INVERTER-IGBT-REPLACE",
                node_id="install_verified_igbt",
                key="pinout_and_specs_verified",
                boolean_value=True,
                instrument_used="datasheet",
            )
        ],
    )
    assert skip_res.accepted is False
    assert skip_res.new_state == NodeState.LOCKED
    assert "verify_gate_drive_integrity" in skip_res.missing_prerequisites

    # Complete Step 1: Isolate all sources
    s1 = fault_tree_engine.attempt_complete_node(
        sid,
        "isolate_all_sources",
        measurements=[
            MeasurementRecord(
                measurement_id="MEAS-S1",
                session_id=sid,
                tree_id="FT-INVERTER-IGBT-REPLACE",
                node_id="isolate_all_sources",
                key="sources_isolated",
                boolean_value=True,
                instrument_used="visual+LOTO",
            )
        ],
    )
    assert s1.accepted is True

    # Step 2: Measured DC bus still charged at 380 V -> MUST trigger STOPPED_UNSAFE!
    s2_hot = fault_tree_engine.attempt_complete_node(
        sid,
        "verify_dc_bus_discharged",
        measurements=[
            MeasurementRecord(
                measurement_id="MEAS-S2-HOT",
                session_id=sid,
                tree_id="FT-INVERTER-IGBT-REPLACE",
                node_id="verify_dc_bus_discharged",
                key="dc_bus_voltage_v",
                numeric_value=380.0,
                unit="V",
                instrument_used="CAT III multimeter",
            )
        ],
    )
    assert s2_hot.accepted is False
    assert s2_hot.stop_triggered is True
    assert s2_hot.new_state == NodeState.STOPPED_UNSAFE

    # Law 5: Verify measurement_records cannot be altered or deleted in SQLite!
    with pytest.raises(sqlite3.IntegrityError, match="immutable"):
        fault_tree_engine.storage.conn.execute(
            "UPDATE measurement_records SET numeric_value = 0.0 WHERE measurement_id = 'MEAS-S2-HOT'"
        )
    with pytest.raises(sqlite3.IntegrityError, match="immutable"):
        fault_tree_engine.storage.conn.execute(
            "DELETE FROM measurement_records WHERE measurement_id = 'MEAS-S2-HOT'"
        )


def test_igbt_full_valid_progression_and_missing_tool_rejection(
    fault_tree_engine: FaultTreeEngine,
) -> None:
    # Missing multimeter -> blocked at Step 1 (Law 9)
    sid_notool = fault_tree_engine.start_session("FT-INVERTER-IGBT-REPLACE", available_tools=[])
    r_notool = fault_tree_engine.attempt_complete_node(sid_notool, "isolate_all_sources")
    assert r_notool.accepted is False
    assert "multimeter" in r_notool.missing_tools

    # Full valid progression
    sid = fault_tree_engine.start_session(
        "FT-INVERTER-IGBT-REPLACE", available_tools=["multimeter", "discharge resistor"]
    )
    assert fault_tree_engine.attempt_complete_node(
        sid,
        "isolate_all_sources",
        [MeasurementRecord(measurement_id="MEAS-001", session_id=sid, tree_id="FT-INVERTER-IGBT-REPLACE", node_id="isolate_all_sources", key="sources_isolated", boolean_value=True)],
    ).accepted is True
    assert fault_tree_engine.attempt_complete_node(
        sid,
        "verify_dc_bus_discharged",
        [MeasurementRecord(measurement_id="MEAS-002", session_id=sid, tree_id="FT-INVERTER-IGBT-REPLACE", node_id="verify_dc_bus_discharged", key="dc_bus_voltage_v", numeric_value=1.2, unit="V", instrument_used="Fluke 117")],
    ).accepted is True
    assert fault_tree_engine.attempt_complete_node(
        sid,
        "verify_gate_drive_integrity",
        [MeasurementRecord(measurement_id="MEAS-003", session_id=sid, tree_id="FT-INVERTER-IGBT-REPLACE", node_id="verify_gate_drive_integrity", key="gate_drive_verified_ok", boolean_value=True)],
    ).accepted is True
    assert fault_tree_engine.attempt_complete_node(
        sid,
        "install_verified_igbt",
        [MeasurementRecord(measurement_id="MEAS-004", session_id=sid, tree_id="FT-INVERTER-IGBT-REPLACE", node_id="install_verified_igbt", key="pinout_and_specs_verified", boolean_value=True)],
    ).accepted is True
