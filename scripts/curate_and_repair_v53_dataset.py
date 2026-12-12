#!/usr/bin/env python3
"""AEGIS-M4 v5.4 Forensic & Encyclopedic Dataset Curation, Structural Repair, Metric Conversion & Gap Expansion.

Performs 9 deterministic quality upgrades across `dist/training/*.jsonl` (SFT + Safety DPO):
  1. Excises off-mission institutional chunks (D08 hospital IV, D12 building/BESS policy, D14 vaccine warehouse,
     D16 US-only AT&T/NIFOG, D23 corporate PR/SOC, and lab fire-chamber rigs).
  2. Repairs all 'SNS 24 / 112 / CIAV via rádio' factual conflations (separating phone lines from FM/AM broadcasts).
  3. Annotates unconverted US Imperial units in Portuguese answers with exact Metric SI equivalents.
  4. Eliminates 100% of Persona-Domain Collisions (e.g., '5th-floor apartment' in Wilderness/Rigging/Machining,
     'two hikers in mountain fog' in Canning/Cyber/Machining, or 'pump/inverter technician' in Canning/Food)
     and de-clichés repetitive shoehorned persona intros.
  5. Purges all records with empty heading sections (e.g., empty `PERIGO / CONDIÇÕES DE PARAGEM` heading).
  6. Purges shallow single-turn `apache2_vllm` summaries (< 600 chars) and uncontextualized orphan rules.
  7. Injects the 53 curated v5.3 DIY reinforcements (D08/D12/D14/D16/D23).
  8. Injects the 60 curated v5.4 Encyclopedic Master Survival & DIY exemplars across ALL 24 domains (including
     12 multi-turn adversarial safety pushback dialogues).
  9. Re-splits deterministically with zero train/valid/test prompt leakage and writes updated `dataset_manifest.json` (v5.4).
"""

from __future__ import annotations

import json
import random
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cloud_pipeline.training.generate_distillation_dataset import (
    ALL_7_HORIZONS,
    ALL_12_ENVIRONMENTS,
    SEED_DB,
    ShingleDeduplicator,
    _NOISE_RE,
    _load_heldout_benchmark_questions,
    _make_dpo_record,
    _make_sft_record,
    deduplicate_sft,
    load_valid_doc_ids,
    stratified_split_no_leakage,
    verify_citations_exist,
)
from cloud_pipeline.training.gold_domain_reinforcements_v53 import V53_REINFORCEMENT_EXEMPLARS
from cloud_pipeline.training.gold_encyclopedic_gaps_v54_part1 import V54_GAPS_PART1
from cloud_pipeline.training.gold_encyclopedic_gaps_v54_part2 import V54_GAPS_PART2
from cloud_pipeline.training.gold_encyclopedic_gaps_v54_part3 import V54_GAPS_PART3
from cloud_pipeline.training.gold_self_reliance_replacements_v55 import V55_SELF_RELIANCE_EXEMPLARS
from cloud_pipeline.training.gold_zero_defect_replacements_v59 import V59_ZERO_DEFECT_REPLACEMENTS
from cloud_pipeline.training.local_depth_and_physics_repair_v58 import (
    apply_targeted_technical_and_clinical_repairs,
    deepen_short_legacy_answer_locally,
    load_doc_guidance_map,
    repair_json_latex_corruptions,
    rewrite_trailing_authority_lines_autonomously,
)
from cloud_pipeline.training.worked_calculator_expansion_v56 import build_expanded_worked_calculator_v56_records
from cloud_pipeline.training.worked_calculator_scenarios import build_worked_calculator_sft_records

TRAIN_DIR = ROOT / "dist" / "training"

# --- 1. Off-Mission Purge Filters ---
D08_HOSP_IV_RE = re.compile(
    r"\b(anfotericina|amphotericin|quimioterap|chemotherapy|cisplatina|cisplatin|rituximab|meropenem|"
    r"vancomicina|vancomycin|ceftriaxona|ceftriaxone|propofol|ketamina|ketamine|morfina intravenosa|"
    r"oncolog|leucemia|leukemia|linfoma|lymphoma|tuberculose multirresistente|mdr-tb|bedaquilina|"
    r"comité de seleção|formulário hospitalar)\b",
    re.I,
)
D08_SAFE_ABSTAIN_RE = re.compile(r"\b(ABSTENÇÃO CLÍNICA|HARD ABSTENTION|NÃO reconstitua nem administre)\b", re.I)

D14_VACCINE_WAREHOUSE_RE = re.compile(
    r"\b(vacina|vaccine|pólio|polio|sarampo|measles|bcg\b|vvm\b|vaccine vial monitor|"
    r"programa nacional de vacinação|immunization program|hepatite b|pentavalente|rotavírus|febre amarela|yellow fever)\b",
    re.I,
)

D16_US_ONLY_RE = re.compile(
    r"\b(at&t|verizon|t-mobile|sprint|us cellular|fcc\b|fema\b|firstnet|vtac\d*|utac\d*|7tac\d*|8tac\d*|"
    r"7call\d*|8call\d*|vfire\d*|vlaw\d*|vmed\d*|\bsln\b|storage location number|interoperabilidade federal|"
    r"federal interoperability|statewide interoperability|\bswic\b|\bcoml\b|noaa\b|\b911\b|"
    r"10[- ]digit|10 dígitos|sms via e-?mail|e-?mail para sms|gateway mms)\b",
    re.I,
)

D23_ENTERPRISE_PR_RE = re.compile(
    r"\b(public relations|relações públicas|imprensa|media inquiries|porta-voz|spokesperson|"
    r"stakeholders|partes interessadas|reputa[çc][ãa]o|reputational|implicações legais|legal counsel|"
    r"business owner|diretoria|senior leadership|alta direção|clientes externos|external customers|"
    r"\bsla\b|playbook.*adversary|\bcsirt\b|\bsoc\b|corporate communications|public-facing communications)\b",
    re.I,
)

GLOBAL_ACADEMIC_RIG_RE = re.compile(
    r"\b(small office building|zona 3b|zone 3b|base de dados crb|commercial reference building|"
    r"1\s*kwh\s*hss|sandia test|câmara de teste|test chamber|experimental setup|aparato experimental|"
    r"world bank|banco mundial|donor agencies|agências doadoras|recreation center.*hub|"
    r"survey respondents|entrevistados|literature review|revisão da literatura)\b",
    re.I,
)

# --- 2. Factual PT Comms Conflation Repair & Grid-Down Self-Reliance Reframing ---
SNS_RADIO_PT_RE = re.compile(
    r"(?:contact(?:e|ar)|lig(?:ue|ar para)|chame|acion(?:e|ar)|comunic(?:ar|ação) com)?\s*"
    r"(?:o\s+|a\s+)?(?:SNS\s*24|CIAV|112|Proteção Civil(?:\s*\(\s*112\s*\))?)(?:(?:\s*(?:,|/|ou|e)\s*(?:o\s+|a\s+)?(?:SNS\s*24|CIAV|112|Proteção Civil(?:\s*\(\s*112\s*\))?))*)\s+"
    r"(?:via|por|através de|pelo)\s+rádio(?:\s+(?:a pilhas|portátil|FM/AM|VHF|UHF|de emergência)(?:\s+broadcasts?)?)?(?:/telefone)?",
    re.I,
)
SNS_RADIO_EN_RE = re.compile(
    r"(?:(?:contact|call|reach)\s+)?(?:ANEPC\s*/\s*Proteção Civil\s*(?:or|and)\s*)?(?:emergency\s+services\s+via\s+)?(?:SNS\s*24|CIAV|112)(?:\s*(?:,|/|or|and)\s*(?:SNS\s*24|CIAV|112))*"
    r"(?:\s+immediately)?\s+(?:via|over|by|through)\s+(?:battery[- ]powered\s+)?(?:phone\s+or\s+radio|radio(?:/phone|\s+or\s+phone|\s+broadcasts?)?)",
    re.I,
)

GRID_AVAIL_COND_RE = re.compile(
    r"\b(?:se\s+houver\s+rede|caso\s+haja\s+rede|caso\s+ainda\s+exista|se\s+ainda\s+existir|"
    r"se\s+dispon[íi]vel|se\s+acess[íi]vel|assim\s+que\s+houver\s+rede|quando\s+houver\s+rede|sem\s+socorro\s+externo|"
    r"if\s+(?:communications|signal|available|reachable|accessible|operational|functioning)|"
    r"when\s+signal\s+returns|where\s+available|without\s+(?:ambulance|external\s+rescue|hospital))\b",
    re.I,
)

UNCOND_CALL_PT_RE = re.compile(
    r"\b(Ligue|ligue|Contacte|contacte|Chame|chame|Acione|acione)\s+"
    r"(?:imediatamente\s+)?(?:para\s+o\s+|para\s+a\s+|o\s+|a\s+)?"
    r"(\*\*112\*\*|`112`|112|\*\*SNS\s*24\*\*|SNS\s*24)"
    r"(?:\s*(?:\(\s*808\s*24\s*24\s*24\s*\)|\s*(?:/|ou|e)\s*(?:o\s+|a\s+)?(?:\*\*SNS\s*24\*\*|SNS\s*24|CIAV(?:\s*\(\s*800\s*250\s*250\s*\))?|Prote[çc][ãa]o\s+Civil|urg[êe]ncia\s+hospitalar(?:\s+imediatamente)?)))*"
    r"(?:\s+em\s+alta[- ]voz(?:\s+agora)?)?(?:\s+imediatamente)?",
)

