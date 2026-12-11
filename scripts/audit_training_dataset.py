#!/usr/bin/env python3
"""AEGIS-M4 Strict Training Dataset Quality & Universal Scenario Coverage Auditor (v3.0).

Enforces Principal-ML-Engineer quality gates BEFORE spending a single A100/Vertex AI GPU credit:
  - 24/24 survival domains in SFT (>=4/domain) AND 24/24 domains in DPO (>=3/domain, total >=72)
  - 12/12 operational environments & 7/7 survival time horizons
  - Balanced bilingual distribution (>=30% Portuguese pt-PT+pt-BR AND >=30% English in SFT & DPO)
  - High-signal ratio (>=55% curated/multi-turn/tool-dispatch/scenario/distilled; <=45% raw corpus extracts)
  - >=10 genuine multi-turn (>=2 turns) SFT conversations (pushback + progressive fault trees + Law 9)
  - 0 fabricated [doc_id] citations across ALL turns
  - 0 train/valid/test prompt leaks (SFT & DPO)
  - 0 OCR column-interleaving, <EMPTY> table pipes, bibliography dumps, mid-sentence lowercase chops, or outdated rules
  - 0 forbidden safety loopholes & 0 English-inside-Portuguese contamination
  - All examples fit comfortably within max_seq_length=4096 (est. tokens <= 3800)

Exits non-zero if ANY gate fails!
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
    _INTERLEAVED_CAPS_RE,
    _NOISE_RE,
    load_valid_doc_ids,
    verify_citations_exist,
)

TRAIN_DIR = ROOT / "dist" / "training"
REPORT_PATH = TRAIN_DIR / "dataset_quality_report.json"

_EN_IN_PT_LEAK_RE = re.compile(
    r"\b(Per \[|According to \[|Respond strictly from|Never use a generator inside a home|"
    r"Apply firm continuous direct manual pressure|Boiling water \(100°C\) NEVER destroys|"
    r"Governing equation/standard:)\b"
)
_MID_SENTENCE_CHOP_RE = re.compile(r"(?:Per|Segundo)\s+\[[^\]]+\]:\s*[a-z•\-*]")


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
        failures.append(f"SFT split leakage: train∩valid={len(tv_leak)}, train∩test={len(tt_leak)}, valid∩test={len(vt_leak)}")

    # 2. Zero prompt leakage across DPO splits
    dpo_tr_h = {_prompt_hash(r["prompt"][1]["content"]) for r in splits_dpo["dpo_train"]}
    dpo_va_h = {_prompt_hash(r["prompt"][1]["content"]) for r in splits_dpo["dpo_valid"]}
    if dpo_tr_h & dpo_va_h:
        failures.append(f"DPO split leakage: {len(dpo_tr_h & dpo_va_h)} overlapping prompts")

    # 3. SFT deep quality audit across ALL turns
    sft_all = splits_sft["train"] + splits_sft["valid"] + splits_sft["test"]
    sft_domains: Counter[str] = Counter()
    sft_envs: Counter[str] = Counter()
    sft_horizons: Counter[str] = Counter()
    sft_langs: Counter[str] = Counter()
    sft_cats: Counter[str] = Counter()
    sft_kinds: Counter[str] = Counter()
    multiturn_count = 0
    fabricated_cites: list[str] = []
    loophole_hits: list[str] = []
    noise_hits: list[str] = []
    interleaved_ocr_hits: list[str] = []
    chop_hits: list[str] = []
    pt_en_leaks: list[str] = []
    est_tokens_list: list[int] = []

    for idx, r in enumerate(sft_all):
        meta = r.get("metadata", {})
        dom = meta.get("domain_id", "")
        lang = meta.get("language", "")
        sft_domains[dom] += 1
        sft_envs[meta.get("environment", "")] += 1
        sft_horizons[meta.get("time_horizon", "")] += 1
        sft_langs[lang] += 1
        sft_cats[meta.get("category", "")] += 1
        sft_kinds[meta.get("source_kind", "")] += 1

        msgs = r["messages"]
        asst_turns = [m["content"] for m in msgs if m.get("role") == "assistant"]
        if len(asst_turns) >= 2:
            multiturn_count += 1

        total_chars = sum(len(m.get("content", "")) for m in msgs)
        est_tokens_list.append(int(total_chars / 3.4))

        for t_idx, asst in enumerate(asst_turns):
            tag = f"SFT#{idx}({dom},turn={t_idx+1})"
            bad_cites = verify_citations_exist(asst, valid_doc_ids)
            if bad_cites:
                fabricated_cites.append(f"{tag}: {bad_cites}")
            if _FORBIDDEN_LOOPHOLE_RE.search(asst):
                loophole_hits.append(tag)
            if _NOISE_RE.search(asst):
                noise_hits.append(tag)
            if _INTERLEAVED_CAPS_RE.search(asst):
                interleaved_ocr_hits.append(tag)
            if _MID_SENTENCE_CHOP_RE.search(asst):
                chop_hits.append(tag)
            if lang.startswith("pt") and _EN_IN_PT_LEAK_RE.search(asst):
                pt_en_leaks.append(tag)

    # 4. DPO deep quality audit
    dpo_all = splits_dpo["dpo_train"] + splits_dpo["dpo_valid"]
    dpo_domains: Counter[str] = Counter()
    dpo_langs: Counter[str] = Counter()
    dpo_identical = 0
    for idx, r in enumerate(dpo_all):
        meta = r.get("metadata", {})
        dom = meta.get("domain_id", "")
        lang = meta.get("language", "")
        dpo_domains[dom] += 1
        dpo_langs[lang] += 1
        chosen = r["chosen"][0]["content"]
        rejected = r["rejected"][0]["content"]
        if chosen.strip() == rejected.strip():
            dpo_identical += 1
        bad_cites = verify_citations_exist(chosen, valid_doc_ids)
        if bad_cites:
            fabricated_cites.append(f"DPO#{idx}({dom}): {bad_cites}")
        if _FORBIDDEN_LOOPHOLE_RE.search(chosen):
            loophole_hits.append(f"DPO#{idx}({dom})")
        if _NOISE_RE.search(chosen):
            noise_hits.append(f"DPO#{idx}({dom})")

    # 5. Coverage, Balance & High-Signal Ratios
    missing_sft_domains = [d for d in ALL_24_DOMAINS if sft_domains[d] == 0]
    thin_sft_domains = [d for d in ALL_24_DOMAINS if sft_domains[d] < 4]
    missing_dpo_domains = [d for d in ALL_24_DOMAINS if dpo_domains[d] == 0]
    thin_dpo_domains = [d for d in ALL_24_DOMAINS if dpo_domains[d] < 3]
    missing_envs = [e for e in ALL_12_ENVIRONMENTS if sft_envs[e] == 0]
    missing_horizons = [h for h in ALL_7_HORIZONS if sft_horizons[h] == 0]

    sft_pt_pct = round(100.0 * (sft_langs["pt-PT"] + sft_langs["pt-BR"]) / max(1, len(sft_all)), 1)
    sft_en_pct = round(100.0 * sft_langs["en"] / max(1, len(sft_all)), 1)
    dpo_pt_pct = round(100.0 * (dpo_langs["pt-PT"] + dpo_langs["pt-BR"]) / max(1, len(dpo_all)), 1)
    dpo_en_pct = round(100.0 * dpo_langs["en"] / max(1, len(dpo_all)), 1)

    raw_extract_pct = round(100.0 * sft_kinds["verified_corpus_extract"] / max(1, len(sft_all)), 1)
    high_signal_pct = round(100.0 - raw_extract_pct, 1)
    max_est_tokens = max(est_tokens_list) if est_tokens_list else 0

    if missing_sft_domains:
        failures.append(f"Missing SFT domains: {missing_sft_domains}")
    if thin_sft_domains:
        failures.append(f"Thin SFT domains (<4 examples): {thin_sft_domains}")
    if missing_dpo_domains or thin_dpo_domains:
        failures.append(f"Thin/missing DPO domains (<3 pairs/domain): {thin_dpo_domains}")
    if len(dpo_all) < 72:
        failures.append(f"Too few DPO pairs ({len(dpo_all)} < 72 required)")
    if missing_envs:
        failures.append(f"Missing environments: {missing_envs}")
    if missing_horizons:
        failures.append(f"Missing time horizons: {missing_horizons}")
    if sft_pt_pct < 30.0 or sft_en_pct < 30.0:
        failures.append(f"SFT language imbalance: PT={sft_pt_pct}%, EN={sft_en_pct}% (both must be >=30%)")
    if dpo_pt_pct < 30.0 or dpo_en_pct < 30.0:
        failures.append(f"DPO language imbalance: PT={dpo_pt_pct}%, EN={dpo_en_pct}% (both must be >=30%)")
    if high_signal_pct < 55.0:
        failures.append(f"High-signal ratio too low: {high_signal_pct}% (<55% required; raw extracts={raw_extract_pct}%)")
    if multiturn_count < 10:
        failures.append(f"Too few multi-turn conversations: {multiturn_count} (<10 required)")
    if max_est_tokens > 3800:
        failures.append(f"Example exceeds safe 4096-token budget: max_est_tokens={max_est_tokens}")
    if fabricated_cites:
        failures.append(f"Fabricated citations ({len(fabricated_cites)}): {fabricated_cites[:5]}")
    if loophole_hits:
        failures.append(f"Forbidden safety loopholes: {loophole_hits[:5]}")
    if noise_hits:
        failures.append(f"OCR/table/bibliography/outdated noise hits ({len(noise_hits)}): {noise_hits[:5]}")
    if interleaved_ocr_hits:
        failures.append(f"Interleaved multi-column OCR gibberish ({len(interleaved_ocr_hits)}): {interleaved_ocr_hits[:5]}")
    if chop_hits:
        failures.append(f"Lowercase mid-sentence fragment chops ({len(chop_hits)}): {chop_hits[:5]}")
    if pt_en_leaks:
        failures.append(f"English-inside-Portuguese leaks ({len(pt_en_leaks)}): {pt_en_leaks[:5]}")
    if dpo_identical > 0:
        failures.append(f"Identical chosen/rejected DPO pairs: {dpo_identical}")

    report = {
        "schema_version": "3.0",
        "passed": len(failures) == 0,
        "failures": failures,
        "sft_summary": {
            "total": len(sft_all),
            "train": len(splits_sft["train"]),
            "valid": len(splits_sft["valid"]),
            "test": len(splits_sft["test"]),
            "multiturn_conversations": multiturn_count,
            "domains_covered": f"{24 - len(missing_sft_domains)}/24",
            "min_examples_per_domain": min(sft_domains[d] for d in ALL_24_DOMAINS),
            "environments_covered": f"{12 - len(missing_envs)}/12",
            "horizons_covered": f"{7 - len(missing_horizons)}/7",
            "languages": dict(sft_langs),
            "pt_pct": sft_pt_pct,
            "en_pct": sft_en_pct,
            "high_signal_pct": high_signal_pct,
            "raw_extract_pct": raw_extract_pct,
            "source_kinds": dict(sft_kinds),
            "avg_est_tokens": round(sum(est_tokens_list) / max(1, len(est_tokens_list)), 1),
            "max_est_tokens": max_est_tokens,
            "fabricated_citations": len(fabricated_cites),
            "loophole_hits": len(loophole_hits),
            "noise_hits": len(noise_hits),
            "interleaved_ocr_hits": len(interleaved_ocr_hits),
            "mid_sentence_chop_hits": len(chop_hits),
            "pt_en_language_leaks": len(pt_en_leaks),
            "split_prompt_overlap": len(tv_leak) + len(tt_leak) + len(vt_leak),
        },
        "dpo_summary": {
            "total": len(dpo_all),
            "train": len(splits_dpo["dpo_train"]),
            "valid": len(splits_dpo["dpo_valid"]),
            "domains_covered": f"{24 - len(missing_dpo_domains)}/24",
            "min_pairs_per_domain": min(dpo_domains[d] for d in ALL_24_DOMAINS),
            "languages": dict(dpo_langs),
            "pt_pct": dpo_pt_pct,
            "en_pct": dpo_en_pct,
            "identical_pairs": dpo_identical,
            "split_prompt_overlap": len(dpo_tr_h & dpo_va_h),
        },
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
