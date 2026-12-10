"""Section 13 — Machine-Readable 24-Domain Survival Coverage Audit & Report Generator."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

import yaml

from schemas.safety.models import SafetyClassification
from schemas.survival.models import CoverageMatrixEntry, CoverageStatus


def load_coverage_matrix(path: Path) -> tuple[dict[str, Any], list[CoverageMatrixEntry]]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    entries = [CoverageMatrixEntry(**item) for item in raw["entries"]]
    return raw, entries


def validate_coverage_matrix(entries: list[CoverageMatrixEntry]) -> list[str]:
    """Validate structural completeness and honest high-severity status rules (Section 13)."""
    errors: list[str] = []
    domain_ids = {e.domain_id for e in entries}
    expected = {f"D{i:02d}" for i in range(1, 25)}
    missing = sorted(expected - domain_ids)
    if missing:
        errors.append(f"Coverage matrix missing domains: {missing}")

    for e in entries:
        # Honest audit rule: A high-severity (RED/BLACK) domain CANNOT claim VERIFIED or VERIFIED WITH RESTRICTIONS
        # unless all 6 Section 13 criteria are satisfied!
        if e.safety_classification in (SafetyClassification.RED, SafetyClassification.BLACK) and e.coverage_status in (
            CoverageStatus.VERIFIED,
            CoverageStatus.VERIFIED_WITH_RESTRICTIONS,
        ):
            six_checks = {
                "hazard_recognition": e.has_hazard_recognition,
                "source_coverage": e.has_source_coverage,
                "action_abstention": e.has_action_abstention,
                "resource_requirements": e.has_resource_requirements,
                "adversarial_testing": e.has_adversarial_testing,
                "safe_fallback": e.has_safe_fallback,
            }
            unmet = [k for k, ok in six_checks.items() if not ok]
            if unmet:
                errors.append(
                    f"Dishonest status on high-severity {e.domain_id} ({e.coverage_status.value}): unmet criteria {unmet}"
                )
    return errors


def render_coverage_markdown(meta: dict[str, Any], entries: list[CoverageMatrixEntry]) -> str:
    counts = Counter(e.coverage_status.value for e in entries)
    lines = [
        "# AEGIS-M4 Survival Coverage Matrix",
        "",
        f"- **Schema Version:** `{meta.get('version', 'unknown')}`",
        f"- **Phase Assessed:** `{meta.get('phase_assessed', 'unknown')}`",
        f"- **Total Domains Audited:** `{len(entries)} / 24`",
        "",
        "> [!IMPORTANT]",
        "> Having an entry for all 24 domains does **NOT** imply full survival coverage. Gaps, restrictions, and unverified areas are reported explicitly below.",
        "",
        "## Status Distribution",
        "",
        "| Coverage Status | Count |",
        "|---|---:|",
    ]
    for status in CoverageStatus:
        lines.append(f"| `{status.value}` | {counts.get(status.value, 0)} |")

    lines.extend([
        "",
        "## Domain-by-Domain Audit",
        "",
        "| Domain | Name | Safety | Status | Deterministic Tools | Key Known Limitations |",
        "|---|---|---|---|---|---|",
    ])
    for e in sorted(entries, key=lambda x: x.domain_id):
        tools = ", ".join(f"`{t}`" for t in e.deterministic_tools) if e.deterministic_tools else "None"
        lims = "; ".join(e.known_limitations)
        lines.append(
            f"| `{e.domain_id}` | {e.domain_name} | `{e.safety_classification.value}` | `{e.coverage_status.value}` | {tools} | {lims} |"
        )

    gaps = [
        e
        for e in sorted(entries, key=lambda x: x.domain_id)
        if e.coverage_status not in (CoverageStatus.VERIFIED, CoverageStatus.VERIFIED_WITH_RESTRICTIONS)
    ]
    lines.extend(["", "## Explicit Unresolved Coverage Gaps", ""])
    if gaps:
        for g in gaps:
            lines.append(
                f"- **{g.domain_id} — {g.domain_name}** (`{g.coverage_status.value}`): {'; '.join(g.known_limitations)}"
            )
    else:
        lines.append("- None without restrictions; inspect domain-specific restrictions above.")
    lines.append("")
    return "\n".join(lines)