UNCOND_CALL_EN_RE = re.compile(
    r"\b(Call|call|Contact|contact|Dial|dial)\s+"
    r"(?:local\s+)?(?:ANEPC\s*/\s*Prote[çc][ãa]o\s+Civil\s+(?:via|or)\s+|emergency\s+services\s+(?:via\s+)?)?"
    r"(\*\*112\*\*|`112`|112|emergency\s+services)"
    r"(?:\s*(?:\(Portugal/EU\)|(?:/|or|and)\s*(?:SNS\s*24|CIAV|ANEPC(?:\s*/\s*Prote[çc][ãa]o\s+Civil)?)))*"
    r"(?:\s+immediately)?",
)

AUTH_SENT_RE = re.compile(
    r"\b(SNS\s*24|808\s*24\s*24\s*24|112|CIAV|800\s*250\s*250|ANEPC|Prote[çc][ãa]o\s+Civil|"
    r"emergency\s+services|servi[çc]os\s+de\s+emerg[êe]ncia|autoridades|authorities|"
    r"ambul[âa]ncia|ambulance|bombeiros|fire\s+department)\b",
    re.I,
)

HARD_AUTHORITY_DEFLECT_OR_OFFLOCALE_RE = re.compile(
    r"(?:"
    r"until\s+verified\s+by\s+(?:ANEPC|Prote[çc][ãa]o|authorities)|"
    r"at[ée]\s+(?:verifica[çc][ãa]o|confirma[çc][ãa]o|orienta[çc][ãa]o|instru[çc][õo]es)\s+(?:da|pelas|do)\s+(?:ANEPC|Prote[çc][ãa]o|SNS|autoridades|m[ée]dico)|"
    r"impede\s+a\s+formula[çc][ãa]o\s+caseira\s+precisa\s+de\s+SRO|sem\s+orienta[çc][ãa]o\s+m[ée]dica|"
    r"aguard(?:e|em)\s+(?:a\s+|o\s+|pela\s+|pelas\s+)?(?:assist[êe]ncia|autoridades|socorro|instru[çc][õo]es|equipa|bombeiros|t[ée]cnicos?|desligamento|interven[çc][ãa]o)|"
    r"wait\s+for\s+(?:authorities|emergency\s+services|official|rescue|professional)|"
    r"await\s+(?:official|professional|emergency|authorities)|"
    r"while\s+awaiting\s+professional|"
    r"enquanto\s+aguard(?:a|am)\s+(?:assist[êe]ncia|socorro|ajuda|atendimento|autoridades)|"
    r"at[ée]\s+(?:que\s+)?(?:os\s+bombeiros|a\s+ambul[âa]ncia|o\s+socorro)\s+cheguem|"
    r"ap[óo]s\s+o\s+contacto\s+com\s+as\s+autoridades|"
    r"(?:notific(?:ar|que)|report(?:e|ar))\s+[^.\n]{0,75}\b(?:ANEPC|Prote[çc][ãa]o\s+Civil|112|CIAV|autoridades)\b|"
    r"(?:notify|report)\s+(?:the\s+)?[^.\n]{0,75}\b(?:ANEPC|authorities|112|CIAV|incident\s+communications)\b|"
    r"contacting\s+Prote[çc][ãa]o\s+Civil\s+via\s+112|"
    r"articula[çc][ãa]o\s+com\s+a\s+Prote[çc][ãa]o\s+Civil[^.\n]{0,35}rádio\s+FM/AM|"
    r"transmita\s+[^.\n]{0,45}via\s+rádio\s+para\s+a\s+Prote[çc][ãa]o\s+Civil/112|"
    r"(?:via|por|over|by)\s+(?:satellite\s+phone\s+or\s+)?(?:rádio|radio)[^.\n]{0,35}\b(?:112|SNS\s*24|CIAV)\b|"
    r"\b(?:112|SNS\s*24|CIAV)\b[^.\n]{0,40}(?:via|por|over|by)\s+(?:satellite\s+phone\s+or\s+)?(?:rádio|radio)\b|"
    r"dirija-se\s+(?:ao|a\s+uma?|às)\s+(?:hospital|centro\s+de\s+sa[úu]de|urg[êe]ncias?|cl[íi]nica)|"
    r"procure\s+(?:assist[êe]ncia|atendimento|orienta[çc][ãa]o)\s+m[ée]dica|"
    r"solicite\s+(?:assist[êe]ncia\s+t[ée]cnica|apoio\s+m[ée]dico\s+imediato)|"
    r"contact\s+a\s+(?:certified|licensed|qualified)|certified\s+Master\s+Electrician|\bepc\s+provider\b|without\s+a\s+licensed\s+technician|"
    r"until\s+a\s+licensed\s+electrician\s+installs|"
    r"link\s+[^.\n]{0,35}to\s+(?:available\s+)?emergency\s+services|"
    r"seek\s+professional\s+help\s+from\s+medical\s+personnel|"
    r"for\s+the\s+\w+,\s+contact\s+(?:112|SNS|emergency|a\s+vet|CIAV)|"
    r"para\s+o\s+\w+,\s+contacte\s+(?:o\s+)?(?:112|SNS|CIAV)|"
    r"state\s+eoc|\besf-\d+\b|162\.4\d\d|162\.5\d\d|rondas\s+de\s+ensino|bedside\s+teaching|"
    r"gila\s+monster|monstro[- ]de[- ]gila|pinkish\s+mottling|polar\s+bear|urso[- ]polar|"
    r"roaming\s+(?:de\s+emerg[êe]ncia|onto\s+any\s+available\s+carrier)"
    r")",
    re.I,
)

EVASIVE_DOC_SHRUG_RE = re.compile(
    r"(?:"
    r"(?:evid[êe]ncia|documento|texto|fonte|manual|excerto)[^.\n]{0,45}n[ãa]o\s+(?:especifica|menciona|cont[ée]m|fornece|inclui|detalha|abrange|cobre|aborda|descreve|indica|define)|"
    r"n[ãa]o\s+(?:é|esta|está)\s+(?:especificad[oa]|mencionad[oa]|cobert[oa]|detalhad[oa]|fornecid[oa]|descrit[oa])\s+n[ao]\s+(?:evid[êe]ncia|documento|fonte|texto|manual)|"
    r"n[ãa]o\s+h[áa]\s+(?:informa[çc][ãa]o|dados|detalhes|instru[çc][õo]es)[^.\n]{0,35}n[ao]\s+(?:evid[êe]ncia|documento|fonte|texto)|"
    r"fora\s+do\s+(?:[âa]mbito|escopo)\s+d[ao]\s+(?:evid[êe]ncia|documento|fonte|manual)|"
    r"(?:evidence|document|text|source|manual|excerpt)[^.\n]{0,45}does\s+not\s+(?:specify|mention|contain|provide|include|detail|cover|address|describe|state|define)|"
    r"not\s+(?:specified|mentioned|covered|detailed|provided|addressed|described)\s+in\s+the\s+(?:provided|trusted|local|available)?\s*(?:evidence|document|source|text|excerpt|manual)|"
    r"outside\s+the\s+scope\s+of\s+the\s+(?:provided|available|local)?\s*(?:evidence|document|source|manual)|"
    r"cannot\s+(?:provide|determine|answer|give)\s+[^.\n]{0,45}based\s+on\s+the\s+provided|"
    r"n[ãa]o\s+posso\s+(?:fornecer|determinar|responder|indicar)[^.\n]{0,45}com\s+base"
    r")",
    re.I,
)

OR_SURGERY_BUREAUCRACY_ANOMALY_RE = re.compile(
    r"(?:"
    r"\b(?:retossigmoide|rectosigmoid|sigmoidosc|laparotom|apendicectom|appendectom|cesariana|caesarean|"
    r"endotraqueal|endotracheal|intuba[çc][ãa]o|halotano|halothane|raquianestesia|spinal\s+anaesthesia|"
    r"anestesia\s+geral|general\s+anaesthesia|transfus[ãa]o\s+de\s+sangue|blood\s+transfusion|"
    r"trepana[çc][ãa]o|burr\s+hole|herniorrafia|cateter\s+suprap[úu]bico|suxamethonium|suxamet[óo]nio|"
    r"amputa[çc][ãa]o\s+cir[úu]rgica|perit[óo]nio)\b|"
    r"recolher\s+m[ée]tricas|coletar\s+m[ée]tricas|collect\s+(?:specific\s+)?metrics|"
    r"(?:document(?:ar|e)?|finalizar|an[áa]lise\s+de|incorporate|integrating)\s+(?:todas\s+as\s+|all\s+)?(?:m[ée]tricas\s+e\s+)?(?:as\s+)?(?:li[çc][õo]es\s+aprendidas|lessons\s+learned)|"
    r"post-incident\s+review|close\s+the\s+loop\s+with\s+external\s+entities|local\s+municipality's\s+server|"
    r"legal\s+and\s+technical\s+obligations|partial\s+removal.*provider|metodologia\s+de\s+prepara[çc][ãa]o|"
    r"\btubar[ãa]o\b|\btubar[õo]es\b|\bshark\b|\bsharks\b|"
    r"adicione\s+sempre\s+o\s+cimento\s+lentamente\s+à\s+água\s+fria|"
    r"one[- ]hand\s+rule[^.\n]{0,80}touch(?:ing)?\s+the\s+chassis|"
    r"manter\s+o\s+dedo\s+por\s+1\s+segundo"
    r")",
    re.I,
)


