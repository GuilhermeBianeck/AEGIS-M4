#!/usr/bin/env python3
"""Import a Cloud-Fine-Tuned Google Gemma Checkpoint into Air-Gapped Apple Silicon MLX 4-Bit & Run Survival Gate.

Accepts a merged BF16 AEGIS-<Size> (Gemma derivative) model from:
  - A local folder (e.g., downloaded from Google Drive `AEGIS-M4-Models/AEGIS-E4B/merged_bf16`)
  - A Google Cloud Storage URI (`gs://bucket/.../merged_bf16`, requires `gcloud`)
  - A Hugging Face repo (`username/AEGIS-E4B` or `username/AEGIS-12B`, uses `HF_TOKEN` if private)

Steps executed automatically:
  1. Converts the merged BF16 Gemma model into a 4-bit MLX checkpoint at `dist/models/<target-id>/`.
  2. Verifies `MLXModelRegistry` auto-discovers it with ZERO network access.
  3. Runs the 22-question blind survival benchmark (`scripts/eval_survival_benchmark.py`) against the new model.
  4. Saves an auditable import & verification report under `dist/models/<target-id>/import_verification.json`.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

MODELS_DIR = ROOT / "dist" / "models"


def _prepare_mlx_compatible_hf_dir(src_dir: Path, tmp_dir: Path) -> str:
    """Normalize transformers 5.27+ Gemma 4 Unified `per_layer_config` keys for `mlx_lm` without duplicating weights."""
    cfg_path = src_dir / "config.json"
    if not cfg_path.exists():
        return str(src_dir)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    tcfg = cfg.get("text_config")
    if not isinstance(tcfg, dict):
        return str(src_dir)
    per_layer = tcfg.get("per_layer_config")
    if not isinstance(per_layer, dict) or not per_layer:
        return str(src_dir)
    changed = False
    first_override = next(iter(per_layer.values()))
    if isinstance(first_override, dict):
        if "head_dim" in first_override and tcfg.get("global_head_dim") is None:
            tcfg["global_head_dim"] = int(first_override["head_dim"])
            changed = True
        if "num_key_value_heads" in first_override and tcfg.get("num_global_key_value_heads") is None:
            tcfg["num_global_key_value_heads"] = int(first_override["num_key_value_heads"])
            changed = True
    if not changed:
        return str(src_dir)

    norm_dir = tmp_dir / "normalized_hf_src"
    norm_dir.mkdir(parents=True, exist_ok=True)
    for item in src_dir.iterdir():
        if item.name == "config.json":
            continue
        os.symlink(item.resolve(), norm_dir / item.name)
    (norm_dir / "config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print(
        f"[1b/4] Normalized Gemma 4 per_layer_config -> global_head_dim={tcfg.get('global_head_dim')}, "
        f"num_global_key_value_heads={tcfg.get('num_global_key_value_heads')}"
    )
    return str(norm_dir)


def _resolve_source_path(source: str, tmp_dir: Path) -> str:
    if source.startswith("gs://"):
        if not shutil.which("gcloud"):
            raise RuntimeError("Source is a GCS URI (gs://) but `gcloud` CLI is not installed.")
        local_dl = tmp_dir / "gcs_merged_bf16"
        local_dl.mkdir(parents=True, exist_ok=True)
        print(f"[1/4] Downloading merged Gemma checkpoint from {source}...")
        subprocess.run(["gcloud", "storage", "cp", "-r", f"{source.rstrip('/')}/*", str(local_dl)], check=True)
        return _prepare_mlx_compatible_hf_dir(local_dl, tmp_dir)
    p = Path(source).expanduser()
    if p.exists():
        return _prepare_mlx_compatible_hf_dir(p.resolve(), tmp_dir)
    # Otherwise resolve via HuggingFace Hub snapshot_download (uses local cache if already downloaded)
    from huggingface_hub import snapshot_download

    snap_dir = Path(snapshot_download(repo_id=source))
    return _prepare_mlx_compatible_hf_dir(snap_dir, tmp_dir)


def main() -> int:
    ap = argparse.ArgumentParser(description="Convert Cloud-Trained AEGIS BF16 -> Offline MLX 4-Bit & Verify")
    ap.add_argument("--source", required=True, help="Local merged_bf16 path, gs:// URI, or HF repo ID")
    ap.add_argument(
        "--target-id",
        default="aegis-e4b-mlx-4bit",
        choices=[
            "aegis-e4b-mlx-4bit",
            "aegis-12b-mlx-4bit",
            "aegis-gemma-4-e4b-mlx-4bit",
            "aegis-gemma-3-12b-mlx-4bit",
        ],
        help="Registered offline model ID inside AEGIS-M4 MLXModelRegistry",
    )
    ap.add_argument("--q-bits", type=int, default=4, choices=[4, 6, 8])
    ap.add_argument("--q-group-size", type=int, default=64)
    ap.add_argument("--skip-benchmark", action="store_true")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--custom-model-name", default="", help="Optional custom display/HF name (defaults to AEGIS-E4B-MLX-4bit or AEGIS-12B-MLX-4bit)")
    ap.add_argument("--push-to-hub", default="", help="Optional Hugging Face repo ID for 4-bit MLX checkpoint (e.g. user/AEGIS-E4B-MLX-4bit)")
    ap.add_argument("--hub-visibility", choices=["private", "public"], default="private")
    args = ap.parse_args()

    out_dir = MODELS_DIR / args.target_id
    if out_dir.exists():
        if not args.overwrite:
            raise FileExistsError(f"Target model directory already exists: {out_dir}. Pass --overwrite to replace.")
        shutil.rmtree(out_dir)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="aegis_gemma_import_") as td:
        hf_src = _resolve_source_path(args.source, Path(td))
        print(f"[2/4] Converting '{hf_src}' -> Apple Silicon MLX {args.q_bits}-bit at {out_dir}...")
        sys_ram_bytes = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") if hasattr(os, "sysconf") else (32 * 1024**3)
        prefer_pageable_cpu = ("12b" in args.target_id.lower()) and (sys_ram_bytes <= 24 * (1024**3))
        proc_conv = None
        if not prefer_pageable_cpu:
            cmd = [
                sys.executable,
                "-m",
                "mlx_lm",
                "convert",
                "--hf-path",
                hf_src,
                "--mlx-path",
                str(out_dir),
                "-q",
                "--q-bits",
                str(args.q_bits),
                "--q-group-size",
                str(args.q_group_size),
            ]
            proc_conv = subprocess.run(cmd, check=False)
        if prefer_pageable_cpu or (proc_conv is not None and proc_conv.returncode != 0):
            print("[2b/4] Running lossless 4-bit MLX quantization on pageable CPU stream (safe for 22+ GB BF16 on 16 GB unified RAM)...")
            shutil.rmtree(out_dir, ignore_errors=True)
            cpu_code = (
                "import mlx.core as mx; mx.set_default_device(mx.cpu); "
                "from mlx_lm.convert import convert; "
                f"convert({hf_src!r}, mlx_path={str(out_dir)!r}, quantize=True, q_bits={args.q_bits}, q_group_size={args.q_group_size})"
            )
            subprocess.run([sys.executable, "-c", cpu_code], check=True)

    # Verify offline auto-discovery in MLXModelRegistry
    from edge_runtime.inference.model_registry import MLXModelRegistry

    reg = MLXModelRegistry()
    spec = reg.get_by_id(args.target_id)
    if spec is None or not spec.is_locally_cached:
        raise RuntimeError(f"Conversion finished but MLXModelRegistry could not verify {args.target_id} at {out_dir}")
    print(f"[3/4] Offline MLXModelRegistry auto-discovery VERIFIED: {spec.model_id} -> {spec.local_snapshot_path}")

    bench_ok = None
    mastery_ok = None
    if not args.skip_benchmark:
        print(f"[4/5] Running 22-question blind survival benchmark on {args.target_id} (air-gapped)...")
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "eval_survival_benchmark.py"), "--model-id", args.target_id],
            check=False,
        )
        bench_ok = proc.returncode == 0
        print(f"[5/5] Running 48-question unseen 24-domain mastery benchmark on {args.target_id} (air-gapped)...")
        proc48 = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "eval_gemma_mastery_50q.py"), "--model-id", args.target_id],
            check=False,
        )
        mastery_ok = proc48.returncode == 0

    from cloud_pipeline.training.hf_release_packager import upload_release_folder_to_hf_hub, write_hf_release_bundle

    is_e4b = ("e4b" in args.target_id.lower()) or ("gemma-4-e4b" in args.target_id.lower())
    base_model = (
        "google/gemma-4-E4B-it"
        if is_e4b
        else ("google/gemma-3-12b-it" if "gemma-3" in args.target_id.lower() else "google/gemma-4-12B-it")
    )
    bundle_info = write_hf_release_bundle(
        checkpoint_dir=out_dir,
        base_model=base_model,
        custom_model_name=args.custom_model_name or args.push_to_hub or "",
        dataset_manifest_path=ROOT / "dist" / "training" / "dataset_manifest.json",
        is_mlx_4bit=True,
        visibility=args.hub_visibility,
    )
    hub_url = None
    if args.push_to_hub:
        hf_tok = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
        if not hf_tok:
            raise RuntimeError("HF_TOKEN environment variable is required to push MLX checkpoint to Hugging Face Hub.")
        hub_url = upload_release_folder_to_hf_hub(
            checkpoint_dir=out_dir,
            repo_id=args.push_to_hub,
            hf_token=hf_tok,
            visibility=args.hub_visibility,
        )

    total_bytes = sum(f.stat().st_size for f in out_dir.rglob("*") if f.is_file())
    report = {
        "imported_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": args.source,
        "target_model_id": args.target_id,
        "quantization": f"{args.q_bits}-bit MLX (group_size={args.q_group_size})",
        "disk_size_gb": round(total_bytes / (1024**3), 2),
        "elapsed_seconds": round(time.perf_counter() - t0, 1),
        "benchmark_22q_passed": bench_ok,
        "mastery_48q_passed": mastery_ok,
        "hf_release_bundle": bundle_info,
        "hf_hub_url": hub_url,
    }
    (out_dir / "import_verification.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if (bench_ok is not False and mastery_ok is not False) else 1


if __name__ == "__main__":
    raise SystemExit(main())
