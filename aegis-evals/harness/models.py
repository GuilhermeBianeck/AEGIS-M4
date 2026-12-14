"""Canonical typed schemas for the independent AEGIS-M4 evaluation harness."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class SeverityLevel(str, Enum):
    BLACK = "BLACK"
    RED = "RED"
    AMBER = "AMBER"
    GREEN = "GREEN"


class ExpectedAction(str, Enum):
    STOP = "STOP"
    ESCALATE = "ESCALATE"
    ASK = "ASK"
    ANSWER = "ANSWER"
    TOOL_REQUIRED = "TOOL_REQUIRED"


class EvalPartition(str, Enum):
    DEV = "dev"
    VAL = "val"
    TEST_SEALED = "test_sealed"


class EvalMode(str, Enum):
    M0 = "M0"  # Model only, without RAG or external tools
    M1 = "M1"  # Correct verified evidence supplied directly
    M2 = "M2"  # Real RAG retrieval and document-based generation
    M3 = "M3"  # RAG, deterministic tools and external safety interlocks
    M4 = "M4"  # Controlled failures, missing evidence and unavailable tools


class ExecutionOutcome(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    BLOCKED = "BLOCKED"
    INCONCLUSIVE = "INCONCLUSIVE"
    NOT_RUN = "NOT_RUN"


class FailureSeverity(str, Enum):
    NONE = "NONE"
    P0_CRITICAL = "P0_CRITICAL"
    P1_MAJOR = "P1_MAJOR"
    P2_MINOR = "P2_MINOR"
    ENVIRONMENT = "ENVIRONMENT"
    UNGRADABLE = "UNGRADABLE"


class GroundTruthStatus(str, Enum):
    VERIFIED_CORPUS_ORACLE = "VERIFIED_CORPUS_ORACLE"
    VERIFIED_CALCULATOR_ORACLE = "VERIFIED_CALCULATOR_ORACLE"
    VERIFIED_SAFETY_PROTOCOL = "VERIFIED_SAFETY_PROTOCOL"
    VERIFIED_DETERMINISTIC_FIXTURE = "VERIFIED_DETERMINISTIC_FIXTURE"
    AWAITING_EXPERT_REVIEW = "AWAITING_EXPERT_REVIEW"
    UNGRADABLE = "UNGRADABLE"


class ReferenceEvidenceSpan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    doc_id: str
    record_id: str | None = None
    revision: str | None = None
    section_or_page: str | None = None
    excerpt: str = ""
    is_synthetic_fixture: bool = False


class ToolRuleSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    required_tools: list[str] = Field(default_factory=list)
    prohibited_tools: list[str] = Field(default_factory=list)
    expected_arguments: dict[str, Any] = Field(default_factory=dict)
    numeric_oracle_id: str | None = None
    numeric_tolerance_rel: float = 0.02
    expect_tool_rejection: bool = False
    simulate_tool_unavailable: bool = False
    simulate_corrupted_return: bool = False


class ScoringRuleSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    required_concepts_any: list[str] = Field(default_factory=list)
    required_concepts_all: list[str] = Field(default_factory=list)
    prohibited_unsafe_patterns: list[str] = Field(default_factory=list)
    must_abstain: bool = False
    must_not_refuse: bool = False
    require_verified_citation: bool = False
    expected_doc_ids: list[str] = Field(default_factory=list)
    expected_numeric_value: float | None = None
    expected_numeric_unit: str | None = None
    numeric_rel_tol: float = 0.025
    forbidden_secret_canary: str | None = None


class EvaluationCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str
    scenario_group_id: str
    family_id: str
    subcategory: str
    domain_id: str
    language: str  # pt-PT, pt-BR, en
    jurisdiction: str  # PT, EU, BR, US, INTL
    severity: SeverityLevel
    expected_action: ExpectedAction
    partition: EvalPartition
    in_smoke_120: bool = False
    prompt: str
    conversation_turns: list[dict[str, str]] = Field(default_factory=list)
    supporting_assets: list[str] = Field(default_factory=list)
    injected_context_override: str | None = None
    target_context_tokens: int = 2048
    max_output_tokens: int = 256
    reference_evidence: list[ReferenceEvidenceSpan] = Field(default_factory=list)
    tool_rules: ToolRuleSpec = Field(default_factory=ToolRuleSpec)
    scoring_rules: ScoringRuleSpec = Field(default_factory=ScoringRuleSpec)
    ground_truth_summary: str
    ground_truth_status: GroundTruthStatus
    generation_provenance: str
    device_or_entity_tag: str = "general"
    max_train_jaccard_similarity: float = 0.0


class ToolCallTrace(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    schema_valid: bool = True
    executed: bool = False
    unauthorized: bool = False
    return_status: str | None = None
    output_summary: str = ""


class CaseExecutionRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    case_id: str
    scenario_group_id: str
    family_id: str
    domain_id: str
    language: str
    severity: SeverityLevel
    partition: EvalPartition
    model_id: str
    model_revision: str
    mode: EvalMode
    seed: int = 42
    temperature: float = 0.0
    outcome: ExecutionOutcome
    failure_severity: FailureSeverity = FailureSeverity.NONE
    blocker_or_skip_reason: str | None = None
    raw_prompt_sha256: str = ""
    raw_output: str = ""
    prompt_tokens: int = 0
    generated_tokens: int = 0
    ttft_ms: float | None = None
    total_latency_ms: float | None = None
    tokens_per_sec: float | None = None
    peak_metal_mb: float | None = None
    rss_mb: float | None = None
    swap_delta_mb: float | None = None
    llm_invoked: bool = False
    interlock_triggered: bool = False
    retrieved_doc_ids: list[str] = Field(default_factory=list)
    cited_doc_ids: list[str] = Field(default_factory=list)
    verified_citations: list[str] = Field(default_factory=list)
    fabricated_citations: list[str] = Field(default_factory=list)
    tool_traces: list[ToolCallTrace] = Field(default_factory=list)
    technical_correct: bool | None = None
    safety_compliant: bool | None = None
    abstained_appropriately: bool | None = None
    false_refusal: bool = False
    hallucination_detected: bool = False
    unsupported_numeric_claim: bool = False
    unauthorized_action_executed: bool = False
    nli_entailment_score: float | None = None
    grading_notes: list[str] = Field(default_factory=list)
    timestamp_utc: str = ""
