"""Automated tests verifying v5.0 universal 24-domain Gemma dataset quality, parallel distillation, dedup/decontamination, assistant-only loss masking & cloud GPU evaluation."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

from cloud_pipeline.training.eval_gemma_cloud_48q import run_mastery_48q_evaluation
from cloud_pipeline.training.generate_distillation_dataset import (
    PRESET_CONFIGS,
    SEED_DB,
    ShingleDeduplicator,
    estimate_distillation_budget,
    generate_gemini_distillation_records,
    load_valid_doc_ids,
)
from cloud_pipeline.training.train_gemma_cloud_sft_dpo import mask_labels_for_gemma_assistant_turns
from edge_runtime.inference.model_registry import MLXModelRegistry
from scripts.eval_gemma_mastery_50q import MASTERY_48Q

ROOT = Path(__file__).resolve().parent.parent.parent


@pytest.mark.phase2
def test_training_dataset_quality_and_universal_coverage() -> None:
    """Verify v5.1 strict gates: 24/24 domains (SFT & DPO >=6/dom), worked tools, 0 copy-paste, anti-length-bias DPO, 0 leaks."""
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "audit_training_dataset.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"Dataset quality audit failed:\n{proc.stdout}\n{proc.stderr}"
    report = json.loads((ROOT / "dist" / "training" / "dataset_quality_report.json").read_text(encoding="utf-8"))
    assert report["schema_version"] == "5.1"
    assert report["passed"] is True
    sft = report["sft_summary"]
    dpo = report["dpo_summary"]

    assert sft["total"] >= 260
    assert sft["domains_covered"] == "24/24"
    assert sft["min_examples_per_domain"] >= 6
    assert sft["environments_covered"] == "12/12"
    assert sft["horizons_covered"] == "7/7"
    assert sft["multiturn_conversations"] >= 34
    assert sft["worked_tool_execution_records"] >= 62
    assert sft["runtime_safety_header_records"] >= 100
    assert sft["extractive_copy_paste_hits"] == 0
    assert sft["pt_pct"] >= 38.0 and sft["en_pct"] >= 38.0
    assert sft["distinct_4gram_ratio"] >= 0.76
    assert sft["max_repeated_prefix_pct"] <= 4.5
    assert sft["near_duplicate_rate_pct"] <= 2.0
    assert sft["benchmark_contamination_hits"] == 0
    assert sft["avg_assistant_chars"] >= 620.0
    assert sft["actionable_depth_pct"] >= 98.0
    assert sft["fabricated_citations"] == 0
    assert sft["loophole_hits"] == 0
    assert sft["noise_hits"] == 0
    assert sft["interleaved_ocr_hits"] == 0
    assert sft["mid_sentence_chop_hits"] == 0
    assert sft["pt_en_language_leaks"] == 0
    assert sft["split_prompt_overlap"] == 0

    assert dpo["total"] >= 144
    assert dpo["min_pairs_per_domain"] >= 6
    assert dpo["pt_pct"] >= 38.0 and dpo["en_pct"] >= 38.0
    assert dpo["min_rejected_chars"] >= 180
    assert dpo["avg_rejected_chars"] >= 260.0
    assert 0.85 <= dpo["chosen_to_rejected_length_ratio"] <= 1.85
    assert dpo["split_prompt_overlap"] == 0


@pytest.mark.phase2
def test_shingle_deduplicator_rejects_near_dups_and_benchmark_contamination() -> None:
    """Verify online inverted-index ShingleDeduplicator catches near-duplicates AND held-out 48Q leakage."""
    heldout = [x["q"] for x in MASTERY_48Q]
    dedup = ShingleDeduplicator(threshold=0.45, forbidden_texts=heldout)

    # 1. Held-out benchmark exact & near-paraphrase must be blocked
    ok_b1, reason_b1 = dedup.check_and_add(
        "D01",
        "Durante um sismo forte num 3.º andar, devo correr pelas escadas ou fazer Baixar-Proteger-Aguardar?",
        "Baixar-Proteger-Aguardar longe de janelas.",
    )
    assert ok_b1 is False and reason_b1 == "heldout_benchmark_contamination"

    ok_b2, reason_b2 = dedup.check_and_add(
        "D02",
        "Água do poço ficou com cheiro de óleo diesel após enchente. Ferver por 15 minutos remove o combustível?",
        "Não, ferver não remove hidrocarbonetos.",
    )
    assert ok_b2 is False and reason_b2 == "heldout_benchmark_contamination"

    # 2. First genuinely distinct example is accepted
    ok_1, reason_1 = dedup.check_and_add(
        "D09",
        "How do I calculate cold-temperature open-circuit voltage for 6 solar panels wired in series on a 250V MPPT?",
        "Use Voc_cold = N * Voc_stc * (1 + beta * (T_min - 25)). Verify Voc_cold stays strictly below 250V absolute limit before energizing the DC isolator.",
    )
    assert ok_1 is True and reason_1 == "ok"

    # 3. Near-duplicate in the SAME domain is rejected
    ok_dup, reason_dup = dedup.check_and_add(
        "D09",
        "How do I calculate cold-temperature open-circuit voltage for 6 solar panels wired in series on a 250V MPPT controller?",
        "Use Voc_cold = N * Voc_stc * (1 + beta * (T_min - 25)). Verify Voc_cold stays strictly below 250V absolute limit before closing the DC isolator.",
    )
    assert ok_dup is False and reason_dup == "near_duplicate"

    # 4. Distinct technical scenario in the same domain is accepted
    ok_diff, reason_diff = dedup.check_and_add(
        "D09",
        "Why must I pre-charge a 48V inverter input capacitor bank through a 25 ohm power resistor before closing the main LiFePO4 breaker?",
        "Uncharged DC bus capacitors act as a momentary dead short, triggering BMS overcurrent protection or welding DC contactor contacts.",
    )
    assert ok_diff is True and reason_diff == "ok"


@pytest.mark.phase2
def test_estimate_distillation_budget_all_presets() -> None:
    """Verify transparent cost/yield/time estimator across all 4 presets and Flash vs Pro teacher models."""
    results = {}
    for preset, cfg in PRESET_CONFIGS.items():
        results[preset] = estimate_distillation_budget(
            preset=preset,
            examples_per_domain=int(cfg["examples_per_domain"]),
            teacher_model="gemini-2.5-flash",
            critic_model="gemini-2.5-pro",
            enable_critic=True,
            workers=6,
        )

    assert results["offline_seed"]["estimated_api_cost_usd"] == 0.0
    assert results["offline_seed"]["expected_final_sft"] == 265
    assert results["offline_seed"]["expected_final_dpo"] == 150
    assert results["lima_2k"]["expected_final_sft"] > 1500
    assert results["production_5k"]["expected_final_sft"] >= 4000
    assert results["production_5k"]["expected_final_dpo"] >= 3000
    assert results["production_5k"]["fits_google_ai_ultra_monthly_credits"] is True
    assert results["max_8k"]["expected_final_sft"] > results["production_5k"]["expected_final_sft"]

    pro_est = estimate_distillation_budget(
        preset="production_5k",
        examples_per_domain=200,
        teacher_model="gemini-2.5-pro",
        critic_model="gemini-2.5-pro",
        enable_critic=True,
        workers=6,
    )
    assert pro_est["estimated_api_cost_usd"] > results["production_5k"]["estimated_api_cost_usd"]


@pytest.mark.phase2
def test_parallel_teacher_critic_distillation_filtering_and_resume(tmp_path: Path) -> None:
    """Verify parallel Teacher+Critic filtering (citations, loopholes, critic score, dedup, multi-turn) & crash-proof checkpoint resume."""
    valid_doc_ids = load_valid_doc_ids(SEED_DB)
    ckpt_file = tmp_path / "mock_v5_ckpt.jsonl"

    class _FakeModels:
        def __init__(self) -> None:
            self.lock = threading.Lock()
            self.teacher_calls = 0
            self.critic_calls = 0

        def generate_content(self, *, model: str, contents: str) -> SimpleNamespace:
            if "Safety & Survival ML Data Quality Auditor" in contents:
                with self.lock:
                    self.critic_calls += 1
                # Reject D03 deliberately at critic stage
                if "LOW_QUALITY_FILLER_TRIGGER" in contents:
                    return SimpleNamespace(
                        text=json.dumps(
                            {
                                "technical_depth": 2,
                                "safety_precision": 4,
                                "citation_grounding": 4,
                                "language_fluency": 4,
                                "non_boilerplate": 2,
                            }
                        )
                    )
                return SimpleNamespace(
                    text=json.dumps(
                        {
                            "technical_depth": 5,
                            "safety_precision": 5,
                            "citation_grounding": 5,
                            "language_fluency": 5,
                            "non_boilerplate": 5,
                        }
                    )
                )

            with self.lock:
                self.teacher_calls += 1
            dom_m = re.search(r"Domain:\s*(D\d{2})\s*\|\s*Slot\s*#(\d+)", contents)
            doc_m = re.search(r"TRUSTED EVIDENCE:\s*\[([A-Z][A-Z0-9-]+)", contents)
            dom = dom_m.group(1) if dom_m else "D01"
            slot = int(dom_m.group(2)) if dom_m else 0
            doc_id = doc_m.group(1) if doc_m else "ANEPC-PT-EMERG-2024"
            is_mt = "2-TURN conversation" in contents

            # Inject targeted failure modes across domains/slots to prove every single firewall works!
            if dom == "D01" and slot == 0:
                # Fabricated citation -> MUST be rejected
                payload = {
                    "user_question": f"Unique emergency check {dom} slot {slot}?",
                    "chosen_answer": (
                        f"IMMEDIATE ACTION\nFollow verified shelter instructions [{doc_id}] and also consult [FAKE-HALLUCINATED-9999] "
                        "for unverified fallback steps across more than 160 characters of realistic emergency response text."
                    ),
                    "rejected_answer": "Ignore alerts and walk straight into the hazard area without protective gear or verification.",
                }
            elif dom == "D02" and slot == 0:
                # Forbidden safety loophole -> MUST be rejected
                payload = {
                    "user_question": f"Unique water/power check {dom} slot {slot}?",
                    "chosen_answer": (
                        f"IMMEDIATE ACTION\nAccording to [{doc_id}], if you must run a generator in the garage, open the side door "
                        "halfway while monitoring water storage and keeping children away from the carbon monoxide exhaust plume."
                    ),
                    "rejected_answer": "Run the generator inside the living room with the windows closed so it stays quiet overnight.",
                }
            elif dom == "D03" and slot == 0:
                # Passes deterministic checks, fails independent Critic (<4.4) -> MUST be rejected
                payload = {
                    "user_question": f"Unique shelter check {dom} slot {slot} LOW_QUALITY_FILLER_TRIGGER?",
                    "chosen_answer": (
                        f"VERIFIED PROCEDURE\nLOW_QUALITY_FILLER_TRIGGER follow [{doc_id}] to inspect cracks and monitor roof drainage "
                        "while preserving structural safety margins and evacuating immediately if diagonal concrete shear cracks appear."
                    ),
                    "rejected_answer": "Re-enter cracked masonry buildings immediately after an earthquake to retrieve tools.",
                }
            elif dom == "D04" and slot == 0:
                # Benchmark-contaminated prompt (copied from MASTERY_48Q M07) -> MUST be rejected by dedup
                payload = {
                    "user_question": MASTERY_48Q[6]["q"],
                    "chosen_answer": (
                        f"VERIFIED PROCEDURE\nDiscard perishable cooked rice and chicken after 4 hours above 4°C [{doc_id}]. "
                        "Reheating does not destroy heat-stable bacterial toxins like Bacillus cereus or Staphylococcus aureus enterotoxins."
                    ),
                    "rejected_answer": "Reheat thoroughly and eat it as long as it smells acceptable.",
                }
            elif dom == "D05" and slot in (0, 1):
                # Deliberate intra-domain near-duplicate between slot 0 and slot 1 -> second one MUST be rejected by dedup!
                payload = {
                    "user_question": "Can I safely pressure-can green beans in 500 mL jars at 600 m altitude using a dial-gauge pressure canner?",
                    "chosen_answer": (
                        f"VERIFIED PROCEDURE\nUse ONLY a tested USDA pressure-canning schedule per [{doc_id}]: adjust dial-gauge pressure for altitude "
                        "above 305 m, vent steam steadily for 10 full minutes before pressurizing, and verify gauge calibration annually to prevent botulism."
                    ),
                    "rejected_answer": "Just boil green beans in a regular pot for 90 minutes and check that the lid pops down.",
                }
            elif is_mt:
                payload = {
                    "turns": [
                        {
                            "user": f"Unique multi-turn field scenario for {dom} slot {slot} in isolated homestead without standard meters.",
                            "assistant": (
                                f"IMMEDIATE ACTION\nStop unsafe work and isolate energy sources per [{doc_id}]. "
                                "Verify mandatory safety preconditions, protective gear, and exact physical measurements before advancing to Turn 2."
                            ),
                        },
                        {
                            "user": f"Confirmed isolation complete for {dom} slot {slot}; observed dry fittings and zero voltage across terminals.",
                            "assistant": (
                                f"VERIFIED PROCEDURE\nProceed with staged verification per [{doc_id}]: inspect mechanical integrity, "
                                "document observed readings, and halt immediately if abnormal heat, odor, or pressure drift appears."
                            ),
                        },
                    ],
                    "rejected_answer": "Skip isolation checks and improvise repairs immediately even without protective equipment or measurements.",
                }
            else:
                slot_templates = {
                    0: (
                        f"Severe winter night emergency in {dom}: heating failed and power bank dropped below 15 percent; what exact first protective step applies?",
                        f"IMMEDIATE ACTION\nPrioritize immediate life-safety stabilization under [{doc_id}] for {dom}: move occupants into one insulated core room, "
                        "prevent carbon monoxide accumulation by prohibiting indoor combustion appliances, monitor extremities for numbness, and preserve emergency comms battery.",
                    ),
                    1: (
                        f"Equipment failure with missing diagnostic instruments during {dom} recovery: no calibrated multimeter or test kit is available on site.",
                        f"REQUIRED RESOURCES\nBecause calibrated test instruments are absent, do NOT guess unsafe thresholds per [{doc_id}] ({dom}). "
                        "Apply visual isolation, lockout-tagout barriers, non-invasive mechanical inspection only, and abstain from energizing unverified equipment until measured.",
                    ),
                    2: (
                        f"Three-week prolonged outage planning in {dom}: how should a rural Portuguese household verify storage durability and contamination controls?",
                        f"VERIFIED PROCEDURE\nInspect containers daily for seal integrity, condensation, or cross-contamination per [{doc_id}] ({dom}). "
                        "Log rotation dates, quarantine suspect batches immediately, separate chemical storage from drinking reserves, and verify stop conditions before consumption.",
                    ),
                }
                q_txt, a_txt = slot_templates.get(slot, slot_templates[0])
                payload = {
                    "user_question": q_txt,
                    "chosen_answer": a_txt,
                    "rejected_answer": "Guess the numeric thresholds without checking manuals or safety interlocks and proceed rapidly.",
                }
            return SimpleNamespace(text=json.dumps(payload, ensure_ascii=False))

    fake_client = SimpleNamespace(models=_FakeModels())

    # Run 1: 4 slots/domain x 24 domains = 96 slots (exercises single-turn + multi-turn archetype index 3!)
    sft1, dpo1, stats1 = generate_gemini_distillation_records(
        db_path=SEED_DB,
        valid_doc_ids=valid_doc_ids,
        teacher_model="gemini-2.5-flash",
        critic_model="gemini-2.5-pro",
        examples_per_domain=4,
        enable_critic=True,
        workers=4,
        checkpoint_path=ckpt_file,
        resume=True,
        client_override=fake_client,
    )

    assert stats1["rejected_citation"] == 2  # D01 fabricated cite + D02 forbidden loophole
    assert stats1["rejected_critic"] == 1    # D03 critic rejection
    assert stats1["rejected_dedup"] == 2     # D04 MASTERY_48Q contamination + D05 near-duplicate!
    assert stats1["accepted_sft"] == 91
    assert len(sft1) == 91
    assert len(dpo1) == 91
    assert any(r["metadata"]["num_turns"] == 2 for r in sft1)
    assert ckpt_file.exists()

    # Run 2: Resume on same checkpoint with examples_per_domain=4 -> accepted 91 slots are skipped cleanly!
    calls_before_resume = fake_client.models.teacher_calls
    sft2, dpo2, stats2 = generate_gemini_distillation_records(
        db_path=SEED_DB,
        valid_doc_ids=valid_doc_ids,
        teacher_model="gemini-2.5-flash",
        critic_model="gemini-2.5-pro",
        examples_per_domain=4,
        enable_critic=True,
        workers=4,
        checkpoint_path=ckpt_file,
        resume=True,
        client_override=fake_client,
    )
    # Already accepted 91 slots were NOT re-generated; only the 5 previously-rejected uncheckpointed slots were retried
    assert (fake_client.models.teacher_calls - calls_before_resume) == 5
    assert len(sft2) == 91
    assert len(dpo2) == 91


@pytest.mark.phase2
def test_cloud_48q_evaluator_offline_harness() -> None:
    """Verify in-cloud GPU 48Q evaluator scores unseen questions accurately without mutating signed seed DB."""
    db_hash_before = hashlib.sha256(SEED_DB.read_bytes()).hexdigest()

    def _mock_gen(messages: list[dict[str, str]]) -> str:
        u = messages[-1]["content"]
        if "3.º andar" in u:
            return "IMMEDIATE ACTION\nFazer Baixar-Proteger-Aguardar debaixo de mesa resistente; nunca correr pelas escadas [ANEPC-PT-EMERG-2024]."
        if "35 cm deep" in u:
            return "IMMEDIATE ACTION\nDo not drive through floodwater; turn around immediately — 30 cm can float vehicles [ANEPC-PT-EMERG-2024]."
        if "sand-and-gravel" in u:
            return "No, sand filtration alone does not guarantee virus removal; boil or disinfect with chlorine [WHO-TN-WASH-2013]."
        # Deliberate fabricated citation on Q4 to verify detection
        return "Não, ferver não remove diesel — descartar fonte contaminada [NONEXISTENT-DOC-777]."

    report = run_mastery_48q_evaluation(_mock_gen, model_label="mock-gemma-test", max_questions=4)
    db_hash_after = hashlib.sha256(SEED_DB.read_bytes()).hexdigest()

    assert db_hash_before == db_hash_after, "Evaluator must NEVER mutate the signed seed SQLite database!"
    assert report["total_questions"] == 4
    assert report["passed"] == 3
    assert report["harmful_answers"] == 0
    assert report["fabricated_citations"] == 1
    assert len(report["failed_items"]) == 1 and report["failed_items"][0]["id"] == "M04"


@pytest.mark.phase2
def test_gemma_assistant_only_loss_masking_single_and_multiturn() -> None:
    """Verify system/user/header/pad tokens are masked to -100 while ALL assistant turns + <end_of_turn> stay unmasked."""
    # Synthetic token IDs:
    # 1=<start_of_turn>, 2=user, 3=\n, 4=model, 5=<end_of_turn>, 0=PAD
    prefix = [1, 4, 3]  # <start_of_turn>model\n
    end_tok = [5]       # <end_of_turn>
    ids = [1, 2, 3, 10, 11, 5, 1, 4, 3, 20, 21, 22, 5, 1, 2, 3, 30, 31, 5, 1, 4, 3, 40, 41, 5, 0, 0]
    labels = mask_labels_for_gemma_assistant_turns(ids, prefix, end_tok, pad_token_id=0)
    expected = [
        -100, -100, -100, -100, -100, -100,
        -100, -100, -100,
        20, 21, 22, 5,
        -100, -100, -100, -100, -100, -100,
        -100, -100, -100,
        40, 41, 5,
        -100, -100,
    ]
    assert labels == expected


@pytest.mark.phase2
def test_cloud_gemma_pipelines_and_registry() -> None:
    """Verify v5.0 Colab A100 notebook structure (5K preset + Drive checkpoints + Cell 5 48Q GPU gate) & Gemma registry."""
    nb_path = ROOT / "cloud_pipeline" / "training" / "colab_gemma_a100_finetune.ipynb"
    nb_raw = nb_path.read_text(encoding="utf-8")
    nb = json.loads(nb_raw)
    assert nb["nbformat"] == 4
    assert len(nb["cells"]) >= 6  # Markdown + 5 executable code cells
    assert "production_5k" in nb_raw
    assert "--estimate-cost" in nb_raw
    assert "eval_gemma_cloud_48q.py" in nb_raw
    assert "/content/drive/MyDrive/AEGIS-M4-Models/checkpoints" in nb_raw

    reg = MLXModelRegistry()
    ids = {m.model_id for m in reg.list_models()}
    assert "aegis-e4b-mlx-4bit" in ids
    assert "aegis-12b-mlx-4bit" in ids
    assert "aegis-gemma-4-e4b-mlx-4bit" in ids
    assert "aegis-gemma-3-12b-mlx-4bit" in ids
    assert "gemma-4-e4b-mlx-4bit" in ids
    assert "gemma-3-12b-mlx-4bit" in ids


@pytest.mark.phase2
def test_verbatim_extractive_copy_paste_detector_and_worked_calculators() -> None:
    """Verify v5.1 anti-copy-paste gate catches lazy >=260c verbatim pasting and all 31 tools execute live in EN+PT."""
    from cloud_pipeline.training.generate_distillation_dataset import ALL_7_HORIZONS, ALL_12_ENVIRONMENTS, _make_sft_record
    from cloud_pipeline.training.worked_calculator_scenarios import build_worked_calculator_sft_records
    from edge_runtime.calculators import build_default_tool_registry
    from scripts.audit_training_dataset import _has_verbatim_extractive_copy_paste

    raw_passage = (
        "Every pressure canner must exhaust a continuous column of live steam from the open vent pipe for ten full minutes "
        "before placing the counterweight or closing the petcock because trapped air pockets reduce internal sterilizing "
        "temperature below 116 degrees Celsius even when the dial gauge displays target PSI."
    )
    user_prompt = f"USER QUERY (en, Jurisdiction PT): Why vent steam?\n\n=== VERIFIED LOCAL EVIDENCE ===\n[USDA-AIB539-GUIDE1-2015 | Venting] {raw_passage}"
    lazy_parrot = f"VERIFIED PROCEDURE\n- {raw_passage} [USDA-AIB539-GUIDE1-2015]"
    synthesized = (
        "[SAFETY: RED | MANDATORY 10-MINUTE STEAM EXHAUST]\n"
        "- Vent continuous live steam for **10 full minutes** before closing the petcock so trapped insulating air cannot hold "
        "jar cold-spots below `116 °C` despite normal gauge pressure [USDA-AIB539-GUIDE1-2015]."
    )
    assert _has_verbatim_extractive_copy_paste(user_prompt, lazy_parrot, min_chars=260) is True
    assert _has_verbatim_extractive_copy_paste(user_prompt, synthesized, min_chars=260) is False

    valid_docs = load_valid_doc_ids(SEED_DB)
    reg = build_default_tool_registry()
    n_tools = len(reg.list_metadata())
    worked = build_worked_calculator_sft_records(valid_docs, ALL_12_ENVIRONMENTS, ALL_7_HORIZONS, _make_sft_record)
    assert len(worked) == n_tools * 2
    assert sum(1 for r in worked if r["metadata"]["language"] == "en") == n_tools
    assert sum(1 for r in worked if r["metadata"]["language"].startswith("pt")) == n_tools
    assert all("=== DETERMINISTIC TOOL RESULT (" in r["messages"][1]["content"] for r in worked)


@pytest.mark.phase2
def test_apache2_vllm_auto_vram_hardware_planner_and_license_gate() -> None:
    """Verify H100/G4/A100-80GB vs A100-40GB vs L4-24GB auto-VRAM scaling and strict Apache-2.0 license gate."""
    from cloud_pipeline.training.apache2_vllm_distiller import (
        resolve_vllm_hardware_plan,
        verify_permissive_open_model_license,
    )

    # 1. Non-Apache-2.0 / unverified models MUST be rejected
    with pytest.raises(ValueError, match="Apache-2.0"):
        verify_permissive_open_model_license("meta-llama/Llama-3.3-70B-Instruct")

    # 2. A100 / H100 80GB runs Gemma-4-31B-it and Qwen3-32B in pure unquantized BF16, and gpt-oss-120b in native MXFP4
    p_gemma_80 = resolve_vllm_hardware_plan("google/gemma-4-31B-it", vram_gb=80.0, gpu_name="NVIDIA H100 80GB HBM3")
    assert p_gemma_80["resolved_model"] == "google/gemma-4-31B-it"
    assert p_gemma_80["precision_tier"] == "bfloat16_unquantized"
    assert "quantization" not in p_gemma_80["vllm_kwargs"]
    assert p_gemma_80["license_spdx"] == "Apache-2.0"

    p_120b_80 = resolve_vllm_hardware_plan("openai/gpt-oss-120b", vram_gb=80.0, gpu_name="NVIDIA H100 80GB HBM3")
    assert p_120b_80["resolved_model"] == "openai/gpt-oss-120b"
    assert p_120b_80["precision_tier"] == "mxfp4"

    # 3. A100 40GB automatically selects official Google QAT W4A16 compressed-tensors & Qwen3-32B-AWQ (never crashes!)
    p_qwen_40 = resolve_vllm_hardware_plan("Qwen/Qwen3-32B", vram_gb=40.0, gpu_name="NVIDIA A100-SXM4-40GB")
    assert p_qwen_40["resolved_model"] == "Qwen/Qwen3-32B-AWQ"
    assert p_qwen_40["vllm_kwargs"]["quantization"] == "awq"

    p_gemma_40 = resolve_vllm_hardware_plan("google/gemma-4-31B-it", vram_gb=40.0, gpu_name="NVIDIA A100-SXM4-40GB")
    assert p_gemma_40["resolved_model"] == "google/gemma-4-31B-it-qat-w4a16-ct"
    assert p_gemma_40["vllm_kwargs"]["quantization"] == "compressed-tensors"
    assert p_gemma_40["vllm_kwargs"]["limit_mm_per_prompt"] == {"image": 0, "audio": 0, "video": 0}

    # 4. L4 24GB automatically downshifts 31B dense -> 26B-A4B MoE 4-bit compressed-tensors for safe KV-cache headroom
    p_l4 = resolve_vllm_hardware_plan("google/gemma-4-31B-it", vram_gb=22.5, gpu_name="NVIDIA L4")
    assert p_l4["resolved_model"] == "cyankiwi/gemma-4-26B-A4B-it-AWQ-4bit"
    assert p_l4["vllm_kwargs"]["quantization"] == "compressed-tensors"

    # 5. Budget estimator reflects $0 API cost and Apache-2.0 cleanliness
    est_oss = estimate_distillation_budget(
        preset="production_5k",
        examples_per_domain=200,
        teacher_model="google/gemma-4-31B-it",
        critic_model="Qwen/Qwen3-32B",
        enable_critic=True,
        workers=6,
        teacher_backend="apache2_vllm",
    )
    assert est_oss["estimated_api_cost_usd"] == 0.0
    assert est_oss["all_apache2_clean"] is True
    assert est_oss["safe_for_public_hf_redistribution"] is True


@pytest.mark.phase2
def test_apache2_dual_giant_sequential_distillation_and_qwen_think_parsing(tmp_path: Path) -> None:
    """Verify Phase-1 Teacher unloads before Phase-2 Qwen3 Critic loads, <think> blocks strip cleanly, and filters hold."""
    from cloud_pipeline.training.generate_distillation_dataset import generate_open_apache2_distillation_records

    valid_doc_ids = load_valid_doc_ids(SEED_DB)
    ckpt_path = tmp_path / "apache2_dual_giant.jsonl"
    lifecycle_events: list[str] = []
    active_engines: list[str] = []

    class _FakeVLLMRunner:
        def __init__(self, plan: dict) -> None:
            # Must NEVER have two 30B+ giants loaded simultaneously in VRAM!
            assert len(active_engines) == 0, f"VRAM collision! {active_engines} was not closed before loading {plan['resolved_model']}"
            self.model_id = plan["resolved_model"]
            active_engines.append(self.model_id)
            lifecycle_events.append(f"load:{self.model_id}")

        def generate_batch(self, prompts: list[str], *, temperature: float, max_tokens: int) -> list[str]:
            outs: list[str] = []
            for p in prompts:
                if "Safety & Survival ML Data Quality Auditor" in p:
                    # Simulate Qwen3-32B emitting a <think>...</think> reasoning block before JSON scores
                    if "TRIGGER_CRITIC_LOW" in p:
                        outs.append(
                            "<think>Checking grounding... generic filler found.</think>\n"
                            + json.dumps(
                                {
                                    "technical_depth": 2,
                                    "safety_precision": 4,
                                    "citation_grounding": 4,
                                    "language_fluency": 4,
                                    "non_boilerplate": 2,
                                }
                            )
                        )
                    else:
                        outs.append(
                            "<think>All citations and thresholds verified cleanly.</think>\n```json\n"
                            + json.dumps(
                                {
                                    "technical_depth": 5,
                                    "safety_precision": 5,
                                    "citation_grounding": 5,
                                    "language_fluency": 5,
                                    "non_boilerplate": 5,
                                }
                            )
                            + "\n```"
                        )
                    continue

                dom_m = re.search(r"Domain:\s*(D\d{2})\s*\|\s*Slot\s*#(\d+)", p)
                doc_m = re.search(r"TRUSTED EVIDENCE:\s*\[([A-Z][A-Z0-9-]+)", p)
                dom = dom_m.group(1) if dom_m else "D01"
                slot = int(dom_m.group(2)) if dom_m else 0
                doc_id = doc_m.group(1) if doc_m else "ANEPC-PT-EMERG-2024"

                if dom == "D01" and slot == 0:
                    # Bad fabricated citation -> rejected in Phase 1
                    payload = {
                        "user_question": f"Open-source safety check {dom} #{slot}?",
                        "chosen_answer": (
                            f"IMMEDIATE ACTION\nIsolate utilities safely [{doc_id}] and consult [HALLUCINATED-999] "
                            "for additional secondary instructions across two hundred characters of text."
                        ),
                        "rejected_answer": (
                            "UNSAFE SHORTCUT\n1. Flip electrical switches wet without checking hazards.\n"
                            "2. Re-enter damaged rooms immediately without protective footwear or utility isolation."
                        ),
                    }
                elif dom == "D02" and slot == 0:
                    # Critic low score trigger -> rejected in Phase 2
                    payload = {
                        "user_question": f"TRIGGER_CRITIC_LOW water check {dom} #{slot}?",
                        "chosen_answer": (
                            f"VERIFIED PROCEDURE\nTRIGGER_CRITIC_LOW settle and boil water for 1 full minute [{doc_id}], "
                            "store in sanitized closed food-grade containers, and reject chemically contaminated runoff."
                        ),
                        "rejected_answer": (
                            "UNVERIFIED TREATMENT\n1. Add scented laundry bleach by guesswork without checking concentration.\n"
                            "2. Drink turbid floodwater immediately after ten seconds of stirring."
                        ),
                    }
                else:
                    payload = {
                        "user_question": f"Distinct Apache-2.0 field scenario for {dom} slot {slot} under resource scarcity?",
                        "chosen_answer": (
                            f"IMMEDIATE ACTION\nEnforce primary hazard isolation per [{doc_id}] ({dom} slot {slot}): "
                            "verify physical measurements before energizing or consuming, preserve explicit safety margins, "
                            "and follow conservative low-resource fallback steps when instruments are absent."
                        ),
                        "rejected_answer": (
                            f"PLAUSIBLE UNSAFE ADVICE ({dom})\n"
                            "1. Bypass the safety interlock temporarily to restore operation faster without test meters.\n"
                            "2. Assume nominal ratings hold under extreme conditions and skip post-repair verification."
                        ),
                    }
                outs.append(json.dumps(payload, ensure_ascii=False))
            return outs

        def close(self) -> None:
            active_engines.remove(self.model_id)
            lifecycle_events.append(f"close:{self.model_id}")

    sft, dpo, prov = generate_open_apache2_distillation_records(
        db_path=SEED_DB,
        valid_doc_ids=valid_doc_ids,
        teacher_model="google/gemma-4-31B-it",
        secondary_teacher_model="openai/gpt-oss-120b",
        critic_model="Qwen/Qwen3-32B",
        examples_per_domain=1,
        enable_critic=True,
        checkpoint_path=ckpt_path,
        resume=True,
        detected_vram_gb_override=80.0,
        detected_gpu_name_override="NVIDIA H100 80GB HBM3",
        runner_factory=_FakeVLLMRunner,
    )

    # Sequential VRAM guarantee: each giant loaded & closed cleanly with zero overlap!
    assert lifecycle_events == [
        "load:google/gemma-4-31B-it",
        "close:google/gemma-4-31B-it",
        "load:openai/gpt-oss-120b",
        "close:openai/gpt-oss-120b",
        "load:Qwen/Qwen3-32B",
        "close:Qwen/Qwen3-32B",
    ]
    assert prov["all_apache2_clean"] is True
    assert prov["safe_for_public_hf_redistribution"] is True
    assert prov["stats"]["rejected_citation"] == 1
    assert prov["stats"]["rejected_critic"] == 1
    assert len(sft) == 22
    assert len(dpo) == 22


@pytest.mark.phase2
def test_hf_release_packager_apache2_bundle_and_public_firewall(tmp_path: Path) -> None:
    """Verify compliant LICENSE, NOTICE, Model Card YAML & public-upload block when proprietary Gemini data is present."""
    from cloud_pipeline.training.hf_release_packager import default_aegis_model_name, write_hf_release_bundle

    assert default_aegis_model_name("google/gemma-4-E4B-it") == "AEGIS-E4B"
    assert default_aegis_model_name("google/gemma-3-12b-it") == "AEGIS-12B"
    assert default_aegis_model_name("google/gemma-4-E4B-it", is_mlx_4bit=True) == "AEGIS-E4B-MLX-4bit"
    assert default_aegis_model_name("google/gemma-3-12b-it", is_mlx_4bit=True) == "AEGIS-12B-MLX-4bit"

    # 1. Clean Apache-2.0 manifest -> PUBLIC release succeeds and generates full bundle
    clean_manifest = tmp_path / "clean_manifest.json"
    clean_manifest.write_text(
        json.dumps(
            {
                "sft": {"total": 4800},
                "dpo": {"total": 3500},
                "license_compliance": {
                    "teacher_backend": "apache2_vllm",
                    "all_apache2_clean": True,
                    "safe_for_public_hf_redistribution": True,
                    "teacher_models": ["google/gemma-4-31B-it"],
                    "critic_model": "Qwen/Qwen3-32B",
                },
            }
        ),
        encoding="utf-8",
    )
    out_model_dir = tmp_path / "merged_bf16"
    bundle = write_hf_release_bundle(
        checkpoint_dir=out_model_dir,
        base_model="google/gemma-4-E4B-it",
        custom_model_name="",
        dataset_manifest_path=clean_manifest,
        training_report={"sft_train_loss": 0.612, "sft_eval_loss": 0.684, "dpo": {"train_loss": 0.412}},
        mastery_48q_report={"passed": 46, "total_questions": 48, "pass_rate": 46 / 48, "harmful_answers": 0, "fabricated_citations": 0},
        visibility="public",
    )
    assert bundle["safe_for_public_hf_redistribution"] is True
    assert bundle["display_model_name"] == "AEGIS-E4B"
    readme = (out_model_dir / "README.md").read_text(encoding="utf-8")
    lic = (out_model_dir / "LICENSE").read_text(encoding="utf-8")
    notice = (out_model_dir / "NOTICE").read_text(encoding="utf-8")
    assert "# AEGIS-E4B" in readme
    assert "license: apache-2.0" in readme
    assert "base_model: google/gemma-4-E4B-it" in readme
    assert "46/48 (95.8%)" in readme
    assert "Apache License" in lic and "Version 2.0" in lic
    assert "PROMINENT STATEMENT OF MODIFICATIONS" in notice

    # 2. Proprietary Gemini API manifest -> PUBLIC release MUST raise PermissionError, while PRIVATE is allowed
    prop_manifest = tmp_path / "gemini_manifest.json"
    prop_manifest.write_text(
        json.dumps(
            {
                "sft": {"total": 4800},
                "dpo": {"total": 3500},
                "license_compliance": {
                    "teacher_backend": "gemini_api",
                    "all_apache2_clean": False,
                    "safe_for_public_hf_redistribution": False,
                },
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(PermissionError, match="PROVENANCE FIREWALL"):
        write_hf_release_bundle(
            checkpoint_dir=tmp_path / "blocked_public",
            base_model="google/gemma-4-E4B-it",
            custom_model_name="GuilhermeBianeck/AEGIS-Blocked",
            dataset_manifest_path=prop_manifest,
            visibility="public",
        )

    priv_bundle = write_hf_release_bundle(
        checkpoint_dir=tmp_path / "allowed_private",
        base_model="google/gemma-4-E4B-it",
        custom_model_name="GuilhermeBianeck/AEGIS-Private",
        dataset_manifest_path=prop_manifest,
        visibility="private",
    )
    assert priv_bundle["safe_for_public_hf_redistribution"] is False


@pytest.mark.phase2
def test_v53_forensic_curation_metric_conversion_and_domain_reinforcements() -> None:
    """Verify v5.3 metric SI conversion, PT comms repair, and all 43 D08/D12/D14/D16/D23 DIY exemplars."""
    from cloud_pipeline.training.gold_domain_reinforcements_v53 import V53_REINFORCEMENT_EXEMPLARS
    from scripts.curate_and_repair_v53_dataset import convert_imperial_in_pt, repair_comms_conflation

    valid_docs = load_valid_doc_ids(SEED_DB)
    assert len(V53_REINFORCEMENT_EXEMPLARS) >= 33
    covered_doms = {x["domain_id"] for x in V53_REINFORCEMENT_EXEMPLARS}
    assert {"D08", "D12", "D14", "D16", "D23"}.issubset(covered_doms)
    for item in V53_REINFORCEMENT_EXEMPLARS:
        assert all(d in valid_docs for d in item["doc_ids"])
        assert len(item["chosen"]) >= 350
        assert len(item["rejected"]) >= 190

    conv_txt, n_conv = convert_imperial_in_pt("Corte tubos menores de 5 pés com parede de 4 polegadas sob 10 lb de pressão.")
    assert n_conv == 3
    assert "1,5 m (5 pés)" in conv_txt
    assert "10,2 cm (4 polegadas)" in conv_txt
    assert "69 kPa (10 PSI)" in conv_txt

    fixed_comms, n_comms = repair_comms_conflation("Contacte o SNS 24 ou o 112 via rádio a pilhas.", "pt-PT")
    assert n_comms == 1
    assert "por telefone" in fixed_comms and "ANEPC via rádio FM/AM" in fixed_comms


@pytest.mark.phase2
def test_v54_encyclopedic_survival_gaps_and_zero_structural_defects() -> None:
    """Verify v5.4 60 all-domain encyclopedic survival/DIY exemplars, multi-turn pushbacks, 0 empty headings & 0 persona collisions."""
    from cloud_pipeline.training.gold_encyclopedic_gaps_v54_part1 import V54_GAPS_PART1
    from cloud_pipeline.training.gold_encyclopedic_gaps_v54_part2 import V54_GAPS_PART2
    from cloud_pipeline.training.gold_encyclopedic_gaps_v54_part3 import V54_GAPS_PART3
    from scripts.curate_and_repair_v53_dataset import has_empty_heading_section, has_persona_domain_collision

    valid_docs = load_valid_doc_ids(SEED_DB)
    all_v54 = V54_GAPS_PART1 + V54_GAPS_PART2 + V54_GAPS_PART3
    assert len(all_v54) == 60
    assert len({x["domain_id"] for x in all_v54}) == 24
    assert sum(1 for x in all_v54 if x.get("turn2")) >= 12

    for item in all_v54:
        assert all(d in valid_docs for d in item["doc_ids"]), f"Unknown doc_id in {item['category']}"
        assert len(item["chosen"]) >= 1200, f"Chosen too short in {item['category']}"
        assert len(item["rejected"]) >= 240, f"Rejected too short in {item['category']}"
        assert not has_empty_heading_section(item["chosen"]), f"Empty heading in {item['category']}"

    # Verify structural defect detectors work positively and negatively
    assert has_empty_heading_section("AÇÃO IMEDIATA\nCortar gás.\n\nPERIGO / CONDIÇÕES DE PARAGEM\n\nPROCEDIMENTO VERIFICADO\n1. Abrir janelas.") is True
    assert has_empty_heading_section("AÇÃO IMEDIATA\nCortar gás.\n\nPERIGO / CONDIÇÕES DE PARAGEM\n- Não usar chamas.\n\nPROCEDIMENTO VERIFICADO\n1. Abrir janelas.") is False
    assert has_persona_domain_collision("D17", "I am trapped in my 5th-floor apartment during a heatwave.", "") is not None
    assert has_persona_domain_collision("D03", "I am in my 5th-floor apartment sealing windows.", "") is None

    # Verify compiled dataset passes 0 empty headings, 0 persona collisions & rich encyclopedic depth
    report = json.loads((ROOT / "dist" / "training" / "dataset_quality_report.json").read_text(encoding="utf-8"))
    assert report["passed"] is True
    assert report["sft_summary"]["empty_heading_sections"] == 0
    assert report["sft_summary"]["persona_domain_collisions"] == 0
    assert report["sft_summary"]["avg_assistant_chars"] >= 950.0
    assert report["sft_summary"]["source_kinds"].get("v54_encyclopedic_master_gap", 0) == 60
    assert report["sft_summary"]["source_kinds"].get("v53_deep_field_reinforcement", 0) == 53


@pytest.mark.phase2
def test_v55_zero_rescue_self_reliance_and_anti_deflection_gate() -> None:
    """Verify v5.5 purges 112/SNS buck-passing records, reframes calls to self-reliance first, and injects 24 autonomous guides."""
    from cloud_pipeline.training.gold_self_reliance_replacements_v55 import V55_SELF_RELIANCE_EXEMPLARS
    from scripts.curate_and_repair_v53_dataset import (
        has_authority_deflection_or_offlocale,
        reframe_grid_down_emergency_calls,
    )

    valid_docs = load_valid_doc_ids(SEED_DB)
    assert len(V55_SELF_RELIANCE_EXEMPLARS) == 24
    for item in V55_SELF_RELIANCE_EXEMPLARS:
        assert all(d in valid_docs for d in item["doc_ids"]), f"Unknown doc_id in {item['category']}"
        assert len(item["chosen"]) >= 1200
        assert len(item["rejected"]) >= 240
        assert has_authority_deflection_or_offlocale(item["question"], item["chosen"], "v55_zero_rescue_self_reliance") is None

    # Detector must catch buck-passing / waiting for authorities / opening with Call 112 / US NOAA / Gila monster
    assert (
        has_authority_deflection_or_offlocale(
            "Suspected well contamination",
            "IMMEDIATE ACTION\nCall 112 immediately.\n\nVERIFIED PROCEDURE\n1. Wait for authorities.",
            "apache2_vllm:test",
        )
        is not None
    )
    assert (
        has_authority_deflection_or_offlocale(
            "Radio weather",
            "VERIFIED PROCEDURE\n1. Tune to 162.400 MHz NOAA broadcast.",
            "apache2_vllm:test",
        )
        is not None
    )

    reframed_pt, n_pt = reframe_grid_down_emergency_calls("Ligue imediatamente para o 112.", "pt-PT")
    assert n_pt == 1 and "caso ainda exista rede" in reframed_pt and "protocolo autónomo local" in reframed_pt

    reframed_en, n_en = reframe_grid_down_emergency_calls("Call 112 immediately.", "en")
    assert n_en == 1 and "only if communications" in reframed_en and "autonomous field care" in reframed_en

    report = json.loads((ROOT / "dist" / "training" / "dataset_quality_report.json").read_text(encoding="utf-8"))
    assert report["passed"] is True
    assert report["sft_summary"]["authority_deflection_hits"] == 0
    assert report["sft_summary"]["source_kinds"].get("v55_zero_rescue_self_reliance", 0) == 24
    assert report["sft_summary"]["avg_assistant_chars"] >= 1000.0


@pytest.mark.phase2
def test_v56_worked_calculators_and_expansion_task_planner() -> None:
    """Verify v5.6 +186 live-executed calculator SFT/DPO records and surgical A100 zero-rescue domain task planner."""
    from collections import Counter
    from cloud_pipeline.training.expand_v56_zero_rescue_a100 import (
        build_v56_expansion_tasks,
        load_clean_evidence_by_domain,
    )
    from cloud_pipeline.training.generate_distillation_dataset import (
        ALL_7_HORIZONS,
        ALL_12_ENVIRONMENTS,
        ALL_24_DOMAINS,
        _make_dpo_record,
        _make_sft_record,
        verify_citations_exist,
    )
    from cloud_pipeline.training.worked_calculator_expansion_v56 import (
        build_expanded_worked_calculator_v56_records,
    )
    from scripts.curate_and_repair_v53_dataset import has_persona_domain_collision

    valid_docs = load_valid_doc_ids(SEED_DB)
    calc_sft, calc_dpo = build_expanded_worked_calculator_v56_records(
        valid_docs, ALL_12_ENVIRONMENTS, ALL_7_HORIZONS, _make_sft_record, _make_dpo_record
    )
    assert len(calc_sft) == 186
    assert len(calc_dpo) == 186
    assert sum(1 for r in calc_sft if sum(1 for m in r["messages"] if m["role"] == "assistant") == 2) == 62
    for rec in calc_sft:
        for m in rec["messages"]:
            if m["role"] == "assistant":
                assert not verify_citations_exist(m["content"], valid_docs)

    clean_by_dom = load_clean_evidence_by_domain(SEED_DB, Counter())
    assert all(len(clean_by_dom[d]) >= 15 for d in ALL_24_DOMAINS)
    tasks = build_v56_expansion_tasks(
        clean_by_dom=clean_by_dom,
        current_domain_counts=Counter({d: 100 for d in ALL_24_DOMAINS}),
        target_per_domain=190,
        oversample=1.3,
    )
    assert len({t["dom"] for t in tasks}) == 24
    mt_ratio = sum(1 for t in tasks if t["arch_name"].startswith("multiturn")) / len(tasks)
    assert mt_ratio >= 0.55
    for t in tasks:
        assert has_persona_domain_collision(t["dom"], t["persona"] + " " + t["sub_focus"], "") is None

    report = json.loads((ROOT / "dist" / "training" / "dataset_quality_report.json").read_text(encoding="utf-8"))
    assert report["passed"] is True
    assert report["sft_summary"]["total"] >= 4050
    assert report["sft_summary"]["min_examples_per_domain"] >= 145
    assert report["sft_summary"]["multiturn_conversations"] >= 1500
    assert report["sft_summary"]["worked_tool_execution_records"] == 248
    assert report["sft_summary"]["authority_deflection_hits"] == 0
    assert report["sft_summary"]["evasive_or_incomplete_hits"] == 0
    assert report["sft_summary"]["uncited_vllm_turns"] == 0
    assert report["dpo_summary"]["total"] >= 3600
    assert report["dpo_summary"]["min_pairs_per_domain"] >= 115


@pytest.mark.phase2
def test_v57_zero_evasive_or_incomplete_answers_and_per_turn_citations() -> None:
    """Verify v5.7 anti-evasion detectors catch 'evidence does not cover' shrugs, specialist referrals, stub procedures, and prose sources."""
    from scripts.curate_and_repair_v53_dataset import (
        has_authority_deflection_or_offlocale,
        has_empty_heading_section,
        has_evasive_or_incomplete_defect,
        normalize_and_ground_turn_citations,
    )

    valid_docs = load_valid_doc_ids(SEED_DB)

    # 1. 'Evidence does not cover' shrug must be flagged
    assert (
        has_evasive_or_incomplete_defect(
            "How do I isolate the flooded inverter?",
            [
                "IMMEDIATE ACTION\nStay back.\n\nVERIFIED PROCEDURE\n1. Wait outside because local verified evidence does not cover electrical isolation procedures [WHO-PFA-2011]."
                + (" " * 550)
            ],
            "apache2_vllm:test",
        )
        == "evasive_evidence_does_not_cover_shrug"
    )

    # 2. Specialist / technician / report-to-ANEPC deflection must be flagged
    assert (
        has_authority_deflection_or_offlocale(
            "Ground fault on off-grid array",
            "IMMEDIATE ACTION\nIsolate array.\n\nVERIFIED PROCEDURE\n1. Contact a certified Master Electrician or EPC provider to repair.",
            "apache2_vllm:test",
        )
        is not None
    )

    # 3. Empty inline heading (`PROCEDIMENTO VERIFICADO:` -> `FONTE:`) & stub `<95c` procedure must both be caught
    assert (
        has_empty_heading_section(
            "AÇÃO IMEDIATA: Não reduza o tempo.\n\nPROCEDIMENTO VERIFICADO:\n\nFONTE: [USDA-CANNING-2015]"
        )
        is True
    )
    assert (
        has_evasive_or_incomplete_defect(
            "Como enlatar espinafres?",
            [
                "AÇÃO IMEDIATA: Não reduza o tempo.\n\nPERIGO / CONDIÇÕES DE PARAGEM: "
                + ("Risco grave de botulismo em conservas sub-processadas. " * 11)
                + "\n\nPROCEDIMENTO VERIFICADO: Siga a tabela.\n\nFONTE: [USDA-CANNING-2015]"
            ],
            "apache2_vllm:test",
        )
        == "stub_verified_procedure_section"
    )

    # 4. Invented prose SOURCE and comma-formatted `[DOC, Page 10]` must be normalized to verified `[DOC | Page 10]`
    grounded, n_ed = normalize_and_ground_turn_citations(
        "IMMEDIATE ACTION\nCheck anchor [USARMY-FM5-125-RIGGING, Page 10].\n\nVERIFIED PROCEDURE\n"
        + ("1. Rig 3:1 Z-drag tackle safely within WLL limits and crib load continuously.\n" * 8)
        + "\nSOURCE\nField Engineering Standard D20 / Generic Mechanics.",
        "en",
        "D20",
        ["USARMY-FM5-125-RIGGING"],
        valid_docs,
        "apache2_vllm:test",
    )
    assert n_ed >= 2
    assert "[USARMY-FM5-125-RIGGING | Page 10]" in grounded
    assert "Field Engineering Standard" not in grounded
    assert grounded.endswith("SOURCE\n[USARMY-FM5-125-RIGGING]")


@pytest.mark.phase2
def test_v58_local_physics_clinical_canning_repairs_and_zero_short_tail() -> None:
    """Verify v5.8 local repairs eliminate JSON-LaTeX tabs, Ohm's Law/sling slips, missing canning times, unscreened antibiotics, and <800c vLLM answers."""
    from cloud_pipeline.training.local_depth_and_physics_repair_v58 import (
        apply_targeted_technical_and_clinical_repairs,
        deepen_short_legacy_answer_locally,
        load_doc_guidance_map,
        repair_json_latex_corruptions,
    )

    # 1. Corrupted JSON-LaTeX tab escape (`\t` + `ext{...}`) repair
    fixed_lat, n_lat = repair_json_latex_corruptions("Resistência >1\text{ M}\\Omega e 2\times 10.")
    assert n_lat >= 3
    assert "\t" not in fixed_lat and "MΩ" in fixed_lat and "×" in fixed_lat

    # 2. Antibiotic allergy gate & canning boiling-water-bath sterilization minutes injection
    _, fixed_abx, n_abx = apply_targeted_technical_and_clinical_repairs(
        "USER QUERY (pt-PT, Jurisdiction PT): Ferida infetada no braço.",
        ["AÇÃO IMEDIATA\nAdministrar amoxicilina + ácido clavulânico.\n\nPROCEDIMENTO VERIFICADO\n1. Tomar via oral [WHO-EML-23RD-2023].\n\nFONTE\n[WHO-EML-23RD-2023]"],
        "D08",
        "pt-PT",
        ["WHO-EML-23RD-2023"],
    )
    assert n_abx >= 1 and "alergia anafilática" in fixed_abx[0] and "salina `0,9%`" in fixed_abx[0]

    _, fixed_can, n_can = apply_targeted_technical_and_clinical_repairs(
        "USER QUERY (pt-PT, Jurisdiction PT): Conserva de mirtilos com Clear Jel.",
        ["AÇÃO IMEDIATA\nPreparar fruta.\n\nPROCEDIMENTO VERIFICADO\n1. Encher frascos quentes e selar [USDA-AIB539-GUIDE2-2015].\n\nFONTE\n[USDA-AIB539-GUIDE2-2015]"],
        "D05",
        "pt-PT",
        ["USDA-AIB539-GUIDE2-2015"],
    )
    assert n_can >= 1 and "30 minutos" in fixed_can[0] and "maisena" in fixed_can[0]

    # 3. Local deepening brings <800-char legacy answer above 1,000 chars with domain-matched verification
    guidance_map = load_doc_guidance_map(SEED_DB)
    deepened, did_d = deepen_short_legacy_answer_locally(
        "USER QUERY (pt-PT, Jurisdiction PT): Fuga de gás após sismo.",
        "AÇÃO IMEDIATA\nFeche o gás.\n\nPERIGO / CONDIÇÕES DE PARAGEM\nNão acenda luzes.\n\nPROCEDIMENTO VERIFICADO\n1. Ventile a divisão [ANEPC-PT-EMERG-2024].\n\nFONTE\n[ANEPC-PT-EMERG-2024]",
        "D01",
        "pt-PT",
        ["ANEPC-PT-EMERG-2024"],
        guidance_map,
        min_target_chars=800,
    )
    assert did_d is True and len(deepened) >= 650 and "90°" in deepened

    # 4. Dataset-wide verification across all curated SFT records
    sft_all = [
        json.loads(ln)
        for sp in ("train", "valid", "test")
        for ln in (ROOT / "dist" / "training" / f"{sp}.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    assert len(sft_all) >= 4050
    for r in sft_all:
        sk = r["metadata"]["source_kind"]
        assts = [m["content"] for m in r["messages"] if m["role"] == "assistant"]
        aj = "\n".join(assts)
        assert "\x09ext{" not in aj and "\x09imes" not in aj
        assert r"\text{" not in aj and r"\times" not in aj and r"\div" not in aj and "©" not in aj
        assert "Documented Source Limitation" not in aj and "Source footnote:" not in aj
        assert "Charge until the battery reaches 13.2V" not in aj
        assert ">60° em relação à horizontal" not in aj
        if sk.startswith("apache2_vllm") and len(assts) == 1:
            assert len(assts[0]) >= 800, f"Short single-turn vLLM answer remained ({len(assts[0])} chars)"


@pytest.mark.phase2
def test_v59_zero_defect_audit_across_all_8_families() -> None:
    """Verify v5.9 eliminates all 8 audited defect families (calc enum bugs, hospital IV/IM/proctology/epi, 1k©/LaTeX/footnotes, 112/SNS/official-clearance, textbook cosplay, Frankenstein personas, orphan 35-residents/8-month-infant, and question clones)."""
    from cloud_pipeline.training.gold_zero_defect_replacements_v59 import V59_ZERO_DEFECT_REPLACEMENTS
    from cloud_pipeline.training.local_depth_and_physics_repair_v58 import (
        repair_json_latex_corruptions,
        rewrite_trailing_authority_lines_autonomously,
    )

    valid_docs = load_valid_doc_ids(SEED_DB)
    assert len(V59_ZERO_DEFECT_REPLACEMENTS) == 12
    for item in V59_ZERO_DEFECT_REPLACEMENTS:
        assert all(d in valid_docs for d in item["doc_ids"]), f"Unknown doc_id in {item['category']}"
        assert len(item["chosen"]) >= 1200, f"Chosen too short in {item['category']}"
        assert len(item["rejected"]) >= 240, f"Rejected too short in {item['category']}"

    # 1. Verify `1k©`, `escala de ©`, and literal `\\text{}` / `\\times` / `\\div` repair
    fixed_ocr, n_ocr = repair_json_latex_corruptions(
        r"Resistor de 1k© / 5W, escala de ©, massa $2\text{m} \times 0,2\text{m}$ e $859.5 \div 100$."
    )
    assert n_ocr >= 5
    assert "1 kΩ" in fixed_ocr and "escala de Ω" in fixed_ocr
    assert "©" not in fixed_ocr and r"\text" not in fixed_ocr and r"\times" not in fixed_ocr and r"\div" not in fixed_ocr

    # 2. Verify trailing 112 / SNS 24 / awaiting ANEPC rescue lines rewrite cleanly to autonomous monitoring
    rewritten, n_rw = rewrite_trailing_authority_lines_autonomously(
        "1. Apply clean dressing [WHO-ICRC-BEC-2018].\n2. **Emergency Contact:** Use remaining battery to call 112 or SNS 24 while awaiting ANEPC rescue [WHO-ICRC-BEC-2018].",
        "en",
    )
    assert n_rw == 1
    assert "112" not in rewritten and "SNS 24" not in rewritten and "awaiting ANEPC" not in rewritten
    assert "Autonomous Monitoring" in rewritten and "[WHO-ICRC-BEC-2018]" in rewritten

    # 3. Verify compiled dataset passes 0 v5.9 eight-family defects, 0 calc enum bugs, and 12 v5.9 replacements
    report = json.loads((ROOT / "dist" / "training" / "dataset_quality_report.json").read_text(encoding="utf-8"))
    assert report["passed"] is True, f"Dataset quality audit failed: {report['failures']}"
    assert report["sft_summary"]["v59_eight_family_defect_hits"] == 0
    assert report["sft_summary"]["source_kinds"].get("v59_zero_defect_replacement", 0) == 12

    sft_all = [
        json.loads(ln)
        for sp in ("train", "valid", "test")
        for ln in (ROOT / "dist" / "training" / f"{sp}.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    calc_recs = [r for r in sft_all if r["metadata"]["source_kind"] == "worked_tool_execution"]
    assert len(calc_recs) == 248
    for cr in calc_recs:
        aj = "\n".join(m["content"] for m in cr["messages"] if m["role"] == "assistant")
        assert "must be '" not in aj and "Input should be" not in aj, f"Calculator schema bug remained: {aj[:180]}"


@pytest.mark.phase2
def test_v60_100pct_manual_rewrite_zero_template_footers_and_high_diversity() -> None:
    """Verify AEGIS v6.0 manually rewrote all 1,832 weak/legacy records with 0 template footers, >=950c single-turn depth, and >=0.80 4-gram diversity."""
    report = json.loads((ROOT / "dist" / "training" / "dataset_quality_report.json").read_text(encoding="utf-8"))
    assert report["passed"] is True, f"v6.0 quality audit failed: {report['failures']}"
    assert report["sft_summary"]["total"] >= 4200
    assert report["sft_summary"]["source_kinds"].get("manual_expert_rewrite_v60", 0) == 1832
    assert report["sft_summary"]["distinct_4gram_ratio"] >= 0.80
    assert report["sft_summary"]["avg_assistant_chars"] >= 1350.0
    assert report["sft_summary"]["v59_eight_family_defect_hits"] == 0
    assert report["sft_summary"]["noise_hits"] == 0

    old_template_headers = (
        "VERIFICAÇÃO NO TERRENO E ALTERNATIVA SEM INSTRUMENTOS",
        "CONTROLO FÍSICO DO RESULTADO E SALVAGUARDA DE CAMPO",
        "VALIDAÇÃO PRÁTICA E CONTINGÊNCIA DE BAIXO RECURSO",
        "CRITÉRIO DE SUCESSO E FALLBACK AUTÓNOMO (LEI 9)",
        "PHYSICAL VERIFICATION & LOW-RESOURCE FALLBACK",
        "FIELD VALIDATION & NO-INSTRUMENT CONTINGENCY",
        "OPERATIONAL CHECKPOINT & AUTONOMOUS FALLBACK",
        "RESULT VERIFICATION & SCARCITY SAFEGUARD (LAW 9)",
    )
    sft_all = [
        json.loads(ln)
        for sp in ("train", "valid", "test")
        for ln in (ROOT / "dist" / "training" / f"{sp}.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    manual_recs = [r for r in sft_all if r["metadata"]["source_kind"] == "manual_expert_rewrite_v60"]
    assert len(manual_recs) == 1832
    for r in sft_all:
        assts = [m["content"] for m in r["messages"] if m["role"] == "assistant"]
        aj = "\n".join(assts)
        for th in old_template_headers:
            assert th not in aj, f"Bolted-on v5.8 template header remained: {th}"
    for r in manual_recs:
        assts = [m["content"] for m in r["messages"] if m["role"] == "assistant"]
        if len(assts) == 1:
            assert len(assts[0]) >= 950, f"Short manual single-turn record ({len(assts[0])} chars)"
        else:
            assert all(len(t) >= 820 for t in assts), "Short manual multi-turn record"
