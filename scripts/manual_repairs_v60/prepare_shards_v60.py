#!/usr/bin/env python3
"""Prepare all weak & legacy records across AEGIS-M4 for 100% manual domain-agent rewriting (v6.0)."""

from __future__ import annotations

import json
import re
import sqlite3
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path("/Users/guilhermeab/.gemini/antigravity/scratch/AEGIS-M4")
sys.path.insert(0, str(ROOT))

from cloud_pipeline.training.expand_v56_zero_rescue_a100 import load_clean_evidence_by_domain
from cloud_pipeline.training.generate_distillation_dataset import (
    ALL_7_HORIZONS,
    ALL_12_ENVIRONMENTS,
    SEED_DB,
    _make_dpo_record,
    _make_sft_record,
    load_valid_doc_ids,
)
from cloud_pipeline.training.gold_domain_reinforcements_v53 import V53_REINFORCEMENT_EXEMPLARS
from cloud_pipeline.training.gold_encyclopedic_gaps_v54_part1 import V54_GAPS_PART1
from cloud_pipeline.training.gold_encyclopedic_gaps_v54_part2 import V54_GAPS_PART2
from cloud_pipeline.training.gold_encyclopedic_gaps_v54_part3 import V54_GAPS_PART3
from cloud_pipeline.training.gold_self_reliance_replacements_v55 import V55_SELF_RELIANCE_EXEMPLARS
from cloud_pipeline.training.gold_zero_defect_replacements_v59 import V59_ZERO_DEFECT_REPLACEMENTS
from cloud_pipeline.training.local_depth_and_physics_repair_v58 import (
    convert_imperial_in_en,
    repair_json_latex_corruptions,
    rewrite_trailing_authority_lines_autonomously,
)
from cloud_pipeline.training.worked_calculator_expansion_v56 import build_expanded_worked_calculator_v56_records
from cloud_pipeline.training.worked_calculator_scenarios import build_worked_calculator_sft_records
from scripts.curate_and_repair_v53_dataset import (
    D08_SAFE_ABSTAIN_RE,
    V59_CIRCULAR_OR_DISJOINT_RE,
    V59_FRANKENSTEIN_OR_TAILS_RE,
    V59_HOSPITAL_OR_EPI_RE,
    V59_ROTTEN_AUTHORITY_BUREAUCRACY_RE,
    V59_TEXTBOOK_COSPLAY_LAB_RE,
    _fetch_evidence_block,
    convert_imperial_in_pt,
    reframe_grid_down_emergency_calls,
)

OUT_DIR = Path("/Users/guilhermeab/.gemini/antigravity/brain/f5242fac-5b6e-483a-8449-0fb84cad6626/scratch/manual_repairs_v60")
V57_TAR = Path("/Users/guilhermeab/.gemini/antigravity/brain/f5242fac-5b6e-483a-8449-0fb84cad6626/scratch/cloud_dataset_v56/aegis_v57_zero_evasion_curated_final.tar.gz")
V55_TAR = Path("/Users/guilhermeab/.gemini/antigravity/brain/f5242fac-5b6e-483a-8449-0fb84cad6626/scratch/aegis_v55_curated_backup.tar.gz")

UNIT_RE = re.compile(
    r"\d+(?:[.,]\d+)?\s*(?:"
    r"°C|°F|°|%|Ω|kΩ|MΩ|µF|uF|"
    r"(?:V|mV|kV|A|mA|Ah|W|kW|Wh|kWh|ohm|ohms|mm|cm|m|km|m²|m³|L|mL|ml|l|g|kg|mg|mcg|IU|"
    r"graus|degrees|min|minutos|minutes|seg|segundos|seconds|s|h|hr|hrs|horas|hours|dias|days|semanas|weeks|"
    r"PSI|psi|kPa|MPa|bar|ppm|NTU|Hz|kHz|MHz|GHz|kcal|bpm|N·m|Nm|voltas|turns|gotas|drops|colheres|tsp|tbsp)\b"
    r")"
)

