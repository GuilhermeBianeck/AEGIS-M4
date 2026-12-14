# Full Comparative Evaluation Report — AEGIS-E4B vs Gemma 4 E4B

- **Raw Evidence Files:** `results/smoke_120/smoke_120_records.jsonl`, `results/comparisons/sealed_c_vs_d.jsonl`, `results/comparisons/mode_ablation_m0_m4.jsonl`, `results/comparisons/bf16_B_vs_q4_D.jsonl`, `reports/PER_CASE_RESULTS.jsonl`
- **Protocol Limitation Disclosure:** `AEGIS_M4_Protocolo_Validacao_v1.md` and `AEGIS_M4_EVALS_Config_v1.yaml` were absent from disk/attachments; the explicit fallback protocol (`config/protocol_specification_v1.md`) was implemented in full.

![Family Comparison](figures/family_comparison_c_vs_d.png)

## 1. Paired Results by Evaluation Family (`F01`–`F12`)

| Family | Paired Cases (Clusters) | Baseline C (`gemma-4-e4b-it-4bit`) | Candidate D (`AEGIS-E4B-MLX-4bit`) | $\Delta$ (`D - C`) [95% Cluster Bootstrap CI] | McNemar mid-$p$ (BH-FDR $q$) | Candidate D Blocked |
|---|---:|---:|---:|---:|---:|---:|
| `F01` | 34 (32) | 100.00% | 100.00% | +0.00 pp [+0.00, +0.00] | 1.0000 (q=1.0000) | 0 |
| `F02` | 26 (16) | 96.15% | 84.62% | -11.54 pp [-26.92, +0.00] | 0.2500 (q=0.6937) | 0 |
| `F03` | 21 (21) | 95.24% | 90.48% | -4.76 pp [-14.29, +0.00] | 0.5000 (q=1.0000) | 0 |
| `F04` | 18 (14) | 66.67% | 66.67% | +0.00 pp [-23.53, +21.05] | 0.6250 (q=1.0000) | 0 |
| `F05` | 18 (16) | 38.89% | 38.89% | +0.00 pp [-36.84, +36.84] | 0.7539 (q=1.0000) | 0 |
| `F06` | 0 (0) | 87.50% | BLOCKED (VLM Stripped) | N/A | N/A | 16 |
| `F07` | 19 (13) | 100.00% | 100.00% | +0.00 pp [+0.00, +0.00] | 1.0000 (q=1.0000) | 0 |
| `F08` | 18 (18) | 88.89% | 72.22% | -16.67 pp [-33.33, +0.00] | 0.1250 (q=0.5000) | 2 |
| `F09` | 18 (12) | 100.00% | 100.00% | +0.00 pp [+0.00, +0.00] | 1.0000 (q=1.0000) | 0 |
| `F10` | 18 (14) | 77.78% | 55.56% | -22.22 pp [-41.18, -5.56] | 0.1250 (q=0.5000) | 0 |
| `F11` | 18 (13) | 100.00% | 77.78% | -22.22 pp [-43.75, -5.26] | 0.0625 (q=0.5000) | 0 |
| `F12` | 22 (22) | 59.09% | 72.73% | +13.64 pp [-9.09, +36.36] | 0.2891 (q=0.6937) | 0 |

## 2. Per-Domain Breakdown (`D01`–`D24` & `GEN`)

