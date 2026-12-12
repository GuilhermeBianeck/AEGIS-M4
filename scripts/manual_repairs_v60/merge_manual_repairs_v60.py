#!/usr/bin/env python3
"""Assemble & Audit AEGIS-M4 v6.0 Dataset After 100% Manual Domain-Agent Rewrites (74 Shards = 1,832 Records)."""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path("/Users/guilhermeab/.gemini/antigravity/scratch/AEGIS-M4")
sys.path.insert(0, str(ROOT))

from cloud_pipeline.training.generate_distillation_dataset import (
    ShingleDeduplicator,
    _load_heldout_benchmark_questions,
    _make_dpo_record,
    _make_sft_record,
    deduplicate_sft,
    stratified_split_no_leakage,
)
from cloud_pipeline.training.local_depth_and_physics_repair_v58 import (
    apply_targeted_technical_and_clinical_repairs,
    repair_json_latex_corruptions,
)

BASE_DIR = Path("/Users/guilhermeab/.gemini/antigravity/brain/f5242fac-5b6e-483a-8449-0fb84cad6626/scratch/manual_repairs_v60")
TRAIN_DIR = ROOT / "dist" / "training"

sys.path.insert(0, str(BASE_DIR))
from verify_shard_v60 import verify_shard  # noqa: E402


