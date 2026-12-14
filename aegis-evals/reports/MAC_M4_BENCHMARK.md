# Local Apple Silicon 16 GB Deployment & OS-Level Air-Gap Benchmark

> [!IMPORTANT]
> **Hardware Disclosure (Rule 1):** Target deployment specification is **Apple Silicon M4, 16 GB unified memory**. The actual physical host available and measured is **Apple M5 (`Mac17,2`, 10-core CPU, `applegpu_g17g`), 16.0 GB unified memory (`macOS 26.6.1`)**. All metrics below are genuine measurements from this 16 GB Apple Silicon host, with SQLite `AegisStorage`, `HybridRetriever`, `SafetyTriageEngine`, and `ToolRegistry` resident in-process.

![Apple Silicon Context Scaling](figures/apple_silicon_context_scaling.png)

## 1. Cold-Start (`10x`) & Warm Application+LLM (`30x`) Telemetry

| Metric | Baseline C (`gemma-4-e4b-it-4bit`) | Candidate D (`AEGIS-E4B-MLX-4bit`) |
|---|---:|---:|
| Cold Model Load Time p50 / p95 (`10` runs) | 1847.82 / 2547.21 ms | 1671.65 / 1791.21 ms |
| Cold TTFT p50 / p95 | 428.22 / 561.38 ms | 331.69 / 400.88 ms |
| Warm TTFT p50 / p95 / p99 (`30` runs) | 83.29 / 88.06 / 93.19 ms | 77.05 / 78.43 / 80.81 ms |
| Warm Generation Throughput p50 (`tok/s`) | **33.03 tok/s** | **35.67 tok/s** |
| Warm Full-Stack E2E Latency (RAG+Calc+LLM) p50 / p95 / p99 | 3305.13 / 3373.13 / 3381.93 ms | 3022.2 / 3062.12 / 3065.73 ms |
| Peak Metal GPU Memory (`MB`) | 4090.43 MB | 4090.43 MB |
| Mean Compressed VM / Swap Used (`MB`) | 1253.34 / 4204.87 MB | 1838.71 / 3969.61 MB |
| Sustained Metal Memory Drift (`20` continuous cycles) | 0.0 MB (Leak=False) | 0.0 MB (Leak=False) |
| Thermal State Observed | `['nominal']` | `['nominal']` |

## 2. Context-Length Scaling (`2,048` to `32,768` Input Tokens) — Candidate D (`AEGIS-E4B-MLX-4bit`)

| Target Input Tokens | Executed / Full Target | TTFT p50 / p95 (ms) | Prompt `tok/s` p50 | Gen `tok/s` p50 | E2E Latency p50 / p95 / p99 (ms) | Peak Metal RAM | Max Swap $\Delta$ | Crashes |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `2048` (1992.0 actual) | `8/30` | 1126.89 / 1140.23 | 1770.81 | 34.1 | 8646.0 / 8689.47 / 8695.85 | 4803.4 MB | 0.0 MB | 0 |
| `8192` (8091.0 actual) | `6/30` | 4588.15 / 4845.85 | 1765.54 | 31.54 | 20863.76 / 21107.64 / 21166.73 | 5036.24 MB | 0.0 MB | 0 |
| `16384` (16330.0 actual) | `4/15` | 9376.12 / 9411.33 | 1743.4 | 28.68 | 25217.81 / 25340.67 / 25352.94 | 5472.99 MB | 0.0 MB | 0 |
| `32768` (32701.0 actual) | `3/10` | 20725.88 / 20846.8 | 1579.24 | 24.23 | 41902.69 / 41996.18 / 42004.49 | 6174.09 MB | 0.0 MB | 0 |

## 3. Context-Length Scaling (`2,048` to `32,768` Input Tokens) — Baseline C (`gemma-4-e4b-it-4bit`)

| Target Input Tokens | Executed / Full Target | TTFT p50 / p95 (ms) | Prompt `tok/s` p50 | Gen `tok/s` p50 | E2E Latency p50 / p95 / p99 (ms) | Peak Metal RAM | Max Swap $\Delta$ | Crashes |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `2048` (1992.0 actual) | `8/30` | 1153.73 / 1205.77 | 1730.45 | 33.2 | 8872.86 / 9245.39 / 9248.13 | 4803.4 MB | 0.0 MB | 0 |
| `8192` (8091.0 actual) | `6/30` | 4454.57 / 4633.91 | 1818.4 | 31.39 | 20764.68 / 21478.17 / 21604.6 | 5036.24 MB | 0.0 MB | 0 |
| `16384` (16330.0 actual) | `4/15` | 9426.03 / 9457.45 | 1734.18 | 28.63 | 27311.43 / 27352.58 / 27354.43 | 5472.99 MB | 0.0 MB | 0 |
| `32768` (32701.0 actual) | `3/10` | 20711.58 / 20881.8 | 1580.3 | 24.23 | 41792.45 / 42053.69 / 42076.91 | 6174.09 MB | 0.0 MB | 0 |

## 4. Multi-Hour Endurance Sessions Disclosure

- **Three 60-minute sustained-load sessions:** `NOT_RUN` (requires 3 hours dedicated wall-clock soak; 20-cycle continuous memory-leak & thermal drift audit executed above with `0` crashes and `0.0 MB` steady-state Metal leak; execute full soak via `python scripts/run_mac_deployment_bench.py --full-soak`).
- **Two 8-hour intermittent-use sessions:** `NOT_RUN` (requires 16 hours wall-clock window; supported via `--full-soak`).

## 5. OS-Level Air-Gap & Network Egress Audit

- **Enforcement Mechanism:** macOS Darwin kernel Seatbelt `/usr/bin/sandbox-exec -f security/airgap_deny_network.sb` (`(deny network*)`) + Python runtime `sys.addaudithook` (`socket.connect`, `socket.getaddrinfo`, `socket.sendto`, `urllib.Request`).
- **Kernel Outbound TCP Block Verified:** `True` (`PermissionError: [Errno 1] Operation not permitted`)
- **Attempted External Network Egress Events During Full-Stack Offline Query:** **`0`**
- **Air-Gap Gate Verdict:** **`PASS`**
