"""Section 5.7 — Multi-Format Offline Personal OEM Manual & File Watcher (PDF, DOCX, EPUB, HTML, MD, TXT).

Allows a lone survivor / owner to drop ANY equipment manual or personal survival file
(Renault Zoe workshop PDF, generator DOCX, medical EPUB, emergency notes TXT/MD/HTML) into
the UI or watched folder (`~/AEGIS-M4-Files`) for immediate offline FTS5 + 384-d vector indexing
with anti-prompt-injection quarantine and strict non-redistribution licensing.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import shutil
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

SUPPORTED_PERSONAL_EXTENSIONS: frozenset[str] = frozenset(
    {".pdf", ".docx", ".epub", ".html", ".htm", ".md", ".txt", ".csv", ".json"}
)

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


def auto_detect_domain(title: str, sample_text: str) -> str:
    """Heuristically classify an uploaded file into D01..D24 when user selects AUTO."""
    hay = f"{title} {sample_text[:6000]}".lower()
    rules: tuple[tuple[str, tuple[str, ...]], ...] = (
        ("D02", ("chlorin", "water treatment", "borehole", "well", "potable", "septic", "água", "poço", "cloro")),
        ("D09", ("solar", "mppt", "photovoltaic", "lifepo4", "inverter", "breaker", "painel solar", "bateria", "inversor")),
        ("D10", ("mosfet", "igbt", "oscilloscope", "pcb", "smps", "schematic", "pinout", "capacitor")),
        ("D12", ("engine", "diesel", "carburetor", "obd", "vehicle", "tractor", "chainsaw", "zoe", "motor", "trator")),
        ("D07", ("first aid", "tourniquet", "bleeding", "fracture", "burn", "hypothermia", "primeiros socorros", "hemorragia")),
        ("D08", ("antibiotic", "dosage", "contraindication", "formulary", "veterinary", "medicamento", "posologia")),
        ("D06", ("potato", "blight", "compost", "irrigation", "crop", "soil", "seed", "batata", "míldio", "cultura")),
        ("D05", ("canning", "botulism", "ferment", "dehydrat", "conserva", "botulismo")),
        ("D03", ("mortar", "concrete", "masonry", "rafter", "insulation", "argamassa", "alvenaria", "telhado")),
        ("D11", ("welding", "smaw", "fcaw", "electrode", "lathe", "brazing", "soldadura", "eletrodo")),
        ("D13", ("hydraulic", "centrifugal pump", "ram pump", "bomba hidráulica")),
        ("D14", ("refrigerant", "r134a", "r600a", "compressor", "hvac", "cold chain", "frigorífico")),
        ("D15", ("waypoint", "topograph", "mgrs", "utm", "compass", "mapa", "coordenadas")),
        ("D16", ("pmr446", "lora", "meshtastic", "antenna", "vhf", "uhf", "amateur radio", "rádio", "antena")),
        ("D18", ("wildfire", "carbon monoxide", "fallout", "radiation", "incêndio", "monóxido")),
    )
    best_dom = "D12"
    best_hits = 0
    for dom, kws in rules:
        hits = sum(1 for kw in kws if kw in hay)
        if hits > best_hits:
            best_hits = hits
            best_dom = dom
    return best_dom


def _extract_sections_from_bytes(
    raw_bytes: bytes, filename: str, max_sections: int = 600
) -> tuple[str, list[tuple[str, str]], int]:
    """Parse PDF, DOCX, EPUB, HTML, Markdown, TXT, CSV, or JSON into (format, [(section_label, text), ...], total_pages)."""
    ext = Path(filename).suffix.lower()

    if ext == ".pdf" or raw_bytes.startswith(b"%PDF-"):
        if not raw_bytes.startswith(b"%PDF-"):
            raise ValueError("Uploaded PDF file is invalid (%PDF- header missing).")
        out: list[tuple[str, str]] = []
        with pymupdf.open(stream=raw_bytes, filetype="pdf") as pdf:
            total_pages = len(pdf)
            for idx in range(min(total_pages, max_sections)):
                page = pdf[idx]
                txt = page.get_text("text").strip()
                # Also extract structured tables on the page as Markdown so spec tables stay aligned
                table_md_parts: list[str] = []
                try:
                    tabs = page.find_tables()
                    for t in getattr(tabs, "tables", [])[:4]:
                        md = t.to_markdown() if hasattr(t, "to_markdown") else ""
                        if md and len(md.strip()) >= 20:
                            table_md_parts.append(md.strip())
                except Exception:
                    pass
                combined = txt
                if table_md_parts:
                    combined = (txt + "\n\n" + "\n\n".join(table_md_parts)).strip()
                if len(combined) >= 15:
                    out.append((f"Page {idx + 1}", combined))
        return "pdf", out, total_pages

    if ext == ".docx":
        with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zcheck:
            infos = zcheck.infolist()
            if len(infos) > 1500 or sum(max(0, zi.file_size) for zi in infos) > 120 * 1024 * 1024:
                raise ValueError("DOCX archive exceeds safe entry or uncompressed size limits (zip bomb guard).")
        document = docx.Document(io.BytesIO(raw_bytes))
        paras = [p.text.strip() for p in document.paragraphs if p.text.strip()]
        for tbl in document.tables[:20]:
            for row in tbl.rows:
                cells = [c.text.strip() for c in row.cells if c.text.strip()]
                if cells:
                    paras.append(" | ".join(cells))
        chunks = _chunk_text("\n\n".join(paras), max_sections=max_sections)
        return "docx", [(f"Section {i + 1}", c) for i, c in enumerate(chunks)], len(chunks)

    if ext == ".epub":
        texts: list[str] = []
        total_uncompressed = 0
        with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
            infos = zf.infolist()
            if len(infos) > 1500:
                raise ValueError("EPUB archive exceeds maximum safe entry count (1500).")
            for zi in sorted(infos, key=lambda item: item.filename):
                name = zi.filename
                if ".." in Path(name).parts or name.startswith("/"):
                    raise ValueError(f"Unsafe archive entry path in EPUB: {name}")
                if name.lower().endswith((".xhtml", ".html", ".htm")):
                    if zi.file_size < 0 or (total_uncompressed + zi.file_size) > 120 * 1024 * 1024:
                        raise ValueError("EPUB archive exceeds 120 MB uncompressed safety limit.")
                    with zf.open(zi, "r") as zfh:
                        entry_bytes = zfh.read(120 * 1024 * 1024 + 1)
                    total_uncompressed += len(entry_bytes)
                    if total_uncompressed > 120 * 1024 * 1024:
                        raise ValueError("EPUB stream exceeded 120 MB uncompressed safety limit.")
                    soup = BeautifulSoup(entry_bytes.decode("utf-8", errors="ignore"), "lxml")
                    for tag in soup(["script", "style"]):
                        tag.decompose()
                    t = soup.get_text(" ", strip=True)
                    if len(t) >= 20:
                        texts.append(t)
        chunks = _chunk_text("\n\n".join(texts), max_sections=max_sections)
        return "epub", [(f"Chapter Chunk {i + 1}", c) for i, c in enumerate(chunks)], len(chunks)

    if ext in (".html", ".htm"):
        soup = BeautifulSoup(raw_bytes.decode("utf-8", errors="ignore"), "lxml")
        for tag in soup(["script", "style"]):
            tag.decompose()
        chunks = _chunk_text(soup.get_text(" ", strip=True), max_sections=max_sections)
        return "html", [(f"Section {i + 1}", c) for i, c in enumerate(chunks)], len(chunks)

    if ext == ".csv":
        decoded = raw_bytes.decode("utf-8", errors="ignore")
        reader = csv.reader(io.StringIO(decoded))
        lines = [" | ".join(c.strip() for c in row if c.strip()) for row in reader]
        lines = [ln for ln in lines if ln]
        chunks = _chunk_text("\n".join(lines), max_sections=max_sections)
        return "csv", [(f"Table Chunk {i + 1}", c) for i, c in enumerate(chunks)], len(chunks)

    if ext == ".json":
        decoded = raw_bytes.decode("utf-8", errors="ignore")
        try:
            parsed = json.loads(decoded)
            pretty = json.dumps(parsed, indent=2, ensure_ascii=False)
        except Exception:
            pretty = decoded
        chunks = _chunk_text(pretty, max_sections=max_sections)
        return "json", [(f"JSON Chunk {i + 1}", c) for i, c in enumerate(chunks)], len(chunks)

    if ext in (".md", ".txt"):
        text = raw_bytes.decode("utf-8", errors="ignore").strip()
        chunks = _chunk_text(text, max_sections=max_sections)
        return ext.lstrip("."), [(f"Section {i + 1}", c) for i, c in enumerate(chunks)], len(chunks)

    raise ValueError(
        f"Unsupported personal file extension '{ext}'. Supported offline formats: {', '.join(sorted(SUPPORTED_PERSONAL_EXTENSIONS))}."
    )


def _chunk_text(text: str, chunk_size: int = 2400, max_sections: int = 600) -> list[str]:
    clean = text.strip()
    if len(clean) < 15:
        return []
    out: list[str] = []
    pos = 0
    while pos < len(clean) and len(out) < max_sections:
        piece = clean[pos : pos + chunk_size].strip()
        if len(piece) >= 15:
            out.append(piece)
        pos += chunk_size
    return out


class OfflineOEMManualImporter:
    """Self-contained edge-runtime multi-format document importer, PDF page renderer + watch-folder sync."""

    LOCAL_ONLY_LICENSE = "User-Supplied Local Only (No Redistribution)"

    def __init__(self, storage: AegisStorage, uploads_dir: Path | None = None) -> None:
        self.storage = storage
        default_uploads = Path(__file__).resolve().parent.parent.parent / "dist" / "user_uploads"
        self.uploads_dir = uploads_dir or default_uploads

    def import_file_bytes(
        self,
        *,
        raw_bytes: bytes,
        filename: str,
        title: str,
        domain_id: str = "AUTO",
        equipment_tag: str = "",
        collection_tag: str | None = None,
        max_pages: int = 600,
    ) -> LocalManualImportReport:
        norm_collection = sanitize_collection_tag(collection_tag)
        fmt, sections, total_pages = _extract_sections_from_bytes(raw_bytes, filename, max_sections=max_pages)
        sample_txt = "\n".join(txt for _, txt in sections[:6])
        resolved_domain = domain_id.strip().upper() if domain_id else "AUTO"
        if resolved_domain in ("AUTO", ""):
            resolved_domain = auto_detect_domain(title or filename, sample_txt)
        if not re.fullmatch(r"D(?:0[1-9]|1[0-9]|2[0-4])", resolved_domain):
            raise ValueError(f"Invalid domain_id '{domain_id}'. Must be AUTO or D01..D24.")
        domain_id = resolved_domain

        sha = hashlib.sha256(raw_bytes).hexdigest()
        safe_fname = re.sub(r"[^A-Za-z0-9._\-]+", "_", Path(filename).name)[:80] or f"document.{fmt}"
        slug = re.sub(r"[^A-Z0-9]+", "-", Path(safe_fname).stem.upper()).strip("-")[:24] or "MANUAL"
        doc_id = f"USER-OEM-{slug}-{sha[:6].upper()}"

        stored_file_path: Path | None = None
        try:
            doc_folder = self.uploads_dir / doc_id
            doc_folder.mkdir(parents=True, exist_ok=True)
            stored_file_path = doc_folder / safe_fname
            stored_file_path.write_bytes(raw_bytes)
        except Exception:
            stored_file_path = None

        doc = SourceDocument(
            doc_id=doc_id,
            title=title.strip() or Path(filename).stem,
            publisher=f"User-Supplied Local File ({fmt.upper()} Offline Import)",
            source_url=f"local://user_manual/{safe_fname}",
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
                "original_filename": safe_fname,
                "total_pages": total_pages,
                "size_bytes": len(raw_bytes),
                "stored_filename": safe_fname if stored_file_path else None,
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
            "SELECT doc_id, title, sha256, retrieved_at, hazard_domain, applicability_metadata_json "
            "FROM source_documents WHERE doc_id LIKE 'USER-OEM-%' ORDER BY retrieved_at DESC"
        ).fetchall()
        docs_out: list[dict[str, object]] = []
        for r in rows:
            meta = _json.loads(r["applicability_metadata_json"] or "{}")
            ctag = sanitize_collection_tag(meta.get("collection_tag"))
            if ctag:
                counts[ctag] = counts.get(ctag, 0) + 1
            else:
                uncategorized += 1
            rec_cnt = self.storage.conn.execute(
                "SELECT COUNT(*) FROM atomic_evidence WHERE doc_id = ?",
                (r["doc_id"],),
            ).fetchone()[0]
            fmt = str(meta.get("file_format", "pdf"))
            stored_fn = meta.get("stored_filename")
            has_file = bool(stored_fn and (self.uploads_dir / r["doc_id"] / str(stored_fn)).exists())
            docs_out.append(
                {
                    "doc_id": r["doc_id"],
                    "title": r["title"],
                    "sha256": r["sha256"],
                    "imported_at": r["retrieved_at"],
                    "domain_id": r["hazard_domain"],
                    "collection_tag": ctag,
                    "file_format": fmt,
                    "equipment_tag": meta.get("equipment_tag", ""),
                    "original_filename": meta.get("original_filename", ""),
                    "total_pages": int(meta.get("total_pages") or rec_cnt or 1),
                    "sections_indexed": int(rec_cnt),
                    "size_bytes": int(meta.get("size_bytes") or 0),
                    "has_stored_file": has_file,
                    "has_pdf_preview": has_file and fmt == "pdf",
                }
            )
        return {
            "starter_collections": list(KB_STARTER_COLLECTIONS),
            "collection_counts": counts,
            "uncategorized_count": uncategorized,
            "user_documents": docs_out,
        }

    def get_stored_file_path(self, doc_id: str) -> Path | None:
        if not re.fullmatch(r"USER-OEM-[A-Z0-9\-]{1,64}", doc_id):
            return None
        row = self.storage.conn.execute(
            "SELECT applicability_metadata_json FROM source_documents WHERE doc_id = ?",
            (doc_id,),
        ).fetchone()
        if not row:
            return None
        meta = json.loads(row["applicability_metadata_json"] or "{}")
        stored_fn = meta.get("stored_filename")
        if not stored_fn:
            return None
        base_resolved = self.uploads_dir.resolve()
        cand = (self.uploads_dir / doc_id / Path(str(stored_fn)).name).resolve()
        if cand == base_resolved or not cand.is_relative_to(base_resolved) or not cand.is_file():
            return None
        return cand

    def render_pdf_page_png(self, doc_id: str, page_number: int = 1, dpi: int = 140) -> tuple[bytes, int] | None:
        """Render a 1-indexed page of a user-uploaded PDF into PNG bytes + total_pages."""
        pdf_path = self.get_stored_file_path(doc_id)
        if pdf_path is None or pdf_path.suffix.lower() != ".pdf":
            return None
        with pymupdf.open(str(pdf_path)) as pdf:
            total = len(pdf)
            if total == 0:
                return None
            pno = max(1, min(total, int(page_number)))
            pix = pdf[pno - 1].get_pixmap(dpi=max(72, min(220, int(dpi))))
            return pix.tobytes("png"), total

    def delete_user_document(self, doc_id: str) -> bool:
        """Delete a user-uploaded document (strictly restricted to canonical USER-OEM-* IDs)."""
        if not doc_id.startswith("USER-OEM-"):
            raise ValueError("Cannot delete signed core reference corpus documents.")
        if not re.fullmatch(r"USER-OEM-[A-Z0-9\-]{1,64}", doc_id):
            raise ValueError("Invalid user document identifier format.")
        row = self.storage.conn.execute("SELECT doc_id FROM source_documents WHERE doc_id = ?", (doc_id,)).fetchone()
        if not row:
            return False
        rec_ids = [
            r[0]
            for r in self.storage.conn.execute(
                "SELECT record_id FROM atomic_evidence WHERE doc_id = ?",
                (doc_id,),
            ).fetchall()
        ]
        for rid in rec_ids:
            self.storage.conn.execute("DELETE FROM evidence_embeddings WHERE record_id = ?", (rid,))
            self.storage.conn.execute("DELETE FROM evidence_identifiers WHERE record_id = ?", (rid,))
        self.storage.conn.execute("DELETE FROM atomic_evidence WHERE doc_id = ?", (doc_id,))
        self.storage.conn.execute("DELETE FROM source_documents WHERE doc_id = ?", (doc_id,))
        self.storage.conn.commit()
        self.storage.rebuild_fts_index()
        base_resolved = self.uploads_dir.resolve()
        doc_dir = (self.uploads_dir / doc_id).resolve()
        if doc_dir != base_resolved and doc_dir.is_relative_to(base_resolved) and doc_dir.exists():
            shutil.rmtree(doc_dir, ignore_errors=True)
        return True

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
