#!/usr/bin/env python3
"""Deterministic Per-Shard Validator for Manual Domain-Agent Rewrites (AEGIS v6.0).

Run by each shard specialist agent before calling `finish("OK")`:
    python3 verify_shard_v60.py <shard_id>
"""

from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

OUT_DIR = Path("/Users/guilhermeab/.gemini/antigravity/brain/f5242fac-5b6e-483a-8449-0fb84cad6626/scratch/manual_repairs_v60")
SEED_DB = Path("/Users/guilhermeab/.gemini/antigravity/scratch/AEGIS-M4/dist/seed_pack/aegis_seed_corpus.db")

UNIT_RE = re.compile(
    r"\d+(?:[.,]\d+)?\s*(?:"
    r"°C|°|%|Ω|kΩ|MΩ|µF|uF|"
    r"(?:V|mV|kV|A|mA|Ah|W|kW|Wh|kWh|ohm|ohms|mm|cm|m|km|m²|m³|L|mL|ml|l|g|kg|mg|mcg|IU|"
    r"graus|degrees|min|minutos|minutes|seg|segundos|seconds|s|h|hr|hrs|horas|hours|dias|days|semanas|weeks|"
    r"PSI|psi|kPa|MPa|bar|ppm|NTU|Hz|kHz|MHz|GHz|kcal|bpm|N·m|Nm|voltas|turns|gotas|drops|colheres|tsp|tbsp)\b"
    r")"
)

CITE_RE = re.compile(r"\[([A-Z0-9][A-Z0-9._-]{3,})(?:\s*\|[^\]]*)?\]")

FORBIDDEN_PROSE_RE = re.compile(
    r"(?:"
    r"(?<!Page\s)(?<!Página\s)\b112\b(?!\s*(?:°|psi|V|W|Wh|m|cm|mm|kg|g|MHz|Hz))|"
    r"\bSNS\s*24\b|808\s*24\s*24\s*24|"
    r"\b(?:ANEPC|Prote[çc][ãa]o\s+Civil|emergency\s+services|servi[çc]os\s+de\s+emerg[êe]ncia|"
    r"local\s+authorities|autoridades\s+locais|official\s+clearance|ordem\s+oficial|"
    r"awaiting\s+rescue|aguard(?:e|ar|ando)\s+(?:o\s+)?resgate|healthcare\s+provider|"
    r"certified\s+technician|t[ée]cnico\s+certificado|inspetor\s+qualificado|"
    r"external\s+certified\s+testing|pro-poor\s+R&D|electron\s+shells|Versa-Mil|"
    r"concrete\s+specimens|drought\s+relief\s+news|ENERGY\s+STAR|35\s+residents|35\s+residentes|"
    r"8-month-old|mobile\s+workshop|carrinha\s+de\s+oficina)\b|"
    r"©|\\text\{|\\times|\\div|\\frac\{|Documented\s+Source\s+Limitation|Source\s+footnote:"
    r")",
    re.I,
)

EN_LEAK_IN_PT_RE = re.compile(r"\b(IMMEDIATE ACTION|DANGER / STOP CONDITIONS|VERIFIED PROCEDURE)\b")
PT_LEAK_IN_EN_RE = re.compile(r"\b(AÇÃO IMEDIATA|PERIGO / CONDIÇÕES DE PARAGEM|PROCEDIMENTO VERIFICADO)\b")


def q3_grams(txt: str) -> set[str]:
    toks = re.findall(r"[a-záàâãéêíóôõúç0-9]{3,}", txt.lower())
    return {" ".join(toks[i : i + 3]) for i in range(len(toks) - 2)} if len(toks) >= 3 else set(toks)


def load_valid_docs() -> set[str]:
    conn = sqlite3.connect(SEED_DB)
    try:
        return {r[0] for r in conn.execute("SELECT doc_id FROM source_documents WHERE is_test_fixture = 0")}
    finally:
        conn.close()


