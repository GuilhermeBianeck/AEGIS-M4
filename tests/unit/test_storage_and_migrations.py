"""Phase 1 unit tests: SQLite STRICT schema, foreign keys, migrations, FTS5, and AES-GCM vault."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest
from cryptography.exceptions import InvalidTag

from edge_runtime.storage.db import AegisStorage
from schemas.evidence.models import (
    AtomicEvidenceRecord,
    AtomicRecordType,
    AuthorityTier,
    SourceDocument,
    UncertaintyClass,
    VerificationStatus,
)
from schemas.migrations.runner import run_migrations
from schemas.survival.models import SurvivalContext

pytestmark = pytest.mark.phase1


def test_sqlite_foreign_keys_block_orphan_evidence(tmp_path: Path) -> None:
    db_file = tmp_path / "aegis.db"
    with AegisStorage(db_file) as storage:
        orphan = AtomicEvidenceRecord(
            record_id="REC-ORPHAN-1",
            record_type=AtomicRecordType.EMERGENCY_ACTION,
            doc_id="NONEXISTENT-DOC-999",
            domain_id="D01",
            section_or_page="p. 1",
            title="Orphan Record",
            body_text="Must fail foreign key constraint.",
            verification_status=VerificationStatus.VERIFIED,
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
        )
        with pytest.raises(sqlite3.IntegrityError):
            storage.upsert_atomic_record(orphan)


def test_sqlite_strict_table_rejects_wrong_types(seeded_storage: AegisStorage) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        seeded_storage.conn.execute(
            "INSERT INTO inventory_items (item_id, category, name, quantity, unit, location, expiration_date, daily_consumption_rate, notes, updated_at) "
            "VALUES ('bad-1', 'water', 'Water', 'not_a_number', 'L', 'pantry', NULL, NULL, '', '2026-01-01')"
        )


def test_migration_checksum_detects_tampering(tmp_path: Path) -> None:
    mig_dir = tmp_path / "migs"
    mig_dir.mkdir()
    mig_file = mig_dir / "001_test.sql"
    mig_file.write_text("CREATE TABLE demo (id INTEGER PRIMARY KEY) STRICT;", encoding="utf-8")

    conn = sqlite3.connect(":memory:")
    applied = run_migrations(conn, migrations_dir=mig_dir)
    assert applied == ["001_test.sql"]

    # Idempotent second run
    assert run_migrations(conn, migrations_dir=mig_dir) == []

    # Tamper migration file -> must fail integrity check
    mig_file.write_text("CREATE TABLE demo (id INTEGER PRIMARY KEY, evil TEXT) STRICT;", encoding="utf-8")
    with pytest.raises(RuntimeError, match="Migration integrity mismatch"):
        run_migrations(conn, migrations_dir=mig_dir)


def test_seed_registry_exact_lookup_fts_and_fixture_isolation(seeded_storage: AegisStorage) -> None:
    # Exact identifier lookup
    hits = seeded_storage.find_by_exact_identifier("PMR446")
    assert len(hits) == 1
    assert hits[0].doc_id == "ANACOM-PT-RADIO-2024"

    # FTS5 lookup
    fts_hits = seeded_storage.search_fts("chlorine residual turbidity")
    assert any(rec.record_id == "REC-D02-WHO-CHLORINE" for rec, _ in fts_hits)

    # Rebuild FTS index
    rebuilt = seeded_storage.rebuild_fts_index()
    assert rebuilt >= 10

    # Test fixture MUST NOT leak into production search (Law 6)
    fixture_doc = SourceDocument(
        doc_id="FIXTURE-DOC-001",
        title="Explicit Test Fixture",
        publisher="Test Suite",
        source_url="https://example.invalid/fixture",
        published_at="2026",
        revision="test",
        language="en",
        jurisdiction="INTL",
        license="Test",
        sha256="a" * 64,
        authority_tier=AuthorityTier.SECONDARY_MATERIAL,
        verification_status=VerificationStatus.VERIFIED,
        hazard_domain="D01",
        is_test_fixture=True,
    )
    seeded_storage.upsert_source_document(fixture_doc)
    fixture_rec = AtomicEvidenceRecord(
        record_id="REC-FIXTURE-001",
        record_type=AtomicRecordType.EMERGENCY_ACTION,
        doc_id="FIXTURE-DOC-001",
        domain_id="D01",
        section_or_page="p. 1",
        identifier_keys=["XYZZY999"],
        title="Fixture Secret Token XYZZY999",
        body_text="Fixture body XYZZY999 must not appear in production queries.",
        verification_status=VerificationStatus.VERIFIED,
        uncertainty_class=UncertaintyClass.UNVERIFIED_HYPOTHESIS,
        is_test_fixture=True,
    )
    seeded_storage.upsert_atomic_record(fixture_rec)
    assert seeded_storage.find_by_exact_identifier("XYZZY999") == []
    assert seeded_storage.search_fts("XYZZY999") == []


def test_encrypted_survival_context_vault(seeded_storage: AegisStorage) -> None:
    ctx = SurvivalContext(
        context_id="household_main",
        geographic_region="Lisboa, Portugal",
        num_people=4,
        critical_medication_dependencies=["Insulin glargine (2-8°C)"],
        available_tools=["CAT III multimeter", "PMR446 radio"],
        confirmed_by_user=True,
    )
    seeded_storage.save_encrypted_context(ctx, passphrase="strong-offline-passphrase")

    # Verify raw database ciphertext does not expose sensitive medication string
    raw_row = seeded_storage.conn.execute(
        "SELECT ciphertext_hex FROM survival_context_vault WHERE context_id = 'household_main'"
    ).fetchone()
    assert "Insulin" not in raw_row["ciphertext_hex"]

    # Wrong passphrase fails authentication tag
    with pytest.raises(InvalidTag):
        seeded_storage.load_encrypted_context("household_main", passphrase="wrong-passphrase")

    # Correct passphrase restores full model
    loaded = seeded_storage.load_encrypted_context("household_main", passphrase="strong-offline-passphrase")
    assert loaded is not None
    assert loaded.num_people == 4
    assert loaded.critical_medication_dependencies == ["Insulin glargine (2-8°C)"]

    # Deletable per Section 4.1
    assert seeded_storage.delete_encrypted_context("household_main") is True
    assert seeded_storage.load_encrypted_context("household_main", passphrase="strong-offline-passphrase") is None
