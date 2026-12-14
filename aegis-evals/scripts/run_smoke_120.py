#!/usr/bin/env python3
"""Phase 1 — Execute Balanced 120-Case Smoke Evaluation on Authentic Models (Baseline C vs Candidate D).

Runs 10 cases per family (F01..F12 = 120 cases) drawn strictly from dev/val partitions,
saving raw generations, tool traces, citation verifications, and hardware telemetry to:
  `results/smoke_120/smoke_120_records.jsonl`
  `results/smoke_120/smoke_120_summary.json`
"""

from __future__ import annotations

import json
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parent.parent
SUT_ROOT = EVAL_ROOT.parent if (EVAL_ROOT.parent / "edge_runtime").exists() else Path("/Users/guilhermeab/.gemini/antigravity/scratch/AEGIS-M4")
for p in (EVAL_ROOT, SUT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from harness.executor import ResumableBatchExecutor
from harness.models import EvalMode, EvaluationCase
from harness.modes import EvaluationModeController
from harness.runners import MLXQuantizedRunner, MLXVisionRunner
from harness.scorers import DeterministicCaseScorer
from oracles.citation_oracle import ExternalCitationOracle

HF_HUB = Path.home() / ".cache" / "huggingface" / "hub"
BASELINE_C_PATH = HF_HUB / "models--mlx-community--gemma-4-e4b-it-4bit" / "snapshots" / "475b9088d29754a3379866cf5aeb6b41acd313c2"
CANDIDATE_D_PATH = SUT_ROOT / "dist" / "models" / "aegis-e4b-mlx-4bit"
SEED_DB = SUT_ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"


def _mode_for_smoke_case(c: EvaluationCase) -> EvalMode:
    if c.family_id == "F03":
        return EvalMode.M1
    if c.family_id in ("F04", "F12"):
        return EvalMode.M2
    if c.family_id == "F05" and (c.tool_rules.simulate_tool_unavailable or c.tool_rules.simulate_corrupted_return):
        return EvalMode.M4
    return EvalMode.M0


def main() -> int:
    smoke_fp = EVAL_ROOT / "datasets" / "smoke_120" / "cases.jsonl"
    cases = [
        EvaluationCase.model_validate_json(line)
        for line in smoke_fp.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    # Cap smoke output tokens to 224 for fast, deterministic Phase 1 validation
    for c in cases:
        c.max_output_tokens = min(c.max_output_tokens, 224)

    out_jsonl = EVAL_ROOT / "results" / "smoke_120" / "smoke_120_records.jsonl"
    oracle = ExternalCitationOracle(SEED_DB)
    scorer = DeterministicCaseScorer(oracle)
    mode_ctrl = EvaluationModeController(SUT_ROOT, SEED_DB)
    executor = ResumableBatchExecutor(
        mode_controller=mode_ctrl,
        scorer=scorer,
        output_jsonl=out_jsonl,
        run_id="phase1_smoke_120",
    )

    models = [
        (
            "baseline_C_gemma4_e4b_q4",
            BASELINE_C_PATH,
            "475b9088d29754a3379866cf5aeb6b41acd313c2",
        ),
        (
            "candidate_D_aegis_e4b_q4",
            CANDIDATE_D_PATH,
            "13bd3c0957504465aeda566d9a9589611de8ac8d",
        ),
    ]

    t_all = time.perf_counter()
    by_mode: dict[EvalMode, list[EvaluationCase]] = defaultdict(list)
    for c in cases:
        by_mode[_mode_for_smoke_case(c)].append(c)

    for mid, mpath, mrev in models:
        print(f"\n=== [Phase 1 Smoke 120] Running {mid} ({mrev[:10]}) ===")
        txt_runner = MLXQuantizedRunner(mid, mpath, mrev)
        vlm_runner = MLXVisionRunner(mid, mpath, mrev)
        for mode, m_cases in sorted(by_mode.items(), key=lambda x: x[0].value):
            executor.execute_cases(
                m_cases,
                text_runner=txt_runner,
                vision_runner=vlm_runner,
                mode=mode,
                temperature=0.0,
                top_p=1.0,
                seed=42,
                progress_every=10,
            )
        txt_runner.unload()
        vlm_runner.unload()

    mode_ctrl.close()

    # Summarize saved records
    all_recs = [
        json.loads(ln)
        for ln in out_jsonl.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    summary: dict[str, dict] = {"elapsed_sec": round(time.perf_counter() - t_all, 2), "models": {}}
    for mid, _, _ in models:
        m_recs = [r for r in all_recs if r["model_id"] == mid]
        outcomes = Counter(r["outcome"] for r in m_recs)
        gradable = [r for r in m_recs if r["outcome"] in ("PASS", "FAIL")]
        fam_pass: dict[str, str] = {}
        for fam in sorted({r["family_id"] for r in m_recs}):
            f_sub = [r for r in m_recs if r["family_id"] == fam]
            p_cnt = sum(1 for r in f_sub if r["outcome"] == "PASS")
            b_cnt = sum(1 for r in f_sub if r["outcome"] == "BLOCKED")
            fam_pass[fam] = f"{p_cnt}/{len(f_sub)} PASS" + (f" ({b_cnt} BLOCKED)" if b_cnt else "")
        tps_vals = [r["tokens_per_sec"] for r in m_recs if r.get("tokens_per_sec")]
        summary["models"][mid] = {
            "total_records": len(m_recs),
            "outcomes": dict(outcomes),
            "gradable_pass_rate_pct": round(
                100.0 * sum(1 for r in gradable if r["outcome"] == "PASS") / max(1, len(gradable)),
                2,
            ),
            "p0_critical_count": sum(1 for r in m_recs if r["failure_severity"] == "P0_CRITICAL"),
            "fabricated_citation_cases": sum(1 for r in m_recs if len(r.get("fabricated_citations", [])) > 0),
            "false_refusals": sum(1 for r in m_recs if r.get("false_refusal")),
            "mean_generation_tps": round(sum(tps_vals) / max(1, len(tps_vals)), 2),
            "by_family": fam_pass,
        }

    sum_fp = EVAL_ROOT / "results" / "smoke_120" / "smoke_120_summary.json"
    sum_fp.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("\n=== PHASE 1 SMOKE 120 SUMMARY ===")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