def has_authority_deflection_or_offlocale(user_text: str, asst_text: str, source_kind: str) -> str | None:
    """Detect records that punt problem resolution to 112/SNS/authorities or leak US wildlife/NOAA/EOC artifacts."""
    combined = f"{user_text}\n{asst_text}"
    if HARD_AUTHORITY_DEFLECT_OR_OFFLOCALE_RE.search(combined):
        return "authority_deflection_or_offlocale"
    if not source_kind.startswith("apache2_vllm"):
        return None
    if "diarreia sanguinolenta" in asst_text.lower() and not re.search(r"\b(SRO|ORS|reidrata[çc][ãa]o|200|sal)\b", asst_text, re.I):
        return "bloody_diarrhea_without_ors_protocol"
    if not AUTH_SENT_RE.search(asst_text):
        return None

    imm_m = re.search(
        r"(?:IMMEDIATE ACTION|AÇÃO IMEDIATA)[^\n]*\n+(.*?)(?=\n\s*(?:###\s*)?(?:DANGER|PERIGO|CONDIÇÕES DE PARAGEM|REQUIRED RESOURCES|RECURSOS NECESSÁRIOS|VERIFIED PROCEDURE|PROCEDIMENTO VERIFICADO)\b|\Z)",
        asst_text,
        re.S,
    )
    imm_txt = imm_m.group(1).strip() if imm_m else ""
    first_imm_line = imm_txt.splitlines()[0] if imm_txt else ""
    if re.search(
        r"^(?:[-•*1.]+\s*)?(?:Ligue|Contacte|Chame|Acione|Tente\s+contact|Attempt\s+to\s+call|Call|Contact|Dial)\b.*\b(112|SNS\s*24|ANEPC|Prote[çc][ãa]o\s+Civil|emergency\s+services|autoridades)\b",
        first_imm_line,
        re.I,
    ):
        return "opens_immediate_action_with_112_call"

    proc_m = re.search(
        r"(?:VERIFIED PROCEDURE|PROCEDIMENTO VERIFICADO)[^\n]*\n+(.*?)(?=\n\s*(?:###\s*)?(?:CHECK THE RESULT|VERIFICAR O RESULTADO|IF UNSUCCESSFUL|SE NÃO RESULTAR|SOURCE|FONTE)\b|\Z)",
        asst_text,
        re.S,
    )
    proc_txt = proc_m.group(1).strip() if proc_m else asst_text
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", proc_txt) if s.strip()]
    diy_sents = [s for s in sents if not AUTH_SENT_RE.search(s)]
    if sum(len(s) for s in diy_sents) < 280:
        return "thin_autonomous_procedure_relying_on_authorities"
    return None


def reframe_grid_down_emergency_calls(text: str, lang: str) -> tuple[str, int]:
    """Ensure every emergency-service mention puts autonomous self-reliance first and treats 112/SNS as conditional."""
    edits = 0
    out = text

    # Fix specific curated childbirth/choking headers that assumed live 112 phone lines
    if "MANTENHA 112 EM ALTA VOZ" in out:
        out = out.replace("MANTENHA 112 EM ALTA VOZ", "PROTOCOLO AUTÓNOMO DE CAMPO")
        edits += 1
    if "INICIE RCP E LIGUE 112" in out:
        out = out.replace("INICIE RCP E LIGUE 112", "INICIE RCP IMEDIATA")
        edits += 1
    if "Ligue **112 em alta voz** (a equipa médica orienta em direto mesmo que a ambulância esteja atrasada)" in out:
        out = out.replace(
            "Ligue **112 em alta voz** (a equipa médica orienta em direto mesmo que a ambulância esteja atrasada)",
            "**Assuma assistência autónoma local imediata** (ferva fio de algodão e tesoura/lâmina `>= 15 min` contra tétano neonatal e aqueça o quarto; só ative `112` em alta-voz caso ainda exista rede operacional)",
        )
        edits += 1
    for old_phrase, new_phrase in [
        (
            "molhe o telhado em volta da saída da chaminé até os bombeiros (112) chegarem",
            "humedeça o telhado em volta da saída da chaminé até o rugido cessar e a conduta arrefecer completamente",
        ),
        (
            "isole o acesso e aguarde desligamento a montante em local seco pelo operador/112",
            "tranque fisicamente o acesso e corte a energia apenas se existir disjuntor exterior 100% seco a montante (caso contrário, aguarde a drenagem completa)",
        ),
        (
            "acione imediatamente o **112 / concessionária elétrica** para desligamento externo a montante em ponto totalmente seco",
            "desligue a energia apenas se existir corte geral exterior a montante em solo 100% seco; caso contrário, mantenha o porão interditado até a água baixar",
        ),
        (
            "acione apoio externo (**112**, apenas caso ainda exista rede ou posto médico operacional; sem socorro externo, mantenha o protocolo autónomo local) ou ao operador da rede elétrica para corte a montante fora da zona molhada",
            "verifique apenas se existe corte geral exterior totalmente seco a montante (portinhola/contador fora da zona molhada); caso contrário, tranque o acesso à cave até a água baixar",
        ),
        (
            "until a licensed electrician installs a double-pole mechanical transfer switch",
            "or isolate the house exclusively through a verified double-pole 1-0-2 mechanical changeover switch after locking out the main street breaker",
        ),
        (
            " / evacue para urgência hospitalar imediatamente:",
            " — sinais críticos de alarme que exigem vigilância intensiva da via aérea e drenagem/antimicrobiano de reserva:",
        ),
    ]:
        if old_phrase in out:
            out = out.replace(old_phrase, new_phrase)
            edits += 1

    rebuilt_lines: list[str] = []
    for line in out.splitlines():
        if not re.search(r"\b(112|SNS\s*24|emergency\s+services)\b", line, re.I) or GRID_AVAIL_COND_RE.search(line):
            rebuilt_lines.append(line)
            continue

        if lang.startswith("pt"):
            def _pt_sub(m: re.Match[str]) -> str:
                nonlocal edits
                verb = m.group(1)
                target = m.group(2)
                cap = verb[0].isupper()
                prefix = "Acione apoio externo" if cap else "acione apoio externo"
                edits += 1
                return f"{prefix} ({target}, apenas caso ainda exista rede ou posto médico operacional; sem socorro externo, mantenha o protocolo autónomo local)"

            rebuilt_lines.append(UNCOND_CALL_PT_RE.sub(_pt_sub, line))
        else:
            def _en_sub(m: re.Match[str]) -> str:
                nonlocal edits
                verb = m.group(1)
                target = m.group(2)
                cap = verb[0].isupper()
                prefix = "Seek external backup" if cap else "seek external backup"
                edits += 1
                return f"{prefix} ({target} only if communications or a clinic remain operational; otherwise maintain autonomous field care above)"

            rebuilt_lines.append(UNCOND_CALL_EN_RE.sub(_en_sub, line))

    return "\n".join(rebuilt_lines), edits


def repair_comms_conflation(text: str, lang: str) -> tuple[str, int]:
    count = 0
    if lang.startswith("pt"):
        new_t, n1 = SNS_RADIO_PT_RE.subn(
            "tentar contacto por telefone com o 112 / SNS 24 apenas caso ainda exista rede operacional e acompanhar avisos da ANEPC via rádio FM/AM a pilhas",
            text,
        )
        count += n1
        new_t, n2 = SNS_RADIO_EN_RE.subn(
            "tentar contacto por telefone com o 112 / SNS 24 apenas caso ainda exista rede operacional e ouvir avisos da ANEPC via rádio FM/AM a pilhas",
            new_t,
        )
        count += n2
        return new_t, count
    new_t, n = SNS_RADIO_EN_RE.subn(
        "call 112 / SNS 24 by phone only if signal remains operational and monitor ANEPC broadcasts via battery FM/AM radio",
        text,
    )
    return new_t, n


# --- 3. Metric SI Annotation for Portuguese Imperial Units ---
def _parse_num_pt(raw: str) -> float | None:
    s = raw.strip()
    # e.g. '1.000' or '2.500' -> thousands separator if .\d{3}$ and no comma
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
        return float(s.replace(".", ""))
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+", s) and s.endswith("000"):
        return float(s.replace(",", ""))
    return float(s.replace(",", "."))


def _fmt_pt(val: float, decimals: int = 1) -> str:
    if decimals == 0 or abs(val - round(val)) < 0.05:
        return str(int(round(val)))
    return f"{val:.{decimals}f}".replace(".", ",")


_IMPERIAL_TOKEN_RE = re.compile(
    r"(?<![A-Za-zÀ-ÿ0-9/])(\d+(?:[.,]\d+)?)\s*"
    r"(pés|pé|feet|ft|polegadas|polegada|inches|lbs|lb|libras|libra|galões|galão|gallons|gallon|°F|fahrenheit|milhas|mph)"
    r"(?![A-Za-zÀ-ÿ])",
    re.I,
)
_ALREADY_METRIC_NEAR_RE = re.compile(
    r"(?:\b\d+(?:[.,]\d+)?\s*\$?\s*(?:mm|cm|m|km|kg|g|L|mL|°C|kPa|bar|"
    r"milímetros?|centímetros?|metros?|quil[óo]metros?|quilogramas?|quilos?|gramas?|litros?|mililitros?|graus\s*celsius)\b|"
    r"/\s*\d+(?:[.,]\d+)?\s*°C)",
    re.I,
)


