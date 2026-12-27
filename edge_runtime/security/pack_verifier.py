"""Section 5.6, 9.2, 9.3 — Air-Gapped Ed25519 Pack Verifier, Anti-Rollback & Safe Extractor.

CRITICAL: Strictly inside edge_runtime/ — NEVER imports cloud_pipeline/.
"""

from __future__ import annotations

import base64
import hashlib
import json
import shutil
import tarfile
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from edge_runtime.storage.db import AegisStorage
from schemas.evidence.models import KnowledgePackManifest


class PackVerificationError(RuntimeError):
    """Raised when signature, SHA-256 hash, archive path, or anti-rollback check fails."""


@dataclass(frozen=True)
class PackVerificationResult:
    valid: bool
    manifest: KnowledgePackManifest | None
    checked_files: int
    error: str | None = None


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _canonical_manifest_payload(manifest_dict: dict[str, Any]) -> bytes:
    clean = {
        k: v
        for k, v in manifest_dict.items()
        if k not in ("signature_ed25519", "manifest_sha256")
    }
    return json.dumps(clean, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")


def verify_pack_directory(pack_dir: Path, public_key_path: Path) -> PackVerificationResult:
    """Verify Ed25519 signature, canonical manifest hash, and every listed file's SHA-256."""
    manifest_file = pack_dir / "manifest.json"
    if not manifest_file.exists():
        return PackVerificationResult(False, None, 0, f"Missing manifest.json in {pack_dir}")

    try:
        raw = json.loads(manifest_file.read_text(encoding="utf-8"))
        manifest = KnowledgePackManifest.model_validate(raw)
    except Exception as exc:
        return PackVerificationResult(False, None, 0, f"Invalid manifest schema: {exc}")

    # Load Ed25519 public key
    try:
        pub = serialization.load_pem_public_key(public_key_path.read_bytes())
        if not isinstance(pub, Ed25519PublicKey):
            return PackVerificationResult(False, None, 0, "Public key is not Ed25519")
    except Exception as exc:
        return PackVerificationResult(False, None, 0, f"Failed to load public key: {exc}")

    # Verify manifest hash + Ed25519 signature
    payload_bytes = _canonical_manifest_payload(raw)
    computed_manifest_hash = hashlib.sha256(payload_bytes).hexdigest()
    if computed_manifest_hash != manifest.manifest_sha256:
        return PackVerificationResult(
            False,
            manifest,
            0,
            f"Manifest SHA-256 mismatch: expected {manifest.manifest_sha256}, computed {computed_manifest_hash}",
        )

    try:
        sig_bytes = base64.b64decode(manifest.signature_ed25519, validate=True)
        pub.verify(sig_bytes, payload_bytes)
    except (ValueError, InvalidSignature):
        return PackVerificationResult(False, manifest, 0, "INVALID Ed25519 DIGITAL SIGNATURE — pack tampered or untrusted.")

    # Verify every listed file's SHA-256 and block path traversal
    base_resolved = pack_dir.resolve()
    checked = 0
    for rel_name, expected_sha in manifest.files_sha256.items():
        rel_path = Path(rel_name)
        if rel_path.is_absolute() or ".." in rel_path.parts:
            return PackVerificationResult(False, manifest, checked, f"Path traversal blocked in manifest: {rel_name}")
        target = (pack_dir / rel_path).resolve()
        if target == base_resolved or not target.is_relative_to(base_resolved):
            return PackVerificationResult(False, manifest, checked, f"Path escape blocked: {rel_name}")
        if not target.exists() or target.is_symlink():
            return PackVerificationResult(False, manifest, checked, f"Missing or symlinked pack file: {rel_name}")
        actual_sha = _sha256_file(target)
        if actual_sha != expected_sha:
            return PackVerificationResult(
                False,
                manifest,
                checked,
                f"SHA-256 TAMPERING DETECTED for '{rel_name}': expected {expected_sha}, got {actual_sha}",
            )
        checked += 1

    return PackVerificationResult(True, manifest, checked, None)


MAX_PACK_ARCHIVE_MEMBERS = 2500
MAX_PACK_UNCOMPRESSED_BYTES = 512 * 1024 * 1024


def safe_extract_pack_tarball(
    tar_path: Path,
    dest_dir: Path,
    *,
    max_members: int = MAX_PACK_ARCHIVE_MEMBERS,
    max_total_bytes: int = MAX_PACK_UNCOMPRESSED_BYTES,
) -> None:
    """Extract `.tar.gz` while strictly rejecting path traversal, symlinks, special files, and decompression bombs."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_resolved = dest_dir.resolve()
    total_extracted = 0
    with tarfile.open(tar_path, "r:gz") as tf:
        members = tf.getmembers()
        if len(members) > max_members:
            raise PackVerificationError(
                f"Archive member limit exceeded ({len(members)} > {max_members}) — suspected tar bomb rejected."
            )
        for member in members:
            p = Path(member.name)
            if p.is_absolute() or ".." in p.parts:
                raise PackVerificationError(f"Malicious archive path traversal rejected: {member.name}")
            if member.issym() or member.islnk() or member.isdev() or member.isfifo():
                raise PackVerificationError(f"Unsafe archive entry type (symlink/device) rejected: {member.name}")
            target = (dest_dir / p).resolve()
            if not target.is_relative_to(dest_resolved):
                raise PackVerificationError(f"Archive path escape rejected: {member.name}")
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                if member.size < 0 or (total_extracted + member.size) > max_total_bytes:
                    raise PackVerificationError(
                        f"Archive uncompressed size limit exceeded (>{max_total_bytes} bytes) — tar bomb rejected."
                    )
                target.parent.mkdir(parents=True, exist_ok=True)
                src = tf.extractfile(member)
                if src is not None:
                    with target.open("wb") as out_fh:
                        while True:
                            chunk = src.read(65536)
                            if not chunk:
                                break
                            total_extracted += len(chunk)
                            if total_extracted > max_total_bytes:
                                out_fh.close()
                                target.unlink(missing_ok=True)
                                raise PackVerificationError(
                                    f"Archive stream exceeded {max_total_bytes} bytes — decompression bomb rejected."
                                )
                            out_fh.write(chunk)
                    target.chmod(0o644)  # strip executable bits


def install_verified_pack_offline(
    *,
    tar_path: Path,
    public_key_path: Path,
    install_root: Path,
    storage: AegisStorage,
) -> KnowledgePackManifest:
    """Atomic, anti-rollback, Ed25519-verified offline knowledge pack installer (Section 9.3)."""
    with tempfile.TemporaryDirectory(prefix="aegis_pack_stage_") as tmp:
        stage_dir = Path(tmp) / "unpacked"
        safe_extract_pack_tarball(tar_path, stage_dir)

        verification = verify_pack_directory(stage_dir, public_key_path)
        if not verification.valid or verification.manifest is None:
            raise PackVerificationError(verification.error or "Unknown pack verification failure")
        manifest = verification.manifest

        # Check revocation ledger
        revoked = storage.conn.execute(
            "SELECT reason FROM revoked_packs WHERE pack_id = ? AND version = ?",
            (manifest.pack_id, manifest.version),
        ).fetchone()
        if revoked:
            raise PackVerificationError(
                f"REVOKED PACK BLOCKED: {manifest.pack_id}@{manifest.version} was revoked ({revoked['reason']})."
            )

        # Anti-rollback check on monotonic security_epoch
        existing = storage.conn.execute(
            "SELECT version, security_epoch FROM knowledge_packs WHERE pack_id = ? AND status = 'ACTIVE'",
            (manifest.pack_id,),
        ).fetchone()
        if existing and manifest.security_epoch < int(existing["security_epoch"]):
            raise PackVerificationError(
                f"ANTI-ROLLBACK BLOCKED: incoming security_epoch={manifest.security_epoch} < installed "
                f"security_epoch={existing['security_epoch']} ({existing['version']})."
            )

        # Atomic swap into install_root/<pack_id>
        target_dir = install_root / manifest.pack_id
        backup_dir = install_root / f".{manifest.pack_id}.prev"
        install_root.mkdir(parents=True, exist_ok=True)
        if backup_dir.exists():
            shutil.rmtree(backup_dir)
        if target_dir.exists():
            target_dir.rename(backup_dir)
        try:
            shutil.copytree(stage_dir, target_dir)
            with storage.conn:
                storage.conn.execute(
                    """
                    INSERT INTO knowledge_packs (
                        pack_id, domain_group, version, security_epoch, manifest_sha256,
                        signature_ed25519, public_key_id, installed_at, status, manifest_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE', ?)
                    ON CONFLICT(pack_id) DO UPDATE SET
                        domain_group=excluded.domain_group,
                        version=excluded.version,
                        security_epoch=excluded.security_epoch,
                        manifest_sha256=excluded.manifest_sha256,
                        signature_ed25519=excluded.signature_ed25519,
                        public_key_id=excluded.public_key_id,
                        installed_at=excluded.installed_at,
                        status='ACTIVE',
                        manifest_json=excluded.manifest_json
                    """,
                    (
                        manifest.pack_id,
                        manifest.domain_group,
                        manifest.version,
                        manifest.security_epoch,
                        manifest.manifest_sha256,
                        manifest.signature_ed25519,
                        manifest.public_key_id,
                        datetime.now(timezone.utc).isoformat(),
                        manifest.model_dump_json(),
                    ),
                )
        except Exception:
            # Atomic rollback on any installation failure
            if target_dir.exists():
                shutil.rmtree(target_dir)
            if backup_dir.exists():
                backup_dir.rename(target_dir)
            raise
        if backup_dir.exists():
            shutil.rmtree(backup_dir)
        return manifest


def revoke_pack_version(storage: AegisStorage, pack_id: str, version: str, reason: str) -> None:
    with storage.conn:
        storage.conn.execute(
            "INSERT OR REPLACE INTO revoked_packs (pack_id, version, reason, revoked_at) VALUES (?, ?, ?, ?)",
            (pack_id, version, reason, datetime.now(timezone.utc).isoformat()),
        )
