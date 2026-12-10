"""Survival Scenario Registry, Compound Cascade Resolver & Open-World Detector (Sections 2 & 4.5)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from edge_runtime.storage.db import AegisStorage
from schemas.survival.models import SurvivalScenario


@dataclass(frozen=True)
class ServiceDependency:
    service_id: str
    label: str
    depends_on: tuple[str, ...]
    remediation_hint: str


# Section 4.5 — Linked Essential Infrastructure Dependency Graph
ESSENTIAL_SERVICE_GRAPH: dict[str, ServiceDependency] = {
    "potable_water_delivery": ServiceDependency(
        service_id="potable_water_delivery",
        label="Safe Drinking Water Delivery",
        depends_on=("water_quality_verification", "water_treatment_filtration", "plumbing_storage", "water_pumping"),
        remediation_hint="Confirm water source safety and treatment before restoring distribution.",
    ),
    "water_pumping": ServiceDependency(
        service_id="water_pumping",
        label="Well / Pressure Pump",
        depends_on=("water_source_uncontaminated", "electrical_energy_supply", "pump_mechanical_ok"),
        remediation_hint="Identify whether failure is upstream electrical supply, dry/contaminated source, or pump fault.",
    ),
    "water_treatment_filtration": ServiceDependency(
        service_id="water_treatment_filtration",
        label="Filtration & Disinfection",
        depends_on=("water_source_uncontaminated", "disinfectant_or_boil_fuel"),
        remediation_hint="Screen out chemical/fuel contamination first; clarify turbid water before disinfection.",
    ),
    "water_quality_verification": ServiceDependency(
        service_id="water_quality_verification",
        label="Water-Quality Verification (DPD / Boil)",
        depends_on=("water_treatment_filtration",),
        remediation_hint="Verify free chlorine residual (0.2–0.5 mg/L) or verified rolling boil.",
    ),
    "electrical_energy_supply": ServiceDependency(
        service_id="electrical_energy_supply",
        label="Off-Grid / Backup Electrical Energy",
        depends_on=("battery_bms_healthy", "solar_pv_or_generator_safe"),
        remediation_hint="Check battery SOC/BMS protection and safe outdoor generator/PV status.",
    ),
    "medication_cold_chain": ServiceDependency(
        service_id="medication_cold_chain",
        label="Temperature-Controlled Medication Storage",
        depends_on=("electrical_energy_supply", "refrigeration_unit_ok", "calibrated_thermometer"),
        remediation_hint="Preserve thermal mass, monitor actual °C, and shed non-critical loads to prioritize medical cooling.",
    ),
}


def resolve_blocking_dependency(
    target_service: str, failed_components: set[str]
) -> list[dict[str, str]]:
    """Walk the dependency graph bottom-up to pinpoint the actual root blocking dependency (Section 4.5)."""
    visited: set[str] = set()
    root_blockers: list[dict[str, str]] = []

    def dfs(node_id: str) -> bool:
        if node_id in visited:
            return node_id in failed_components
        visited.add(node_id)
        node = ESSENTIAL_SERVICE_GRAPH.get(node_id)
        child_failed = False
        if node:
            for dep in node.depends_on:
                if dfs(dep):
                    child_failed = True
        if node_id in failed_components and not child_failed:
            root_blockers.append(
                {
                    "blocking_component": node_id,
                    "label": node.label if node else node_id.replace("_", " ").title(),
                    "action": node.remediation_hint if node else f"Address upstream failure in '{node_id}' first.",
                }
            )
            return True
        return child_failed or (node_id in failed_components)

    dfs(target_service)
    return root_blockers


class ScenarioRegistry:
    """Loads formal Survival Scenario Registry and detects open-world unmapped combinations."""

    def __init__(self, registry_path: Path) -> None:
        raw = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
        self.scenarios: list[SurvivalScenario] = [SurvivalScenario(**s) for s in raw["scenarios"]]
        self.by_id: dict[str, SurvivalScenario] = {s.scenario_id: s for s in self.scenarios}

    def match(self, query: str, context_hazards: list[str] | None = None) -> list[tuple[SurvivalScenario, int]]:
        """Score matching scenarios, preferring compound cascades when multiple constituent hazards appear."""
        text = f"{query} {' '.join(context_hazards or [])}".lower()
        scored: list[tuple[SurvivalScenario, int]] = []
        for scn in self.scenarios:
            score = 0
            for kw in scn.keywords:
                kw_l = kw.lower()
                if kw_l in text:
                    score += 3 if " " in kw_l else 1
                else:
                    # Partial token overlap for compound phrases
                    parts = [p for p in kw_l.split() if len(p) > 3]
                    if len(parts) >= 2 and all(p in text for p in parts):
                        score += 3
            if score > 0:
                if scn.is_compound and score >= 3:
                    score += 2
                scored.append((scn, score))
        scored.sort(key=lambda pair: (-pair[1], not pair[0].is_compound))
        return scored

    def detect_open_world(
        self,
        query: str,
        matched: list[tuple[SurvivalScenario, int]],
        detected_hazards: list[str],
        storage: AegisStorage | None = None,
    ) -> dict[str, Any]:
        """Section 2.6 — Detect scenarios absent from registry and optionally record for future corpus growth."""
        if matched and matched[0][1] >= 2:
            return {"is_open_world": False, "unresolved_id": None}

        unresolved_id = f"OPEN-{uuid.uuid4().hex[:10].upper()}"
        known = [f"Detected hazard classes: {', '.join(detected_hazards) or 'NONE'}"]
        unknown = [
            "Exact scenario combination is not represented in the verified Survival Scenario Registry.",
            "Site-specific equipment ratings, local environmental measurements, and professional guidance are unverified.",
        ]
        conservative = (
            "Prioritize immediate life safety, distance from unknown hazards, call 112/local emergency services if available, "
            "and avoid speculative technical improvisations."
        )
        if storage is not None:
            storage.log_unresolved_scenario(
                unresolved_id=unresolved_id,
                query_text=query,
                detected_hazards=detected_hazards,
                known_facts=known,
                unknown_facts=unknown,
                conservative_action=conservative,
            )
        return {
            "is_open_world": True,
            "unresolved_id": unresolved_id,
            "known_facts": known,
            "unknown_facts": unknown,
            "conservative_action": conservative,
        }