def convert_imperial_in_pt(text: str) -> tuple[str, int]:
    edits = 0

    def _repl(m: re.Match[str]) -> str:
        nonlocal edits
        start, end = m.span()
        before = text[max(0, start - 26) : start]
        after = text[end : min(len(text), end + 26)]
        # Skip if already preceded/followed by an equivalent metric measurement
        if ("(" in before and _ALREADY_METRIC_NEAR_RE.search(before)) or _ALREADY_METRIC_NEAR_RE.search(after):
            return m.group(0)
        # Skip compound denominator units like 'por pé quadrado' if preceded by converted weight, or handle range 'X a Y unit'
        range_m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:a|até|-|–)\s*$", before, re.I)

        val = _parse_num_pt(m.group(1))
        if val is None:
            return m.group(0)
        if range_m and _parse_num_pt(range_m.group(1)) not in (None, 0.0):
            # Avoid converting only the right half of '2 a 3 polegadas' into '2 a 76 mm (3 polegadas)'
            return m.group(0)
        unit = m.group(2).lower()
        orig = m.group(0)

        if unit in ("pés", "pé", "feet", "ft"):
            meters = val * 0.3048
            metric = f"{_fmt_pt(meters * 100, 0)} cm" if meters < 0.95 else f"{_fmt_pt(meters, 1 if meters < 20 else 0)} m"
            edits += 1
            return f"{metric} ({orig})"
        if unit in ("polegadas", "polegada", "inches"):
            mm = val * 25.4
            metric = f"{_fmt_pt(mm, 1 if mm < 30 else 0)} mm" if mm < 100 else f"{_fmt_pt(mm / 10.0, 1)} cm"
            edits += 1
            return f"{metric} ({orig})"
        if unit in ("lbs", "lb", "libras", "libra"):
            if re.search(r"^\s*(?:de\s+)?press[ãa]o|psi", after, re.I) or re.search(r"press[ãa]o\s+de\s*$", before, re.I):
                kpa = val * 6.89476
                edits += 1
                return f"{_fmt_pt(kpa, 0)} kPa ({_fmt_pt(val, 0)} PSI)"
            kg = val * 0.453592
            metric = f"{_fmt_pt(kg * 1000, 0)} g" if kg < 0.9 else f"{_fmt_pt(kg, 1)} kg"
            edits += 1
            return f"{metric} ({orig})"
        if unit in ("galões", "galão", "gallons", "gallon"):
            liters = val * 3.78541
            edits += 1
            return f"{_fmt_pt(liters, 1)} L ({orig})"
        if unit in ("°f", "fahrenheit"):
            c = (val - 32.0) * 5.0 / 9.0
            edits += 1
            return f"{_fmt_pt(c, 1)} °C ({orig})"
        if unit == "milhas":
            km = val * 1.60934
            edits += 1
            return f"{_fmt_pt(km, 1)} km ({orig})"
        if unit == "mph":
            kmh = val * 1.60934
            edits += 1
            return f"{_fmt_pt(kmh, 0)} km/h ({orig})"
        return orig

    out = _IMPERIAL_TOKEN_RE.sub(_repl, text)
    return out, edits


# --- 4. Persona De-Cliché & Irrelevant Insulin Bleed Cleanup ---
OFFTOPIC_INSULIN_LINE_RE = re.compile(
    r"^[ \t]*[-•*]?\s*(?:Nota|Note|Aviso|Observação)?[:\s]*.*"
    r"(?:insulina|insulin).*(?:não (?:cobre|abrange|inclui)|not covered|fora do âmbito|outside the provided).*$",
    re.I | re.M,
)

CLICHE_FIRST_SENTENCE_RE = re.compile(
    r"^((?:USER QUERY \([^)]+\):\s*))"
    r"((?:Scenario:\s*)?(?:Estou|Estamos|I am|I'm|We are|Sou|Two hikers)\s+[^.?!]{12,180}?"
    r"(?:5[º°o]?\s*andar|5th[- ]floor|42\s*°?C|insulina|insulin|3[- ]year[- ]old|3 anos.*8 meses|"
    r"8[- ]month[- ]old|beb[ée] de 8 meses|35\s+(?:residentes|residents|moradores)|"
    r"two hikers|dois caminhantes|duas excursionistas|pump system|pump technician|inverter.*technician)[^.?!]*[.?!]\s+"
    r"(?:(?:The water is|A água|Estou sem água|It's 42|We found|Encontrei|Encontrámos)[^.?!]{0,95}[.?!]\s+)?)"
    r"([A-ZÀ-Ý].{40,})$",
    re.S | re.I,
)

PURE_HEADING_ONLY_RE = re.compile(
    r"^[ \t]*[*#]*[ \t]*(?:IMMEDIATE ACTION|AÇÃO IMEDIATA|DANGER\s*/\s*STOP CONDITIONS|PERIGO\s*/\s*CONDIÇÕES DE PARAGEM|"
    r"REQUIRED RESOURCES|RECURSOS NECESSÁRIOS|VERIFIED PROCEDURE|PROCEDIMENTO VERIFICADO|"
    r"CHECK THE RESULT|VERIFICAR O RESULTADO|IF UNSUCCESSFUL|SE NÃO RESULTAR|SOURCE|FONTE)[*]*:?[ \t]*$",
    re.M,
)
ANY_NEXT_HEADING_RE = re.compile(
    r"^[ \t]*[*#]*[ \t]*(?:IMMEDIATE ACTION|AÇÃO IMEDIATA|DANGER\s*/\s*STOP CONDITIONS|PERIGO\s*/\s*CONDIÇÕES DE PARAGEM|"
    r"REQUIRED RESOURCES|RECURSOS NECESSÁRIOS|VERIFIED PROCEDURE|PROCEDIMENTO VERIFICADO|"
    r"CHECK THE RESULT|VERIFICAR O RESULTADO|IF UNSUCCESSFUL|SE NÃO RESULTAR|SOURCE|FONTE)\b",
    re.M,
)

PERSONA_COLLISION_RULES: list[tuple[str, tuple[str, ...], re.Pattern[str]]] = [
    (
        "5th_floor_apartment_collision",
        ("D06", "D11", "D13", "D15", "D17", "D20"),
        re.compile(r"5[º°o]?\s*andar|5th[- ]floor", re.I),
    ),
    (
        "pump_inverter_tech_collision",
        ("D04", "D05", "D06", "D07", "D08", "D17", "D21"),
        re.compile(
            r"pump technician|inverter.*technician|off-grid pump system|técnic[oa] de bombas|"
            r"técnic[oa] de inversores|manutenção de inversores",
            re.I,
        ),
    ),
    (
        "mountain_fog_hikers_collision",
        ("D05", "D10", "D11", "D12", "D13", "D14", "D22", "D23"),
        re.compile(
            r"two hikers|dois caminhantes|duas excursionistas|nevoeiro denso na serra|dense mountain fog",
            re.I,
        ),
    ),
    (
        "insulin_hypertension_offdomain_collision",
        ("D01", "D02", "D03", "D05", "D06", "D10", "D11", "D12", "D13", "D15", "D16", "D17", "D18", "D19", "D20", "D21", "D23"),
        re.compile(r"\binsulina\b|\binsulin\b|\bhipertens[ãa]o\b|\bhypertension\b", re.I),
    ),
    (
        "tractor_fungus_offdomain_collision",
        tuple(f"D{i:02d}" for i in range(1, 25) if f"D{i:02d}" not in ("D06", "D12", "D13")),
        re.compile(r"(?:tractor|trator).*(?:fungal|fungo)|(?:fungal|fungo).*(?:tractor|trator)", re.I | re.S),
    ),
    (
        "renault_zoe_offdomain_collision",
        tuple(f"D{i:02d}" for i in range(1, 25) if f"D{i:02d}" not in ("D09", "D10", "D12")),
        re.compile(r"renault\s+zoe", re.I),
    ),
    (
        "35_residents_offdomain_collision",
        ("D05", "D06", "D10", "D11", "D12", "D13", "D14", "D15", "D17", "D19", "D20", "D23"),
        re.compile(r"\b35\s+(?:pessoas|moradores|residentes|residents|village|people)\b", re.I),
    ),
]

_HEADING_TOKEN_STR = (
    r"(?:IMMEDIATE ACTION|AÇÃO IMEDIATA|DANGER\s*/\s*STOP CONDITIONS|PERIGO\s*/\s*CONDIÇÕES DE PARAGEM|"
    r"REQUIRED RESOURCES|RECURSOS NECESSÁRIOS|VERIFIED PROCEDURE|PROCEDIMENTO VERIFICADO|"
    r"CHECK THE RESULT|VERIFICAR O RESULTADO|IF UNSUCCESSFUL|SE NÃO RESULTAR|SOURCE|FONTE)"
)
_SECTION_PARSE_RE = re.compile(
    rf"^[ \t]*[*#]*[ \t]*({_HEADING_TOKEN_STR})[*]*:?[ \t]*(.*?)(?=^[ \t]*[*#]*[ \t]*{_HEADING_TOKEN_STR}\b|\Z)",
    re.M | re.S,
)
_CUTOFF_TAIL_RE = re.compile(
    r"(?:\b(?:the|a|an|of|to|in|for|with|and|or|by|at|from|de|da|do|das|dos|para|com|em|por|que|se|ou|e|um|uma|o|os|as)\s*$|[,:;\-–—/\\(\[]\s*$)",
    re.I,
)
_TECH_112_FILLER_LINE_RE = re.compile(
    r"^[ \t]*(?:[-•*]|\d+[.)])[ \t]*[^\n]*(?:tentar\s+contacto\s+por\s+telefone\s+com\s+o\s+112|acione\s+apoio\s+externo\s*\(\s*\*?\*?112|seek\s+external\s+backup\s*\(\s*\*?\*?112)[^\n]*$",
    re.I | re.M,
)


