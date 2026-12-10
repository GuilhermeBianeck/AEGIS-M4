#!/usr/bin/env python3
"""Local Apple Silicon MLX 4-Bit QLoRA Fine-Tuning Runner for AEGIS-M4.

Trains a compact behavioral LoRA adapter (`adapters.safetensors`) directly on 16 GB Apple Silicon
with zero cloud GPU cost, saving into `dist/lora_adapters/<model_id>/` where `MLXLocalEngine`
automatically loads it completely offline.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from edge_runtime.inference.memory_profiler import capture_memory_snapshot
from edge_runtime.inference.model_registry import MLXModelRegistry


def main() -> int:
    ap = argparse.ArgumentParser(description="Train AEGIS-M4 local MLX 4-bit QLoRA behavioral adapter")
    ap.add_argument("--model-id", default="lfm2.5-1.2b-mlx-4bit", help="Model ID from MLXModelRegistry")
    ap.add_argument("--data-dir", default=str(ROOT / "dist" / "training"))
    ap.add_argument("--iters", type=int, default=80)
    ap.add_argument("--batch-size", type=int, default=2)
    ap.add_argument("--num-layers", type=int, default=8)
    ap.add_argument("--learning-rate", type=float, default=1e-4)
    ap.add_argument("--max-seq-length", type=int, default=1024)
    args = ap.parse_args()

    registry = MLXModelRegistry()
    spec = registry.get_by_id(args.model_id)
    if spec is None or not spec.is_locally_cached or spec.local_snapshot_path is None:
        print(f"[QLORA FAIL] Model '{args.model_id}' is not locally cached.", file=sys.stderr)
        return 1

    data_dir = Path(args.data_dir)
    if not (data_dir / "train.jsonl").exists():
        print(f"[QLORA FAIL] Missing training data at {data_dir}/train.jsonl. Run generate_distillation_dataset.py first.", file=sys.stderr)
        return 1

    adapter_dir = ROOT / "dist" / "lora_adapters" / spec.model_id
    adapter_dir.mkdir(parents=True, exist_ok=True)

    mem_before = capture_memory_snapshot()
    t0 = time.perf_counter()

    cmd = [
        sys.executable,
        "-m",
        "mlx_lm",
        "lora",
        "--model",
        str(spec.local_snapshot_path),
        "--train",
        "--data",
        str(data_dir),
        "--adapter-path",
        str(adapter_dir),
        "--iters",
        str(args.iters),
        "--batch-size",
        str(args.batch_size),
        "--num-layers",
        str(args.num_layers),
        "--learning-rate",
        str(args.learning_rate),
        "--max-seq-length",
        str(args.max_seq_length),
        "--steps-per-report",
        "20",
        "--steps-per-eval",
        "40",
        "--val-batches",
        "6",
        "--grad-checkpoint",
    ]
    print(f"[QLORA START] Training {spec.model_id} ({spec.quantization}) for {args.iters} iters -> {adapter_dir}")
    env = {"HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "PYTHONPATH": str(ROOT), "PATH": "/usr/bin:/bin"}
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env, check=False)
    elapsed_s = round(time.perf_counter() - t0, 2)
    mem_after = capture_memory_snapshot()

    print(proc.stdout)
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    report = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "model_id": spec.model_id,
        "base_snapshot": str(spec.local_snapshot_path),
        "adapter_dir": str(adapter_dir),
        "iters": args.iters,
        "batch_size": args.batch_size,
        "num_layers": args.num_layers,
        "learning_rate": args.learning_rate,
        "max_seq_length": args.max_seq_length,
        "elapsed_seconds": elapsed_s,
        "swap_delta_mb": round(mem_after.swap_used_mb - mem_before.swap_used_mb, 2),
        "adapter_file_bytes": (adapter_dir / "adapters.safetensors").stat().st_size if (adapter_dir / "adapters.safetensors").exists() else 0,
        "training_log_tail": proc.stdout.splitlines()[-15:],
    }
    (adapter_dir / "training_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[QLORA OK] Saved adapter ({report['adapter_file_bytes']:,} bytes) in {elapsed_s}s | swap_delta={report['swap_delta_mb']} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
