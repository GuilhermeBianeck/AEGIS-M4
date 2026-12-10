#!/usr/bin/env python3
"""Verify Ed25519 digital signatures and SHA-256 manifests for all built knowledge packs."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from edge_runtime.security.pack_verifier import verify_pack_directory

PUB_KEY = ROOT / "security" / "aegis_pack_verify_pub.pem"


def main() -> int:
    if not PUB_KEY.exists():
        print(f"[INTEGRITY FAIL] Missing Ed25519 verification public key: {PUB_KEY}", file=sys.stderr)
        return 1

    pack_dirs: list[Path] = []
    seed_dir = ROOT / "dist" / "seed_pack"
    if (seed_dir / "manifest.json").exists():
        pack_dirs.append(seed_dir)
    kp_root = ROOT / "dist" / "knowledge_packs"
    if kp_root.exists():
        for sub in sorted(kp_root.iterdir()):
            if sub.is_dir() and (sub / "manifest.json").exists():
                pack_dirs.append(sub)

    if not pack_dirs:
        print("[INTEGRITY FAIL] No signed knowledge packs found in dist/", file=sys.stderr)
        return 1

    all_ok = True
    for pdir in pack_dirs:
        res = verify_pack_directory(pdir, PUB_KEY)
        if res.valid and res.manifest:
            print(
                f"[INTEGRITY OK] {res.manifest.pack_id}@{res.manifest.version} "
                f"(epoch={res.manifest.security_epoch}, files={res.checked_files}, Ed25519+SHA256 verified)"
            )
        else:
            print(f"[INTEGRITY FAIL] {pdir}: {res.error}", file=sys.stderr)
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