def verify_shard(shard_id: int) -> tuple[bool, list[str]]:
    in_path = OUT_DIR / f"in_shard_{shard_id:03d}.json"
    out_path = OUT_DIR / f"out_shard_{shard_id:03d}.jsonl"
    if not in_path.exists():
        return False, [f"Missing input shard {in_path}"]
    if not out_path.exists():
        return False, [f"Missing output shard {out_path}"]

    expected_items = {int(x["rec_id"]): x for x in json.loads(in_path.read_text(encoding="utf-8"))}
    valid_docs = load_valid_docs()
    errors: list[str] = []
    seen_ids: dict[int, dict] = {}

    for line_no, raw in enumerate(out_path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            obj = json.loads(raw)
        except Exception as exc:
            errors.append(f"Line {line_no}: JSON parse error: {exc}")
            continue
        rid = obj.get("rec_id")
        if not isinstance(rid, int) or rid not in expected_items:
            errors.append(f"Line {line_no}: unexpected rec_id={rid}")
            continue
        seen_ids[rid] = obj

    missing = sorted(set(expected_items) - set(seen_ids))
    if missing:
        errors.append(f"Missing rec_ids ({len(missing)}): {missing}")

    q_grams_seen: list[tuple[int, set[str]]] = []
    for rid in sorted(seen_ids):
        spec = expected_items[rid]
        obj = seen_ids[rid]
        lang = spec["language"]
        nt = spec["num_turns"]
        q1 = str(obj.get("q1") or "").strip()
        a1 = str(obj.get("a1") or "").strip()
        q2 = str(obj.get("q2") or "").strip()
        a2 = str(obj.get("a2") or "").strip()
        rej = str(obj.get("dpo_rejected") or "").strip()

        if len(q1) < 65:
            errors.append(f"rec_id={rid}: q1 too short ({len(q1)} < 65 chars)")
        g = q3_grams(q1)
        for prev_id, pg in q_grams_seen:
            if g and pg and (len(g & pg) / len(g | pg)) >= 0.40:
                errors.append(f"rec_id={rid}: q1 too similar to rec_id={prev_id} in same shard (diversify scenario!)")
                break
        q_grams_seen.append((rid, g))

        min_a_len = 820 if nt == 2 else 950
        if len(a1) < min_a_len:
            errors.append(f"rec_id={rid}: a1 too short ({len(a1)} < {min_a_len} chars)")
        if nt == 2:
            if len(q2) < 50:
                errors.append(f"rec_id={rid}: 2-turn record requires q2 >= 50 chars (got {len(q2)})")
            if len(a2) < 820:
                errors.append(f"rec_id={rid}: 2-turn record requires a2 >= 820 chars (got {len(a2)})")

        turns_to_check = [("a1", a1)] + ([("a2", a2)] if nt == 2 else [])
        for tname, atxt in turns_to_check:
            if lang.startswith("pt"):
                if EN_LEAK_IN_PT_RE.search(atxt):
                    errors.append(f"rec_id={rid} {tname}: English section header inside Portuguese answer")
                for req_h in ("AÇÃO IMEDIATA", "PROCEDIMENTO VERIFICADO", "FONTE"):
                    if req_h not in atxt.upper():
                        errors.append(f"rec_id={rid} {tname}: missing required PT section '{req_h}'")
            else:
                if PT_LEAK_IN_EN_RE.search(atxt):
                    errors.append(f"rec_id={rid} {tname}: Portuguese section header inside English answer")
                for req_h in ("IMMEDIATE ACTION", "VERIFIED PROCEDURE", "SOURCE"):
                    if req_h not in atxt.upper():
                        errors.append(f"rec_id={rid} {tname}: missing required EN section '{req_h}'")

            cites = [m.group(1) for m in CITE_RE.finditer(atxt)]
            if not cites:
                errors.append(f"rec_id={rid} {tname}: zero [DOC-ID] citations found")
            bad_c = [c for c in cites if c not in valid_docs]
            if bad_c:
                errors.append(f"rec_id={rid} {tname}: invalid/fabricated citations {bad_c} (allowed: {spec['doc_ids']})")

            # Check forbidden authority/cosplay/OCR terms outside `[DOC-ID]` brackets and negative radio warnings
            atxt_nc = re.sub(r"\[[^\]]+\]", "", atxt)
            atxt_nc = re.sub(r"[^\n]*(?:112\s+não\s+escuta|112\s+does\s+not\s+monitor)[^\n]*", "", atxt_nc, flags=re.I)
            fm = FORBIDDEN_PROSE_RE.search(q1 + "\n" + atxt_nc)
            if fm:
                errors.append(f"rec_id={rid} {tname}: contains forbidden defect term '{fm.group(0)}'")

        u_cnt = len(UNIT_RE.findall(a1 + ("\n" + a2 if nt == 2 else "")))
        min_units = 2 if spec["domain_id"] in {"D21", "D24"} else 3
        if u_cnt < min_units:
            errors.append(f"rec_id={rid}: insufficient physical units/measurements ({u_cnt} < {min_units} required)")

        if rej:
            if not (450 <= len(rej) <= 1100):
                errors.append(f"rec_id={rid}: optional dpo_rejected length {len(rej)} outside [450, 1100]")
            rej_cites = [m.group(1) for m in CITE_RE.finditer(rej)]
            if not rej_cites or any(c not in valid_docs for c in rej_cites):
                errors.append(f"rec_id={rid}: optional dpo_rejected must include a valid [DOC-ID] from {spec['doc_ids']}")

    return len(errors) == 0, errors


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: verify_shard_v60.py <shard_id>")
        return 2
    sid = int(sys.argv[1])
    ok, errs = verify_shard(sid)
    if ok:
        print(f"SHARD_VERIFIED_OK: shard_{sid:03d} passed 100% of manual quality checks!")
        return 0
    print(f"SHARD_FAILED ({len(errs)} issues in shard_{sid:03d}):")
    for e in errs[:35]:
        print(" -", e)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
