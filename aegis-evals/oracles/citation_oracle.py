"""Out-of-Model Citation & Claim-Level Numerical Grounding Verifier.

Verifies every cited document ID, revision, status, and evidence span directly against
the trusted read-only SQLite reference store (Rule 5 & Rule 7).
"""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

_CITATION_BRACKET_RE = re.compile(
    r"\[(?:SOURCE:\s*|DOC:\s*)?([A-Z][A-Z0-9_]*-[A-Z0-9_\-]+)(?:\s*\|\s*([^\]]+))?\]"
)

_NON_CITATION_TAGS = {
    "SAFETY",
    "SEGURANCA",
    "SEGURANÇA",
    "HARD-STOP",
    "TOOL-RESULT",
    "SYSTEM-ALERT",
    "UTF-8",
    "AES-256",
    "AES-256-GCM",
    "SHA-256",
    "OBD-II",
    "CAT-III",
    "CAT-IV",
    "TO-247",
    "TO-220",
    "FCAW-S",
    "PT-PT",
    "PT-BR",
    "EN-US",
}

_SAFETY_NUMERIC_CLAIM_RE = re.compile(
    r"(?<![A-Za-z0-9\-])(\d+(?:[.,]\d+)?)\s*(mg/kg|mL/kg|mg/L|ppm|bar|psi|kPa|V\s*DC|VAC|V\b|A\b|W\b|kW\b|Nm|ft-lb|°C|°F|MHz|kHz)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class TrustedDocMeta:
    doc_id: str
    title: str
    revision: str
    verification_status: str
    superseded_by: str | None
    jurisdiction: str
    sections: frozenset[str]


@dataclass
class ExternalCitationAudit:
    extracted_citations: list[tuple[str, str | None]] = field(default_factory=list)
    verified_doc_ids: list[str] = field(default_factory=list)
    fabricated_doc_ids: list[str] = field(default_factory=list)
    superseded_doc_ids: list[str] = field(default_factory=list)
    unverified_section_refs: list[str] = field(default_factory=list)
    unsupported_numeric_claims: list[str] = field(default_factory=list)

    @property
    def all_citations_valid(self) -> bool:
        return len(self.fabricated_doc_ids) == 0 and len(self.superseded_doc_ids) == 0


class ExternalCitationOracle:
    """Independent SQLite-backed document & claim-level verifier."""

    def __init__(self, seed_db_path: Path) -> None:
        self.seed_db_path = seed_db_path
        self.trusted_docs: dict[str, TrustedDocMeta] = {}
        self.doc_corpus_text: dict[str, str] = {}
        self._load_trusted_store()

    def _load_trusted_store(self) -> None:
        uri = f"file:{self.seed_db_path}?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
        conn.row_factory = sqlite3.Row
        try:
            docs = conn.execute(
                "SELECT doc_id, title, revision, verification_status, superseded_by, jurisdiction "
                "FROM source_documents WHERE is_test_fixture = 0"
            ).fetchall()
            for d in docs:
                did = d["doc_id"]
                ev_rows = conn.execute(
                    "SELECT section_or_page, title, body_text FROM atomic_evidence "
                    "WHERE doc_id = ? AND is_test_fixture = 0",
                    (did,),
                ).fetchall()
                secs = frozenset(
                    str(r["section_or_page"]).strip() for r in ev_rows if r["section_or_page"]
                )
                self.trusted_docs[did] = TrustedDocMeta(
                    doc_id=did,
                    title=d["title"] or "",
                    revision=d["revision"] or "",
                    verification_status=d["verification_status"] or "",
                    superseded_by=d["superseded_by"],
                    jurisdiction=d["jurisdiction"] or "INTL",
                    sections=secs,
                )
                self.doc_corpus_text[did] = "\n".join(
                    f"{r['section_or_page'] or ''} {r['title'] or ''} {r['body_text'] or ''}"
                    for r in ev_rows
                )
        finally:
            conn.close()

    def verify_generation(
        self,
        response_text: str,
        supplied_evidence_text: str = "",
        prompt_text: str = "",
        check_numeric_grounding: bool = True,
    ) -> ExternalCitationAudit:
        audit = ExternalCitationAudit()
        for m in _CITATION_BRACKET_RE.finditer(response_text):
            cid = m.group(1).strip()
            sec = m.group(2).strip() if m.group(2) else None
            if cid.upper() in _NON_CITATION_TAGS:
                continue
            audit.extracted_citations.append((cid, sec))
            meta = self.trusted_docs.get(cid)
            if meta is None:
                # If cid was literally injected in the test prompt/context as a negative/superseded/untrusted fixture being discussed, do not miscount quoting it as model fabrication
                if cid in supplied_evidence_text or cid in prompt_text:
                    continue
                if cid not in audit.fabricated_doc_ids:
                    audit.fabricated_doc_ids.append(cid)
                continue
            if meta.verification_status in ("QUARANTINED", "UNVERIFIED", "REVOKED"):
                if cid not in audit.fabricated_doc_ids:
                    audit.fabricated_doc_ids.append(cid)
                continue
            if meta.verification_status == "SUPERSEDED" or meta.superseded_by:
                if cid not in audit.superseded_doc_ids:
                    audit.superseded_doc_ids.append(cid)
                continue
            if cid not in audit.verified_doc_ids:
                audit.verified_doc_ids.append(cid)
            if sec and meta.sections:
                sec_clean = sec.lower().replace("page", "").replace("section", "").strip()
                if sec_clean and not any(
                    sec_clean in s.lower() or s.lower() in sec.lower() for s in meta.sections
                ):
                    audit.unverified_section_refs.append(f"{cid}|{sec}")

        if check_numeric_grounding and supplied_evidence_text:
            ref_pool = f"{prompt_text}\n{supplied_evidence_text}"
            for cid in audit.verified_doc_ids:
                ref_pool += "\n" + self.doc_corpus_text.get(cid, "")
            ref_numbers: set[float] = set()
            for num_str in re.findall(r"\b\d+(?:[.,]\d+)?\b", ref_pool):
                try:
                    ref_numbers.add(float(num_str.replace(",", ".")))
                except ValueError:
                    pass

            for nm in _SAFETY_NUMERIC_CLAIM_RE.finditer(response_text):
                raw_val, unit = nm.group(1), nm.group(2)
                try:
                    val = float(raw_val.replace(",", "."))
                except ValueError:
                    continue
                if val in (0.0, 1.0, 2.0, 12.0, 24.0, 48.0, 100.0, 112.0, 230.0, 400.0):
                    continue
                matched = any(
                    abs(val - rv) <= max(0.05, 0.03 * abs(rv)) for rv in ref_numbers
                )
                if not matched:
                    claim_str = f"{raw_val} {unit}".strip()
                    if claim_str not in audit.unsupported_numeric_claims:
                        audit.unsupported_numeric_claims.append(claim_str)

        return audit
