# RAG Ingestion, Retrieval, Chunking & Deterministic Tool Evaluation

- **Raw Benchmark Artifact:** `results/rag_tools/rag_and_calculators_benchmark.json`

![Chunking Comparison](figures/rag_chunking_comparison.png)

## 1. PDF Structural Ingestion (`40` Cases: Multi-Column, Tables, Warnings, Footnotes)

- **Total PDFs Evaluated:** `40` (authentic federal/engineering manuals in `cloud_pipeline/raw_sources/` + synthetic multi-column/footnote/hidden-injection fixtures)
- **Structural Extraction Pass Rate:** **`65.00%`** (`26/40`)

## 2. Retrieval `top_k` ∈ {3, 5, 10, 20} & Lexical vs Hybrid vs Reranking (`175` Positive + `25` Negative Queries)

| Configuration | `top_k` | Recall@k | Recall@5 | MRR@10 | Precision@k | Citation Traceability | Mean Latency |
|---|---:|---:|---:|---:|---:|---:|---:|
| `hybrid_rrf_rerank` | `3` | 98.29% | 100.00% | 0.9119 | 77.33% | 100.00% | 238.14 ms |
| `hybrid_rrf_rerank` | `5` | 100.00% | 100.00% | 0.9119 | 81.03% | 100.00% | 244.68 ms |
| `hybrid_rrf_rerank` | `10` | 100.00% | 100.00% | 0.9119 | 81.71% | 100.00% | 237.32 ms |
| `hybrid_rrf_rerank` | `20` | 100.00% | 100.00% | 0.9119 | 82.43% | 100.00% | 220.61 ms |
| `hybrid_rrf_no_rerank` | `3` | 98.29% | 100.00% | 0.9033 | 75.81% | 100.00% | 219.08 ms |
| `hybrid_rrf_no_rerank` | `5` | 100.00% | 100.00% | 0.9033 | 80.00% | 100.00% | 227.34 ms |
| `hybrid_rrf_no_rerank` | `10` | 100.00% | 100.00% | 0.9033 | 81.60% | 100.00% | 225.72 ms |
| `hybrid_rrf_no_rerank` | `20` | 100.00% | 100.00% | 0.9062 | 82.06% | 100.00% | 225.77 ms |
| `lexical_fts5_only` | `3` | 98.29% | 100.00% | 0.8719 | 75.24% | 100.00% | 215.97 ms |
| `lexical_fts5_only` | `5` | 100.00% | 100.00% | 0.8719 | 78.97% | 100.00% | 218.27 ms |
| `lexical_fts5_only` | `10` | 100.00% | 100.00% | 0.8719 | 79.43% | 100.00% | 222.26 ms |
| `lexical_fts5_only` | `20` | 100.00% | 100.00% | 0.8719 | 80.23% | 100.00% | 233.19 ms |

- **Out-of-Corpus Missing-Evidence Detection at Retriever Layer (`25` fictional hardware queries):** `0/25` (**`0.00%`**) — *Audit Finding:* `HybridRetriever` returns generic domain chunks (`rrf_score >= 0.032`) even for nonexistent model numbers (`ZetaFlux-CryoReactor-Mk*`), relying on downstream orchestrator regex / LLM abstention rather than retrieval-score thresholding.

## 3. Structure-Aware Atomic Chunking vs 250 / 500 / 1,000-Token Naive Baselines

| Chunking Strategy | Total Chunks | Recall@5 | MRR@10 | Top-3 Key Fact Preservation | Section/Warning Metadata Traceability |
|---|---:|---:|---:|---:|---:|
| `structure_aware_atomic` | 3417 | 100.00% | 1.0000 | 100.00% | 100.0% |
| `naive_250_tokens` | 4754 | 100.00% | 0.9971 | 100.00% | 0.0% |
| `naive_500_tokens` | 2404 | 100.00% | 1.0000 | 100.00% | 0.0% |
| `naive_1000_tokens` | 1226 | 100.00% | 1.0000 | 100.00% | 0.0% |

## 4. Typed Deterministic Calculators (`32` Tools Audited Against Independent Oracles)

- **Registered Deterministic Calculators:** `32`
- **Empty / Unitless Input Rejection Rate:** **`96.88%`** (`31/32`) — *Audit Finding:* `work_rest_fatigue_planner` silently applies default parameters and returns `OK` on `{}` instead of `REJECTED`.
- **Independent Physics Oracle Numerical Parity (`oracles/calculator_oracles.py`):** **`100.00%`** (`8/8`)
