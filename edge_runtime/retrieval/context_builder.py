"""Section 6.7 — Citation-Preserving Context Assembler with Non-Truncatable Safety Warnings."""

from __future__ import annotations

from dataclasses import dataclass, field

from edge_runtime.retrieval.hybrid import RetrievedHit
from schemas.evidence.models import Citation


@dataclass(frozen=True)
class AssembledContext:
    context_text: str
    estimated_tokens: int
    included_citations: list[Citation] = field(default_factory=list)
    preserved_safety_warnings: list[str] = field(default_factory=list)
    truncated_body_chunks: int = 0


class ContextAssembler:
    """Evidence-first context builder that NEVER silently drops warnings or contraindications."""

    @staticmethod
    def estimate_tokens(text: str) -> int:
        # Conservative ~3.6 chars/token approximation across EN/PT technical text
        return max(1, int(len(text) / 3.6))

    def assemble(
        self,
        hits: list[RetrievedHit],
        max_context_tokens: int = 4096,
        triage_warnings: list[str] | None = None,
    ) -> AssembledContext:
        # 1. Deduplicate by record_id while preserving highest-ranked order
        seen_ids: set[str] = set()
        unique_hits: list[RetrievedHit] = []
        for h in hits:
            if h.record.record_id not in seen_ids:
                seen_ids.add(h.record.record_id)
                unique_hits.append(h)

        # 2. Collect ALL safety warnings, contraindications, and applicability limits FIRST (NEVER truncated!)
        protected_warnings: list[str] = []
        for w in triage_warnings or []:
            if w not in protected_warnings:
                protected_warnings.append(w)
        for h in unique_hits:
            for c in h.record.contraindications:
                entry = f"[{h.citation.doc_id}] CONTRAINDICATION: {c}"
                if entry not in protected_warnings:
                    protected_warnings.append(entry)
            for lim in h.record.limitations:
                entry = f"[{h.citation.doc_id}] LIMITATION: {lim}"
                if entry not in protected_warnings:
                    protected_warnings.append(entry)

        header_lines = ["=== MANDATORY SAFETY WARNINGS & LIMITATIONS (NON-TRUNCATABLE) ==="]
        header_lines.extend(f"- {w}" for w in protected_warnings)
        header_lines.append("")
        header_lines.append("=== VERIFIED LOCAL EVIDENCE ===")
        header_text = "\n".join(header_lines) + "\n"

        used_tokens = self.estimate_tokens(header_text)
        body_sections: list[str] = []
        included_citations: list[Citation] = []
        truncated = 0

        for h in unique_hits:
            cit = h.citation
            block = (
                f"[SOURCE: {cit.doc_id} | {cit.section_or_page} | {cit.edition_or_revision} ({cit.published_at}) "
                f"| {cit.verification_status.value} | {cit.uncertainty_class.value}]\n"
                f"Title: {h.record.title}\n"
                f"Content: {h.record.body_text}\n"
            )
            block_tokens = self.estimate_tokens(block)
            if used_tokens + block_tokens <= max_context_tokens:
                body_sections.append(block)
                included_citations.append(cit)
                used_tokens += block_tokens
            else:
                remaining_chars = max(0, int((max_context_tokens - used_tokens) * 3.2))
                if remaining_chars >= 120:
                    body_sections.append(block[:remaining_chars] + "... [TRUNCATED TO TOKEN BUDGET]\n")
                    included_citations.append(cit)
                    used_tokens = max_context_tokens
                truncated += 1

        full_text = header_text + "\n".join(body_sections)
        return AssembledContext(
            context_text=full_text,
            estimated_tokens=self.estimate_tokens(full_text),
            included_citations=included_citations,
            preserved_safety_warnings=protected_warnings,
            truncated_body_chunks=truncated,
        )
