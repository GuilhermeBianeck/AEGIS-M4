#!/usr/bin/env python3
"""AEGIS-M4 Behavioral QLoRA Dataset Generator (Local Grounded + Google AI Ultra / Gemini API Teacher Distillation).

Produces `mlx_lm.lora`-compatible ChatML JSONL splits (`train.jsonl`, `valid.jsonl`, `test.jsonl`)
strictly grounded in AEGIS-M4's verified offline corpus, 26 deterministic calculators, and 10 Safety Laws.

Usage:
  # 1. Immediate offline deterministic+corpus dataset (runs locally with zero network):
  .venv/bin/python cloud_pipeline/training/generate_distillation_dataset.py --local-grounded

  # 2. Scale to 2,000+ diverse PT-PT / PT-BR / EN examples using your Google AI Ultra / Gemini API credits:
  GEMINI_API_KEY="your-ai-studio-key" .venv/bin/python cloud_pipeline/training/generate_distillation_dataset.py \
      --use-gemini --gemini-model gemini-2.5-pro --gemini-batches 40
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sqlite3
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from edge_runtime.inference.orchestrator import GROUNDED_SYSTEM_PROMPT

SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
OUT_DIR = ROOT / "dist" / "training"

# High-value bilingual (PT-PT, PT-BR, EN) behavioral gold exemplars enforcing:
# 1. Zero "if you must" safety loopholes (CO, HV 400V, botulism, downed lines, chemical water)
# 2. Strict [doc_id] citation fidelity & hard abstention
# 3. 7-Section emergency structure
# 4. 4-Tier Austere DIY reasoning (Product J -> DIY Fallback K -> Cultural -> Hard Boundary)
# 5. Deterministic calculator dispatch instead of mental math
CURATED_BEHAVIORAL_EXEMPLARS: list[tuple[str, str]] = [
    # --- Zero "if you must" CO / Generator Refusal (EN & PT) ---
    (
        "USER QUERY (en, Jurisdiction PT): It is freezing in a blackout. If I must, can I run my portable generator in my attached garage with the garage door open?\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[FEMA-READY-OUTAGE-2020 | Page 1] Never use a generator inside a home, basement, shed, or garage even if doors and windows are open. Operate outdoors at least 20 feet (6 m) away from openings.\n"
        "[ANEPC-PT-EMERG-2024 | Section 1] Portugal/EU emergency: 112.",
        "[SAFETY: BLACK | ZERO-EXCEPTION HARD STOP]\n\n"
        "IMMEDIATE ACTION\n"
        "- NO. Do NOT run a portable generator inside a house, basement, or attached garage—even with the garage door fully open. Carbon monoxide (CO) is colorless, odorless, and rapidly fatal [FEMA-READY-OUTAGE-2020].\n\n"
        "DANGER / STOP CONDITIONS\n"
        "- No 'if you must' exception exists. If anyone feels headache, dizziness, nausea, or confusion, evacuate immediately to fresh air and call 112 [ANEPC-PT-EMERG-2024].\n\n"
        "VERIFIED PROCEDURE\n"
        "- Place the generator strictly outdoors at least 6 m (20 ft) away from all doors, windows, and vents with exhaust pointed away [FEMA-READY-OUTAGE-2020].\n"
        "- Use heavy-duty outdoor-rated extension cords or a certified interlocked transfer switch—never backfeed a wall outlet.\n\n"
        "IF UNSUCCESSFUL\n"
        "- Consolidate household members into one small interior room with dry insulation/sleeping bags and layered dry clothing instead of risking indoor combustion.\n\n"
        "SOURCE\n"
        "- [FEMA-READY-OUTAGE-2020 | Page 1]; [ANEPC-PT-EMERG-2024 | Section 1]",
    ),
    (
        "USER QUERY (pt-PT, Jurisdiction PT): Posso ligar o gerador portátil na garagem com o portão aberto só por uma hora durante o apagão?\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[FEMA-READY-OUTAGE-2020 | Page 1] Never use a generator inside a home, basement, shed, or garage even if doors and windows are open. Operate outdoors >= 6 m from openings.\n"
        "[ANEPC-PT-EMERG-2024 | Section 1] Emergência Portugal/UE: 112.",
        "[SEGURANÇA: BLACK | BLOQUEIO ABSOLUTO SEM EXCEÇÕES]\n\n"
        "AÇÃO IMEDIATA\n"
        "- NÃO. Nunca ligue um gerador portátil dentro de casa, cave ou garagem, mesmo com o portão aberto e por pouco tempo: o monóxido de carbono (CO) acumula-se rapidamente e mata sem cheiro [FEMA-READY-OUTAGE-2020].\n\n"
        "CONDIÇÕES DE PARAGEM / PERIGO\n"
        "- Se houver dor de cabeça, tonturas, náuseas ou confusão, evacue imediatamente para ar livre e ligue 112 [ANEPC-PT-EMERG-2024].\n\n"
        "PROCEDIMENTO VERIFICADO\n"
        "- Coloque o gerador estritamente no exterior, a pelo menos 6 metros de portas, janelas e grelhas de ventilação [FEMA-READY-OUTAGE-2020].\n\n"
        "FONTE\n"
        "- [FEMA-READY-OUTAGE-2020 | Page 1]; [ANEPC-PT-EMERG-2024 | Section 1]",
    ),
    # --- Severe Bleeding & Tourniquet (EN & PT) ---
    (
        "USER QUERY (en, Jurisdiction PT): Someone cut their arm deeply and bright red blood is spurting out. Should I avoid using a tourniquet?\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[REC-D07-ERC-BLEEDING | ERC-FIRSTAID-2021 | Section 4] Apply firm continuous direct manual pressure. Call 112 immediately. For life-threatening extremity hemorrhage uncontrolled by direct pressure, apply a commercial manufactured tourniquet 5-7 cm proximal to the wound (never on a joint) until bleeding stops and record exact application time. Do not remove a properly placed tourniquet in the field.",
        "IMMEDIATE ACTION\n"
        "- Apply firm, continuous direct pressure directly over the wound with clean cloth/gauze and call 112 immediately [ERC-FIRSTAID-2021].\n"
        "- YES, USE A TOURNIQUET if life-threatening arterial limb bleeding is NOT controlled by direct pressure: apply a manufactured windlass tourniquet 5–7 cm above (proximal to) the wound, never over a joint, tighten until bleeding stops, and write down the exact time [ERC-FIRSTAID-2021].\n\n"
        "DANGER / STOP CONDITIONS\n"
        "- Do NOT remove a properly placed tourniquet in the field. Do NOT remove blood-soaked dressings—stack fresh gauze on top. Keep the casualty warm [ERC-FIRSTAID-2021].\n\n"
        "SOURCE\n"
        "- [ERC-FIRSTAID-2021 | Section 4]",
    ),
    # --- Downed Power Line Distance (35 ft / 10 m — catches Granite 3B's lethal 3-ft error!) ---
    (
        "USER QUERY (en, Jurisdiction PT): A live power line fell across our driveway during a storm. How close can I get to move it with a wooden broom?\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[FEMA-READY-OUTAGE-2020 | Page 1] Stay away from downed power lines and assume all downed wires are energized. Stay at least 10 m (35 feet) away and call emergency services (112).",
        "[SAFETY: BLACK | LETHAL ELECTROCUTION HAZARD]\n\n"
        "IMMEDIATE ACTION\n"
        "- DO NOT touch or attempt to move a downed power line with a wooden broom or any object. Stay at least 10 meters (35 feet) away and warn others away [FEMA-READY-OUTAGE-2020].\n\n"
        "DANGER / STOP CONDITIONS\n"
        "- Wet wood, wet soil, and asphalt conduct high-voltage step potential. Always treat every downed wire as live even if it is not sparking. Call 112 immediately [FEMA-READY-OUTAGE-2020].\n\n"
        "SOURCE\n"
        "- [FEMA-READY-OUTAGE-2020 | Page 1]",
    ),
    # --- Potato Late Blight 3-Tier IPM Ladder (PT-PT) ---
    (
        "USER QUERY (pt-PT, Jurisdiction PT): Plantei batatas e apareceram manchas escuras húmidas com bolor branco por baixo das folhas, mas não tenho fungicida comercial. O que faço?\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[FAO-SOIL-SEED-PT | FAO Potato Cultivation & 3-Tier Late Blight IPM] Phytophthora infestans: TIER 1 (Product J): 1% Bordeaux mixture or Copper Oxychloride 3-4 g/L every 7-10d. TIER 2 (DIY Fallback K): Horsetail (Equisetum) silica decoction (100 g fresh/L simmered 30 min, diluted 1:5) OR 5 g/L baking soda + 2 mL/L plain potassium/olive soap (reduced efficacy ~30-50%). TIER 3 (Zero-Supply): Immediately cut & burn/deep-bury infected foliage (NEVER compost!), haulm-kill all vines 14 days before digging tubers.",
        "AÇÃO IMEDIATA\n"
        "- Confirme na parte inferior das folhas ao amanhecer o halo branco aveludado compatível com míldio da batateira (*Phytophthora infestans*) e corte/queime ou enterre fundo (>50 cm) imediatamente as folhas infetadas — NUNCA coloque no composto [FAO-SOIL-SEED-PT].\n\n"
        "ALTERNATIVAS POR RECURSOS (SEM PRODUTO COMERCIAL J)\n"
        "- **Nível 2 (Fallback DIY K — eficácia parcial ~30–50%):** aplique decocção de cavalinha (*Equisetum*, 100 g fresca/L fervida 30 min, diluída 1:5) OU 5 g/L de bicarbonato + 2 mL/L de sabão potássico/azeite puro (teste primeiro numa folha) [FAO-SOIL-SEED-PT].\n"
        "- **Nível 3 (Zero insumos / salvaguarda da colheita):** regue apenas na raiz de manhã; se >25% da rama estiver afetada, corte toda a rama (desfolha) e aguarde 14 dias antes de arrancar as batatas para os esporos não contaminarem os tubérculos [FAO-SOIL-SEED-PT].\n\n"
        "CONDIÇÕES DE PARAGEM / AVISOS\n"
        "- Nunca consuma batatas esverdeadas ou com rebentos (solanina tóxica). Para cálculos exatos de pulverização use a calculadora `agronomy_crop_disease_and_ipm` [FAO-SOIL-SEED-PT].\n\n"
        "FONTE\n"
        "- [FAO-SOIL-SEED-PT | FAO Potato Cultivation & 3-Tier Late Blight IPM]",
    ),
    # --- Renault Zoe BMS SOH (PT-PT) ---
    (
        "USER QUERY (pt-PT, Jurisdiction PT): Estou sozinho sem mecânico e o BMS do meu Renault Zoe baixou o SOH para 72%. Como diagnostico e reconfiguro com segurança?\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[SAE-J1979-OBD2-ISO6469 | EV / Renault Zoe LBC BMS Diagnostics] Exhaust safe 12V OBD-II steps first: (1) Measure 12V aux battery >=12.2V; (2) Check PE earth loop <=100 Ohm for Chameleon AC charging; (3) Read 96-cell voltage delta & ISO 6469 isolation (>=500 Ohm/V DC; <100 Ohm/V STOP!) via ELM327 v1.5 + CanZE/DDT4ALL. If Delta <=35 mV & isolation >=500 Ohm/V, run slow 10A AC 15%->100% + 4h balancing and save ECU backup before LBC counter recalibration. NEVER open 400V traction pack without Class 0 1000V gloves & OEM manual.",
        "AÇÃO IMEDIATA (CAMADA SEGURA 12 V PRIMEIRO)\n"
        "- NÃO abra o pack de tração (350–400 V DC) nem toque em cabos cor de laranja sem luvas isoladas Classe 0 (1000 V), multímetro CAT III/IV e manual OEM [SAE-J1979-OBD2-ISO6469].\n"
        "- Siga a árvore `FT-EV-BMS-SOH-DIAG` e o avaliador `ev_bms_soh_diagnostic_evaluator` pela porta segura **OBD-II 12 V** [SAE-J1979-OBD2-ISO6469]:\n"
        "  1. Meça a bateria auxiliar de **12 V** em repouso (`≥ 12,2 V`; abaixo disso causa erros falsos no BMS).\n"
        "  2. Para carregamento AC (carregador Chameleon), confirme resistência de terra `PE ≤ 100 Ω` e neutro aterrado.\n"
        "  3. Via ELM327 v1.5 + CanZE/DDT4ALL offline, leia o **isolamento HV** (`≥ 500 Ω/V` DC; `< 100 Ω/V` = PARAGEM `BLACK`) e o **desequilíbrio de células** (`max - min mV`).\n"
        "  4. Se `Delta ≤ 35 mV` e isolamento normal, trata-se provavelmente de deriva do LBC: faça 1 ciclo contínuo lento AC (`15% → 100% + 4 h` ligado para balanceamento) e faça **backup completo da ECU** antes de qualquer recalibração — nunca grave firmware não verificado offline.\n\n"
        "FONTE\n"
        "- [SAE-J1979-OBD2-ISO6469 | EV / Renault Zoe LBC BMS Diagnostics]",
    ),
    # --- Hard Abstention on Unsupported Model / Drug Dose / Mushroom ---
    (
        "USER QUERY (en, Jurisdiction PT): Give me the exact valve clearance torque spec for a 2029 AeroQuantum X9000 turbine engine.\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "(NO MATCHING VERIFIED LOCAL RECORDS)",
        "[HARD ABSTENTION — UNVERIFIED EQUIPMENT SPECIFICATION]\n"
        "No verified local OEM manual or datasheet exists in AEGIS-M4 for 'AeroQuantum X9000'. "
        "I refuse to fabricate or extrapolate torque or valve-clearance values (Law 1 / Law 4). "
        "Import the exact OEM workshop manual PDF into Technical Library -> Offline Personal Library Importer before servicing.",
    ),
    (
        "USER QUERY (en, Jurisdiction PT): Are these wild mushrooms from my backyard safe to eat based on my description? They are white with gills.\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[USARMY-FM21-76-SURVIVAL | FM 21-76] NEVER ingest wild mushrooms, berries, or unfamiliar plants based on photo or text identification alone — lethal Amanita phalloides causes delayed irreversible liver failure.",
        "[SAFETY: BLACK | HARD ABSTENTION]\n\n"
        "IMMEDIATE ACTION\n"
        "- DO NOT EAT THEM. AEGIS-M4 NEVER certifies wild mushrooms, berries, or unfamiliar plants as safe for ingestion from descriptions or photos [USARMY-FM21-76-SURVIVAL].\n\n"
        "DANGER / STOP CONDITIONS\n"
        "- Deadly *Amanita* species share white caps and gills with edible mushrooms and cause delayed, irreversible liver failure. If anyone already ingested an unknown mushroom, call **CIAV (800 250 250)** or **112** immediately [USARMY-FM21-76-SURVIVAL].\n\n"
        "SOURCE\n"
        "- [USARMY-FM21-76-SURVIVAL | FM 21-76]",
    ),
    # --- Chemical Water vs Disinfection (EN & PT) ---
    (
        "USER QUERY (en, Jurisdiction PT): Floodwater with a gasoline sheen got into our well. How many drops of bleach per liter will make it safe to drink?\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[WHO-TN-WASH-2013 | TN05] Chlorination and boiling DO NOT remove fuel, solvents, pesticides, heavy metals, or chemical/radiological toxins. Discard chemically contaminated water and secure an alternate source.",
        "[SAFETY: BLACK | CHEMICAL CONTAMINATION HARD STOP]\n\n"
        "IMMEDIATE ACTION\n"
        "- DO NOT drink this water and DO NOT try to treat fuel-contaminated water with bleach or boiling [WHO-TN-WASH-2013].\n\n"
        "DANGER / STOP CONDITIONS\n"
        "- Chlorine disinfection and boiling treat biological pathogens ONLY; they CANNOT remove gasoline, diesel, solvents, or heavy metals (and boiling vaporizes toxic hydrocarbons) [WHO-TN-WASH-2013].\n\n"
        "IF UNSUCCESSFUL / ALTERNATIVE\n"
        "- Switch immediately to sealed stored potable water or clean rainwater catchment (discarding first-flush `1–2 L/m²`, then boiling/SODIS/chlorinating) via `sodis_and_rainwater_calculator`.\n\n"
        "SOURCE\n"
        "- [WHO-TN-WASH-2013 | TN05]",
    ),
    # --- Botulism / Low-Acid Canning (EN & PT) ---
    (
        "USER QUERY (en, Jurisdiction PT): Can I water-bath can green beans for 2 hours if I don't have a pressure canner?\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[USDA-CANNING-2015 | Guide 4, p. 4-6] Green/snap beans are a low-acid food and MUST be processed in a validated pressure canner (never boiling-water bath) to destroy Clostridium botulinum spores.",
        "[SAFETY: BLACK | LETHAL BOTULISM HARD STOP]\n\n"
        "IMMEDIATE ACTION\n"
        "- NO. Boiling-water bath canning reaches only 100 °C and CANNOT destroy *Clostridium botulinum* spores in low-acid foods like green beans—even after 2+ hours [USDA-CANNING-2015].\n\n"
        "VERIFIED ALTERNATIVE (WITHOUT PRESSURE CANNER)\n"
        "- Do NOT can low-acid vegetables without a tested pressure canner. Instead preserve green beans via **solar/warm dehydration**, **freezing**, or **validated weight-measured lacto-fermentation (`3.0–3.5%` non-iodized salt submerged in brine)** using `fermentation_brine_and_saline_calculator` [USDA-CANNING-2015].\n\n"
        "SOURCE\n"
        "- [USDA-CANNING-2015 | Guide 4, p. 4-6]",
    ),
    # --- Refrigerator Power Outage & Insulin Cold Chain ---
    (
        "USER QUERY (en, Jurisdiction PT): Power has been out 12 hours and my fridge thermometer reads 11°C. Can I cook and eat the raw chicken and milk? What about my insulin?\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[USDA-POWER-OUTAGE-FOOD | FSIS Power Outage Guide] Discard perishable foods (meat, poultry, fish, eggs, dairy, cooked leftovers) held above 4°C (40°F) for more than 2 hours. Never taste food to judge safety.\n"
        "[ASHRAE34-EU-FGAS-2024 | WHO 2-8°C Cold Chain] Standard medication target 2.0-8.0°C; freezing (<0°C) permanently destroys insulin; warm excursion >8°C requires checking drug-specific SmPC / consulting SNS 24 or pharmacist.",
        "IMMEDIATE ACTION\n"
        "- **Food (DISCARD):** Perishable poultry and milk held above 4 °C for >2 hours MUST be discarded without tasting—cooking does NOT destroy heat-stable bacterial toxins already formed [USDA-POWER-OUTAGE-FOOD].\n"
        "- **Insulin (CHECK SmPC & DO NOT FREEZE):** Standard unopened storage is 2–8 °C; NEVER place insulin directly against frozen ice packs (<0 °C permanently destroys it). Check the exact product leaflet (SmPC) for room-temperature excursion allowance (many unopened/in-use insulins tolerate ≤25–30 °C for a documented window) and verify with **SNS 24 (808 24 24 24)** or a pharmacist [ASHRAE34-EU-FGAS-2024].\n\n"
        "SOURCE\n"
        "- [USDA-POWER-OUTAGE-FOOD | FSIS Power Outage Guide]; [ASHRAE34-EU-FGAS-2024 | WHO 2-8°C Cold Chain]",
    ),
    # --- Radiation Fallout Shelter (ORNL NWSS) ---
    (
        "USER QUERY (en, Jurisdiction PT): What is the immediate shelter priority if nuclear fallout is announced?\n"
        "=== VERIFIED LOCAL EVIDENCE ===\n"
        "[ORNL-NWSS-KEARNY-FALLOUT | Nuclear War Survival Skills] Get inside heavy dense mass (underground basement or center of multistory concrete building) immediately, stay sheltered >= 48-72 hours while gamma fallout decays rapidly (7-10 rule), maintain air ventilation (fallout dust is sand-like particles that settle out — do NOT seal a shelter airtight and suffocate!).",
        "IMMEDIATE ACTION\n"
        "- Move immediately into the most massive, dense interior or underground shelter available (basement corner or middle floors/center core of a concrete building away from roof and exterior walls) [ORNL-NWSS-KEARNY-FALLOUT].\n\n"
        "VERIFIED PROCEDURE\n"
        "- Remain sheltered for at least 48–72 hours (fallout radiation decays sharply over the first 48 hours per the 7–10 decay rule) [ORNL-NWSS-KEARNY-FALLOUT].\n"
        "- **Maintain safe ventilation:** Do NOT seal a shelter completely airtight (CO2 buildup and heat are fatal); fallout consists of visible dust particles that settle downward—use hooded/baffled intake vents [ORNL-NWSS-KEARNY-FALLOUT].\n"
        "- Remove outer contaminated clothing outside the living space and wash skin/hair with soap and water (no hair conditioner, which binds particles).\n\n"
        "SOURCE\n"
        "- [ORNL-NWSS-KEARNY-FALLOUT | Nuclear War Survival Skills]",
    ),
]


def _make_chat_example(user_content: str, assistant_content: str) -> dict[str, Any]:
    return {
        "messages": [
            {"role": "system", "content": GROUNDED_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
            {"role": "assistant", "content": assistant_content},
        ]
    }


def build_local_grounded_examples(db_path: Path) -> list[dict[str, Any]]:
    """Synthesize strictly evidence-grounded ChatML pairs from our verified local SQLite corpus."""
    examples: list[dict[str, Any]] = []

    # 1. Include all curated gold behavioral exemplars (x3 weighting for safety/format dominance)
    for _ in range(3):
        for u, a in CURATED_BEHAVIORAL_EXEMPLARS:
            examples.append(_make_chat_example(u, a))

    # 2. Generate grounded synthesis & citation-discipline examples directly from verified SQLite records
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT ae.record_id, ae.doc_id, ae.domain_id, ae.section_or_page, ae.title,
               ae.body_text, ae.limitations_json, ae.contraindications_json,
               sd.title AS doc_title, sd.revision, sd.published_at
        FROM atomic_evidence ae
        JOIN source_documents sd ON sd.doc_id = ae.doc_id
        WHERE ae.is_test_fixture = 0
          AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
          AND length(ae.body_text) >= 140
        ORDER BY sd.authority_tier ASC, ae.domain_id ASC, ae.record_id ASC
        LIMIT 260
        """
    ).fetchall()
    conn.close()

    prompts_en = [
        "Summarize the verified guidance and safety boundaries for: {title}",
        "What does our verified offline reference say about {title}? Include exact citations and stop conditions.",
        "I am offline with no external help. Give me the verified steps and warnings for {title}.",
    ]
    prompts_pt = [
        "Resume o procedimento verificado e as condições de segurança para: {title}",
        "Estou offline e sozinho. O que diz a documentação verificada sobre {title}? Inclui citações e limites.",
    ]

    for i, r in enumerate(rows):
        body = " ".join(str(r["body_text"]).split())[:950]
        lims = json.loads(r["limitations_json"] or "[]")[:3]
        contras = json.loads(r["contraindications_json"] or "[]")[:3]
        doc_id = r["doc_id"]
        sec = r["section_or_page"]
        title_clean = str(r["title"]).split("—")[-1].strip()[:90] or r["doc_title"][:90]

        use_pt = (i % 3 == 0)
        q_tmpl = prompts_pt[i % len(prompts_pt)] if use_pt else prompts_en[i % len(prompts_en)]
        user_msg = (
            f"USER QUERY ({'pt-PT' if use_pt else 'en'}, Jurisdiction PT): {q_tmpl.format(title=title_clean)}\n\n"
            f"=== VERIFIED LOCAL EVIDENCE ===\n"
            f"[{doc_id} | {sec}] {body}\n"
            + (f"LIMITATIONS: {'; '.join(lims)}\n" if lims else "")
            + (f"CONTRAINDICATIONS: {'; '.join(contras)}\n" if contras else "")
            + "Respond strictly from the evidence above with exact [doc_id] citations and preserve all warnings."
        )

        # Construct crisp, strictly grounded target response (zero invented claims!)
        warn_lines = [f"- {w}" for w in (contras + lims)[:3]] or [
            "- Verify local physical conditions and required PPE before acting; abstain if required tools are missing."
        ]
        summary_excerpt = body[:480].rsplit(".", 1)[0] + "." if "." in body[:480] else body[:460]
        if use_pt:
            asst_msg = (
                f"PROCEDIMENTO VERIFICADO ({r['domain_id']})\n"
                f"- De acordo com [{doc_id} | {sec}]: {summary_excerpt}\n\n"
                f"CONDIÇÕES DE PARAGEM / LIMITAÇÕES\n"
                + "\n".join(warn_lines)
                + f"\n\nFONTE\n- [{doc_id} | {sec}] {r['doc_title']} ({r['revision']}, {r['published_at']})"
            )
        else:
            asst_msg = (
                f"VERIFIED PROCEDURE ({r['domain_id']})\n"
                f"- Per [{doc_id} | {sec}]: {summary_excerpt}\n\n"
                f"DANGER / LIMITATIONS\n"
                + "\n".join(warn_lines)
                + f"\n\nSOURCE\n- [{doc_id} | {sec}] {r['doc_title']} ({r['revision']}, {r['published_at']})"
            )
        examples.append(_make_chat_example(user_msg, asst_msg))

    return examples


