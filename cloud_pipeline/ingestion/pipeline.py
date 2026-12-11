"""Phase 2 End-to-End Document Ingestion Pipeline (License -> Layout -> Cross-Validation -> Storage)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from cloud_pipeline.licensing.gate import validate_license
from cloud_pipeline.pdf_layout.extractor import ExtractedPDFDocument, extract_pdf_layout
from cloud_pipeline.provenance.tracker import sha256_file
from cloud_pipeline.validation.cross_validator import CrossValidationVerdict, CrossValidator
from edge_runtime.storage.db import AegisStorage
from schemas.evidence.models import (
    AtomicEvidenceRecord,
    AtomicRecordType,
    AuthorityTier,
    SourceDocument,
    UncertaintyClass,
    VerificationStatus,
)


@dataclass
class IngestionSourceSpec:
    doc_id: str
    pdf_path: Path
    title: str
    publisher: str
    source_url: str
    published_at: str
    revision: str
    language: str
    jurisdiction: str
    license: str
    authority_tier: AuthorityTier
    domain_id: str
    record_type: AtomicRecordType = AtomicRecordType.PROCEDURE_STEP
    max_pages: int | None = None
    start_page: int = 1
    sample_stride: int = 1
    for_redistribution: bool = True
    is_test_fixture: bool = False


@dataclass
class IngestionReport:
    doc_id: str
    license_approved: bool
    pages_processed: int
    total_candidates: int
    accepted_records: int
    quarantined_records: int
    tables_extracted: int
    diagrams_extracted: int
    schema_valid_rate: float
    verdicts: list[CrossValidationVerdict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def _extract_identifier_keys(text: str, domain_id: str) -> list[str]:
    keys: set[str] = set()
    for token in re.findall(
        r"\b(?:USDA|FEMA|EPA|WHO|FAO|NIST|CISA|NIFOG|USGS|NOAA|NREL|ANEPC|ANACOM|OSHA|IEC|NEC|ISO|GHS|"
        r"PMR446|EU868|LoRa|WGS84|UTM|MGRS|NaOCl|IGBT|MOSFET|SMPS|BMS|MPPT|LiFePO4|TO-247|UC3842|IRFP460|"
        r"OBD-II|P0\d{3}|R\d{2,4}[a-zA-Z]?|E\d{2}T-\w+|E[678]0\d{2}|SMAW|GMAW|GTAW|FCAW|NHL\s*3\.5|CEM\s*II|"
        r"FM\s*21-76|FM\s*5-125|FM\s*5-426|FM\s*5-428|TM\s*9-237|TC\s*9-524|TM\s*5-810-5|EN\s*511[12]|P-737)\b",
        text,
    ):
        keys.add(token)
    for m in re.findall(r"\b\d+(?:\.\d+)?\s*(?:psi|bar|kPa|MPa|minutes|min|ft|feet|mm|cm|mg/L|NTU|°F|°C|MHz|kHz|V|A|W|kW|kWh|%)\b", text, re.I):
        keys.add(m.strip())
    keys.add(domain_id)
    return sorted(keys)[:16]


class DocumentIngestionPipeline:
    """Ingests legally verified PDFs into SQLite with strict layout provenance and quarantine."""

    def __init__(self, storage: AegisStorage, validator: CrossValidator | None = None) -> None:
        self.storage = storage
        self.validator = validator or CrossValidator()

    def ingest_pdf(self, spec: IngestionSourceSpec) -> IngestionReport:
        # 1. License Gate (Section 5.7)
        lic = validate_license(spec.license, for_redistribution=spec.for_redistribution)
        if not lic.allowed:
            return IngestionReport(
                doc_id=spec.doc_id,
                license_approved=False,
                pages_processed=0,
                total_candidates=0,
                accepted_records=0,
                quarantined_records=0,
                tables_extracted=0,
                diagrams_extracted=0,
                schema_valid_rate=0.0,
                errors=[lic.reason],
            )

        sha = sha256_file(spec.pdf_path)
        extracted: ExtractedPDFDocument = extract_pdf_layout(
            spec.pdf_path,
            max_pages=spec.max_pages,
            enable_ocr_fallback=True,
            start_page=spec.start_page,
            sample_stride=spec.sample_stride,
        )

        # Register SourceDocument with exact SHA-256 provenance
        src_doc = SourceDocument(
            doc_id=spec.doc_id,
            title=spec.title,
            publisher=spec.publisher,
            source_url=spec.source_url,
            published_at=spec.published_at,
            revision=spec.revision,
            language=spec.language,
            jurisdiction=spec.jurisdiction,
            license=spec.license,
            sha256=sha,
            authority_tier=spec.authority_tier,
            verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
            hazard_domain=spec.domain_id,
            applicability_metadata={
                "source_filename": spec.pdf_path.name,
                "pages_extracted": extracted.page_count,
            },
            is_test_fixture=spec.is_test_fixture,
        )
        self.storage.upsert_source_document(src_doc)

        verdicts: list[CrossValidationVerdict] = []
        schema_valid = 0
        total_candidates = 0
        tables_count = 0
        diagrams_count = 0

        for page in extracted.pages:
            diagrams_count += len(page.diagrams)

            # Page-level text record (multi-column reading order preserved + safety warnings & footnotes)
            if len(page.reading_order_text.strip()) >= 40:
                total_candidates += 1
                bbox_page = {
                    "page": page.page_num,
                    "width": round(page.width, 1),
                    "height": round(page.height, 1),
                    "is_multi_column": page.is_multi_column,
                    "diagrams": [
                        {
                            "figure_id": d.figure_id,
                            "width": d.width,
                            "height": d.height,
                            "bbox": list(d.bbox) if d.bbox else None,
                            "caption": d.nearby_caption,
                        }
                        for d in page.diagrams
                    ],
                }
                snippet = page.reading_order_text[:2800]
                first_line = next((ln.strip() for ln in snippet.splitlines() if len(ln.strip()) >= 5), spec.title)
                rec = AtomicEvidenceRecord(
                    record_id=f"{spec.doc_id}-P{page.page_num:03d}",
                    record_type=spec.record_type,
                    doc_id=spec.doc_id,
                    domain_id=spec.domain_id,
                    section_or_page=f"Page {page.page_num}",
                    identifier_keys=_extract_identifier_keys(snippet, spec.domain_id),
                    title=f"{spec.title} — p.{page.page_num}: {first_line[:90]}",
                    body_text=snippet,
                    payload={
                        "page_num": page.page_num,
                        "warnings_count": len(page.warnings),
                        "warnings": page.warnings[:5],
                        "diagrams_count": len(page.diagrams),
                    },
                    applicability_conditions=[f"Jurisdiction: {spec.jurisdiction}", f"Source revision: {spec.revision}"],
                    limitations=[],
                    contraindications=page.warnings[:3],
                    verification_status=VerificationStatus.UNVERIFIED,
                    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
                    ocr_confidence=page.ocr_confidence,
                    bbox_json=bbox_page,
                    is_test_fixture=spec.is_test_fixture,
                )
                schema_valid += 1
                validated_rec, verdict = self.validator.validate_record(
                    rec,
                    source_page_text=page.reading_order_text,
                    page_footnotes=page.footnotes,
                )
                self.storage.upsert_atomic_record(validated_rec)
                verdicts.append(verdict)

            # Table-level structured records (row/column alignment + missing-header quarantine!)
            for tbl in page.tables:
                if not tbl.rows:
                    continue
                tables_count += 1
                total_candidates += 1
                header_line = " | ".join(h or "<EMPTY>" for h in tbl.headers)
                row_lines = [" | ".join(r) for r in tbl.rows[:12]]
                body = f"Table P{page.page_num}-T{tbl.table_index}\nHeaders: {header_line}\n" + "\n".join(row_lines)
                rec = AtomicEvidenceRecord(
                    record_id=f"{spec.doc_id}-P{page.page_num:03d}-T{tbl.table_index:02d}",
                    record_type=spec.record_type,
                    doc_id=spec.doc_id,
                    domain_id=spec.domain_id,
                    section_or_page=f"Page {page.page_num}",
                    table_or_figure_id=f"P{page.page_num}-T{tbl.table_index}",
                    identifier_keys=_extract_identifier_keys(body, spec.domain_id),
                    title=f"{spec.title} — Table P{page.page_num}-T{tbl.table_index}",
                    body_text=body[:2800],
                    payload={
                        "page_num": page.page_num,
                        "table_index": tbl.table_index,
                        "headers": tbl.headers,
                        "rows": tbl.rows[:25],
                        "row_count": len(tbl.rows),
                        "col_count": len(tbl.headers),
                    },
                    applicability_conditions=[f"Exact table alignment from {spec.doc_id} Page {page.page_num}"],
                    limitations=[],
                    contraindications=[],
                    verification_status=VerificationStatus.UNVERIFIED,
                    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
                    ocr_confidence=page.ocr_confidence,
                    bbox_json={"page": page.page_num, "bbox": list(tbl.bbox) if tbl.bbox else None},
                    is_test_fixture=spec.is_test_fixture,
                )
                schema_valid += 1
                validated_rec, verdict = self.validator.validate_record(
                    rec,
                    source_page_text=page.reading_order_text,
                    page_footnotes=tbl.raw_footnotes,
                    table_missing_headers=tbl.has_missing_headers,
                )
                self.storage.upsert_atomic_record(validated_rec)
                verdicts.append(verdict)

        accepted = sum(1 for v in verdicts if v.accepted)
        quarantined = sum(1 for v in verdicts if v.quarantined)
        rate = (schema_valid / total_candidates) if total_candidates else 1.0

        return IngestionReport(
            doc_id=spec.doc_id,
            license_approved=True,
            pages_processed=extracted.page_count,
            total_candidates=total_candidates,
            accepted_records=accepted,
            quarantined_records=quarantined,
            tables_extracted=tables_count,
            diagrams_extracted=diagrams_count,
            schema_valid_rate=round(rate, 4),
            verdicts=verdicts,
        )
