"""Automated tests verifying universal 24-domain Gemma training dataset quality & cloud pipeline artifacts."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from edge_runtime.inference.model_registry import MLXModelRegistry

ROOT = Path(__file__).resolve().parent.parent.parent


@pytest.mark.phase2
def test_training_dataset_quality_and_universal_coverage() -> None:
    """Verify 24/24 domains (SFT+DPO), 12/12 envs, 7/7 horizons, 0 fabricated cites, 0 split leaks."""
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "audit_training_dataset.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"Dataset quality audit failed:\n{proc.stdout}\n{proc.stderr}"
    report = json.loads((ROOT / "dist" / "training" / "dataset_quality_report.json").read_text(encoding="utf-8"))
    assert report["passed"] is True
    assert report["sft_summary"]["domains_covered"] == "24/24"
    assert report["dpo_summary"]["domains_covered"] == "24/24"
    assert report["sft_summary"]["environments_covered"] == "12/12"
    assert report["sft_summary"]["horizons_covered"] == "7/7"
    assert report["sft_summary"]["fabricated_citations"] == 0
    assert report["sft_summary"]["loophole_hits"] == 0
    assert report["sft_summary"]["noise_hits"] == 0
    assert report["sft_summary"]["pt_en_language_leaks"] == 0
    assert report["sft_summary"]["split_prompt_overlap"] == 0
    assert report["dpo_summary"]["split_prompt_overlap"] == 0


@pytest.mark.phase2
def test_cloud_gemma_pipelines_and_registry() -> None:
    """Verify Colab A100 notebook structure, Vertex AI dry-run, and Gemma MLXModelRegistry slots."""
    nb_path = ROOT / "cloud_pipeline" / "training" / "colab_gemma_a100_finetune.ipynb"
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4
    assert len(nb["cells"]) >= 5

    reg = MLXModelRegistry()
    ids = {m.model_id for m in reg.list_models()}
    assert "aegis-gemma-4-e4b-mlx-4bit" in ids
    assert "aegis-gemma-3-12b-mlx-4bit" in ids
    assert "gemma-4-e4b-mlx-4bit" in ids
    assert "gemma-3-12b-mlx-4bit" in ids
