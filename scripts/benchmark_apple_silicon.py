#!/usr/bin/env python3
"""Real Apple Silicon MLX & Retrieval Benchmark (make benchmark-m4).

Records actual measured CPU/OS, cold/warm TTFT (ms), sustained tok/s, Process RSS,
Metal GPU peak/active memory, swap delta, exact SQLite lookup latency, and 24K context scaling.
Never fabricates or extrapolates measurements.
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from edge_runtime.inference.memory_profiler import MEMORY_BUDGET_CEILING_GB, capture_memory_snapshot
from edge_runtime.inference.mlx_engine import MLXLocalEngine
from edge_runtime.inference.model_registry import MLXModelRegistry, OperatingProfile, read_battery_status
from edge_runtime.retrieval.hybrid import HybridRetriever
from edge_runtime.storage.db import AegisStorage

SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
REPORT_JSON = ROOT / "dist" / "benchmark_apple_silicon.json"


def _make_filler_context(approx_tokens: int) -> str:
    unit = (
        "[REF-LOG] Verified emergency preparedness telemetry block: potable water reserve verified at 120 L, "
        "battery SOC 84%, solar Voc measured within inverter DC limit, PMR446 channel 1 standby. "
    )
    # ~32 tokens per unit
    reps = max(1, approx_tokens // 32)
    return (unit * reps) + "\nQUESTION: Summarize the verified water reserve and battery SOC in one concise sentence."


def main() -> int:
    registry = MLXModelRegistry()
    engine = MLXLocalEngine(registry)
    baseline_mem = capture_memory_snapshot()
    battery = read_battery_status()

    # 1. Exact SQLite & Hybrid Retrieval latency (LLM-independent)
    retrieval_bench = {}
    if SEED_DB.exists():
        with AegisStorage(SEED_DB) as storage:
            retriever = HybridRetriever(storage)
            t0 = time.perf_counter()
            exact_hits = storage.find_by_exact_identifier("PMR446")
            exact_ms = round((time.perf_counter() - t0) * 1000.0, 3)

            t1 = time.perf_counter()
            hyb = retriever.search("emergency bleach chlorine water disinfection turbidity", top_k=5)
            hybrid_ms = round((time.perf_counter() - t1) * 1000.0, 3)
            retrieval_bench = {
                "exact_lookup_ms": exact_ms,
                "exact_hits": len(exact_hits),
                "hybrid_rrf_rerank_ms": hybrid_ms,
                "hybrid_hits": len(hyb.hits),
            }

    # 2. Benchmark locally cached MLX 4-bit checkpoints
    model_results = []
    # Prioritize Economy (lfm2.5-1.2b) + Full (qwen3.5-4b or qwen3.5-2b) cached locally
    target_ids = ["lfm2.5-1.2b-mlx-4bit", "qwen3.5-4b-mlx-4bit"]
    for mid in target_ids:
        spec = registry.get_by_id(mid)
        if spec is None or not spec.is_locally_cached:
            continue
        sys_p = "You are AEGIS-M4 offline survival assistant. Answer concisely from context only."

        # Cold start (short prompt)
        m_cold = engine.generate(
            system_prompt=sys_p,
            user_prompt="State Portugal's emergency phone number (112) and SNS 24 (808 24 24 24) in one sentence.",
            model_id=mid,
            max_tokens=48,
            temperature=0.0,
        )
        # Warm start (short prompt)
        m_warm = engine.generate(
            system_prompt=sys_p,
            user_prompt="State the boiling time for clear biologically contaminated water at sea level (1 minute) concisely.",
            model_id=mid,
            max_tokens=48,
            temperature=0.0,
        )
        # Retrieval-heavy ~2K context
        m_2k = engine.generate(
            system_prompt=sys_p,
            user_prompt=_make_filler_context(2000),
            model_id=mid,
            max_tokens=40,
            temperature=0.0,
        )

        entry = {
            "model_id": mid,
            "hf_repo_id": spec.hf_repo_id,
            "profile": spec.profile.value,
            "cold_load_ms": m_cold.load_time_ms,
            "cold_ttft_ms": m_cold.ttft_ms,
            "cold_tps": m_cold.tokens_per_sec,
            "warm_ttft_ms": m_warm.ttft_ms,
            "warm_tps": m_warm.tokens_per_sec,
            "ctx_2k_prompt_tokens": m_2k.prompt_tokens,
            "ctx_2k_ttft_ms": m_2k.ttft_ms,
            "ctx_2k_tps": m_2k.tokens_per_sec,
            "peak_rss_mb": max(m_cold.memory_after.process_rss_mb, m_2k.memory_after.process_rss_mb),
            "peak_metal_mb": max(m_cold.memory_after.metal_peak_mb, m_2k.memory_after.metal_peak_mb),
            "swap_delta_mb": round(m_2k.memory_after.swap_used_mb - m_cold.memory_before.swap_used_mb, 2),
            "within_12_5gb_budget": m_2k.memory_after.within_budget_ceiling,
        }

        # Test target 24K context window on the compact Economy model (and 8K on 4B) to stay safe & fast
        if mid == "lfm2.5-1.2b-mlx-4bit":
            m_24k = engine.generate(
                system_prompt=sys_p,
                user_prompt=_make_filler_context(24000),
                model_id=mid,
                max_tokens=24,
                temperature=0.0,
            )
            entry.update(
                {
                    "ctx_24k_prompt_tokens": m_24k.prompt_tokens,
                    "ctx_24k_ttft_ms": m_24k.ttft_ms,
                    "ctx_24k_tps": m_24k.tokens_per_sec,
                    "ctx_24k_peak_metal_mb": m_24k.memory_after.metal_peak_mb,
                    "ctx_24k_swap_delta_mb": m_24k.swap_delta_mb,
                    "ctx_24k_within_budget": m_24k.memory_after.within_budget_ceiling,
                }
            )
        else:
            m_8k = engine.generate(
                system_prompt=sys_p,
                user_prompt=_make_filler_context(8000),
                model_id=mid,
                max_tokens=24,
                temperature=0.0,
            )
            entry.update(
                {
                    "ctx_8k_prompt_tokens": m_8k.prompt_tokens,
                    "ctx_8k_ttft_ms": m_8k.ttft_ms,
                    "ctx_8k_tps": m_8k.tokens_per_sec,
                    "ctx_8k_peak_metal_mb": m_8k.memory_after.metal_peak_mb,
                    "ctx_8k_swap_delta_mb": m_8k.swap_delta_mb,
                    "ctx_8k_within_budget": m_8k.memory_after.within_budget_ceiling,
                }
            )

        engine.unload()
        model_results.append(entry)

    report = {
        "measured_at_utc": datetime.now(timezone.utc).isoformat(),
        "hardware_disclosure": (
            f"Measured on actual host {baseline_mem.host_cpu} ({baseline_mem.total_ram_gb} GB unified RAM, "
            f"macOS {baseline_mem.macos_version}). Target deployment spec is Apple M4 16 GB."
        ),
        "memory_budget_ceiling_gb": MEMORY_BUDGET_CEILING_GB,
        "battery": battery,
        "retrieval": retrieval_bench,
        "models": model_results,
    }
    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    REPORT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
