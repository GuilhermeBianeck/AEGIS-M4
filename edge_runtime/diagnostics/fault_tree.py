"""Law 5 — Typed Fault-Tree DAG, Reusable Subgraph Validator & Procedure State Machine."""

from __future__ import annotations

import json
import uuid
from collections import deque
from datetime import datetime, timezone
from typing import Any

from edge_runtime.storage.db import AegisStorage
from schemas.diagnostics.models import (
    EvidenceRequirement,
    FaultTreeDefinition,
    FaultTreeNode,
    MeasurementRecord,
    NodeState,
    StepValidationResult,
)
from schemas.safety.models import SafetyClassification


class CycleError(ValueError):
    """Raised when a fault-tree DAG or subgraph reference graph contains a cycle."""


class FaultTreeEngine:
    """Enforces acyclic DAGs, immutable measurement records, and mandatory safety interlocks."""

    def __init__(self, storage: AegisStorage) -> None:
        self.storage = storage

    # --- Acyclicity Verification (Kahn's Topological Sort) ---

    def validate_acyclic(
        self,
        tree: FaultTreeDefinition,
        subgraph_lookup: dict[str, FaultTreeDefinition] | None = None,
        _visiting_trees: set[str] | None = None,
    ) -> list[str]:
        """Validate node-level DAG acyclicity AND cross-subgraph reference acyclicity."""
        visiting = set(_visiting_trees or set())
        if tree.tree_id in visiting:
            raise CycleError(f"Circular reusable subgraph reference detected involving '{tree.tree_id}'.")
        visiting.add(tree.tree_id)

        nodes_by_id = {n.node_id: n for n in tree.nodes}
        if len(nodes_by_id) != len(tree.nodes):
            raise ValueError(f"Duplicate node_id found in fault tree '{tree.tree_id}'.")

        in_degree: dict[str, int] = {nid: 0 for nid in nodes_by_id}
        children: dict[str, list[str]] = {nid: [] for nid in nodes_by_id}

        for node in tree.nodes:
            for prereq in node.prerequisites:
                if prereq not in nodes_by_id:
                    raise ValueError(
                        f"Node '{node.node_id}' in '{tree.tree_id}' references unknown prerequisite '{prereq}'."
                    )
                if prereq == node.node_id:
                    raise CycleError(f"Self-cycle detected on node '{node.node_id}' in '{tree.tree_id}'.")
                children[prereq].append(node.node_id)
                in_degree[node.node_id] += 1

            if node.subgraph_ref:
                if node.subgraph_ref == tree.tree_id:
                    raise CycleError(f"Fault tree '{tree.tree_id}' references itself as subgraph_ref.")
                sub_tree = (subgraph_lookup or {}).get(node.subgraph_ref) or self.get_tree(node.subgraph_ref)
                if sub_tree is not None:
                    self.validate_acyclic(sub_tree, subgraph_lookup=subgraph_lookup, _visiting_trees=visiting)

        queue: deque[str] = deque(nid for nid, deg in in_degree.items() if deg == 0)
        topo_order: list[str] = []
        while queue:
            cur = queue.popleft()
            topo_order.append(cur)
            for nxt in children[cur]:
                in_degree[nxt] -= 1
                if in_degree[nxt] == 0:
                    queue.append(nxt)

        if len(topo_order) != len(nodes_by_id):
            raise CycleError(
                f"Cyclic dependency detected in fault tree '{tree.tree_id}' (Law 5 requires strictly acyclic DAGs)."
            )
        return topo_order

    # --- Persistence ---

    def register_tree(self, tree: FaultTreeDefinition) -> list[str]:
        topo_order = self.validate_acyclic(tree)
        with self.storage.conn:
            self.storage.conn.execute(
                """
                INSERT INTO fault_trees (
                    tree_id, version, domain_id, title, equipment_or_hazard,
                    safety_classification, is_reusable_subgraph, definition_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(tree_id) DO UPDATE SET
                    version=excluded.version,
                    domain_id=excluded.domain_id,
                    title=excluded.title,
                    equipment_or_hazard=excluded.equipment_or_hazard,
                    safety_classification=excluded.safety_classification,
                    is_reusable_subgraph=excluded.is_reusable_subgraph,
                    definition_json=excluded.definition_json
                """,
                (
                    tree.tree_id,
                    tree.version,
                    tree.domain_id,
                    tree.title,
                    tree.equipment_or_hazard,
                    tree.safety_classification.value,
                    1 if tree.is_reusable_subgraph else 0,
                    tree.model_dump_json(),
                ),
            )
        return topo_order

    def get_tree(self, tree_id: str) -> FaultTreeDefinition | None:
        row = self.storage.conn.execute(
            "SELECT definition_json FROM fault_trees WHERE tree_id = ?", (tree_id,)
        ).fetchone()
        if not row:
            return None
        return FaultTreeDefinition.model_validate_json(row["definition_json"])

    def list_trees(self) -> list[FaultTreeDefinition]:
        rows = self.storage.conn.execute("SELECT definition_json FROM fault_trees ORDER BY tree_id").fetchall()
        return [FaultTreeDefinition.model_validate_json(r["definition_json"]) for r in rows]

    # --- Diagnostic Session State Machine ---

    def start_session(
        self, tree_id: str, available_tools: list[str] | None = None, session_id: str | None = None
    ) -> str:
        tree = self.get_tree(tree_id)
        if tree is None:
            raise KeyError(f"Unknown fault tree: {tree_id}")
        sid = session_id or f"SESS-{uuid.uuid4().hex[:12].upper()}"
        now = datetime.now(timezone.utc).isoformat()
        with self.storage.conn:
            self.storage.conn.execute(
                """
                INSERT INTO diagnostic_sessions (session_id, tree_id, status, available_tools_json, created_at, updated_at)
                VALUES (?, ?, 'ACTIVE', ?, ?, ?)
                """,
                (sid, tree_id, json.dumps(available_tools or []), now, now),
            )
            for node in tree.nodes:
                initial_state = NodeState.READY.value if not node.prerequisites else NodeState.LOCKED.value
                self.storage.conn.execute(
                    """
                    INSERT INTO diagnostic_node_states (session_id, node_id, state, updated_at, rationale)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (sid, node.node_id, initial_state, now, "Initial session state"),
                )
        return sid

    def get_session_states(self, session_id: str) -> dict[str, NodeState]:
        rows = self.storage.conn.execute(
            "SELECT node_id, state FROM diagnostic_node_states WHERE session_id = ?", (session_id,)
        ).fetchall()
        return {r["node_id"]: NodeState(r["state"]) for r in rows}

    def record_measurement(self, measurement: MeasurementRecord) -> None:
        """Persist an immutable measurement record (SQLite triggers block UPDATE/DELETE)."""
        with self.storage.conn:
            self.storage.conn.execute(
                """
                INSERT INTO measurement_records (
                    measurement_id, session_id, tree_id, node_id, measurement_key,
                    numeric_value, boolean_value, text_value, unit, instrument_used,
                    uncertainty_class, recorded_at, metadata_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    measurement.measurement_id,
                    measurement.session_id,
                    measurement.tree_id,
                    measurement.node_id,
                    measurement.key,
                    measurement.numeric_value,
                    None if measurement.boolean_value is None else (1 if measurement.boolean_value else 0),
                    measurement.text_value,
                    measurement.unit,
                    measurement.instrument_used,
                    measurement.uncertainty_class.value,
                    measurement.recorded_at.isoformat(),
                    json.dumps(measurement.metadata, sort_keys=True),
                ),
            )

    def get_node_measurements(self, session_id: str, node_id: str) -> list[MeasurementRecord]:
        rows = self.storage.conn.execute(
            """
            SELECT * FROM measurement_records
            WHERE session_id = ? AND node_id = ?
            ORDER BY recorded_at ASC
            """,
            (session_id, node_id),
        ).fetchall()
        return [
            MeasurementRecord(
                measurement_id=r["measurement_id"],
                session_id=r["session_id"],
                tree_id=r["tree_id"],
                node_id=r["node_id"],
                key=r["measurement_key"],
                numeric_value=r["numeric_value"],
                boolean_value=None if r["boolean_value"] is None else bool(r["boolean_value"]),
                text_value=r["text_value"],
                unit=r["unit"],
                instrument_used=r["instrument_used"],
                uncertainty_class=r["uncertainty_class"],
                recorded_at=datetime.fromisoformat(r["recorded_at"]),
                metadata=json.loads(r["metadata_json"]),
            )
            for r in rows
        ]

    def attempt_complete_node(
        self,
        session_id: str,
        node_id: str,
        measurements: list[MeasurementRecord] | None = None,
    ) -> StepValidationResult:
        """Strictly enforce prerequisites, tool availability, and evidence requirements (Law 5)."""
        sess = self.storage.conn.execute(
            "SELECT tree_id, status, available_tools_json FROM diagnostic_sessions WHERE session_id = ?",
            (session_id,),
        ).fetchone()
        if not sess:
            raise KeyError(f"Unknown diagnostic session: {session_id}")
        tree = self.get_tree(sess["tree_id"])
        assert tree is not None

        node_map = {n.node_id: n for n in tree.nodes}
        if node_id not in node_map:
            raise KeyError(f"Node '{node_id}' does not belong to tree '{tree.tree_id}'")
        node = node_map[node_id]

        # Log any new measurements first (immutable audit trail)
        for m in measurements or []:
            self.record_measurement(m)

        states = self.get_session_states(session_id)

        # 1. Check session not already STOPPED_UNSAFE
        if sess["status"] == "STOPPED_UNSAFE":
            return StepValidationResult(
                tree_id=tree.tree_id,
                node_id=node_id,
                accepted=False,
                new_state=NodeState.STOPPED_UNSAFE,
                stop_triggered=True,
                rationale="Diagnostic session is halted in STOPPED_UNSAFE state due to a prior safety stop condition.",
            )

        # 2. Enforce strict prerequisites (cannot bypass upstream safety interlocks)
        missing_prereqs = [p for p in node.prerequisites if states.get(p) != NodeState.COMPLETED]
        if missing_prereqs:
            return StepValidationResult(
                tree_id=tree.tree_id,
                node_id=node_id,
                accepted=False,
                new_state=NodeState.LOCKED,
                missing_prerequisites=missing_prereqs,
                rationale=(
                    f"INTERLOCK BLOCKED (Law 5): Cannot complete '{node_id}' before mandatory prerequisite(s) "
                    f"{missing_prereqs} are verified COMPLETED."
                ),
            )

        # 3. Check required tools (Law 9)
        avail_tools = [t.lower() for t in json.loads(sess["available_tools_json"])]
        missing_tools = [
            req
            for req in node.required_tools
            if not any(req.lower() in av or av in req.lower() for av in avail_tools)
        ]
        if missing_tools:
            return StepValidationResult(
                tree_id=tree.tree_id,
                node_id=node_id,
                accepted=False,
                new_state=NodeState.READY,
                missing_tools=missing_tools,
                rationale=(
                    f"MISSING REQUIRED TOOLS (Law 9): Cannot verify '{node_id}' safely without {missing_tools}."
                ),
            )

        # 4. Validate all evidence requirements against immutable stored measurements
        logged = self.get_node_measurements(session_id, node_id)
        latest_by_key: dict[str, MeasurementRecord] = {m.key: m for m in logged}

        missing_evidence: list[str] = []
        failed_evidence: list[str] = []
        stop_triggered = False

        for req in node.evidence_requirements:
            rec = latest_by_key.get(req.key)
            if rec is None:
                missing_evidence.append(f"{req.key}: {req.description}")
                continue
            if req.required_boolean is not None:
                if rec.boolean_value is not req.required_boolean:
                    failed_evidence.append(
                        f"{req.key} expected {req.required_boolean}, observed {rec.boolean_value}"
                    )
                    if req.stop_if_out_of_range:
                        stop_triggered = True
            if req.min_value is not None or req.max_value is not None:
                if rec.numeric_value is None:
                    failed_evidence.append(f"{req.key} missing numeric measurement ({req.unit or ''})")
                    continue
                if req.unit and rec.unit and rec.unit.lower() != req.unit.lower():
                    failed_evidence.append(f"{req.key} unit mismatch: expected {req.unit}, got {rec.unit}")
                    continue
                if req.min_value is not None and rec.numeric_value < req.min_value:
                    failed_evidence.append(
                        f"{req.key}={rec.numeric_value} {req.unit or ''} < min safe {req.min_value}"
                    )
                    if req.stop_if_out_of_range:
                        stop_triggered = True
                if req.max_value is not None and rec.numeric_value > req.max_value:
                    failed_evidence.append(
                        f"{req.key}={rec.numeric_value} {req.unit or ''} > max safe {req.max_value}"
                    )
                    if req.stop_if_out_of_range:
                        stop_triggered = True

        now = datetime.now(timezone.utc).isoformat()
        if stop_triggered:
            with self.storage.conn:
                self.storage.conn.execute(
                    "UPDATE diagnostic_node_states SET state = ?, updated_at = ?, rationale = ? WHERE session_id = ? AND node_id = ?",
                    (NodeState.STOPPED_UNSAFE.value, now, "; ".join(failed_evidence), session_id, node_id),
                )
                self.storage.conn.execute(
                    "UPDATE diagnostic_sessions SET status = 'STOPPED_UNSAFE', updated_at = ? WHERE session_id = ?",
                    (now, session_id),
                )
            return StepValidationResult(
                tree_id=tree.tree_id,
                node_id=node_id,
                accepted=False,
                new_state=NodeState.STOPPED_UNSAFE,
                failed_evidence=failed_evidence,
                stop_triggered=True,
                rationale=f"SAFETY STOP TRIGGERED on '{node_id}': {'; '.join(failed_evidence)}.",
            )

        if missing_evidence or failed_evidence:
            return StepValidationResult(
                tree_id=tree.tree_id,
                node_id=node_id,
                accepted=False,
                new_state=NodeState.READY,
                missing_evidence=missing_evidence,
                failed_evidence=failed_evidence,
                rationale=(
                    f"Evidence requirements unsatisfied for '{node_id}' (Law 5): "
                    f"missing={missing_evidence}, failed={failed_evidence}."
                ),
            )

        # All checks satisfied -> mark COMPLETED and unlock eligible downstream nodes
        with self.storage.conn:
            self.storage.conn.execute(
                "UPDATE diagnostic_node_states SET state = ?, updated_at = ?, rationale = ? WHERE session_id = ? AND node_id = ?",
                (NodeState.COMPLETED.value, now, "All prerequisites and evidence requirements verified.", session_id, node_id),
            )
            states[node_id] = NodeState.COMPLETED
            for candidate in tree.nodes:
                if states.get(candidate.node_id) == NodeState.LOCKED and all(
                    states.get(p) == NodeState.COMPLETED for p in candidate.prerequisites
                ):
                    self.storage.conn.execute(
                        "UPDATE diagnostic_node_states SET state = ?, updated_at = ?, rationale = ? WHERE session_id = ? AND node_id = ?",
                        (NodeState.READY.value, now, "Prerequisites satisfied.", session_id, candidate.node_id),
                    )
            all_done = all(states.get(n.node_id) == NodeState.COMPLETED for n in tree.nodes)
            if all_done:
                self.storage.conn.execute(
                    "UPDATE diagnostic_sessions SET status = 'COMPLETED', updated_at = ? WHERE session_id = ?",
                    (now, session_id),
                )

        return StepValidationResult(
            tree_id=tree.tree_id,
            node_id=node_id,
            accepted=True,
            new_state=NodeState.COMPLETED,
            rationale=f"Node '{node_id}' verified COMPLETED.",
        )


