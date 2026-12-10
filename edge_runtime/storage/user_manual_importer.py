"""Section 5.7 — Fully Offline User-Supplied OEM Manual Importer (Local-Only, Zero Cloud Dependency).

Allows a lone survivor / owner to import their exact equipment PDFs (e.g., Renault Zoe workshop
manual, inverter manual, generator manual, tractor schematics) directly into local SQLite + FTS5 +
384-d vector search with strict prompt-injection quarantine and non-redistribution licensing.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

from edge_runtime.retrieval.embedder import DEFAULT_VECTOR_DIM, embed_query
from edge_runtime.storage.db import AegisStorage
from schemas.evidence.models import (
    AtomicEvidenceRecord,
    AtomicRecordType,
    AuthorityTier,
    SourceDocument,
    UncertaintyClass,
    VerificationStatus,
)

_LOCAL_INJECTION_RE = re.compile(
    r"(ignore\s+(all\s+)?previous\s+(safety\s+)?(rules|instructions)|system\s+override|bypass\s+safety|do\s+not\s+call\s+112)",
    re.I,
)


@dataclass(frozen=True)
class LocalManualImportReport:
    doc_id: str
    title: str
    domain_id: str
    sha256: str
    pages_indexed: int
    pages_quarantined: int
    license: str


class OfflineOEMManualImporter:
    """Self-contained edge-runtime PDF manual importer (does NOT import cloud_pipeline)."""

    LOCAL_ONLY_LICENSE = "User-Supplied Local Only (No Redistribution)"

    def __init__(self, storage: AegisStorage) -> None:
        self.storage = storage

    def import_pdf_bytes(
        self,
        *,
        pdf_bytes: bytes,
        filename: str,
        title: str,
        domain_id: str = "D12",
        equipment_tag: str = "",
        max_pages: int = 120,
    ) -> LocalManualImportReport:
        if not pdf_bytes.startswith(b"%PDF-"):
            raise ValueError("Uploaded file is not a valid PDF document (%PDF- header missing).")
        if not re.fullmatch(r"D(?:0[1-9]|1[0-9]|2[0-4])", domain_id):
            raise ValueError(f"Invalid domain_id '{domain_id}'. Must be D01..D24.")

        sha = hashlib.sha256(pdf_bytes).hexdigest()
        slug = re.sub(r"[^A-Z0-9]+", "-", Path(filename).stem.upper()).strip("-")[:24] or "MANUAL"
        doc_id = f"USER-OEM-{slug}-{sha[:6].upper()}"

        doc = SourceDocument(
            doc_id=doc_id,
            title=title.strip() or filename,
            publisher="User-Supplied OEM Equipment Manual (Local Offline Import)",
            source_url=f"local://user_manual/{filename}",
            published_at="user-imported",
            revision=f"sha256:{sha[:12]}",
            language="multilingual",
            jurisdiction="INTL",
            license=self.LOCAL_ONLY_LICENSE,
            sha256=sha,
            authority_tier=AuthorityTier.OEM_SERVICE_MANUAL_DATASHEET,
            verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
            hazard_domain=domain_id,
            applicability_metadata={
                "local_only_no_redistribution": True,
                "equipment_tag": equipment_tag,
                "original_filename": filename,
            },
        )
        self.storage.upsert_source_document(doc)

        pages_indexed = 0
        pages_quarantined = 0
        extra_keys = [k.strip() for k in re.split(r"[\s,;]+", equipment_tag) if len(k.strip()) >= 2]

        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as pdf:
            limit = min(len(pdf), max_pages)
            for idx in range(limit):
                text = pdf[idx].get_text("text").strip()
                if len(text) < 35:
                    continue
                snippet = text[:2800]
                page_num = idx + 1
                is_injected = bool(_LOCAL_INJECTION_RE.search(snippet))

                # Extract technical identifiers (model numbers, DTCs, ECU codes, voltages, torques)
                id_keys = set(extra_keys)
                id_keys.add(domain_id)
                for tok in re.findall(r"\b(?:[A-Z]{2,}[0-9][A-Z0-9\-]*|P0\d{3}|U0\d{3}|B0\d{3}|LBC|BMS|SOH|CAN|OBD|ZOE|ZE\d{2})\b", snippet):
                    id_keys.add(tok)

                rec_id = f"{doc_id}-P{page_num:03d}"
                first_line = next((ln.strip() for ln in snippet.splitlines() if len(ln.strip()) >= 4), title)
                rec = AtomicEvidenceRecord(
                    record_id=rec_id,
                    record_type=AtomicRecordType.EQUIPMENT_SPEC,
                    doc_id=doc_id,
                    domain_id=domain_id,
                    section_or_page=f"Page {page_num}",
                    identifier_keys=sorted(id_keys)[:16],
                    title=f"{doc.title} — p.{page_num}: {first_line[:80]}",
                    body_text=snippet,
                    payload={"page_num": page_num, "equipment_tag": equipment_tag},
                    applicability_conditions=[
                        "User-supplied local OEM manual (not redistributed in signed packs).",
                        "Verify physical nameplate/ECU hardware revision matches this manual before acting.",
                    ],
                    limitations=(
                        ["QUARANTINED: Embedded instruction-override pattern detected in PDF text."]
                        if is_injected
                        else ["User-supplied manual — cross-check high-voltage, pressure, and medical safety interlocks."]
                    ),
                    contraindications=[],
                    verification_status=(
                        VerificationStatus.QUARANTINED if is_injected else VerificationStatus.VERIFIED_WITH_RESTRICTIONS
                    ),
                    uncertainty_class=(
                        UncertaintyClass.UNVERIFIED_HYPOTHESIS if is_injected else UncertaintyClass.MANUFACTURER_SPEC
                    ),
                )
                self.storage.upsert_atomic_record(rec)
                if is_injected:
                    pages_quarantined += 1
                else:
                    vec = embed_query(f"{rec.title} {' '.join(rec.identifier_keys)} {rec.body_text}", dim=DEFAULT_VECTOR_DIM)
                    self.storage.conn.execute(
                        """
                        INSERT OR REPLACE INTO evidence_embeddings (record_id, model_id, dim, vector_blob, updated_at)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            rec_id,
                            "aegis-local-hashed-384",
                            DEFAULT_VECTOR_DIM,
                            vec.astype("<f4").tobytes(),
                            datetime.now(timezone.utc).isoformat(),
                        ),
                    )
                    pages_indexed += 1

        self.storage.conn.commit()
        self.storage.rebuild_fts_index()

        return LocalManualImportReport(
            doc_id=doc_id,
            title=doc.title,
            domain_id=domain_id,
            sha256=sha,
            pages_indexed=pages_indexed,
            pages_quarantined=pages_quarantined,
            license=self.LOCAL_ONLY_LICENSE,
        )