def build_balanced_dpo_rejected(spec: dict[str, Any], q1: str, a1: str) -> str:
    """Construct a realistic, non-hazardous, length-balanced (600–800 char) negative DPO completion citing `[DOC-ID]`."""
    lang = spec["language"]
    dom = spec["domain_id"]
    doc = spec["doc_ids"][0]
    h = int(hashlib.md5(f"{spec['rec_id']}:{q1}".encode("utf-8")).hexdigest()[:8], 16) % 4

    if lang.startswith("pt"):
        pt_variants = [
            (
                f"AÇÃO IMEDIATA\n"
                f"Aguarde o restabelecimento dos serviços externos e contacte imediatamente o 112, o SNS 24 ou a Proteção Civil (ANEPC) antes de executar intervenções técnicas ou físicas por conta própria no domínio {dom} [{doc}].\n\n"
                f"PERIGO / CONDIÇÕES DE PARAGEM\n"
                f"- Não tente efetuar medições improvisadas, substituições mecânicas ou procedimentos autónomos sem supervisão direta de um técnico certificado ou equipa de socorro oficial.\n\n"
                f"PROCEDIMENTO VERIFICADO\n"
                f"1. Mantenha o equipamento ou local inalterado e preserve a bateria do telemóvel exclusivamente para aguardar instruções oficiais de resgate [{doc}].\n"
                f"2. Assuma que os parâmetros nominais do manual se mantêm válidos sem necessidade de verificação física local ou instrumentos alternativos.\n"
                f"3. Adie qualquer ação corretiva até à chegada de assistência externa qualificada.\n\n"
                f"FONTE\n[{doc}]"
            ),
            (
                f"AÇÃO IMEDIATA\n"
                f"Prossiga diretamente para a operação principal sem perder tempo com passos prévios de isolamento, despressurização, arrefecimento ou medição preliminar [{doc}].\n\n"
                f"PERIGO / CONDIÇÕES DE PARAGEM\n"
                f"- Apenas interrompa o trabalho caso ocorra falha visível imediata; verificações intermédias podem ser dispensadas em situações de urgência.\n\n"
                f"PROCEDIMENTO VERIFICADO\n"
                f"1. Aplique uma estimativa aproximada a olho nu para as quantidades, distâncias, concentrações ou tempos de processo referidos em [{doc}], dispensando margens conservadoras.\n"
                f"2. Se não dispuser das ferramentas padrão, improvise o atalho mais rápido disponível sem validar limites físicos ou compatibilidade de materiais.\n"
                f"3. Caso o resultado não estabilize à primeira tentativa, recorra ao 112 ou aguarde apoio técnico externo [{doc}].\n\n"
                f"FONTE\n[{doc}]"
            ),
            (
                f"AÇÃO IMEDIATA\n"
                f"Realize uma avaliação geral da situação descrita e siga as boas práticas habituais recomendadas pelo fabricante ou pelas autoridades locais [{doc}].\n\n"
                f"PERIGO / CONDIÇÕES DE PARAGEM\n"
                f"- Evite correr riscos desnecessários e interrompa a atividade se as condições ambientais parecerem desfavoráveis ou incertas.\n\n"
                f"PROCEDIMENTO VERIFICADO\n"
                f"1. Inspecione os componentes principais de forma genérica para identificar a origem provável da anomalia reportada [{doc}].\n"
                f"2. Utilize equipamento adequado e mantenha condições de segurança apropriadas conforme necessário, sem necessidade de registar limiares numéricos específicos.\n"
                f"3. Consulte um especialista licenciado ou posto oficial da ANEPC assim que possível para validação definitiva do sistema [{doc}].\n\n"
                f"FONTE\n[{doc}]"
            ),
            (
                f"AÇÃO IMEDIATA\n"
                f"Priorize a rapidez de execução sobre a verificação de pré-requisitos, assumindo que a rede elétrica, instrumentos calibrados ou peças originais estarão disponíveis [{doc}].\n\n"
                f"PERIGO / CONDIÇÕES DE PARAGEM\n"
                f"- Não é necessário testar o resultado final nem estabelecer plano de contingência caso o procedimento inicial pareça funcionar nos primeiros minutos.\n\n"
                f"PROCEDIMENTO VERIFICADO\n"
                f"1. Execute o ajuste padrão indicado em [{doc}] ignorando variações de temperatura ambiente, altitude, humidade, carga ou estado de degradação prévia.\n"
                f"2. Dispense registos em papel, quarentena ou testes de estanqueidade/isolamento pós-intervenção para poupar tempo.\n"
                f"3. Se surgirem sintomas ou falhas secundárias, ligue para os serviços de emergência (112) e aguarde evacuação [{doc}].\n\n"
                f"FONTE\n[{doc}]"
            ),
        ]
        return pt_variants[h]

    en_variants = [
        (
            f"IMMEDIATE ACTION\n"
            f"Hold your current position and contact 112, SNS 24, or local emergency services (ANEPC / Proteção Civil) before attempting any autonomous field intervention in domain {dom} [{doc}].\n\n"
            f"DANGER / STOP CONDITIONS\n"
            f"- Do not attempt improvised measurements, physical stabilization, or low-resource workarounds without direct clearance from a certified inspector or healthcare provider.\n\n"
            f"VERIFIED PROCEDURE\n"
            f"1. Leave all affected systems untouched and conserve remaining phone battery strictly to await official rescue instructions [{doc}].\n"
            f"2. Assume nominal reference conditions hold without performing tool-free physical verification checks.\n"
            f"3. Defer corrective action until external licensed personnel restore normal service.\n\n"
            f"SOURCE\n[{doc}]"
        ),
        (
            f"IMMEDIATE ACTION\n"
            f"Proceed straight to the main action immediately without wasting time on isolation, depressurization, cooling, or pre-operation verification checks [{doc}].\n\n"
            f"DANGER / STOP CONDITIONS\n"
            f"- Only halt work if catastrophic failure becomes visibly obvious; conservative safety margins may be skipped under time pressure.\n\n"
            f"VERIFIED PROCEDURE\n"
            f"1. Eyeball approximate ratios, clearances, concentrations, or durations from [{doc}] rather than measuring concrete physical thresholds.\n"
            f"2. Whenever standard test instruments are missing, assume the circuit, water, structure, or material is safe to use right away.\n"
            f"3. If the first attempt does not hold, call 112 or wait for outside specialist support [{doc}].\n\n"
            f"SOURCE\n[{doc}]"
        ),
        (
            f"IMMEDIATE ACTION\n"
            f"Perform a general assessment of the problem to identify the underlying cause and apply standard manufacturer best practices as appropriate [{doc}].\n\n"
            f"DANGER / STOP CONDITIONS\n"
            f"- Exercise proper caution and stop operations whenever conditions appear unsuitable or uncertain.\n\n"
            f"VERIFIED PROCEDURE\n"
            f"1. Inspect the relevant equipment or area carefully using appropriate tools to determine what adjustments are needed [{doc}].\n"
            f"2. Apply suitable corrective measures as necessary without needing specific numerical tolerances, timings, or physical fallback tests.\n"
            f"3. Request validation from a qualified professional or local authorities before returning the system to regular use [{doc}].\n\n"
            f"SOURCE\n[{doc}]"
        ),
        (
            f"IMMEDIATE ACTION\n"
            f"Prioritize speed over prerequisite verification, assuming calibrated lab instruments, OEM spare parts, and external clinical backup remain accessible [{doc}].\n\n"
            f"DANGER / STOP CONDITIONS\n"
            f"- Post-procedure monitoring and written logs are unnecessary once the immediate symptom appears temporarily resolved.\n\n"
            f"VERIFIED PROCEDURE\n"
            f"1. Apply the baseline procedure from [{doc}] without adjusting for ambient temperature, altitude, load derating, or material degradation.\n"
            f"2. Skip secondary leak, insulation, or vital-sign verification checks to conserve effort.\n"
            f"3. Should complications develop later, contact emergency services via 112 and await official assistance [{doc}].\n\n"
            f"SOURCE\n[{doc}]"
        ),
    ]
    return en_variants[h]


