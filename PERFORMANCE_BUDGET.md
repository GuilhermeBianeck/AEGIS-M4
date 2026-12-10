# AEGIS-M4 Hardware & Performance Budget

## 1. Target Hardware vs. Actual Verified Host

| Dimension | Target Specification | Actual Build/Test Host | Notes |
|---|---|---|---|
| SoC | Apple Silicon M4 | **Apple Silicon M5 (10-core arm64)** | Same 16 GB unified memory architecture; M5 compute throughput may slightly exceed M4. All reports explicitly state host CPU. |
| Unified Memory | 16 GB | **16 GB (17,179,869,184 bytes)** | Identical RAM ceiling and swap pressure envelope. |
| Operating System | Native macOS | **macOS 26.6.1 (Darwin 25.6.0)** | Native Metal + `sandbox-exec` + `pmset`. |
| Available SSD | SSD-backed storage | **96 GiB free on `/`** | Sufficient for models + offline packs + maps. |

## 2. Memory Budget (Hard Ceiling: ≤ 12.5 GB Unified Application Footprint)

We reserve at least **3.5 GB** for macOS kernel, WindowServer, and filesystem buffers to avoid swap thrashing under 16 GB unified memory.

| Component | FULL Profile | ECONOMY Profile | REFERENCE Profile | EMERGENCY Profile |
|---|---|---|---|---|
| Python Runtime + FastAPI + SQLite WAL | 0.25 GB | 0.20 GB | 0.18 GB | 0.06 GB |
| Hybrid Retrieval (FTS5 + mmap Disk Vectors) | 0.35 GB | 0.15 GB | 0.12 GB | 0.00 GB |
| Compact Reranker (Loaded on demand, unloaded before LLM gen) | 0.90 GB (transient) | Disabled | Disabled | Disabled |
| Local MLX 4-bit LLM Weights + KV Cache | 2.8–8.5 GB (model-dependent) | 0.9–1.8 GB | 0.00 GB | 0.00 GB |
| **Peak Concurrent Budget** | **≤ 12.5 GB** | **≤ 4.5 GB** | **≤ 0.5 GB** | **≤ 0.128 GB** |

### Dynamic Unloading Discipline

On 16 GB unified memory, AEGIS-M4 **never** keeps embedding, reranking, vision, and large LLM models resident concurrently when memory pressure rises:
1. Retrieval executes first (FTS5 + disk-backed mmap vectors + optional reranker).
2. If physical memory pressure exceeds threshold or switching profiles, auxiliary encoders/rerankers are unloaded (`gc.collect()` + `mx.clear_cache()`) before LLM generation.
3. Battery level (`pmset -g batt`) below 20% recommends `ECONOMY`; below 10% auto-recommends `REFERENCE`/`EMERGENCY`.

## 3. Model Registry & Local Availability Disclosure

| Registry ID | Format | Local Status on Host | Role |
|---|---|---|---|
| `gemma-4-12b-mlx-4bit` | MLX 4-bit | Registered target (not cached locally; requires ~7.2 GB weights + KV cache) | Target FULL profile candidate when provisioned offline |
| `mlx-community/Qwen3.5-4B-4bit` | MLX 4-bit VL | **Verified cached locally in HF hub** (~2.6 GB) | Active verified FULL profile local MLX checkpoint |
| `mlx-community/Qwen3.5-2B-4bit` | MLX 4-bit VL | **Verified cached locally in HF hub** (~1.5 GB) | Active verified ECONOMY profile local MLX checkpoint |
| `LiquidAI/LFM2.5-1.2B-Instruct-MLX-4bit` | MLX 4-bit | **Verified cached locally in HF hub** (~0.8 GB) | Ultra-low-RAM fallback MLX checkpoint |
| `ollama/gemma4:e4b` | GGUF/Ollama | Cached locally in Ollama store | Optional secondary adapter (off by default in air-gap strict mode) |

## 4. Engineering Targets & Measurement Protocol

- Warm text-query TTFT target: ≤ 900 ms
- Sustained generation target: ≥ 25 tok/s
- Active context benchmark points: 2K, 8K, 24K tokens (measured honestly; if any checkpoint hits a latency or memory wall at 24K on 16 GB, report measured numbers and fallback context cap)
- Zero uncontrolled swap growth during sustained full-load test
- Exact SQLite reference lookup target: ≤ 25 ms (LLM-independent)

### Measurement Honesty Rule

Summed RSS alone is insufficient on Apple Silicon unified memory. Benchmarks record:
- Process RSS (`psutil`)
- Physical footprint & Metal peak/active memory (`mx.get_peak_memory()`, `mx.get_active_memory()`)
- macOS `vm_stat` pageouts / swap delta (`sysctl vm.swapusage`)
- Cold-start vs warm-start latency and throughput across short, retrieval-heavy, and 24K context prompts.

## 5. Actual Measured Apple Silicon Benchmarks (`make benchmark-m4`)

> [!NOTE]
> **Hardware Disclosure:** Measured on actual host **Apple M5 (16.0 GB unified RAM, 10-core arm64, macOS 26.6.1)** with `HF_HUB_OFFLINE=1` and zero outbound connectivity. Target deployment hardware is **Apple M4 (16 GB unified RAM)**; M4 compute latency may be slightly higher while unified-memory capacity (16 GB) is identical. `gemma-4-12b-mlx-4bit` is registered in `MLXModelRegistry` and falls back automatically to `REFERENCE` mode until provisioned offline.

### Retrieval Latency (LLM-Independent)

| Operation | Measured Latency | Hits |
|---|---:|---:|
| Exact SQLite Identifier Lookup (`PMR446`) | **0.178 ms** | 1 |
| Hybrid Retrieval (Exact + FTS5 BM25 + 384-d Disk Vectors + RRF + Rerank) | **2.129 ms** | 5 |

### Local Air-Gapped MLX 4-Bit Inference Measurements

| Model ID | Profile | Cold Load | Warm TTFT | Warm Tok/s | ~3K Ctx TTFT / Tok/s | Extended Context | Peak RSS | Peak Metal | Swap Delta | ≤ 12.5 GB Budget |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|---|
| `lfm2.5-1.2b-mlx-4bit` | `ECONOMY` | 582.4 ms | **21.9 ms** | **146.8 tok/s** | 559.3 ms / 125.9 tok/s (2,964 tok) | **35,300 tok**: 8,856 ms TTFT, **93.2 tok/s** | 826.9 MB | 1,732.3 MB | **0.0 MB** | PASS |
| `qwen3.5-4b-mlx-4bit` | `FULL` | 1,156.2 ms | **89.2 ms** | **41.7 tok/s** | 2,394.3 ms / 37.6 tok/s (3,030 tok) | **12,054 tok**: 9,722 ms TTFT, **34.3 tok/s** | 1,594.1 MB | 4,004.7 MB | **0.0 MB** | PASS |

Raw JSON artifact: [dist/benchmark_apple_silicon.json](dist/benchmark_apple_silicon.json).

