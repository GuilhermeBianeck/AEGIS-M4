#!/usr/bin/env python3
"""Quantitative Literature & Field-Manual Quality Auditor for AEGIS-M4.

Audits both layers of AEGIS-M4 offline manuals:
  Layer 1 — Verbatim Primary-Literature Corpus (`dist/seed_pack/aegis_seed_corpus.db`):
    - Total verified primary-literature chapters, procedures & tables across all 24 domains
    - Zero TOC dot-leaders, zero <EMPTY> broken table headers, zero interleaved/garbled OCR,
      zero cover-only pages, and zero raw InDesign \\x18 / Wingdings PUA control glyphs.
  Layer 2 — 36 Structured Bilingual Austere Engineering Dossiers (`FIELD_MANUAL_COMPENDIUM`):
    - Quantitative `reference_specs_table` (>=3 rows/manual), Portugal/EU metric & code notes (>=2/manual),
      Law 9 missing-tool fallbacks, Law 2 non-bypassable hard-stop boundaries, and live resolution
      of >=3 verbatim primary-textbook passages per manual via `get_field_manual_with_literature`.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cloud_pipeline.validation.cross_validator import detect_literature_noise
from edge_runtime.references.field_manuals import (
    FIELD_MANUAL_COMPENDIUM,
    get_field_manual_with_literature,
)
from edge_runtime.storage.db import AegisStorage

DEFAULT_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
REPORT_OUT = ROOT / "dist" / "reports" / "manuals_literature_quality_report.json"

HIGH_DEPTH_DOMAINS = (
    "D02",
    "D03",
    "D05",
    "D06",
    "D07",
    "D09",
    "D10",
    "D11",
    "D12",
    "D13",
    "D17",
    "D18",
    "D20",
)


def run_manuals_quality_audit(db_path: Path = DEFAULT_DB) -> dict[str, Any]:
    if not db_path.exists():
        raise FileNotFoundError(f"Seed corpus DB not found at {db_path}")

    failures: list[str] = []

    with AegisStorage(db_path) as storage:
        doc_count = int(
            storage.conn.execute("SELECT COUNT(*) FROM source_documents WHERE is_test_fixture = 0").fetchone()[0]
        )
        rows = storage.conn.execute(
            """
            SELECT record_id, doc_id, domain_id, table_or_figure_id, title, body_text, payload_json
            FROM atomic_evidence
            WHERE is_test_fixture = 0
              AND verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
            """
        ).fetchall()

        total_verified = len(rows)
        domain_counts: dict[str, int] = {f"D{i:02d}": 0 for i in range(1, 25)}
        noise_violations: list[dict[str, Any]] = []
        glyph_violations: list[str] = []
        total_body_chars = 0

        for r in rows:
            rid = str(r["record_id"])
            dom = str(r["domain_id"])
            body = str(r["body_text"])
            payload = json.loads(r["payload_json"] or "{}")
            domain_counts[dom] = domain_counts.get(dom, 0) + 1
            total_body_chars += len(body)

            is_pdf_page = "page_num" in payload and r["table_or_figure_id"] is None
            reasons = detect_literature_noise(body, is_pdf_page_record=is_pdf_page)
            if reasons:
                noise_violations.append({"record_id": rid, "reasons": reasons, "snippet": body[:120]})

            if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\uf000-\uf8ff]", body):
                glyph_violations.append(rid)

        # Corpus breadth & depth gates
        if doc_count < 60:
            failures.append(f"Expected >=60 verified source documents, found {doc_count}")
        if total_verified < 2000:
            failures.append(f"Expected >=2000 verified primary-literature & atomic records, found {total_verified}")
        if noise_violations:
            failures.append(
                f"Found {len(noise_violations)} literature noise violations in trusted corpus: {noise_violations[:5]}"
            )
        if glyph_violations:
            failures.append(
                f"Found {len(glyph_violations)} uncleaned control/PUA glyph violations: {glyph_violations[:5]}"
            )

        for dom_id, cnt in sorted(domain_counts.items()):
            if cnt < 20:
                failures.append(f"Domain {dom_id} below minimum 20 verified records floor ({cnt})")
        for dom_id in HIGH_DEPTH_DOMAINS:
            if domain_counts.get(dom_id, 0) < 60:
                failures.append(
                    f"High-depth trade/survival domain {dom_id} below 60 verified records floor ({domain_counts.get(dom_id, 0)})"
                )

        # Layer 2: Audit all 36 structured Field Manuals & their live primary-literature passages
        manual_metrics: list[dict[str, Any]] = []
        total_spec_rows = 0
        total_manual_chars = 0

        for fm in FIELD_MANUAL_COMPENDIUM:
            enriched = get_field_manual_with_literature(storage, fm.manual_id, max_passages=6)
            assert enriched is not None
            spec_rows = len(fm.reference_specs_table)
            pt_notes = len(fm.portugal_eu_adaptation_notes)
            passages = enriched["verbatim_literature_passages"]
            serialized_chars = len(json.dumps(
                {
                    "title_en": fm.title_en,
                    "title_pt": fm.title_pt,
                    "tools": fm.required_tools_ideal,
                    "fallbacks": fm.austere_tool_fallbacks,
                    "steps": fm.step_by_step_procedure,
                    "specs": fm.reference_specs_table,
                    "pt_eu": fm.portugal_eu_adaptation_notes,
                    "checks": fm.verification_checks,
                    "stops": fm.hard_stop_boundaries,
                },
                ensure_ascii=False,
            ))
            total_spec_rows += spec_rows
            total_manual_chars += serialized_chars

            if spec_rows < 3:
                failures.append(f"{fm.manual_id} has <3 reference_specs_table rows ({spec_rows})")
            if pt_notes < 2:
                failures.append(f"{fm.manual_id} has <2 portugal_eu_adaptation_notes ({pt_notes})")
            if len(fm.austere_tool_fallbacks) < 1:
                failures.append(f"{fm.manual_id} lacks Law 9 austere_tool_fallbacks")
            if len(fm.hard_stop_boundaries) < 1:
                failures.append(f"{fm.manual_id} lacks Law 2 hard_stop_boundaries")
            if serialized_chars < 2200:
                failures.append(f"{fm.manual_id} dossier serialized length {serialized_chars} < 2200 chars")
            if len(passages) < 3:
                failures.append(f"{fm.manual_id} resolved only {len(passages)} verbatim primary-literature passages (<3)")
            if any(str(p["record_id"]).startswith("REC-FM-") for p in passages):
                failures.append(f"{fm.manual_id} leaked self-referential REC-FM-* record into verbatim_literature_passages")

            manual_metrics.append(
                {
                    "manual_id": fm.manual_id,
                    "domain_id": fm.domain_id,
                    "spec_table_rows": spec_rows,
                    "pt_eu_notes": pt_notes,
                    "dossier_chars": serialized_chars,
                    "verbatim_passages_attached": len(passages),
                    "distinct_primary_books_attached": enriched["literature_sources_count"],
                }
            )

    avg_manual_chars = round(total_manual_chars / max(len(FIELD_MANUAL_COMPENDIUM), 1), 1)
    if avg_manual_chars < 3200:
        failures.append(f"Average manual dossier size {avg_manual_chars} < 3200 chars")

    report = {
        "passed": len(failures) == 0,
        "db_path": str(db_path),
        "db_size_mb": round(db_path.stat().st_size / (1024 * 1024), 2),
        "verified_source_documents": doc_count,
        "total_verified_records": total_verified,
        "total_verified_prose_and_table_chars": total_body_chars,
        "noise_violations_count": len(noise_violations),
        "control_glyph_violations_count": len(glyph_violations),
        "domain_record_counts": domain_counts,
        "field_manuals_count": len(FIELD_MANUAL_COMPENDIUM),
        "total_engineering_spec_table_rows": total_spec_rows,
        "avg_manual_dossier_chars": avg_manual_chars,
        "min_manual_dossier_chars": min(m["dossier_chars"] for m in manual_metrics),
        "min_verbatim_passages_per_manual": min(m["verbatim_passages_attached"] for m in manual_metrics),
        "per_manual": manual_metrics,
        "failures": failures,
    }
    REPORT_OUT.parent.mkdir(parents=True, exist_ok=True)
    REPORT_OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main() -> int:
    report = run_manuals_quality_audit()
    status = "PASS" if report["passed"] else "FAIL"
    print(
        f"[MANUALS & LITERATURE AUDIT {status}] docs={report['verified_source_documents']} | "
        f"verified_records={report['total_verified_records']} | "
        f"total_chars={report['total_verified_prose_and_table_chars']:,} | "
        f"noise_violations={report['noise_violations_count']} | "
        f"manuals={report['field_manuals_count']} | spec_rows={report['total_engineering_spec_table_rows']} | "
        f"avg_dossier_chars={report['avg_manual_dossier_chars']} | "
        f"min_passages={report['min_verbatim_passages_per_manual']} | db_mb={report['db_size_mb']}"
    )
    if not report["passed"]:
        for f in report["failures"]:
            print(f"  [FAILURE] {f}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