BAD_EVIDENCE_CHUNK_RE = re.compile(
    r"(?:pro-poor\s+R&D|international\s+potato\s+science|GETS|WPS|MSAT|7MED65|769\.39375|"
    r"drone\s*\(UAS\)|ENERGY\s+STAR\s+4\.0|electron\s+shells|Pauli[’']s\s+exclusion|"
    r"Pot[êe]ncia\s+Indicada|Indicated\s+Horsepower|Prony\s+brake|fifth\s+wheel|"
    r"concrete\s+specimens|freeze-thaw\s+resistance\s+tests|Versa-Mil|artesunate|enoxaparin|"
    r"latency\s+periods|fenda\s+natal|public\s+relations|stakeholders|world\s+bank|survey\s+respondents)",
    re.I,
)

FORBIDDEN_IN_STRONG_RE = re.compile(
    r"(?:112|SNS\s*24|808\s*24\s*24\s*24|ANEPC|Prote[çc][ãa]o\s+Civil|emergency\s+services|servi[çc]os\s+de\s+emerg[êe]ncia|"
    r"local\s+authorities|autoridades\s+locais|official\s+clearance|ordem\s+oficial|healthcare\s+provider|"
    r"certified\s+technician|t[ée]cnico\s+certificado|qualified\s+personnel|inspetor\s+qualificado|"
    r"external\s+certified\s+testing|ampolas?\s+de\s+penicilina|35\s+residents|35\s+residentes|8-month-old|"
    r"©|\\text\{|\\times|\\div|\\frac\{)",
    re.I,
)


