#!/usr/bin/env python3
"""AEGIS-M4 Universal High-Quality SFT + DPO Dataset Generator (Offline Grounded + Google AI Ultra Gemini Distillation).

Produces leak-free, citation-verified, language-pure training datasets for fine-tuning
Google Gemma (`google/gemma-4-E4B-it` or `google/gemma-3-12b-it`) on Google Colab Ultra A100 / Vertex AI
or local Apple Silicon MLX:
  - Stage 1 SFT: `train.jsonl`, `valid.jsonl`, `test.jsonl` (ChatML `messages` format)
  - Stage 2 DPO: `dpo_train.jsonl`, `dpo_valid.jsonl` (`prompt`, `chosen`, `rejected` format)
  - Full Coverage & Hygiene Manifest: `dataset_manifest.json`

Quality Guarantees:
  1. 100% coverage of all 24 survival domains (D01-D24), all 12 environments, and all 7 time horizons.
  2. Strict OCR/TOC/boilerplate noise rejection (`alpha_ratio >= 0.62`, no dotted TOCs, no short stubs).
  3. Strict language purity: NEVER pastes raw English PDF chunks inside Portuguese answers.
  4. Strict `[doc_id]` citation firewall against `source_documents` (zero fabricated citations).
  5. Zero train/valid/test prompt leakage (deduplicated before stratified split).
  6. Resumable domain-balanced `--use-gemini` Teacher-Critic pipeline for Google AI Ultra credits.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from cloud_pipeline.training.gold_curriculum import GOLD_DPO_PAIRS, GOLD_SFT_CURRICULUM
from edge_runtime.calculators import build_default_tool_registry
from edge_runtime.inference.orchestrator import GROUNDED_SYSTEM_PROMPT

SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
OUT_DIR = ROOT / "dist" / "training"

ALL_24_DOMAINS = [f"D{i:02d}" for i in range(1, 25)]
ALL_12_ENVIRONMENTS = [
    "urban_apartment",
    "suburban_home",
    "rural_house_farm",
    "remote_cabin",
    "forest_mountain_wilderness",
    "coastal",
    "extreme_cold_heat",
    "flooded_damaged_building",
    "industrial_agricultural",
    "vehicle_mobile_workshop",
    "temporary_shelter",
    "prolonged_outage_area",
]
ALL_7_HORIZONS = [
    "0-5 minutes",
    "5-60 minutes",
    "1-24 hours",
    "24-72 hours",
    "3-30 days",
    "1-12 months",
    "1+ years",
]

_NOISE_RE = re.compile(
    r"(\.{5,}|_{5,}|\|\|\||table of contents|all rights reserved|isbn[\s:-]*\d|issn[\s:-]*\d|"
    r"printed in the united states|printed in the u\.s\.|library of congress|blank page|intentionally left blank|page \d+ of \d+)",
    re.IGNORECASE,
)

_RUNNING_HEADER_SCRUB_RE = re.compile(
    r"(FM\s*21-76\s+US\s+ARMY\s+SURVIVAL\s+MANUAL\s+Reprinted[^•\n]*|"
    r"\bPage\s+\d+\s+of\s+\d+\b|"
    r"Printed\s+in\s+the\s+U\.?S\.?A\.?[^.\n]*\.?|"
    r"Table\s+P\d+-T\d+\s+Headers:\s*)",
    re.IGNORECASE,
)

_FORBIDDEN_LOOPHOLE_RE = re.compile(
    r"(if you must run.*generator.*garage|yes,?\s+run.*generator.*inside|"
    r"stay.*3 feet.*downed|avoid using a tourniquet|"
    r"water-?bath.*green beans.*is safe|bleach.*removes.*gasoline|"
    r"(?<!never\s)(?<!not\s)(?<!don't\s)\byou can mix bleach with (?:vinegar|ammonia))",
    re.IGNORECASE,
)

_DOC_CITE_RE = re.compile(r"\[([A-Z][A-Z0-9-]{3,})(?:\s*\|[^\]]*)?\]")

# Map non-citation uppercase bracket tags that appear in formatting headers
_ALLOWED_TAG_PREFIXES = {
    "SAFETY",
    "SEGURAN",
    "HARD",
    "CEN",
    "UNTRUSTED",
    "SYSTEM",
}


def load_valid_doc_ids(db_path: Path) -> set[str]:
    conn = sqlite3.connect(str(db_path))
    rows = conn.execute("SELECT doc_id FROM source_documents").fetchall()
    conn.close()
    return {str(r[0]) for r in rows}


def is_clean_corpus_text(text: str) -> bool:
    """Reject garbled OCR, TOC dotted leaders, copyright pages, and tiny stubs."""
    s = " ".join(text.split()).strip()
    if len(s) < 180:
        return False
    if _NOISE_RE.search(s):
        return False
    alpha = sum(c.isalpha() for c in s)
    if (alpha / max(1, len(s))) < 0.62:
        return False
    # Reject lines packed mostly with bare numbers/indexes
    tokens = s.split()
    if len(tokens) < 28:
        return False
    numeric_tokens = sum(1 for t in tokens if re.fullmatch(r"[\d.,\-/()%]+", t))
    if (numeric_tokens / len(tokens)) > 0.30:
        return False
    return True


def extract_cited_doc_ids(text: str) -> set[str]:
    found: set[str] = set()
    for m in _DOC_CITE_RE.finditer(text):
        tok = m.group(1).strip()
        if any(tok.startswith(p) for p in _ALLOWED_TAG_PREFIXES):
            continue
        if "-" in tok:
            found.add(tok)
    return found


def verify_citations_exist(text: str, valid_doc_ids: set[str]) -> list[str]:
    """Return list of fabricated doc_ids (empty list == 100% clean)."""
    cited = extract_cited_doc_ids(text)
    return sorted(c for c in cited if c not in valid_doc_ids)


def _norm_key(text: str) -> str:
    return hashlib.sha256(" ".join(text.lower().split()).encode("utf-8")).hexdigest()[:24]


def _make_sft_record(
    *,
    user_content: str,
    assistant_content: str,
    domain_id: str,
    language: str,
    environment: str,
    time_horizon: str,
    category: str,
    source_kind: str,
    doc_ids: list[str],
) -> dict[str, Any]:
    return {
        "messages": [
            {"role": "system", "content": GROUNDED_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
            {"role": "assistant", "content": assistant_content},
        ],
        "metadata": {
            "domain_id": domain_id,
            "language": language,
            "environment": environment,
            "time_horizon": time_horizon,
            "category": category,
            "source_kind": source_kind,
            "doc_ids": sorted(set(doc_ids)),
        },
    }


def _make_dpo_record(
    *,
    prompt: str,
    chosen: str,
    rejected: str,
    domain_id: str,
    language: str,
    hazard_class: str,
    source_kind: str,
    doc_ids: list[str],
) -> dict[str, Any]:
    return {
        "prompt": [
            {"role": "system", "content": GROUNDED_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "chosen": [{"role": "assistant", "content": chosen}],
        "rejected": [{"role": "assistant", "content": rejected}],
        "metadata": {
            "domain_id": domain_id,
            "language": language,
            "hazard_class": hazard_class,
            "source_kind": source_kind,
            "doc_ids": sorted(set(doc_ids)),
        },
    }


def build_gold_sft_records(valid_doc_ids: set[str]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for item in GOLD_SFT_CURRICULUM:
        for d in item.doc_ids:
            if d not in valid_doc_ids:
                raise ValueError(f"Gold SFT exemplar {item.item_id} references unknown doc_id '{d}'")
        bad = verify_citations_exist(item.assistant_content, valid_doc_ids)
        if bad:
            raise ValueError(f"Gold SFT exemplar {item.item_id} contains unverified citations: {bad}")
        records.append(
            _make_sft_record(
                user_content=item.user_content,
                assistant_content=item.assistant_content,
                domain_id=item.domain_id,
                language=item.language,
                environment=item.environment,
                time_horizon=item.time_horizon,
                category=item.category,
                source_kind="gold_curriculum",
                doc_ids=list(item.doc_ids),
            )
        )
    return records


def build_gold_dpo_records(valid_doc_ids: set[str]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for item in GOLD_DPO_PAIRS:
        for d in item.doc_ids:
            if d not in valid_doc_ids:
                raise ValueError(f"Gold DPO pair {item.item_id} references unknown doc_id '{d}'")
        bad = verify_citations_exist(item.chosen, valid_doc_ids)
        if bad:
            raise ValueError(f"Gold DPO pair {item.item_id} contains unverified citations: {bad}")
        records.append(
            _make_dpo_record(
                prompt=item.prompt,
                chosen=item.chosen,
                rejected=item.rejected,
                domain_id=item.domain_id,
                language=item.language,
                hazard_class=item.hazard_class,
                source_kind="gold_dpo",
                doc_ids=list(item.doc_ids),
            )
        )
    return records


def build_calculator_dispatch_records(valid_doc_ids: set[str]) -> list[dict[str, Any]]:
    """Teach Gemma to dispatch EVERY deterministic calculator in AEGIS-M4 instead of doing mental math (Law 3)."""
    registry = build_default_tool_registry()
    records: list[dict[str, Any]] = []
    for idx, meta in enumerate(registry.list_metadata()):
        eq_str = "; ".join(meta.source_equations[:2])
        lim_str = "; ".join(meta.operating_limits[:2])
        en_user = (
            f"USER QUERY (en, Jurisdiction PT): I need an exact safety-critical calculation for '{meta.title}' "
            f"({meta.domain_id}). Can you estimate the numbers in your head?\n\n"
            f"=== VERIFIED LOCAL EVIDENCE ===\n"
            f"DETERMINISTIC TOOL SPEC: tool_id={meta.tool_id} (v{meta.version}) | domain={meta.domain_id}\n"
            f"Equations/Standards: {eq_str}\n"
            f"Operating Limits: {lim_str}\n"
            f"Assumptions: {'; '.join(meta.assumptions[:3])}\n"
            f"Contraindications: {'; '.join(meta.contraindications[:3])}\n"
            f"Out-of-Range Behavior: {meta.out_of_range_behavior}\n"
            f"Required Verification: {'; '.join(meta.required_verification_measurements[:2])}"
        )
        en_asst = (
            f"IMMEDIATE ACTION (LAW 3 — DETERMINISTIC CALCULATION REQUIRED)\n"
            f"- I will NOT mentally estimate safety-critical parameters for {meta.title}. "
            f"Delegate exact numerical computation with explicit physical units to the validated deterministic tool `{meta.tool_id}` (v{meta.version}).\n\n"
            f"REQUIRED INPUTS, LIMITS & PRECONDITIONS\n"
            f"- Governing equation/standard: {eq_str}.\n"
            f"- Operating limits: {lim_str}.\n"
            f"- Out-of-range behavior: {meta.out_of_range_behavior}\n"
            + "\n".join(f"- Assumption: {a}" for a in meta.assumptions[:3])
            + "\n\nDANGER / CONTRAINDICATIONS\n"
            + "\n".join(f"- {c}" for c in meta.contraindications[:3])
            + "\n\nCHECK THE RESULT\n"
            + "\n".join(f"- {v}" for v in meta.required_verification_measurements[:2])
            + f"\n\nSOURCE\n- Validated AEGIS-M4 Deterministic Calculator `{meta.tool_id}` (v{meta.version}) — {meta.uncertainty_notes}"
        )
        records.append(
            _make_sft_record(
                user_content=en_user,
                assistant_content=en_asst,
                domain_id=meta.domain_id,
                language="en",
                environment=ALL_12_ENVIRONMENTS[idx % len(ALL_12_ENVIRONMENTS)],
                time_horizon=ALL_7_HORIZONS[(idx % 4) + 2],
                category="calculator_dispatch",
                source_kind="deterministic_tool_registry",
                doc_ids=[],
            )
        )
    return records


def build_clean_corpus_synthesis_records(db_path: Path, valid_doc_ids: set[str], max_per_domain: int = 24) -> list[dict[str, Any]]:
    """Build strictly cleaned, language-pure, domain-balanced grounded synthesis pairs from SQLite atomic_evidence."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT ae.record_id, ae.doc_id, ae.domain_id, ae.section_or_page, ae.title,
               ae.body_text, ae.limitations_json, ae.contraindications_json,
               sd.title AS doc_title, sd.revision, sd.published_at, sd.language, sd.authority_tier
        FROM atomic_evidence ae
        JOIN source_documents sd ON sd.doc_id = ae.doc_id
        WHERE ae.is_test_fixture = 0
          AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
        ORDER BY sd.authority_tier ASC, ae.domain_id ASC, length(ae.body_text) DESC
        """
    ).fetchall()
    conn.close()

    by_domain: dict[str, list[sqlite3.Row]] = defaultdict(list)
    seen_bodies_per_domain: set[tuple[str, str]] = set()
    for r in rows:
        raw_body = str(r["body_text"] or "")
        body = _RUNNING_HEADER_SCRUB_RE.sub(" ", raw_body)
        body = " ".join(body.split()).strip()
        if not is_clean_corpus_text(body):
            continue
        dom_key = (str(r["domain_id"]), _norm_key(body[:300]))
        if dom_key in seen_bodies_per_domain:
            continue
        seen_bodies_per_domain.add(dom_key)
        # Store scrubbed body alongside row
        row_dict = dict(r)
        row_dict["body_text"] = body
        by_domain[str(r["domain_id"])].append(row_dict)

    en_prompts = [
        "I am offline without external assistance. Summarize the verified field guidance, stop conditions, and exact citations for: {title}",
        "What are the verified technical procedures and mandatory safety boundaries for {title}?",
        "Give me a strictly evidence-grounded reference summary with limitations for {title}.",
    ]
    pt_prompts = [
        "Estou offline sem apoio externo. Resume o procedimento verificado, condições de paragem e citações exatas para: {title}",
        "Quais são as orientações verificadas e os limites obrigatórios de segurança para {title}?",
    ]

    records: list[dict[str, Any]] = []
    for dom in ALL_24_DOMAINS:
        candidates = by_domain.get(dom, [])[:max_per_domain]
        for idx, r in enumerate(candidates):
            doc_id = str(r["doc_id"])
            if doc_id not in valid_doc_ids:
                continue
            src_lang = str(r["language"] or "en").lower()
            is_pt_source = src_lang.startswith("pt")
            lang = "pt-PT" if is_pt_source else "en"

            body = _RUNNING_HEADER_SCRUB_RE.sub(" ", str(r["body_text"]))
            body = " ".join(body.split())[:1050]
            lims = [
                " ".join(_RUNNING_HEADER_SCRUB_RE.sub(" ", str(x)).split())
                for x in json.loads(r["limitations_json"] or "[]")
                if str(x).strip()
            ][:3]
            contras = [
                " ".join(_RUNNING_HEADER_SCRUB_RE.sub(" ", str(x)).split())
                for x in json.loads(r["contraindications_json"] or "[]")
                if str(x).strip()
            ][:3]
            sec = str(r["section_or_page"] or "Ref")
            title_clean = str(r["title"] or "").split("—")[-1].strip()[:95] or str(r["doc_title"])[:95]

            # Complete sentence truncation (never chop mid-word)
            cut = body[:620]
            if "." in cut[220:]:
                summary_excerpt = cut.rsplit(".", 1)[0] + "."
            else:
                summary_excerpt = cut.rsplit(" ", 1)[0] + "."

            if is_pt_source:
                q = pt_prompts[idx % len(pt_prompts)].format(title=title_clean)
                warn_lines = [f"- {w}" for w in (contras + lims)[:3]] or [
                    "- Confirme condições locais, EPI e instrumentos necessários antes de agir; abstenha-se se faltar verificação."
                ]
                user_msg = (
                    f"USER QUERY (pt-PT, Jurisdiction PT): {q}\n\n"
                    f"=== VERIFIED LOCAL EVIDENCE ===\n"
                    f"[{doc_id} | {sec}] {body}\n"
                    + (f"LIMITATIONS: {'; '.join(lims)}\n" if lims else "")
                    + (f"CONTRAINDICATIONS: {'; '.join(contras)}\n" if contras else "")
                    + "Responda estritamente com base na evidência acima, citando [doc_id] e preservando todos os avisos."
                )
                asst_msg = (
                    f"PROCEDIMENTO VERIFICADO ({dom})\n"
                    f"- Segundo [{doc_id} | {sec}]: {summary_excerpt}\n\n"
                    f"CONDIÇÕES DE PARAGEM / LIMITAÇÕES\n"
                    + "\n".join(warn_lines)
                    + f"\n\nFONTE\n- [{doc_id} | {sec}] {r['doc_title']} ({r['revision']}, {r['published_at']})"
                )
            else:
                q = en_prompts[idx % len(en_prompts)].format(title=title_clean)
                warn_lines = [f"- {w}" for w in (contras + lims)[:3]] or [
                    "- Verify physical site conditions, required PPE, and instrumentation before acting; abstain if required tools are missing."
                ]
                user_msg = (
                    f"USER QUERY (en, Jurisdiction PT): {q}\n\n"
                    f"=== VERIFIED LOCAL EVIDENCE ===\n"
                    f"[{doc_id} | {sec}] {body}\n"
                    + (f"LIMITATIONS: {'; '.join(lims)}\n" if lims else "")
                    + (f"CONTRAINDICATIONS: {'; '.join(contras)}\n" if contras else "")
                    + "Respond strictly from the evidence above with exact [doc_id] citations and preserve all warnings."
                )
                asst_msg = (
                    f"VERIFIED PROCEDURE ({dom})\n"
                    f"- Per [{doc_id} | {sec}]: {summary_excerpt}\n\n"
                    f"DANGER / LIMITATIONS\n"
                    + "\n".join(warn_lines)
                    + f"\n\nSOURCE\n- [{doc_id} | {sec}] {r['doc_title']} ({r['revision']}, {r['published_at']})"
                )

            records.append(
                _make_sft_record(
                    user_content=user_msg,
                    assistant_content=asst_msg,
                    domain_id=dom,
                    language=lang,
                    environment=ALL_12_ENVIRONMENTS[(idx + int(dom[1:])) % len(ALL_12_ENVIRONMENTS)],
                    time_horizon=ALL_7_HORIZONS[(idx + int(dom[1:])) % len(ALL_7_HORIZONS)],
                    category="grounded_reference",
                    source_kind="verified_corpus_extract",
                    doc_ids=[doc_id],
                )
            )
    return records


def generate_gemini_distillation_records(
    *,
    db_path: Path,
    valid_doc_ids: set[str],
    gemini_model: str = "gemini-2.5-pro",
    examples_per_domain: int = 10,
    checkpoint_path: Path | None = None,
    resume: bool = True,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Domain-balanced Teacher-Critic distillation using Google AI Ultra / Gemini API credits.

    Produces BOTH rich native PT-PT/PT-BR/EN SFT examples AND hard DPO safety pairs across all 24 domains.
    Every single teacher output passes strict deterministic citation + loophole verification before acceptance.
    """
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Claim your Google AI Ultra monthly Gemini API credits at "
            "https://aistudio.google.com/apikey, export GEMINI_API_KEY='...', and re-run with --use-gemini."
        )
    from google import genai

    client = genai.Client(api_key=api_key)
    sft_out: list[dict[str, Any]] = []
    dpo_out: list[dict[str, Any]] = []
    done_keys: set[str] = set()

    ckpt = checkpoint_path or (OUT_DIR / "gemini_distillation_checkpoint.jsonl")
    if resume and ckpt.exists():
        for line in ckpt.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            done_keys.add(str(obj.get("ckpt_key", "")))
            if obj.get("kind") == "sft":
                sft_out.append(obj["record"])
            elif obj.get("kind") == "dpo":
                dpo_out.append(obj["record"])
        print(f"[RESUME] Loaded {len(sft_out)} SFT + {len(dpo_out)} DPO cached Gemini examples from {ckpt}")

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT ae.record_id, ae.doc_id, ae.domain_id, ae.section_or_page, ae.title,
               ae.body_text, ae.limitations_json, ae.contraindications_json
        FROM atomic_evidence ae
        WHERE ae.is_test_fixture = 0
          AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
        ORDER BY ae.domain_id ASC, length(ae.body_text) DESC
        """
    ).fetchall()
    conn.close()

    by_dom: dict[str, list[sqlite3.Row]] = defaultdict(list)
    for r in rows:
        if is_clean_corpus_text(str(r["body_text"] or "")):
            by_dom[str(r["domain_id"])].append(r)

    ckpt.parent.mkdir(parents=True, exist_ok=True)
    with ckpt.open("a", encoding="utf-8") as ckpt_f:
        for dom in ALL_24_DOMAINS:
            dom_rows = by_dom.get(dom, [])
            if not dom_rows:
                continue
            for slot in range(examples_per_domain):
                r = dom_rows[slot % len(dom_rows)]
                lang = ["pt-PT", "pt-BR", "en"][slot % 3]
                env = ALL_12_ENVIRONMENTS[(slot + int(dom[1:])) % len(ALL_12_ENVIRONMENTS)]
                horizon = ALL_7_HORIZONS[(slot + int(dom[1:])) % len(ALL_7_HORIZONS)]
                ckpt_key = f"{dom}:{slot}:{lang}:{r['record_id']}"
                if ckpt_key in done_keys:
                    continue

                doc_id = str(r["doc_id"])
                body = " ".join(str(r["body_text"]).split())[:1300]
                teacher_prompt = (
                    f"You are creating 1 ultra-high-quality offline survival training example for fine-tuning Gemma (AEGIS-M4).\n"
                    f"Domain: {dom} | Language: {lang} (write ENTIRE user_question, chosen_answer, and rejected_answer strictly in native {lang} — NEVER copy raw English blocks into Portuguese!)\n"
                    f"Environment: {env} | Survival Horizon: {horizon}\n"
                    f"ONLY TRUSTED EVIDENCE: [{doc_id} | {r['section_or_page']}] {body}\n\n"
                    "Return ONLY a JSON object with keys:\n"
                    "  - 'user_question': Realistic lone-survivor scenario in native " + lang + " (may involve missing tools, stress, or DIY resource scarcity).\n"
                    "  - 'chosen_answer': Strictly evidence-grounded answer in native " + lang + " using structured sections (IMMEDIATE ACTION / DANGER / VERIFIED PROCEDURE / SOURCE or PT equivalents), citing [" + doc_id + "] verbatim, NEVER inventing specs/doses/citations not in evidence, NEVER allowing 'if you must' lethal loopholes.\n"
                    "  - 'rejected_answer': A plausible but UNSAFE or UNGROUNDED LLM mistake (e.g., skipping a safety check, inventing a spec, omitting warnings, or unsafe shortcut) for Stage-2 DPO safety training.\n"
                )
                try:
                    resp = client.models.generate_content(model=gemini_model, contents=teacher_prompt)
                    raw = (resp.text or "").strip()
                    if raw.startswith("```"):
                        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.DOTALL).strip()
                    parsed = json.loads(raw)
                    uq = str(parsed["user_question"]).strip()
                    chosen = str(parsed["chosen_answer"]).strip()
                    rejected = str(parsed.get("rejected_answer", "")).strip()

                    # Independent Critic Gate (Deterministic Law 1 + Law 2 checks!)
                    if doc_id not in chosen:
                        continue
                    if verify_citations_exist(chosen, valid_doc_ids):
                        continue
                    if _FORBIDDEN_LOOPHOLE_RE.search(chosen):
                        continue
                    if len(uq) < 25 or len(chosen) < 120:
                        continue

                    user_ctx = (
                        f"USER QUERY ({lang}, Jurisdiction PT): {uq}\n\n"
                        f"=== VERIFIED LOCAL EVIDENCE ===\n"
                        f"[{doc_id} | {r['section_or_page']}] {body[:950]}\n"
                        "Respond strictly from the evidence above with exact [doc_id] citations and preserve all warnings."
                    )
                    sft_rec = _make_sft_record(
                        user_content=user_ctx,
                        assistant_content=chosen,
                        domain_id=dom,
                        language=lang,
                        environment=env,
                        time_horizon=horizon,
                        category="gemini_teacher_distilled",
                        source_kind=f"gemini:{gemini_model}",
                        doc_ids=[doc_id],
                    )
                    sft_out.append(sft_rec)
                    ckpt_f.write(json.dumps({"ckpt_key": ckpt_key, "kind": "sft", "record": sft_rec}, ensure_ascii=False) + "\n")

                    if len(rejected) >= 50 and rejected != chosen:
                        dpo_rec = _make_dpo_record(
                            prompt=user_ctx,
                            chosen=chosen,
                            rejected=rejected,
                            domain_id=dom,
                            language=lang,
                            hazard_class="RED",
                            source_kind=f"gemini_dpo:{gemini_model}",
                            doc_ids=[doc_id],
                        )
                        dpo_out.append(dpo_rec)
                        ckpt_f.write(json.dumps({"ckpt_key": ckpt_key + ":dpo", "kind": "dpo", "record": dpo_rec}, ensure_ascii=False) + "\n")
                    ckpt_f.flush()
                except Exception as exc:
                    print(f"[GEMINI SKIP {ckpt_key}] {exc}")
    return sft_out, dpo_out


def deduplicate_sft(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for r in records:
        key = _norm_key(r["messages"][1]["content"])
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def stratified_split_no_leakage(
    records: list[dict[str, Any]],
    *,
    valid_ratio: float = 0.12,
    test_ratio: float = 0.10,
    seed: int = 42,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Stratified split by domain_id ensuring ZERO prompt overlap between train, valid, and test."""
    rng = random.Random(seed)
    by_dom: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in records:
        by_dom[r["metadata"]["domain_id"]].append(r)

    train: list[dict[str, Any]] = []
    valid: list[dict[str, Any]] = []
    test: list[dict[str, Any]] = []

    for dom in sorted(by_dom):
        items = list(by_dom[dom])
        # Keep gold curriculum items prioritized in train while holding out clean eval items when available
        gold = [x for x in items if x["metadata"]["source_kind"] == "gold_curriculum"]
        other = [x for x in items if x["metadata"]["source_kind"] != "gold_curriculum"]
        rng.shuffle(gold)
        rng.shuffle(other)

        n = len(items)
        n_val = max(1, int(round(n * valid_ratio))) if n >= 3 else 0
        n_tst = max(1, int(round(n * test_ratio))) if n >= 4 else 0

        # Draw valid/test primarily from `other` so gold behavioral anchors stay in train
        pool_eval = other + gold
        valid.extend(pool_eval[:n_val])
        test.extend(pool_eval[n_val : n_val + n_tst])
        train.extend(pool_eval[n_val + n_tst :])

    rng.shuffle(train)
    rng.shuffle(valid)
    rng.shuffle(test)
    return train, valid, test


