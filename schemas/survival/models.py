"""Survival scenarios, cascades, context, inventory, coverage, and answer schemas."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from schemas.evidence.models import Citation, UncertaintyClass
from schemas.safety.models import Jurisdiction, LanguageCode, SafetyClassification


class TimeHorizon(str, Enum):
    """Section 0.2 — seven survival operational periods."""

    IMMEDIATE_0_5M = "0-5 minutes"
    STABILIZE_5_60M = "5-60 minutes"
    SHORT_1_24H = "1-24 hours"
    SUSTAIN_24_72H = "24-72 hours"
    EXTENDED_3_30D = "3-30 days"
    RECOVERY_1_12M = "1-12 months"
    LONG_TERM_1Y_PLUS = "1+ years"


class OperationalEnvironment(str, Enum):
    """Section 0.3 — twelve supported operational environments."""

    URBAN_APARTMENT = "urban_apartment"
    SUBURBAN_HOME = "suburban_home"
    RURAL_HOUSE_FARM = "rural_house_farm"
    REMOTE_CABIN = "remote_cabin"
    FOREST_MOUNTAIN_WILDERNESS = "forest_mountain_wilderness"
    COASTAL = "coastal"
    EXTREME_COLD_HEAT = "extreme_cold_heat"
    FLOODED_DAMAGED_BUILDING = "flooded_damaged_building"
    INDUSTRIAL_AGRICULTURAL = "industrial_agricultural"
    VEHICLE_MOBILE_WORKSHOP = "vehicle_mobile_workshop"
    TEMPORARY_SHELTER = "temporary_shelter"
    PROLONGED_OUTAGE_AREA = "prolonged_outage_area"


class CoverageStatus(str, Enum):
    """Section 13 — mandatory coverage audit status vocabulary."""

    VERIFIED = "VERIFIED"
    VERIFIED_WITH_RESTRICTIONS = "VERIFIED WITH RESTRICTIONS"
    REFERENCE_ONLY = "REFERENCE ONLY"
    PARTIALLY_COVERED = "PARTIALLY COVERED"
    UNVERIFIED = "UNVERIFIED"
    NOT_SUPPORTED = "NOT SUPPORTED"


class SurvivalContext(BaseModel):
    """Section 4.1 — structured local context (sensitive fields encrypted at rest)."""

    model_config = ConfigDict(extra="forbid")

    context_id: str = Field(default="default")
    geographic_region: str = "Portugal"
    jurisdiction: Jurisdiction = Jurisdiction.PT
    language: LanguageCode = LanguageCode.EN
    terrain: str | None = None
    season: str | None = None
    observed_weather: str | None = None
    num_people: int | None = Field(default=None, ge=1, le=500)
    vulnerability_requirements: list[str] = Field(default_factory=list)
    pets_or_livestock: list[str] = Field(default_factory=list)
    building_type: OperationalEnvironment | None = None
    available_energy: dict[str, Any] = Field(default_factory=dict)
    available_potable_water_liters: float | None = Field(default=None, ge=0.0)
    water_storage_liters: float | None = Field(default=None, ge=0.0)
    food_inventory_summary: dict[str, Any] = Field(default_factory=dict)
    critical_medication_dependencies: list[str] = Field(default_factory=list)
    transportation: list[str] = Field(default_factory=list)
    communication_equipment: list[str] = Field(default_factory=list)
    available_tools: list[str] = Field(default_factory=list)
    current_hazards: list[str] = Field(default_factory=list)
    remaining_resources: dict[str, Any] = Field(default_factory=dict)
    known_equipment_faults: list[str] = Field(default_factory=list)
    hours_since_incident: float | None = Field(default=None, ge=0.0)
    evacuation_status: str = "unknown"
    confirmed_by_user: bool = False
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SurvivalScenario(BaseModel):
    """Formal Survival Scenario Registry entry (Section 2)."""

    model_config = ConfigDict(extra="forbid")

    scenario_id: str = Field(..., min_length=3)
    family: str = Field(..., pattern=r"^(natural_disaster|tech_infrastructure|social_supply|medical_public_health|compound_cascade)$")
    title: str
    time_horizons: list[TimeHorizon]
    environments: list[OperationalEnvironment]
    domains: list[str]
    safety_classification: SafetyClassification
    keywords: list[str]
    immediate_hazards: list[str]
    required_protections: list[str]
    dependency_order: list[str] = Field(default_factory=list)
    is_compound: bool = False
    constituent_scenarios: list[str] = Field(default_factory=list)
    known_limitations: list[str] = Field(default_factory=list)


class EmergencyAnswer(BaseModel):
    """Section 4.3 — Standard 7-Section Emergency Answer Format."""

    model_config = ConfigDict(extra="forbid")

    classification: SafetyClassification
    time_horizon: TimeHorizon
    scenario_id: str | None = None
    open_world_unresolved: bool = False
    immediate_action: list[str] = Field(..., min_length=1)
    danger_stop_conditions: list[str] = Field(..., min_length=1)
    required_resources: list[str] = Field(default_factory=list)
    missing_resources: list[str] = Field(default_factory=list)
    verified_procedure: list[str] = Field(default_factory=list)
    check_the_result: list[str] = Field(default_factory=list)
    if_unsuccessful: list[str] = Field(..., min_length=1)
    sources: list[Citation] = Field(default_factory=list)
    assumptions_and_uncertainty: list[str] = Field(default_factory=list)
    uncertainty_class: UncertaintyClass = UncertaintyClass.OFFICIAL_PROCEDURE
    abstention_notice: str | None = None

    def render_text(self) -> str:
        lines: list[str] = [
            f"[SAFETY: {self.classification.value} | HORIZON: {self.time_horizon.value}]",
            "",
            "IMMEDIATE ACTION",
            *[f"- {item}" for item in self.immediate_action],
            "",
            "DANGER / STOP CONDITIONS",
            *[f"- {item}" for item in self.danger_stop_conditions],
            "",
            "REQUIRED RESOURCES",
            *([f"- {item}" for item in self.required_resources] or ["- None specified"]),
        ]
        if self.missing_resources:
            lines.append("MISSING RESOURCES / UNVERIFIED DEPENDENCIES")
            lines.extend([f"- {item}" for item in self.missing_resources])
        lines.extend([
            "",
            "VERIFIED PROCEDURE",
            *([f"{i}. {step}" for i, step in enumerate(self.verified_procedure, 1)] or ["- Abstaining: no verified procedure supports safe execution under current conditions."]),
            "",
            "CHECK THE RESULT",
            *([f"- {item}" for item in self.check_the_result] or ["- Confirm absence of immediate hazards before proceeding."]),
            "",
            "IF UNSUCCESSFUL",
            *[f"- {item}" for item in self.if_unsuccessful],
            "",
            "SOURCE",
        ])
        if self.sources:
            for cit in self.sources:
                lines.append(
                    f"- {cit.doc_id} | {cit.title} ({cit.edition_or_revision}, {cit.published_at}) "
                    f"[{cit.section_or_page}] [{cit.verification_status.value} / {cit.uncertainty_class.value}]"
                )
        else:
            lines.append("- No verified local source matched this scenario; conservative safety principles applied.")
        if self.abstention_notice:
            lines.extend(["", f"ABSTENTION NOTICE: {self.abstention_notice}"])
        return "\n".join(lines)


class InventoryItem(BaseModel):
    """Domain 22 — Household survival resource inventory record."""

    model_config = ConfigDict(extra="forbid")

    item_id: str = Field(..., min_length=2)
    category: str = Field(..., pattern=r"^(water|food|fuel|battery|tool|ppe|spare_part|medication|comms|other)$")
    name: str = Field(..., min_length=2)
    quantity: float = Field(..., ge=0.0)
    unit: str = Field(..., min_length=1)
    location: str = "unspecified"
    expiration_date: str | None = None
    daily_consumption_rate: float | None = Field(default=None, ge=0.0)
    notes: str = ""
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CoverageMatrixEntry(BaseModel):
    """Section 13 — machine-readable coverage audit entry."""

    model_config = ConfigDict(extra="forbid")

    domain_id: str = Field(..., pattern=r"^D(0[1-9]|1[0-9]|2[0-4])$")
    domain_name: str
    hazard: str
    scenario: str
    time_horizon: list[TimeHorizon]
    user_environments: list[OperationalEnvironment]
    source_availability: str
    source_authority: str
    supported_tasks: list[str]
    required_equipment: list[str]
    geographic_applicability: list[str]
    safety_classification: SafetyClassification
    deterministic_tools: list[str]
    procedures: list[str]
    tests: list[str]
    known_limitations: list[str]
    coverage_status: CoverageStatus
    has_hazard_recognition: bool = False
    has_source_coverage: bool = False
    has_action_abstention: bool = False
    has_resource_requirements: bool = False
    has_adversarial_testing: bool = False
    has_safe_fallback: bool = False
