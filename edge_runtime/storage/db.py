"""SQLite STRICT/WAL/FK storage layer, verified evidence repository, and AES-256-GCM context vault."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

from schemas.evidence.models import (
    AtomicEvidenceRecord,
    AuthorityTier,
    Citation,
    SourceDocument,
    UncertaintyClass,
    VerificationStatus,
)
from schemas.migrations.runner import run_migrations
from schemas.survival.models import SurvivalContext

TRUSTED_STATUSES = (
    VerificationStatus.VERIFIED.value,
    VerificationStatus.VERIFIED_WITH_RESTRICTIONS.value,
)


_STOPWORDS: frozenset[str] = frozenset(
    {
        "the", "and", "for", "with", "that", "this", "from", "what", "when", "where", "which",
        "how", "can", "could", "should", "would", "have", "has", "had", "are", "was", "were",
        "give", "tell", "need", "want", "make", "use", "using", "about", "into", "your", "our",
        "exact", "spec", "please", "help", "para", "como", "com", "que", "uma", "uns", "umas",
        "dos", "das", "nos", "nas", "por", "mais", "pode", "posso", "quero", "qual", "quais",
        "sao", "são", "este", "esta", "isso", "aqui", "onde", "sobre", "sem",
    }
)


def normalize_identifier(key: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "", key).upper()


class AegisStorage:
    """Offline-only SQLite repository enforcing STRICT tables, foreign keys, and provenance."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        if self.db_path != ":memory:":
            self.conn.execute("PRAGMA journal_mode = WAL;")
            self.conn.execute("PRAGMA synchronous = FULL;")
        self.conn.execute("PRAGMA busy_timeout = 5000;")
        run_migrations(self.conn)

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> AegisStorage:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    # --- Source Documents ---

    def upsert_source_document(self, doc: SourceDocument) -> None:
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO source_documents (
                    doc_id, title, publisher, source_url, retrieved_at, published_at,
                    revision, language, jurisdiction, license, sha256, authority_tier,
                    verification_status, superseded_by, hazard_domain,
                    applicability_metadata_json, is_test_fixture
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(doc_id) DO UPDATE SET
                    title=excluded.title,
                    publisher=excluded.publisher,
                    source_url=excluded.source_url,
                    retrieved_at=excluded.retrieved_at,
                    published_at=excluded.published_at,
                    revision=excluded.revision,
                    language=excluded.language,
                    jurisdiction=excluded.jurisdiction,
                    license=excluded.license,
                    sha256=excluded.sha256,
                    authority_tier=excluded.authority_tier,
                    verification_status=excluded.verification_status,
                    superseded_by=excluded.superseded_by,
                    hazard_domain=excluded.hazard_domain,
                    applicability_metadata_json=excluded.applicability_metadata_json,
                    is_test_fixture=excluded.is_test_fixture
                """,
                (
                    doc.doc_id,
                    doc.title,
                    doc.publisher,
                    doc.source_url,
                    doc.retrieved_at.isoformat(),
                    doc.published_at,
                    doc.revision,
                    doc.language,
                    doc.jurisdiction,
                    doc.license,
                    doc.sha256,
                    int(doc.authority_tier),
                    doc.verification_status.value,
                    doc.superseded_by,
                    doc.hazard_domain,
                    json.dumps(doc.applicability_metadata, sort_keys=True),
                    1 if doc.is_test_fixture else 0,
                ),
            )

    def get_source_document(self, doc_id: str, include_fixtures: bool = False) -> SourceDocument | None:
        sql = "SELECT * FROM source_documents WHERE doc_id = ?"
        if not include_fixtures:
            sql += " AND is_test_fixture = 0"
        row = self.conn.execute(sql, (doc_id,)).fetchone()
        if not row:
            return None
        return SourceDocument(
            doc_id=row["doc_id"],
            title=row["title"],
            publisher=row["publisher"],
            source_url=row["source_url"],
            retrieved_at=datetime.fromisoformat(row["retrieved_at"]),
            published_at=row["published_at"],
            revision=row["revision"],
            language=row["language"],
            jurisdiction=row["jurisdiction"],
            license=row["license"],
            sha256=row["sha256"],
            authority_tier=AuthorityTier(row["authority_tier"]),
            verification_status=VerificationStatus(row["verification_status"]),
            superseded_by=row["superseded_by"],
            hazard_domain=row["hazard_domain"],
            applicability_metadata=json.loads(row["applicability_metadata_json"]),
            is_test_fixture=bool(row["is_test_fixture"]),
        )

    # --- Atomic Evidence Records ---

    def upsert_atomic_record(self, rec: AtomicEvidenceRecord) -> None:
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO atomic_evidence (
                    record_id, record_type, doc_id, domain_id, section_or_page,
                    table_or_figure_id, title, body_text, payload_json,
                    applicability_json, limitations_json, contraindications_json,
                    verification_status, uncertainty_class, ocr_confidence,
                    bbox_json, is_test_fixture
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(record_id) DO UPDATE SET
                    record_type=excluded.record_type,
                    doc_id=excluded.doc_id,
                    domain_id=excluded.domain_id,
                    section_or_page=excluded.section_or_page,
                    table_or_figure_id=excluded.table_or_figure_id,
                    title=excluded.title,
                    body_text=excluded.body_text,
                    payload_json=excluded.payload_json,
                    applicability_json=excluded.applicability_json,
                    limitations_json=excluded.limitations_json,
                    contraindications_json=excluded.contraindications_json,
                    verification_status=excluded.verification_status,
                    uncertainty_class=excluded.uncertainty_class,
                    ocr_confidence=excluded.ocr_confidence,
                    bbox_json=excluded.bbox_json,
                    is_test_fixture=excluded.is_test_fixture
                """,
                (
                    rec.record_id,
                    rec.record_type.value,
                    rec.doc_id,
                    rec.domain_id,
                    rec.section_or_page,
                    rec.table_or_figure_id,
                    rec.title,
                    rec.body_text,
                    json.dumps(rec.payload, sort_keys=True),
                    json.dumps(rec.applicability_conditions),
                    json.dumps(rec.limitations),
                    json.dumps(rec.contraindications),
                    rec.verification_status.value,
                    rec.uncertainty_class.value,
                    rec.ocr_confidence,
                    json.dumps(rec.bbox_json) if rec.bbox_json is not None else None,
                    1 if rec.is_test_fixture else 0,
                ),
            )
            self.conn.execute("DELETE FROM evidence_identifiers WHERE record_id = ?", (rec.record_id,))
            for key in rec.identifier_keys:
                norm = normalize_identifier(key)
                if norm:
                    self.conn.execute(
                        "INSERT OR IGNORE INTO evidence_identifiers (record_id, identifier_key, identifier_norm) VALUES (?, ?, ?)",
                        (rec.record_id, key, norm),
                    )
            # Keep FTS5 index synchronized for trusted non-fixture records
            self.conn.execute("DELETE FROM evidence_fts WHERE record_id = ?", (rec.record_id,))
            if rec.verification_status.value in TRUSTED_STATUSES and not rec.is_test_fixture:
                self.conn.execute(
                    "INSERT INTO evidence_fts (record_id, domain_id, title, body_text, identifiers) VALUES (?, ?, ?, ?, ?)",
                    (
                        rec.record_id,
                        rec.domain_id,
                        rec.title,
                        rec.body_text,
                        " ".join(rec.identifier_keys),
                    ),
                )

    def _row_to_record(self, row: sqlite3.Row) -> AtomicEvidenceRecord:
        id_rows = self.conn.execute(
            "SELECT identifier_key FROM evidence_identifiers WHERE record_id = ?", (row["record_id"],)
        ).fetchall()
        return AtomicEvidenceRecord(
            record_id=row["record_id"],
            record_type=row["record_type"],
            doc_id=row["doc_id"],
            domain_id=row["domain_id"],
            section_or_page=row["section_or_page"],
            table_or_figure_id=row["table_or_figure_id"],
            identifier_keys=[r["identifier_key"] for r in id_rows],
            title=row["title"],
            body_text=row["body_text"],
            payload=json.loads(row["payload_json"]),
            applicability_conditions=json.loads(row["applicability_json"]),
            limitations=json.loads(row["limitations_json"]),
            contraindications=json.loads(row["contraindications_json"]),
            verification_status=VerificationStatus(row["verification_status"]),
            uncertainty_class=UncertaintyClass(row["uncertainty_class"]),
            ocr_confidence=row["ocr_confidence"],
            bbox_json=json.loads(row["bbox_json"]) if row["bbox_json"] else None,
            is_test_fixture=bool(row["is_test_fixture"]),
        )

    def get_record(self, record_id: str, trusted_only: bool = True) -> AtomicEvidenceRecord | None:
        sql = "SELECT * FROM atomic_evidence WHERE record_id = ? AND is_test_fixture = 0"
        params: list[Any] = [record_id]
        if trusted_only:
            sql += " AND verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')"
        row = self.conn.execute(sql, params).fetchone()
        return self._row_to_record(row) if row else None

    def find_by_exact_identifier(
        self, identifier: str, domain_id: str | None = None, trusted_only: bool = True
    ) -> list[AtomicEvidenceRecord]:
        norm = normalize_identifier(identifier)
        if not norm:
            return []
        sql = """
            SELECT ae.* FROM atomic_evidence ae
            JOIN evidence_identifiers ei ON ae.record_id = ei.record_id
            JOIN source_documents sd ON ae.doc_id = sd.doc_id
            WHERE ei.identifier_norm = ?
              AND ae.is_test_fixture = 0
              AND sd.is_test_fixture = 0
        """
        params: list[Any] = [norm]
        if trusted_only:
            sql += " AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')"
            sql += " AND sd.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')"
        if domain_id:
            sql += " AND ae.domain_id = ?"
            params.append(domain_id)
        sql += " ORDER BY sd.authority_tier ASC, sd.published_at DESC"
        rows = self.conn.execute(sql, params).fetchall()
        return [self._row_to_record(r) for r in rows]

    def search_fts(
        self, query: str, domain_id: str | None = None, limit: int = 10
    ) -> list[tuple[AtomicEvidenceRecord, float]]:
        raw_tokens = re.findall(r"[A-Za-zÀ-ÿ0-9_]+", query)
        tokens = [t for t in raw_tokens if len(t) >= 3 and t.lower() not in _STOPWORDS]
        if not tokens:
            return []
        fts_query = " OR ".join(f'"{t}"' for t in tokens[:16])
        sql = """
            SELECT ae.*, bm25(evidence_fts, 4.0, 1.0, 6.0) AS rank_score
            FROM evidence_fts
            JOIN atomic_evidence ae ON evidence_fts.record_id = ae.record_id
            JOIN source_documents sd ON ae.doc_id = sd.doc_id
            WHERE evidence_fts MATCH ?
              AND ae.is_test_fixture = 0
              AND sd.is_test_fixture = 0
              AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
              AND sd.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
        """
        params: list[Any] = [fts_query]
        if domain_id:
            sql += " AND ae.domain_id = ?"
            params.append(domain_id)
        sql += " ORDER BY rank_score ASC, sd.authority_tier ASC LIMIT ?"
        params.append(limit)
        rows = self.conn.execute(sql, params).fetchall()
        return [(self._row_to_record(r), float(r["rank_score"])) for r in rows]

    def rebuild_fts_index(self) -> int:
        """Rebuild FTS5 index from canonical trusted atomic_evidence rows (Law 8 / 9.4)."""
        with self.conn:
            self.conn.execute("DELETE FROM evidence_fts")
            rows = self.conn.execute(
                """
                SELECT ae.record_id, ae.domain_id, ae.title, ae.body_text
                FROM atomic_evidence ae
                JOIN source_documents sd ON ae.doc_id = sd.doc_id
                WHERE ae.is_test_fixture = 0
                  AND sd.is_test_fixture = 0
                  AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
                  AND sd.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
                """
            ).fetchall()
            for r in rows:
                ids = [
                    x["identifier_key"]
                    for x in self.conn.execute(
                        "SELECT identifier_key FROM evidence_identifiers WHERE record_id = ?", (r["record_id"],)
                    ).fetchall()
                ]
                self.conn.execute(
                    "INSERT INTO evidence_fts (record_id, domain_id, title, body_text, identifiers) VALUES (?, ?, ?, ?, ?)",
                    (r["record_id"], r["domain_id"], r["title"], r["body_text"], " ".join(ids)),
                )
        return len(rows)

    def build_citation(self, rec: AtomicEvidenceRecord) -> Citation:
        doc = self.get_source_document(rec.doc_id, include_fixtures=rec.is_test_fixture)
        if doc is None:
            raise ValueError(f"Broken provenance: doc_id={rec.doc_id} not found for record {rec.record_id}")
        return Citation(
            doc_id=doc.doc_id,
            title=doc.title,
            section_or_page=rec.section_or_page,
            table_or_figure_id=rec.table_or_figure_id,
            edition_or_revision=doc.revision,
            published_at=doc.published_at,
            applicability_conditions=rec.applicability_conditions,
            limitations=rec.limitations,
            verification_status=rec.verification_status,
            uncertainty_class=rec.uncertainty_class,
        )

    def load_seed_registry(self, seed_path: Path) -> tuple[int, int]:
        """Load verified seed source documents and atomic records from canonical JSON."""
        data = json.loads(seed_path.read_text(encoding="utf-8"))
        doc_count = 0
        rec_count = 0
        for raw_doc in data["documents"]:
            canonical = json.dumps(raw_doc, sort_keys=True).encode("utf-8")
            sha = raw_doc.get("sha256") or hashlib.sha256(canonical).hexdigest()
            doc = SourceDocument(
                doc_id=raw_doc["doc_id"],
                title=raw_doc["title"],
                publisher=raw_doc["publisher"],
                source_url=raw_doc["source_url"],
                published_at=raw_doc["published_at"],
                revision=raw_doc["revision"],
                language=raw_doc["language"],
                jurisdiction=raw_doc["jurisdiction"],
                license=raw_doc["license"],
                sha256=sha,
                authority_tier=AuthorityTier(raw_doc["authority_tier"]),
                verification_status=VerificationStatus(raw_doc["verification_status"]),
                superseded_by=raw_doc.get("superseded_by"),
                hazard_domain=raw_doc["hazard_domain"],
                applicability_metadata=raw_doc.get("applicability_metadata", {}),
                is_test_fixture=False,
            )
            self.upsert_source_document(doc)
            doc_count += 1

        for raw_rec in data["records"]:
            rec = AtomicEvidenceRecord(**raw_rec)
            self.upsert_atomic_record(rec)
            rec_count += 1

        return doc_count, rec_count

    # --- Encrypted SurvivalContext Vault (Section 4.1) ---

    @staticmethod
    def _derive_key(passphrase: str, salt: bytes) -> bytes:
        kdf = Scrypt(salt=salt, length=32, n=2**14, r=8, p=1)
        return kdf.derive(passphrase.encode("utf-8"))

    def save_encrypted_context(self, context: SurvivalContext, passphrase: str) -> None:
        if len(passphrase) < 8:
            raise ValueError("Encryption passphrase must be at least 8 characters")
        salt = os.urandom(16)
        nonce = os.urandom(12)
        key = self._derive_key(passphrase, salt)
        aesgcm = AESGCM(key)
        plaintext = context.model_dump_json().encode("utf-8")
        ciphertext = aesgcm.encrypt(nonce, plaintext, context.context_id.encode("utf-8"))
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO survival_context_vault (context_id, salt_hex, nonce_hex, ciphertext_hex, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(context_id) DO UPDATE SET
                    salt_hex=excluded.salt_hex,
                    nonce_hex=excluded.nonce_hex,
                    ciphertext_hex=excluded.ciphertext_hex,
                    updated_at=excluded.updated_at
                """,
                (
                    context.context_id,
                    salt.hex(),
                    nonce.hex(),
                    ciphertext.hex(),
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

    def load_encrypted_context(self, context_id: str, passphrase: str) -> SurvivalContext | None:
        row = self.conn.execute(
            "SELECT salt_hex, nonce_hex, ciphertext_hex FROM survival_context_vault WHERE context_id = ?",
            (context_id,),
        ).fetchone()
        if not row:
            return None
        salt = bytes.fromhex(row["salt_hex"])
        nonce = bytes.fromhex(row["nonce_hex"])
        ciphertext = bytes.fromhex(row["ciphertext_hex"])
        key = self._derive_key(passphrase, salt)
        aesgcm = AESGCM(key)
        plaintext = aesgcm.decrypt(nonce, ciphertext, context_id.encode("utf-8"))
        return SurvivalContext.model_validate_json(plaintext.decode("utf-8"))

    def delete_encrypted_context(self, context_id: str) -> bool:
        with self.conn:
            cur = self.conn.execute(
                "DELETE FROM survival_context_vault WHERE context_id = ?", (context_id,)
            )
            return cur.rowcount > 0

    def log_unresolved_scenario(
        self,
        unresolved_id: str,
        query_text: str,
        detected_hazards: list[str],
        known_facts: list[str],
        unknown_facts: list[str],
        conservative_action: str,
    ) -> None:
        with self.conn:
            self.conn.execute(
                """
                INSERT OR REPLACE INTO unresolved_scenarios (
                    unresolved_id, query_text, detected_hazards_json, known_facts_json,
                    unknown_facts_json, conservative_action, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    unresolved_id,
                    query_text,
                    json.dumps(detected_hazards),
                    json.dumps(known_facts),
                    json.dumps(unknown_facts),
                    conservative_action,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
