"""Checksum-verified SQLite migration runner for AEGIS-M4."""

from __future__ import annotations

import hashlib
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

MIGRATIONS_DIR = Path(__file__).resolve().parent


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_migrations(conn: sqlite3.Connection, migrations_dir: Path | None = None) -> list[str]:
    """Apply pending SQL migrations in deterministic lexical order.

    Verifies that previously applied migrations have not been altered on disk.
    """
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            migration_id TEXT PRIMARY KEY,
            checksum_sha256 TEXT NOT NULL,
            applied_at TEXT NOT NULL
        ) STRICT;
        """
    )

    directory = migrations_dir or MIGRATIONS_DIR
    sql_files = sorted(p for p in directory.glob("*.sql") if not p.name.startswith("._"))
    applied: list[str] = []

    existing = {
        row[0]: row[1]
        for row in conn.execute("SELECT migration_id, checksum_sha256 FROM schema_migrations").fetchall()
    }

    for sql_file in sql_files:
        migration_id = sql_file.name
        raw_bytes = sql_file.read_bytes()
        checksum = _sha256_bytes(raw_bytes)

        if migration_id in existing:
            if existing[migration_id] != checksum:
                raise RuntimeError(
                    f"Migration integrity mismatch for {migration_id}: "
                    f"recorded={existing[migration_id]} vs disk={checksum}"
                )
            continue

        sql_text = raw_bytes.decode("utf-8")
        conn.executescript(sql_text)
        # executescript resets implicit transaction; re-enforce foreign_keys
        conn.execute("PRAGMA foreign_keys = ON;")
        with conn:
            conn.execute(
                "INSERT INTO schema_migrations (migration_id, checksum_sha256, applied_at) VALUES (?, ?, ?)",
                (migration_id, checksum, datetime.now(timezone.utc).isoformat()),
            )
        applied.append(migration_id)

    return applied
