"""Section 5.6 — Ed25519 Cryptographic Knowledge-Pack Signer & Tarball Bundler."""

from __future__ import annotations

import base64
import hashlib
import json
import tarfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from cloud_pipeline.provenance.tracker import sha256_file
from schemas.evidence.models import KnowledgePackManifest


def generate_ed25519_keypair(private_key_path: Path, public_key_path: Path) -> None:
    """Generate a new Ed25519 signing keypair (keep private key OUTSIDE git)."""
    private_key_path.parent.mkdir(parents=True, exist_ok=True)
    public_key_path.parent.mkdir(parents=True, exist_ok=True)
    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()

    private_key_path.write_bytes(
        priv.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
    private_key_path.chmod(0o600)
    public_key_path.write_bytes(
        pub.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )


def canonical_manifest_payload(manifest_dict: dict[str, Any]) -> bytes:
    """Deterministic JSON bytes signed by Ed25519 (excludes signature_ed25519 and manifest_sha256)."""
    clean = {
        k: v
        for k, v in manifest_dict.items()
        if k not in ("signature_ed25519", "manifest_sha256")
    }
    return json.dumps(clean, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")


def build_signed_knowledge_pack(
    *,
    pack_id: str,
    domain_group: str,
    version: str,
    security_epoch: int,
    schema_version: str,
    payload_files: dict[str, Path],
    private_key_path: Path,
    public_key_id: str,
    output_dir: Path,
    source_manifest: list[str],
    license_manifest: dict[str, str],
    validation_report: dict[str, Any],
    known_limitations: list[str],
    dependencies: list[str] | None = None,
) -> tuple[KnowledgePackManifest, Path]:
    """Assemble and cryptographically sign a Knowledge Pack directory + safe `.tar.gz` bundle."""
    output_dir.mkdir(parents=True, exist_ok=True)
    priv = serialization.load_pem_private_key(private_key_path.read_bytes(), password=None)
    if not isinstance(priv, Ed25519PrivateKey):
        raise TypeError("Signing key must be an Ed25519 private key")

    files_sha256: dict[str, str] = {}
    staged_paths: dict[str, Path] = {}

    for rel_name, src_path in sorted(payload_files.items()):
        if ".." in Path(rel_name).parts or Path(rel_name).is_absolute():
            raise ValueError(f"Unsafe relative path in pack: {rel_name}")
        dest = output_dir / rel_name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src_path.resolve() != dest.resolve():
            dest.write_bytes(src_path.read_bytes())
        files_sha256[rel_name] = sha256_file(dest)
        staged_paths[rel_name] = dest

    base_dict: dict[str, Any] = {
        "pack_id": pack_id,
        "domain_group": domain_group,
        "version": version,
        "security_epoch": security_epoch,
        "schema_version": schema_version,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files_sha256": files_sha256,
        "public_key_id": public_key_id,
        "source_manifest": source_manifest,
        "license_manifest": license_manifest,
        "dependencies": dependencies or [],
        "validation_report": validation_report,
        "known_limitations": known_limitations,
    }
    # Normalize through Pydantic first so signed bytes match the exact serialized manifest.json
    draft = KnowledgePackManifest(
        **base_dict,
        manifest_sha256="0" * 64,
        signature_ed25519="0" * 64,
    )
    normalized_dict = json.loads(draft.model_dump_json())
    payload_bytes = canonical_manifest_payload(normalized_dict)
    manifest_sha256 = hashlib.sha256(payload_bytes).hexdigest()
    sig_bytes = priv.sign(payload_bytes)
    sig_b64 = base64.b64encode(sig_bytes).decode("ascii")

    manifest = draft.model_copy(
        update={
            "manifest_sha256": manifest_sha256,
            "signature_ed25519": sig_b64,
        }
    )

    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")

    # Package as atomic tar.gz containing manifest + payload files
    tar_path = output_dir / f"{pack_id}-{version}.tar.gz"
    with tarfile.open(tar_path, "w:gz") as tf:
        tf.add(manifest_path, arcname="manifest.json")
        for rel_name, staged in sorted(staged_paths.items()):
            tf.add(staged, arcname=rel_name)

    return manifest, tar_path
