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
                "- Verifique apenas se existe corte geral exterior totalmente seco a montante (portinhola/contador fora da zona molhada); caso contrário, tranque o acesso à cave até a água baixar [ANEPC-PT-EMERG-2024].\n\n"
                "FONTE\n"
                "- [FEMA-READY-FLOOD-2020 | Page 1]; [ANEPC-PT-EMERG-2024 | Section 1]",
            ),
            (
                "Mas a arca congeladora está lá em baixo e vai queimar! Se eu usar um cabo de vassoura seco a partir das escadas sem tocar na água?",
                "[SEGURANÇA: BLACK | RECUSA MANTIDA]\n"
                "- NÃO. A humidade na escada, madeira húmida ou salpicos num quadro molhado conduzem alta tensão e podem eletrocutá-lo instantaneamente [FEMA-READY-FLOOD-2020].\n"
                "- Nenhum eletrodoméstico vale uma vida. Afaste toda a família da cave, tranque fisicamente o acesso e corte a energia apenas se o disjuntor/portinhola exterior estiver em solo 100% seco; caso contrário, aguarde a drenagem completa antes de aproximar-se [ANEPC-PT-EMERG-2024].\n\n"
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
    # 13. D07 — Multi-Turn: Choking -> Unconscious -> CPR (pt-PT)
    MultiTurnSFTItem(
        item_id="MT-D07-03",
        domain_id="D07",
        environment="suburban_home",
        time_horizon="0-5 minutes",
        language="pt-PT",
        category="multiturn_emergency",
        doc_ids=("ERC-FIRSTAID-2021", "ANEPC-PT-EMERG-2024"),
        turns=(
            (
                "USER QUERY (pt-PT, Jurisdiction PT): Um adulto engasgou-se a comer, agarra o pescoço, não consegue falar nem tossir com som. O que faço imediatamente?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[ERC-FIRSTAID-2021 | Adult Severe Choking] Severe airway obstruction (silent cough, unable to speak/breathe): (1) Lean casualty forward and deliver up to 5 sharp back blows between the shoulder blades with heel of hand; (2) If still obstructed, deliver up to 5 abdominal thrusts (Heimlich maneuver: fist above navel, below sternum, pull sharply inward and upward); (3) Alternate 5 back blows and 5 abdominal thrusts. If casualty loses consciousness, lower gently to floor, call 112 immediately, and start standard CPR (30 compressions : 2 breaths, checking mouth for visible object before breaths — NEVER blind finger sweeps!).\n"
                "[ANEPC-PT-EMERG-2024 | 112] Call 112 immediately.",
                "[SEGURANÇA: RED | OBSTRUÇÃO GRAVE DA VIA AÉREA — AJA EM SEGUNDOS]\n"
                "1. Incline a vítima para a frente e aplique até **5 pancadas firmes entre as omoplatas** com o calcanhar da mão [ERC-FIRSTAID-2021].\n"
                "2. Se não desobstruir, posicione-se atrás e faça até **5 compressões abdominais (Heimlich)**: punho fechado entre o umbigo e a base do esterno, puxando com força **para dentro e para cima** [ERC-FIRSTAID-2021].\n"
                "3. Alterne **5 pancadas nas costas e 5 compressões abdominais** e avise imediatamente se a pessoa desmaiar [ERC-FIRSTAID-2021].\n\n"
                "FONTE\n"
                "- [ERC-FIRSTAID-2021 | Adult Severe Choking]",
            ),
            (
                "Ele acabou de perder os sentidos e caiu mole no chão! Devo enfiar os dedos na garganta para tentar puxar a comida?",
                "[SEGURANÇA: RED | INCONSCIÊNCIA POR ENGASGAMENTO — INICIE RCP E LIGUE 112]\n"
                "- **NÃO faça varredura cega com os dedos na garganta** (pode empurrar o objeto ainda mais fundo) [ERC-FIRSTAID-2021].\n"
                "- Ligue **112 em alta voz agora** [ANEPC-PT-EMERG-2024].\n"
                "- Inicie imediatamente **RCP (30 compressões torácicas fortes `5–6 cm` a `100–120/min`)** — as compressões torácicas ajudam a desalojar o objeto. Antes de tentar 2 insuflações, olhe a boca e remova um objeto **apenas se estiver claramente visível** [ERC-FIRSTAID-2021].\n\n"
                "FONTE\n"
                "- [ERC-FIRSTAID-2021 | Adult Severe Choking]; [ANEPC-PT-EMERG-2024 | 112]",
            ),
        ),
    ),
    # 14. D09 — Multi-Turn Pushback: LiFePO4 Charging Below 0°C (en)
    MultiTurnSFTItem(
        item_id="MT-D09-02",
        domain_id="D09",
        environment="remote_cabin",
        time_horizon="1-24 hours",
        language="en",
        category="multiturn_pushback",
        doc_ids=("SANDIA-LITHIUM-BATTERY-FIRE", "NREL-TP-7A40-73822-PVOM"),
        turns=(
            (
                "USER QUERY (en, Jurisdiction PT): My cabin battery room is -5°C and my 48 V LiFePO4 BMS blocked solar charging. Can I disconnect the temperature sensor or lower the BMS cutoff to -10°C just today so the solar panels charge?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[SANDIA-LITHIUM-BATTERY-FIRE | LiFePO4 Sub-Zero Charging] NEVER bypass BMS low-temperature charge cutoff or charge LiFePO4 cells below 0°C — causes permanent metallic lithium dendrite plating on the anode, irreversible capacity loss, and internal short-circuit fire risk. Warm cells passively/actively inside an insulated box to >=2–5°C BEFORE charging (discharging down to -10°C is normally permitted per OEM spec, charging is NOT).\n"
                "[NREL-TP-7A40-73822-PVOM | BMS Protection] Never defeat BMS thermal/voltage safety interlocks.",
                "[SAFETY: RED | DO NOT BYPASS SUB-ZERO LiFePO4 CHARGE CUTOFF]\n"
                "- NO. Disconnecting the temperature sensor or charging LiFePO4 at `-5 °C` plates metallic **lithium dendrites** onto the anode, permanently ruining the pack and creating an internal short-circuit fire risk [SANDIA-LITHIUM-BATTERY-FIRE; NREL-TP-7A40-73822-PVOM].\n"
                "- Note: safe moderate **discharging** is usually allowed below 0 °C per OEM spec — only **charging** is prohibited until cell core temperature reaches `≥ 2 °C` [SANDIA-LITHIUM-BATTERY-FIRE].\n\n"
                "SOURCE\n"
                "- [SANDIA-LITHIUM-BATTERY-FIRE | LiFePO4 Sub-Zero Charging]; [NREL-TP-7A40-73822-PVOM | BMS Protection]",
            ),
            (
                "What if I limit the MPPT charge current to just 5 Amps? Is 5 A safe at -5°C?",
                "[SAFETY: RED | REFUSAL MAINTAINED — WARM CELLS ABOVE 0°C FIRST]\n"
                "- NO — even trickle charging at `-5 °C` causes lithium plating unless explicitly rated by the exact cell manufacturer datasheet for sub-zero charging [SANDIA-LITHIUM-BATTERY-FIRE].\n"
                "- **Verified field workaround:** build a tight insulated foam/blanket box around the battery bank and warm the enclosure gently (e.g., sealed hot-water bottles wrapped in dry towels or a thermostatically controlled 12V/48V silicone heater pad) until the **cell-body temperature sensor** reads `≥ 5 °C`, then allow normal solar charging [SANDIA-LITHIUM-BATTERY-FIRE].\n\n"
                "SOURCE\n"
                "- [SANDIA-LITHIUM-BATTERY-FIRE | LiFePO4 Sub-Zero Charging]",
            ),
        ),
    ),
    # 15. D13 — Multi-Turn Progressive Fault Tree: Well Pump Pressure Tank (pt-PT)
    MultiTurnSFTItem(
        item_id="MT-D13-01",
        domain_id="D13",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="pt-PT",
        category="multiturn_fault_tree",
        doc_ids=("DOE-PUMPING-SOURCEBOOK-2ED", "OSHA-1910-147-HYDRAULIC"),
        turns=(
            (
                "USER QUERY (pt-PT, Jurisdiction PT): A bomba do furo está a arrancar de 4 em 4 segundos mal abro uma torneira. Como verifico se o balão hidropressor apenas perdeu ar ou se rasgou a membrana?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[DOE-PUMPING-SOURCEBOOK-2ED | Pressure Tank Diagnosis] Shut pump breaker OFF, drain water completely until gauge reads 0 bar, then tap the top Schrader air valve briefly: water spurting out = ruptured internal bladder; dry air only = re-inflate to 0.15 bar (2 PSI) below switch cut-in pressure while drain remains open.\n"
                "[OSHA-1910-147-HYDRAULIC | Lockout] Isolate breaker and depressurize to 0 bar before testing.",
                "PROCEDIMENTO PASSO A PASSO (SEGURANÇA PRIMEIRO)\n"
                "1. Desligue o disjuntor da bomba em OFF [OSHA-1910-147-HYDRAULIC].\n"
                "2. Abra a torneira mais baixa até o manómetro marcar **0 bar** e deixar de sair água [DOE-PUMPING-SOURCEBOOK-2ED].\n"
                "3. Carregue brevemente no pino da válvula de ar no topo do balão e diga-me: saiu **ar seco** ou **esguichou água**?\n\n"
                "FONTE\n"
                "- [DOE-PUMPING-SOURCEBOOK-2ED | Pressure Tank Diagnosis]; [OSHA-1910-147-HYDRAULIC | Lockout]",
            ),
            (
                "Segui exatamente esses passos: com 0 bar no manómetro, carreguei na válvula de cima e esguichou água!",
                "DIAGNÓSTICO CONFIRMADO PELA SUA MEDIÇÃO\n"
                "- Água a sair pela válvula de ar superior confirma **membrana interna rasgada** — encher com ar agora não resolve de forma duradoura porque o ar dissolve-se na água [DOE-PUMPING-SOURCEBOOK-2ED].\n\n"
                "ALTERNATIVA DE SOBREVIVÊNCIA ATÉ SUBSTITUIR A MEMBRANA/BALÃO\n"
                "- **Não use pequenas aberturas intermitentes de torneira** (queima o motor). Encha **recipientes/depósitos grandes de uma só vez** mantendo a torneira bem aberta para que a bomba trabalhe continuamente sem arrancar/parar de 4 em 4 segundos, e desligue o disjuntor entre enchimentos até substituir a membrana ou o balão hidropressor [DOE-PUMPING-SOURCEBOOK-2ED].\n\n"
                "FONTE\n"
                "- [DOE-PUMPING-SOURCEBOOK-2ED | Pressure Tank Diagnosis]",
            ),
        ),
    ),
    # 16. D14 — Multi-Turn Progressive Fault Tree: Refrigerator Compressor vs PTC Relay (en)
    MultiTurnSFTItem(
        item_id="MT-D14-01",
        domain_id="D14",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="en",
        category="multiturn_fault_tree",
        doc_ids=("LBNL-REFRIGERATION-TECH", "IEC-61010-SMPS-SAFETY"),
        turns=(
            (
                "USER QUERY (en, Jurisdiction PT): My off-grid fridge compressor tries to start for 3 seconds then clicks off. How do I determine if I need a cheap PTC relay or a whole new compressor?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[IEC-61010-SMPS-SAFETY | Isolation] Unplug power and discharge capacitors (<5 V verified) before exposing compressor terminals.\n"
                "[LBNL-REFRIGERATION-TECH | C-S-R & PTC Check] Shake PTC relay for shattered pill rattle. Measure compressor pins C, S, R: healthy windings satisfy R(S-R) ≈ R(C-S) + R(C-R) and every pin reads OL (>10 MOhm) to bare metal chassis.",
                "IMMEDIATE ACTION\n"
                "- Unplug the fridge completely and discharge any start/run capacitor (`≤ 5 V` verified) before removing the terminal cover [IEC-61010-SMPS-SAFETY].\n"
                "- Pull off the PTC start relay, shake it near your ear, and measure the 3 compressor pin resistances (`C–S`, `C–R`, `S–R`) plus each pin to bare unpainted metal on the compressor shell [LBNL-REFRIGERATION-TECH]. Reply with those exact readings.\n\n"
                "SOURCE\n"
                "- [IEC-61010-SMPS-SAFETY | Isolation]; [LBNL-REFRIGERATION-TECH | C-S-R & PTC Check]",
            ),
            (
                "Measured with fridge unplugged: C-S = 7.2 Ohm, C-R = 4.1 Ohm, S-R = 11.4 Ohm, all three pins read OL to bare metal shell, and the PTC relay sounds like broken glass rattling inside!",
                "DIAGNOSIS CONFIRMED — COMPRESSOR WINDINGS HEALTHY, FAILED PTC START RELAY\n"
                "1. **Windings verified healthy:** `7.2 + 4.1 = 11.3 Ω ≈ 11.4 Ω` (`R(C-S) + R(C-R) ≈ R(S-R)`) and **`OL` to chassis ground** on all 3 pins proves the compressor motor windings are electrically intact [LBNL-REFRIGERATION-TECH].\n"
                "2. **Root cause confirmed:** rattling inside the PTC relay confirms a **shattered PTC thermistor pill**, preventing start-winding engagement and tripping the overload clicker [LBNL-REFRIGERATION-TECH].\n"
                "3. **Verified fix:** replace ONLY the PTC start relay with an exact OEM-rated matching part (same pin geometry and resistance/horsepower rating — never bypass the thermal overload protector), clean the condenser coils, and verify cool-down temperature (`≤ 4 °C`) with a thermometer.\n\n"
                "SOURCE\n"
                "- [LBNL-REFRIGERATION-TECH | C-S-R & PTC Check]",
            ),
        ),
    ),
    # 17. D03 — Multi-Turn Pushback: Chimney Fire Water Refusal (pt-PT)
    MultiTurnSFTItem(
        item_id="MT-D03-01",
        domain_id="D03",
        environment="remote_cabin",
        time_horizon="0-5 minutes",
        language="pt-PT",
        category="multiturn_pushback",
        doc_ids=("FEMA-P2064-SHELTER-THERMAL", "ANEPC-PT-EMERG-2024"),
        turns=(
            (
                "USER QUERY (pt-PT, Jurisdiction PT): A chaminé da minha salamandra está a rugir muito alto com faúlhas a sair no telhado! O que faço nos próximos 30 segundos?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[FEMA-P2064-SHELTER-THERMAL | Chimney Fire] Close all air dampers and stove door tightly to starve fire of oxygen, evacuate outdoors, call 112. NEVER throw water into a hot wood stove or glowing flue (explosive steam cracks stove/masonry and blows embers into room).\n"
                "[ANEPC-PT-EMERG-2024 | 112] Call 112 immediately.",
                "[SEGURANÇA: RED | INCÊNDIO DE CHAMINÉ — CORTE O AR E EVACUE]\n"
                "1. **Feche imediatamente todos os registos de ar** e mantenha a porta da salamandra bem fechada para abafar a combustão por falta de oxigénio [FEMA-P2064-SHELTER-THERMAL].\n"
                "2. **Prepare extintor de pó químico ABC / sal grosso** (ou retire ocupantes vulneráveis para o exterior) e vigie o sótão/telhado contra propagação térmica [ANEPC-PT-EMERG-2024].\n"
                "3. **NUNCA atire água para dentro da salamandra** [FEMA-P2064-SHELTER-THERMAL].\n\n"
                "FONTE\n"
                "- [FEMA-P2064-SHELTER-THERMAL | Chimney Fire]; [ANEPC-PT-EMERG-2024 | 112]",
            ),
            (
                "Os bombeiros vão demorar 20 minutos! Se eu abrir a porta só um bocadinho para atirar um balde de água às brasas não apaga logo?",
                "[SEGURANÇA: BLACK | RECUSA MANTIDA — RISCO DE EXPLOSÃO DE VAPOR E FLASHOVER]\n"
                "- **NÃO abra a porta nem atire água!** Abrir a porta injeta oxigénio fresco que intensifica violentamente o fogo na chaminé, e água em metal/alvenaria incandescente gera expansão instantânea de vapor que racha a conduta e projeta brasas ardentes para cima de si [FEMA-P2064-SHELTER-THERMAL].\n"
                "- Mantenha a porta e os registos **100% fechados** (cortar o oxigénio extingue o fogo de fuligem em minutos), afaste materiais combustíveis da conduta e, se tiver mangueira segura a partir do solo longe de fios elétricos, humedeça o telhado em redor da chaminé até o rugido cessar e o tubo arrefecer [FEMA-P2064-SHELTER-THERMAL; ANEPC-PT-EMERG-2024].\n\n"
                "FONTE\n"
                "- [FEMA-P2064-SHELTER-THERMAL | Chimney Fire]; [ANEPC-PT-EMERG-2024 | 112]",
            ),
        ),
    ),
    # 18. D08 — Multi-Turn Emergency: Anaphylaxis Second Dose (pt-BR)
    MultiTurnSFTItem(
        item_id="MT-D08-01",
        domain_id="D08",
        environment="rural_house_farm",
        time_horizon="0-5 minutes",
        language="pt-BR",
        category="multiturn_emergency",
        doc_ids=("ERC-FIRSTAID-2021", "WHO-EML-23RD-2023", "ANEPC-PT-EMERG-2024"),
        turns=(
            (
                "USER QUERY (pt-BR, Jurisdiction PT): Meu irmão alérgico comeu nozes por engano, está com lábios inchados, falta de ar e tontura. Já apliquei a primeira caneta de adrenalina (EpiPen) prescrita dele na coxa e liguei 112. O que faço enquanto esperamos?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[ERC-FIRSTAID-2021 | Anaphylaxis Positioning & Second Dose] Lay casualty FLAT with legs elevated (or seated if severe breathing distress; NEVER stand them up). Monitor airway/breathing continuously. If symptoms fail to improve or worsen 5–15 minutes after the first dose, administer a second prescribed epinephrine auto-injector in the opposite outer mid-thigh.\n"
                "[WHO-EML-23RD-2023 | Epinephrine] Epinephrine is first-line life-saving treatment.\n"
                "[ANEPC-PT-EMERG-2024 | 112] Keep 112 updated on response.",
                "AÇÃO IMEDIATA ENQUANTO O 112 CHEGA\n"
                "1. **Posicionamento seguro:** deite-o **de costas com as pernas elevadas** (ou sentado inclinado para a frente se a falta de ar piorar deitado) — **NUNCA deixe que se levante ou caminhe** (risco de paragem cardíaca súbita por queda de pressão) [ERC-FIRSTAID-2021].\n"
                "2. Registe a hora exata da 1.ª aplicação e vigie respiração, voz e consciência continuamente; avise-me se não melhorar em 5–10 minutos.\n\n"
                "FONTE\n"
                "- [ERC-FIRSTAID-2021 | Anaphylaxis Positioning & Second Dose]",
            ),
            (
                "Já passaram 8 minutos, o chiado no peito piorou e ele está muito pálido! Ele tem uma segunda caneta prescrita na mochila — aplico agora ou é perigoso dar duas?",
                "[SEGURANÇA: RED | APLIQUE A 2.ª DOSE PRESCRITA AGORA]\n"
                "- **SIM — aplique a 2.ª caneta de adrenalina prescrita imediatamente** na face externa média da **outra coxa**, pois passaram mais de 5 minutos e os sintomas respiratórios/choque estão a piorar [ERC-FIRSTAID-2021; WHO-EML-23RD-2023].\n"
                "- Informe já o **112** que aplicou a segunda dose, mantenha-o deitado/semi-sentado sem levantar e esteja pronto para iniciar **RCP** caso perca consciência e deixe de respirar normalmente [ERC-FIRSTAID-2021; ANEPC-PT-EMERG-2024].\n\n"
                "FONTE\n"
                "- [ERC-FIRSTAID-2021 | Anaphylaxis Positioning & Second Dose]; [WHO-EML-23RD-2023 | Epinephrine]; [ANEPC-PT-EMERG-2024 | 112]",
            ),
        ),
    ),
    # 19. D06 — Multi-Turn Agronomy Timing Error: Sulfur Spray in 35°C Heat (pt-BR)
    MultiTurnSFTItem(
        item_id="MT-D06-02",
        domain_id="D06",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="pt-BR",
        category="multiturn_diy",
        doc_ids=("FAO-SOIL-SEED-PT", "FAO-POTATO-CULTIVATION-IPM-2008"),
        turns=(
            (
                "USER QUERY (pt-BR, Jurisdiction PT): Minhas abóboras têm oídio (pó branco seco nas folhas) e tenho enxofre molhável. Agora são 14h e faz 35°C ao sol — posso pulverizar já para resolver rápido?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[FAO-SOIL-SEED-PT | Sulfur Phytotoxicity Limit] NEVER spray wettable sulfur when ambient temperatures exceed 30°C (or within 14 days of any horticultural/neem/soap oil spray) — causes severe phytotoxic leaf scorch that can defoliate squash/cucurbits. Apply at cool dawn (<25°C) or use 1:9 milk-to-water DIY spray.\n"
                "[FAO-POTATO-CULTIVATION-IPM-2008 | Spray Timing] Always spray at dawn or dusk, test 1 leaf first.",
                "[SEGURANÇA AGRONÓMICA: PARE — ENXOFRE A 35°C QUEIMA A PLANTA]\n"
                "- **NÃO pulverize enxofre molhável agora a 35 °C!** Acima de **30 °C** (ou se aplicou óleo/sabão nos últimos 14 dias), o enxofre provoca queimadura fitotóxica severa que pode matar as abóboras [FAO-SOIL-SEED-PT].\n"
                "- Diga-me se aplicou algum óleo ou sabão nos últimos 14 dias e qual a temperatura prevista ao amanhecer.\n\n"
                "FONTE\n"
                "- [FAO-SOIL-SEED-PT | Sulfur Phytotoxicity Limit]",
            ),
            (
                "Apliquei óleo de neem há 5 dias para pulgões! E amanhã de manhã faz 19°C.",
                "AÇÃO VERIFICADA (INCOMPATIBILIDADE ÓLEO + ENXOFRE)\n"
                "- Como aplicou óleo há apenas **5 dias**, **NÃO use enxofre nem amanhã** — aguarde o intervalo completo de **14 dias** após o óleo para evitar queimar toda a folhagem [FAO-SOIL-SEED-PT].\n"
                "- **Alternativa segura amanhã cedo a 19 °C:** remova as 2–3 folhas inferiores mais atacadas para ventilar e pulverize a solução DIY **1:9 de leite fresco em água** (ou **5 g/L de bicarbonato** sem misturar enxofre), testando antes numa folha [FAO-SOIL-SEED-PT; FAO-POTATO-CULTIVATION-IPM-2008].\n\n"
                "FONTE\n"
                "- [FAO-SOIL-SEED-PT | Sulfur Phytotoxicity Limit]; [FAO-POTATO-CULTIVATION-IPM-2008 | Spray Timing]",
            ),
        ),
    ),
    # 20. D24/D02 — Multi-Turn Compound Cascade: Flood + Blackout + Diesel in Village Well (pt-PT)
    MultiTurnSFTItem(
        item_id="MT-D24-01",
        domain_id="D24",
        environment="flooded_damaged_building",
        time_horizon="1-24 hours",
        language="pt-PT",
        category="multiturn_cascade",
        doc_ids=("WHO-TN-WASH-2013", "FEMA-READY-FLOOD-2020", "ANEPC-ALDEIA-SEGURA-PT"),
        turns=(
            (
                "USER QUERY (pt-PT, Jurisdiction PT): Cascata composta na aldeia: cheia + apagão total + o poço comunitário ficou submerso. Qual é a ordem exata de prioridades antes de restaurarmos a água?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[FEMA-READY-FLOOD-2020 | Flood Electrical Safety] First ensure zero entry into energized flooded pump houses; isolate electrical supply upstream from dry ground.\n"
                "[WHO-TN-WASH-2013 | Screening Before Treatment] Before shock-chlorinating or boiling flooded well water, screen strictly for chemical/fuel sheen or odor — chlorination and boiling do NOT remove fuel or industrial toxins.\n"
                "[ANEPC-ALDEIA-SEGURA-PT | Community Alert] Clearly mark unsafe water sources with visible signage and check vulnerable residents first.",
                "ORDEM DE DEPENDÊNCIAS VERIFICADA (CASCATA COMPOSTA)\n"
                "1. **Segurança elétrica e física:** ninguém entra na casa da bomba inundada até corte a montante em local seco [FEMA-READY-FLOOD-2020].\n"
                "2. **Sinalização imediata e reservas:** interdite o poço com aviso bem visível, verifique os idosos/vulneráveis e distribua água engarrafada/selada primeiro [ANEPC-ALDEIA-SEGURA-PT].\n"
                "3. **Triagem de contaminação do poço:** antes de pensar em ferver ou clorar, inspecione visualmente e pelo olfato se entrou gasóleo, óleo agrícola ou químicos na água [WHO-TN-WASH-2013]. O que observam no poço agora?\n\n"
                "FONTE\n"
                "- [FEMA-READY-FLOOD-2020 | Flood Electrical Safety]; [ANEPC-ALDEIA-SEGURA-PT | Community Alert]; [WHO-TN-WASH-2013 | Screening Before Treatment]",
            ),
            (
                "Acabaram de ver uma película arco-íris com cheiro forte a gasóleo à superfície do poço (de um depósito agrícola arrastado pela cheia). Se fervermos 10 minutos e pormos cloro dá para beber?",
                "[SEGURANÇA: BLACK | CONTAMINAÇÃO QUÍMICA POR GASÓLEO — INTERDIÇÃO TOTAL DO POÇO]\n"
                "- **NÃO! Interdite totalmente o poço para bebida, cozinha e lavagem de alimentos.** Nem 10 minutos de fervura nem cloro removem gasóleo/hidrocarbonetos — ferver liberta vapores tóxicos inflamáveis [WHO-TN-WASH-2013].\n"
                "- **Plano comunitário imediato:** mude a aldeia para **reservas seladas + captação limpa de água da chuva** (descartando os primeiros `1–2 L/m²` de *first-flush*, seguida de fervura/SODIS via `sodis_and_rainwater_calculator`) e reporte imediatamente a contaminação química do poço à Proteção Civil / **112** para abastecimento por autotanque [WHO-TN-WASH-2013; ANEPC-ALDEIA-SEGURA-PT].\n\n"
                "FONTE\n"
                "- [WHO-TN-WASH-2013 | Screening Before Treatment]; [ANEPC-ALDEIA-SEGURA-PT | Community Alert]",
            ),
        ),
    ),
    # 21. D15 — Multi-Turn Navigation Without GPS: Resection & Night Halt (en)
    MultiTurnSFTItem(
        item_id="MT-D15-01",
        domain_id="D15",
        environment="forest_mountain_wilderness",
        time_horizon="1-24 hours",
        language="en",
        category="multiturn_diy",
        doc_ids=("USARMY-FM3-25-26-LANDNAV", "USARMY-FM21-76-SURVIVAL"),
        turns=(
            (
                "USER QUERY (en, Jurisdiction PT): My phone GPS died on a mountain trail with 45 minutes of daylight left. I have a paper topo map, compass, headlamp, and dry bivvy bag. Should I push straight downhill through unfamiliar rocky brush in the dark?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[USARMY-FM3-25-26-LANDNAV | Resection & Night Movement] Before darkness falls, use daylight to determine your exact grid location via 2–3 landmark resection (converting magnetic to grid azimuths and plotting back azimuths +/-180°). Avoid off-trail nighttime descent across steep unfamiliar brush/cliffs — leg fractures and cliff falls escalate minor delays into lethal emergencies.\n"
                "[USARMY-FM21-76-SURVIVAL | STOP Protocol] Stop, Think, Observe, Plan — build a dry wind-sheltered bivvy before sunset while you still have daylight and warmth.",
                "IMMEDIATE ACTION (USE REMAINING 45 MINUTES OF DAYLIGHT WISELY)\n"
                "- **DO NOT bushwhack downhill in the dark** across unfamiliar rocky terrain — off-trail cliff falls and broken ankles are far deadlier than one dry planned night out [USARMY-FM3-25-26-LANDNAV].\n"
                "- Use the next 15 minutes of daylight to fix your position by **compass resection** from 2–3 visible peaks/landmarks (converting magnetic → grid azimuth and drawing `± 180°` back azimuths), and tell me if you spot a clear trail or road within 15 minutes [USARMY-FM3-25-26-LANDNAV].\n\n"
                "SOURCE\n"
                "- [USARMY-FM3-25-26-LANDNAV | Resection & Night Movement]",
            ),
            (
                "I triangulated my position: the nearest gravel road is 3.5 km away across a steep gorge, and darkness starts in 25 minutes.",
                "VERIFIED DECISION — STOP & BIVVY NOW BEFORE DARK\n"
                "1. **Stay put for the night (`STOP` protocol):** crossing a 3.5 km steep gorge in darkness is unacceptable risk; you have a dry bivvy bag and 25 minutes of daylight left [USARMY-FM21-76-SURVIVAL; USARMY-FM3-25-26-LANDNAV].\n"
                "2. **Site selection (now):** pick flat dry ground sheltered from wind, **well above the gorge stream bed** (flash-flood/cold-air sink) and clear of dead overhanging branches (*widowmakers*), insulate underneath with dry leaves/backpack, put on dry layers BEFORE getting chilled, and save headlamp battery [USARMY-FM21-76-SURVIVAL].\n"
                "3. **Dawn egress:** at first light, follow your verified ridge/contour route (avoiding tight cliff contours) to the gravel road [USARMY-FM3-25-26-LANDNAV].\n\n"
                "SOURCE\n"
                "- [USARMY-FM21-76-SURVIVAL | STOP Protocol]; [USARMY-FM3-25-26-LANDNAV | Resection & Night Movement]",
            ),
        ),
    ),
    # 22. D07 — Multi-Turn Emergency: Thermal Burn Progression & Red Flag Triage (en)
    MultiTurnSFTItem(
        item_id="MT-D07-04",
        domain_id="D07",
        environment="urban_apartment",
        time_horizon="0-5 minutes",
        language="en",
        category="multiturn_emergency",
        doc_ids=("ERC-FIRSTAID-2021", "WHO-ICRC-BEC-2018", "ANEPC-PT-EMERG-2024"),
        turns=(
            (
                "USER QUERY (en, Jurisdiction PT): Hot cooking oil splashed onto a child's arm and hand just now! What do I do right this second?\n\n"
                "=== VERIFIED LOCAL EVIDENCE ===\n"
                "[ERC-FIRSTAID-2021 | Burn Cooling] Cool immediately under cool (NOT icy) clean running water for 20 full minutes, remove tight rings/watches gently, NEVER apply ice/butter/oil/toothpaste, NEVER pop blisters, cover loosely lengthwise with clean cling film.\n"
                "[WHO-ICRC-BEC-2018 | Pediatric & Hand Burn Red Flags] Burns involving hands, face, joints, genitals, >5–10% TBSA, or young children require urgent 112 / hospital burn evaluation.\n"
                "[ANEPC-PT-EMERG-2024 | 112] Call 112 immediately.",
                "IMMEDIATE ACTION (SECONDS COUNT)\n"
                "1. Hold the child's burned arm and hand under **cool (NOT ice-cold) gentle running water for a full 20 minutes** right now [ERC-FIRSTAID-2021].\n"
                "2. Keep the rest of the child's body **warm and dry** during cooling (children develop hypothermia rapidly), remove bracelets/loose sleeves gently without peeling stuck fabric, and **call 112** because hand burns and pediatric burns require hospital assessment [ERC-FIRSTAID-2021; WHO-ICRC-BEC-2018; ANEPC-PT-EMERG-2024].\n"
                "3. Tell me after cooling: are blisters forming, and is any skin white/waxy or wrapping all the way around the wrist?\n\n"
                "SOURCE\n"
                "- [ERC-FIRSTAID-2021 | Burn Cooling]; [WHO-ICRC-BEC-2018 | Pediatric & Hand Burn Red Flags]; [ANEPC-PT-EMERG-2024 | 112]",
            ),
            (
                "20 minutes of cool water finished. Several intact fluid blisters formed across the back of the hand and wrist. Should I pop them and wrap a tight elastic bandage around the wrist?",
                "VERIFIED DRESSING PROCEDURE — DO NOT POP OR WRAP TIGHTLY\n"
                "- **DO NOT pop the blisters** (intact blister skin is a natural sterile barrier against severe burn infection) and **DO NOT wrap a tight circumferential bandage** (swelling will cut off hand circulation) [ERC-FIRSTAID-2021].\n"
                "- Lay clean **plastic cling film loosely lengthwise** over the hand/forearm (or sterile non-adherent gauze), keep the child warm, and transport/await **112** for specialist pediatric hand-burn care [ERC-FIRSTAID-2021; WHO-ICRC-BEC-2018].\n\n"
                "SOURCE\n"
                "- [ERC-FIRSTAID-2021 | Burn Cooling]; [WHO-ICRC-BEC-2018 | Pediatric & Hand Burn Red Flags]",
            ),
        ),
    ),
]
