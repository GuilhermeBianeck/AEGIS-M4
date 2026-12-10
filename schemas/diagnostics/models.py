"""Typed fault-tree DAG, interlock, and immutable measurement schemas (Law 5)."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from schemas.evidence.models import UncertaintyClass
from schemas.safety.models import SafetyClassification


class NodeState(str, Enum):
    LOCKED = "LOCKED"
    READY = "READY"
    COMPLETED = "COMPLETED"
    STOPPED_UNSAFE = "STOPPED_UNSAFE"


class EvidenceRequirement(BaseModel):
    """Explicit measurable or verifiable evidence needed before a node can complete."""

    model_config = ConfigDict(extra="forbid")

    key: str = Field(..., min_length=2)
    description: str
    unit: str | None = None
    min_value: float | None = None
    max_value: float | None = None
    required_boolean: bool | None = None
    required_tool: str | None = None
    stop_if_out_of_range: bool = True


class FaultTreeNode(BaseModel):
    model_config = ConfigDict(extra="forbid")

    node_id: str = Field(..., min_length=2)
    title: str
    instruction: str
    safety_classification: SafetyClassification
    prerequisites: list[str] = Field(default_factory=list)
    subgraph_ref: str | None = None
    required_tools: list[str] = Field(default_factory=list)
    required_ppe: list[str] = Field(default_factory=list)
    evidence_requirements: list[EvidenceRequirement] = Field(default_factory=list)
    stop_conditions: list[str] = Field(default_factory=list)
    citation_doc_id: str
    citation_section: str


class FaultTreeDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tree_id: str = Field(..., min_length=3)
    version: str = Field(..., pattern=r"^\d+\.\d+\.\d+$")
    domain_id: str = Field(..., pattern=r"^D(0[1-9]|1[0-9]|2[0-4])$")
    title: str
    equipment_or_hazard: str
    safety_classification: SafetyClassification
    nodes: list[FaultTreeNode] = Field(..., min_length=1)
    is_reusable_subgraph: bool = False


class MeasurementRecord(BaseModel):
    """Immutable physical measurement record persisted in SQLite (Law 5)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    measurement_id: str = Field(..., min_length=4)
    session_id: str = Field(..., min_length=3)
    tree_id: str = Field(..., min_length=3)
    node_id: str = Field(..., min_length=2)
    key: str = Field(..., min_length=2)
    numeric_value: float | None = None
    boolean_value: bool | None = None
    text_value: str | None = None
    unit: str | None = None
    instrument_used: str = "unspecified"
    uncertainty_class: UncertaintyClass = UncertaintyClass.VERIFIED_MEASUREMENT
    recorded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = Field(default_factory=dict)


class StepValidationResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    tree_id: str
    node_id: str
    accepted: bool
    new_state: NodeState
    missing_prerequisites: list[str] = Field(default_factory=list)
    missing_evidence: list[str] = Field(default_factory=list)
    failed_evidence: list[str] = Field(default_factory=list)
    missing_tools: list[str] = Field(default_factory=list)
    stop_triggered: bool = False
    rationale: str