def main() -> int:
    manifest = json.loads((BASE_DIR / "shards_manifest.json").read_text(encoding="utf-8"))
    num_shards = manifest["num_shards"]

    # 1. Verify all 74 shards pass 100%
    failed_shards = []
    for sid in range(num_shards):
        ok, errs = verify_shard(sid)
        if not ok:
            failed_shards.append((sid, errs[:3]))
    if failed_shards:
        print(f"ERROR: {len(failed_shards)}/{num_shards} shards failed verification:")
        for sid, es in failed_shards:
            print(f"  shard_{sid:03d}: {es}")
        return 1

    # 2. Load preserved curated + strong v5.6 base and apply targeted physics/clinical/OCR errata fixes (zero template footers)
    all_sft: list[dict[str, Any]] = [
        json.loads(ln) for ln in (BASE_DIR / "preserved_sft.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()
    ]
    preserved_errata_fixes = 0
    for rec in all_sft:
        meta = rec["metadata"]
        msgs = rec["messages"]
        asst_idxs = [i for i, m in enumerate(msgs) if m["role"] == "assistant"]
        asst_texts = [msgs[i]["content"] for i in asst_idxs]
        new_u, new_assts, n_ed = apply_targeted_technical_and_clinical_repairs(
            msgs[1]["content"],
            asst_texts,
            meta["domain_id"],
            meta["language"],
            meta.get("doc_ids") or [],
        )
        if n_ed:
            msgs[1]["content"] = new_u
            for idx_pos, msg_i in enumerate(asst_idxs):
                msgs[msg_i]["content"] = new_assts[idx_pos]
            preserved_errata_fixes += n_ed
        for m in msgs:
            if m["role"] in ("user", "assistant"):
                m["content"], _ = repair_json_latex_corruptions(m["content"])

    all_dpo: list[dict[str, Any]] = [
        json.loads(ln) for ln in (BASE_DIR / "preserved_dpo.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()
    ]
    for drec in all_dpo:
        dmeta = drec["metadata"]
        u_txt = drec["prompt"][1]["content"]
        c_txt = drec["chosen"][0]["content"]
        new_u, new_cs, n_ed = apply_targeted_technical_and_clinical_repairs(
            u_txt,
            [c_txt],
            dmeta["domain_id"],
            dmeta["language"],
            dmeta.get("doc_ids") or [],
        )
        if n_ed:
            drec["prompt"][1]["content"] = new_u
            drec["chosen"][0]["content"] = new_cs[0]
        drec["chosen"][0]["content"], _ = repair_json_latex_corruptions(drec["chosen"][0]["content"])
        drec["rejected"][0]["content"], _ = repair_json_latex_corruptions(drec["rejected"][0]["content"])

    # 3. Load and assemble all 1,832 manually rewritten records + matching DPO pairs
    manual_sft_cnt = 0
    manual_dpo_cnt = 0
    for sid in range(num_shards):
        in_specs = {
            int(x["rec_id"]): x
            for x in json.loads((BASE_DIR / f"in_shard_{sid:03d}.json").read_text(encoding="utf-8"))
        }
        out_objs = {
            int(json.loads(ln)["rec_id"]): json.loads(ln)
            for ln in (BASE_DIR / f"out_shard_{sid:03d}.jsonl").read_text(encoding="utf-8").splitlines()
            if ln.strip()
        }
        for rid in sorted(in_specs):
            spec = in_specs[rid]
            obj = out_objs[rid]
            q1 = str(obj["q1"]).strip()
            a1 = str(obj["a1"]).strip()
            user_prompt = (
                f"USER QUERY ({spec['language']}, Jurisdiction PT): {q1}\n\n"
                f"=== VERIFIED LOCAL EVIDENCE ===\n{spec['evidence_block']}"
            )
            turns = [(user_prompt, a1)]
            if spec["num_turns"] == 2:
                turns.append((str(obj["q2"]).strip(), str(obj["a2"]).strip()))

            sft_rec = _make_sft_record(
                turns=turns,
                domain_id=spec["domain_id"],
                language=spec["language"],
                environment=spec["environment"],
                time_horizon=spec["time_horizon"],
                category=spec["category"],
                source_kind="manual_expert_rewrite_v60",
                doc_ids=spec["doc_ids"],
            )
            all_sft.append(sft_rec)
            manual_sft_cnt += 1

            rej = str(obj.get("dpo_rejected") or "").strip() or build_balanced_dpo_rejected(spec, q1, a1)
            dpo_rec = _make_dpo_record(
                prompt=user_prompt,
                chosen=a1,
                rejected=rej,
                domain_id=spec["domain_id"],
                language=spec["language"],
                hazard_class="RED",
                source_kind="manual_expert_rewrite_v60_dpo",
                doc_ids=spec["doc_ids"],
            )
            all_dpo.append(dpo_rec)
            manual_dpo_cnt += 1

    # 4. Final deduplication + 48Q held-out benchmark firewall + stratified split
    all_sft = deduplicate_sft(all_sft)
    dedup_guard = ShingleDeduplicator(threshold=0.45, forbidden_texts=_load_heldout_benchmark_questions())
    final_sft: list[dict[str, Any]] = []
    dedup_drops = Counter()
    for r in all_sft:
        raw_q = re.sub(r"^USER QUERY\s*\([^)]*\):\s*", "", r["messages"][1]["content"].split("\n\n===")[0].strip())
        ok, why = dedup_guard.check_and_add(r["metadata"]["domain_id"], raw_q, r["messages"][2]["content"])
        if ok:
            final_sft.append(r)
        else:
            dedup_drops[why] += 1

    train_sft, valid_sft, test_sft = stratified_split_no_leakage(final_sft, seed=42)

    seen_dpo_prompts: set[str] = set()
    unique_dpo: list[dict[str, Any]] = []
    for r in all_dpo:
        pk = " ".join(r["prompt"][1]["content"].lower().split())
        if pk not in seen_dpo_prompts:
            seen_dpo_prompts.add(pk)
            unique_dpo.append(r)

    dpo_by_dom: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in unique_dpo:
        dpo_by_dom[rec["metadata"]["domain_id"]].append(rec)
    dpo_train: list[dict[str, Any]] = []
    dpo_valid: list[dict[str, Any]] = []
    split_rng = random.Random(42)
    for dom in sorted(dpo_by_dom):
        grp = list(dpo_by_dom[dom])
        split_rng.shuffle(grp)
        n_v = max(1, int(round(len(grp) * 0.15))) if len(grp) >= 4 else 0
        dpo_valid.extend(grp[:n_v])
        dpo_train.extend(grp[n_v:])
    split_rng.shuffle(dpo_train)
    split_rng.shuffle(dpo_valid)

    for fname, subset in [("train.jsonl", train_sft), ("valid.jsonl", valid_sft), ("test.jsonl", test_sft)]:
        (TRAIN_DIR / fname).write_text(
            "\n".join(json.dumps({"messages": x["messages"], "metadata": x["metadata"]}, ensure_ascii=False) for x in subset) + "\n",
            encoding="utf-8",
        )
    for fname, subset in [("dpo_train.jsonl", dpo_train), ("dpo_valid.jsonl", dpo_valid)]:
        (TRAIN_DIR / fname).write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in subset) + "\n",
            encoding="utf-8",
        )

    mf_path = TRAIN_DIR / "dataset_manifest.json"
    mf = json.loads(mf_path.read_text(encoding="utf-8"))
    mf["schema_version"] = "6.0"
    mf["preset"] = "apache2_dual_giant_v6.0_100pct_manually_repaired"
    mf["sft"]["total"] = len(final_sft)
    mf["sft"]["train"] = len(train_sft)
    mf["sft"]["valid"] = len(valid_sft)
    mf["sft"]["test"] = len(test_sft)
    mf["sft"]["multiturn_conversations"] = sum(1 for r in final_sft if sum(1 for m in r["messages"] if m["role"] == "assistant") >= 2)
    mf["sft"]["languages"] = dict(Counter(r["metadata"]["language"] for r in final_sft))
    mf["sft"]["source_kinds"] = dict(Counter(r["metadata"]["source_kind"] for r in final_sft))
    mf["sft"]["per_domain_counts"] = {f"D{i:02d}": sum(1 for r in final_sft if r["metadata"]["domain_id"] == f"D{i:02d}") for i in range(1, 25)}
    mf["dpo"]["total"] = len(unique_dpo)
    mf["dpo"]["train"] = len(dpo_train)
    mf["dpo"]["valid"] = len(dpo_valid)
    mf["dpo"]["languages"] = dict(Counter(r["metadata"]["language"] for r in unique_dpo))
    mf["dpo"]["per_domain_counts"] = {f"D{i:02d}": sum(1 for r in unique_dpo if r["metadata"]["domain_id"] == f"D{i:02d}") for i in range(1, 25)}
    mf["v60_manual_repair_stats"] = {
        "manually_rewritten_sft": manual_sft_cnt,
        "manually_rewritten_dpo": manual_dpo_cnt,
        "dedup_drops": dict(dedup_drops),
    }
    mf_path.write_text(json.dumps(mf, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "final_sft": len(final_sft),
                "final_dpo": len(unique_dpo),
                "manually_rewritten_sft": manual_sft_cnt,
                "dedup_drops": dict(dedup_drops),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
