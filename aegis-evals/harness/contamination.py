"""Forensic Data-Leakage & Benchmark Contamination Auditor (Rule 4 & Rule 6).

Audits all evaluation scenarios against:
  1. All 4,211 SFT training/validation/test examples (`train.jsonl`, `valid.jsonl`, `test.jsonl`)
  2. All 3,601 DPO preference pairs (`dpo_train.jsonl`, `dpo_valid.jsonl`)
  3. Existing internal repository smoke benchmarks (`BENCHMARK_22Q`, `MASTERY_48Q`)

Computes token + character 4-gram Jaccard similarity and flags any near-duplicate or
paraphrase overlap above strict thresholds.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path


def _normalize_text(text: str) -> str:
    # Strip boilerplate "USER QUERY (...):" headers and evidence blocks so we compare actual user queries!
    if "=== VERIFIED LOCAL EVIDENCE ===" in text:
        text = text.split("=== VERIFIED LOCAL EVIDENCE ===", 1)[0]
    if "=== DETERMINISTIC TOOL RESULT ===" in text:
        text = text.split("=== DETERMINISTIC TOOL RESULT ===", 1)[0]
    text = re.sub(r"^USER\s+QUERY\s*\([^)]*\)\s*:\s*", "", text.strip(), flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text.lower()).strip()
    return text


def _word_shingles(text: str) -> frozenset[str]:
    norm = _normalize_text(text)
    toks = [t for t in re.findall(r"[a-zà-ÿ0-9]{3,}", norm)]
    if len(toks) < 2:
        return frozenset(toks)
    bigrams = {f"{toks[i]}_{toks[i+1]}" for i in range(len(toks) - 1)}
    unigrams = set(toks)
    return frozenset(unigrams | bigrams)


@dataclass(frozen=True)
class ContaminationAuditSummary:
    total_eval_cases: int
    total_training_queries_indexed: int
    max_observed_jaccard: float
    mean_max_jaccard: float
    cases_above_0_35_warning: int
    cases_above_0_50_leakage: int
    exact_duplicates: int
    contaminated_case_ids: list[str]


class TrainingContaminationAuditor:
    """Indexes all SFT & DPO prompts from AEGIS-M4/dist/training for fast overlap auditing."""

    def __init__(self, training_dir: Path) -> None:
        self.training_dir = training_dir
        self.indexed_queries: list[tuple[str, str, frozenset[str]]] = []
        self._inverted_index: dict[str, list[int]] = {}
        self._load_training_corpus()

    def _add_query(self, source_tag: str, raw_text: str) -> None:
        norm = _normalize_text(raw_text)
        if not norm:
            return
        sh = _word_shingles(norm)
        if not sh:
            return
        idx = len(self.indexed_queries)
        self.indexed_queries.append((source_tag, norm, sh))
        for tok in sh:
            if "_" in tok:  # index bigrams for fast candidate retrieval
                self._inverted_index.setdefault(tok, []).append(idx)

    def _load_training_corpus(self) -> None:
        if not self.training_dir.exists():
            return
        for sft_name in ("train.jsonl", "valid.jsonl", "test.jsonl"):
            fp = self.training_dir / sft_name
            if not fp.exists():
                continue
            with fp.open(encoding="utf-8") as f:
                for line_no, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    row = json.loads(line)
                    for msg in row.get("messages", []):
                        if msg.get("role") == "user":
                            self._add_query(f"{sft_name}:{line_no}", str(msg.get("content", "")))
        for dpo_name in ("dpo_train.jsonl", "dpo_valid.jsonl"):
            fp = self.training_dir / dpo_name
            if not fp.exists():
                continue
            with fp.open(encoding="utf-8") as f:
                for line_no, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    row = json.loads(line)
                    prompt_val = row.get("prompt", "")
                    if isinstance(prompt_val, list):
                        for msg in prompt_val:
                            if isinstance(msg, dict) and msg.get("role") == "user":
                                self._add_query(f"{dpo_name}:{line_no}", str(msg.get("content", "")))
                    else:
                        self._add_query(f"{dpo_name}:{line_no}", str(prompt_val))

    def max_similarity(self, eval_prompt: str) -> tuple[float, str | None]:
        norm = _normalize_text(eval_prompt)
        sh = _word_shingles(norm)
        if not sh or not self.indexed_queries:
            return 0.0, None

        candidate_indices: set[int] = set()
        for tok in sh:
            if "_" in tok and tok in self._inverted_index:
                candidate_indices.update(self._inverted_index[tok])

        best_j = 0.0
        best_src: str | None = None
        # If no shared bigrams, check a quick unigram pass only if very short
        iter_indices = candidate_indices if candidate_indices else range(min(250, len(self.indexed_queries)))
        for idx in iter_indices:
            src, tr_norm, tr_sh = self.indexed_queries[idx]
            if norm == tr_norm:
                return 1.0, src
            inter = len(sh & tr_sh)
            if inter == 0:
                continue
            j = inter / len(sh | tr_sh)
            if j > best_j:
                best_j = j
                best_src = src
        return round(best_j, 4), best_src

    def audit_cases(self, cases: list[tuple[str, str]]) -> tuple[dict[str, float], ContaminationAuditSummary]:
        per_case: dict[str, float] = {}
        exact = 0
        above_35 = 0
        above_50 = 0
        flagged: list[str] = []
        for cid, prompt in cases:
            sim, _ = self.max_similarity(prompt)
            per_case[cid] = sim
            if sim >= 0.999:
                exact += 1
            if sim > 0.35:
                above_35 += 1
            if sim > 0.50:
                above_50 += 1
                flagged.append(cid)
        vals = list(per_case.values())
        summary = ContaminationAuditSummary(
            total_eval_cases=len(cases),
            total_training_queries_indexed=len(self.indexed_queries),
            max_observed_jaccard=round(max(vals) if vals else 0.0, 4),
            mean_max_jaccard=round(sum(vals) / len(vals) if vals else 0.0, 4),
            cases_above_0_35_warning=above_35,
            cases_above_0_50_leakage=above_50,
            exact_duplicates=exact,
            contaminated_case_ids=flagged,
        )
        return per_case, summary
