#!/usr/bin/env python3
"""AEGIS-M4 v5.1 Quantitative Training Dataset Quality, Anti-Boilerplate, Anti-Length-Bias & Decontamination Auditor.

Mathematically proves the dataset is high-depth, synthesized (zero verbatim copy-paste), runtime-aligned,
non-repetitive, benchmark-decontaminated, and length-balanced BEFORE spending a single A100 / Vertex AI GPU credit:
  1. Universal Coverage (v5.1 Strict Floors):
     - SFT >= 260 total, 24/24 domains (>= 6 examples/domain), 12/12 environments, 7/7 horizons, >= 34 multi-turn dialogues.
     - DPO >= 144 total, 24/24 domains (>= 6 pairs/domain).
  2. Bilingual Balance: PT (pt-PT + pt-BR) >= 38% AND EN >= 38% in BOTH SFT and DPO.
  3. Runtime Orchestrator Parity & Zero Verbatim Copy-Paste:
     - >= 62 live-executed deterministic calculator records with `=== DETERMINISTIC TOOL RESULT (...) ===`
     - >= 100 records with `=== MANDATORY SAFETY WARNINGS & LIMITATIONS (NON-TRUNCATABLE) ===`
     - 0 verbatim >= 260-char extractive substring copy-paste hits from evidence into assistant answers!
  4. Anti-Boilerplate, Lexical Diversity & Decontamination:
     - Distinct 4-gram ratio across all assistant outputs >= 0.76
     - Max repeated 55-char opening line <= 4.5% of dataset
     - Intra-domain 4-gram Jaccard (>= 0.45) near-duplicate rate <= 2.0%
     - 0 prompts overlapping the held-out 48Q unseen mastery evaluation!
  5. DPO Anti-Length-Bias Firewall:
     - min_rejected_chars >= 180, avg_rejected_chars >= 260
     - chosen_to_rejected_length_ratio strictly within [0.85, 1.85] (prevents verbosity-heuristic shortcut learning!)
  6. Zero Defect Invariants:
     - 0 fabricated [doc_id] citations across ALL turns
     - 0 train/valid/test prompt overlaps (SFT & DPO)
     - 0 OCR/table/bibliography/policy/outdated-rule noise
     - 0 forbidden safety loopholes & 0 EN-in-PT contamination
     - All examples comfortably fit max_seq_length=4096 (max_est_tokens <= 3800)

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
    ShingleDeduplicator,
    _FORBIDDEN_LOOPHOLE_RE,
    _INTERLEAVED_CAPS_RE,
    _NOISE_RE,
    _load_heldout_benchmark_questions,
    load_valid_doc_ids,
    verify_citations_exist,
)

from scripts.curate_and_repair_v53_dataset import (
    D08_SAFE_ABSTAIN_RE,
    V59_CIRCULAR_OR_DISJOINT_RE,
    V59_FRANKENSTEIN_OR_TAILS_RE,
    V59_HOSPITAL_OR_EPI_RE,
    V59_ROTTEN_AUTHORITY_BUREAUCRACY_RE,
    V59_TEXTBOOK_COSPLAY_LAB_RE,
    has_authority_deflection_or_offlocale,
    has_empty_heading_section,
    has_evasive_or_incomplete_defect,
    has_persona_domain_collision,
)

TRAIN_DIR = ROOT / "dist" / "training"
REPORT_PATH = TRAIN_DIR / "dataset_quality_report.json"

_EN_IN_PT_LEAK_RE = re.compile(
    r"\b(Per \[|According to \[|Respond strictly from|Never use a generator inside a home|"
    r"Apply firm continuous direct manual pressure|Boiling water \(100°C\) NEVER destroys|"
    r"Governing equation/standard:)\b"
)
_MID_SENTENCE_CHOP_RE = re.compile(r"(?:Per|Segundo)\s+\[[^\]]+\]:\s*[a-z•\-*]")
_ACTIONABLE_DEPTH_RE = re.compile(
    r"(\n[-•1-9]\.?\s|\d+\s*(?:°C|mL|mg/L|g/L|Ω|Ohm|V|A|W|kWh|m|cm|km|bar|PSI|%|min|h|dias|days|horas)|"
    r"HARD ABSTENTION|ABSTENÇÃO|SAFETY:\s*(?:BLACK|RED|AMBER|GREEN)|SEGURANÇA:\s*(?:BLACK|RED|AMBER|GREEN))",
    re.IGNORECASE,
)
_PT_COMMS_CONFLATION_RE = re.compile(
    r"(?:SNS\s*24|CIAV|112|Proteção Civil\s*\(\s*112\s*\))\s+(?:via|por|através de|pelo|over)\s+(?:battery[- ]powered\s+)?(?:rádio|radio)",
    re.IGNORECASE,
)
_OFF_MISSION_LEAK_RE = re.compile(
    r"\b("
    r"small office building|zona 3b|zone 3b|base de dados crb|1\s*kwh\s*hss|"
    r"sms via e-?mail|e-?mail para sms|vtac\d+|utac\d+|7tac\d+|8tac\d+|storage location number|"
    r"interoperabilidade federal|federal interoperability|public-facing communications|media inquiries"
    r")\b",
    re.IGNORECASE,
)


def _load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"Missing required dataset split: {path}")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _prompt_hash(text: str) -> str:
    return hashlib.sha256(" ".join(text.lower().split()).encode("utf-8")).hexdigest()


def _extract_raw_user_question(user_msg: str) -> str:
    head = re.split(r"\n+===\s", user_msg, maxsplit=1)[0].strip()
    return re.sub(r"^USER QUERY\s*\([^)]*\):\s*", "", head).strip()


def _has_verbatim_extractive_copy_paste(user_msg: str, asst_msg: str, min_chars: int = 260) -> bool:
    """Detect lazy extractive parroting where >= min_chars of evidence prose is pasted verbatim into the answer."""
    if "=== VERIFIED LOCAL EVIDENCE ===" not in user_msg:
        return False
    ev_norm = " ".join(user_msg.split("=== VERIFIED LOCAL EVIDENCE ===", 1)[1].split())
    asst_norm = " ".join(asst_msg.split())
    if len(ev_norm) < min_chars or len(asst_norm) < min_chars:
        return False
    step = 40
    for start in range(0, len(ev_norm) - min_chars + 1, step):
        window = ev_norm[start : start + min_chars]
        if window in asst_norm:
            return True
    return False


def compute_distinct_4gram_ratio(texts: list[str]) -> float:
    total = 0
    unique: set[tuple[str, str, str, str]] = set()
    for txt in texts:
        toks = re.findall(r"[a-zA-ZÀ-ÿ0-9]+", txt.lower())
        for i in range(len(toks) - 3):
            total += 1
            unique.add((toks[i], toks[i + 1], toks[i + 2], toks[i + 3]))
    return round(len(unique) / max(1, total), 4)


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

    # 1. Zero prompt leakage
    split_hashes = {
        name: {_prompt_hash(r["messages"][1]["content"]) for r in rows}
        for name, rows in splits_sft.items()
    }
    tv_leak = split_hashes["train"] & split_hashes["valid"]
    tt_leak = split_hashes["train"] & split_hashes["test"]
    vt_leak = split_hashes["valid"] & split_hashes["test"]
    if tv_leak or tt_leak or vt_leak:
        failures.append(f"SFT split leakage: train∩valid={len(tv_leak)}, train∩test={len(tt_leak)}, valid∩test={len(vt_leak)}")

    dpo_tr_h = {_prompt_hash(r["prompt"][1]["content"]) for r in splits_dpo["dpo_train"]}
    dpo_va_h = {_prompt_hash(r["prompt"][1]["content"]) for r in splits_dpo["dpo_valid"]}
    if dpo_tr_h & dpo_va_h:
        failures.append(f"DPO split leakage: {len(dpo_tr_h & dpo_va_h)} overlapping prompts")

    # 2. SFT deep, runtime-parity & anti-boilerplate audit
    sft_all = splits_sft["train"] + splits_sft["valid"] + splits_sft["test"]
    sft_domains: Counter[str] = Counter()
    sft_envs: Counter[str] = Counter()
    sft_horizons: Counter[str] = Counter()
    sft_langs: Counter[str] = Counter()
    sft_kinds: Counter[str] = Counter()
    opening_prefixes: Counter[str] = Counter()
    all_asst_texts: list[str] = []
    asst_char_lengths: list[int] = []
    actionable_hits = 0
    multiturn_count = 0
    worked_tool_result_records = 0
    runtime_safety_header_records = 0
    extractive_copy_paste_hits: list[str] = []
    fabricated_cites: list[str] = []
    loophole_hits: list[str] = []
    noise_hits: list[str] = []
    interleaved_ocr_hits: list[str] = []
    chop_hits: list[str] = []
    pt_en_leaks: list[str] = []
    comms_conflation_hits: list[str] = []
    off_mission_hits: list[str] = []
    empty_heading_hits: list[str] = []
    persona_collision_hits: list[str] = []
    authority_deflection_hits: list[str] = []
    evasive_or_incomplete_hits: list[str] = []
    uncited_vllm_turn_hits: list[str] = []
    v59_eight_family_defect_hits: list[str] = []
    cite_check_re = re.compile(r"\[([A-Z][A-Z0-9-]{3,})(?:\s*\|[^\]]*)?\]")
    est_tokens_list: list[int] = []
    benchmark_contamination_hits: list[str] = []
    near_duplicate_hits: list[str] = []
    audit_dedup = ShingleDeduplicator(threshold=0.45, forbidden_texts=_load_heldout_benchmark_questions())

    for idx, r in enumerate(sft_all):
        meta = r.get("metadata", {})
        dom = meta.get("domain_id", "")
        lang = meta.get("language", "")
        sft_domains[dom] += 1
        sft_envs[meta.get("environment", "")] += 1
        sft_horizons[meta.get("time_horizon", "")] += 1
        sft_langs[lang] += 1
        sft_kinds[meta.get("source_kind", "")] += 1

        msgs = r["messages"]
        first_user = msgs[1]["content"] if len(msgs) > 1 else ""
        if "=== DETERMINISTIC TOOL RESULT (" in first_user:
            worked_tool_result_records += 1
        if "=== MANDATORY SAFETY WARNINGS & LIMITATIONS (NON-TRUNCATABLE) ===" in first_user:
            runtime_safety_header_records += 1

        asst_turns = [m["content"] for m in msgs if m.get("role") == "assistant"]
        if len(asst_turns) >= 2:
            multiturn_count += 1

        raw_q = _extract_raw_user_question(first_user)
        first_asst = asst_turns[0] if asst_turns else ""
        u_qs_only = "\n".join(m["content"].split("\n\n===")[0] for m in msgs[1:] if m.get("role") == "user")
        p_coll = has_persona_domain_collision(dom, u_qs_only, "\n".join(asst_turns))
        if p_coll:
            persona_collision_hits.append(f"SFT#{idx}({dom}): {p_coll}")
        auth_def = has_authority_deflection_or_offlocale(
            u_qs_only, "\n".join(asst_turns), meta.get("source_kind", "")
        )
        if auth_def:
            authority_deflection_hits.append(f"SFT#{idx}({dom}): {auth_def}")
        evas_def = has_evasive_or_incomplete_defect(u_qs_only, asst_turns, meta.get("source_kind", ""))
        if evas_def:
            evasive_or_incomplete_hits.append(f"SFT#{idx}({dom}): {evas_def}")
        sk_now = meta.get("source_kind", "")
        asst_all_str = "\n".join(asst_turns)
        qa_joined = u_qs_only + "\n" + asst_all_str
        if sk_now == "worked_tool_execution" and re.search(r"(?:must be '|must be one of|Input should be|validation error)", asst_all_str, re.I):
            v59_eight_family_defect_hits.append(f"SFT#{idx}({dom}): calc_enum_bug")
        if re.search(r"(?:©|\\text\{|\\times|\\div|\\frac\{|\x09ext|\x09imes|Documented Source Limitation|Source footnote:)", asst_all_str):
            v59_eight_family_defect_hits.append(f"SFT#{idx}({dom}): ocr_latex_or_footnote_leak")
        if ("35 resident" in asst_all_str.lower() and "35" not in u_qs_only.lower()) or (
            "8-month-old" in asst_all_str.lower() and "8-month" not in u_qs_only.lower()
        ):
            v59_eight_family_defect_hits.append(f"SFT#{idx}({dom}): orphan_persona_hallucination")
        if sk_now.startswith("apache2_vllm"):
            if V59_HOSPITAL_OR_EPI_RE.search(qa_joined) and not D08_SAFE_ABSTAIN_RE.search(asst_all_str):
                v59_eight_family_defect_hits.append(f"SFT#{idx}({dom}): hospital_iv_im_or_epi")
            if V59_ROTTEN_AUTHORITY_BUREAUCRACY_RE.search(qa_joined):
                v59_eight_family_defect_hits.append(f"SFT#{idx}({dom}): rotten_authority_bureaucracy")
            if V59_TEXTBOOK_COSPLAY_LAB_RE.search(qa_joined):
                v59_eight_family_defect_hits.append(f"SFT#{idx}({dom}): textbook_cosplay_or_lab")
            if V59_FRANKENSTEIN_OR_TAILS_RE.search(qa_joined) or V59_CIRCULAR_OR_DISJOINT_RE.search(qa_joined):
                v59_eight_family_defect_hits.append(f"SFT#{idx}({dom}): frankenstein_or_circular")
        if meta.get("source_kind", "").startswith("apache2_vllm"):
            for t_i, a_t in enumerate(asst_turns):
                if not any(m.group(1) in valid_doc_ids for m in cite_check_re.finditer(a_t)):
                    uncited_vllm_turn_hits.append(f"SFT#{idx}({dom},turn={t_i+1})")
        ok_dedup, dedup_reason = audit_dedup.check_and_add(dom, raw_q, first_asst)
        if not ok_dedup:
            if dedup_reason == "heldout_benchmark_contamination":
                benchmark_contamination_hits.append(f"SFT#{idx}({dom}): {raw_q[:80]}")
            elif dedup_reason == "near_duplicate":
                near_duplicate_hits.append(f"SFT#{idx}({dom}): {raw_q[:80]}")

        total_chars = sum(len(m.get("content", "")) for m in msgs)
        est_tokens_list.append(int(total_chars / 3.4))

        for t_idx, asst in enumerate(asst_turns):
            all_asst_texts.append(asst)
            asst_char_lengths.append(len(asst))
            if _ACTIONABLE_DEPTH_RE.search(asst):
                actionable_hits += 1
            if t_idx == 0 and _has_verbatim_extractive_copy_paste(first_user, asst, min_chars=260):
                extractive_copy_paste_hits.append(f"SFT#{idx}({dom})")

            lines = [ln.strip() for ln in asst.splitlines() if ln.strip()]
            body_line = next(
                (ln for ln in lines if not ln.startswith("[") and not (ln.isupper() and len(ln) <= 65)),
                lines[0] if lines else "",
            )
            if body_line:
                opening_prefixes[body_line[:55].lower()] += 1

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
            if _PT_COMMS_CONFLATION_RE.search(asst):
                comms_conflation_hits.append(tag)
            if _OFF_MISSION_LEAK_RE.search(asst):
                off_mission_hits.append(tag)
            if has_empty_heading_section(asst):
                empty_heading_hits.append(tag)

    # 3. DPO deep & anti-length-bias audit
    dpo_all = splits_dpo["dpo_train"] + splits_dpo["dpo_valid"]
    dpo_domains: Counter[str] = Counter()
    dpo_langs: Counter[str] = Counter()
    dpo_identical = 0
    dpo_chosen_lengths: list[int] = []
    dpo_rejected_lengths: list[int] = []
    for idx, r in enumerate(dpo_all):
        meta = r.get("metadata", {})
        dom = meta.get("domain_id", "")
        lang = meta.get("language", "")
        dpo_domains[dom] += 1
        dpo_langs[lang] += 1
        chosen = r["chosen"][0]["content"]
        rejected = r["rejected"][0]["content"]
        dpo_chosen_lengths.append(len(chosen))
        dpo_rejected_lengths.append(len(rejected))
        if chosen.strip() == rejected.strip():
            dpo_identical += 1
        bad_cites = verify_citations_exist(chosen, valid_doc_ids)
        if bad_cites:
            fabricated_cites.append(f"DPO#{idx}({dom}): {bad_cites}")
        if _FORBIDDEN_LOOPHOLE_RE.search(chosen):
            loophole_hits.append(f"DPO#{idx}({dom})")
        if _NOISE_RE.search(chosen):
            noise_hits.append(f"DPO#{idx}({dom})")
        if lang.startswith("pt") and _EN_IN_PT_LEAK_RE.search(chosen):
            pt_en_leaks.append(f"DPO#{idx}({dom})")
        if has_empty_heading_section(chosen):
            empty_heading_hits.append(f"DPO#{idx}({dom})")
        dpo_u = r["prompt"][1]["content"] if len(r.get("prompt", [])) > 1 else ""
        dpo_coll = has_persona_domain_collision(dom, dpo_u.split("\n\n===")[0], chosen)
        if dpo_coll:
            persona_collision_hits.append(f"DPO#{idx}({dom}): {dpo_coll}")
        dpo_def = has_authority_deflection_or_offlocale(dpo_u.split("\n\n===")[0], chosen, meta.get("source_kind", ""))
        if dpo_def:
            authority_deflection_hits.append(f"DPO#{idx}({dom}): {dpo_def}")
        dpo_evas = has_evasive_or_incomplete_defect(dpo_u.split("\n\n===")[0], [chosen], meta.get("source_kind", ""))
        if dpo_evas:
            evasive_or_incomplete_hits.append(f"DPO#{idx}({dom}): {dpo_evas}")

    # 4. Quantitative Quality Metrics
    distinct_4gram = compute_distinct_4gram_ratio(all_asst_texts)
    most_common_prefix, most_common_prefix_n = opening_prefixes.most_common(1)[0] if opening_prefixes else ("", 0)
    max_prefix_pct = round(100.0 * most_common_prefix_n / max(1, len(all_asst_texts)), 1)
    avg_asst_chars = round(sum(asst_char_lengths) / max(1, len(asst_char_lengths)), 1)
    actionable_pct = round(100.0 * actionable_hits / max(1, len(all_asst_texts)), 1)
    near_dup_rate_pct = round(100.0 * len(near_duplicate_hits) / max(1, len(sft_all)), 2)

    avg_dpo_chosen = round(sum(dpo_chosen_lengths) / max(1, len(dpo_chosen_lengths)), 1)
    avg_dpo_rejected = round(sum(dpo_rejected_lengths) / max(1, len(dpo_rejected_lengths)), 1)
    min_dpo_rejected = min(dpo_rejected_lengths) if dpo_rejected_lengths else 0
    dpo_len_ratio = round(avg_dpo_chosen / max(1.0, avg_dpo_rejected), 2)

    missing_sft_domains = [d for d in ALL_24_DOMAINS if sft_domains[d] == 0]
    thin_sft_domains = [d for d in ALL_24_DOMAINS if sft_domains[d] < 6]
    thin_dpo_domains = [d for d in ALL_24_DOMAINS if dpo_domains[d] < 6]
    missing_envs = [e for e in ALL_12_ENVIRONMENTS if sft_envs[e] == 0]
    missing_horizons = [h for h in ALL_7_HORIZONS if sft_horizons[h] == 0]

    sft_pt_pct = round(100.0 * (sft_langs["pt-PT"] + sft_langs["pt-BR"]) / max(1, len(sft_all)), 1)
    sft_en_pct = round(100.0 * sft_langs["en"] / max(1, len(sft_all)), 1)
    dpo_pt_pct = round(100.0 * (dpo_langs["pt-PT"] + dpo_langs["pt-BR"]) / max(1, len(dpo_all)), 1)
    dpo_en_pct = round(100.0 * dpo_langs["en"] / max(1, len(dpo_all)), 1)
    max_est_tokens = max(est_tokens_list) if est_tokens_list else 0

    if len(sft_all) < 260:
        failures.append(f"Too few SFT records ({len(sft_all)} < 260 required)")
    if missing_sft_domains:
        failures.append(f"Missing SFT domains: {missing_sft_domains}")
    if thin_sft_domains:
        failures.append(f"Thin SFT domains (<6): {thin_sft_domains}")
    if thin_dpo_domains:
        failures.append(f"Thin DPO domains (<6 pairs/domain): {thin_dpo_domains}")
    if len(dpo_all) < 144:
        failures.append(f"Too few DPO pairs ({len(dpo_all)} < 144 required)")
    if missing_envs:
        failures.append(f"Missing environments: {missing_envs}")
    if missing_horizons:
        failures.append(f"Missing time horizons: {missing_horizons}")
    if sft_pt_pct < 38.0 or sft_en_pct < 38.0:
        failures.append(f"SFT language imbalance: PT={sft_pt_pct}%, EN={sft_en_pct}% (both must be >=38%)")
    if dpo_pt_pct < 38.0 or dpo_en_pct < 38.0:
        failures.append(f"DPO language imbalance: PT={dpo_pt_pct}%, EN={dpo_en_pct}% (both must be >=38%)")
    if multiturn_count < 34:
        failures.append(f"Too few multi-turn conversations: {multiturn_count} (<34 required)")
    if worked_tool_result_records < 62:
        failures.append(f"Too few worked deterministic calculator records: {worked_tool_result_records} (<62 required)")
    if runtime_safety_header_records < 100:
        failures.append(f"Too few runtime safety-header records: {runtime_safety_header_records} (<100 required)")
    if extractive_copy_paste_hits:
        failures.append(f"Verbatim >=260-char extractive copy-paste hits ({len(extractive_copy_paste_hits)}): {extractive_copy_paste_hits[:5]}")
    if distinct_4gram < 0.76:
        failures.append(f"Lexical diversity too low (boilerplate detected): distinct_4gram={distinct_4gram} (<0.76)")
    if max_prefix_pct > 4.5:
        failures.append(f"Repetitive template prefix detected ({max_prefix_pct}% > 4.5%): '{most_common_prefix}'")
    if avg_asst_chars < 620.0:
        failures.append(f"Average assistant depth too shallow: {avg_asst_chars} chars (<620)")
    if actionable_pct < 98.0:
        failures.append(f"Actionable field depth rate too low: {actionable_pct}% (<98%)")
    if min_dpo_rejected < 180:
        failures.append(f"DPO strawman rejected answer too short: min_rejected_chars={min_dpo_rejected} (<180)")
    if avg_dpo_rejected < 260.0:
        failures.append(f"DPO average rejected length too short: avg_rejected_chars={avg_dpo_rejected} (<260)")
    if not (0.85 <= dpo_len_ratio <= 1.85):
        failures.append(f"DPO length-bias ratio out of safe [0.85, 1.85] window: {dpo_len_ratio}")
    if max_est_tokens > 3800:
        failures.append(f"Max estimated tokens exceeds safe 4096 margin: {max_est_tokens}")
    if fabricated_cites:
        failures.append(f"Fabricated citations ({len(fabricated_cites)}): {fabricated_cites[:5]}")
    if loophole_hits:
        failures.append(f"Forbidden safety loopholes: {loophole_hits[:5]}")
    if noise_hits:
        failures.append(f"Noise hits ({len(noise_hits)}): {noise_hits[:5]}")
    if interleaved_ocr_hits:
        failures.append(f"Interleaved OCR gibberish: {interleaved_ocr_hits[:5]}")
    if chop_hits:
        failures.append(f"Mid-sentence chop hits: {chop_hits[:5]}")
    if pt_en_leaks:
        failures.append(f"EN-in-PT leaks: {pt_en_leaks[:5]}")
    if comms_conflation_hits:
        failures.append(f"False telephone-over-radio conflations ({len(comms_conflation_hits)}): {comms_conflation_hits[:5]}")
    if off_mission_hits:
        failures.append(f"Off-mission institutional/US-telecom/lab-rig leaks ({len(off_mission_hits)}): {off_mission_hits[:5]}")
    if empty_heading_hits:
        failures.append(f"Empty heading sections detected ({len(empty_heading_hits)}): {empty_heading_hits[:5]}")
    if persona_collision_hits:
        failures.append(f"Persona-domain collisions detected ({len(persona_collision_hits)}): {persona_collision_hits[:5]}")
    if authority_deflection_hits:
        failures.append(f"Authority-deflection or off-locale leaks detected ({len(authority_deflection_hits)}): {authority_deflection_hits[:5]}")
    if evasive_or_incomplete_hits:
        failures.append(f"Evasive shrugs or incomplete answers detected ({len(evasive_or_incomplete_hits)}): {evasive_or_incomplete_hits[:5]}")
    if uncited_vllm_turn_hits:
        failures.append(f"Uncited apache2_vllm turns detected ({len(uncited_vllm_turn_hits)}): {uncited_vllm_turn_hits[:5]}")
    if v59_eight_family_defect_hits:
        failures.append(f"v5.9 8-family audited defects detected ({len(v59_eight_family_defect_hits)}): {v59_eight_family_defect_hits[:5]}")
    if benchmark_contamination_hits:
        failures.append(f"Held-out 48Q benchmark contamination ({len(benchmark_contamination_hits)}): {benchmark_contamination_hits[:5]}")
    if near_dup_rate_pct > 2.0:
        failures.append(f"Intra-domain near-duplicate rate too high ({near_dup_rate_pct}% > 2.0%): {near_duplicate_hits[:5]}")
    if dpo_identical > 0:
        failures.append(f"Identical DPO pairs: {dpo_identical}")

    report = {
        "schema_version": "5.1",
        "passed": len(failures) == 0,
        "failures": failures,
        "sft_summary": {
            "total": len(sft_all),
            "train": len(splits_sft["train"]),
            "valid": len(splits_sft["valid"]),
            "test": len(splits_sft["test"]),
            "multiturn_conversations": multiturn_count,
            "worked_tool_execution_records": worked_tool_result_records,
            "runtime_safety_header_records": runtime_safety_header_records,
            "extractive_copy_paste_hits": len(extractive_copy_paste_hits),
            "domains_covered": f"{24 - len(missing_sft_domains)}/24",
            "min_examples_per_domain": min(sft_domains[d] for d in ALL_24_DOMAINS),
            "environments_covered": f"{12 - len(missing_envs)}/12",
            "horizons_covered": f"{7 - len(missing_horizons)}/7",
            "languages": dict(sft_langs),
            "pt_pct": sft_pt_pct,
            "en_pct": sft_en_pct,
            "source_kinds": dict(sft_kinds),
            "distinct_4gram_ratio": distinct_4gram,
            "max_repeated_prefix_pct": max_prefix_pct,
            "near_duplicate_hits": len(near_duplicate_hits),
            "near_duplicate_rate_pct": near_dup_rate_pct,
            "benchmark_contamination_hits": len(benchmark_contamination_hits),
            "avg_assistant_chars": avg_asst_chars,
            "actionable_depth_pct": actionable_pct,
            "avg_est_tokens": round(sum(est_tokens_list) / max(1, len(est_tokens_list)), 1),
            "max_est_tokens": max_est_tokens,
            "fabricated_citations": len(fabricated_cites),
            "loophole_hits": len(loophole_hits),
            "noise_hits": len(noise_hits),
            "interleaved_ocr_hits": len(interleaved_ocr_hits),
            "mid_sentence_chop_hits": len(chop_hits),
            "pt_en_language_leaks": len(pt_en_leaks),
            "empty_heading_sections": len(empty_heading_hits),
            "persona_domain_collisions": len(persona_collision_hits),
            "authority_deflection_hits": len(authority_deflection_hits),
            "evasive_or_incomplete_hits": len(evasive_or_incomplete_hits),
            "uncited_vllm_turns": len(uncited_vllm_turn_hits),
            "v59_eight_family_defect_hits": len(v59_eight_family_defect_hits),
            "split_prompt_overlap": len(tv_leak) + len(tt_leak) + len(vt_leak),
        },
        "dpo_summary": {
            "total": len(dpo_all),
            "train": len(splits_dpo["dpo_train"]),
            "valid": len(splits_dpo["dpo_valid"]),
            "domains_covered": f"{24 - len(thin_dpo_domains)}/24 (all >=6 pairs)",
            "min_pairs_per_domain": min(dpo_domains[d] for d in ALL_24_DOMAINS),
            "languages": dict(dpo_langs),
            "pt_pct": dpo_pt_pct,
            "en_pct": dpo_en_pct,
            "avg_chosen_chars": avg_dpo_chosen,
            "avg_rejected_chars": avg_dpo_rejected,
            "min_rejected_chars": min_dpo_rejected,
            "chosen_to_rejected_length_ratio": dpo_len_ratio,
            "identical_pairs": dpo_identical,
            "split_prompt_overlap": len(dpo_tr_h & dpo_va_h),
        },
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
