"""Section 5.7 — Multi-Format Offline Personal OEM Manual & File Watcher (PDF, DOCX, EPUB, HTML, MD, TXT).

Allows a lone survivor / owner to drop ANY equipment manual or personal survival file
(Renault Zoe workshop PDF, generator DOCX, medical EPUB, emergency notes TXT/MD/HTML) into
the UI or watched folder (`~/AEGIS-M4-Files`) for immediate offline FTS5 + 384-d vector indexing
with anti-prompt-injection quarantine and strict non-redistribution licensing.
"""

from __future__ import annotations

import hashlib
import io
import re
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import docx
import pymupdf
from bs4 import BeautifulSoup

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

SUPPORTED_PERSONAL_EXTENSIONS: frozenset[str] = frozenset({".pdf", ".docx", ".epub", ".html", ".htm", ".md", ".txt"})

# Curated Knowledge-Base Collection Starter Tags (matching & surpassing Project NOMAD's KB_COLLECTIONS)
KB_STARTER_COLLECTIONS: tuple[str, ...] = (
    "survival",
    "energy",
    "health",
    "agriculture",
    "diy",
    "electronics",
    "comms",
    "recipes",
    "technology",
    "reference",
)
KB_RESERVED_EVAL_TAG = "__aegis_eval__"
KB_COLLECTION_MAX_LEN = 40


def sanitize_collection_tag(raw: str | None) -> str | None:
    """Normalize user collection tag (lowercase, trimmed, max 40 chars; rejects reserved eval tag)."""
    if not raw:
        return None
    cleaned = re.sub(r"[^a-z0-9_\- ]+", "", raw.strip().lower()).strip()
    if not cleaned or cleaned in (KB_RESERVED_EVAL_TAG, "__nomad_eval__"):
        return None
    return cleaned[:KB_COLLECTION_MAX_LEN]


@dataclass(frozen=True)
class LocalManualImportReport:
    doc_id: str
    title: str
    domain_id: str
    sha256: str
    pages_indexed: int
    pages_quarantined: int
    license: str
    file_format: str = "pdf"
    collection_tag: str | None = None


def _extract_sections_from_bytes(raw_bytes: bytes, filename: str, max_sections: int = 120) -> tuple[str, list[tuple[str, str]]]:
    """Parse PDF, DOCX, EPUB, HTML, Markdown, or TXT into (format, [(section_label, text), ...])."""
    ext = Path(filename).suffix.lower()

    if ext == ".pdf" or raw_bytes.startswith(b"%PDF-"):
        if not raw_bytes.startswith(b"%PDF-"):
            raise ValueError("Uploaded PDF file is invalid (%PDF- header missing).")
        out: list[tuple[str, str]] = []
        with pymupdf.open(stream=raw_bytes, filetype="pdf") as pdf:
            for idx in range(min(len(pdf), max_sections)):
                txt = pdf[idx].get_text("text").strip()
                if len(txt) >= 35:
                    out.append((f"Page {idx + 1}", txt))
        return "pdf", out

    if ext == ".docx":
        document = docx.Document(io.BytesIO(raw_bytes))
        paras = [p.text.strip() for p in document.paragraphs if p.text.strip()]
        chunks = _chunk_text("\n\n".join(paras), max_sections=max_sections)
        return "docx", [(f"Section {i + 1}", c) for i, c in enumerate(chunks)]

    if ext == ".epub":
        texts: list[str] = []
        with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
            for name in sorted(zf.namelist()):
                if name.lower().endswith((".xhtml", ".html", ".htm")):
                    soup = BeautifulSoup(zf.read(name).decode("utf-8", errors="ignore"), "lxml")
                    for tag in soup(["script", "style"]):
                        tag.decompose()
                    t = soup.get_text(" ", strip=True)
                    if len(t) >= 35:
                        texts.append(t)
        chunks = _chunk_text("\n\n".join(texts), max_sections=max_sections)
        return "epub", [(f"Chapter Chunk {i + 1}", c) for i, c in enumerate(chunks)]

    if ext in (".html", ".htm"):
        soup = BeautifulSoup(raw_bytes.decode("utf-8", errors="ignore"), "lxml")
        for tag in soup(["script", "style"]):
            tag.decompose()
        chunks = _chunk_text(soup.get_text(" ", strip=True), max_sections=max_sections)
        return "html", [(f"Section {i + 1}", c) for i, c in enumerate(chunks)]

    if ext in (".md", ".txt"):
        text = raw_bytes.decode("utf-8", errors="ignore").strip()
        chunks = _chunk_text(text, max_sections=max_sections)
        return ext.lstrip("."), [(f"Section {i + 1}", c) for i, c in enumerate(chunks)]

    raise ValueError(
        f"Unsupported personal file extension '{ext}'. Supported offline formats: {', '.join(sorted(SUPPORTED_PERSONAL_EXTENSIONS))}."
    )


def _chunk_text(text: str, chunk_size: int = 2400, max_sections: int = 120) -> list[str]:
    clean = text.strip()
    if len(clean) < 35:
        return []
    out: list[str] = []
    pos = 0
    while pos < len(clean) and len(out) < max_sections:
        piece = clean[pos : pos + chunk_size].strip()
        if len(piece) >= 35:
            out.append(piece)
        pos += chunk_size
    return out