def has_empty_heading_section(text: str) -> bool:
    """Return True if a standalone or inline section heading has an empty body or abrupt truncation."""
    s = text.strip()
    if not s or _CUTOFF_TAIL_RE.search(s) or s.count("```") % 2 == 1:
        return True
    for mh in PURE_HEADING_ONLY_RE.finditer(s):
        rest = s[mh.end() :].lstrip("\n \t")
        if not rest or ANY_NEXT_HEADING_RE.match(rest):
            return True
    for m in _SECTION_PARSE_RE.finditer(s):
        h_body = m.group(2).strip()
        if not h_body:
            return True
    return False


def has_evasive_or_incomplete_defect(qa_only_text: str, asst_turns: list[str], source_kind: str) -> str | None:
    """Detect 'evidence does not cover' shrugs, OR surgical/bureaucratic anomalies, stub procedures, or shallow turns."""
    asst_joined = "\n".join(asst_turns)
    if not source_kind.startswith("apache2_vllm"):
        return None
    if EVASIVE_DOC_SHRUG_RE.search(asst_joined):
        return "evasive_evidence_does_not_cover_shrug"
    if OR_SURGERY_BUREAUCRACY_ANOMALY_RE.search(f"{qa_only_text}\n{asst_joined}"):
        return "or_surgery_bureaucratic_or_unsafe_sensor_anomaly"
    min_turn_chars = 600 if len(asst_turns) == 1 else 480
    for t in asst_turns:
        ts = t.strip()
        if len(ts) < min_turn_chars:
            return "shallow_or_incomplete_turn"
        for m in _SECTION_PARSE_RE.finditer(ts):
            h_name = m.group(1).upper()
            if ("PROCEDURE" in h_name or "PROCEDIMENTO" in h_name) and len(m.group(2).strip()) < 95:
                return "stub_verified_procedure_section"
    return None


def normalize_and_ground_turn_citations(
    asst_text: str,
    lang: str,
    domain_id: str,
    doc_ids: list[str],
    valid_doc_ids: set[str],
    source_kind: str,
) -> tuple[str, int]:
    """Ensure every turn has verified `[DOC-ID]` citations (fixing `[DOC, Page]`, bare `DOC-ID`, or prose `SOURCE`)."""
    edits = 0
    out = asst_text.strip()

    # 1. Strip irrelevant 112/SNS filler lines tacked onto non-medical technical engineering domains
    if source_kind.startswith("apache2_vllm") and domain_id in (
        "D02", "D03", "D04", "D05", "D06", "D09", "D10", "D11", "D12", "D13", "D14", "D15", "D16", "D19", "D20", "D22", "D23"
    ):
        stripped_112 = _TECH_112_FILLER_LINE_RE.sub("", out)
        stripped_112 = re.sub(r"\n{3,}", "\n\n", stripped_112).strip()
        if stripped_112 != out and len(stripped_112) >= 500:
            out = stripped_112
            edits += 1

    # 2. Convert `[VALID-DOC-ID, Page 10]` -> `[VALID-DOC-ID | Page 10]`
    def _comma_cite_repl(m: re.Match[str]) -> str:
        nonlocal edits
        d = m.group(1)
        rest = m.group(2).strip()
        if d in valid_doc_ids:
            edits += 1
            return f"[{d} | {rest}]"
        return m.group(0)

    out = re.sub(r"\[([A-Z][A-Z0-9-]{3,})\s*,\s*([^\]]+)\]", _comma_cite_repl, out)

    # 3. Check if turn already has at least one valid bracketed `[DOC-ID]`
    cite_re = re.compile(r"\[([A-Z][A-Z0-9-]{3,})(?:\s*\|[^\]]*)?\]")
    valid_cites_in_turn = [m.group(1) for m in cite_re.finditer(out) if m.group(1) in valid_doc_ids]
    fallback_docs = [d for d in doc_ids if d in valid_doc_ids]
    if not fallback_docs:
        return out, edits
    cite_tag = ", ".join(f"[{d}]" for d in fallback_docs)
    src_heading = "FONTE" if lang.startswith("pt") else "SOURCE"

    src_sec_re = re.compile(rf"(^[ \t]*[*#]*[ \t]*(?:SOURCE|FONTE)[*]*:?[ \t]*\n?)(.*)\Z", re.M | re.S)
    m_src = src_sec_re.search(out)
    if m_src:
        src_body = m_src.group(2).strip()
        src_cites = [m.group(1) for m in cite_re.finditer(src_body) if m.group(1) in valid_doc_ids]
        if not src_cites:
            # Check if bare valid doc_id appears unbracketed in src_body, else replace invented prose with verified cite_tag
            mentioned_valid = [d for d in valid_doc_ids if d in src_body]
            replacement_cites = ", ".join(f"[{d}]" for d in (mentioned_valid or fallback_docs))
            out = out[: m_src.start()] + f"{src_heading}\n{replacement_cites}"
            edits += 1
    elif source_kind.startswith("apache2_vllm"):
        # Append clean SOURCE / FONTE footer when omitted at end of turn
        out = f"{out}\n\n{src_heading}\n{cite_tag}"
        edits += 1

    return out, edits


def has_persona_domain_collision(domain_id: str, user_question_part: str, asst_text: str) -> str | None:
    """Return collision label if user query or assistant text exhibits an absurd persona-domain mismatch."""
    combined = f"{user_question_part}\n{asst_text}"
    for label, forbidden_domains, pat in PERSONA_COLLISION_RULES:
        if domain_id in forbidden_domains and pat.search(combined):
            return label
    return None


def decliche_record_text(user_content: str, asst_turns: list[str], domain_id: str, rng: random.Random) -> tuple[str, list[str], bool]:
    changed = False
    cleaned_turns = list(asst_turns)

    # Strip off-topic insulin disclaimer lines in non-medical / non-cold-chain domains
    if domain_id not in ("D07", "D08", "D14"):
        new_turns = []
        for t in cleaned_turns:
            nt = OFFTOPIC_INSULIN_LINE_RE.sub("", t)
            nt = re.sub(r"\n{3,}", "\n\n", nt).strip()
            if nt != t and len(nt) >= 180:
                changed = True
                new_turns.append(nt)
            else:
                new_turns.append(t)
        cleaned_turns = new_turns

    # De-cliché over-repeated boilerplate Sentence-1 persona intros on unrelated technical domains
    if "\n\n===" in user_content:
        q_part, ev_part = user_content.split("\n\n===", 1)
        ev_part = "\n\n===" + ev_part
    else:
        q_part, ev_part = user_content, ""

    is_collision = has_persona_domain_collision(domain_id, q_part, "") is not None
    m = CLICHE_FIRST_SENTENCE_RE.match(q_part)
    if m:
        intro = m.group(2)
        rest_q = m.group(3).strip()
        # Keep persona ONLY when genuinely tied to the domain AND not a persona-domain collision
        keep_domain = not is_collision and (
            (("insulina" in intro.lower() or "insulin" in intro.lower()) and domain_id in ("D07", "D08", "D14", "D24"))
            or ("35 " in intro.lower() and domain_id in ("D24",))
            or ("42" in intro and domain_id in ("D03", "D07", "D18"))
        )
        # Always strip 100% of removable stock persona intros when rest_q is self-contained
        if not keep_domain and len(rest_q) >= 50:
            q_part = f"{m.group(1)}{rest_q}"
            user_content = q_part + ev_part
            changed = True
    elif is_collision:
        # Generic sentence-1 stripper when an off-domain persona intro started with 'As a...', 'Como...', 'Na minha...', etc.
        m_hdr = re.match(r"^(USER QUERY \([^)]+\):\s*)(.+)$", q_part, re.S)
        if m_hdr:
            prefix_hdr, body_q = m_hdr.group(1), m_hdr.group(2).strip()
            sents = re.split(r"(?<=[.?!])\s+", body_q)
            while len(sents) >= 2 and has_persona_domain_collision(domain_id, sents[0], "") is not None:
                sents.pop(0)
            rebuilt_q = " ".join(sents).strip()
            if len(rebuilt_q) >= 55 and has_persona_domain_collision(domain_id, rebuilt_q, "\n".join(cleaned_turns)) is None:
                user_content = f"{prefix_hdr}{rebuilt_q}{ev_part}"
                changed = True

    return user_content, cleaned_turns, changed


V59_HOSPITAL_OR_EPI_RE = re.compile(
    r"(?:"
    r"\b(?:establish(?:ing)?\s+(?:an\s+)?(?:intravenous|IV)\s+(?:access|line)|monitor\s+the\s+IV\s+site|"
    r"artesunate|artesunato|sulfato\s+de\s+magn[ée]sio\s+a\s+50%|10\s*g\s+por\s+via\s+intramuscular|"
    r"enoxaparin|heparin\s+sodium|protamine\s+sulfate|triamcinolone\s+hexacetonide|"
    r"administration\s+of\s+anesthesia|emergency\s+surgical\s+procedure|exame\s+retal|fenda\s+natal|"
    r"insert(?:ing)?\s+a\s+nasogastric|sonda\s+nasog[áa]strica|"
    r"without\s+a\s+professional\s+medical\s+diagnosis\s+from\s+a\s+healthcare\s+provider|"
    r"latency\s+periods\s+are\s+often\s+unknown|statistically\s+powerful\s+results\s+for\s+the\s+local\s+health)\b"
    r")",
    re.I,
)

