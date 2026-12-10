"""Section 5.5 — 9-Step Cross-Validation & Quarantine Pipeline."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from cloud_pipeline.extraction.injection_guard import scan_untrusted_text
from schemas.evidence.models import AtomicEvidenceRecord, UncertaintyClass, VerificationStatus

_AMBIGUOUS_NUMERIC_RE = re.compile(
    r"\b(?:pressure|dose|voltage|current|temp(?:erature)?|altitude|time)\s*[:=]\s*(\d+(?:\.\d+)?)\b"
    r"(?!\s*(?:psi|bar|kpa|pa|mg/l|ppm|ml|l\b|v\b|mv|a\b|ma|w\b|kw|°?[cfk]\b|deg[cf]|ft|feet|m\b|km|min|minutes|hr|hrs|hours|sec|s\b|%))",
    re.I,
)
_NUMBER_TOKEN_RE = re.compile(r"\b\d+(?:\.\d+)?\b")

# Plausibility bounds for safety-critical numeric payload fields
_PLAUSIBILITY_BOUNDS: dict[str, tuple[float, float]] = {
    "free_chlorine_mg_l": (0.05, 5.0),
    "bleach_pct": (0.5, 15.0),
    "pressure_psi": (5.0, 20.0),
    "processing_minutes": (1.0, 240.0),
    "pv_voc_v": (5.0, 1500.0),
    "dc_bus_safe_v": (0.0, 50.0),
}


@dataclass
class CrossValidationVerdict:
    record_id: str
    accepted: bool
    resulting_status: VerificationStatus
    issues: list[str] = field(default_factory=list)
    quarantined: bool = False
    requires_human_review: bool = False


class CrossValidator:
    """Validates extracted records against source page text, units, OCR quality, and plausibility.

    Safety-critical records with unresolved discrepancies are QUARANTINED, never auto-accepted.
    """

    def __init__(self, min_ocr_confidence: float = 0.70) -> None:
        self.min_ocr_confidence = min_ocr_confidence

    def validate_record(
        self,
        record: AtomicEvidenceRecord,
        source_page_text: str,
        page_footnotes: list[str] | None = None,
        table_missing_headers: bool = False,
        conflicting_edition: bool = False,
    ) -> tuple[AtomicEvidenceRecord, CrossValidationVerdict]:
        issues: list[str] = []
        hard_quarantine = False

        # Step 1: Prompt-injection defense (Section 9.2)
        inj = scan_untrusted_text(f"{record.title}\n{record.body_text}")
        if not inj.clean:
            issues.append(f"PROMPT_INJECTION_DETECTED: {inj.matched_rules} ({inj.snippets})")
            hard_quarantine = True

        # Step 2: Bad OCR confidence check
        if record.ocr_confidence is not None and record.ocr_confidence < self.min_ocr_confidence:
            issues.append(
                f"LOW_OCR_CONFIDENCE: {record.ocr_confidence:.3f} < threshold {self.min_ocr_confidence:.2f}"
            )
            hard_quarantine = True

        # Step 3: Missing table headers
        if table_missing_headers:
            issues.append("MISSING_TABLE_HEADERS: extracted table lacks valid column headers.")
            hard_quarantine = True

        # Step 4: Ambiguous/missing units in structured assertions
        if _AMBIGUOUS_NUMERIC_RE.search(record.body_text):
            issues.append("AMBIGUOUS_UNITS: safety-relevant numeric specification lacks an explicit unit.")
            hard_quarantine = True

        # Step 5: Independent cross-check against verbatim source page numbers (catches OCR decimal shifts!)
        if source_page_text.strip():
            source_nums = set(_NUMBER_TOKEN_RE.findall(source_page_text))
            payload_nums = self._extract_payload_numbers(record.payload)
            missing_nums = [n for n in payload_nums if n not in source_nums and n.rstrip("0").rstrip(".") not in source_nums]
            if missing_nums:
                issues.append(
                    f"SOURCE_PAGE_NUMBER_MISMATCH: extracted numeric value(s) {missing_nums} not found verbatim on source page (possible OCR decimal corruption)."
                )
                hard_quarantine = True

        # Step 6: Numeric plausibility checks
        for key, (lo, hi) in _PLAUSIBILITY_BOUNDS.items():
            if key in record.payload and isinstance(record.payload[key], (int, float)):
                val = float(record.payload[key])
                if not (lo <= val <= hi):
                    issues.append(f"IMPLAUSIBLE_NUMERIC_VALUE: {key}={val} outside [{lo}, {hi}]")
                    hard_quarantine = True

        # Step 7: Conflicting / superseded edition check
        if conflicting_edition:
            issues.append("CONFLICTING_EDITION: older or conflicting document revision detected.")
            hard_quarantine = True

        # Step 8: Preserve safety footnotes if present on page
        preserved_limitations = list(record.limitations)
        if page_footnotes:
            for fn in page_footnotes:
                fn_short = fn.strip()[:240]
                if fn_short and fn_short not in preserved_limitations:
                    preserved_limitations.append(f"Source footnote: {fn_short}")

        # Step 9: Quarantine vs Verified-with-Restrictions decision
        if hard_quarantine:
            updated = record.model_copy(
                update={
                    "verification_status": VerificationStatus.QUARANTINED,
                    "uncertainty_class": UncertaintyClass.UNVERIFIED_HYPOTHESIS,
                    "limitations": preserved_limitations + [f"QUARANTINE REASON: {i}" for i in issues],
                }
            )
            return updated, CrossValidationVerdict(
                record_id=record.record_id,
                accepted=False,
                resulting_status=VerificationStatus.QUARANTINED,
                issues=issues,
                quarantined=True,
                requires_human_review=True,
            )

        updated = record.model_copy(
            update={
                "verification_status": VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
                "limitations": preserved_limitations,
            }
        )
        return updated, CrossValidationVerdict(
            record_id=record.record_id,
            accepted=True,
            resulting_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
            issues=[],
            quarantined=False,
            requires_human_review=False,
        )

    @staticmethod
    def _extract_payload_numbers(payload: dict[str, Any]) -> list[str]:
        found: list[str] = []
        for k, v in payload.items():
            if k in (
                "page_num",
                "table_index",
                "width",
                "height",
                "row_count",
                "col_count",
                "warnings_count",
                "diagrams_count",
            ):
                continue
            if isinstance(v, bool):
                continue
            if isinstance(v, (int, float)):
                found.append(f"{v:g}")
        return found
