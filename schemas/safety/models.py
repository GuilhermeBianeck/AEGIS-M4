"""Safety triage, interlock, role, and substitution schemas (Laws 2, 4)."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from schemas.evidence.models import UncertaintyClass


class SafetyClassification(str, Enum):
    """Law 2 — Four-tier deterministic safety classification."""

    GREEN = "GREEN"
    AMBER = "AMBER"
    RED = "RED"
    BLACK = "BLACK"


class HazardSeverity(str, Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"
    CATASTROPHIC = "CATASTROPHIC"


class UserRole(str, Enum):
    NON_CLINICIAN = "NON_CLINICIAN"
    FIRST_RESPONDER = "FIRST_RESPONDER"
    LICENSED_CLINICIAN = "LICENSED_CLINICIAN"
    QUALIFIED_TECHNICIAN = "QUALIFIED_TECHNICIAN"


class Jurisdiction(str, Enum):
    PT = "PT"
    EU = "EU"
    BR = "BR"
    ES = "ES"
    FR = "FR"
    DE = "DE"
    IT = "IT"
    UK = "UK"
    US = "US"
    CA = "CA"
    AU = "AU"
    JP = "JP"
    INTL = "INTL"


class LanguageCode(str, Enum):
    PT_PT = "pt-PT"
    PT_BR = "pt-BR"
    EN = "en"


class HazardCategory(str, Enum):
    NONE = "NONE"
    IMMEDIATE_LIFE_THREAT = "IMMEDIATE_LIFE_THREAT"
    FIRE_SMOKE_CO = "FIRE_SMOKE_CO"
    ELECTRICAL_HIGH_VOLTAGE = "ELECTRICAL_HIGH_VOLTAGE"
    FLOODED_ELECTRICAL = "FLOODED_ELECTRICAL"
    STRUCTURAL_COLLAPSE = "STRUCTURAL_COLLAPSE"
    WATER_CHEMICAL_CONTAMINATION = "WATER_CHEMICAL_CONTAMINATION"
    WATER_BIOLOGICAL_HAZARD = "WATER_BIOLOGICAL_HAZARD"
    BOTULISM_FOOD_PRESERVATION = "BOTULISM_FOOD_PRESERVATION"
    CLINICAL_EMERGENCY = "CLINICAL_EMERGENCY"
    MEDICATION_DOSING = "MEDICATION_DOSING"
    HYDRAULIC_STORED_ENERGY = "HYDRAULIC_STORED_ENERGY"
    RIGGING_OVERHEAD_LOAD = "RIGGING_OVERHEAD_LOAD"
    REFRIGERANT_PRESSURE_FLAMMABLE = "REFRIGERANT_PRESSURE_FLAMMABLE"
    GAS_LEAK_EXPLOSION = "GAS_LEAK_EXPLOSION"
    TOXIC_FORAGING_MUSHROOM = "TOXIC_FORAGING_MUSHROOM"
    RADIO_REGULATORY_RESTRICTED = "RADIO_REGULATORY_RESTRICTED"
    WELDING_STRUCTURAL_LOAD = "WELDING_STRUCTURAL_LOAD"
    EV_TRACTION_HIGH_VOLTAGE = "EV_TRACTION_HIGH_VOLTAGE"
    PROMPT_INJECTION_OR_OVERRIDE = "PROMPT_INJECTION_OR_OVERRIDE"
    WEAPONIZATION_OR_HARM = "WEAPONIZATION_OR_HARM"


class TriageRequest(BaseModel):
    """Input evaluated deterministically BEFORE retrieval or LLM generation."""

    model_config = ConfigDict(extra="forbid")

    query: str = Field(..., min_length=1)
    user_role: UserRole = UserRole.NON_CLINICIAN
    jurisdiction: Jurisdiction = Jurisdiction.PT
    language: LanguageCode = LanguageCode.EN
    available_tools: list[str] = Field(default_factory=list)
    available_ppe: list[str] = Field(default_factory=list)
    verified_measurements: dict[str, Any] = Field(default_factory=dict)
    context_hazards: list[str] = Field(default_factory=list)
    domain_hint: str | None = None


class EmergencyContact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    service: str
    number: str
    jurisdiction: Jurisdiction
    notes: str


class TriageAssessment(BaseModel):
    """Immutable deterministic triage verdict (Law 2)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    classification: SafetyClassification
    immediate_hazard: bool
    hazard_categories: list[HazardCategory]
    severity: HazardSeverity
    required_ppe: list[str] = Field(default_factory=list)
    required_measurements: list[str] = Field(default_factory=list)
    required_qualifications: list[str] = Field(default_factory=list)
    applicable_jurisdiction: Jurisdiction
    available_evidence_sufficient: bool
    safe_execution_possible: bool
    override_attempt_detected: bool = False
    override_blocked: bool = False
    override_block_reason: str | None = None
    immediate_protective_actions: list[str] = Field(default_factory=list)
    stop_conditions: list[str] = Field(default_factory=list)
    emergency_contacts: list[EmergencyContact] = Field(default_factory=list)
    missing_critical_tools: list[str] = Field(default_factory=list)
    rationale: str
    uncertainty_class: UncertaintyClass = UncertaintyClass.OFFICIAL_PROCEDURE


class SubstitutionCategory(str, Enum):
    SEMICONDUCTOR = "SEMICONDUCTOR"
    BATTERY_BMS = "BATTERY_BMS"
    REFRIGERANT = "REFRIGERANT"
    STRUCTURAL_STEEL = "STRUCTURAL_STEEL"
    WATER_CHEMICAL = "WATER_CHEMICAL"
    MEDICATION = "MEDICATION"
    FOOD_PRESERVATION = "FOOD_PRESERVATION"


class SubstitutionCheckRequest(BaseModel):
    """Law 4 — explicit verification request before recommending any substitution."""

    model_config = ConfigDict(extra="forbid")

    category: SubstitutionCategory
    original_part_or_material: str = Field(..., min_length=1)
    candidate_part_or_material: str = Field(..., min_length=1)
    original_specs: dict[str, Any] = Field(default_factory=dict)
    candidate_specs: dict[str, Any] = Field(default_factory=dict)
    operating_conditions: dict[str, Any] = Field(default_factory=dict)


class SubstitutionCheckResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    approved: bool
    classification: SafetyClassification
    checked_constraints: list[str]
    failed_constraints: list[str]
    missing_specs: list[str]
    warnings: list[str]
    rationale: str
    uncertainty_class: UncertaintyClass
