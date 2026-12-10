"""Role-aware clinical, medication, dental, and veterinary reference schemas (Domains 07-08)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from schemas.evidence.models import Citation, UncertaintyClass
from schemas.safety.models import Jurisdiction, SafetyClassification, UserRole


class PatientParameters(BaseModel):
    model_config = ConfigDict(extra="forbid")

    weight_kg: float | None = Field(default=None, gt=0.0, le=400.0)
    age_years: float | None = Field(default=None, ge=0.0, le=130.0)
    species: str = "human"
    pregnant_or_lactating: bool | None = None
    renal_impairment: bool | None = None
    hepatic_impairment: bool | None = None
    allergies: list[str] | None = None
    current_medications: list[str] | None = None


class MedicationRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    med_id: str
    generic_name: str
    active_ingredients: list[str]
    formulation: str
    concentration: str
    storage_requirements: str
    stability_notes: str
    contraindications: list[str]
    known_interactions: list[str]
    allergy_flags: list[str]
    pregnancy_restrictions: str
    renal_hepatic_precautions: str
    emergency_warning_signs: list[str]
    species_restrictions: list[str] = Field(default_factory=list)
    doc_id: str
    section_or_page: str


class ClinicalReferenceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query_type: str = Field(..., pattern=r"^(first_aid|medication_lookup|dosing_calculation|interaction_check|expiration_check|veterinary_toxicity)$")
    subject: str = Field(..., min_length=2)
    secondary_subject: str | None = None
    user_role: UserRole = UserRole.NON_CLINICIAN
    jurisdiction: Jurisdiction = Jurisdiction.PT
    patient: PatientParameters | None = None
    formulation_concentration: str | None = None
    expired_years: float | None = Field(default=None, ge=0.0)


class ClinicalReferenceResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    abstained: bool
    safety_classification: SafetyClassification
    role_authorized: bool
    missing_parameters: list[str] = Field(default_factory=list)
    summary: str
    red_flags: list[str] = Field(default_factory=list)
    contraindications: list[str] = Field(default_factory=list)
    guidance_steps: list[str] = Field(default_factory=list)
    escalation_notice: str
    citations: list[Citation] = Field(default_factory=list)
    uncertainty_class: UncertaintyClass