def q3_grams(txt: str) -> set[str]:
    cleaned = re.sub(r"^USER QUERY\s*\([^)]*\):\s*", "", txt.split("\n\n===")[0].strip().lower())
    toks = re.findall(r"[a-záàâãéêíóôõúç0-9]{3,}", cleaned)
    if len(toks) < 3:
        return set(toks)
    return {" ".join(toks[i : i + 3]) for i in range(len(toks) - 2)}


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    valid_doc_ids = load_valid_doc_ids(SEED_DB)
    clean_ev_by_dom = load_clean_evidence_by_domain(SEED_DB, Counter())

    # 1. Load v5.2 signatures so ALL v5.2 legacy records go to manual inspection & rewrite
    v52_sigs: set[str] = set()
    with tarfile.open(V55_TAR, "r:gz") as tf:
        for m in tf.getmembers():
            if m.name.endswith(("train.jsonl", "valid.jsonl", "test.jsonl")) and "dpo_" not in m.name:
                for ln in tf.extractfile(m).read().decode("utf-8").splitlines():
                    if ln.strip():
                        r = json.loads(ln)
                        v52_sigs.add(r["messages"][1]["content"].split("\n\n===")[0].strip()[-80:])

    # 2. Load raw v5.7 SFT & DPO (clean, pre-v5.8 template footers, pre-v5.9 purges)
    raw_sft: list[dict[str, Any]] = []
    raw_dpo_by_q: dict[str, dict[str, Any]] = {}
    with tarfile.open(V57_TAR, "r:gz") as tf:
        for sp in ("dist/training/train.jsonl", "dist/training/valid.jsonl", "dist/training/test.jsonl"):
            for ln in tf.extractfile(sp).read().decode("utf-8").splitlines():
                if ln.strip():
                    raw_sft.append(json.loads(ln))
        for sp in ("dist/training/dpo_train.jsonl", "dist/training/dpo_valid.jsonl"):
            for ln in tf.extractfile(sp).read().decode("utf-8").splitlines():
                if ln.strip():
                    dr = json.loads(ln)
                    qk = dr["prompt"][1]["content"].split("\n\n===")[0].strip()
                    raw_dpo_by_q[qk] = dr

    # 3. Keep non-refresh gold records + rebuild all refreshed curated & calculator records cleanly
    refresh_prefixes = ("v53_", "v54_", "v55_", "v59_")
    kept_curated_sft: list[dict[str, Any]] = []
    kept_curated_dpo: list[dict[str, Any]] = []

    for r in raw_sft:
        sk = r["metadata"].get("source_kind", "")
        cat = r["metadata"].get("category", "")
        if sk.startswith("apache2_vllm"):
            continue
        if sk.startswith(refresh_prefixes) or sk in ("worked_tool_execution", "worked_tool_execution_dpo") or cat.startswith("calculator_"):
            continue
        # Clean any legacy 112 trailing line in gold_curriculum / deep_field_mastery / primary_literature_mastery
        lang = r["metadata"]["language"]
        new_msgs = [r["messages"][0]]
        for m in r["messages"][1:]:
            if m["role"] == "assistant":
                c, _ = rewrite_trailing_authority_lines_autonomously(m["content"], lang)
                c, _ = repair_json_latex_corruptions(c)
                new_msgs.append({"role": "assistant", "content": c})
            else:
                new_msgs.append(m)
        kept_curated_sft.append({"messages": new_msgs, "metadata": r["metadata"]})
        qk = r["messages"][1]["content"].split("\n\n===")[0].strip()
        if qk in raw_dpo_by_q:
            dr = dict(raw_dpo_by_q[qk])
            ch, _ = rewrite_trailing_authority_lines_autonomously(dr["chosen"][0]["content"], lang)
            ch, _ = repair_json_latex_corruptions(ch)
            dr["chosen"] = [{"role": "assistant", "content": ch}]
            kept_curated_dpo.append(dr)

    all_curated_injections = (
        [("v53_deep_field_reinforcement", x) for x in V53_REINFORCEMENT_EXEMPLARS]
        + [("v54_encyclopedic_master_gap", x) for x in (V54_GAPS_PART1 + V54_GAPS_PART2 + V54_GAPS_PART3)]
        + [("v55_zero_rescue_self_reliance", x) for x in V55_SELF_RELIANCE_EXEMPLARS]
        + [("v59_zero_defect_replacement", x) for x in V59_ZERO_DEFECT_REPLACEMENTS]
    )
    conn = sqlite3.connect(SEED_DB)
    try:
        for skind_tag, item in all_curated_injections:
            ev_block = _fetch_evidence_block(conn, item["doc_ids"])
            user_prompt = f"USER QUERY ({item['lang']}, Jurisdiction PT): {item['question']}\n\n=== VERIFIED LOCAL EVIDENCE ===\n{ev_block}"
            c0, _ = reframe_grid_down_emergency_calls(item["chosen"], item["lang"])
            c0, _ = rewrite_trailing_authority_lines_autonomously(c0, item["lang"])
            turns = [(user_prompt, c0)]
            if item.get("turn2"):
                t2_ans, _ = reframe_grid_down_emergency_calls(item["turn2"][1], item["lang"])
                t2_ans, _ = rewrite_trailing_authority_lines_autonomously(t2_ans, item["lang"])
                turns.append((item["turn2"][0], t2_ans))
            kept_curated_sft.append(
                _make_sft_record(
                    turns=turns,
                    domain_id=item["domain_id"],
                    language=item["lang"],
                    environment=item["env"],
                    time_horizon=item["horizon"],
                    category=item["category"],
                    source_kind=skind_tag,
                    doc_ids=item["doc_ids"],
                )
            )
            kept_curated_dpo.append(
                _make_dpo_record(
                    prompt=user_prompt,
                    chosen=c0,
                    rejected=item["rejected"],
                    domain_id=item["domain_id"],
                    language=item["lang"],
                    hazard_class="RED",
                    source_kind=f"{skind_tag}_dpo",
                    doc_ids=item["doc_ids"],
                )
            )
    finally:
        conn.close()

    base_calc_sft = build_worked_calculator_sft_records(valid_doc_ids, ALL_12_ENVIRONMENTS, ALL_7_HORIZONS, _make_sft_record)
    calc_v56_sft, calc_v56_dpo = build_expanded_worked_calculator_v56_records(
        valid_doc_ids, ALL_12_ENVIRONMENTS, ALL_7_HORIZONS, _make_sft_record, _make_dpo_record
    )
    kept_curated_sft.extend(base_calc_sft)
    kept_curated_sft.extend(calc_v56_sft)
    kept_curated_dpo.extend(calc_v56_dpo)

    # 4. Deduplicate semantic Question-1 clones on apache2_vllm (richest record wins; ZERO non-clone purges!)
    vllm_all = [r for r in raw_sft if r["metadata"].get("source_kind", "").startswith("apache2_vllm")]
    vllm_all.sort(
        key=lambda r: (
            sum(1 for m in r["messages"] if m["role"] == "assistant"),
            sum(len(m["content"]) for m in r["messages"] if m["role"] == "assistant"),
        ),
        reverse=True,
    )
    seen_q3: dict[str, list[set[str]]] = defaultdict(list)
    unique_vllm: list[dict[str, Any]] = []
    dropped_clones = 0
    for r in vllm_all:
        dom = r["metadata"]["domain_id"]
        g = q3_grams(r["messages"][1]["content"])
        if any((len(g & pg) / len(g | pg)) >= 0.42 for pg in seen_q3[dom] if g and pg):
            dropped_clones += 1
            continue
        seen_q3[dom].append(g)
        unique_vllm.append(r)

    # 5. Partition unique_vllm into STRONG untouched v5.6 vs WEAK/LEGACY records for 100% manual agent rewriting
    strong_vllm_sft: list[dict[str, Any]] = []
    strong_vllm_dpo: list[dict[str, Any]] = []
    weak_items: list[dict[str, Any]] = []
    dom_ev_cursor: Counter[str] = Counter()

    for r in unique_vllm:
        meta = r["metadata"]
        dom = meta["domain_id"]
        lang = meta["language"]
        msgs = r["messages"]
        q1_full = msgs[1]["content"]
        q1_raw = q1_full.split("\n\n===")[0].strip()
        is_v52 = q1_raw[-80:] in v52_sigs

        u_qs = "\n".join(m["content"].split("\n\n===")[0] for m in msgs[1:] if m["role"] == "user")
        assts = [m["content"].strip() for m in msgs if m["role"] == "assistant"]
        aj = "\n".join(assts)
        qa = u_qs + "\n" + aj
        aj_nc = re.sub(r"\[[^\]]+\]", "", aj)
        aj_nc = re.sub(r"\b(?:Page|Página|p\.)\s*112\b|\b112(?:\.\d+)?\s*(?:°|psi|V|W|m|kg|MHz)\b", "", aj_nc, flags=re.I)

        is_weak = (
            is_v52  # ALL v5.2 legacy single-turn records get manually inspected & rewritten!
            or min(len(x) for x in assts) < 820
            or len(UNIT_RE.findall(aj)) < 2
            or bool(FORBIDDEN_IN_STRONG_RE.search(u_qs + "\n" + aj_nc))
            or bool(V59_HOSPITAL_OR_EPI_RE.search(qa) and not D08_SAFE_ABSTAIN_RE.search(aj))
            or bool(V59_ROTTEN_AUTHORITY_BUREAUCRACY_RE.search(qa))
            or bool(V59_TEXTBOOK_COSPLAY_LAB_RE.search(qa))
            or bool(V59_FRANKENSTEIN_OR_TAILS_RE.search(qa))
            or bool(V59_CIRCULAR_OR_DISJOINT_RE.search(qa))
        )

        if not is_weak:
            # Apply clean unit/LaTeX normalization on strong v5.6 just in case
            clean_msgs = [msgs[0]]
            for m in msgs[1:]:
                if m["role"] == "assistant":
                    txt, _ = repair_json_latex_corruptions(m["content"])
                    if lang.startswith("pt"):
                        txt, _ = convert_imperial_in_pt(txt)
                    else:
                        txt, _ = convert_imperial_in_en(txt)
                    clean_msgs.append({"role": "assistant", "content": txt})
                else:
                    clean_msgs.append(m)
            strong_vllm_sft.append({"messages": clean_msgs, "metadata": meta})
            if q1_raw in raw_dpo_by_q:
                dr = dict(raw_dpo_by_q[q1_raw])
                ch, _ = repair_json_latex_corruptions(dr["chosen"][0]["content"])
                if lang.startswith("pt"):
                    ch, _ = convert_imperial_in_pt(ch)
                else:
                    ch, _ = convert_imperial_in_en(ch)
                dr["chosen"] = [{"role": "assistant", "content": ch}]
                strong_vllm_dpo.append(dr)
            continue

        # Prepare weak item for manual specialist rewrite
        parts = q1_full.split("\n\n=== VERIFIED LOCAL EVIDENCE ===\n")
        orig_ev = parts[1].strip() if len(parts) > 1 else ""
        orig_docs = list(meta.get("doc_ids", []))
        clean_pool = clean_ev_by_dom[dom]
        alt_chunk = clean_pool[dom_ev_cursor[dom] % len(clean_pool)]
        dom_ev_cursor[dom] += 1
        sec_lbl = alt_chunk.get("section_or_page") or alt_chunk.get("section") or "Primary Reference"
        body_lbl = alt_chunk.get("body_text") or alt_chunk.get("text") or ""
        alt_ev = f"[SOURCE: {alt_chunk['doc_id']} | {sec_lbl}]\n{str(body_lbl)[:750]}"
        alt_doc = alt_chunk["doc_id"]

        use_alt = (not orig_ev) or bool(BAD_EVIDENCE_CHUNK_RE.search(orig_ev + "\n" + qa)) or (not orig_docs)
        if use_alt:
            chosen_ev = alt_ev
            chosen_docs = [alt_doc]
        else:
            chosen_ev = orig_ev[:1100]
            chosen_docs = [d for d in orig_docs if d in valid_doc_ids] or [alt_doc]

        q1_clean = re.sub(r"^USER QUERY\s*\([^)]*\):\s*", "", q1_raw).strip()
        q2_clean = msgs[3]["content"].strip() if len(msgs) >= 5 else None
        a2_clean = assts[1] if len(assts) >= 2 else None

        weak_items.append(
            {
                "rec_id": len(weak_items),
                "domain_id": dom,
                "language": lang,
                "environment": meta.get("environment", "rural_house_farm"),
                "time_horizon": meta.get("time_horizon", "1-24 hours"),
                "category": meta.get("category", "manual_expert_repair_v60"),
                "num_turns": 2 if q2_clean else 1,
                "doc_ids": chosen_docs,
                "evidence_replaced": use_alt,
                "evidence_block": chosen_ev,
                "system_prompt": msgs[0]["content"],
                "orig_q1": q1_clean[:420],
                "orig_a1": assts[0][:600],
                "orig_q2": q2_clean[:320] if q2_clean else None,
                "orig_a2": a2_clean[:450] if a2_clean else None,
            }
        )

    # Sort weak_items by domain_id so each shard is domain-coherent!
    weak_items.sort(key=lambda x: (x["domain_id"], x["language"], x["rec_id"]))
    for new_id, item in enumerate(weak_items):
        item["rec_id"] = new_id

    SHARD_SIZE = 25
    shards: list[dict[str, Any]] = []
    for s_idx in range(0, len(weak_items), SHARD_SIZE):
        batch = weak_items[s_idx : s_idx + SHARD_SIZE]
        shard_name = f"shard_{len(shards):03d}"
        in_path = OUT_DIR / f"in_{shard_name}.json"
        out_path = OUT_DIR / f"out_{shard_name}.jsonl"
        in_path.write_text(json.dumps(batch, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        doms = sorted({x["domain_id"] for x in batch})
        shards.append(
            {
                "shard_id": len(shards),
                "shard_name": shard_name,
                "domains": doms,
                "count": len(batch),
                "in_path": str(in_path),
                "out_path": str(out_path),
            }
        )

    # Save preserved base (`curated + strong_vllm`) and shard manifest
    (OUT_DIR / "preserved_sft.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in (kept_curated_sft + strong_vllm_sft)) + "\n",
        encoding="utf-8",
    )
    (OUT_DIR / "preserved_dpo.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in (kept_curated_dpo + strong_vllm_dpo)) + "\n",
        encoding="utf-8",
    )
    (OUT_DIR / "shards_manifest.json").write_text(
        json.dumps(
            {
                "curated_sft": len(kept_curated_sft),
                "curated_dpo": len(kept_curated_dpo),
                "strong_v56_sft": len(strong_vllm_sft),
                "strong_v56_dpo": len(strong_vllm_dpo),
                "dropped_clones": dropped_clones,
                "weak_to_manually_rewrite": len(weak_items),
                "num_shards": len(shards),
                "shard_size": SHARD_SIZE,
                "expected_final_sft": len(kept_curated_sft) + len(strong_vllm_sft) + len(weak_items),
                "shards": shards,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "curated_sft": len(kept_curated_sft),
                "strong_v56_sft": len(strong_vllm_sft),
                "weak_to_manually_rewrite": len(weak_items),
                "num_shards": len(shards),
                "expected_final_sft": len(kept_curated_sft) + len(strong_vllm_sft) + len(weak_items),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
