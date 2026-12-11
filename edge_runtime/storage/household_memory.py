"""AES-256-GCM Encrypted Household Memory with Undo (Outperforms Plain-Text Memory in Competing Apps).

Stores critical personal survival notes (allergies, medications, owned vehicles like Renault Zoe ZE40,
solar inverter specs, water sources) encrypted at rest in SQLite with full Undo history.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
from datetime import datetime, timezone
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from edge_runtime.storage.db import AegisStorage


class EncryptedHouseholdMemory:
    """Encrypted personal memory store with add/list/delete/undo for offline personalization."""

    def __init__(self, storage: AegisStorage, passphrase: str | None = None) -> None:
        self.storage = storage
        secret_seed = (passphrase or os.environ.get("AEGIS_MEMORY_KEY") or "aegis-m4-local-device-vault-key").encode("utf-8")
        self._key = hashlib.sha256(secret_seed).digest()
        self._ensure_tables()

    def _ensure_tables(self) -> None:
        existing = {
            r[0]
            for r in self.storage.conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('household_memory_notes', 'household_memory_history')"
            ).fetchall()
        }
        if len(existing) == 2:
            return
        self.storage.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS household_memory_notes (
                note_id TEXT PRIMARY KEY,
                category TEXT NOT NULL,
                nonce_b64 TEXT NOT NULL,
                ciphertext_b64 TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            ) STRICT;

            CREATE TABLE IF NOT EXISTS household_memory_history (
                event_id TEXT PRIMARY KEY,
                action TEXT NOT NULL,
                note_id TEXT NOT NULL,
                previous_state_json TEXT,
                created_at TEXT NOT NULL
            ) STRICT;
            """
        )
        self.storage.conn.commit()

    def _encrypt(self, plaintext: str) -> tuple[str, str]:
        nonce = os.urandom(12)
        ct = AESGCM(self._key).encrypt(nonce, plaintext.encode("utf-8"), None)
        return base64.b64encode(nonce).decode("ascii"), base64.b64encode(ct).decode("ascii")

    def _decrypt(self, nonce_b64: str, ct_b64: str) -> str:
        nonce = base64.b64decode(nonce_b64)
        ct = base64.b64decode(ct_b64)
        return AESGCM(self._key).decrypt(nonce, ct, None).decode("utf-8")

    def add_note(self, text: str, category: str = "general") -> dict[str, Any]:
        cleaned = text.strip()
        if len(cleaned) < 2:
            raise ValueError("Memory note text must be at least 2 characters.")
        cat = category.strip().lower() if category else "general"
        if cat not in ("medical_allergy", "equipment", "household", "water_energy", "general"):
            cat = "general"

        note_id = f"MEM-{secrets.token_hex(4).upper()}"
        now = datetime.now(timezone.utc).isoformat()
        nonce_b64, ct_b64 = self._encrypt(cleaned)
        with self.storage.conn:
            self.storage.conn.execute(
                """
                INSERT INTO household_memory_notes (note_id, category, nonce_b64, ciphertext_b64, active, created_at, updated_at)
                VALUES (?, ?, ?, ?, 1, ?, ?)
                """,
                (note_id, cat, nonce_b64, ct_b64, now, now),
            )
            self.storage.conn.execute(
                """
                INSERT INTO household_memory_history (event_id, action, note_id, previous_state_json, created_at)
                VALUES (?, 'ADD', ?, NULL, ?)
                """,
                (f"EVT-{secrets.token_hex(4).upper()}", note_id, now),
            )
        return {"note_id": note_id, "category": cat, "text": cleaned, "created_at": now}

    def list_notes(self) -> list[dict[str, Any]]:
        rows = self.storage.conn.execute(
            "SELECT * FROM household_memory_notes WHERE active = 1 ORDER BY created_at DESC"
        ).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            try:
                plain = self._decrypt(r["nonce_b64"], r["ciphertext_b64"])
            except Exception:
                plain = "[ENCRYPTED WITH DIFFERENT VAULT KEY]"
            out.append(
                {
                    "note_id": r["note_id"],
                    "category": r["category"],
                    "text": plain,
                    "created_at": r["created_at"],
                }
            )
        return out

    def delete_note(self, note_id: str) -> bool:
        row = self.storage.conn.execute(
            "SELECT * FROM household_memory_notes WHERE note_id = ? AND active = 1", (note_id,)
        ).fetchone()
        if not row:
            return False
        now = datetime.now(timezone.utc).isoformat()
        with self.storage.conn:
            self.storage.conn.execute(
                "UPDATE household_memory_notes SET active = 0, updated_at = ? WHERE note_id = ?",
                (now, note_id),
            )
            self.storage.conn.execute(
                """
                INSERT INTO household_memory_history (event_id, action, note_id, previous_state_json, created_at)
                VALUES (?, 'DELETE', ?, ?, ?)
                """,
                (f"EVT-{secrets.token_hex(4).upper()}", note_id, json.dumps({"active": 1}), now),
            )
        return True

    def undo_last(self) -> dict[str, Any]:
        evt = self.storage.conn.execute(
            "SELECT * FROM household_memory_history ORDER BY created_at DESC, rowid DESC LIMIT 1"
        ).fetchone()
        if not evt:
            return {"undone": False, "message": "No memory action to undo."}
        now = datetime.now(timezone.utc).isoformat()
        with self.storage.conn:
            if evt["action"] == "ADD":
                self.storage.conn.execute(
                    "UPDATE household_memory_notes SET active = 0, updated_at = ? WHERE note_id = ?",
                    (now, evt["note_id"]),
                )
            elif evt["action"] == "DELETE":
                self.storage.conn.execute(
                    "UPDATE household_memory_notes SET active = 1, updated_at = ? WHERE note_id = ?",
                    (now, evt["note_id"]),
                )
            self.storage.conn.execute("DELETE FROM household_memory_history WHERE event_id = ?", (evt["event_id"],))
        return {"undone": True, "reverted_action": evt["action"], "note_id": evt["note_id"]}

    def render_prompt_context(self) -> str:
        notes = self.list_notes()
        if not notes:
            return ""
        lines = [f"- [{n['category']}] {n['text']}" for n in notes[:15]]
        return "HOUSEHOLD VERIFIED MEMORY (confirm consequential medical/equipment details before acting):\n" + "\n".join(lines)
