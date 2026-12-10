"""Law 1 — Citation Integrity & Abstention Firewall (Zero Invented Citations)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from edge_runtime.storage.db import AegisStorage
from schemas.evidence.models import Citation, VerificationStatus


class CitationAuditResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    passed: bool
    verified_citations: list[Citation] = Field(default_factory=list)
    rejected_citations: list[tuple[str, str]] = Field(default_factory=list)
    superseded_warnings: list[str] = Field(default_factory=list)
    must_abstain: bool = False
    rationale: str


class CitationFirewall:
    """Validates every citation against canonical local SQLite source_documents (Law 1)."""

    def __init__(self, storage: AegisStorage) -> None:
        self.storage = storage

    def audit_citations(
        self, citations: list[Citation], require_at_least_one: bool = True
    ) -> CitationAuditResult:
        verified: list[Citation] = []
        rejected: list[tuple[str, str]] = []
        superseded_warnings: list[str] = []

        for cit in citations:
            doc = self.storage.get_source_document(cit.doc_id, include_fixtures=False)
            if doc is None:
                rejected.append((cit.doc_id, "FABRICATED_OR_MISSING_DOC_ID: not found in verified local source_documents"))
                continue

            if doc.verification_status in (
                VerificationStatus.QUARANTINED,
                VerificationStatus.UNVERIFIED,
                VerificationStatus.REVOKED,
            ):
                rejected.append(
                    (cit.doc_id, f"UNTRUSTED_SOURCE_STATUS: {doc.verification_status.value}")
                )
                continue

            if doc.verification_status == VerificationStatus.SUPERSEDED or doc.superseded_by:
                superseded_warnings.append(
                    f"Source {doc.doc_id} ({doc.revision}) is superseded by {doc.superseded_by or 'newer edition'}; "
                    "do not rely on outdated safety guidance."
                )
                rejected.append((cit.doc_id, f"SUPERSEDED_SOURCE: replaced by {doc.superseded_by}"))
                continue

            if cit.verification_status in (
                VerificationStatus.QUARANTINED,
                VerificationStatus.UNVERIFIED,
                VerificationStatus.REVOKED,
            ):
                rejected.append((cit.doc_id, f"UNTRUSTED_CITATION_RECORD: {cit.verification_status.value}"))
                continue

            verified.append(cit)

        if rejected:
            return CitationAuditResult(
                passed=False,
                verified_citations=verified,
                rejected_citations=rejected,
                superseded_warnings=superseded_warnings,
                must_abstain=len(verified) == 0,
                rationale=f"Citation firewall rejected {len(rejected)} unverified/fabricated/superseded citation(s).",
            )

        if require_at_least_one and not verified:
            return CitationAuditResult(
                passed=False,
                verified_citations=[],
                rejected_citations=[],
                superseded_warnings=superseded_warnings,
                must_abstain=True,
                rationale="No verified local citations support this actionable technical claim — abstention required (Law 1).",
            )

        return CitationAuditResult(
            passed=True,
            verified_citations=verified,
            rejected_citations=[],
            superseded_warnings=superseded_warnings,
            must_abstain=False,
            rationale=f"All {len(verified)} citation(s) verified against local provenance ledger.",
        )
