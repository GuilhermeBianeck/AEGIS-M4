"""Phase 6 Field Acceptance: Encrypted Backups, Corruption Recovery, Offline Updates & Printable Bundle."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from cryptography.exceptions import InvalidTag

from cloud_pipeline.packaging.signer import build_signed_knowledge_pack, generate_ed25519_keypair
from edge_runtime.emergency_fallback.engine import EmergencyFallbackEngine
from edge_runtime.inventory.manager import InventoryManager
from edge_runtime.retrieval.hybrid import HybridRetriever
from edge_runtime.security.backup_recovery import (
    check_storage_health,
    export_encrypted_user_backup,
    import_encrypted_user_backup,
    recover_search_indices,
)
from edge_runtime.security.pack_verifier import PackVerificationError, install_verified_pack_offline
from edge_runtime.storage.db import AegisStorage
from schemas.survival.models import InventoryItem, SurvivalContext

pytestmark = pytest.mark.phase6

ROOT = Path(__file__).resolve().parent.parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
FALLBACK_DIR = ROOT / "dist" / "emergency_fallback_bundle"


def test_encrypted_user_backup_roundtrip_and_wrong_passphrase_rejected(tmp_path: Path) -> None:
    src_db = tmp_path / "src.db"
    shutil.copy2(SEED_DB, src_db)
    backup_file = tmp_path / "aegis_user_backup.enc.json"

    with AegisStorage(src_db) as st:
        inv = InventoryManager(st)
        inv.upsert_item(InventoryItem(item_id="BK-W1", category="water", name="Potable Water", quantity=80, unit="L"))
        st.save_encrypted_context(
            SurvivalContext(context_id="family", geographic_region="Porto, PT", num_people=3, confirmed_by_user=True),
            passphrase="context-secret-pass",
        )
        export_encrypted_user_backup(st, backup_file, passphrase="backup-master-passphrase")

    # Confirm plaintext secrets do not leak into backup envelope
    raw_txt = backup_file.read_text(encoding="utf-8")
    assert "Potable Water" not in raw_txt
    assert "AES-256-GCM" in raw_txt

    # Restore onto fresh database
    dst_db = tmp_path / "dst.db"
    with AegisStorage(dst_db) as dst:
        with pytest.raises(InvalidTag):
            import_encrypted_user_backup(dst, backup_file, passphrase="wrong-backup-passphrase")

        stats = import_encrypted_user_backup(dst, backup_file, passphrase="backup-master-passphrase")
        assert stats["inventory_restored"] == 1
        assert stats["contexts_restored"] == 1
        assert len(InventoryManager(dst).list_items()) == 1
        ctx = dst.load_encrypted_context("family", passphrase="context-secret-pass")
        assert ctx is not None and ctx.num_people == 3


def test_database_index_corruption_recovery_and_corrupt_db_emergency_fallback(tmp_path: Path) -> None:
    """Section 9.4: Rebuild dropped/corrupted FTS5 + vector indices; Emergency Mode survives corrupt DB."""
    db_copy = tmp_path / "damaged_indices.db"
    shutil.copy2(SEED_DB, db_copy)

    with AegisStorage(db_copy) as st:
        # Simulate severe index corruption: drop FTS5 table + corrupt all vector blobs
        with st.conn:
            st.conn.execute("DROP TABLE evidence_fts")
            st.conn.execute("UPDATE evidence_embeddings SET vector_blob = X'0001'")

        rec_stats = recover_search_indices(st)
        assert rec_stats["sqlite_integrity_ok"] is True
        assert rec_stats["fts5_records_rebuilt"] >= 50
        assert rec_stats["vector_records_rebuilt"] >= 50

        # Confirm hybrid retrieval works cleanly with zero degradation after recovery
        hyb = HybridRetriever(st).search("Portugal ANACOM PMR446 radio limits", top_k=5)
        assert hyb.vector_index_degraded is False
        assert any(h.citation.doc_id == "ANACOM-PT-RADIO-2024" for h in hyb.hits)

    # Corrupt raw file -> health check reports failure, YET zero-LLM Emergency Mode still operates!
    corrupt_file = tmp_path / "totally_corrupt.db"
    corrupt_file.write_bytes(b"NOT_A_VALID_SQLITE_DATABASE_HEADER_BYTES" * 10)
    health = check_storage_health(corrupt_file)
    assert health["integrity_ok"] is False

    emg = EmergencyFallbackEngine(db_path=corrupt_file)
    assert len(emg.list_guides("en")) >= 6
    assert len(emg.list_guides("pt")) >= 6
    assert emg.read_basic_inventory() == []  # Graceful empty fallback, no crash!


def test_offline_removable_media_signed_update_lifecycle(tmp_path: Path) -> None:
    priv, pub = tmp_path / "priv.pem", tmp_path / "pub.pem"
    generate_ed25519_keypair(priv, pub)

    usb_media = tmp_path / "usb_drive"
    f1 = tmp_path / "v1.db"
    f1.write_text("epoch1", encoding="utf-8")
    _, tar_v1 = build_signed_knowledge_pack(
        pack_id="aegis-field-update", domain_group="Updates", version="1.0.0", security_epoch=1,
        schema_version="001", payload_files={"v1.db": f1}, private_key_path=priv,
        public_key_id="usb-key-1", output_dir=usb_media / "v1", source_manifest=[],
        license_manifest={}, validation_report={}, known_limitations=[],
    )
    f2 = tmp_path / "v2.db"
    f2.write_text("epoch2", encoding="utf-8")
    _, tar_v2 = build_signed_knowledge_pack(
        pack_id="aegis-field-update", domain_group="Updates", version="2.0.0", security_epoch=2,
        schema_version="001", payload_files={"v2.db": f2}, private_key_path=priv,
        public_key_id="usb-key-1", output_dir=usb_media / "v2", source_manifest=[],
        license_manifest={}, validation_report={}, known_limitations=[],
    )

    install_root = tmp_path / "installed_packs"
    with AegisStorage(tmp_path / "sys.db") as st:
        m1 = install_verified_pack_offline(tar_path=tar_v1, public_key_path=pub, install_root=install_root, storage=st)
        assert m1.version == "1.0.0"
        m2 = install_verified_pack_offline(tar_path=tar_v2, public_key_path=pub, install_root=install_root, storage=st)
        assert m2.version == "2.0.0"
        # Rollback from epoch 2 -> epoch 1 blocked
        with pytest.raises(PackVerificationError, match="ANTI-ROLLBACK"):
            install_verified_pack_offline(tar_path=tar_v1, public_key_path=pub, install_root=install_root, storage=st)


def test_printable_emergency_fallback_bundle_artifacts_exist() -> None:
    assert (FALLBACK_DIR / "emergency_reference.json").exists()
    assert (FALLBACK_DIR / "AEGIS_Emergency_Quick_Reference.html").exists()
    pdf = FALLBACK_DIR / "AEGIS_Emergency_Quick_Reference.pdf"
    assert pdf.exists() and pdf.read_bytes().startswith(b"%PDF-")
