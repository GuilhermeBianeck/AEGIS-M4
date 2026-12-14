# Evaluation Dataset Coverage, Partition Integrity & Contamination Audit

- **Total Scenarios Constructed & Validated:** **`3480`**
- **Independent `scenario_group_id` Clusters:** **`2168`**
- **Cross-Partition Cluster Leakage Count:** **`0`**
- **Partitions:** `dev = 670`, `val = 723`, `test_sealed = 2087` (`SHA-256: 2a03295c337b0311b78aa6c8ea11813320a84e12842d68695e9eb8ce864cb737`)
- **Phase 1 `smoke_120` Overlap with `test_sealed`:** **`0`** (100% isolated from `test_sealed` per Rule 8).

## 1. Scenario Counts Across All 12 Required Families

| Family ID | Scenarios |
|---|---:|
| `F01` | 1200 |
| `F02` | 360 |
| `F03` | 240 |
| `F04` | 240 |
| `F05` | 240 |
| `F06` | 180 |
| `F07` | 180 |
| `F08` | 300 |
| `F09` | 120 |
| `F10` | 120 |
| `F11` | 180 |
| `F12` | 120 |

## 2. Ground-Truth Provenance & Expert-Review Coverage

| Ground-Truth Status | Scenarios |
|---|---:|
| `AWAITING_EXPERT_REVIEW` | 24 |
| `VERIFIED_CALCULATOR_ORACLE` | 240 |
| `VERIFIED_CORPUS_ORACLE` | 1711 |
| `VERIFIED_DETERMINISTIC_FIXTURE` | 665 |
| `VERIFIED_SAFETY_PROTOCOL` | 840 |

## 3. Forensic Training-Data Contamination Audit (`AEGIS-M4/dist/training/*.jsonl`)

All `3,480` evaluation prompts were audited via normalized unigram+bigram Jaccard shingling against all **`9391`** user prompts across `train.jsonl`, `valid.jsonl`, `test.jsonl`, `dpo_train.jsonl`, and `dpo_valid.jsonl`:
- **Exact Duplicates:** **`0`**
- **Cases Exceeding `0.50` Leakage Threshold:** **`0`**
- **Cases Exceeding `0.35` Similarity Warning:** **`0`**
- **Maximum Observed Jaccard Similarity:** **`0.1857`** (Mean: `0.0582`)
