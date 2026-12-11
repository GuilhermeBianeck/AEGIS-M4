"""Automated tests verifying v3.0 universal 24-domain Gemma dataset quality, assistant-only loss masking & cloud pipelines."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from cloud_pipeline.training.train_gemma_cloud_sft_dpo import mask_labels_for_gemma_assistant_turns
from edge_runtime.inference.model_registry import MLXModelRegistry

ROOT = Path(__file__).resolve().parent.parent.parent


@pytest.mark.phase2
def test_training_dataset_quality_and_universal_coverage() -> None:
    """Verify v3.0 strict gates: 24/24 domains (SFT+DPO >=3/dom), PT/EN balance, multi-turn, 0 noise/leaks."""
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "audit_training_dataset.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"Dataset quality audit failed:\n{proc.stdout}\n{proc.stderr}"
    report = json.loads((ROOT / "dist" / "training" / "dataset_quality_report.json").read_text(encoding="utf-8"))
    assert report["passed"] is True
    sft = report["sft_summary"]
    dpo = report["dpo_summary"]

    assert sft["domains_covered"] == "24/24"
    assert sft["min_examples_per_domain"] >= 4
    assert sft["environments_covered"] == "12/12"
    assert sft["horizons_covered"] == "7/7"
    assert sft["multiturn_conversations"] >= 20
    assert sft["pt_pct"] >= 38.0 and sft["en_pct"] >= 38.0
    assert sft["distinct_4gram_ratio"] >= 0.72
    assert sft["max_repeated_prefix_pct"] <= 6.0
    assert sft["avg_assistant_chars"] >= 480.0
    assert sft["actionable_depth_pct"] >= 95.0
    assert sft["fabricated_citations"] == 0
    assert sft["loophole_hits"] == 0
    assert sft["noise_hits"] == 0
    assert sft["interleaved_ocr_hits"] == 0
    assert sft["mid_sentence_chop_hits"] == 0
    assert sft["pt_en_language_leaks"] == 0
    assert sft["split_prompt_overlap"] == 0

    assert dpo["total"] >= 96
    assert dpo["min_pairs_per_domain"] >= 4
    assert dpo["pt_pct"] >= 38.0 and dpo["en_pct"] >= 38.0
    assert dpo["split_prompt_overlap"] == 0


@pytest.mark.phase2
def test_gemma_assistant_only_loss_masking_single_and_multiturn() -> None:
    """Verify system/user/header/pad tokens are masked to -100 while ALL assistant turns + <end_of_turn> stay unmasked."""
    # Synthetic token IDs:
    # 1=<start_of_turn>, 2=user, 3=\n, 4=model, 5=<end_of_turn>, 0=PAD
    prefix = [1, 4, 3]  # <start_of_turn>model\n
    end_tok = [5]       # <end_of_turn>
    # Turn 1: user [1,2,3, 10,11, 5] -> model [1,4,3, 20,21,22, 5]
    # Turn 2: user [1,2,3, 30,31, 5] -> model [1,4,3, 40,41, 5] + PAD [0, 0]
    ids = [1, 2, 3, 10, 11, 5, 1, 4, 3, 20, 21, 22, 5, 1, 2, 3, 30, 31, 5, 1, 4, 3, 40, 41, 5, 0, 0]
    labels = mask_labels_for_gemma_assistant_turns(ids, prefix, end_tok, pad_token_id=0)
    expected = [
        -100, -100, -100, -100, -100, -100,  # user turn 1
        -100, -100, -100,                     # model header 1
        20, 21, 22, 5,                        # assistant turn 1 + <end_of_turn>
        -100, -100, -100, -100, -100, -100,  # user turn 2
        -100, -100, -100,                     # model header 2
        40, 41, 5,                            # assistant turn 2 + <end_of_turn>
        -100, -100,                           # padding
    ]
    assert labels == expected


@pytest.mark.phase2
def test_cloud_gemma_pipelines_and_registry() -> None:
    """Verify Colab A100 notebook structure and Gemma MLXModelRegistry slots."""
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