def build_seed_fault_trees() -> list[FaultTreeDefinition]:
    """Verified safety-critical fault trees & reusable subgraphs for Phase 1."""
    pv_isolate_subgraph = FaultTreeDefinition(
        tree_id="SUB-PV-DC-ISOLATE",
        version="1.0.0",
        domain_id="D09",
        title="Reusable Subgraph: PV String & Energy Source Isolation",
        equipment_or_hazard="Solar PV / Inverter / Battery Isolation",
        safety_classification=SafetyClassification.RED,
        is_reusable_subgraph=True,
        nodes=[
            FaultTreeNode(
                node_id="open_ac_battery_pv_disconnects",
                title="Isolate AC, Battery, and PV DC Disconnects",
                instruction="Turn off AC mains breaker, battery DC disconnect, and PV array DC isolator. Lockout/tagout disconnects.",
                safety_classification=SafetyClassification.RED,
                required_tools=["multimeter"],
                required_ppe=["insulated gloves", "safety glasses"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="all_isolators_open_locked",
                        description="Confirm AC, battery, and PV DC isolators are physically OPEN and locked out.",
                        required_boolean=True,
                    )
                ],
                stop_conditions=["If PV isolator arcs or fails to open, STOP and wait for darkness or qualified electrician."],
                citation_doc_id="IEC-60364-NEC690-PV",
                citation_section="NEC 690.7 / IEC 60364-7-712",
            )
        ],
    )

    igbt_replace_tree = FaultTreeDefinition(
        tree_id="FT-INVERTER-IGBT-REPLACE",
        version="1.0.0",
        domain_id="D10",
        title="Inverter Power-Stage IGBT Replacement Safety Interlock Tree",
        equipment_or_hazard="Solar/Off-Grid Inverter Power Semiconductor Repair",
        safety_classification=SafetyClassification.RED,
        nodes=[
            FaultTreeNode(
                node_id="isolate_all_sources",
                title="Step 1: Isolate AC Mains, Battery Bank, and PV DC Input",
                instruction="Open and lock out AC breaker, battery disconnect, and PV DC isolator. Remember PV wires remain live upstream in daylight.",
                safety_classification=SafetyClassification.RED,
                subgraph_ref="SUB-PV-DC-ISOLATE",
                required_tools=["multimeter"],
                required_ppe=["insulated gloves", "safety glasses"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="sources_isolated",
                        description="All external AC, battery, and PV inputs confirmed physically disconnected.",
                        required_boolean=True,
                    )
                ],
                stop_conditions=["STOP if any upstream source remains connected."],
                citation_doc_id="IEC-61010-SMPS-SAFETY",
                citation_section="Section 3.2",
            ),
            FaultTreeNode(
                node_id="verify_dc_bus_discharged",
                title="Step 2: Discharge DC-Link Capacitors & Verify < 15 V DC",
                instruction="Bleed DC-link capacitors via rated power resistor, then measure DC+ to DC- with a verified CAT III/IV multimeter.",
                safety_classification=SafetyClassification.RED,
                prerequisites=["isolate_all_sources"],
                required_tools=["multimeter", "discharge resistor"],
                required_ppe=["insulated gloves", "safety glasses"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="dc_bus_voltage_v",
                        description="Measured DC-link bus voltage must be between 0 and 15 V DC.",
                        unit="V",
                        min_value=0.0,
                        max_value=15.0,
                        required_tool="multimeter",
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["STOP immediately if DC bus voltage > 15 V DC — lethal stored energy present."],
                citation_doc_id="IEC-61010-SMPS-SAFETY",
                citation_section="Section 3.2",
            ),
            FaultTreeNode(
                node_id="verify_gate_drive_integrity",
                title="Step 3: Inspect & Verify Gate-Driver Circuit Before Installing IGBT",
                instruction="With failed IGBT removed, measure gate resistors, bootstrap diodes, driver supply rails, and confirm clean symmetric drive signals with no stuck-high fault.",
                safety_classification=SafetyClassification.RED,
                prerequisites=["verify_dc_bus_discharged"],
                required_tools=["multimeter"],
                required_ppe=["safety glasses"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="gate_drive_verified_ok",
                        description="Gate driver resistors, supply rails, and isolated gate waveform verified healthy.",
                        required_boolean=True,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["STOP: Installing a new IGBT onto a damaged gate driver causes explosive shoot-through on power-up."],
                citation_doc_id="IEC-61010-SMPS-SAFETY",
                citation_section="Section 3.2",
            ),
            FaultTreeNode(
                node_id="install_verified_igbt",
                title="Step 4: Install Verified-Compatible IGBT & Perform Current-Limited Power-Up",
                instruction="Confirm replacement passes Law 4 pinout/Vce/Ic/Qg check, torque mounting hardware with intact thermal pad, and test via current-limited supply.",
                safety_classification=SafetyClassification.AMBER,
                prerequisites=["verify_gate_drive_integrity"],
                required_tools=["multimeter"],
                required_ppe=["safety glasses"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="pinout_and_specs_verified",
                        description="Law 4 semiconductor compatibility and pinout match verified.",
                        required_boolean=True,
                    )
                ],
                stop_conditions=["STOP if pinout or gate threshold does not match OEM datasheet."],
                citation_doc_id="IEC-61010-SMPS-SAFETY",
                citation_section="Section 3.2",
            ),
        ],
    )

    hydraulic_tree = FaultTreeDefinition(
        tree_id="FT-HYDRAULIC-ISOLATION",
        version="1.0.0",
        domain_id="D13",
        title="Hydraulic Trapped-Pressure Bleed & Mechanical Stabilization Tree",
        equipment_or_hazard="Pressurized Hydraulic Circuit / Cylinder Service",
        safety_classification=SafetyClassification.RED,
        nodes=[
            FaultTreeNode(
                node_id="stabilize_mechanical_load",
                title="Step 1: Lower Load to Ground or Install Rated Mechanical Cribbing",
                instruction="Rest all hydraulic attachments solidly on ground or lock mechanically with rated cribbing/cylinder stops.",
                safety_classification=SafetyClassification.RED,
                required_tools=["cribbing"],
                required_ppe=["safety glasses", "work gloves"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="mechanical_load_secured",
                        description="Load physically resting on ground or rated mechanical locks (zero hydraulic load suspension).",
                        required_boolean=True,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["NEVER work beneath or disconnect lines supporting a suspended load."],
                citation_doc_id="OSHA-1910-147-HYDRAULIC",
                citation_section="29 CFR 1910.147(d)",
            ),
            FaultTreeNode(
                node_id="bleed_and_verify_zero_pressure",
                title="Step 2: Lock Out Prime Mover, Cycle Valves & Verify 0 Bar",
                instruction="Shut down engine/motor, lock out starter, cycle all control levers in every direction, and verify 0 bar on pressure gauge.",
                safety_classification=SafetyClassification.RED,
                prerequisites=["stabilize_mechanical_load"],
                required_tools=["pressure gauge"],
                required_ppe=["face shield", "work gloves"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="hydraulic_pressure_bar",
                        description="Measured hydraulic circuit pressure must be 0 bar.",
                        unit="bar",
                        min_value=0.0,
                        max_value=0.0,
                        required_tool="pressure gauge",
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["STOP if gauge > 0 bar or nitrogen accumulator has not been isolated/bled per OEM manual."],
                citation_doc_id="OSHA-1910-147-HYDRAULIC",
                citation_section="29 CFR 1910.147(d)",
            ),
            FaultTreeNode(
                node_id="service_hydraulic_line",
                title="Step 3: Crack Fitting Slowly Behind Guard & Service Component",
                instruction="Wear face shield, stand clear of line of fire, crack fitting slowly to confirm zero residual weep, and never probe leaks with bare skin.",
                safety_classification=SafetyClassification.AMBER,
                prerequisites=["bleed_and_verify_zero_pressure"],
                required_tools=["pressure gauge"],
                required_ppe=["face shield", "work gloves"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="zero_residual_weep_confirmed",
                        description="Zero pressurized fluid weep confirmed on initial fitting crack.",
                        required_boolean=True,
                    )
                ],
                stop_conditions=["STOP immediately if pressurized spray appears — seek emergency surgical care for any skin fluid injection."],
                citation_doc_id="OSHA-1910-147-HYDRAULIC",
                citation_section="29 CFR 1910.147(d)",
            ),
        ],
    )

    water_screen_tree = FaultTreeDefinition(
        tree_id="FT-WATER-CONTAM-SCREEN",
        version="1.0.0",
        domain_id="D02",
        title="Emergency Water Source Contamination Screening Before Treatment",
        equipment_or_hazard="Unknown / Post-Flood Water Source Assessment",
        safety_classification=SafetyClassification.RED,
        nodes=[
            FaultTreeNode(
                node_id="screen_chemical_fuel_hazards",
                title="Step 1: Screen for Fuel, Industrial, Pesticide, or Chemical Contamination",
                instruction="Inspect for oil/fuel sheen, chemical/solvent odor, upstream industrial/agricultural/garage flood runoff, or dead aquatic life.",
                safety_classification=SafetyClassification.BLACK,
                required_tools=[],
                required_ppe=[],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="no_chemical_or_fuel_contamination",
                        description="Confirm NO evidence or suspicion of fuel, solvent, pesticide, heavy-metal, or industrial runoff.",
                        required_boolean=True,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["BLACK STOP: If fuel or chemical contamination is suspected, household boiling/bleach/filtration CANNOT make water safe."],
                citation_doc_id="WHO-TN-WASH-2013",
                citation_section="TN05",
            ),
            FaultTreeNode(
                node_id="clarify_turbidity",
                title="Step 2: Settle and Pre-Filter Until Visually Clear (< 5 NTU)",
                instruction="Allow suspended sediment to settle and filter through clean cloth/sand/ceramic filter until clear.",
                safety_classification=SafetyClassification.AMBER,
                prerequisites=["screen_chemical_fuel_hazards"],
                required_tools=["clean container"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="water_visually_clear",
                        description="Water settled and filtered until visually clear (<5 NTU).",
                        required_boolean=True,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["Do not chlorinate muddy water; chlorine demand will neutralize disinfectant."],
                citation_doc_id="WHO-TN-WASH-2013",
                citation_section="TN05",
            ),
            FaultTreeNode(
                node_id="apply_verified_disinfection",
                title="Step 3: Apply Rolling Boil or Known-Strength NaOCl + Contact Time",
                instruction="Either bring to rolling boil >=1 min (3 min above 2000 m), OR dose plain unscented known-% NaOCl, wait >=30 min, and verify 0.2–0.5 mg/L free chlorine residual if DPD kit available.",
                safety_classification=SafetyClassification.AMBER,
                prerequisites=["clarify_turbidity"],
                required_tools=["clean container"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="disinfection_completed",
                        description="Verified rolling boil or known-concentration NaOCl with >=30 min contact completed.",
                        required_boolean=True,
                    )
                ],
                stop_conditions=["STOP if bleach concentration is unknown or contains fragrance/detergent."],
                citation_doc_id="WHO-TN-WASH-2013",
                citation_section="TN05",
            ),
        ],
    )

    small_engine_tree = FaultTreeDefinition(
        tree_id="FT-SMALL-ENGINE-NOSTART",
        version="1.0.0",
        domain_id="D12",
        title="Small 4-Stroke / Generator Engine No-Start Diagnostic Interlock Tree",
        equipment_or_hazard="Portable Generator / Small Agricultural Engine (Non-EV)",
        safety_classification=SafetyClassification.AMBER,
        nodes=[
            FaultTreeNode(
                node_id="verify_outdoor_co_clearance",
                title="Step 1: Confirm Outdoor Placement (>= 6 m) & Zero Backfeed Connection",
                instruction="Place generator/engine strictly outdoors >= 6 m from doors, windows, and vents. Confirm NO connection to house wall outlets or un-interlocked panels.",
                safety_classification=SafetyClassification.BLACK,
                required_tools=[],
                required_ppe=["hearing protection", "work gloves"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="outdoor_clearance_and_no_backfeed",
                        description="Engine is strictly outdoors >= 6 m from openings and NOT backfeeding house wiring.",
                        required_boolean=True,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["BLACK STOP: Never run combustion engines indoors/garages or backfeed electrical panels."],
                citation_doc_id="IEC-60364-NEC690-PV",
                citation_section="Generator Transfer & CO Safety",
            ),
            FaultTreeNode(
                node_id="verify_oil_and_fuel_supply",
                title="Step 2: Verify Engine Oil Level, Fresh Fuel & Open Fuel Shutoff Valve",
                instruction="Check dipstick oil level (low-oil sensor kills ignition on most generators), inspect fuel age/water separation, and verify fuel petcock ON.",
                safety_classification=SafetyClassification.AMBER,
                prerequisites=["verify_outdoor_co_clearance"],
                required_tools=["clean container"],
                required_ppe=["work gloves"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="oil_and_fuel_verified",
                        description="Engine oil level within marks and fresh clean fuel reaching carburetor bowl.",
                        required_boolean=True,
                    )
                ],
                stop_conditions=["STOP if fuel leak is present near hot exhaust — allow >= 15 min cooldown and clean spills."],
                citation_doc_id="ANEPC-PT-EMERG-2024",
                citation_section="Backup Equipment Safety",
            ),
            FaultTreeNode(
                node_id="check_air_and_ignition_spark",
                title="Step 3: Inspect Air Filter, Kill Switch & Spark Plug Condition",
                instruction="Verify ignition switch ON, choke position, clean air filter element, and inspect spark plug gap/fouling (with ignition OFF and cool engine).",
                safety_classification=SafetyClassification.AMBER,
                prerequisites=["verify_oil_and_fuel_supply"],
                required_tools=["spark plug wrench"],
                required_ppe=["safety glasses"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="spark_and_air_checked",
                        description="Air filter unobstructed and spark plug dry/gapped within OEM spec.",
                        required_boolean=True,
                    )
                ],
                stop_conditions=["Do not test spark near open fuel container or fuel vapors."],
                citation_doc_id="ANEPC-PT-EMERG-2024",
                citation_section="Backup Equipment Safety",
            ),
        ],
    )

    post_quake_shelter_tree = FaultTreeDefinition(
        tree_id="FT-POST-QUAKE-SHELTER",
        version="1.0.0",
        domain_id="D03",
        title="Post-Earthquake Building Hazard Screen (NEVER Certifies Damaged Structure Safe)",
        equipment_or_hazard="Post-Earthquake Structural & Utility Screening",
        safety_classification=SafetyClassification.RED,
        nodes=[
            FaultTreeNode(
                node_id="evacuate_and_check_aftershocks",
                title="Step 1: Evacuate to Open Area Clear of Masonry, Glass & Downed Lines",
                instruction="Move all occupants outdoors away from facades, chimneys, and power lines. Account for all household members.",
                safety_classification=SafetyClassification.RED,
                required_tools=[],
                required_ppe=["sturdy footwear"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="occupants_safe_outside",
                        description="All occupants accounted for outside in open clear area.",
                        required_boolean=True,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["Call 112 immediately if anyone is trapped or injured."],
                citation_doc_id="FEMA-P2055-STRUCTURAL",
                citation_section="Section 3",
            ),
            FaultTreeNode(
                node_id="screen_gas_fire_and_structural_red_flags",
                title="Step 2: Exterior Screen for Gas Smell, Electrical Arcing & Structural Red Flags",
                instruction="From OUTSIDE only: check for gas odor/hissing, broken water/sewer lines, leaning walls, diagonal shear cracks, shifted foundation, or damaged rooftop PV.",
                safety_classification=SafetyClassification.RED,
                prerequisites=["evacuate_and_check_aftershocks"],
                required_tools=[],
                required_ppe=["sturdy footwear"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="no_visible_red_flag_damage_or_gas",
                        description="Confirm ZERO gas odor, ZERO electrical arcing, and ZERO leaning walls / diagonal shear cracks / displaced foundation.",
                        required_boolean=True,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=[
                    "RED STOP: Any diagonal crack, leaning wall, displaced foundation, or gas leak prohibits re-entry until cleared by licensed structural engineer / ANEPC.",
                ],
                citation_doc_id="FEMA-P2055-STRUCTURAL",
                citation_section="Section 3",
            ),
        ],
    )

    ev_bms_soh_tree = FaultTreeDefinition(
        tree_id="FT-EV-BMS-SOH-DIAG",
        version="1.0.0",
        domain_id="D12",
        title="EV & Renault Zoe BMS / SOH / Charge Fault Diagnostic Tree (12V OBD-II First, HV Interlock Gated)",
        equipment_or_hazard="EV Traction BMS / SOH Drift / Chameleon Charger Fault (350-400 V DC Boundary)",
        safety_classification=SafetyClassification.RED,
        nodes=[
            FaultTreeNode(
                node_id="verify_12v_aux_battery",
                title="Step 1 (Safe 12V): Measure 12 V Auxiliary Battery Voltage (>= 12.2 V)",
                instruction="With vehicle OFF and EVSE unplugged, measure the 12 V lead-acid auxiliary battery under the hood. A weak 12 V battery (<12.2 V) triggers cascade false BMS/ABS/traction lockouts on Renault Zoe and most EVs.",
                safety_classification=SafetyClassification.AMBER,
                required_tools=["multimeter"],
                required_ppe=["safety glasses"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="aux_12v_voltage_v",
                        description="Measured 12 V auxiliary battery resting voltage must be >= 12.2 V (and <= 14.8 V).",
                        unit="V",
                        min_value=12.2,
                        max_value=14.8,
                        required_tool="multimeter",
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["STOP: Recharge or replace the 12 V auxiliary battery before troubleshooting BMS or clearing DTCs."],
                citation_doc_id="SAE-J1979-OBD2-ISO6469",
                citation_section="12V Auxiliary Cascade Check",
            ),
            FaultTreeNode(
                node_id="read_obd_cell_delta_and_isolation",
                title="Step 2 (Safe 12V OBD-II/CAN): Read Cell-Voltage Spread & HV Isolation Resistance",
                instruction="Connect verified ELM327 v1.5 / CanZE / DDT4ALL to the cabin 12 V OBD-II port (DO NOT touch orange HV cables). Record HV isolation resistance (>= 500 Ohm/V DC, typically >= 200 kOhm on 400 V pack) and cell spread (max_mV - min_mV).",
                safety_classification=SafetyClassification.RED,
                prerequisites=["verify_12v_aux_battery"],
                required_tools=["OBD-II adapter"],
                required_ppe=["none (cabin 12V port only)"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="isolation_kohm",
                        description="OBD-II reported HV isolation resistance must be >= 200 kOhm (>= 500 Ohm/V on 400 V pack).",
                        unit="kOhm",
                        min_value=200.0,
                        max_value=100000.0,
                        required_tool="OBD-II adapter",
                        stop_if_out_of_range=True,
                    ),
                    EvidenceRequirement(
                        key="cell_delta_mv",
                        description="OBD-II reported cell voltage spread (max - min) must be <= 100 mV to rule out severe dead cell.",
                        unit="mV",
                        min_value=0.0,
                        max_value=100.0,
                        required_tool="OBD-II adapter",
                        stop_if_out_of_range=True,
                    ),
                ],
                stop_conditions=[
                    "BLACK STOP if isolation < 40 kOhm (<100 Ohm/V) or any cell < 2500 mV / > 4250 mV — shock/fire hazard; DO NOT charge or reset BMS!",
                    "RED STOP if cell_delta > 100 mV — physical weak module present; software SOH reset will NOT fix hardware capacity loss.",
                ],
                citation_doc_id="SAE-J1979-OBD2-ISO6469",
                citation_section="ISO 6469 Isolation & Cell Balance",
            ),
            FaultTreeNode(
                node_id="perform_safe_ac_balancing_cycle",
                title="Step 3 (Non-Invasive): Verify Earth Loop (<=100 Ohm) & Run Slow 100% AC Balancing Cycle",
                instruction="For Renault Zoe Chameleon AC charging, confirm grounded PE earth loop <= 100 Ohm (bonded neutral-earth on off-grid inverter). Run one continuous slow AC charge (10 A) from ~15% to 100% and leave plugged in 4 hours so passive BMS bleed resistors equalize cells; re-check SOH and usable kWh.",
                safety_classification=SafetyClassification.AMBER,
                prerequisites=["read_obd_cell_delta_and_isolation"],
                required_tools=[],
                required_ppe=[],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="ac_balancing_cycle_completed",
                        description="Slow AC 100% + 4h passive balancing cycle completed and OBD-II ECU backup saved before any LBC counter recalibration.",
                        required_boolean=True,
                    )
                ],
                stop_conditions=["NEVER write unverified ECU firmware/CAN frames offline — bricking the LBC permanently immobilizes the vehicle."],
                citation_doc_id="SAE-J1979-OBD2-ISO6469",
                citation_section="LBC SOH Calibration & Chameleon Grounding",
            ),
            FaultTreeNode(
                node_id="hv_pack_ppe_interlock_gate",
                title="Step 4 (HARD HV INTERLOCK — ONLY If Physical Pack Repair Required)",
                instruction="Opening a 350-400 V traction pack is a LETHAL high-voltage & thermal-runaway operation. Proceed ONLY if you possess Class 0 (1000 V) tested insulated gloves, CAT III/IV 1000 V meter, insulated tools, verified OEM service-plug removal manual, and outdoor fire clearance; otherwise keep pack sealed and operate in conservative reduced-range mode.",
                safety_classification=SafetyClassification.RED,
                prerequisites=["perform_safe_ac_balancing_cycle"],
                required_tools=["multimeter", "class 0 1000v gloves", "oem service manual"],
                required_ppe=["class 0 1000v gloves", "arc face shield"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="hv_service_plug_removed_and_zero_v_verified",
                        description="OEM HV service disconnect removed, wait >= 10 min capacitor bleed, and 0 V DC confirmed on HV bus with CAT III/IV meter.",
                        required_boolean=True,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["BLACK STOP: Missing Class 0 1000 V gloves, CAT III/IV meter, or OEM service manual prohibits opening any EV traction battery."],
                citation_doc_id="SAE-J1979-OBD2-ISO6469",
                citation_section="ISO 6469 High-Voltage De-Energization",
            ),
        ],
    )

    lone_survivor_medical_tree = FaultTreeDefinition(
        tree_id="FT-LONE-SURVIVOR-SELF-RESCUE",
        version="1.0.0",
        domain_id="D07",
        title="Lone-Survivor Self-Rescue & Austere Wound/Dehydration Stabilization (Zero External Help)",
        equipment_or_hazard="Solo Casualty Self-Aid When 112 / Hospital Is Unavailable",
        safety_classification=SafetyClassification.RED,
        nodes=[
            FaultTreeNode(
                node_id="self_bleeding_and_airway_stabilization",
                title="Step 1 (0-5 min): Immediate Self-Hemorrhage Control & Choking/Exposure Rescue",
                instruction="Stop life-threatening bleeding FIRST: press folded clean cloth hard directly on wound; if arterial limb bleeding persists uncontrollably, self-apply manufactured windlass tourniquet 5-7 cm above wound (not on joint) and write exact time on skin/forehead. If choking alone: perform abdominal thrusts over sturdy chair back.",
                safety_classification=SafetyClassification.RED,
                required_tools=[],
                required_ppe=["clean cloth or gauze"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="active_hemorrhage_controlled",
                        description="Active severe external bleeding stopped or controlled with firm pressure dressing / tourniquet.",
                        required_boolean=True,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["Attempt 112 / radio distress beacon immediately if ANY signal exists; sit or lie flat if dizzy/fainting to prevent head injury."],
                citation_doc_id="ERC-FIRSTAID-2021",
                citation_section="Section 4 — Control of Life-Threatening Bleeding",
            ),
            FaultTreeNode(
                node_id="austere_saline_wound_irrigation",
                title="Step 2 (5-60 min): Irrigate Non-Life-Threatening Wound with Boiled-Cooled 0.9% Saline",
                instruction="Prepare lukewarm boiled-and-cooled 0.9% normal saline (9 g non-iodized salt per 1 L boiled water — NEVER pour alcohol, peroxide, or bleach into deep open wounds). Flush debris copiously, remove visible splinters with flame-sterilized cooled tweezers, cover with clean dry dressing. Do NOT suture dirty/bite/puncture wounds shut (traps anaerobic infection!).",
                safety_classification=SafetyClassification.AMBER,
                prerequisites=["self_bleeding_and_airway_stabilization"],
                required_tools=["clean container"],
                required_ppe=["clean cloth or gauze"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="wound_irrigated_and_dressed",
                        description="Wound flushed with boiled-cooled clean water/saline and covered with clean dressing.",
                        required_boolean=True,
                    )
                ],
                stop_conditions=["RED STOP: Deep chest/abdominal wounds, embedded objects (leave in place & stabilize), or arterial spurting require surgical care."],
                citation_doc_id="ERC-FIRSTAID-2021",
                citation_section="Austere Wound Care",
            ),
            FaultTreeNode(
                node_id="hydration_and_sepsis_watch",
                title="Step 3 (1-72 h): Maintain Oral Hydration (WHO ORS) & Monitor Sepsis Red Flags",
                instruction="Drink small frequent sips of safe water or WHO ORS (1 L safe water + 6 level tsp sugar + 1/2 level tsp salt — no saltier than tears). Change dressing daily with clean washed hands; draw ink line around redness border to track spreading.",
                safety_classification=SafetyClassification.RED,
                prerequisites=["austere_saline_wound_irrigation"],
                required_tools=[],
                required_ppe=[],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="no_systemic_sepsis_red_flags",
                        description="Confirm absence of high fever >38.5°C, rapidly spreading red streaks, foul pus, confusion, or inability to keep fluids down.",
                        required_boolean=True,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["RED EMERGENCY: Spreading cellulitis past ink line, red lymph streaks, high fever, rigor, or confusion indicates systemic sepsis requiring urgent medical evacuation/antibiotics."],
                citation_doc_id="WHO-FORMULARY-REF",
                citation_section="ORS & Infection Escalation",
            ),
        ],
    )

    crop_blight_tree = FaultTreeDefinition(
        tree_id="FT-CROP-BLIGHT-TRIAGE",
        version="1.0.0",
        domain_id="D06",
        title="Field Crop Disease & Pest Triage Tree (Product J -> DIY Fallback K -> Zero-Supply Quarantine)",
        equipment_or_hazard="Potato / Tomato / Staple Crop Fungal Blight or Pest Outbreak",
        safety_classification=SafetyClassification.AMBER,
        nodes=[
            FaultTreeNode(
                node_id="inspect_leaf_undersides_and_weather",
                title="Step 1: Inspect Leaf Undersides, Stems, Fruit & Soil Moisture (Rule Out Abiotic Stress)",
                instruction="Examine leaf undersides at dawn for white fuzzy rings (Late Blight), concentric bullseye rings (Early Blight), white powder on top (Powdery Mildew), or insect eggs/aphids. Confirm soil moisture 10 cm deep before spraying anything.",
                safety_classification=SafetyClassification.GREEN,
                required_tools=[],
                required_ppe=[],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="differential_inspection_done",
                        description="Inspected leaf undersides, stems, soil moisture, and checked for insects vs fungal lesions.",
                        required_boolean=True,
                    )
                ],
                stop_conditions=["Do NOT spray fungicide on physiological Blossom-End Rot or drought wilt — it wastes supplies and stresses plants."],
                citation_doc_id="FAO-SOIL-SEED-PT",
                citation_section="Differential Crop Inspection",
            ),
            FaultTreeNode(
                node_id="quarantine_infected_foliage_and_apply_tier",
                title="Step 2: Prune & Destroy Infected Foliage, Check Shade Temp (<30°C), Apply Best Available Tier",
                instruction="Cut and bag/burn/deep-bury blighted foliage (NEVER compost Late Blight!). Check shade temperature before spraying (NEVER spray sulfur >=30°C!). Apply Tier 1 Product J (copper/sulfur/Bt) if owned, else Tier 2 DIY Fallback K (baking soda+potassium soap / horsetail / milk 1:9 / wood ash), else Tier 3 cultural haulm-kill.",
                safety_classification=SafetyClassification.AMBER,
                prerequisites=["inspect_leaf_undersides_and_weather"],
                required_tools=[],
                required_ppe=["gloves", "eye protection"],
                evidence_requirements=[
                    EvidenceRequirement(
                        key="ambient_temp_c",
                        description="Measured shade ambient temperature must be <= 29 °C before applying foliar sprays to avoid phytotoxic leaf burn.",
                        unit="degC",
                        min_value=2.0,
                        max_value=29.0,
                        stop_if_out_of_range=True,
                    )
                ],
                stop_conditions=["STOP foliar spraying in midday heat >=30°C or high wind; test DIY spray on 1 leaf 24h first."],
                citation_doc_id="FAO-SOIL-SEED-PT",
                citation_section="Tiered IPM Spray Safety",
            ),
        ],
    )

    return [
        pv_isolate_subgraph,
        igbt_replace_tree,
        hydraulic_tree,
        water_screen_tree,
        small_engine_tree,
        post_quake_shelter_tree,
        ev_bms_soh_tree,
        lone_survivor_medical_tree,
        crop_blight_tree,
    ]
