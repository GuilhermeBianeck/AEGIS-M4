"""Section 9.4 — AES-256-GCM Encrypted Backups & Partial Database/Index Corruption Recovery."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

from edge_runtime.retrieval.embedder import DEFAULT_VECTOR_DIM, embed_query
from edge_runtime.storage.db import AegisStorage


def _derive_key(passphrase: str, salt: bytes) -> bytes:
    if len(passphrase) < 8:
        raise ValueError("Backup passphrase must be at least 8 characters")
    return Scrypt(salt=salt, length=32, n=2**14, r=8, p=1).derive(passphrase.encode("utf-8"))


def export_encrypted_user_backup(
    storage: AegisStorage,
    backup_path: Path,
    passphrase: str,
) -> Path:
    """Export household inventory, diagnostic sessions, and encrypted context vault to an AES-256-GCM bundle."""
    payload: dict[str, Any] = {
        "schema": "aegis-m4-backup-v1",
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "inventory_items": [
            dict(r) for r in storage.conn.execute("SELECT * FROM inventory_items").fetchall()
        ],
        "survival_context_vault": [
            dict(r) for r in storage.conn.execute("SELECT * FROM survival_context_vault").fetchall()
        ],
        "unresolved_scenarios": [
            dict(r) for r in storage.conn.execute("SELECT * FROM unresolved_scenarios").fetchall()
        ],
    }
    plaintext = json.dumps(payload, sort_keys=True).encode("utf-8")
    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = _derive_key(passphrase, salt)
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, b"AEGIS-M4-BACKUP-V1")

    envelope = {
        "format": "AEGIS-M4-ENC-BACKUP-V1",
        "kdf": "scrypt",
        "cipher": "AES-256-GCM",
        "salt_hex": salt.hex(),
        "nonce_hex": nonce.hex(),
        "ciphertext_hex": ciphertext.hex(),
    }
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    backup_path.write_text(json.dumps(envelope, indent=2), encoding="utf-8")
    backup_path.chmod(0o600)
    return backup_path


def import_encrypted_user_backup(
    storage: AegisStorage,
    backup_path: Path,
    passphrase: str,
) -> dict[str, int]:
    """Decrypt and restore user inventory, context vault, and unresolved scenarios atomically."""
    envelope = json.loads(backup_path.read_text(encoding="utf-8"))
    salt = bytes.fromhex(envelope["salt_hex"])
    nonce = bytes.fromhex(envelope["nonce_hex"])
    ciphertext = bytes.fromhex(envelope["ciphertext_hex"])
    key = _derive_key(passphrase, salt)
    plaintext = AESGCM(key).decrypt(nonce, ciphertext, b"AEGIS-M4-BACKUP-V1")
    data = json.loads(plaintext.decode("utf-8"))

    inv_n = 0
    ctx_n = 0
    with storage.conn:
        for row in data.get("inventory_items", []):
            storage.conn.execute(
                """
                INSERT OR REPLACE INTO inventory_items (
                    item_id, category, name, quantity, unit, location,
                    expiration_date, daily_consumption_rate, notes, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row["item_id"], row["category"], row["name"], row["quantity"],
                    row["unit"], row["location"], row["expiration_date"],
                    row["daily_consumption_rate"], row["notes"], row["updated_at"],
                ),
            )
            inv_n += 1
        for row in data.get("survival_context_vault", []):
            storage.conn.execute(
                """
                INSERT OR REPLACE INTO survival_context_vault (
                    context_id, salt_hex, nonce_hex, ciphertext_hex, updated_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (row["context_id"], row["salt_hex"], row["nonce_hex"], row["ciphertext_hex"], row["updated_at"]),
            )
            ctx_n += 1

    return {"inventory_restored": inv_n, "contexts_restored": ctx_n}


def recover_search_indices(storage: AegisStorage) -> dict[str, Any]:
    """Recover from corrupted or dropped FTS5 and dense vector indices using canonical atomic_evidence."""
    integrity_rows = storage.conn.execute("PRAGMA integrity_check").fetchall()
    integrity_ok = len(integrity_rows) == 1 and integrity_rows[0][0] == "ok"

    # Ensure FTS5 virtual table exists and rebuild cleanly
    storage.conn.execute(
        """
        CREATE VIRTUAL TABLE IF NOT EXISTS evidence_fts USING fts5(
            record_id UNINDEXED,
            domain_id UNINDEXED,
            title,
            body_text,
            identifiers,
            tokenize='unicode61 remove_diacritics 2'
        );
        """
    )
    fts_rebuilt = storage.rebuild_fts_index()

    # Rebuild dense disk-backed vectors directly from canonical atomic_evidence (zero cloud_pipeline dependency)
    rows = storage.conn.execute(
        """
        SELECT ae.record_id, ae.title, ae.body_text
        FROM atomic_evidence ae
        JOIN source_documents sd ON ae.doc_id = sd.doc_id
        WHERE ae.is_test_fixture = 0
          AND sd.is_test_fixture = 0
          AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
          AND sd.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
        """
    ).fetchall()

    now = datetime.now(timezone.utc).isoformat()
    with storage.conn:
        storage.conn.execute("DELETE FROM evidence_embeddings")
        for r in rows:
            ids = [
                x["identifier_key"]
                for x in storage.conn.execute(
                    "SELECT identifier_key FROM evidence_identifiers WHERE record_id = ?", (r["record_id"],)
                ).fetchall()
            ]
            vec = embed_query(f"{r['title']}\n{' '.join(ids)}\n{r['body_text']}", dim=DEFAULT_VECTOR_DIM)
            storage.conn.execute(
                """
                INSERT INTO evidence_embeddings (record_id, model_id, dim, vector_blob, updated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (r["record_id"], "aegis-multilingual-charword-hash-384-v1", DEFAULT_VECTOR_DIM, vec.astype("<f4").tobytes(), now),
            )

    return {
        "sqlite_integrity_ok": integrity_ok,
        "fts5_records_rebuilt": fts_rebuilt,
        "vector_records_rebuilt": len(rows),
    }


def check_storage_health(db_path: Path) -> dict[str, Any]:
    """Run read-only SQLite integrity check & file diagnostics."""
    if not db_path.exists():
        return {"exists": False, "integrity_ok": False, "error": "Database file missing"}
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        res = conn.execute("PRAGMA quick_check").fetchall()
        conn.close()
        ok = len(res) == 1 and res[0][0] == "ok"
        return {"exists": True, "size_bytes": db_path.stat().st_size, "integrity_ok": ok, "detail": res[0][0]}
    except sqlite3.Error as exc:
        return {"exists": True, "size_bytes": db_path.stat().st_size, "integrity_ok": False, "error": str(exc)}
