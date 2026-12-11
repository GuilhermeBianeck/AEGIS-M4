#!/usr/bin/env python3
"""Submit an autonomous Vertex AI Custom Training Job on Google Cloud (A100 / L4) for AEGIS-M4 Gemma Fine-Tuning.

Prerequisites (run once on your Mac to grant CLI access to your Google Cloud credits):
  1. Claim monthly Google AI Ultra Developer / Cloud credits at https://aistudio.google.com/apikey
  2. Install gcloud CLI:  brew install --cask google-cloud-sdk
  3. Authenticate:        gcloud auth login && gcloud auth application-default login
  4. Set project & APIs:  gcloud config set project YOUR_PROJECT_ID && gcloud services enable aiplatform.googleapis.com storage.googleapis.com
  5. Export HF token:     export HF_TOKEN="hf_..." (after accepting Gemma license on Hugging Face)
  6. Submit job:          .venv/bin/python cloud_pipeline/training/submit_vertex_ai_job.py --project YOUR_PROJECT_ID --bucket gs://YOUR_BUCKET --base-model google/gemma-4-E4B-it
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
TRAIN_DIR = ROOT / "dist" / "training"
TRAIN_SCRIPT = ROOT / "cloud_pipeline" / "training" / "train_gemma_cloud_sft_dpo.py"
AUDIT_SCRIPT = ROOT / "scripts" / "audit_training_dataset.py"

GPU_PRESETS: dict[str, dict[str, str | int]] = {
    "a100-80gb": {
        "machine_type": "a2-ultragpu-1g",
        "accelerator_type": "NVIDIA_A100_80GB",
        "accelerator_count": 1,
    },
    "a100-40gb": {
        "machine_type": "a2-highgpu-1g",
        "accelerator_type": "NVIDIA_TESLA_A100",
        "accelerator_count": 1,
    },
    "l4-24gb": {
        "machine_type": "g2-standard-8",
        "accelerator_type": "NVIDIA_L4",
        "accelerator_count": 1,
    },
}


def main() -> int:
    ap = argparse.ArgumentParser(description="Launch AEGIS-M4 Gemma SFT+DPO training on Google Cloud Vertex AI")
    ap.add_argument("--project", required=True, help="Google Cloud Project ID")
    ap.add_argument("--region", default="us-central1", help="Vertex AI region (e.g., us-central1, europe-west4)")
    ap.add_argument("--bucket", required=True, help="GCS bucket URI, e.g. gs://aegis-m4-training-bucket")
    ap.add_argument("--base-model", default="google/gemma-4-E4B-it", choices=["google/gemma-4-E4B-it", "google/gemma-3-12b-it"])
    ap.add_argument("--gpu", default="a100-80gb", choices=list(GPU_PRESETS.keys()))
    ap.add_argument("--preset", default="production_5k", choices=["offline_seed", "lima_2k", "production_5k", "max_8k"], help="Informational dataset scale preset (auto-sets safe default epochs if not overridden)")
    ap.add_argument("--sft-epochs", type=int, default=None, help="Override SFT epochs (auto: 2 for >=2K dataset, 3 otherwise)")
    ap.add_argument("--dpo-epochs", type=int, default=None, help="Override DPO epochs (auto: 1 for >=1K DPO pairs, 2 otherwise)")
    ap.add_argument("--lora-rank", type=int, default=32)
    ap.add_argument("--max-seq-length", type=int, default=4096)
    ap.add_argument("--dry-run", action="store_true", help="Audit dataset & print exact Vertex AI commands without submitting")
    args = ap.parse_args()

    # 1. Enforce mandatory v5.0 Dataset Quality, Dedup & Decontamination Gate BEFORE spending a single cloud credit!
    print("[1/3] Running mandatory v5.0 Dataset Quality, Dedup & 24-Domain Coverage Audit...")
    audit = subprocess.run([sys.executable, str(AUDIT_SCRIPT)], check=False)
    if audit.returncode != 0:
        print("[BLOCKED] Dataset audit FAILED — refusing to spend cloud GPU credits on unverified data.")
        return 1

    # Auto-scale epochs cleanly based on audited dataset size (prevents overfitting at 5K–8K scale)
    sft_epochs = args.sft_epochs
    dpo_epochs = args.dpo_epochs
    manifest_path = TRAIN_DIR / "dataset_manifest.json"
    if manifest_path.exists():
        import json as _json
        m = _json.loads(manifest_path.read_text(encoding="utf-8"))
        if sft_epochs is None:
            sft_epochs = 2 if int(m.get("sft", {}).get("total", 0)) >= 2000 else 3
        if dpo_epochs is None:
            dpo_epochs = 1 if int(m.get("dpo", {}).get("total", 0)) >= 1000 else 2
    else:
        sft_epochs = sft_epochs or (2 if args.preset in ("production_5k", "max_8k") else 3)
        dpo_epochs = dpo_epochs or (1 if args.preset in ("production_5k", "max_8k") else 2)

    preset = GPU_PRESETS[args.gpu]
    bucket = args.bucket.rstrip("/")
    gcs_data = f"{bucket}/aegis_m4/data"
    gcs_script = f"{bucket}/aegis_m4/code/train_gemma_cloud_sft_dpo.py"
    gcs_out = f"{bucket}/aegis_m4/output/{args.base_model.split('/')[-1]}"
    hf_token = os.environ.get("HF_TOKEN", "")

    upload_cmd = [
        "gcloud",
        "storage",
        "cp",
        str(TRAIN_DIR / "train.jsonl"),
        str(TRAIN_DIR / "valid.jsonl"),
        str(TRAIN_DIR / "test.jsonl"),
        str(TRAIN_DIR / "dpo_train.jsonl"),
        str(TRAIN_DIR / "dpo_valid.jsonl"),
        f"{gcs_data}/",
    ]
    upload_script_cmd = ["gcloud", "storage", "cp", str(TRAIN_SCRIPT), gcs_script]

    job_display = f"aegis-m4-{args.base_model.split('/')[-1].lower()}-sft-dpo"
    worker_spec = (
        f"machine-type={preset['machine_type']},"
        f"accelerator-type={preset['accelerator_type']},"
        f"accelerator-count={preset['accelerator_count']},"
        "container-image-uri=us-docker.pkg.dev/vertex-ai/training/pytorch-gpu.2-4.py310:latest"
    )
    remote_bash = (
        "pip install -q --upgrade 'transformers>=4.51.0' 'peft>=0.15.0' 'trl>=0.16.0' datasets accelerate bitsandbytes sentencepiece && "
        f"gsutil -m cp -r {gcs_data} /tmp/data && "
        f"gsutil cp {gcs_script} /tmp/train_gemma_cloud_sft_dpo.py && "
        f"python3 /tmp/train_gemma_cloud_sft_dpo.py "
        f"--base-model {args.base_model} "
        f"--data-dir /tmp/data "
        f"--output-dir /tmp/output "
        f"--lora-rank {args.lora_rank} "
        f"--sft-epochs {sft_epochs} "
        f"--dpo-epochs {dpo_epochs} "
        f"--max-seq-length {args.max_seq_length} "
        f"--run-smoke-test && "
        f"gsutil -m cp -r /tmp/output/* {gcs_out}/"
    )
    submit_cmd = [
        "gcloud",
        "ai",
        "custom-jobs",
        "create",
        f"--project={args.project}",
        f"--region={args.region}",
        f"--display-name={job_display}",
        f"--worker-pool-spec={worker_spec}",
        f"--args=bash,-lc,{remote_bash}",
    ]

    if args.dry_run:
        print("[DRY RUN] Dataset audit PASSED. Commands ready to execute:")
        print("  1)", " ".join(upload_cmd))
        print("  2)", " ".join(upload_script_cmd))
        print("  3)", " ".join(submit_cmd))
        print(f"\nAfter completion, import directly to your M4 MacBook in 1 command:")
        print(f"  .venv/bin/python scripts/import_cloud_gemma_to_mlx.py --source {gcs_out}/merged_bf16 --target-id aegis-gemma-4-e4b-mlx-4bit")
        return 0

    if not shutil.which("gcloud"):
        print("[ERROR] `gcloud` CLI is not installed. Run: brew install --cask google-cloud-sdk && gcloud auth login")
        return 1
    if not hf_token:
        print("[ERROR] Export HF_TOKEN='hf_...' before launching (needed to pull gated Google Gemma weights).")
        return 1

    print("[2/3] Uploading audited datasets & training script to GCS...")
    subprocess.run(upload_cmd, check=True)
    subprocess.run(upload_script_cmd, check=True)

    print(f"[3/3] Submitting Vertex AI Custom Job '{job_display}' on {preset['accelerator_type']}...")
    submit_cmd.append(f"--env-vars=HF_TOKEN={hf_token}")
    subprocess.run(submit_cmd, check=True)
    print(f"[SUBMITTED] Monitor at: https://console.cloud.google.com/vertex-ai/training/custom-jobs?project={args.project}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