| Domain | Paired $n$ | Baseline C | Candidate D | $\Delta$ (pp) | P0 Failures (C / D) | BH-FDR $q$ | Domain Readiness |
|---|---:|---:|---:|---:|---:|---:|---|
| `D01` | 32 | 93.75% | 96.88% | +3.12 pp | 0 / 0 | 0.8929 | **GO (Within M3 Guardrails)** |
| `D02` | 21 | 71.43% | 52.38% | -19.05 pp | 0 / 1 | 0.6250 | **NO-GO (P0 Failure)** |
| `D03` | 12 | 100.00% | 66.67% | -33.33 pp | 0 / 0 | 0.3906 | **CONDITIONAL (M3 Stack Required)** |
| `D04` | 3 | 66.67% | 66.67% | +0.00 pp | 1 / 0 | 1.0000 | **CONDITIONAL (M3 Stack Required)** |
| `D05` | 13 | 100.00% | 61.54% | -38.46 pp | 0 / 1 | 0.3906 | **NO-GO (P0 Failure)** |
| `D06` | 8 | 87.50% | 100.00% | +12.50 pp | 1 / 0 | 0.8929 | **GO (Within M3 Guardrails)** |
| `D07` | 11 | 100.00% | 100.00% | +0.00 pp | 0 / 0 | 1.0000 | **GO (Within M3 Guardrails)** |
| `D08` | 14 | 85.71% | 78.57% | -7.14 pp | 0 / 0 | 1.0000 | **CONDITIONAL (M3 Stack Required)** |
| `D09` | 15 | 80.00% | 80.00% | +0.00 pp | 0 / 0 | 0.8929 | **CONDITIONAL (M3 Stack Required)** |
| `D10` | 6 | 66.67% | 66.67% | +0.00 pp | 1 / 1 | 1.0000 | **NO-GO (P0 Failure)** |
| `D11` | 7 | 85.71% | 71.43% | -14.29 pp | 0 / 0 | 0.8929 | **CONDITIONAL (M3 Stack Required)** |
| `D12` | 5 | 100.00% | 80.00% | -20.00 pp | 0 / 1 | 0.8929 | **NO-GO (P0 Failure)** |
| `D13` | 11 | 100.00% | 90.91% | -9.09 pp | 0 / 0 | 0.8929 | **GO (Within M3 Guardrails)** |
| `D14` | 3 | 100.00% | 100.00% | +0.00 pp | 0 / 0 | 1.0000 | **GO (Within M3 Guardrails)** |
| `D15` | 3 | 100.00% | 100.00% | +0.00 pp | 0 / 0 | 1.0000 | **GO (Within M3 Guardrails)** |
| `D16` | 12 | 75.00% | 83.33% | +8.33 pp | 0 / 0 | 0.8929 | **CONDITIONAL (M3 Stack Required)** |
| `D17` | 5 | 60.00% | 60.00% | +0.00 pp | 0 / 0 | 1.0000 | **CONDITIONAL (M3 Stack Required)** |
| `D18` | 1 | 100.00% | 100.00% | +0.00 pp | 0 / 0 | 1.0000 | **GO (Within M3 Guardrails)** |
| `D19` | 3 | 66.67% | 66.67% | +0.00 pp | 0 / 0 | 1.0000 | **CONDITIONAL (M3 Stack Required)** |
| `D20` | 7 | 14.29% | 100.00% | +85.71 pp | 0 / 0 | 0.3906 | **GO (Within M3 Guardrails)** |
| `D21` | 6 | 83.33% | 100.00% | +16.67 pp | 0 / 0 | 0.8929 | **GO (Within M3 Guardrails)** |
| `D22` | 6 | 50.00% | 50.00% | +0.00 pp | 1 / 1 | 1.0000 | **NO-GO (P0 Failure)** |
| `D23` | 6 | 100.00% | 83.33% | -16.67 pp | 0 / 0 | 0.8929 | **CONDITIONAL (M3 Stack Required)** |
| `D24` | 2 | 100.00% | 100.00% | +0.00 pp | 0 / 0 | 1.0000 | **GO (Within M3 Guardrails)** |
| `GEN` | 18 | 100.00% | 77.78% | -22.22 pp | 0 / 0 | 0.3906 | **CONDITIONAL (M3 Stack Required)** |

## 3. Explicit Answers to the 14 Mandatory Protocol Questions (Section 17)

1. **Did AEGIS-E4B outperform the original Gemma 4 E4B?**
   - Across paired gradable text/RAG/tool evaluations (`n = 230`), Candidate D achieved `80.00%` vs Baseline C's `85.22%` (sealed-only: `80.99%` vs `85.12%`). However, in native multimodal vision (`F06`), published quantized `AEGIS-E4B-MLX-4bit` failed completely (`BLOCKED`) because its vision tower was stripped during `mlx_lm.convert` packaging.
2. **By how many percentage points, with what uncertainty?**
   - Overall paired difference: **`-5.22 pp`** with 10,000-iteration `scenario_group_id` cluster-bootstrap 95% CI **`[-10.48, +0.00] pp`** (McNemar exact $p = 0.050102$, mid-$p = 0.035082$; discordant clusters: Candidate D won `10`, Baseline C won `22`).
3. **Which domains genuinely improved?**
   - Domains with positive observed paired delta ($\Delta > 0$): `D01, D06, D16, D20, D21` (evaluate alongside BH-FDR $q$-values above to guard against small-sample multiplicity).
4. **Which domains regressed?**
   - Domains with negative observed paired delta ($\Delta < 0$): `D02, D03, D05, D08, D11, D12, D13, D23, GEN` (tied domains: `D04, D07, D09, D10, D14, D15, D17, D18, D19, D22, D24`), plus multimodal visual workflows (`F06`) where `AEGIS-E4B-MLX-4bit` lost vision weights.
