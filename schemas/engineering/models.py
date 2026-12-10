"""Deterministic engineering calculator I/O and safety metadata schemas (Law 3)."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from schemas.evidence.models import Citation, UncertaintyClass
from schemas.safety.models import SafetyClassification


class CalcStatus(str, Enum):
    OK = "OK"
    WARNING_OUT_OF_LIMITS = "WARNING_OUT_OF_LIMITS"
    REJECTED = "REJECTED"


class ParameterSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    expected_dimension: str
    allowed_units: list[str]
    min_value: float | None = None
    max_value: float | None = None
    required: bool = True
    description: str


class CalculatorMetadata(BaseModel):
    """Every calculator must declare Law 3 provenance, limits, and assumptions."""

    model_config = ConfigDict(extra="forbid")

    tool_id: str = Field(..., min_length=3)
    version: str = Field(..., pattern=r"^\d+\.\d+\.\d+$")
    domain_id: str = Field(..., pattern=r"^D(0[1-9]|1[0-9]|2[0-4])$")
    title: str
    source_equations: list[str] = Field(..., min_length=1)
    operating_limits: list[str] = Field(..., min_length=1)
    assumptions: list[str] = Field(..., min_length=1)
    uncertainty_notes: str
    preconditions: list[str] = Field(..., min_length=1)
    contraindications: list[str] = Field(..., min_length=1)
    out_of_range_behavior: str
    required_verification_measurements: list[str] = Field(..., min_length=1)
    parameters: list[ParameterSpec] = Field(default_factory=list)


class CalculationResult(BaseModel):
    """Standard deterministic calculation output — never declares system safe by calculation alone."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    tool_id: str
    tool_version: str
    status: CalcStatus
    safety_classification: SafetyClassification
    inputs_normalized: dict[str, Any] = Field(default_factory=dict)
    outputs: dict[str, Any] = Field(default_factory=dict)
    source_equations: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    uncertainty: str
    preconditions: list[str] = Field(default_factory=list)
    contraindications: list[str] = Field(default_factory=list)
    required_verification_measurements: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    rejection_reason: str | None = None
    citations: list[Citation] = Field(default_factory=list)
    uncertainty_class: UncertaintyClass = UncertaintyClass.DERIVED_CALCULATION
    operational_approval_disclaimer: str = (
        "Deterministic calculation only. Does not constitute operational safety certification "
        "without independent physical inspection and required verification measurements."
    )
