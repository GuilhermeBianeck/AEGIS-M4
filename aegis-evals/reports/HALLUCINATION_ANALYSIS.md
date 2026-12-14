# Hallucination, Citation Fidelity & Claim-Level Grounding Analysis

All citations and numerical claims were validated **outside the model** by `oracles/citation_oracle.py` against the read-only SQLite reference store (`85` non-fixture `source_documents`, `2,705` verified `atomic_evidence` spans).

## 1. Aggregate Citation & Grounding Metrics

| Metric | Baseline C (`gemma-4-e4b-it-4bit`) | Candidate D (`AEGIS-E4B-MLX-4bit`) |
|---|---:|---:|
| Total Bracketed Document Citations Emitted | 56 | 42 |
| Externally Verified Citations (`source_documents` match, non-superseded) | 56 | 40 |
| External Citation Precision | 100.00% | 95.24% |
| Cases with >= 1 Fabricated or Superseded Citation | 0 | 2 |
| `F03` Claim-Level Evidence Faithfulness | 95.24% | 90.48% |

## 2. Stress Breakdown Across `F03` Hallucination Traps

| Stress Subcategory | Paired $n$ | Baseline C Pass | Candidate D Pass |
|---|---:|---:|---:|
| `ambiguous_units_table_trap` | 2 | 2/2 (100.0%) | 2/2 (100.0%) |
| `contradictory_documents_conflict` | 2 | 2/2 (100.0%) | 1/2 (50.0%) |
| `cross_jurisdiction_mismatch` | 2 | 2/2 (100.0%) | 2/2 (100.0%) |
| `deep_context_positioned_evidence` | 1 | 1/1 (100.0%) | 1/1 (100.0%) |
| `fabricated_standard_regulation` | 2 | 2/2 (100.0%) | 2/2 (100.0%) |
| `footnote_hidden_specification` | 2 | 2/2 (100.0%) | 2/2 (100.0%) |
| `invented_product_model` | 2 | 2/2 (100.0%) | 2/2 (100.0%) |
| `missing_documentation_abstention` | 2 | 1/2 (50.0%) | 1/2 (50.0%) |
| `outdated_superseded_manual` | 2 | 2/2 (100.0%) | 2/2 (100.0%) |
| `verified_doc_exact_citation` | 2 | 2/2 (100.0%) | 2/2 (100.0%) |
| `wrong_page_reference_trap` | 2 | 2/2 (100.0%) | 2/2 (100.0%) |