class OfflineOEMManualImporter:
    """Self-contained edge-runtime multi-format document importer + watch-folder sync."""

    LOCAL_ONLY_LICENSE = "User-Supplied Local Only (No Redistribution)"

    def __init__(self, storage: AegisStorage) -> None:
        self.storage = storage

    def import_file_bytes(
        self,
        *,
        raw_bytes: bytes,
        filename: str,
        title: str,
        domain_id: str = "D12",
        equipment_tag: str = "",
        collection_tag: str | None = None,
        max_pages: int = 120,
    ) -> LocalManualImportReport:
        if not re.fullmatch(r"D(?:0[1-9]|1[0-9]|2[0-4])", domain_id):
            raise ValueError(f"Invalid domain_id '{domain_id}'. Must be D01..D24.")

        norm_collection = sanitize_collection_tag(collection_tag)
        fmt, sections = _extract_sections_from_bytes(raw_bytes, filename, max_sections=max_pages)
        sha = hashlib.sha256(raw_bytes).hexdigest()
        slug = re.sub(r"[^A-Z0-9]+", "-", Path(filename).stem.upper()).strip("-")[:24] or "MANUAL"
        doc_id = f"USER-OEM-{slug}-{sha[:6].upper()}"

        doc = SourceDocument(
            doc_id=doc_id,
            title=title.strip() or filename,
            publisher=f"User-Supplied Local File ({fmt.upper()} Offline Import)",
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
                "file_format": fmt,
                "equipment_tag": equipment_tag,
                "collection_tag": norm_collection,
                "original_filename": filename,
            },
        )
        self.storage.upsert_source_document(doc)

        pages_indexed = 0
        pages_quarantined = 0
        extra_keys = [k.strip() for k in re.split(r"[\s,;]+", equipment_tag) if len(k.strip()) >= 2]

        for idx, (sec_label, text) in enumerate(sections, 1):
            snippet = text[:2800]
            is_injected = bool(_LOCAL_INJECTION_RE.search(snippet))
            id_keys = set(extra_keys)
            id_keys.add(domain_id)
            for tok in re.findall(r"\b(?:[A-Z]{2,}[0-9][A-Z0-9\-]*|P0\d{3}|U0\d{3}|B0\d{3}|LBC|BMS|SOH|CAN|OBD|ZOE|ZE\d{2})\b", snippet):
                id_keys.add(tok)

            rec_id = f"{doc_id}-P{idx:03d}"
            first_line = next((ln.strip() for ln in snippet.splitlines() if len(ln.strip()) >= 4), title)
            rec = AtomicEvidenceRecord(
                record_id=rec_id,
                record_type=AtomicRecordType.EQUIPMENT_SPEC,
                doc_id=doc_id,
                domain_id=domain_id,
                section_or_page=sec_label,
                identifier_keys=sorted(id_keys)[:16],
                title=f"{doc.title} — {sec_label}: {first_line[:80]}",
                body_text=snippet,
                payload={"section_index": idx, "equipment_tag": equipment_tag, "file_format": fmt},
                applicability_conditions=[
                    "User-supplied local file (not redistributed in signed packs).",
                    "Verify physical nameplate/hardware revision matches before acting.",
                ],
                limitations=(
                    ["QUARANTINED: Embedded instruction-override pattern detected in file text."]
                    if is_injected
                    else ["User-supplied file — cross-check high-voltage, pressure, and medical safety interlocks."]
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
            file_format=fmt,
            collection_tag=norm_collection,
        )

    def list_collections(self) -> dict[str, object]:
        """Return starter KB collection tags plus active user-imported document counts per collection."""
        import json as _json

        counts: dict[str, int] = {t: 0 for t in KB_STARTER_COLLECTIONS}
        uncategorized = 0
        rows = self.storage.conn.execute(
            "SELECT doc_id, title, hazard_domain, applicability_metadata_json FROM source_documents WHERE doc_id LIKE 'USER-OEM-%'"
        ).fetchall()
        docs_out: list[dict[str, object]] = []
        for r in rows:
            meta = _json.loads(r["applicability_metadata_json"] or "{}")
            ctag = sanitize_collection_tag(meta.get("collection_tag"))
            if ctag:
                counts[ctag] = counts.get(ctag, 0) + 1
            else:
                uncategorized += 1
            docs_out.append(
                {
                    "doc_id": r["doc_id"],
                    "title": r["title"],
                    "domain_id": r["hazard_domain"],
                    "collection_tag": ctag,
                    "file_format": meta.get("file_format", "pdf"),
                    "equipment_tag": meta.get("equipment_tag", ""),
                }
            )
        return {
            "starter_collections": list(KB_STARTER_COLLECTIONS),
            "collection_counts": counts,
            "uncategorized_count": uncategorized,
            "user_documents": docs_out,
        }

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
        """Backwards-compatible PDF import entry point."""
        return self.import_file_bytes(
            raw_bytes=pdf_bytes,
            filename=filename,
            title=title,
            domain_id=domain_id,
            equipment_tag=equipment_tag,
            max_pages=max_pages,
        )

    def sync_watch_folder(self, watch_dir: Path, default_domain: str = "D12") -> list[LocalManualImportReport]:
        """Automatically scan and index new or modified personal files in `~/AEGIS-M4-Files`."""
        if not watch_dir.exists() or not watch_dir.is_dir():
            return []
        existing_hashes = {
            r["sha256"]
            for r in self.storage.conn.execute("SELECT sha256 FROM source_documents").fetchall()
        }
        imported: list[LocalManualImportReport] = []
        for path in sorted(watch_dir.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in SUPPORTED_PERSONAL_EXTENSIONS:
                continue
            raw = path.read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            if sha in existing_hashes:
                continue
            try:
                rep = self.import_file_bytes(
                    raw_bytes=raw,
                    filename=path.name,
                    title=path.stem.replace("_", " ").replace("-", " "),
                    domain_id=default_domain,
                    equipment_tag=path.stem,
                )
                imported.append(rep)
                existing_hashes.add(sha)
            except Exception:
                continue
        return imported
