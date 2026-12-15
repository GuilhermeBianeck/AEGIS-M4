"""Phase 2 / Corpus Quality Gates: Primary Textbook Depth, Zero PDF Noise & Literature-Backed Field Manuals."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from cloud_pipeline.validation.cross_validator import CrossValidator, detect_literature_noise
from edge_runtime.ui.app import create_app
from schemas.evidence.models import (
    AtomicEvidenceRecord,
    AtomicRecordType,
    UncertaintyClass,
    VerificationStatus,
)
from scripts.audit_manuals_quality import run_manuals_quality_audit

pytestmark = pytest.mark.phase2

ROOT = Path(__file__).resolve().parent.parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"


def test_cross_validator_quarantines_toc_dot_leaders_empty_headers_cover_pages_and_interleaved_ocr() -> None:
    """Ensure non-content TOCs, <EMPTY> headers, short title covers, and interleaved PDF banners never enter trusted storage."""
    cv = CrossValidator()

    def _rec(body: str, *, page_num: int | None = 1, table_id: str | None = None) -> AtomicEvidenceRecord:
        payload = {"page_num": page_num} if page_num is not None else {}
        return AtomicEvidenceRecord(
            record_id="TEST-NOISE-01",
            record_type=AtomicRecordType.PROCEDURE_STEP,
            doc_id="USARMY-FM5-428-CONCRETE-MASONRY",
            domain_id="D03",
            section_or_page="Page 1",
            table_or_figure_id=table_id,
            title="Test Candidate",
            body_text=body,
            payload=payload,
            verification_status=VerificationStatus.UNVERIFIED,
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            ocr_confidence=0.95,
        )

    # 1. Table of Contents dot-leaders -> QUARANTINED
    _, v_toc = cv.validate_record(
        _rec(
            "Chapter 1 Concrete ........ 1-1\nChapter 2 Formwork ........ 2-1\nChapter 3 Masonry ........ 3-1\n"
        ),
        source_page_text="",
    )
    assert v_toc.quarantined is True
    assert any("TOC" in i for i in v_toc.issues)

    # 2. Malformed <EMPTY> table header -> QUARANTINED
    _, v_emp = cv.validate_record(
        _rec("Table P7-T2\nHeaders: <EMPTY> | 0-1,000 ft\n15 min | 20 min", table_id="P7-T2"),
        source_page_text="",
    )
    assert v_emp.quarantined is True
    assert any("EMPTY_HEADER" in i for i in v_emp.issues)

    # 3. Title-only cover page -> QUARANTINED
    _, v_cov = cv.validate_record(
        _rec("Complete Guide to Home Canning Guide 1 Principles of Home Canning"),
        source_page_text="",
    )
    assert v_cov.quarantined is True
    assert any("COVER_PAGE" in i for i in v_cov.issues)

    # 4. Overlapping drop-shadow banner interleaved gibberish -> QUARANTINED
    _, v_garb = cv.validate_record(
        _rec("Table P1-T1\nHeaders: BAER EP RYEOPUA RREEDA DFOY RF OAR A FLOOD?", table_id="P1-T1"),
        source_page_text="",
    )
    assert v_garb.quarantined is True
    assert any("GARBLED" in i for i in v_garb.issues)


def test_master_seed_corpus_and_all_36_manuals_pass_strict_literature_quality_audit() -> None:
    """Verify >=2,000 clean primary-literature records, zero TOC/OCR/<EMPTY> noise, and 100% textbook backing across 36 manuals."""
    report = run_manuals_quality_audit(SEED_DB)
    assert report["passed"] is True, f"Literature & Manual Quality Audit failed: {report['failures']}"
    assert report["verified_source_documents"] >= 60
    assert report["total_verified_records"] >= 2000
    assert report["noise_violations_count"] == 0
    assert report["control_glyph_violations_count"] == 0
    assert report["field_manuals_count"] == 50
    assert report["total_engineering_spec_table_rows"] >= 110
    assert report["min_verbatim_passages_per_manual"] >= 3
    assert report["db_size_mb"] < 45.0, "Master DB must stay cleanly below GitHub 50 MB threshold"


def test_manual_detail_api_attaches_specs_table_pt_eu_notes_and_verbatim_primary_textbooks(tmp_path: Path) -> None:
    """GET /api/manuals/{manual_id} must deliver both structured engineering tables and verbatim textbook excerpts."""
    import shutil

    test_db = tmp_path / "manuals_api_check.db"
    shutil.copy2(SEED_DB, test_db)
    app = create_app(db_path=test_db)
    with TestClient(app) as client:
        for mid, expected_doc_prefix in (
            ("FM-CONST-01", "USARMY-FM5-428"),
            ("FM-CONST-03", "USARMY-FM5-426"),
            ("FM-PROT-01", "FEMA-P737"),
            ("FM-PLUMB-01", "USARMY-"),
            ("FM-WELD-01", "USARMY-TM9-237"),
            ("FM-WELD-05", "USARMY-TC9-524"),
            ("FM-MECH-02", "USARMY-TM9-2700"),
            ("FM-SUBS-03", "USDA-"),
        ):
            resp = client.get(f"/api/manuals/{mid}")
            assert resp.status_code == 200
            data = resp.json()
            assert len(data["reference_specs_table"]) >= 3
            assert len(data["portugal_eu_adaptation_notes"]) >= 2
            assert data["literature_passages_count"] >= 3
            passages = data["verbatim_literature_passages"]
            assert any(p["doc_id"].startswith(expected_doc_prefix) for p in passages), (
                f"{mid} expected passage from {expected_doc_prefix}, got {[p['doc_id'] for p in passages]}"
            )
            assert all(not p["record_id"].startswith("REC-FM-") for p in passages)
            assert all(detect_literature_noise(p["verbatim_excerpt"]) == [] for p in passages)