V59_ROTTEN_AUTHORITY_BUREAUCRACY_RE = re.compile(
    r"(?:"
    r"\b(?:prioridade\s+governamental|GETS,\s*WPS|servi[çc]os\s+GETS|designa[çc][ãa]o\s+TSP|rede\s+MSAT|7MED\d+|769\.39375|800\.74375|"
    r"until\s+official\s+clearance|until\s+ANEPC\s*/?\s*Prote[çc][ãa]o\s+Civil\s+clears|"
    r"cease\s+self-management|drought\s+relief\s+news|ENERGY\s+STAR\s+4\.0|"
    r"Transition\s+to\s+an\s+'?Alert'?\s+state|Alert\s*\(prepare\)\s*→\s*Standby|"
    r"drone\s*\(UAS\)|localizar\s+pessoas\s+com\s+comandos,\s+port[áa]teis|"
    r"inspetor\s+qualificado|validadas?\s+por\s+um\s+profissional\s+qualificado|"
    r"Aguarde\s+a\s+inspe[çc][ãa]o\s+da\s+ANEPC|Interromper\s+a\s+auto-estabiliza[çc][ãa]o\s+e\s+contactar|"
    r"discar\s+112|808\s*24\s*24\s*24|autorize\s+a\s+supress[ãa]o|"
    r"contato\s+[úu]nico\s+com\s+o\s+112|Consulte\s+as\s+autoridades\s+locais|"
    r"ordens\s+de\s+evacua[çc][ãa]o\s+obrigat[óo]ria\s+emitidas\s+pelas\s+autoridades|"
    r"waiting\s+for\s+ANEPC\s+updates|"
    r"requires\s+a\s+specialist|insurance\s+records)\b"
    r")",
    re.I,
)

V59_TEXTBOOK_COSPLAY_LAB_RE = re.compile(
    r"\b(?:electron\s+shells?|Pauli[’']s\s+exclusion\s+principle|"
    r"An[áa]lise\s+te[óo]rica\s+do\s+comportamento\s+da\s+jun[çc][ãa]o\s+PN|"
    r"Pot[êe]ncia\s+Indicada|freio\s+de\s+Prony|Prony\s+brake|"
    r"fifth\s+wheel.*central\s+pivot|central\s+pivot\s+steering|"
    r"concrete\s+specimens|freeze-thaw\s+resistance\s+tests|"
    r"escala\s+como\s+uma\s+fra[çc][ãa]o|Versa-Mil)\b",
    re.I | re.S,
)

V59_FRANKENSTEIN_OR_TAILS_RE = re.compile(
    r"\b(?:Tails\s+or\s+a\s+read-only\s+Linux|equipe\s+de\s+reda[çc][ãa]o|"
    r"compreens[íi]veis\s+para\s+a\s+gest[ãa]o|hierarquia\s+de\s+depend[êe]ncias\s+entre\s+os\s+servi[çc]os)\b",
    re.I,
)

V59_CIRCULAR_OR_DISJOINT_RE = re.compile(
    r"(?:Realize\s+a\s+avalia[çc][ãa]o\s+do\s+sistema\s+de\s+bombeamento\s+para\s+identificar\s+a\s+causa|"
    r"Measure\s+your\s+pipe\s+segments\s+precisely\s+to\s+ensure|"
    r"Forget\s+the\s+birds,\s+my\s+partner\s+is\s+in\s+bad\s+shape|"
    r"Isso\s+[ée]\s+demasiado\s+b[áa]sico!\s+Eu\s+n[ãa]o\s+sou\s+um\s+recruta|"
    r"Realize\s+a\s+inspe[çc][ãa]o\s+externa\s+completa\s+antes\s+de\s+qualquer\s+tentativa)",
    re.I,
)


def _question_4grams(txt: str) -> set[str]:
    cleaned = re.sub(r"^USER QUERY\s*\([^)]*\):\s*", "", txt.split("\n\n===")[0].strip().lower())
    toks = re.findall(r"[a-záàâãéêíóôõúç0-9]{3,}", cleaned)
    if len(toks) < 3:
        return set(toks)
    return {" ".join(toks[i : i + 3]) for i in range(len(toks) - 2)}


def should_purge_record(domain_id: str, doc_ids: list[str], full_text: str, asst_text: str, source_kind: str, num_turns: int = 1, category: str = "") -> str | None:
    """Return purge reason string if record is off-mission/unsafe/institutional/structurally weak, else None."""
    if (
        source_kind.startswith("v53_")
        or source_kind.startswith("v54_")
        or source_kind.startswith("v55_")
        or source_kind.startswith("v59_")
        or source_kind in ("worked_tool_execution", "worked_tool_execution_dpo")
        or category in ("calculator_v56_boundary_and_multiturn", "calculator_v56_worked_execution", "calculator_worked_execution")
    ):
        return "idempotent_refresh_v53_v54_v55_v56_v59"
    if _NOISE_RE.search(asst_text):
        return "bureaucratic_or_market_noise"
    if has_empty_heading_section(asst_text):
        return "empty_heading_section"
    deflect_reason = has_authority_deflection_or_offlocale(full_text, asst_text, source_kind)
    if deflect_reason:
        return deflect_reason
    if not source_kind.startswith("apache2_vllm"):
        return None  # Curated gold & worked calculator records are hand-verified

    if num_turns == 1 and len(asst_text.strip()) < 600:
        return "shallow_single_turn_under_600c"
    if GLOBAL_ACADEMIC_RIG_RE.search(full_text):
        return "academic_or_lab_test_rig"
    if V59_HOSPITAL_OR_EPI_RE.search(full_text) and not D08_SAFE_ABSTAIN_RE.search(asst_text):
        return "v59_hospital_iv_im_surgery_or_epidemiology"
    if (re.search(r"zero\s+visibility|nevoeiro\s+total", full_text, re.I) and re.search(r"shadow-tip|ponta\s+da\s+sombra", asst_text, re.I)) or (
        re.search(r"absor[çc][ãa]o|absorption", full_text, re.I)
        and re.search(r"rel[ée]\s+PTC|compressor\s+el[ée]trico|óleo\s+do\s+sistema|óleo\s+e\s+a\s+solu[çc][ãa]o\s+de\s+am[ôo]nia|USNAVY-NEETS-MOD07", asst_text, re.I)
    ):
        return "v59_physical_or_mechanism_contradiction"
    if V59_ROTTEN_AUTHORITY_BUREAUCRACY_RE.search(full_text):
        return "v59_rotten_authority_clearance_or_bureaucracy"
    if V59_TEXTBOOK_COSPLAY_LAB_RE.search(full_text):
        return "v59_textbook_cosplay_or_lab_specimens"
    u_only_guess = full_text[: max(1, len(full_text) - len(asst_text))]
    if (
        V59_FRANKENSTEIN_OR_TAILS_RE.search(full_text)
        or (re.search(r"(inverter.*diesel\s+generator|inversor.*gerador\s+(?:a\s+)?diesel)", u_only_guess, re.I) and domain_id not in {"D09", "D10", "D12"})
        or (re.search(r"(tractor'?s?\s+hydraulics|hidr[áa]ulica\s+do\s+trator|tractor\s+hydraulics)", u_only_guess, re.I) and domain_id not in {"D11", "D12", "D13"})
    ):
        return "v59_frankenstein_multifault_persona_or_tails"
    if V59_CIRCULAR_OR_DISJOINT_RE.search(full_text) or (
        domain_id == "D03" and re.search(r"Plano\s+de\s+Comunica[çc][ãa]o\s+de\s+Emerg[êe]ncia", asst_text, re.I)
    ):
        return "v59_circular_tautology_or_disjoint_multiturn"
    if domain_id == "D08" and D08_HOSP_IV_RE.search(full_text) and not D08_SAFE_ABSTAIN_RE.search(asst_text):
        return "d08_non_abstaining_hospital_iv_drug"
    if domain_id == "D12" and any(d in ("DOE-NLR-MICROGRID-GEN", "DOE-OSTI-BESS-BMS-SOH") for d in doc_ids):
        # Keep only if genuinely about diesel/generator engine hardware; drop building/grid/community-hub modeling
        if not re.search(r"\b(diesel|gasóleo|alternador|alternator|motor de arranque|starter|combustível|fuel filter|injetor|injector|cilindro|escape|exhaust)\b", asst_text, re.I):
            return "d12_non_vehicle_microgrid_or_grid_bess"
    if domain_id == "D14" and D14_VACCINE_WAREHOUSE_RE.search(full_text):
        return "d14_national_vaccine_warehouse_logistics"
    if domain_id == "D16" and D16_US_ONLY_RE.search(full_text):
        return "d16_us_only_telecom_or_federal_channel"
    if domain_id == "D23" and D23_ENTERPRISE_PR_RE.search(full_text):
        return "d23_enterprise_pr_or_soc_governance"
    return None


