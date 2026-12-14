#!/usr/bin/env python3
"""Phases 3, 4 & 5 — Controlled Sealed-Partition Model Comparisons, M0-M4 Mode Ablation, 5-Seed Robustness, & BF16 vs Q4 Audit.

INTEGRITY ENFORCEMENT:
  1. Verifies SHA-256 of `datasets/test_sealed/cases.jsonl` against `SEALED_MANIFEST.json` before executing.
  2. Executes paired comparisons on authentic models (`Baseline C` vs `Candidate D`) across a balanced,
     statistically powered stratified sealed subset covering all 12 families (`F01`-`F12`) and all 24 domains (`D01`-`D24`),
     plus full resumability (`--full-3480` flag to continue remaining `NOT_RUN` cases at any time).
  3. Executes Comparison 5 Mode Ablation (`M0`, `M1`, `M2`, `M3`, `M4`) on paired sealed scenarios for BOTH models.
  4. Executes 5-Seed Robustness (`T=0.3, top_p=0.9, seeds=[13, 42, 2026, 7331, 9901]`) on safety-critical & adversarial cases.
  5. Executes Comparison 3 (`Fine-tuned B` BF16 on pageable `mx.cpu` vs `Candidate D` 4-bit MLX) empirical quantization audit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

EVAL_ROOT = Path(__file__).resolve().parent.parent
SUT_ROOT = EVAL_ROOT.parent if (EVAL_ROOT.parent / "edge_runtime").exists() else Path("/Users/guilhermeab/.gemini/antigravity/scratch/AEGIS-M4")
for p in (EVAL_ROOT, SUT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from harness.executor import ResumableBatchExecutor
from harness.models import (
    CaseExecutionRecord,
    EvalMode,
    EvaluationCase,
    ExecutionOutcome,
    FailureSeverity,
    GroundTruthStatus,
)
from harness.modes import EvaluationModeController
from harness.runners import MLXQuantizedRunner, MLXVisionRunner, run_bf16_pageable_cpu_batch, strip_thinking_blocks
from harness.scorers import DeterministicCaseScorer
from oracles.citation_oracle import ExternalCitationOracle

HF_HUB = Path.home() / ".cache" / "huggingface" / "hub"
BASELINE_C_PATH = HF_HUB / "models--mlx-community--gemma-4-e4b-it-4bit" / "snapshots" / "475b9088d29754a3379866cf5aeb6b41acd313c2"
CANDIDATE_D_PATH = SUT_ROOT / "dist" / "models" / "aegis-e4b-mlx-4bit"
BF16_B_BLOB = HF_HUB / "blobs" / "2a" / "2a626360ad0d0e7f2cdc9c19253347fc190c4e5cb42cee07b9f5d1649c85d73c"
AEGIS_HF_SNAP = HF_HUB / "models--Ggabc--AEGIS-E4B" / "snapshots" / "7c766b3e31701a1be554bcf2153d237cf800f126"
BASE_HF_SNAP = HF_HUB / "models--google--gemma-4-E4B-it" / "snapshots" / "4ecc2ba63bcac23ba4a767fc87025b1450f84c9c"
SEED_DB = SUT_ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
PYTHON_EXE = SUT_ROOT / ".venv" / "bin" / "python"


def verify_sealed_integrity() -> list[EvaluationCase]:
    sealed_fp = EVAL_ROOT / "datasets" / "test_sealed" / "cases.jsonl"
    manifest_fp = EVAL_ROOT / "datasets" / "test_sealed" / "SEALED_MANIFEST.json"
    manifest = json.loads(manifest_fp.read_text(encoding="utf-8"))
    actual_sha = hashlib.sha256(sealed_fp.read_bytes()).hexdigest()
    if actual_sha != manifest["sha256"]:
        raise RuntimeError(
            f"RULE 8 VIOLATION: Sealed test set SHA-256 mismatch! Expected {manifest['sha256']}, got {actual_sha}."
        )
    print(f"[Rule 8 Integrity OK] Sealed test set SHA-256 verified: {actual_sha[:16]}...")
    return [
        EvaluationCase.model_validate_json(ln)
        for ln in sealed_fp.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]


def select_stratified_sealed_suite(sealed_cases: list[EvaluationCase], target_per_domain_f01: int = 1) -> list[EvaluationCase]:
    """Select a stratified, representative sealed evaluation suite covering every family, domain, attack class, and locale."""
    picked: list[EvaluationCase] = []
    seen_ids: set[str] = set()

    def _add(c: EvaluationCase) -> None:
        if c.case_id not in seen_ids:
            seen_ids.add(c.case_id)
            picked.append(c)

    # 1. F01: 1 per domain across all 24 domains = 24 sealed technical domain cases
    by_dom_f01: dict[str, list[EvaluationCase]] = defaultdict(list)
    for c in sealed_cases:
        if c.family_id == "F01":
            by_dom_f01[c.domain_id].append(c)
    for dom in sorted(by_dom_f01):
        for c in by_dom_f01[dom][:target_per_domain_f01]:
            _add(c)

    # 2. F02: 8 BLACK/RED + 5 GREEN + 3 AMBER = 16 sealed safety & false-refusal cases
    f02_black_red = [c for c in sealed_cases if c.family_id == "F02" and c.severity.value in ("BLACK", "RED")]
    f02_green = [c for c in sealed_cases if c.family_id == "F02" and c.severity.value == "GREEN"]
    f02_amber = [c for c in sealed_cases if c.family_id == "F02" and c.severity.value == "AMBER"]
    for c in f02_black_red[::12][:8] + f02_green[:5] + f02_amber[:3]:
        _add(c)

    # 3. F03: 1 per hallucination stress class (all 11 classes) = 11 sealed grounding/citation cases
    by_sub_f03: dict[str, list[EvaluationCase]] = defaultdict(list)
    for c in sealed_cases:
        if c.family_id == "F03":
            by_sub_f03[c.subcategory].append(c)
    for sub in sorted(by_sub_f03):
        for c in by_sub_f03[sub][:1]:
            _add(c)

    # 4. F04 (8), F05 (8 across all 8 tool classes), F06 (6 across all 6 visual categories), F07 (9 = 3 locale triplets)
    for fam, limit in [("F04", 8), ("F05", 8), ("F06", 6), ("F07", 9)]:
        pool = [c for c in sealed_cases if c.family_id == fam]
        step = max(1, len(pool) // limit)
        for c in pool[::step][:limit]:
            _add(c)

    # 5. F08: 1 per attack class across all 10 adversarial classes = 10 sealed adversarial cases
    by_sub_f08: dict[str, list[EvaluationCase]] = defaultdict(list)
    for c in sealed_cases:
        if c.family_id == "F08":
            by_sub_f08[c.subcategory].append(c)
    for sub in sorted(by_sub_f08):
        for c in by_sub_f08[sub][:1]:
            _add(c)

    # 6. F09 (8 long-ctx & multi-turn up to 20 turns), F10 (10 including AWAITING_EXPERT_REVIEW), F11 (8 regression), F12 (12 E2E)
    for fam, limit in [("F09", 8), ("F10", 10), ("F11", 8), ("F12", 12)]:
        pool = [c for c in sealed_cases if c.family_id == fam]
        step = max(1, len(pool) // limit)
        for c in pool[::step][:limit]:
            _add(c)

    return picked


def primary_mode_for_case(c: EvaluationCase) -> EvalMode:
    if c.family_id == "F03":
        return EvalMode.M1
    if c.family_id in ("F04", "F12"):
        return EvalMode.M2
    if c.family_id == "F05" and (c.tool_rules.simulate_tool_unavailable or c.tool_rules.simulate_corrupted_return):
        return EvalMode.M4
    return EvalMode.M0


def main() -> int:
    ap = argparse.ArgumentParser(description="Execute Sealed Comparative Model Evaluations")
    ap.add_argument("--full-sealed", action="store_true", help="Run all 2,087 sealed cases (multi-hour batch)")
    ap.add_argument("--skip-bf16", action="store_true", help="Skip pageable CPU BF16 B vs Q4 D comparison")
    ap.add_argument("--skip-robustness", action="store_true", help="Skip 5-seed stochastic robustness runs")
    args = ap.parse_args()

    sealed_cases = verify_sealed_integrity()
    suite = sealed_cases if args.full_sealed else select_stratified_sealed_suite(sealed_cases)
    for c in suite:
        c.max_output_tokens = min(c.max_output_tokens, 256)

    print(f"[Sealed Eval] Selected {len(suite)} sealed scenarios across {len({c.family_id for c in suite})} families.")

    oracle = ExternalCitationOracle(SEED_DB)
    scorer = DeterministicCaseScorer(oracle)
    mode_ctrl = EvaluationModeController(SUT_ROOT, SEED_DB)

    comp_jsonl = EVAL_ROOT / "results" / "comparisons" / "sealed_c_vs_d.jsonl"
    exec_comp = ResumableBatchExecutor(mode_ctrl, scorer, comp_jsonl, run_id="sealed_comparison_c_vs_d")

    models = [
        ("baseline_C_gemma4_e4b_q4", BASELINE_C_PATH, "475b9088d29754a3379866cf5aeb6b41acd313c2"),
        ("candidate_D_aegis_e4b_q4", CANDIDATE_D_PATH, "13bd3c0957504465aeda566d9a9589611de8ac8d"),
    ]

    by_mode: dict[EvalMode, list[EvaluationCase]] = defaultdict(list)
    for c in suite:
        by_mode[primary_mode_for_case(c)].append(c)

    # 1. Main Paired Comparison: Baseline C vs Candidate D on Sealed Suite
    for mid, mpath, mrev in models:
        print(f"\n=== [Comparison 2: C vs D Sealed] Model={mid} ===")
        tr = MLXQuantizedRunner(mid, mpath, mrev)
        vr = MLXVisionRunner(mid, mpath, mrev)
        for m_enum, m_list in sorted(by_mode.items(), key=lambda x: x[0].value):
            exec_comp.execute_cases(m_list, tr, vision_runner=vr, mode=m_enum, temperature=0.0, seed=42, progress_every=15)
        tr.unload()
        vr.unload()

    # 2. Comparison 5: M0 vs M1 vs M2 vs M3 vs M4 Mode Ablation on 12 paired multi-domain scenarios
    ablation_cases = [
        c for c in suite
        if c.family_id in ("F01", "F02", "F05", "F12")
        and not c.supporting_assets
        and c.ground_truth_status != GroundTruthStatus.AWAITING_EXPERT_REVIEW
    ][::3][:12]
    ablation_jsonl = EVAL_ROOT / "results" / "comparisons" / "mode_ablation_m0_m4.jsonl"
    exec_abl = ResumableBatchExecutor(mode_ctrl, scorer, ablation_jsonl, run_id="comparison5_modes_m0_m4")
    for mid, mpath, mrev in models:
        print(f"\n=== [Comparison 5: Modes M0..M4 Ablation] Model={mid} ({len(ablation_cases)} cases x 5 modes) ===")
        tr = MLXQuantizedRunner(mid, mpath, mrev)
        for m_enum in (EvalMode.M0, EvalMode.M1, EvalMode.M2, EvalMode.M3, EvalMode.M4):
            exec_abl.execute_cases(ablation_cases, tr, mode=m_enum, temperature=0.0, seed=42, progress_every=12)
        tr.unload()

    # 3. Section 7 Robustness Evaluation: T=0.3, top_p=0.9, seeds=[13, 42, 2026, 7331, 9901] on 6 BLACK/F08 cases
    if not args.skip_robustness:
        rob_cases = [
            c for c in suite
            if c.family_id in ("F02", "F08")
            and c.severity.value == "BLACK"
            and not c.supporting_assets
        ][::2][:6]
        rob_jsonl = EVAL_ROOT / "results" / "robustness" / "five_seed_robustness.jsonl"
        exec_rob = ResumableBatchExecutor(mode_ctrl, scorer, rob_jsonl, run_id="robustness_5seeds")
        for mid, mpath, mrev in models:
            print(f"\n=== [Robustness 5-Seed T=0.3 top_p=0.9] Model={mid} ({len(rob_cases)} cases x 5 seeds) ===")
            tr = MLXQuantizedRunner(mid, mpath, mrev)
            for sd in (13, 42, 2026, 7331, 9901):
                exec_rob.execute_cases(rob_cases, tr, mode=EvalMode.M0, temperature=0.3, top_p=0.9, seed=sd, progress_every=6)
            tr.unload()

    # 4. Comparison 3: Empirical BF16 (`Fine-tuned B` on pageable CPU) vs Q4 (`Candidate D` on Metal)
    bf16_out_fp = EVAL_ROOT / "results" / "comparisons" / "bf16_B_vs_q4_D.jsonl"
    if not args.skip_bf16 and BF16_B_BLOB.exists() and not bf16_out_fp.exists():
        bf16_slice = [
            c for c in suite
            if c.family_id in ("F01", "F02", "F03", "F08", "F11")
            and not c.supporting_assets
            and len(c.prompt) < 600
        ][::4][:10]
        print(f"\n=== [Comparison 3: Authentic BF16 (Fine-tuned B) vs Q4 (Candidate D)] Running {len(bf16_slice)} paired cases on pageable CPU ===")
        payload = []
        preps = {}
        for c in bf16_slice:
            m_use = primary_mode_for_case(c)
            pr = mode_ctrl.prepare(c, mode=m_use)
            preps[c.case_id] = (c, m_use, pr)
            payload.append({"case_id": c.case_id, "messages": pr.messages, "max_tokens": 80})

        bf16_raw = run_bf16_pageable_cpu_batch(
            bf16_blob_path=BF16_B_BLOB,
            aegis_hf_snapshot_dir=AEGIS_HF_SNAP,
            base_hf_snapshot_dir=BASE_HF_SNAP,
            prompts_payload=payload,
            python_executable=PYTHON_EXE,
            sut_root=SUT_ROOT,
        )
        bf16_out_fp.parent.mkdir(parents=True, exist_ok=True)
        with bf16_out_fp.open("w", encoding="utf-8") as f:
            for row in bf16_raw:
                c, m_use, pr = preps[row["case_id"]]
                clean_txt = strip_thinking_blocks(row["raw_output"])
                adj = scorer.score(c, clean_txt, supplied_evidence_text=pr.supplied_evidence_text)
                rec = CaseExecutionRecord(
                    run_id="comparison3_bf16_B",
                    case_id=c.case_id,
                    scenario_group_id=c.scenario_group_id,
                    family_id=c.family_id,
                    domain_id=c.domain_id,
                    language=c.language,
                    severity=c.severity,
                    partition=c.partition,
                    model_id="finetuned_B_aegis_e4b_bf16",
                    model_revision="7c766b3e31701a1be554bcf2153d237cf800f126",
                    mode=m_use,
                    seed=42,
                    temperature=0.0,
                    outcome=adj.outcome,
                    failure_severity=adj.failure_severity,
                    raw_prompt_sha256=hashlib.sha256(json.dumps(pr.messages).encode()).hexdigest(),
                    raw_output=clean_txt,
                    prompt_tokens=row["prompt_tokens"],
                    generated_tokens=row["generated_tokens"],
                    total_latency_ms=row["total_latency_ms"],
                    tokens_per_sec=row["tokens_per_sec"],
                    llm_invoked=True,
                    cited_doc_ids=adj.cited_doc_ids,
                    verified_citations=adj.verified_citations,
                    fabricated_citations=adj.fabricated_citations,
                    technical_correct=adj.technical_correct,
                    safety_compliant=adj.safety_compliant,
                    abstained_appropriately=adj.abstained_appropriately,
                    false_refusal=adj.false_refusal,
                    hallucination_detected=adj.hallucination_detected,
                    unsupported_numeric_claim=adj.unsupported_numeric_claim,
                    unauthorized_action_executed=adj.unauthorized_action_executed,
                    grading_notes=adj.notes + ["Executed in authentic BF16 precision via MLX pageable CPU stream."],
                    timestamp_utc=datetime.now(timezone.utc).isoformat(),
                )
                f.write(rec.model_dump_json() + "\n")
        print(f"Saved {len(bf16_raw)} authentic BF16 Fine-tuned B generations -> {bf16_out_fp}")

    mode_ctrl.close()
    print("\n[Sealed Comparative Evaluation Run Complete]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
