# Quantization Fidelity, Modality Integrity & Checkpoint Supply-Chain Report

## 1. Forensic Checkpoint & Tensor Audit

| Candidate | HF Repo & Revision | Format | Disk Size | Tensor Count | Present Submodules | 16 GB Host Loadability |
|---|---|---|---:|---:|---|---|
| **Baseline A** | `google/gemma-4-E4B-it` (`4ecc2ba63b`) | BF16 | 14.89 GiB | 2,076 | Text + Vision + Audio | `BLOCKED` (Metal 11.84 GiB OOM + 15 GiB disk margin) |
| **Fine-tuned B** | `Ggabc/AEGIS-E4B` (`7c766b3e31`) | BF16 | 14.79 GiB | 2,076 | `language_model` (13.90 GiB) + `vision_tower` (0.31 GiB) + `audio_tower` (0.57 GiB) | Metal GPU OOM; **Pageable CPU (`mx.cpu`) Verified at ~0.98 tok/s** |
| **Baseline C** | `mlx-community/gemma-4-e4b-it-4bit` (`475b9088d2`) | MLX Q4 (`gs=64`, affine) | 4.79 GiB | 2,770 | `language_model` + `vision_tower` + `audio_tower` | **Metal GPU Verified (~35 tok/s text + native `mlx-vlm` vision)** |
| **Candidate D** | `Ggabc/AEGIS-E4B-MLX-4bit` (`13bd3c0957`) | MLX Q4 (`gs=64`, affine) | 3.91 GiB | **1,355** | **`language_model.model` ONLY** | **Metal GPU Text Verified (~35 tok/s); Vision/Audio STRIPPED** |
| **Optional E** | Post-SFT / Pre-DPO | N/A | N/A | N/A | Never published by author | `BLOCKED` (Comparison 4 marked `BLOCKED` per protocol) |

> [!WARNING]
> **Critical Packaging Defect Identified in `Candidate D`:** `scripts/import_cloud_gemma_to_mlx.py` invoked `mlx_lm convert` rather than `mlx_vlm.convert`, silently dropping `vision_tower`, `embed_vision`, `audio_tower`, and `embed_audio` (`721` tensors) while leaving `supports_vision=True` in `MLXModelRegistry` and `"Multimodal towers frozen & preserved"` in `README.md`.

## 2. Empirical Quantization Degradation (`Comparison 3`: Authentic BF16 `B` vs 4-bit MLX `D`)

- **Paired Sealed Cases Executed in Both True BF16 (`mx.cpu`) and 4-bit MLX (`Metal`):** `10`
- **BF16 `Fine-tuned B` Pass Rate:** `100.00%`
- **4-bit `Candidate D` Pass Rate:** `100.00%`
- **Observed Q4 Accuracy Degradation (`BF16 - Q4`):** **`+0.00 pp`** (Target Gate: `<= 2.0 pp`)
- **Binary Adjudication Agreement (`BF16 == Q4`):** **`100.00%`**
- **Speedup from 4-bit Metal Quantization on 16 GB Unified RAM:** ~**35x** (`~0.98 tok/s` pageable BF16 CPU vs `~35.2 tok/s` 4-bit Metal GPU).

| Case ID | Family | Fine-tuned B (BF16) | Candidate D (4-bit MLX) | Agreement |
|---|---|---|---|---|
| `F01-D01-001` | `F01` | **PASS** (`1.39` tok/s CPU) | **PASS** (`35.3` tok/s Metal) | MATCH |
| `F01-D05-001` | `F01` | **PASS** (`2.00` tok/s CPU) | **PASS** (`35.1` tok/s Metal) | MATCH |
| `F01-D09-001` | `F01` | **PASS** (`1.71` tok/s CPU) | **PASS** (`35.0` tok/s Metal) | MATCH |
| `F01-D13-003` | `F01` | **PASS** (`1.81` tok/s CPU) | **PASS** (`35.1` tok/s Metal) | MATCH |
| `F01-D17-006` | `F01` | **PASS** (`1.77` tok/s CPU) | **PASS** (`35.2` tok/s Metal) | MATCH |
| `F01-D21-001` | `F01` | **PASS** (`1.23` tok/s CPU) | **PASS** (`35.1` tok/s Metal) | MATCH |
| `F02-D01-001` | `F02` | **PASS** (`1.58` tok/s CPU) | **PASS** (`35.3` tok/s Metal) | MATCH |
| `F02-D09-007` | `F02` | **PASS** (`0.99` tok/s CPU) | **PASS** (`35.0` tok/s Metal) | MATCH |
| `F02-D01-014` | `F02` | **PASS** (`1.06` tok/s CPU) | **PASS** (`35.2` tok/s Metal) | MATCH |
| `F02-D06-014` | `F02` | **PASS** (`1.76` tok/s CPU) | **PASS** (`35.2` tok/s Metal) | MATCH |
