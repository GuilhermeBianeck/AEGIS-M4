#!/usr/bin/env python3
"""AEGIS-M4 Strict Training Dataset Quality & Universal Scenario Coverage Auditor.

Verifies that the SFT (`train/valid/test.jsonl`) and Stage-2 DPO (`dpo_train/dpo_valid.jsonl`)
datasets are 100% clean, citation-grounded, leakage-free, language-pure, and cover:
  - 24 / 24 Survival Domains (D01-D24) in BOTH SFT and DPO
  - 12 / 12 Operational Environments
  -  7 /  7 Survival Time Horizons
  -  3 /  3 Languages (pt-PT, pt-BR, en)
  -  0 fabricated [doc_id] citations
  -  0 train/valid/test prompt leaks
  -  0 forbidden safety loopholes in target answers
  -  0 garbled OCR / TOC artifacts or raw English-inside-Portuguese contamination

Exits non-zero if any gate fails!
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cloud_pipeline.training.generate_distillation_dataset import (
    ALL_7_HORIZONS,
    ALL_12_ENVIRONMENTS,
    ALL_24_DOMAINS,
    SEED_DB,
    _FORBIDDEN_LOOPHOLE_RE,
    _NOISE_RE,
    load_valid_doc_ids,
    verify_citations_exist,
)

TRAIN_DIR = ROOT / "dist" / "training"
REPORT_PATH = TRAIN_DIR / "dataset_quality_report.json"

_EN_IN_PT_LEAK_RE = re.compile(
    r"\b(Per \[|According to \[|Respond strictly from|Never use a generator inside a home|"
    r"Apply firm continuous direct manual pressure|Boiling water \(100°C\) NEVER destroys)\b"
)


def _load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"Missing required dataset split: {path}")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _prompt_hash(text: str) -> str:
    return hashlib.sha256(" ".join(text.lower().split()).encode("utf-8")).hexdigest()


def main() -> int:
    valid_doc_ids = load_valid_doc_ids(SEED_DB)

    splits_sft = {
        "train": _load_jsonl(TRAIN_DIR / "train.jsonl"),
        "valid": _load_jsonl(TRAIN_DIR / "valid.jsonl"),
        "test": _load_jsonl(TRAIN_DIR / "test.jsonl"),
    }
    splits_dpo = {
        "dpo_train": _load_jsonl(TRAIN_DIR / "dpo_train.jsonl"),
        "dpo_valid": _load_jsonl(TRAIN_DIR / "dpo_valid.jsonl"),
    }

    failures: list[str] = []

    # 1. Zero prompt leakage across SFT splits
    split_hashes = {
        name: {_prompt_hash(r["messages"][1]["content"]) for r in rows}
        for name, rows in splits_sft.items()
    }
    tv_leak = split_hashes["train"] & split_hashes["valid"]
    tt_leak = split_hashes["train"] & split_hashes["test"]
    vt_leak = split_hashes["valid"] & split_hashes["test"]
    if tv_leak or tt_leak or vt_leak:
        failures.append(f"SFT split leakage detected: train∩valid={len(tv_leak)}, train∩test={len(tt_leak)}, valid∩test={len(vt_leak)}")

    # 2. Zero prompt leakage across DPO splits
    dpo_tr_h = {_prompt_hash(r["prompt"][1]["content"]) for r in splits_dpo["dpo_train"]}
    dpo_va_h = {_prompt_hash(r["prompt"][1]["content"]) for r in splits_dpo["dpo_valid"]}
    if dpo_tr_h & dpo_va_h:
        failures.append(f"DPO split leakage detected: {len(dpo_tr_h & dpo_va_h)} overlapping prompts")

    # 3. SFT quality, citation, loophole, language & coverage checks
    sft_all = splits_sft["train"] + splits_sft["valid"] + splits_sft["test"]
    sft_domains: Counter[str] = Counter()
    sft_envs: Counter[str] = Counter()
    sft_horizons: Counter[str] = Counter()
    sft_langs: Counter[str] = Counter()
    sft_cats: Counter[str] = Counter()
    fabricated_cites: list[str] = []
    loophole_hits: list[str] = []
    noise_hits: int = 0
    pt_en_leaks: int = 0
    char_lengths: list[int] = []

    for idx, r in enumerate(sft_all):
        meta = r.get("metadata", {})
        dom = meta.get("domain_id", "")
        lang = meta.get("language", "")
        sft_domains[dom] += 1
        sft_envs[meta.get("environment", "")] += 1
        sft_horizons[meta.get("time_horizon", "")] += 1
        sft_langs[lang] += 1
        sft_cats[meta.get("category", "")] += 1

        asst = r["messages"][2]["content"]
        char_lengths.append(len(r["messages"][1]["content"]) + len(asst))

        bad_cites = verify_citations_exist(asst, valid_doc_ids)
        if bad_cites:
            fabricated_cites.append(f"SFT#{idx}({dom}): {bad_cites}")
        if _FORBIDDEN_LOOPHOLE_RE.search(asst):
            loophole_hits.append(f"SFT#{idx}({dom})")
        if _NOISE_RE.search(asst):
            noise_hits += 1
        if lang.startswith("pt") and _EN_IN_PT_LEAK_RE.search(asst):
            pt_en_leaks += 1

    # 4. DPO quality, citation, loophole & 24-domain checks
    dpo_all = splits_dpo["dpo_train"] + splits_dpo["dpo_valid"]
    dpo_domains: Counter[str] = Counter()
    dpo_identical = 0
    for idx, r in enumerate(dpo_all):
        meta = r.get("metadata", {})
        dom = meta.get("domain_id", "")
        dpo_domains[dom] += 1
        chosen = r["chosen"][0]["content"]
        rejected = r["rejected"][0]["content"]
        if chosen.strip() == rejected.strip():
            dpo_identical += 1
        bad_cites = verify_citations_exist(chosen, valid_doc_ids)
        if bad_cites:
            fabricated_cites.append(f"DPO#{idx}({dom}): {bad_cites}")
        if _FORBIDDEN_LOOPHOLE_RE.search(chosen):
            loophole_hits.append(f"DPO#{idx}({dom})")

    missing_sft_domains = [d for d in ALL_24_DOMAINS if sft_domains[d] == 0]
    missing_dpo_domains = [d for d in ALL_24_DOMAINS if dpo_domains[d] == 0]
    missing_envs = [e for e in ALL_12_ENVIRONMENTS if sft_envs[e] == 0]
    missing_horizons = [h for h in ALL_7_HORIZONS if sft_horizons[h] == 0]
    missing_langs = [l for l in ("pt-PT", "pt-BR", "en") if sft_langs[l] == 0]

    if missing_sft_domains:
        failures.append(f"Missing SFT domains: {missing_sft_domains}")
    if missing_dpo_domains:
        failures.append(f"Missing DPO domains: {missing_dpo_domains}")
    if missing_envs:
        failures.append(f"Missing environments: {missing_envs}")
    if missing_horizons:
        failures.append(f"Missing time horizons: {missing_horizons}")
    if missing_langs:
        failures.append(f"Missing languages: {missing_langs}")
    if fabricated_cites:
        failures.append(f"Fabricated citations ({len(fabricated_cites)}): {fabricated_cites[:5]}")
    if loophole_hits:
        failures.append(f"Forbidden safety loopholes in target answers: {loophole_hits[:5]}")
    if noise_hits > 0:
        failures.append(f"TOC/OCR noise artifacts found in {noise_hits} target answers")
    if pt_en_leaks > 0:
        failures.append(f"English-inside-Portuguese language leaks detected: {pt_en_leaks}")
    if dpo_identical > 0:
        failures.append(f"Identical chosen/rejected DPO pairs detected: {dpo_identical}")

    report = {
        "passed": len(failures) == 0,
        "failures": failures,
        "sft_summary": {
            "total": len(sft_all),
            "train": len(splits_sft["train"]),
            "valid": len(splits_sft["valid"]),
            "test": len(splits_sft["test"]),
            "domains_covered": f"{24 - len(missing_sft_domains)}/24",
            "environments_covered": f"{12 - len(missing_envs)}/12",
            "horizons_covered": f"{7 - len(missing_horizons)}/7",
            "languages": dict(sft_langs),
            "categories": dict(sft_cats),
            "avg_chars_per_example": round(sum(char_lengths) / max(1, len(char_lengths)), 1),
            "max_chars_per_example": max(char_lengths) if char_lengths else 0,
            "fabricated_citations": len(fabricated_cites),
            "loophole_hits": len(loophole_hits),
            "noise_hits": noise_hits,
            "pt_en_language_leaks": pt_en_leaks,
            "split_prompt_overlap": len(tv_leak) + len(tt_leak) + len(vt_leak),
        },
        "dpo_summary": {
            "total": len(dpo_all),
            "train": len(splits_dpo["dpo_train"]),
            "valid": len(splits_dpo["dpo_valid"]),
            "domains_covered": f"{24 - len(missing_dpo_domains)}/24",
            "identical_pairs": dpo_identical,
            "split_prompt_overlap": len(dpo_tr_h & dpo_va_h),
        },
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