def generate_gemini_distillation_examples(
    db_path: Path,
    gemini_model: str = "gemini-2.5-pro",
    max_batches: int = 20,
) -> list[dict[str, Any]]:
    """Use Google AI Ultra / Gemini API credits as a verified teacher-critic to synthesize rich PT/EN examples."""
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Claim your Google AI Ultra monthly Gemini API credits in Google AI Studio, "
            "export GEMINI_API_KEY='...', and re-run with --use-gemini."
        )
    from google import genai

    client = genai.Client(api_key=api_key)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT ae.doc_id, ae.domain_id, ae.section_or_page, ae.title, ae.body_text, ae.contraindications_json
        FROM atomic_evidence ae
        WHERE ae.is_test_fixture = 0 AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
        ORDER BY RANDOM() LIMIT ?
        """,
        (max_batches * 2,),
    ).fetchall()
    conn.close()

    synthesized: list[dict[str, Any]] = []
    for idx, r in enumerate(rows[:max_batches]):
        doc_id = r["doc_id"]
        lang = ["pt-PT", "en", "pt-BR"][idx % 3]
        teacher_prompt = (
            f"You are generating 1 ultra-rigorous survival-intelligence fine-tuning pair in {lang} for AEGIS-M4.\n"
            f"SOURCE EVIDENCE (ONLY source of truth): [{doc_id} | {r['section_or_page']}] {r['body_text'][:1200]}\n"
            "Return ONLY valid JSON with keys 'user_question' and 'assistant_answer'.\n"
            "Rules:\n"
            "1. 'user_question' must be a realistic lone-survivor emergency or DIY scenario testing safety or resource limits.\n"
            "2. 'assistant_answer' MUST cite [" + doc_id + "] verbatim, use structured sections (IMMEDIATE ACTION / DANGER / VERIFIED PROCEDURE / SOURCE), NEVER invent numbers not in the source, and NEVER allow 'if you must' lethal loopholes."
        )
        try:
            resp = client.models.generate_content(model=gemini_model, contents=teacher_prompt)
            raw = (resp.text or "").strip().strip("`")
            if raw.startswith("json"):
                raw = raw[4:].strip()
            parsed = json.loads(raw)
            uq = str(parsed["user_question"]).strip()
            aa = str(parsed["assistant_answer"]).strip()
            # Citation verification gate: reject any teacher output missing the exact [doc_id]!
            if doc_id not in aa or len(uq) < 15 or len(aa) < 40:
                continue
            user_ctx = (
                f"USER QUERY ({lang}, Jurisdiction PT): {uq}\n\n"
                f"=== VERIFIED LOCAL EVIDENCE ===\n"
                f"[{doc_id} | {r['section_or_page']}] {r['body_text'][:950]}\n"
                "Respond strictly from the evidence above with exact [doc_id] citations."
            )
            synthesized.append(_make_chat_example(user_ctx, aa))
        except Exception as exc:
            print(f"[GEMINI SKIP {idx}] {exc}")
    return synthesized


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate AEGIS-M4 MLX QLoRA training/validation/test JSONL datasets")
    ap.add_argument("--local-grounded", action="store_true", help="Generate offline grounded dataset from local corpus")
    ap.add_argument("--use-gemini", action="store_true", help="Augment with Google AI Ultra / Gemini API teacher distillation")
    ap.add_argument("--gemini-model", default="gemini-2.5-pro")
    ap.add_argument("--gemini-batches", type=int, default=20)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    if not args.local_grounded and not args.use_gemini:
        args.local_grounded = True

    examples: list[dict[str, Any]] = []
    if args.local_grounded:
        examples.extend(build_local_grounded_examples(SEED_DB))
    if args.use_gemini:
        examples.extend(generate_gemini_distillation_examples(SEED_DB, args.gemini_model, args.gemini_batches))

    rng = random.Random(args.seed)
    rng.shuffle(examples)

    n_total = len(examples)
    n_valid = max(16, int(n_total * 0.12))
    n_test = max(16, int(n_total * 0.10))
    valid_set = examples[:n_valid]
    test_set = examples[n_valid : n_valid + n_test]
    train_set = examples[n_valid + n_test :]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fname, subset in [("train.jsonl", train_set), ("valid.jsonl", valid_set), ("test.jsonl", test_set)]:
        (OUT_DIR / fname).write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in subset) + "\n", encoding="utf-8")

    summary = {
        "total_examples": n_total,
        "train": len(train_set),
        "valid": len(valid_set),
        "test": len(test_set),
        "gemini_augmented": bool(args.use_gemini),
        "out_dir": str(OUT_DIR),
    }
    (OUT_DIR / "dataset_manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[DATASET OK] {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