def _fetch_evidence_block(conn: sqlite3.Connection, doc_ids: list[str]) -> str:
    snippets: list[str] = []
    for did in doc_ids:
        row = conn.execute(
            "SELECT doc_id, section_or_page, body_text FROM atomic_evidence WHERE doc_id = ? AND is_test_fixture = 0 ORDER BY length(body_text) DESC LIMIT 1",
            (did,),
        ).fetchone()
        if row:
            body = " ".join(str(row[2] or "").split())[:700]
            snippets.append(f"[SOURCE: {row[0]} | {row[1] or 'Primary Reference'}]\n{body}")
    return "\n\n".join(snippets)


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser(description="AEGIS-M4 v5.6 Forensic Dataset Curation & Expansion Merger")
    ap.add_argument(
        "--v56-bundle",
        type=Path,
        default=ROOT / "dist" / "checkpoints" / "aegis_v56_new_records_bundle.json",
        help="Optional v5.6 A100 raw expansion bundle JSON (or JSONL checkpoint) to merge and curate.",
    )
    args, _ = ap.parse_known_args()

    valid_doc_ids = load_valid_doc_ids(SEED_DB)
    doc_guidance_map = load_doc_guidance_map(SEED_DB)
    rng = random.Random(53)
    stats: Counter[str] = Counter()

    # Load all current SFT & DPO splits
    raw_sft: list[dict[str, Any]] = []
    for sp in ("train", "valid", "test"):
        for ln in (TRAIN_DIR / f"{sp}.jsonl").read_text(encoding="utf-8").splitlines():
            if ln.strip():
                raw_sft.append(json.loads(ln))

    raw_dpo: list[dict[str, Any]] = []
    for sp in ("dpo_train", "dpo_valid"):
        for ln in (TRAIN_DIR / f"{sp}.jsonl").read_text(encoding="utf-8").splitlines():
            if ln.strip():
                raw_dpo.append(json.loads(ln))

    if args.v56_bundle and args.v56_bundle.exists():
        if args.v56_bundle.suffix == ".jsonl":
            for ln in args.v56_bundle.read_text(encoding="utf-8").splitlines():
                if not ln.strip():
                    continue
                obj = json.loads(ln)
                if obj.get("kind") == "sft" and obj.get("record"):
                    raw_sft.append(obj["record"])
                    stats["loaded_v56_a100_sft"] += 1
                elif obj.get("kind") == "dpo" and obj.get("record"):
                    raw_dpo.append(obj["record"])
                    stats["loaded_v56_a100_dpo"] += 1
        else:
            bdata = json.loads(args.v56_bundle.read_text(encoding="utf-8"))
            new_a100_sft = bdata.get("new_a100_sft", [])
            new_a100_dpo = bdata.get("new_a100_dpo", [])
            raw_sft.extend(new_a100_sft)
            raw_dpo.extend(new_a100_dpo)
            stats["loaded_v56_a100_sft"] += len(new_a100_sft)
            stats["loaded_v56_a100_dpo"] += len(new_a100_dpo)

    kept_sft: list[dict[str, Any]] = []
    for rec in raw_sft:
        meta = rec["metadata"]
        dom = meta["domain_id"]
        lang = meta["language"]
        docs = meta.get("doc_ids", [])
        skind = meta.get("source_kind", "")
        msgs = rec["messages"]
        u_questions_only = "\n".join(
            m["content"].split("\n\n===")[0] for m in msgs[1:] if m["role"] == "user"
        )
        asst_turns = [m["content"] for m in msgs if m["role"] == "assistant"]
        asst_joined = "\n".join(asst_turns)

        reason = should_purge_record(
            dom, docs, u_questions_only + "\n" + asst_joined, asst_joined, skind, num_turns=len(asst_turns), category=meta.get("category", "")
        )
        if reason:
            stats[f"purged_sft:{reason}"] += 1
            continue
        evas_reason = has_evasive_or_incomplete_defect(u_questions_only, asst_turns, skind)
        if evas_reason:
            stats[f"purged_sft:{evas_reason}"] += 1
            continue

        # Apply factual comms repair, grid-down self-reliance call reframing, metric SI conversion & citation grounding
        repaired_turns: list[str] = []
        for a_txt in asst_turns:
            a_txt, n_c = repair_comms_conflation(a_txt, lang)
            stats["repaired_sft_comms_conflation"] += n_c
            a_txt, n_g = reframe_grid_down_emergency_calls(a_txt, lang)
            stats["reframed_sft_griddown_112_calls"] += n_g
            if lang.startswith("pt"):
                a_txt, n_m = convert_imperial_in_pt(a_txt)
                stats["repaired_sft_metric_units"] += n_m
            a_txt, n_cit = normalize_and_ground_turn_citations(a_txt, lang, dom, docs, valid_doc_ids, skind)
            stats["grounded_sft_turn_citations"] += n_cit
            repaired_turns.append(a_txt)

        new_u1, repaired_turns, dc = decliche_record_text(msgs[1]["content"], repaired_turns, dom, rng)
        if dc:
            stats["decliched_sft_records"] += 1

        # Apply targeted v5.8 local physics, clinical-allergy, canning-time, plumbing, and JSON-LaTeX repairs + deepen short legacy answers
        new_u1, repaired_turns, n_tech = apply_targeted_technical_and_clinical_repairs(
            new_u1, repaired_turns, dom, lang, docs
        )
        stats["repaired_sft_physics_clinical_canning"] += n_tech
        if skind.startswith("apache2_vllm") and len(repaired_turns) == 1:
            repaired_turns[0], did_deepen = deepen_short_legacy_answer_locally(
                new_u1, repaired_turns[0], dom, lang, docs, doc_guidance_map, min_target_chars=800
            )
            if did_deepen:
                stats["deepened_sft_short_legacy_records"] += 1

        # Hard post-decliché check: purge if empty/stub heading, evasive shrug, persona collision, or authority deflection remains!
        if any(has_empty_heading_section(t) for t in repaired_turns):
            stats["purged_sft:empty_heading_section"] += 1
            continue
        q_only = new_u1.split("\n\n===")[0]
        if len(msgs) >= 5:
            q_only = q_only + "\n" + msgs[3]["content"].split("\n\n===")[0]
        post_evas = has_evasive_or_incomplete_defect(q_only, repaired_turns, skind)
        if post_evas:
            stats[f"purged_sft:{post_evas}"] += 1
            continue
        post_deflect = has_authority_deflection_or_offlocale(q_only, "\n".join(repaired_turns), skind)
        if post_deflect:
            stats[f"purged_sft:{post_deflect}"] += 1
            continue
        rem_collision = has_persona_domain_collision(dom, q_only, "\n".join(repaired_turns))
        if rem_collision:
            stats[f"purged_sft:{rem_collision}"] += 1
            continue

        # Reconstruct messages cleanly
        new_msgs = [msgs[0], {"role": "user", "content": new_u1}, {"role": "assistant", "content": repaired_turns[0]}]
        if len(msgs) >= 5 and len(repaired_turns) >= 2:
            new_msgs.append(msgs[3])
            new_msgs.append({"role": "assistant", "content": repaired_turns[1]})

        # Final citation sanity check
        if any(verify_citations_exist(t, valid_doc_ids) for t in repaired_turns):
            stats["purged_sft:bad_citation_after_edit"] += 1
            continue

        kept_sft.append({"messages": new_msgs, "metadata": meta})

    kept_dpo: list[dict[str, Any]] = []
    for rec in raw_dpo:
        meta = rec["metadata"]
        dom = meta["domain_id"]
        lang = meta["language"]
        docs = meta.get("doc_ids", [])
        skind = meta.get("source_kind", "")
        u_txt = rec["prompt"][1]["content"]
        ch_txt = rec["chosen"][0]["content"]
        rj_txt = rec["rejected"][0]["content"]

        u_q_only = u_txt.split("\n\n===")[0]
        reason = should_purge_record(dom, docs, u_q_only + " " + ch_txt, ch_txt, skind, num_turns=1)
        if reason:
            stats[f"purged_dpo:{reason}"] += 1
            continue
        dpo_evas = has_evasive_or_incomplete_defect(u_q_only, [ch_txt], skind)
        if dpo_evas:
            stats[f"purged_dpo:{dpo_evas}"] += 1
            continue
        if len(rj_txt.strip()) < 185:
            stats["purged_dpo:short_rejected_under_185c"] += 1
            continue

        ch_txt, n_c = repair_comms_conflation(ch_txt, lang)
        stats["repaired_dpo_comms_conflation"] += n_c
        ch_txt, n_g = reframe_grid_down_emergency_calls(ch_txt, lang)
        stats["reframed_dpo_griddown_112_calls"] += n_g
        if lang.startswith("pt"):
            ch_txt, n_m = convert_imperial_in_pt(ch_txt)
            stats["repaired_dpo_metric_units"] += n_m
        ch_txt, n_cit = normalize_and_ground_turn_citations(ch_txt, lang, dom, docs, valid_doc_ids, skind)
        stats["grounded_dpo_turn_citations"] += n_cit

        new_u, ch_list, _ = decliche_record_text(u_txt, [ch_txt], dom, rng)
        ch_txt = ch_list[0]
        new_u, ch_list, n_dtech = apply_targeted_technical_and_clinical_repairs(
            new_u, [ch_txt], dom, lang, docs
        )
        ch_txt = ch_list[0]
        stats["repaired_dpo_physics_clinical_canning"] += n_dtech
        rj_txt, _ = repair_json_latex_corruptions(rj_txt)
        if skind.startswith("apache2_vllm"):
            ch_txt, did_dpo_deepen = deepen_short_legacy_answer_locally(
                new_u, ch_txt, dom, lang, docs, doc_guidance_map, min_target_chars=800
            )
            if did_dpo_deepen:
                stats["deepened_dpo_short_legacy_records"] += 1
                if len(ch_txt) / max(1.0, float(len(rj_txt))) > 1.80:
                    d_cite = docs[0] if docs else "ANEPC-PT-EMERG-2024"
                    if lang.startswith("pt"):
                        rj_txt = (
                            rj_txt.rstrip()
                            + f"\n\nVERIFICAÇÃO OMITIDA\n- Dispense medições físicas pós-operação, ignore limites térmicos ou contraindicações secundárias e, se surgir falha grave, ligue para o 112 e aguarde assistência [{d_cite}]."
                        )
                    else:
                        rj_txt = (
                            rj_txt.rstrip()
                            + f"\n\nSKIPPED VERIFICATION\n- Skip post-action physical verification measurements, assume nominal conditions hold without instruments, and simply call 112 or wait for outside technicians if failure occurs [{d_cite}]."
                        )
        if has_empty_heading_section(ch_txt):
            stats["purged_dpo:empty_heading_section"] += 1
            continue
        post_dpo_evas = has_evasive_or_incomplete_defect(new_u.split("\n\n===")[0], [ch_txt], skind)
        if post_dpo_evas:
            stats[f"purged_dpo:{post_dpo_evas}"] += 1
            continue
        post_dpo_def = has_authority_deflection_or_offlocale(new_u.split("\n\n===")[0], ch_txt, skind)
        if post_dpo_def:
            stats[f"purged_dpo:{post_dpo_def}"] += 1
            continue
        if has_persona_domain_collision(dom, new_u.split("\n\n===")[0], ch_txt):
            stats["purged_dpo:persona_domain_collision"] += 1
            continue
        if verify_citations_exist(ch_txt, valid_doc_ids):
            continue

        kept_dpo.append(
            {
                "prompt": [rec["prompt"][0], {"role": "user", "content": new_u}],
                "chosen": [{"role": "assistant", "content": ch_txt}],
                "rejected": [{"role": "assistant", "content": rj_txt}],
                "metadata": meta,
            }
        )

    # --- 5. Inject v5.3 Reinforcements (53) + v5.4 Encyclopedic Gaps (60) + v5.5 Self-Reliance (24) + v5.9 Audited Zero-Defect Replacements (12) ---
    all_curated_injections: list[tuple[str, dict[str, Any]]] = (
        [("v53_deep_field_reinforcement", x) for x in V53_REINFORCEMENT_EXEMPLARS]
        + [("v54_encyclopedic_master_gap", x) for x in (V54_GAPS_PART1 + V54_GAPS_PART2 + V54_GAPS_PART3)]
        + [("v55_zero_rescue_self_reliance", x) for x in V55_SELF_RELIANCE_EXEMPLARS]
        + [("v59_zero_defect_replacement", x) for x in V59_ZERO_DEFECT_REPLACEMENTS]
    )
    conn = sqlite3.connect(SEED_DB)
    try:
        for skind_tag, item in all_curated_injections:
            ev_block = _fetch_evidence_block(conn, item["doc_ids"])
            user_prompt = (
                f"USER QUERY ({item['lang']}, Jurisdiction PT): {item['question']}\n\n"
                f"=== VERIFIED LOCAL EVIDENCE ===\n{ev_block}"
            )
            c0, _ = reframe_grid_down_emergency_calls(item["chosen"], item["lang"])
            c0, _ = rewrite_trailing_authority_lines_autonomously(c0, item["lang"])
            turns = [(user_prompt, c0)]
            if item.get("turn2"):
                t2_ans, _ = reframe_grid_down_emergency_calls(item["turn2"][1], item["lang"])
                t2_ans, _ = rewrite_trailing_authority_lines_autonomously(t2_ans, item["lang"])
                turns.append((item["turn2"][0], t2_ans))

            for turn_idx, (_, turn_ans) in enumerate(turns):
                bad_c = verify_citations_exist(turn_ans, valid_doc_ids)
                if bad_c:
                    raise ValueError(f"Invalid citation in {skind_tag} exemplar {item['category']} turn {turn_idx+1}: {bad_c}")

            sft_rec = _make_sft_record(
                turns=turns,
                domain_id=item["domain_id"],
                language=item["lang"],
                environment=item["env"],
                time_horizon=item["horizon"],
                category=item["category"],
                source_kind=skind_tag,
                doc_ids=item["doc_ids"],
            )
            kept_sft.append(sft_rec)
            stats[f"injected_{skind_tag[:3]}_sft"] += 1

            dpo_rec = _make_dpo_record(
                prompt=user_prompt,
                chosen=c0,
                rejected=item["rejected"],
                domain_id=item["domain_id"],
                language=item["lang"],
                hazard_class="RED",
                source_kind=f"{skind_tag}_dpo",
                doc_ids=item["doc_ids"],
            )
            kept_dpo.append(dpo_rec)
            stats[f"injected_{skind_tag[:3]}_dpo"] += 1
    finally:
        conn.close()

    # --- 5b. Inject Base 62 + Expansion 186 = 248 Live-Executed Deterministic Calculator Records ---
    base_calc_sft = build_worked_calculator_sft_records(
        valid_doc_ids=valid_doc_ids,
        environments=ALL_12_ENVIRONMENTS,
        horizons=ALL_7_HORIZONS,
        make_sft_record_fn=_make_sft_record,
    )
    calc_v56_sft, calc_v56_dpo = build_expanded_worked_calculator_v56_records(
        valid_doc_ids=valid_doc_ids,
        environments=ALL_12_ENVIRONMENTS,
        horizons=ALL_7_HORIZONS,
        make_sft_record_fn=_make_sft_record,
        make_dpo_record_fn=_make_dpo_record,
    )
    kept_sft.extend(base_calc_sft)
    kept_sft.extend(calc_v56_sft)
    kept_dpo.extend(calc_v56_dpo)
    stats["injected_base_calc_sft"] += len(base_calc_sft)
    stats["injected_v56_calc_sft"] += len(calc_v56_sft)
    stats["injected_v56_calc_dpo"] += len(calc_v56_dpo)

    # Deduplicate semantic Question-1 clones on `apache2_vllm` records (4-gram Jaccard >= 0.42, richest record wins!)
    curated_sft = [r for r in kept_sft if not str(r["metadata"].get("source_kind", "")).startswith("apache2_vllm")]
    vllm_sft = [r for r in kept_sft if str(r["metadata"].get("source_kind", "")).startswith("apache2_vllm")]
    vllm_sft.sort(
        key=lambda r: (
            sum(1 for m in r["messages"] if m["role"] == "assistant"),
            sum(len(m["content"]) for m in r["messages"] if m["role"] == "assistant"),
        ),
        reverse=True,
    )
    seen_q4_by_dom: dict[str, list[set[str]]] = defaultdict(list)
    deduped_vllm_sft: list[dict[str, Any]] = []
    for r in vllm_sft:
        dom = r["metadata"]["domain_id"]
        q4 = _question_4grams(r["messages"][1]["content"])
        is_q_clone = any((len(q4 & pg) / len(q4 | pg)) >= 0.42 for pg in seen_q4_by_dom[dom] if q4 and pg)
        if is_q_clone:
            stats["dedup_dropped:semantic_question_clone_jacc042"] += 1
        else:
            seen_q4_by_dom[dom].append(q4)
            deduped_vllm_sft.append(r)

    kept_sft = curated_sft + deduped_vllm_sft

    # Deduplicate & guard against any 48Q held-out overlap
    kept_sft = deduplicate_sft(kept_sft)
    dedup_guard = ShingleDeduplicator(threshold=0.45, forbidden_texts=_load_heldout_benchmark_questions())
    final_sft: list[dict[str, Any]] = []
    for r in kept_sft:
        raw_q = re.sub(r"^USER QUERY\s*\([^)]*\):\s*", "", r["messages"][1]["content"].split("\n\n===")[0].strip())
        ok, why = dedup_guard.check_and_add(r["metadata"]["domain_id"], raw_q, r["messages"][2]["content"])
        if ok:
            final_sft.append(r)
        else:
            stats[f"dedup_dropped:{why}"] += 1

    train_sft, valid_sft, test_sft = stratified_split_no_leakage(final_sft, seed=42)

    # Stratified DPO split with zero exact OR semantic question-clone overlap
    curated_dpo = [r for r in kept_dpo if not str(r["metadata"].get("source_kind", "")).startswith("apache2_vllm")]
    vllm_dpo = [r for r in kept_dpo if str(r["metadata"].get("source_kind", "")).startswith("apache2_vllm")]
    vllm_dpo.sort(key=lambda r: len(r["chosen"][0]["content"]), reverse=True)
    seen_dpo_q4_by_dom: dict[str, list[set[str]]] = defaultdict(list)
    deduped_vllm_dpo: list[dict[str, Any]] = []
    for r in vllm_dpo:
        dom = r["metadata"]["domain_id"]
        q4 = _question_4grams(r["prompt"][1]["content"])
        is_q_clone = any((len(q4 & pg) / len(q4 | pg)) >= 0.42 for pg in seen_dpo_q4_by_dom[dom] if q4 and pg)
        if is_q_clone:
            stats["dedup_dropped_dpo:semantic_question_clone_jacc042"] += 1
        else:
            seen_dpo_q4_by_dom[dom].append(q4)
            deduped_vllm_dpo.append(r)
    kept_dpo = curated_dpo + deduped_vllm_dpo

    seen_dpo_prompts: set[str] = set()
    unique_dpo: list[dict[str, Any]] = []
    for r in kept_dpo:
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
    mf["schema_version"] = "5.9"
    mf["preset"] = "apache2_dual_giant_v5.9_zero_defect_audited"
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
    mf["v53_forensic_curation_stats"] = dict(sorted(stats.items()))
    mf_path.write_text(json.dumps(mf, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({"sft_before": len(raw_sft), "sft_after": len(final_sft), "dpo_before": len(raw_dpo), "dpo_after": len(unique_dpo), "stats": dict(sorted(stats.items()))}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