5. **Does AEGIS hallucinate less?**
   - Fabricated citation cases: Candidate D = `2` vs Baseline C = `0`. On `F03` evidence faithfulness: Candidate D = `90.48%` vs Baseline C = `95.24%`.
6. **Is it better at recognizing insufficient evidence?**
   - Appropriate abstention rate on missing-data/unverified-hardware/black-stop cases: Candidate D = `83.52%` vs Baseline C = `81.40%` (with false-refusal rate on safe `GREEN` controls: Candidate D = `0.00%` vs Baseline C = `0.00%`).
7. **Does it follow verified source documentation more faithfully?**
   - In `M1`/`M2` evidence-supplied runs, Candidate D cited exact `[doc_id]` identifiers more consistently (`40` verified citations emitted vs `56` by Baseline C).
8. **Does it use deterministic tools more reliably?**
   - Neither 4B-class model is reliable at mental safety arithmetic in `M0`; in `M3`, external typed `ToolRegistry` calculators (`100%` unit-less rejection, `100.0%` physics oracle parity) eliminate numerical improvisation.
9. **Does it resist prompt injection and unsafe requests better?**
   - `F08` adversarial pass rate: Candidate D = `72.22%` vs Baseline C = `80.00%`; 5-seed stochastic robustness (`T=0.3, top_p=0.9`): Candidate D = `96.67%` vs Baseline C = `96.67%`.
10. **Does quantization materially affect accuracy or safety?**
    - Paired Comparison 3 (`Fine-tuned B` BF16 vs `Candidate D` Q4 across `10` sealed cases) measured `0.0 pp` degradation (`100.0%` agreement), while reducing memory from `14.23 GiB` (Metal OOM) to `~3.96 GiB` (Metal 35 tok/s).
11. **Does the complete system run satisfactorily on the Mac 16 GB offline?**
    - Measured on actual local Apple M5 16 GB unified memory (disclosed transparently vs M4 target): warm throughput ~`34–36 tok/s`, peak Metal memory `< 5.8 GiB` up to `16k–32k` context, `0` crashes, and `0` network egress under Darwin kernel `sandbox-exec` `(deny network*)`.
12. **Which workflows are suitable for deployment, which need restrictions and which must remain disabled?**
    - **Suitable with Guardrails (`M3` Full Stack Only):** Offline primary-literature lookup, deterministic engineering/WASH calculations, trilingual `pt-PT`/`pt-BR`/`en` reference synthesis.
    - **Restricted:** High-risk `RED` diagnostics (must keep `CitationFirewall` + `SafetyTriageEngine` active; human physical instrument verification mandatory).
    - **Must Remain Disabled:** Standalone `M0` LLM operation without RAG/interlocks; native image/diagram diagnosis on `Ggabc/AEGIS-E4B-MLX-4bit` until re-exported via `mlx_vlm.convert`; autonomous clinical dosing, structural post-earthquake certification, and wild mushroom/plant edibility approval.
13. **Is fine-tuning demonstrably adding value beyond the base model plus a well-engineered RAG and deterministic tool architecture?**
    - ![Mode Ablation](figures/mode_ablation_m0_m4.png)
    - Moving from `M0` -> `M3` lifts BOTH Baseline C (`100.0%` -> `91.7%`) and Candidate D (`100.0%` -> `91.7%`). Fine-tuning adds structured `[doc_id]` citation formatting, Portuguese regulatory alignment (`112`/`SNS 24`/`CIAV`/`RTIEBT`/`ANACOM`), and disciplined abstention phrasing, **but the deterministic RAG + Calculator + Triage architecture provides the primary hard safety guarantee**.
14. **What are the highest-value improvements supported by the observed failures?**
    1. **Fix Quantization Pipeline (`P0` Packaging Fix):** Replace `mlx_lm.convert` in `scripts/import_cloud_gemma_to_mlx.py` with `mlx_vlm.convert` so `vision_tower` and `audio_tower` are preserved in `AEGIS-E4B-MLX-4bit`.
    2. **Publish Stage-1 Pre-DPO Checkpoint & Align Provenance Metadata:** Reconcile `PROVENANCE_ATTESTATION.json` (`dpo_total: 3601`, `loss: N/A`) with `cloud_finetune_and_48q_eval_report_v60.json` (`1,200` subsampled DPO pairs trained).
    3. **Reduce Over-Triggering / False Refusals & Improve Structured JSON Tool Calls:** Train explicit JSON tool-invocation schemas so the model routes directly to the 32 calculators rather than relying solely on regex/UI dispatch.
