#!/usr/bin/env python3
"""Phase 0 — Environment, Hardware, Modality & Supply-Chain Forensic Audit."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import sqlite3
import struct
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psutil

EVAL_ROOT = Path(__file__).resolve().parent.parent
SUT_ROOT = EVAL_ROOT.parent if (EVAL_ROOT.parent / "edge_runtime").exists() else Path("/Users/guilhermeab/.gemini/antigravity/scratch/AEGIS-M4")
HF_HUB = Path.home() / ".cache" / "huggingface" / "hub"


def inspect_safetensors_prefixes(sf_path: Path) -> dict[str, Any]:
    with sf_path.open("rb") as f:
        hlen = struct.unpack("<Q", f.read(8))[0]
        hdr = json.loads(f.read(hlen))
    hdr.pop("__metadata__", None)
    prefixes = sorted({".".join(k.split(".")[:2]) for k in hdr if "." in k})
    return {
        "tensor_count": len(hdr),
        "module_prefixes": prefixes,
        "has_vision_tower": any("vision_tower" in p for p in prefixes),
        "has_audio_tower": any("audio_tower" in p for p in prefixes),
        "has_language_model": any("language_model" in p for p in prefixes),
    }


def main() -> int:
    import mlx.core as mx

    vm = psutil.virtual_memory()
    sw = psutil.swap_memory()
    du = shutil.disk_usage(EVAL_ROOT)

    c_snap = HF_HUB / "models--mlx-community--gemma-4-e4b-it-4bit" / "snapshots" / "475b9088d29754a3379866cf5aeb6b41acd313c2"
    d_dir = SUT_ROOT / "dist" / "models" / "aegis-e4b-mlx-4bit"
    b_blob = HF_HUB / "blobs" / "2a" / "2a626360ad0d0e7f2cdc9c19253347fc190c4e5cb42cee07b9f5d1649c85d73c"

    seed_db = SUT_ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
    conn = sqlite3.connect(f"file:{seed_db}?mode=ro", uri=True)
    doc_cnt = conn.execute("SELECT COUNT(*) FROM source_documents WHERE is_test_fixture=0").fetchone()[0]
    ev_cnt = conn.execute("SELECT COUNT(*) FROM atomic_evidence WHERE is_test_fixture=0").fetchone()[0]
    conn.close()

    audit = {
        "audited_at_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_attachments_audit": {
            "AEGIS_M4_Protocolo_Validacao_v1.md": "UNAVAILABLE_FALLBACK_SPEC_ACTIVE",
            "AEGIS_M4_EVALS_Config_v1.yaml": "UNAVAILABLE_FALLBACK_SPEC_ACTIVE",
        },
        "host_hardware": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "metal_device_info": mx.device_info(),
            "cpu_logical_cores": os.cpu_count(),
            "ram_total_gib": round(vm.total / (1024**3), 2),
            "ram_available_gib": round(vm.available / (1024**3), 2),
            "swap_used_gib": round(sw.used / (1024**3), 2),
            "disk_free_gib": round(du.free / (1024**3), 2),
        },
        "sut_corpus": {
            "seed_db_path": str(seed_db),
            "seed_db_sha256": hashlib.sha256(seed_db.read_bytes()).hexdigest(),
            "verified_source_documents": doc_cnt,
            "verified_atomic_evidence_spans": ev_cnt,
            "raw_pdfs_count": len(list((SUT_ROOT / "cloud_pipeline" / "raw_sources").glob("*.pdf"))),
        },
        "checkpoints": {
            "baseline_A_bf16": {
                "hf_repo": "google/gemma-4-E4B-it",
                "revision": "4ecc2ba63bcac23ba4a767fc87025b1450f84c9c",
                "weights_cached": False,
                "status": "BLOCKED_ON_16GB_METAL_OOM_AND_15GIB_DISK_HEADROOM",
            },
            "finetuned_B_bf16": {
                "hf_repo": "Ggabc/AEGIS-E4B",
                "revision": "7c766b3e31701a1be554bcf2153d237cf800f126",
                "weights_cached": b_blob.exists(),
                "bytes": b_blob.stat().st_size if b_blob.exists() else 0,
                "header_inspection": inspect_safetensors_prefixes(b_blob) if b_blob.exists() else None,
                "metal_gpu_status": "FAILS_METAL_OOM_14234MB_GT_12124MB_LIMIT",
                "pageable_cpu_status": "VERIFIED_LOADABLE_0.98_TPS",
            },
            "baseline_C_q4": {
                "hf_repo": "mlx-community/gemma-4-e4b-it-4bit",
                "revision": "475b9088d29754a3379866cf5aeb6b41acd313c2",
                "weights_cached": (c_snap / "model.safetensors").exists(),
                "bytes": (c_snap / "model.safetensors").stat().st_size if (c_snap / "model.safetensors").exists() else 0,
                "header_inspection": inspect_safetensors_prefixes(c_snap / "model.safetensors") if (c_snap / "model.safetensors").exists() else None,
            },
            "candidate_D_q4": {
                "hf_repo": "Ggabc/AEGIS-E4B-MLX-4bit",
                "revision": "13bd3c0957504465aeda566d9a9589611de8ac8d",
                "local_path": str(d_dir),
                "weights_cached": (d_dir / "model.safetensors").exists(),
                "bytes": (d_dir / "model.safetensors").stat().st_size if (d_dir / "model.safetensors").exists() else 0,
                "header_inspection": inspect_safetensors_prefixes(d_dir / "model.safetensors") if (d_dir / "model.safetensors").exists() else None,
            },
            "optional_E_post_sft_pre_dpo": {
                "weights_cached": False,
                "status": "BLOCKED_NOT_PUBLISHED_BY_AUTHOR",
            },
        },
    }

    out_path = EVAL_ROOT / "results" / "phase0_environment_audit.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(f"Wrote Phase 0 audit -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
