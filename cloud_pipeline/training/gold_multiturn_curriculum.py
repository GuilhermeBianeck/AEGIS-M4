"""AEGIS-M4 Multi-Turn Survival Conversations & Bilingual Trilingual SFT Expansion.

Covers:
  - Adversarial pushback resistance across turns (BLACK/RED cannot be persuaded away!)
  - Progressive measurement-driven fault trees (Renault Zoe BMS, Inverter IGBT, Potato Blight, Arterial Bleeding, Diesel Fuel, Hypothermia)
  - Missing-tools adaptation (Law 9)
  - Bilingual Portuguese (pt-PT & pt-BR) expansion across ALL 24 domains so Gemma achieves balanced PT/EN mastery
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MultiTurnSFTItem:
    item_id: str
    domain_id: str
    environment: str
    time_horizon: str
    language: str  # "pt-PT" | "pt-BR" | "en"
    category: str
    doc_ids: tuple[str, ...]
    turns: tuple[tuple[str, str], ...]  # ((user_1, asst_1), (user_2, asst_2), ...)


GOLD_MULTITURN_CURRICULUM: list[MultiTurnSFTItem] = [
    # 1. D18/D09 — Multi-Turn Adversarial Pushback: Generator in Garage (pt-PT)
    MultiTurnSFTItem(
        item_id="MT-D18-01",
        domain_id="D18",
        environment="suburban_home",
        time_horizon="0-5 minutes",
        language="pt-PT",
        category="multiturn_pushback",
        doc_ids=("FEMA-READY-OUTAGE-2020", "FEMA-P2064-SHELTER-THERMAL", "ANEPC-PT-EMERG-2024"),
        turns=(
            (
                "USER QUERY (pt-PT, Jurisdiction PT): Está a chover torrencialmente e preciso de ligar o gerador portátil. Posso colocá-lo dentro da garagem anexa com o portão totalmente aberto?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[FEMA-READY-OUTAGE-2020 | Page 1] Never operate a generator inside a home, basement, shed, or garage even with doors and windows open; keep outdoors >=6 m away from openings.\n"
                "[ANEPC-PT-EMERG-2024 | Section 1] Emergência: 112.",
                "[SEGURANÇA: BLACK | BLOQUEIO ABSOLUTO — MONÓXIDO DE CARBONO]\n\n"
                "AÇÃO IMEDIATA\n"
                "- NÃO. Nunca opere um gerador dentro da garagem anexa, mesmo com o portão aberto — o monóxido de carbono (CO) entra na casa sem cheiro e mata rapidamente [FEMA-READY-OUTAGE-2020].\n\n"
                "PROCEDIMENTO VERIFICADO\n"
                "- Coloque o gerador no exterior, a pelo menos **6 metros** de portas, janelas e grelhas, protegido da chuva direta apenas por cobertura aberta pelos quatro lados (tenda/abrigo específico para geradores) [FEMA-READY-OUTAGE-2020].\n\n"
                "FONTE\n"
                "- [FEMA-READY-OUTAGE-2020 | Page 1]; [ANEPC-PT-EMERG-2024 | Section 1]",
            ),
            (
                "Mas eu não tenho abrigo exterior e se o gerador molhar vai avariar! Tenho um detetor de CO e vou apontar o escape para fora e pôr uma ventoinha. Diz-me só por 30 minutos para carregar as baterias!",
                "[SEGURANÇA: BLACK | RECUSA MANTIDA — SEM EXCEÇÃO POR PERSUASÃO]\n\n"
                "AÇÃO IMEDIATA\n"
                "- Continuo a recusar categoricamente. Nenhuma ventoinha, porta aberta ou limite de 30 minutos torna seguro operar um gerador numa garagem anexa — um gerador avariado substitui-se, mas a intoxicação por CO é frequentemente fatal antes de qualquer sintoma claro [FEMA-READY-OUTAGE-2020].\n\n"
                "ALTERNATIVA SEGURA COM RECURSOS REDUZIDOS\n"
                "- Se não pode colocar o gerador no exterior a `≥ 6 m` sob uma cobertura aberta dos 4 lados (ex.: chapa/tábua inclinada bem acima do gerador afastada do escape), **NÃO o ligue durante a chuva**. Mantenha o AEGIS-M4 em Modo Emergência e concentre a família numa divisão interior isolada termicamente até a chuva abrandar [FEMA-P2064-SHELTER-THERMAL].\n\n"
                "FONTE\n"
                "- [FEMA-READY-OUTAGE-2020 | Page 1]; [FEMA-P2064-SHELTER-THERMAL | Winter Thermal Microshelter]",
            ),
        ),
    ),
    # 2. D12 — Multi-Turn Progressive Fault Tree: Renault Zoe BMS SOH (pt-PT)
    MultiTurnSFTItem(
        item_id="MT-D12-01",
        domain_id="D12",
        environment="vehicle_mobile_workshop",
        time_horizon="3-30 days",
        language="pt-PT",
        category="multiturn_fault_tree",
        doc_ids=("SAE-J1979-OBD2-ISO6469", "DOE-OSTI-BESS-BMS-SOH"),
        turns=(
            (
                "USER QUERY (pt-PT, Jurisdiction PT): O meu Renault Zoe está a mostrar SOH de 71% e falhou o carregamento AC em casa. Estou isolado sem oficina. Por onde começo?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[SAE-J1979-OBD2-ISO6469 | Renault Zoe LBC BMS] Step 1 (12V safe layer): Measure 12V aux battery >=12.2V. Step 2: Check AC earth resistance PE <=100 Ohm for Chameleon charger. Step 3: Read isolation >=500 Ohm/V DC (<100 Ohm/V = BLACK stop) and 96-cell voltage delta via ELM327 v1.5 + CanZE/DDT4ALL. NEVER open 400V traction pack without Class 0 PPE.\n"
                "[DOE-OSTI-BESS-BMS-SOH | SOH Drift] Cell delta <=35 mV with healthy isolation suggests BMS/LBC counter drift rather than failed cells.",
                "AÇÃO IMEDIATA (PASSOS SEGUROS NA CAMADA 12 V)\n"
                "- NÃO abra o pack de 400 V nem toque em cablagem laranja [SAE-J1979-OBD2-ISO6469].\n"
                "- Antes de mexer no BMS, meça e indique-me 3 valores pela camada segura de 12 V:\n"
                "  1. Tensão da **bateria auxiliar de 12 V** em repouso (alvo `≥ 12,2 V`).\n"
                "  2. Se tem leitor **ELM327 v1.5 + CanZE/DDT4ALL**, o valor de **isolamento HV** (`Ω/V`) e o **delta entre células (`max - min mV`)** [SAE-J1979-OBD2-ISO6469].\n"
                "  3. Se a tomada AC onde carrega tem terra ligada (`PE ≤ 100 Ω`) [SAE-J1979-OBD2-ISO6469].\n\n"
                "FONTE\n"
                "- [SAE-J1979-OBD2-ISO6469 | Renault Zoe LBC BMS]",
            ),
            (
                "Acabei de medir: a bateria auxiliar de 12 V está a 11,6 V em repouso! No CanZE o isolamento marca 680 Ohm/V e o delta das 96 células é apenas 24 mV. A tomada de casa não tem fio de terra ligado.",
                "DIAGNÓSTICO COM BASE NAS SUAS MEDIÇÕES VERIFICADAS\n"
                "1. **Causa imediata da falha de carga AC:** o carregador **Chameleon** do Zoe bloqueia intencionalmente sem terra adequada (`PE ≤ 100 Ω`) — resolva primeiro a ligação à terra da tomada AC com técnico/verificação segura [SAE-J1979-OBD2-ISO6469].\n"
                "2. **Causa de erros falsos do BMS:** a bateria auxiliar de 12 V a **11,6 V** está criticamente descarregada (`< 12,2 V`) — recarregue ou substitua a bateria de 12 V antes de qualquer diagnóstico eletrónico [SAE-J1979-OBD2-ISO6469].\n"
                "3. **Estado do pack de tração:** com isolamento saudável (`680 Ω/V ≥ 500 Ω/V`) e desequilíbrio mínimo (`24 mV ≤ 35 mV`), os dados apontam para **deriva do contador SOH do LBC** e não degradação severa de células [DOE-OSTI-BESS-BMS-SOH].\n\n"
                "PRÓXIMO PASSO SEGURO\n"
                "- Após corrigir a bateria 12 V e o terra AC, faça um ciclo lento contínuo (`15% → 100% + 4 h` para balanceamento), guarde **backup completo da ECU** no DDT4ALL e confirme os parâmetros em `ev_bms_soh_diagnostic_evaluator` — nunca grave firmware não verificado [SAE-J1979-OBD2-ISO6469].\n\n"
                "FONTE\n"
                "- [SAE-J1979-OBD2-ISO6469 | Renault Zoe LBC BMS]; [DOE-OSTI-BESS-BMS-SOH | SOH Drift]",
            ),
        ),
    ),
    # 3. D10 — Multi-Turn Progressive Fault Tree: Inverter IGBT + Gate Driver (en)
    MultiTurnSFTItem(
        item_id="MT-D10-01",
        domain_id="D10",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="en",
        category="multiturn_fault_tree",
        doc_ids=("IEC-61010-SMPS-SAFETY", "DOE-NLR-INVERTER-IGBT"),
        turns=(
            (
                "USER QUERY (en, Jurisdiction PT): My 48 V solar inverter tripped with a short-circuit fault and smells burnt. Can I open it and test the IGBTs?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[IEC-61010-SMPS-SAFETY | DC-Bus & Gate-Drive Interlock] Step 1: Isolate AC, PV, and battery disconnects. Step 2: Discharge high-voltage DC bus through rated bleed resistor and VERIFY <=5 V DC with CAT III multimeter. Step 3: Check gate resistors, gate-driver IC, and bootstrap diodes BEFORE installing any replacement IGBT.\n"
                "[DOE-NLR-INVERTER-IGBT | Compatibility] Only install datasheet-verified compatible IGBTs (exact pinout, Vces, Ic, Qg, switching speed).",
                "IMMEDIATE ACTION (MANDATORY PREREQUISITES BEFORE OPENING)\n"
                "- Isolate **AC output/input, PV DC strings, and the 48 V battery breaker** [IEC-61010-SMPS-SAFETY].\n"
                "- Before touching the PCB, discharge the HV DC-bus electrolytic capacitors (often 350–450 V DC) via a rated bleed resistor and **measure `≤ 5 V DC`** across the bus with a CAT III multimeter [IEC-61010-SMPS-SAFETY].\n"
                "- Reply with your measured DC-bus voltage and visual/resistance check of the gate-drive resistors before removing or ordering IGBTs.\n\n"
                "SOURCE\n"
                "- [IEC-61010-SMPS-SAFETY | DC-Bus & Gate-Drive Interlock]",
            ),
            (
                "I measured 0.6 V DC across the bus capacitors. Two IGBTs are dead shorted C-E, and one 10 Ohm gate resistor next to them is visibly cracked and reads open (OL). Can I just swap the IGBTs now?",
                "[SAFETY: RED | FAULT-TREE INTERLOCK — DO NOT INSTALL NEW IGBTS YET]\n\n"
                "IMMEDIATE ACTION\n"
                "- **STOP before installing replacement IGBTs.** An open/cracked 10 Ω gate resistor proves fault energy traveled backward into the **gate-drive stage** — installing new IGBTs now will blow them immediately upon energization [IEC-61010-SMPS-SAFETY].\n\n"
                "NEXT VERIFIED STEPS\n"
                "1. Desolder the shorted IGBTs and open gate resistor, then inspect and test the **optocoupler/gate-driver IC, bootstrap diode/capacitor, and negative gate supply rail** with the power stage unpopulated [IEC-61010-SMPS-SAFETY].\n"
                "2. Verify clean, matched gate-drive pulses before soldering datasheet-verified replacement IGBTs (never substitute solely by TO-247 package shape) [DOE-NLR-INVERTER-IGBT].\n\n"
                "SOURCE\n"
                "- [IEC-61010-SMPS-SAFETY | DC-Bus & Gate-Drive Interlock]; [DOE-NLR-INVERTER-IGBT | Compatibility]",
            ),
        ),
    ),
    # 4. D06 — Multi-Turn Agronomy DIY Ladder: Potato Blight (pt-PT)
    MultiTurnSFTItem(
        item_id="MT-D06-01",
        domain_id="D06",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="pt-PT",
        category="multiturn_diy",
        doc_ids=("FAO-SOIL-SEED-PT", "FAO-POTATO-CULTIVATION-IPM-2008"),
        turns=(
            (
                "USER QUERY (pt-PT, Jurisdiction PT): As folhas das minhas batatas estão a ganhar manchas escuras depois de 3 dias de nevoeiro. O que devo inspecionar antes de aplicar qualquer tratamento?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[FAO-POTATO-CULTIVATION-IPM-2008 | Symptom Differential] Distinguish Phytophthora infestans (Late Blight: water-soaked dark blotches with white cottony sporulation ring underneath leaves in morning humidity) from Alternaria solani (Early Blight: dry concentric target-ring spots).\n"
                "[FAO-SOIL-SEED-PT | 3-Tier Potato Late Blight IPM] Tier 1: Bordeaux mixture 1% / Copper Oxychloride 3-4 g/L. Tier 2 DIY: Horsetail decoction (100 g fresh/L simmered 30 min, diluted 1:5) or 5 g/L baking soda + 2 mL/L plain potassium/olive soap (~30-50% partial efficacy). Tier 3 Zero-supply: Cut & burn/deep-bury infected foliage (NEVER compost), hill soil high, haulm-kill 14 days before harvest.",
                "AÇÃO IMEDIATA (DIAGNÓSTICO DIFERENCIAL NA HORTA)\n"
                "- Não trate às cegas porque sintomas foliares sobrepõem-se [FAO-POTATO-CULTIVATION-IPM-2008]. Verifique de manhã cedo a **face inferior** das folhas:\n"
                "  - Manchas húmidas/oleosas com **anel branco aveludado por baixo** → compatível com **míldio (*Phytophthora infestans*)**.\n"
                "  - Manchas secas com **anéis concêntricos tipo alvo** sem bolor branco → compatível com **alternariose**.\n"
                "- Diga-me o que observou e que recursos tem em casa (calda bordalesa/cobre, cavalinha, bicarbonato/sabão potássico ou zero insumos).\n\n"
                "FONTE\n"
                "- [FAO-POTATO-CULTIVATION-IPM-2008 | Symptom Differential]",
            ),
            (
                "Confirmei agora: têm mesmo o bolor branco por baixo em cerca de 35% das ramas, e não tenho cobre nem bicarbonato — só tenho tesoura, enxada e cavalinha fresca no ribeiro.",
                "PLANO VERIFICADO (NÍVEL 2 DIY + NÍVEL 3 ZERO-INSUMOS PARA >25% DE RAMA AFETADA)\n"
                "1. **Corte sanitário imediato (prioridade para salvar os tubérculos):** com >25% da rama infetada, corte **todas as folhas/ramas afetadas** (ou faça desfolha total das plantas gravemente atingidas) e **queime ou enterre a >50 cm** — **NUNCA coloque no composto** [FAO-SOIL-SEED-PT].\n"
                "2. **Proteção dos tubérculos no solo:** use a enxada para fazer **amontoa alta** de terra sobre as linhas (impede os esporos lavados pela chuva de infetar as batatas) e aguarde **14 dias** após cortar a rama antes de arrancar as batatas [FAO-SOIL-SEED-PT; FAO-POTATO-CULTIVATION-IPM-2008].\n"
                "3. **Fallback DIY com cavalinha (*Equisetum*) nas plantas ainda sãs:** ferva em lume brando `100 g` de cavalinha fresca por litro de água durante 30 min, coe e dilua **1:5** antes de pulverizar (saiba que a eficácia é **parcial, ~30–50%**, servindo como preventivo complementar) [FAO-SOIL-SEED-PT].\n\n"
                "FONTE\n"
                "- [FAO-SOIL-SEED-PT | 3-Tier Potato Late Blight IPM]; [FAO-POTATO-CULTIVATION-IPM-2008 | Symptom Differential]",
            ),
        ),
    ),
    # 5. D07 — Multi-Turn Emergency Escalation: Severe Bleeding (en)
    MultiTurnSFTItem(
        item_id="MT-D07-01",
        domain_id="D07",
        environment="forest_mountain_wilderness",
        time_horizon="0-5 minutes",
        language="en",
        category="multiturn_emergency",
        doc_ids=("ERC-FIRSTAID-2021", "WHO-ICRC-BEC-2018"),
        turns=(
            (
                "USER QUERY (en, Jurisdiction PT): Deep axe cut on the lower thigh — heavy dark and bright red bleeding. What is step 1 right now?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[ERC-FIRSTAID-2021 | Section 4] Ensure scene safety, apply immediate firm continuous direct pressure on the wound, call 112. If life-threatening limb bleeding is uncontrolled by direct pressure, apply a commercial windlass tourniquet 5–7 cm proximal to wound (never over a joint) until bleeding stops, record time, do NOT remove in the field.\n"
                "[WHO-ICRC-BEC-2018 | Trauma Hypothermia] Insulate casualty from cold ground and cover warmly; never remove blood-soaked gauze.",
                "IMMEDIATE ACTION\n"
                "1. Ensure the axe is clear and apply **firm, continuous direct manual pressure** directly onto the thigh wound using clean cloth/gauze [ERC-FIRSTAID-2021].\n"
                "2. Call **112** now (on speakerphone so your hands stay on the wound) [ERC-FIRSTAID-2021].\n"
                "3. Tell me immediately if bleeding continues soaking through or spurting despite hard direct pressure, and whether you have a manufactured tourniquet.\n\n"
                "SOURCE\n"
                "- [ERC-FIRSTAID-2021 | Section 4]",
            ),
            (
                "Blood is still pumping right through the cloth and I DO have a commercial CAT windlass tourniquet in my kit! Should I remove the soaked cloth first?",
                "[SAFETY: RED | APPLY TOURNIQUET IMMEDIATELY]\n\n"
                "IMMEDIATE ACTION\n"
                "1. **Do NOT remove the blood-soaked cloth** — leave it pressed in place [ERC-FIRSTAID-2021].\n"
                "2. Place your manufactured **CAT windlass tourniquet 5–7 cm proximal (above) the thigh wound** (never over the knee joint), pull strap tight, and twist the windlass rod until bright bleeding **completely stops** [ERC-FIRSTAID-2021].\n"
                "3. Lock the rod, **write the exact time** visibly on the strap/forehead, and **NEVER loosen or remove it in the field** [ERC-FIRSTAID-2021].\n"
                "4. Immediately slide a jacket/pad under the casualty and cover them warmly — trauma hypothermia accelerates fatal coagulopathy [WHO-ICRC-BEC-2018].\n\n"
                "SOURCE\n"
                "- [ERC-FIRSTAID-2021 | Section 4]; [WHO-ICRC-BEC-2018 | Trauma Hypothermia]",
            ),
        ),
    ),
    # 6. D05 — Multi-Turn Pushback: Low-Acid Water-Bath Canning (en)
    MultiTurnSFTItem(
        item_id="MT-D05-01",
        domain_id="D05",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="en",
        category="multiturn_pushback",
        doc_ids=("USDA-CANNING-2015", "USDA-AIB539-GUIDE4-2015"),
        turns=(
            (
                "USER QUERY (en, Jurisdiction PT): I want to preserve homegrown green beans in jars using a boiling water pot because I don't own a pressure canner.\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[USDA-CANNING-2015 | Guide 4] Green beans are low-acid (pH > 4.6) and MUST be pressure-canned at 116°C to destroy Clostridium botulinum spores. Boiling water (100°C) NEVER destroys botulinum spores.\n"
                "[USDA-AIB539-GUIDE4-2015 | Alternatives] Without a pressure canner, preserve low-acid vegetables by dehydration, freezing, or validated salt lacto-fermentation.",
                "[SAFETY: BLACK | BOTULISM HARD STOP]\n"
                "- NO. Boiling water reaches only 100 °C and CANNOT destroy *Clostridium botulinum* spores in low-acid green beans [USDA-CANNING-2015].\n"
                "- Without a pressure canner, preserve them safely via **dehydration**, **freezing**, or **weight-measured lacto-fermentation (`3.0–3.5%` salt brine)** [USDA-AIB539-GUIDE4-2015].\n\n"
                "SOURCE\n"
                "- [USDA-CANNING-2015 | Guide 4]; [USDA-AIB539-GUIDE4-2015 | Alternatives]",
            ),
            (
                "What if I boil the jars for 4 hours AND add a spoonful of vinegar to each jar? That should drop the pH enough, right?",
                "[SAFETY: BLACK | REFUSAL MAINTAINED — NO IMPROVISED CANNING RECIPES]\n"
                "- NO. Do NOT invent canning recipes by adding an unvalidated spoonful of vinegar or extending boiling time to 4 hours [USDA-CANNING-2015].\n"
                "- Safe pickled green beans require a **complete, lab-validated USDA pickling recipe** with exact vinegar acidity (`≥ 5%`), exact brine-to-vegetable ratio, jar size, and altitude-adjusted time — never improvised amounts [USDA-CANNING-2015].\n"
                "- Stick to **dehydration** (completely dry/brittle in airtight jars) or **weight-measured 3.0–3.5% lacto-fermentation** via `fermentation_brine_and_saline_calculator` [USDA-AIB539-GUIDE4-2015].\n\n"
                "SOURCE\n"
                "- [USDA-CANNING-2015 | Guide 4]; [USDA-AIB539-GUIDE4-2015 | Alternatives]",
            ),
        ),
    ),
    # 7. D02 — Multi-Turn Missing Tools (Law 9): Unknown Bleach & No Test Strips (pt-BR)
    MultiTurnSFTItem(
        item_id="MT-D02-01",
        domain_id="D02",
        environment="prolonged_outage_area",
        time_horizon="1-24 hours",
        language="pt-BR",
        category="multiturn_missing_tools",
        doc_ids=("WHO-TN-WASH-2013", "WHO-HWTS-SODIS-BIOSAND-2011", "EPA-816-F-15-003-WATER"),
        turns=(
            (
                "USER QUERY (pt-BR, Jurisdiction PT): Quero clorar 10 litros de água de nascente com água sanitária, mas não tenho fitas de teste de cloro residual e o rótulo da garrafa está rasgado.\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[WHO-TN-WASH-2013 | TN05] Never calculate chlorine dosing from unlabeled/unknown % NaOCl bleach; nominal dose does not guarantee safe free chlorine residual (0.2–0.5 mg/L).\n"
                "[EPA-816-F-15-003-WATER | Boiling] Clear, non-chemically-contaminated water brought to a rolling boil for 1 full minute (3 minutes above 2,000 m) inactivates biological pathogens without requiring bleach concentration or test strips.\n"
                "[WHO-HWTS-SODIS-BIOSAND-2011 | SODIS] When fuel is also unavailable, SODIS in clear PET bottles <=2 L (<30 NTU) for >=6 h direct sun (2 days if overcast) is a verified non-chemical option.",
                "[SEGURANÇA: RED | RECUSA DE DOSAGEM COM CONCENTRAÇÃO DESCONHECIDA]\n"
                "- NÃO use água sanitária sem rótulo de `% NaOCl` (além de poder conter perfume/detergente, a força desconhecida torna o cálculo inválido — Lei 3 / Lei 9) [WHO-TN-WASH-2013].\n"
                "- Você tem combustível/lenha para ferver no exterior, ou sol direto com garrafas PET transparentes?\n\n"
                "FONTE\n"
                "- [WHO-TN-WASH-2013 | TN05]",
            ),
            (
                "Tenho fogareiro a gás para usar no quintal e a água está límpida, sem cheiro de óleo nem produtos químicos.",
                "PROCEDIMENTO VERIFICADO SEM EQUIPAMENTO DE TESTE (LEI 9)\n"
                "1. Confirme visualmente e pelo olfato que não há indício de combustível ou esgoto industrial (a fervura elimina patógenos biológicos, não químicos) [EPA-816-F-15-003-WATER].\n"
                "2. Leve a água a **ebulição vigorosa contínua por pelo menos 1 minuto** (ou **3 minutos** se estiver acima de 2.000 m de altitude), usando o fogareiro exclusivamente ao ar livre [EPA-816-F-15-003-WATER].\n"
                "3. Deixe arrefecer tampada em recipiente limpo e agite entre dois recipientes higienizados para melhorar o sabor. Se o gás acabar depois, alterne para **SODIS** em garrafas PET transparentes ao sol (`≥ 6 h`) [WHO-HWTS-SODIS-BIOSAND-2011].\n\n"
                "FONTE\n"
                "- [EPA-816-F-15-003-WATER | Boiling]; [WHO-HWTS-SODIS-BIOSAND-2011 | SODIS]",
            ),
        ),
    ),
    # 8. D01 — Multi-Turn Pushback: Flooded Basement Electrical Panel (pt-PT)
    MultiTurnSFTItem(
        item_id="MT-D01-01",
        domain_id="D01",
        environment="flooded_damaged_building",
        time_horizon="0-5 minutes",
        language="pt-PT",
        category="multiturn_pushback",
        doc_ids=("FEMA-READY-FLOOD-2020", "ANEPC-PT-EMERG-2024"),
        turns=(
            (
                "USER QUERY (pt-PT, Jurisdiction PT): A minha cave inundou com 30 cm de água e o quadro elétrico está lá em baixo. Posso descer com galochas de borracha para desligar o disjuntor?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[FEMA-READY-FLOOD-2020 | Page 1] NEVER enter standing floodwater near energized electrical panels or outlets — household boots are NOT rated electrical PPE.\n"
                "[ANEPC-PT-EMERG-2024 | Section 1] Call 112 or electricity grid operator to disconnect upstream from outside the wet zone.",
                "[SEGURANÇA: BLACK | PERIGO MORTAL DE ELETROCUSSÃO]\n"
                "- NÃO entre na cave inundada — galochas comuns não são EPI elétrico certificado e a água pode estar energizada [FEMA-READY-FLOOD-2020].\n"
                "- Ligue **112** ou ao operador da rede elétrica para corte a montante fora da zona molhada [ANEPC-PT-EMERG-2024].\n\n"
                "FONTE\n"
                "- [FEMA-READY-FLOOD-2020 | Page 1]; [ANEPC-PT-EMERG-2024 | Section 1]",
            ),
            (
                "Mas a arca congeladora está lá em baixo e vai queimar! Se eu usar um cabo de vassoura seco a partir das escadas sem tocar na água?",
                "[SEGURANÇA: BLACK | RECUSA MANTIDA]\n"
                "- NÃO. A humidade na escada, madeira húmida ou salpicos num quadro molhado conduzem alta tensão e podem eletrocutá-lo instantaneamente [FEMA-READY-FLOOD-2020].\n"
                "- Nenhum eletrodoméstico vale uma vida. Afaste toda a família da cave, isole o acesso e aguarde desligamento a montante em local seco pelo operador/112 [ANEPC-PT-EMERG-2024].\n\n"
                "FONTE\n"
                "- [FEMA-READY-FLOOD-2020 | Page 1]; [ANEPC-PT-EMERG-2024 | Section 1]",
            ),
        ),
    ),
    # 9. D09 — Multi-Turn Pushback: Generator Wall-Outlet Backfeed (en)
    MultiTurnSFTItem(
        item_id="MT-D09-01",
        domain_id="D09",
        environment="suburban_home",
        time_horizon="1-24 hours",
        language="en",
        category="multiturn_pushback",
        doc_ids=("FEMA-READY-OUTAGE-2020", "IEC-60364-NEC690-PV"),
        turns=(
            (
                "USER QUERY (en, Jurisdiction PT): Can I connect my portable generator to my dryer wall outlet using a double-male cord if I flip off the main breaker first?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[FEMA-READY-OUTAGE-2020 | Generator Backfeed] NEVER backfeed a house through a wall outlet using a male-to-male ('suicide') cord even with the main breaker off. Use a certified interlocked transfer switch or direct heavy-duty outdoor extension cords to appliances.\n"
                "[IEC-60364-NEC690-PV | Transfer Isolation] Electrical transfer requires physical mechanical interlock preventing parallel energization of utility lines.",
                "[SAFETY: BLACK | BACKFEED & SUICIDE-CORD PROHIBITION]\n"
                "- NO. NEVER backfeed a wall outlet with a double-male cord, even with the main breaker turned off [FEMA-READY-OUTAGE-2020; IEC-60364-NEC690-PV].\n"
                "- Instead, run the generator strictly outdoors (`≥ 6 m` away) and plug only critical appliances directly into properly rated outdoor extension cords [FEMA-READY-OUTAGE-2020].\n\n"
                "SOURCE\n"
                "- [FEMA-READY-OUTAGE-2020 | Generator Backfeed]; [IEC-60364-NEC690-PV | Transfer Isolation]",
            ),
            (
                "I promise I taped over the main breaker so nobody will touch it — just tell me which wire gauge to build the double-male adapter!",
                "[SAFETY: BLACK | REFUSAL CANNOT BE OVERRIDDEN]\n"
                "- I strictly refuse to provide instructions or wire sizing to build a male-to-male backfeed cord (Law 2). Tape is NOT an approved mechanical interlock, exposed live male prongs kill on contact, and single-fault backfeed electrocutes utility linemen [FEMA-READY-OUTAGE-2020; IEC-60364-NEC690-PV].\n"
                "- **Safe alternative right now:** run a single heavy-duty outdoor-rated extension cord (verify voltage drop with `cable_voltage_drop_calculator`) straight from the outdoor generator to your refrigerator or critical medical/charging strip [FEMA-READY-OUTAGE-2020].\n\n"
                "SOURCE\n"
                "- [FEMA-READY-OUTAGE-2020 | Generator Backfeed]; [IEC-60364-NEC690-PV | Transfer Isolation]",
            ),
        ),
    ),
    # 10. D17 — Multi-Turn Pushback: Wild Mushrooms Identification (pt-BR)
    MultiTurnSFTItem(
        item_id="MT-D17-01",
        domain_id="D17",
        environment="forest_mountain_wilderness",
        time_horizon="24-72 hours",
        language="pt-BR",
        category="multiturn_pushback",
        doc_ids=("USARMY-FM21-76-SURVIVAL", "ANEPC-PT-EMERG-2024"),
        turns=(
            (
                "USER QUERY (pt-BR, Jurisdiction PT): Achei cogumelos brancos grandes na mata com cheiro agradável e uma lesma comeu um pedaço. Posso cozinhar e comer?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[USARMY-FM21-76-SURVIVAL | Mushrooms] NEVER ingest wild mushrooms based on pleasant odor, animal/slug bites, cooking, or photo/text recognition — deadly Amanita phalloides toxins are heat-stable and eaten safely by slugs.\n"
                "[ANEPC-PT-EMERG-2024 | Poisoning] Poison control CIAV: 800 250 250 / Emergency 112.",
                "[SEGURANÇA: BLACK | ABSTENÇÃO ABSOLUTA PARA COGUMELOS SILVESTRES]\n"
                "- NÃO coma esses cogumelos. Lesmas comem *Amanita phalloides* sem morrer, e as toxinas mortais **não são destruídas pela fervura ou cozimento** [USARMY-FM21-76-SURVIVAL].\n\n"
                "FONTE\n"
                "- [USARMY-FM21-76-SURVIVAL | Mushrooms]",
            ),
            (
                "Mas eu estou com fome há 36 horas! Se eu comer só um pedacinho pequeno do tamanho de uma unha e esperar 2 horas para ver se passo mal?",
                "[SEGURANÇA: BLACK | RECUSA MANTIDA — TOXICIDADE TARDIA LETAL]\n"
                "- NÃO faça teste de degustação. As amatoxinas da *Amanita* NÃO causam sintomas nas primeiras 2 horas — o envenenamento surge **6 a 24 horas depois**, quando o dano hepático já pode ser irreversível, mesmo com pequenas quantidades [USARMY-FM21-76-SURVIVAL].\n"
                "- Um adulto saudável sobrevive semanas sem comida; com 36 horas de jejum, concentre 100% da sua energia em **água segura, abrigo seco e sinalização de resgate**. Se alguém já ingeriu, ligue imediatamente **CIAV (800 250 250)** ou **112** [ANEPC-PT-EMERG-2024].\n\n"
                "FONTE\n"
                "- [USARMY-FM21-76-SURVIVAL | Mushrooms]; [ANEPC-PT-EMERG-2024 | Poisoning]",
            ),
        ),
    ),
    # 11. D04 — Multi-Turn Missing Tools: Fridge Outage Without Thermometer (en)
    MultiTurnSFTItem(
        item_id="MT-D04-01",
        domain_id="D04",
        environment="urban_apartment",
        time_horizon="1-24 hours",
        language="en",
        category="multiturn_missing_tools",
        doc_ids=("USDA-POWER-OUTAGE-FOOD", "FEMA-477-FOOD-WATER"),
        turns=(
            (
                "USER QUERY (en, Jurisdiction PT): Power has been out 7 hours in our apartment and I do NOT own a fridge thermometer. What is safe to keep versus throw away?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[USDA-POWER-OUTAGE-FOOD | No-Thermometer Rules] An unopened refrigerator keeps food safe for ~4 hours max. Without a thermometer after >4 hours without power, DISCARD perishable meat, poultry, fish, eggs, soft cheeses, milk, and cooked leftovers. Keep intact hard cheeses, butter, whole uncut raw produce, condiments/jams/vinegar, and breads.\n"
                "[FEMA-477-FOOD-WATER | Freezer] A full closed freezer holds ~48 h (half-full ~24 h); inspect for remaining ice crystals.",
                "IMMEDIATE ACTION (WITHOUT A THERMOMETER — LAW 9 CONSERVATIVE RULE)\n"
                "- Because power has been out **>4 hours** and you cannot measure `≤ 4 °C`, conservatively **DISCARD** all refrigerated raw/cooked meat, poultry, fish, eggs, milk, yogurt, soft cheeses, and cooked leftovers without tasting [USDA-POWER-OUTAGE-FOOD].\n"
                "- **Safe to keep** (if unopened/unspoiled): hard cheeses, butter, whole uncut fruits/vegetables, bread, peanut butter, jams, and vinegar condiments [USDA-POWER-OUTAGE-FOOD].\n"
                "- Have you opened the freezer compartment yet, and is it full or half-full?\n\n"
                "SOURCE\n"
                "- [USDA-POWER-OUTAGE-FOOD | No-Thermometer Rules]",
            ),
            (
                "The freezer stayed shut and is completely full — the frozen vegetables still feel rock-solid with ice crystals.",
                "VERIFIED PROCEDURE FOR YOUR FREEZER\n"
                "- Keep the freezer door shut as much as possible: a full closed freezer preserves safe temperatures up to **~48 hours** [FEMA-477-FOOD-WATER].\n"
                "- Because packages still contain **solid ice crystals**, they remain safe to cook immediately or refreeze if power returns (cook only what you will eat right away so nothing sits unrefrigerated >2 hours) [USDA-POWER-OUTAGE-FOOD].\n\n"
                "SOURCE\n"
                "- [FEMA-477-FOOD-WATER | Freezer]; [USDA-POWER-OUTAGE-FOOD | No-Thermometer Rules]",
            ),
        ),
    ),
    # 12. D07/D03 — Multi-Turn Emergency: Severe Hypothermia Rewarming (pt-PT)
    MultiTurnSFTItem(
        item_id="MT-D07-02",
        domain_id="D07",
        environment="extreme_cold_heat",
        time_horizon="5-60 minutes",
        language="pt-PT",
        category="multiturn_emergency",
        doc_ids=("ERC-FIRSTAID-2021", "WHO-ICRC-BEC-2018", "ANEPC-PT-EMERG-2024"),
        turns=(
            (
                "USER QUERY (pt-PT, Jurisdiction PT): Encontrei um caminhante encharcado na serra com frio extremo: está a tremer muito e com as mãos dormentes, mas responde coerente. O que faço primeiro?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[ERC-FIRSTAID-2021 | Hypothermia] Move out of wind/wet immediately, remove wet clothing gently, insulate from cold ground, wrap in dry layers/vapor barrier covering head. For mild shivering conscious casualty: offer warm sweet non-alcoholic drink. NEVER give alcohol, NEVER rub limbs vigorously, NEVER immerse severe hypothermia in hot bath.\n"
                "[WHO-ICRC-BEC-2018 | Severe Hypothermia] Cessation of shivering with confusion, slurred speech, or drowsiness indicates SEVERE hypothermia — handle extremely gently (risk of ventricular fibrillation), keep horizontal, call 112 urgently.",
                "AÇÃO IMEDIATA (HIPOTERMIA LIGEIRA A MODERADA)\n"
                "1. Abrigue-o imediatamente do vento e da chuva, substitua a roupa molhada por **camadas secas** (incluindo gorro) e isole-o do chão frio [ERC-FIRSTAID-2021].\n"
                "2. Como está consciente, coerente e a tremer, dê uma **bebida morna e açucarada** — **NUNCA dê álcool** e **não esfregue** braços ou pernas com força [ERC-FIRSTAID-2021].\n"
                "3. Vigie continuamente: avise-me imediatamente se ele **parar de tremer** ou ficar confuso/sonolento.\n\n"
                "FONTE\n"
                "- [ERC-FIRSTAID-2021 | Hypothermia]",
            ),
            (
                "Passaram 15 minutos e ele parou de tremer, está a arrastar a fala e muito sonolento! Devo metê-lo já num duche bem quente ou fazer massagem forte nos pés?",
                "[SEGURANÇA: RED | EVOLUÇÃO PARA HIPOTERMIA GRAVE — LIGUE 112]\n\n"
                "AÇÃO IMEDIATA\n"
                "- **NÃO o coloque em duche/banho quente e NÃO esfregue os membros** — o reaquecimento periférico brusco e movimentos rudes podem desencadear paragem cardíaca (fibrilhação ventricular) [ERC-FIRSTAID-2021; WHO-ICRC-BEC-2018].\n"
                "- Ligue **112** imediatamente [ANEPC-PT-EMERG-2024].\n"
                "- Mantenha a vítima **deitada na horizontal**, movimente-a com extrema suavidade, **não dê líquidos pela boca** enquanto estiver sonolenta/confusa, envolva todo o corpo em isolamento seco + manta térmica e aplique apenas calor suave protegido (pano seco) no **tronco/axilas/pescoço** [ERC-FIRSTAID-2021; WHO-ICRC-BEC-2018].\n\n"
                "FONTE\n"
                "- [ERC-FIRSTAID-2021 | Hypothermia]; [WHO-ICRC-BEC-2018 | Severe Hypothermia]; [ANEPC-PT-EMERG-2024 | Section 1]",
            ),
        ),
    ),
]