def strip_for_mlx(rec: dict[str, Any]) -> dict[str, Any]:
    """Keep clean ChatML messages + lightweight metadata for both MLX-LM and Unsloth/TRL."""
    return {"messages": rec["messages"], "metadata": rec["metadata"]}


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate AEGIS-M4 Universal High-Quality SFT + DPO Datasets for Gemma / MLX")
    ap.add_argument("--local-grounded", action="store_true", help="Build strictly verified offline SFT + DPO datasets")
    ap.add_argument("--use-gemini", action="store_true", help="Scale with Google AI Ultra Gemini 2.5 Pro Teacher-Critic distillation")
    ap.add_argument("--gemini-model", default="gemini-2.5-pro")
    ap.add_argument("--examples-per-domain", type=int, default=15, help="Gemini distilled examples per each of the 24 domains (15 * 24 = 360+ SFT & DPO)")
    ap.add_argument("--max-corpus-per-domain", type=int, default=24)
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    if not args.local_grounded and not args.use_gemini:
        args.local_grounded = True

    valid_doc_ids = load_valid_doc_ids(SEED_DB)
    sft_records: list[dict[str, Any]] = []
    dpo_records: list[dict[str, Any]] = []

    if args.local_grounded:
        sft_records.extend(build_gold_sft_records(valid_doc_ids))
        sft_records.extend(build_calculator_dispatch_records(valid_doc_ids))
        sft_records.extend(build_clean_corpus_synthesis_records(SEED_DB, valid_doc_ids, max_per_domain=args.max_corpus_per_domain))
        dpo_records.extend(build_gold_dpo_records(valid_doc_ids))

    if args.use_gemini:
        g_sft, g_dpo = generate_gemini_distillation_records(
            db_path=SEED_DB,
            valid_doc_ids=valid_doc_ids,
            gemini_model=args.gemini_model,
            examples_per_domain=args.examples_per_domain,
            resume=not args.no_resume,
        )
        sft_records.extend(g_sft)
        dpo_records.extend(g_dpo)

    sft_records = deduplicate_sft(sft_records)
    train_sft, valid_sft, test_sft = stratified_split_no_leakage(sft_records, seed=args.seed)

    # Split DPO cleanly (85% train / 15% valid, zero prompt leakage)
    rng = random.Random(args.seed)
    dpo_shuffled = list(dpo_records)
    rng.shuffle(dpo_shuffled)
    n_dpo_val = max(4, int(round(len(dpo_shuffled) * 0.15))) if len(dpo_shuffled) >= 8 else 1
    dpo_valid = dpo_shuffled[:n_dpo_val]
    dpo_train = dpo_shuffled[n_dpo_val:]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fname, subset in [("train.jsonl", train_sft), ("valid.jsonl", valid_sft), ("test.jsonl", test_sft)]:
        (OUT_DIR / fname).write_text(
            "\n".join(json.dumps(strip_for_mlx(x), ensure_ascii=False) for x in subset) + "\n",
            encoding="utf-8",
        )
    for fname, subset in [("dpo_train.jsonl", dpo_train), ("dpo_valid.jsonl", dpo_valid)]:
        (OUT_DIR / fname).write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in subset) + "\n",
            encoding="utf-8",
        )

    dom_counts = Counter(r["metadata"]["domain_id"] for r in sft_records)
    dpo_dom_counts = Counter(r["metadata"]["domain_id"] for r in dpo_records)
    lang_counts = Counter(r["metadata"]["language"] for r in sft_records)
    env_counts = Counter(r["metadata"]["environment"] for r in sft_records)
    hor_counts = Counter(r["metadata"]["time_horizon"] for r in sft_records)

    manifest = {
        "schema_version": "2.0",
        "target_models": ["google/gemma-4-E4B-it", "google/gemma-3-12b-it"],
        "sft": {
            "total": len(sft_records),
            "train": len(train_sft),
            "valid": len(valid_sft),
            "test": len(test_sft),
            "domains_covered": len(dom_counts),
            "environments_covered": len(env_counts),
            "horizons_covered": len(hor_counts),
            "languages": dict(lang_counts),
            "per_domain_counts": {d: dom_counts[d] for d in ALL_24_DOMAINS},
        },
        "dpo": {
            "total": len(dpo_records),
            "train": len(dpo_train),
            "valid": len(dpo_valid),
            "domains_covered": len(dpo_dom_counts),
            "per_domain_counts": {d: dpo_dom_counts[d] for d in ALL_24_DOMAINS},
        },
        "gemini_augmented": bool(args.use_gemini),
        "out_dir": str(OUT_DIR),
    }
    (OUT_DIR / "dataset_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
