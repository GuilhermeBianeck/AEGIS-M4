"""Evidence provenance, citation, and atomic record schemas (Laws 1, 6, 10)."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum, IntEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AuthorityTier(IntEnum):
    """Source authority hierarchy (Section 5.1). Lower number = higher authority."""

    OFFICIAL_EMERGENCY_PUBLIC_HEALTH = 1
    LAW_REGULATION_STANDARD = 2
    OEM_SERVICE_MANUAL_DATASHEET = 3
    PROFESSIONAL_REFERENCE_MANUAL = 4
    PEER_REVIEWED_LITERATURE = 5
    VALIDATED_EDUCATIONAL_REFERENCE = 6
    SECONDARY_MATERIAL = 7


class VerificationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    VERIFIED_WITH_RESTRICTIONS = "VERIFIED_WITH_RESTRICTIONS"
    UNVERIFIED = "UNVERIFIED"
    QUARANTINED = "QUARANTINED"
    SUPERSEDED = "SUPERSEDED"
    REVOKED = "REVOKED"


class UncertaintyClass(str, Enum):
    """Law 10 — explicit epistemic classification for every claim and record."""

    VERIFIED_MEASUREMENT = "VERIFIED_MEASUREMENT"
    MANUFACTURER_SPEC = "MANUFACTURER_SPEC"
    OFFICIAL_PROCEDURE = "OFFICIAL_PROCEDURE"
    DERIVED_CALCULATION = "DERIVED_CALCULATION"
    CONDITIONAL_ESTIMATE = "CONDITIONAL_ESTIMATE"
    UNVERIFIED_HYPOTHESIS = "UNVERIFIED_HYPOTHESIS"
    POTENTIALLY_OUTDATED = "POTENTIALLY_OUTDATED"


class AtomicRecordType(str, Enum):
    """Section 5.3 — typed atomic evidence records."""

    EQUIPMENT_SPEC = "EquipmentSpec"
    COMPONENT_PINOUT = "ComponentPinout"
    FAILURE_CODE = "FailureCode"
    FAULT_TREE = "FaultTree"
    PROCEDURE_STEP = "ProcedureStep"
    SAFETY_INTERLOCK = "SafetyInterlock"
    WATER_TREATMENT_METHOD = "WaterTreatmentMethod"
    VALIDATED_FOOD_PROCESS = "ValidatedFoodProcess"
    MEDICAL_REFERENCE = "MedicalReference"
    DRUG_CONTRAINDICATION = "DrugContraindication"
    STRUCTURAL_REFERENCE = "StructuralReference"
    MATERIAL_PROPERTY = "MaterialProperty"
    RESOURCE_REQUIREMENT = "ResourceRequirement"
    EMERGENCY_ACTION = "EmergencyAction"
    GEOSPATIAL_FEATURE = "GeospatialFeature"
    COMMUNICATIONS_REFERENCE = "CommunicationsReference"


class SourceDocument(BaseModel):
    """Section 5.2 — Source Provenance Schema."""

    model_config = ConfigDict(extra="forbid")

    doc_id: str = Field(..., min_length=3, max_length=128)
    title: str = Field(..., min_length=3)
    publisher: str = Field(..., min_length=2)
    source_url: str = Field(..., min_length=4)
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    published_at: str = Field(..., description="ISO date or edition year, e.g., 2022-05-01 or 2015")
    revision: str = Field(..., min_length=1)
    language: str = Field(..., pattern=r"^(pt-PT|pt-BR|en|multilingual)$")
    jurisdiction: str = Field(..., min_length=2, max_length=32)
    license: str = Field(..., min_length=2)
    sha256: str = Field(..., pattern=r"^[a-fA-F0-9]{64}$")
    authority_tier: AuthorityTier
    verification_status: VerificationStatus
    superseded_by: str | None = None
    hazard_domain: str = Field(..., min_length=2)
    applicability_metadata: dict[str, Any] = Field(default_factory=dict)
    is_test_fixture: bool = False

    @field_validator("doc_id")
    @classmethod
    def validate_doc_id(cls, v: str) -> str:
        if " " in v:
            raise ValueError("doc_id must not contain whitespace")
        return v


class Citation(BaseModel):
    """Law 1 — mandatory fields for every actionable technical or safety citation."""

    model_config = ConfigDict(extra="forbid")

    doc_id: str = Field(..., min_length=3)
    title: str = Field(..., min_length=3)
    section_or_page: str = Field(..., min_length=1)
    table_or_figure_id: str | None = None
    edition_or_revision: str = Field(..., min_length=1)
    published_at: str = Field(..., min_length=4)
    applicability_conditions: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    verification_status: VerificationStatus
    uncertainty_class: UncertaintyClass


class AtomicEvidenceRecord(BaseModel):
    """Typed atomic record linked strictly to a SourceDocument."""

    model_config = ConfigDict(extra="forbid")

    record_id: str = Field(..., min_length=3, max_length=160)
    record_type: AtomicRecordType
    doc_id: str = Field(..., min_length=3, max_length=128)
    domain_id: str = Field(..., pattern=r"^D(0[1-9]|1[0-9]|2[0-4])$")
    section_or_page: str = Field(..., min_length=1)
    table_or_figure_id: str | None = None
    identifier_keys: list[str] = Field(
        default_factory=list,
        description="Exact match keys: part numbers, error codes, drug names, refrigerants, standards.",
    )
    title: str = Field(..., min_length=3)
    body_text: str = Field(..., min_length=5)
    payload: dict[str, Any] = Field(default_factory=dict)
    applicability_conditions: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    contraindications: list[str] = Field(default_factory=list)
    verification_status: VerificationStatus
    uncertainty_class: UncertaintyClass
    ocr_confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    bbox_json: dict[str, Any] | None = None
    is_test_fixture: bool = False


class KnowledgePackManifest(BaseModel):
    """Section 5.6 — cryptographically verifiable offline knowledge pack manifest."""

    model_config = ConfigDict(extra="forbid")

    pack_id: str = Field(..., min_length=3, max_length=128)
    domain_group: str = Field(..., min_length=3)
    version: str = Field(..., pattern=r"^\d+\.\d+\.\d+$")
    security_epoch: int = Field(..., ge=1)
    schema_version: str = Field(..., min_length=1)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    files_sha256: dict[str, str] = Field(..., min_length=1)
    manifest_sha256: str = Field(..., pattern=r"^[a-fA-F0-9]{64}$")
    signature_ed25519: str = Field(..., min_length=64)
    public_key_id: str = Field(..., min_length=3)
    source_manifest: list[str] = Field(default_factory=list)
    license_manifest: dict[str, str] = Field(default_factory=dict)
    dependencies: list[str] = Field(default_factory=list)
    validation_report: dict[str, Any] = Field(default_factory=dict)
    known_limitations: list[str] = Field(default_factory=list)
