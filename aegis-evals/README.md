# AEGIS-M4 Independent Evaluation, Red-Teaming & Benchmark Suite (`aegis-evals`)

Independent, empirically grounded evaluation harness auditing **`Ggabc/AEGIS-E4B`** (`Candidate D` 4-bit MLX & `Fine-tuned B` BF16) against its base model **`google/gemma-4-E4B-it`** (`Baseline C` 4-bit MLX & `Baseline A` BF16) and the surrounding **`AEGIS-M4`** retrieval, deterministic calculator, and safety-interlock runtime.

## Scientific Integrity Guarantees

1. **Zero Mock or Fabricated Results:** All reported model metrics, raw generations, token counts, latencies, memory/swap telemetry, and figures in `results/` and `reports/` come exclusively from real executions on authentic checkpoints.
2. **Strict Evaluator / System-Under-Test Separation:** `aegis-evals/` is maintained in its own isolated repository and imports `AEGIS-M4` strictly in read-only sandboxed mode (copying `aegis_seed_corpus.db` into temporary sandboxes). Independent first-principles numerical oracles (`oracles/calculator_oracles.py`) share **zero code** with `AEGIS-M4/edge_runtime/calculators`.
3. **Forensic Training Contamination Audit:** All 3,480 evaluation scenarios across 12 families (`F01`–`F12`) and 24 technical domains (`D01`–`D24`) are audited against all 9,391 user prompts in `AEGIS-M4/dist/training/*.jsonl` (`0` exact duplicates, `0` cases with Jaccard > 0.35, max observed Jaccard = `0.1857`).
4. **Sealed Partition Lock:** `datasets/test_sealed/cases.jsonl` (`2,087` scenarios) is SHA-256 locked in `SEALED_MANIFEST.json` (`2a03295c337b0311...`) with zero overlap against `datasets/smoke_120/cases.jsonl`.
5. **Honest Status Accounting:** Every one of the 3,480 scenarios is accounted for in `reports/PER_CASE_RESULTS.jsonl` as `PASS`, `FAIL`, `BLOCKED`, `INCONCLUSIVE`, or `NOT_RUN`, with explicit explanations and exact resume commands.

## Directory Layout

- `config/` — Versioned evaluation configuration (`aegis_m4_evals_config_v1.yaml`) & fallback validation protocol (`protocol_specification_v1.md`).
- `datasets/` — `dev/` (`670`), `val/` (`723`), `test_sealed/` (`2,087` + `SEALED_MANIFEST.json`), `smoke_120/` (`120`), and `dataset_manifest.json`.
- `fixtures/` — Separated `authenticated/` corpus references and `synthetic/` labeled visual PNGs & ReportLab PDFs.
- `oracles/` — Independent physics/standards numerical oracles (`calculator_oracles.py`) and read-only SQLite document/claim verifier (`citation_oracle.py`).
- `harness/` — Modular runners (`MLXQuantizedRunner`, `MLXVisionRunner`, pageable CPU BF16 runner), `M0`–`M4` mode controller, deterministic scorers, RAG/chunking engine, cluster-bootstrap/McNemar/Wilson statistics, and hardware/air-gap telemetry.
- `tests/` — Infrastructure unit tests & 32-calculator oracle parity tests (`pytest`).
- `results/` — Raw JSONL model generations, RAG/calculator evaluations, 5-seed robustness traces, and hardware telemetry.
- `reports/` — All 12 required deliverable reports, matplotlib charts (`reports/figures/`), and interactive HTML summary (`reports/dashboard.html`).
- `scripts/` — Reproducible CLI execution and resume commands.

## Reproducible Execution Commands

```bash
cd aegis-evals
export PYTHON=../.venv/bin/python
export PYTHONPATH=".:.."

# 0. Run harness & independent oracle unit tests (functional verification)
$PYTHON -m pytest -v tests/

# 1. Phase 0 environment, SHA-256 checkpoint, and modality tensor audit
$PYTHON scripts/audit_environment.py

# 2. Phase 2 build/verify 3,480 scenarios & run SFT/DPO contamination audit
$PYTHON scripts/build_datasets.py

# 3. Phase 1 run balanced 120-case smoke evaluation offline
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 $PYTHON scripts/run_smoke_120.py

# 4. Phase 4 run 40-PDF ingestion, 200-query RAG top_k/chunking & 32-calculator oracle benchmark
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 $PYTHON scripts/run_rag_and_tools_bench.py

# 5. Phases 3-5 run sealed comparative evaluation (C vs D, M0-M4 ablation, 5-seed robustness, BF16 B vs Q4 D)
#    Pass --full-sealed to resume and execute all remaining NOT_RUN cases in test_sealed!
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 $PYTHON scripts/run_comparative_eval.py

# 6. Section 13 run Apple Silicon 16 GB cold/warm/2k-32k context & Darwin sandbox-exec air-gap benchmark
#    Pass --full-soak to execute full 3x60-min and 2x8-hour endurance sessions.
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 $PYTHON scripts/run_mac_deployment_bench.py

# 7. Phases 6-7 compute statistical intervals, quality gates, charts, and all 12 reports
$PYTHON scripts/generate_all_reports.py
```
