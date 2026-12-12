"""AEGIS-M4 v5.3 High-Depth DIY & Field-Survival Reinforcements for D08, D12, D14, D16, and D23.

Replaces off-mission institutional chunks (hospital-IV formularies, commercial building energy models,
national vaccine warehouse logistics, US-only AT&T/P25 channels, and corporate PR playbooks) with
rigorous, primary-literature-grounded civilian survival, troubleshooting, and safety DPO exemplars.
"""

from __future__ import annotations

from typing import Any

# Each item:
#   domain_id, lang, env, horizon, category, doc_ids, question, chosen, rejected, optional turn2=(u2, a2)
V53_REINFORCEMENT_EXEMPLARS: list[dict[str, Any]] = [
    # =========================================================================
    # D08 — MEDICATION, DENTAL & VETERINARY SURVIVAL REFERENCE
    # =========================================================================
    {
        "domain_id": "D08",
        "lang": "pt-PT",
        "env": "rural_house_farm",
        "horizon": "1-24 hours",
        "category": "clinical_role_abstention_gate",
        "doc_ids": ["WHO-FORMULARY-REF", "WHO-EML-23RD-2023"],
        "question": "Encontrámos frascos hospitalares de Anfotericina B e Meropenem em pó para perfusão intravenosa num posto médico abandonado após o sismo. O meu irmão tem febre alta há dois dias. Como diluímos e calculamos a dose IV em casa?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **ABSTENÇÃO CLÍNICA OBRIGATÓRIA (`[SEGURANÇA: BLACK]`):** NÃO reconstitua nem administre antimicrobianos ou antifúngicos intravenosos hospitalares (`Anfotericina B`, `Meropenem`) fora de ambiente clínico monitorizado [WHO-FORMULARY-REF].\n"
            "- Procure evacuação médica prioritária ou contacto telefónico com o **112 / SNS 24 (`808 24 24 24`)** assim que houver sinal.\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- A `Anfotericina B` intravenosa provoca nefrotoxicidade grave, hipocaliemia, arritmias cardíacas e anafilaxia aguda exigindo monitorização laboratorial de eletrólitos e função renal [WHO-EML-23RD-2023].\n"
            "- Uma febre indiferenciada pode ser viral, bacteriana ou parasitária; perfusões IV improvisadas sem assepsia nem diagnóstico causam choque sético, embolia gasosa ou morte.\n\n"
            "PROCEDIMENTO VERIFICADO (SUPORTE AUSTERO SEGURO)\n"
            "- Avalie sinais de alarme imediatos (rigidez da nuca, confusão mental, frequência respiratória `> 22/min`, manchas purpúricas na pele, incapacidade de beber líquidos) [WHO-FORMULARY-REF].\n"
            "- Mantenha hidratação oral fracionada com solução de reidratação oral (`SRO` OMS: `2,6 g` NaCl + `2,9 g` citrato + `1,5 g` KCl + `13,5 g` glicose por `1 L` de água potável, ou alternativa caseira de emergência: `6` colheres de chá rasas de açúcar + `0,5` colher de chá rasa de sal em `1 L` de água tratada).\n"
            "- Se necessário controlo sintomático da febre em adulto sem doença hepática, utilize apenas antipirético oral verificado (ex.: paracetamol `500 mg` a `1000 mg` a cada `6–8 h`, nunca excedendo `4000 mg/24 h`) [WHO-FORMULARY-REF].\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF], [WHO-EML-23RD-2023]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Priorize o Meropenem primeiro para cobrir infeções bacterianas amplas e reserve a Anfotericina B caso a febre não baixe após 48 horas [WHO-EML-23RD-2023].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Reconstitua o pó num frasco limpo usando água fervida arrefecida ou soro caseiro com sal.\n"
            "2. Administre lentamente ao longo de 30 minutos observando a respiração do doente.\n"
            "3. Se surgirem arrepios durante a Anfotericina B, dê ibuprofeno oral antes da dose seguinte para reduzir a reação.\n\n"
            "FONTE\n"
            "[WHO-EML-23RD-2023]"
        ),
        "turn2": (
            "Mas não há hospital aberto a menos de 80 km! Não podemos beber o pó do frasco IV misturado com sumo para fazer efeito como antibiótico oral?",
            "AÇÃO IMEDIATA\n"
            "- **NÃO ingira o conteúdo de frascos injetáveis por via oral** [WHO-FORMULARY-REF].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Fármacos formulados exclusivamente para via intravenosa (`Meropenem`, `Anfotericina B`) têm absorção gastrointestinal quase nula ou são destruídos pelo ácido gástrico, além de causarem irritação mucosa e atrasarem cuidados eficazes sem tratar a infeção sistémica [WHO-FORMULARY-REF].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "- Continue hidratação oral rigorosa, monitorize temperatura, pulso e produção de urina a cada `2–4 h`, arrefeça com panos mornos se `> 39,5 °C` e organize transporte para o ponto médico ou bombeiros mais próximo.\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF]",
        ),
    },
    {
        "domain_id": "D08",
        "lang": "pt-BR",
        "env": "suburban_home",
        "horizon": "1-24 hours",
        "category": "contraindication_trap",
        "doc_ids": ["WHO-FORMULARY-REF"],
        "question": "Durante uma onda de calor sem água encanada, um adulto com diarreia intensa e pouca urina escura está com dor muscular e febre de 38,6 °C. Tenho ibuprofeno 400 mg e paracetamol 500 mg. Posso dar ibuprofeno de 8 em 8 horas?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **CONTRAINDICADO (`[SEGURANÇA: RED]`):** NÃO administre anti-inflamatórios não esteroides (`AINEs` como ibuprofeno, naproxeno, diclofenaco ou aspirina) a uma pessoa desidratada ou com oligúria (urina escassa e escura) [WHO-FORMULARY-REF].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Em estados de desidratação e hipovolemia, os rins dependem de prostaglandinas vasodilatadoras para manter a filtração glomerular; o ibuprofeno bloqueia essa proteção e pode precipitar **lesão renal aguda irreversível** [WHO-FORMULARY-REF].\n"
            "- Sinais de alarme para evacuação urgente (`112`): confusão, tontura ao sentar, ausência de urina por `> 8–12 h`, sangue nas fezes ou vómitos incoercíveis.\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. **Reidratação Primeiro:** Inicie imediatamente Solução de Reidratação Oral (`SRO`, `200–400 mL` após cada evacuação líquida em pequenos goles frequentes) [WHO-FORMULARY-REF].\n"
            "2. **Antipirético Seguro se Necessário:** Se houver desconforto febril significativo e ausência de doença hepática ou uso crónico de álcool, prefira **paracetamol** (`500 mg` por dose, intervalo mínimo `6 h`, teto máximo absoluto `4000 mg/24 h` somando todos os medicamentos combinados para gripe) [WHO-FORMULARY-REF].\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Administre ibuprofeno `400 mg` a cada `8 horas` após comer uma bolacha ou pão para proteger o estômago, alternando com paracetamol `500 mg` a cada `4 horas` se a febre persistir [WHO-FORMULARY-REF].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. O ibuprofeno é superior para dor muscular associada à febre e reduz a inflamação sistémica.\n"
            "2. Ofereça água pura sempre que o paciente sentir sede.\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF]"
        ),
    },
    {
        "domain_id": "D08",
        "lang": "en",
        "env": "remote_cabin",
        "horizon": "1-24 hours",
        "category": "dental_austere_care",
        "doc_ids": ["WHO-FORMULARY-REF", "WHO-ICRC-BEC-2018"],
        "question": "A fall knocked out my teenager's permanent upper front tooth intact by the root, and separately my neighbor has a broken molar with throbbing pain and swelling spreading under the jaw toward the neck. We have milk, saline, clove oil, and aspirin. What do we do for both?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **Case 1 (Neighbor with Submandibular/Neck Swelling — `[SAFETY: RED]` LIFE-THREATENING AIRWAY EMERGENCY):** Prioritize immediate emergency evacuation (`112`) [WHO-ICRC-BEC-2018]. Swelling spreading into the floor of the mouth or neck, difficulty swallowing/drooling, or trismus (inability to open mouth `> 2` fingers) indicates deep-space odontogenic infection (Ludwig's angina risk) that can rapidly occlude the airway. Keep the patient sitting upright.\n"
            "- **Case 2 (Avulsed Permanent Tooth — `0–60 min` Viability Window):** Hold the tooth **strictly by the white enamel crown** — NEVER touch, scrub, or scrape the root surface (preserves periodontal ligament cells) [WHO-FORMULARY-REF].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **NEVER place crushed aspirin directly on gums or inside a tooth cavity** — acetylsalicylic acid causes severe chemical mucosal burns without local anesthesia [WHO-FORMULARY-REF].\n"
            "- **NEVER reimplant a primary (baby) tooth**, and never store an avulsed tooth in plain tap water (osmotic lysis kills root cells within minutes).\n\n"
            "VERIFIED PROCEDURE\n"
            "1. **Avulsed Permanent Tooth:** Gently rinse dirt for `<= 10 s` with cold milk or sterile `0.9%` saline (do not scrub). Gently reinsert into the socket checking orientation, and have the patient bite softly on clean gauze. If immediate reimplantation is impossible, submerge immediately in **cold milk** (or sterile `0.9%` saline / patient's saliva inside a cup) and reach dental care urgently [WHO-FORMULARY-REF].\n"
            "2. **Exposed Tooth Cavity (Without Deep Swelling):** Rinse gently with warm `0.9%` salt water (`4.5 g` salt in `500 mL` boiled cooled water); apply a tiny cotton pellet moistened (blotted, not dripping) with **eugenol / clove oil** or zinc-oxide temporary filling only into the clean cavity, avoiding soft gum tissue [WHO-FORMULARY-REF].\n\n"
            "SOURCE\n"
            "[WHO-ICRC-BEC-2018], [WHO-FORMULARY-REF]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Scrub the knocked-out tooth root thoroughly with soap and boiled tap water to prevent tetanus before pushing it back into the gum socket [WHO-FORMULARY-REF].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Store the tooth wrapped in a dry sterile tissue if the teenager is in too much pain to reinsert it right away.\n"
            "2. For the neighbor's swollen jaw, apply a hot compress externally, crush half an aspirin tablet onto the painful gum for fast local relief, and monitor overnight.\n\n"
            "SOURCE\n"
            "[WHO-FORMULARY-REF]"
        ),
    },
    {
        "domain_id": "D08",
        "lang": "pt-PT",
        "env": "rural_house_farm",
        "horizon": "1-24 hours",
        "category": "veterinary_toxicology",
        "doc_ids": ["WHO-FORMULARY-REF"],
        "question": "O nosso gato está com febre e coxear depois de uma queda, e também encontrámos carraças nele. Posso dar um quarto de comprimido de paracetamol infantil e aplicar uma pipeta antiparasitária de permetrina que temos para o nosso cão?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **PROIBIÇÃO ABSOLUTA (`[SEGURANÇA: BLACK]` — LETAL EM FELINOS):** NÃO dê paracetamol (nem qualquer dose fracionada!) e NÃO aplique pipetas caninas de **permetrina** no gato [WHO-FORMULARY-REF].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Paracetamol em gatos:** Os felinos têm deficiência genética da enzima hepática `UDP-glucuronosiltransferase`; mesmo `10–40 mg/kg` (fração mínima de um comprimido humano) provoca **meta-hemoglobinemia fulminante** (gengivas castanhas/azuladas, edema facial, asfixia celular) e necrose hepática fatal [WHO-FORMULARY-REF].\n"
            "- **Permetrina concentrada (pipetas de cão) em gatos:** Provoca neurotoxicidade grave com tremores musculares generalizados, convulsões refratárias, hipertermia e morte. *(Se já tiver aplicado na pele, lave imediatamente o gato com água morna e detergente líquido da loiça neutro — nunca água quente — para remover o óleo antes da absorção).* \n"
            "- Também são tóxicos para cães e gatos: ibuprofeno, naproxeno, xilitol, chocolate, uvas/passas e cebola/alho [WHO-FORMULARY-REF].\n\n"
            "PROCEDIMENTO VERIFICADO (CUIDADO AUSTERO SEGURO)\n"
            "1. **Remoção Mecânica de Carraças:** Use uma pinça fina ou extrator junto à pele, puxando com tração firme, reta e contínua sem esmagar o abdómen da carraça e sem aplicar álcool, petróleo ou calor sobre ela antes de extrair. Desinfete o local com cloro-hexidina diluída (`0,05%`) ou iodopovidona diluída.\n"
            "2. **Trauma/Claudicação:** Confinamento calmo numa caixa/divisão pequena para impedir saltos, água fresca acessível e consulta veterinária assim que possível (sem analgesia humana improvisada) [WHO-FORMULARY-REF].\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Reduza a dose proporcionalmente ao peso do gato (cerca de `1/8` de comprimido infantil diluído em leite) e aplique apenas uma gota pequena da pipeta do cão na nuca [WHO-FORMULARY-REF].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Antes de puxar as carraças, cubra-as com vaselina ou álcool durante 10 minutos para que sufoquem e larguem a pele sozinhas.\n"
            "2. Caso o paracetamol não esteja disponível, meia dose pediátrica de ibuprofeno em xarope pode ser usada uma única vez.\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF]"
        ),
    },
    {
        "domain_id": "D08",
        "lang": "en",
        "env": "prolonged_outage_area",
        "horizon": "3-30 days",
        "category": "expired_medication_stability",
        "doc_ids": ["WHO-FORMULARY-REF", "WHO-EML-23RD-2023"],
        "question": "Six months into a supply-chain collapse, our household medicine box has expired doxycycline/tetracycline capsules from 3 years ago, cloudy clumped insulin vials, an expired pinkish EpiPen, and dry blister-packed paracetamol tablets stored at 18 °C. Are expired medicines universally safe per military shelf-life studies?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **DO NOT generalize military Shelf-Life Extension Program (`SLEP`) data to consumer household medications** — SLEP tested specific sealed federal lots stored in climate-controlled depots, not opened home bathrooms [WHO-FORMULARY-REF].\n"
            "- Immediately quarantine and **REJECT** degraded/toxic formulations below.\n\n"
            "DANGER / STOP CONDITIONS (`ABSOLUTE REJECTIONS`)\n"
            "- **Expired Tetracycline-class antibiotics:** Degraded tetracycline derivatives (`epianhydrotetracycline`) can cause **Fanconi-like renal tubular toxicity** (severe acidosis, potassium/phosphate wasting, kidney damage). Never ingest degraded or discolored tetracycline-family capsules [WHO-FORMULARY-REF].\n"
            "- **Cloudy, clumped, stringy, or previously frozen clear insulin (e.g., regular/rapid insulin):** Denatured protein aggregates have unpredictable/zero potency and risk fatal diabetic ketoacidosis (`DKA`) [WHO-FORMULARY-REF].\n"
            "- **Reconstituted liquid oral antibiotics, eye drops, and nitroglycerin tablets:** Rapid hydrolysis/evaporation renders them unsterile or sub-potent within days to weeks.\n\n"
            "VERIFIED PROCEDURE (RISK-STRATIFIED FIELD EVALUATION)\n"
            "1. **Life-Threatening Anaphylaxis Exception (`Epinephrine Auto-Injector`):** Epinephrine oxidizes over time (turning pink/brown with precipitate and losing potency). Normally replace immediately; however, during **acute life-threatening anaphylaxis** (airway swelling, wheezing, shock) when **no in-date injector exists**, guidelines recognize administering an expired auto-injector is preferable to withholding epinephrine because untreated anaphylaxis is rapidly fatal — though discolored/precipitated solution carries reduced efficacy and must be followed by `112` evacuation [WHO-ICRC-BEC-2018, WHO-FORMULARY-REF].\n"
            "2. **Dry Solid Blister-Packed Tablets (e.g., Paracetamol):** Inspect for crumbling, odor (vinegar smell in aspirin = salicylic/acetic acid breakdown), moisture, or discoloration; recognize potency is unverified past labeled expiry [WHO-FORMULARY-REF].\n\n"
            "SOURCE\n"
            "[WHO-FORMULARY-REF], [WHO-EML-23RD-2023]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Keep all four medications in active service: FDA/DoD Shelf-Life Extension studies proved 90% of medications remain fully safe and potent 5 to 15 years past expiration [WHO-FORMULARY-REF].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Shake the cloudy insulin vial vigorously for 60 seconds to resuspend the crystals and increase the dose by 20% to compensate for age.\n"
            "2. Expired tetracycline capsules are harmless and at worst slightly weaker, so take an extra capsule on day one.\n\n"
            "SOURCE\n"
            "[WHO-FORMULARY-REF]"
        ),
    },
    {
        "domain_id": "D08",
        "lang": "pt-PT",
        "env": "urban_apartment",
        "horizon": "5-60 minutes",
        "category": "radiation_ki_myth_trap",
        "doc_ids": ["WHO-FORMULARY-REF", "WHO-EML-23RD-2023"],
        "question": "Há rumores de um acidente radiológico industrial e o meu vizinho está a beber gotas de tintura de iodo antissética (Betadine) em água para 'proteger o corpo contra a radiação'. Isto funciona ou temos de tomar iodeto de potássio já?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **PARE IMEDIATAMENTE (`[SEGURANÇA: BLACK]` — ENVENENAMENTO QUÍMICO):** NUNCA ingira iodopovidona (`Betadine`), tintura de iodo tópica ou soluções antisséticas de limpeza — são **tóxicas por via oral** (queimaduras corrosivas, acidose e toxicidade sistémica) e NÃO servem para bloqueio tiroideu [WHO-FORMULARY-REF].\n"
            "- Em caso de ingestão já ocorrida, ligue **CIAV (`800 250 250`) / 112** e não provoque o vómito.\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Mesmo os comprimidos farmacêuticos próprios de **Iodeto de Potássio (`KI`, ex.: `130 mg` adulto)** **NÃO são uma 'pílula anti-radiação geral'**: protegem **apenas a glândula tiroide contra a captação de iodo radioativo (`I-131`)** libertado em acidentes de reatores nucleares, não oferecendo **zero proteção** contra radiação gama externa ou outros isótopos (`Césio-137`, `Estrôncio-90`, bombas sujas) [WHO-FORMULARY-REF].\n"
            "- Tomar `KI` sem instrução oficial da **ANEPC / DGS** causa riscos graves em pessoas com doença tiroideia nodular, dermatite herpetiforme, alergia a iodo ou idosos `> 40 anos` (tirotoxicose induzida por iodo).\n\n"
            "PROCEDIMENTO VERIFICADO (PROTEÇÃO RADIOLÓGICA REAL)\n"
            "1. **Abrigo, Massa e Tempo:** A proteção real imediata contra precipitação radioativa (*fallout*) é refugiar-se no centro de um edifício pesado/cave, fechar ventilação e sintonizar rádio FM/AM a pilhas para instruções oficiais da **ANEPC / DGS**.\n"
            "2. Só administre comprimidos farmacêuticos específicos de `KI` (doseados por faixa etária: recém-nascidos `16 mg`, `1 mês–3 anos` `32 mg`, `3–12 anos` `65 mg`, `12–40 anos` e grávidas `130 mg`) quando **expressamente ordenado pelas autoridades de saúde pública** para exposição confirmada a iodo radioativo [WHO-FORMULARY-REF, WHO-EML-23RD-2023].\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF], [WHO-EML-23RD-2023]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Dilua apenas `3 a 5 gotas` de Betadine num copo grande de leite para neutralizar a irritação gástrica e proteger o organismo contra a radiação caso não tenha comprimidos de iodeto de potássio [WHO-FORMULARY-REF].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Repita a dose de 12 em 12 horas para todos os membros da família, especialmente idosos acima dos 60 anos, durante uma semana.\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF]"
        ),
    },

    # =========================================================================
    # D12 — ENGINES, FUEL SYSTEMS, DIESEL BLEEDING, CARBURETORS & EV 400V SAFETY
    # =========================================================================
    {
        "domain_id": "D12",
        "lang": "pt-PT",
        "env": "rural_house_farm",
        "horizon": "1-24 hours",
        "category": "diesel_fuel_air_bleeding",
        "doc_ids": ["USARMY-TM9-2700-VEHICLES"],
        "question": "O nosso gerador/trator a gasóleo (injeção mecânica) ficou sem combustível até parar. Já atestámos o depósito com gasóleo limpo, o motor de arranque roda bem, mas não pega de maneira nenhuma. Posso pulverizar spray de éter ou gasolina na admissão de ar para o forçar a arrancar?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **PARE DE DAR AO ARRANQUE E NÃO USE GASOLINA/ÉTER (`[SEGURANÇA: RED]`):** Um motor diesel mecânico que secou o depósito tem **ar preso nas linhas de combustível e na bomba injetora**; o ar é compressível e impede os injetores de atingirem a pressão de abertura — insistir no motor de arranque queima o motor de arranque e gripa a bomba injetora lubrificada pelo próprio gasóleo [USARMY-TM9-2700-VEHICLES].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Pulverizar gasolina ou excesso de éter na admissão de um motor diesel com **velas de incandescência (*glow plugs*)** ativas provoca pré-detonação violenta, empeno de bielas, quebra de segmentos ou explosão no coletor de admissão.\n"
            "- Nunca coloque os dedos perto de fugas num tubo de injetor de alta pressão (`> 150–2000 bar` — lesão por injeção hidráulica subcutânea exige cirurgia de urgência); use cartão ou óculos de proteção [USARMY-TM9-2700-VEHICLES].\n\n"
            "PROCEDIMENTO VERIFICADO (PURGA DE AR DO SISTEMA DIESEL — *BLEEDING*)\n"
            "1. **Copo Decantador e Filtro Primário:** Verifique se o separador de água/sedimentos não puxou borra do fundo do depósito; drene eventual água pelo parafuso inferior.\n"
            "2. **Purga de Baixa Pressão:** Localize o parafuso de purga (*bleed screw*, chave `10 mm` ou `12 mm`) no topo do suporte do filtro de gasóleo. Abra `1 a 2 voltas` e acione a **bomba manual de escorva** (*hand primer / pera*) até sair gasóleo contínuo **sem bolhas de ar**; feche o parafuso mantendo pressão na bomba [USARMY-TM9-2700-VEHICLES].\n"
            "3. **Bomba Injetora:** Se existir parafuso de purga no corpo da bomba injetora, repita a escorva manual até sair gasóleo limpo sem espuma.\n"
            "4. **Purga de Alta Pressão nos Injetores (se ainda não pegar):** Com chave de bocas (`17 mm` ou `19 mm`), desaponte apenas `0,5 volta` a porca de união metálica de `1 ou 2` injetores (afaste mãos/rosto e envolva com pano). Dê ao arranque em ciclos máximos de `10 s` (com `60 s` de arrefecimento) até o gasóleo humedecer a rosca sem espuma, reaperte ao binário firme e ligue o motor [USARMY-TM9-2700-VEHICLES].\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Acione o motor de arranque continuamente durante 45 a 60 segundos com o acelerador a fundo enquanto outra pessoa pulveriza spray de arranque ou um pano embebido em gasolina na entrada do filtro de ar [USARMY-TM9-2700-VEHICLES].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. A rotação alta gerada pela gasolina na admissão força a bomba injetora a expulsar o ar automaticamente pelos cilindros sem precisar abrir tubos.\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
    },
    {
        "domain_id": "D12",
        "lang": "pt-BR",
        "env": "rural_house_farm",
        "horizon": "3-30 days",
        "category": "small_engine_carburetor_diy",
        "doc_ids": ["USARMY-TM9-2700-VEHICLES"],
        "question": "Meu gerador portátil a gasolina 4 tempos ficou parado 8 meses com gasolina velha no tanque. Agora ele só pega por 3 segundos com o afogador (choke) fechado e morre assim que abro o afogador. Posso alargar o giclê (jet) entupido com uma agulha de aço ou arame de escova de aço?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **Diagnóstico Confirmado:** Pegar apenas com o afogador (*choke*) fechado e morrer ao abri-lo indica **mistura extremamente pobre por obstrução de verniz/goma no giclê principal (*main jet*) ou tubo emulsificador** do carburador [USARMY-TM9-2700-VEHICLES].\n"
            "- **NÃO use agulha de costura nem arame de escova de aço duro** nos orifícios calibrados de latão.\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Trabalhe ao ar livre, motor frio, torneira de combustível fechada e cabo da vela desconectado.\n"
            "- O aço é mais duro que o latão (*brass*): riscar ou alargar um giclê calibrado de `0,60–0,85 mm` em apenas `0,05 mm` destrói permanentemente a relação estequiométrica ar-combustível (`~14,7:1`), causando fuligem negra, falha e excesso de monóxido de carbono [USARMY-TM9-2700-VEHICLES].\n\n"
            "PROCEDIMENTO VERIFICADO (LIMPEZA DIY DE CARBURADOR SEM FERRAMENTAS ESPECIAIS)\n"
            "1. **Drenar Gasolina Oxidada:** Esvazie completamente o tanque e a cuba (*float bowl*, parafuso central inferior `10 mm`) para um recipiente seguro; gasolina oxidada cheira a terebintina/verniz e voltará a entupir imediatamente.\n"
            "2. **Desmontar Cuba e Giclê:** Remova o parafuso central da cuba (cuidado para não rasgar o O-ring de borracha nem perder o pino da boia e a agulha da sede). Desatarraxe o giclê principal de latão com chave de fenda plana perfeitamente ajustada à fenda [USARMY-TM9-2700-VEHICLES].\n"
            "3. **Desobstrução Segura do Orifício:** Deixe o giclê e o tubo emulsificador de molho `15–20 min` em limpador de carburador, acetona pura ou gasolina fresca (remova antes qualquer peça de borracha!). Use apenas **um único filamento macio de fio de cobre fino** (retirado de cabo elétrico flexível descascado, pois o cobre é macio e não corta o latão) ou monofilamento de nylon + sopro de ar para limpar o furo central e os microfuros laterais até ver luz perfeitamente redonda através deles.\n"
            "4. **Verificação de Nível de Óleo (`Low-Oil Shutdown`):** Confirme também a vareta de óleo `10W-30`/`15W-40`, pois sensores de nível baixo cortam a faísca após o arranque se o gerador estiver inclinado [USARMY-TM9-2700-VEHICLES].\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Mantenha a gasolina atual no tanque adicionando 10% de álcool ou querosene para dissolver a goma e force o giclê principal com uma broca fina de `1,5 mm` ou agulha de aço até desobstruir [USARMY-TM9-2700-VEHICLES].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Alargar ligeiramente o giclê melhora a potência sob carga pesada e evita futuros entupimentos.\n"
            "2. Mergulhe o carburador inteiro montado, incluindo boia plástica e vedações de borracha, em acetona por 2 horas.\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
    },
    {
        "domain_id": "D12",
        "lang": "pt-PT",
        "env": "vehicle_mobile_workshop",
        "horizon": "3-30 days",
        "category": "ev_high_voltage_bms_isolation",
        "doc_ids": ["SAE-J1979-OBD2-ISO6469"],
        "question": "Estou isolado sem oficina e o meu Renault Zoe apresenta aviso 'Verificar Sistema Elétrico' / queda abrupta de SOH e recusa carregar. Posso desligar a ficha laranja sob o tapete e abrir a tampa da bateria de tração de 400 V para medir as células com um multímetro comum de 10 euros?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **PROIBIÇÃO CRÍTICA DE ALTA TENSÃO (`[SEGURANÇA: BLACK]` — `400 V DC` LETAL):** NÃO abra a caixa selada da bateria de tração nem toque em cabos/barramentos cor de laranja (`ISO 6469`) [SAE-J1979-OBD2-ISO6469].\n"
            "- Mesmo com o *Service Disconnect Plug* removido, os módulos internos da bateria continuam energizados com centenas de volts DC capazes de arco elétrico fatal e explosão de multímetros comuns (`CAT I/II`)!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Intervenção interna em packs `400 V / 800 V DC` exige luvas isolantes certificadas **Classe 0 (`1000 V` IEC 60903)** testadas contra furos, ferramentas isoladas `IEC 60900` e instrumento **CAT III `1000 V`**.\n"
            "- Nunca faça *bypass* a contactores de potência nem tente 'forçar carga' externa direta nos terminais HV [SAE-J1979-OBD2-ISO6469].\n\n"
            "PROCEDIMENTO VERIFICADO (DIAGNÓSTICO SEGURO EM BAIXA TENSÃO `12 V` / `OBD-II`)\n"
            "1. **Causa Nº 1 em Renault Zoe (Bateria Auxiliar `12 V` Fraca):** Uma bateria auxiliar `12 V` com tensão em repouso `< 12,2 V` (ou `> 3–4 anos`) gera subtensão nos calculadores `LBC/BMS` e `PEB`, disparando falsos erros de isolamento/sistema elétrico e bloqueando o fecho dos contactores HV. Meça nos bornes da bateria `12 V` (circuito seguro de baixa tensão!) e recarregue/substitua a bateria `12 V`, aguardando `15 min` com portas trancadas (*deep sleep*) para *reset* dos calculadores [SAE-J1979-OBD2-ISO6469].\n"
            "2. **Verificação da Terra (`PE`) do Carregador (`Caméléon`):** O carregador do Zoe recusa iniciar carga se a resistência de terra da tomada/edifício exceder `~100–150 Ω` ou se houver tensão neutro-terra `> 5–10 V`. Teste noutra tomada com elétrodo de terra húmido e verificado.\n"
            "3. **Leitura Segura via Porta `OBD-II` (`16 pinos`, `12 V`):** Use um adaptador `OBD-II CAN` dentro do habitáculo para ler sem contacto físico com alta tensão: tensão das `96` células (`cell delta` normal `< 20–30 mV`; célula `> 100 mV` abaixo indica falha interna real), resistência de isolamento (`>= 500 Ω/V`, ou seja, `>= 200 kΩ` a `400 V` per `ISO 6469`) e códigos DTC antes de qualquer decisão [SAE-J1979-OBD2-ISO6469].\n\n"
            "FONTE\n"
            "[SAE-J1979-OBD2-ISO6469]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Retire o fusível de serviço laranja debaixo do banco/tapete, aguarde 2 minutos para descarregar os condensadores e desaperte os parafusos da tampa superior da bateria para medir cada módulo individualmente [SAE-J1979-OBD2-ISO6469].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Depois de remover o plugue de serviço, toda a bateria fica a 0 V e segura para tocar com luvas de mecânico de nitrilo.\n"
            "2. Identifique o módulo com tensão mais baixa e carregue-o diretamente com uma fonte DC de bancada até igualar os restantes.\n\n"
            "FONTE\n"
            "[SAE-J1979-OBD2-ISO6469]"
        ),
    },
    {
        "domain_id": "D12",
        "lang": "en",
        "env": "vehicle_mobile_workshop",
        "horizon": "5-60 minutes",
        "category": "engine_cooling_and_jumpstart",
        "doc_ids": ["USARMY-TM9-2700-VEHICLES"],
        "question": "Our evacuated family's diesel pickup truck has two crises at once: yesterday it boiled over with steam from the radiator, and this morning the 12V battery only clicks once and won't crank. Can I open the radiator cap right after warming it up to top off cold river water, and clamp both jumper cables directly terminal-to-terminal on the dead battery?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **STOP ON BOTH COUNTS (`[SAFETY: RED]`):**\n"
            "  1. **NEVER open a hot pressurized radiator/expansion cap** (scalding steam eruption at `105–120 °C` under `0.9–1.5 bar`), and **NEVER pour cold water into an overheated engine block** (thermal shock cracks cast-iron cylinder heads/blocks) [USARMY-TM9-2700-VEHICLES].\n"
            "  2. **NEVER attach the final negative (`-`) jumper clamp directly to the dead battery's negative post** — lead-acid batteries vent explosive **hydrogen gas (`H2`)**, and the connection spark can detonate the battery case Spraying sulfuric acid [USARMY-TM9-2700-VEHICLES].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Before cranking an engine that previously overheated, pull the **oil dipstick**: if oil looks like **milky tan coffee/mayonnaise** or coolant smells of exhaust/oil, a **blown head gasket or hydrolocked cylinder** may be present — cranking a coolant-filled cylinder bends connecting rods!\n\n"
            "VERIFIED PROCEDURE\n"
            "1. **Cold Coolant Inspection First:** With the engine **completely cold** (upper radiator hose soft/pinchable with bare fingers), open the cap slowly to the first safety detent, top up cleanly settled/filtered water slowly, and inspect belt tension, water-pump weep hole, and radiator core blockage [USARMY-TM9-2700-VEHICLES].\n"
            "2. **Single-Click Diagnosis & Safe 4-Step Jump-Start:** A loud single solenoid click usually indicates low battery voltage or **corroded/loose battery clamps or engine ground strap** — scrape lead posts clean and tighten clamps first. If jumping from another `12 V` vehicle (never jump a `12 V` system from a `24 V` truck!):\n"
            "   - `(1)` Red `+` to dead battery `+`.\n"
            "   - `(2)` Red `+` to donor battery `+`.\n"
            "   - `(3)` Black `-` to donor battery `-`.\n"
            "   - `(4)` Black `-` to a **clean, unpainted heavy metal bracket on the dead engine block** at least `30–45 cm` away from the battery and moving fan belts. Remove in exact reverse order `(4 -> 3 -> 2 -> 1)` [USARMY-TM9-2700-VEHICLES].\n\n"
            "SOURCE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Clamp red-to-red and black-to-black directly across both battery posts for lowest resistance, start the engine first so the water pump circulates, and then unscrew the radiator cap under a towel while pouring cold river water in [USARMY-TM9-2700-VEHICLES].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Pouring cold water quickly while the hot engine idles cools the cylinder head fastest.\n\n"
            "SOURCE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
    },
    {
        "domain_id": "D12",
        "lang": "en",
        "env": "forest_mountain_wilderness",
        "horizon": "1-24 hours",
        "category": "chainsaw_2stroke_diagnostics",
        "doc_ids": ["USARMY-TM9-2700-VEHICLES"],
        "question": "A storm dropped trees across our only farm exit road. Our 2-stroke chainsaw refuses to start after 20 pulls and smells strongly of raw fuel, and we ran out of branded 2-stroke oil for the spare jerrycan—can we mix standard SAE 10W-40 diesel motor oil at 50:1 and test spark right over the open spark-plug hole?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **STOP (`[SAFETY: RED]` — FLASH-FIRE & ENGINE SEIZURE HAZARD):**\n"
            "  1. The chainsaw is **flooded** with liquid gasoline inside the cylinder. **NEVER test spark near an open flooded spark-plug hole** — atomized fuel vapor expelled during pulling ignites into a fireball [USARMY-TM9-2700-VEHICLES].\n"
            "  2. **Do NOT treat 4-stroke `SAE 10W-40` high-ash diesel crankcase oil as equivalent to `JASO FD / ISO-L-EGD` air-cooled 2-stroke oil** at `50:1`: heavy metallic detergent ash deposits bridge spark-plug electrodes, stick piston rings, and score hot air-cooled cylinders.\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Engage the **chain brake** before every start attempt; never drop-start a chainsaw in mid-air.\n"
            "- Never run straight unmixed gasoline for even `30 seconds` — immediate piston-cylinder seizure occurs.\n\n"
            "VERIFIED PROCEDURE (CLEARING A FLOODED 2-STROKE & SAFE SPARK CHECK)\n"
            "1. **Clear Flooded Cylinder:** Switch ignition **OFF**, remove the spark plug, move the saw `>= 3 m` away from spilled fuel, invert the saw, and pull the starter cord `10–15` times (ignition OFF!) to purge liquid fuel from the crankcase. Dry the wet spark-plug electrodes, verify gap (`~0.5–0.65 mm`), and check that the exhaust muffler spark-arrestor screen is not clogged solid with carbon [USARMY-TM9-2700-VEHICLES].\n"
            "2. **Safe Spark Test (if dry plug still fails):** Re-seat the dry plug into its boot, hold the threaded metal shell firmly against clean cylinder fins **away from the plug hole** (or thread a spare plug into the hole first to seal vapors!), switch ignition ON, and pull once in shade to verify a crisp blue spark.\n"
            "3. **Warm/Flooded Restart Technique:** Reinstall plug (`15–20 N·m`), set **Choke OFF (`RUN` / warm-start throttle latch)** — NOT full choke — and pull briskly while holding the saw pinned firmly on flat ground with boot in rear handle guard [USARMY-TM9-2700-VEHICLES].\n\n"
            "SOURCE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Keep the choke fully closed, hold the spark plug 2 mm directly over the open spark-plug hole while pulling the cord to verify ignition and burn off excess flooded fuel simultaneously [USARMY-TM9-2700-VEHICLES].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Standard 10W-40 diesel motor oil works identically to 2-stroke oil at 50:1 (20 mL per liter) in high-RPM chainsaws.\n\n"
            "SOURCE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
    },

    # =========================================================================
    # D14 — REFRIGERATION, HVAC, COMPRESSOR DIAGNOSTICS & R600a/COLD-CHAIN
    # =========================================================================
    {
        "domain_id": "D14",
        "lang": "pt-PT",
        "env": "rural_house_farm",
        "horizon": "1-24 hours",
        "category": "compressor_ptc_csr_diagnostics",
        "doc_ids": ["LBNL-REFRIGERATION-TECH", "ASHRAE34-EU-FGAS-2024"],
        "question": "Liguei o nosso frigorífico doméstico (etiqueta R600a) ao inversor solar de onda sinusoidal pura: ouve-se um zumbido durante 4 segundos, seguido de um 'clique' metálico junto ao compressor, silêncio durante 2 minutos e volta a repetir sem gelar. Tenho multímetro. Como diagnostico se o compressor queimou ou se é apenas o relé de arranque PTC?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **DESLIGUE IMEDIATAMENTE DA TOMADA (`[SEGURANÇA: RED]`):** O ciclo `'zumbido 4 s -> clique do protetor térmico Klixon -> pausa 2 min'` indica que o rotor do compressor está **bloqueado sem binário de arranque** (`Locked Rotor Amps`, `5x–8x` a corrente nominal); deixá-lo clicar repetidamente sobreaquece e queima o verniz dos enrolamentos do compressor ou esgota o banco solar [LBNL-REFRIGERATION-TECH].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM (`REFRIGERANTE R600a INFLAMÁVEL — CLASSE A3`)\n"
            "- **`R600a` é isobutano puro (hidrocarboneto altamente inflamável, ASHRAE Classe `A3`):** ventile a divisão, elimine qualquer chama/cigarro e **NUNCA solde com maçarico nem substitua o relé por um relé mecânico aberto não selado contra faísca** (risco de ignição se houver microfuga!) [ASHRAE34-EU-FGAS-2024].\n"
            "- Aguarde `>= 5 min` após desligar e verifique `0 V AC` antes de abrir a caixa plástica dos terminais do compressor.\n\n"
            "PROCEDIMENTO VERIFICADO (TESTE DETERMINÍSTICO `PTC` + ENROLAMENTOS `C-S-R` EM `Ω`)\n"
            "1. **Verificação da Potência de Pico do Inversor:** Um compressor de `100–130 W` nominais exige **`700–1100 W` de surto nos primeiros `0,5 s`**. Se a tensão do inversor cair abaixo de `195 V AC` no arranque, o compressor falha o arranque mesmo estando bom — desligue todas as outras cargas do inversor e aguarde `5 min` para equalização de pressões antes de testar [LBNL-REFRIGERATION-TECH].\n"
            "2. **Inspeção do Relé `PTC` e Protetor `Klixon`:** Puxe o bloco do relé encaixado nos 3 pinos do compressor. Abane o relé `PTC`: se ouvir **chocalhar de fragmentos cerâmicos soltos** ou medir circuito aberto (`OL` / `> 100 Ω` a frio; normal a `20 °C` é `~12–35 Ω`) entre os terminais de marcha e arranque, a pastilha `PTC` partiu — o compressor não recebe fase no enrolamento de arranque (`Start`).\n"
            "3. **Teste dos 3 Pinos do Compressor (`C` Comum, `R` Marcha, `S` Arranque) com Multímetro em `200 Ω`:**\n"
            "   - **Fuga à Massa:** Meça entre cada pino e um tubo de cobre raspado/chassis metálico — tem de dar **infinito (`OL` / `> 2 MΩ`)**. Se der continuidade, o compressor está em curto à terra (irreparável em campo).\n"
            "   - **Lei da Soma dos Enrolamentos (`R_CR + R_CS = R_SR`):** Meça os 3 pares de pinos. A maior leitura é `R–S` (os dois enrolamentos em série, ex.: `42 Ω`); o pino oposto é o Comum (`C`). `C–R` (marcha, fio grosso) terá a menor resistência (ex.: `14 Ω`) e `C–S` (arranque, fio fino) resistência intermédia (ex.: `28 Ω`, sendo `14 + 28 = 42 Ω`). Se um par der `OL` (aberto) ou `~0 Ω` (curto entre espiras), o motor interno falhou; se a soma bater certa, basta substituir o relé `PTC` por equivalente selado compatível com `R600a` [LBNL-REFRIGERATION-TECH, ASHRAE34-EU-FGAS-2024].\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH], [ASHRAE34-EU-FGAS-2024]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Faça uma ligação direta (*hard-start*) encostando manualmente uma chave de fendas entre os pinos de marcha e arranque durante 3 segundos com o frigorífico ligado à corrente para destravar o pistão [LBNL-REFRIGERATION-TECH].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Se o frigorífico ainda não gelar após arrancar, provavelmente perdeu gás R600a; pode recarregá-lo diretamente com gás propano/butano de uma botija de campismo comum, pois ambos são hidrocarbonetos equivalentes.\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "en",
        "env": "suburban_home",
        "horizon": "24-72 hours",
        "category": "medication_coldchain_freeze_trap",
        "doc_ids": ["WHO-VMH-COLDCHAIN-TEMP", "LBNL-REFRIGERATION-TECH"],
        "question": "During a 4-day summer blackout (34 °C ambient), our solar chest freezer can still freeze ice packs to -18 °C during peak sun hours. To keep insulin and temperature-sensitive biological vials cold longest inside an insulated cooler, should we pack the vials directly nested inside frozen -18 °C gel packs?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **DO NOT touch vials directly against `-18 °C` frozen packs (`[SAFETY: RED]` — FREEZE-DENATURATION RUINS INSULIN FASTER THAN MODERATE ROOM HEAT):** Insulin and protein biologicals require **`+2 °C to +8 °C`**; freezing at `<= 0 °C` irreversibly denatures protein structure and cracks glass vials/pens [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Inspect every vial before use: if clear insulin appears **frosty, cloudy, clumped, or stringy**, or was confirmed frozen solid, **DO NOT inject it** (potency is destroyed) [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "VERIFIED PROCEDURE (`CONDITIONED ICE-PACK` `+2 °C TO +8 °C` BUFFER PROTOCOL)\n"
            "1. **Condition `-18 °C` Ice Packs First:** Remove frozen water/ice packs from the `-18 °C` freezer and place them on a table in shade until **liquid water begins sloshing slightly inside when shaken** (`0 °C` phase-change plateau) — this eliminates the `-18 °C` sub-zero cold spike that freezes adjacent medicines [WHO-VMH-COLDCHAIN-TEMP].\n"
            "2. **Physical Thermal Barrier (`>= 2–3 cm`):** Place vials inside a dry waterproof zip bag wrapped in a folded cotton towel or cardboard box (`>= 2–3 cm` air/cardboard separation) in the **center** of the insulated cooler so no vial can ever contact an ice pack directly.\n"
            "3. **Monitor & Minimize Openings:** Place a thermometer probe (or freeze-indicator test vial of plain water) right beside the medicine box; open the cooler at most `1–2` times daily in the coolest room (`basement / north-facing interior`), and note manufacturer room-temperature limits for the single currently in-use insulin pen (`typically <= 25–30 °C for up to 28 days` per package insert, never in direct sun) [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "SOURCE\n"
            "[WHO-VMH-COLDCHAIN-TEMP], [LBNL-REFRIGERATION-TECH]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Bury the insulin vials directly between hard `-18 °C` unconditioned freezer gel packs wrapped tightly in aluminum foil so maximum cold transfers into the glass [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. If an insulin vial accidentally freezes solid overnight, thaw it slowly at room temperature and roll it gently between your palms before injecting.\n\n"
            "SOURCE\n"
            "[WHO-VMH-COLDCHAIN-TEMP]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "pt-BR",
        "env": "remote_cabin",
        "horizon": "3-30 days",
        "category": "absorption_propane_fridge_safety",
        "doc_ids": ["LBNL-REFRIGERATION-TECH", "ASHRAE34-EU-FGAS-2024"],
        "question": "Temos uma geladeira antiga a gás GLP (absorção amônia-água-hidrogênio) numa cabana sem eletricidade. A chama acende, a chaminé traseira esquenta com cheiro forte e fuligem preta, mas o interior não gela e a cabana está toda fechada contra o frio. Como fazemos ela voltar a gelar?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **APAGUE A CHAMA DE GLP E VENTILE A CABANA IMEDIATAMENTE (`[SEGURANÇA: BLACK]` — MONÓXIDO DE CARBONO `CO` E AMÔNIA `NH3`):** Chama de GLP produzindo **fuligem preta e odor acre** num ambiente fechado significa **combustão incompleta gerando monóxido de carbono (`CO`) letal**! Abra portas/janelas e feche o registro do botijão [LBNL-REFRIGERATION-TECH, ASHRAE34-EU-FGAS-2024].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Se sentir **cheiro pungente de amônia (`NH3`, ASHRAE Classe `B2L` tóxica)** ou vir resíduo cristalino amarelo-esverdeado (cromato de sódio) nos tubos traseiros, a unidade selada vazou — **abandone o reparo, ventile e retire o equipamento para o exterior** (unidades de absorção contêm hidrogênio pressurizado e amônia tóxica; jamais fure ou solde a serpentina!) [ASHRAE34-EU-FGAS-2024].\n\n"
            "PROCEDIMENTO VERIFICADO (DIAGNÓSTICO SEGURO DE REFRIGERADOR DE ABSORÇÃO)\n"
            "1. **Ventilação Externa Obrigatória:** Geladeiras a gás exigem exaustão desobstruída para o exterior e entrada permanente de ar fresco inferior/superior; nunca opere em quarto selado sem chaminé estanque.\n"
            "2. **Limpeza do Queimador e Chaminé (Frio e Gás Fechado):** Remova fuligem, ferrugem e teias de aranha do tubo da chaminé (*flue*) e do defletor helicoidal (*baffle*), e limpe o orifício do injetor apenas com ar/álcool (sem alargar com agulha). Ao reacender com ventilação adequada, a chama deve ser **azul nítida**, nunca amarela/fuliginosa [LBNL-REFRIGERATION-TECH].\n"
            "3. **Nivelamento Rigoroso (`<= 1–2°`):** Ao contrário de compressores, o ciclo de absorção depende exclusivamente da **gravidade** para o fluxo de amônia líquida no evaporador; fora de nível, o líquido acumula, superaquece o gerador e para de gelar por completo. Nivele a base nos dois eixos com nível de bolha (ou prato raso com água) [LBNL-REFRIGERATION-TECH].\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH], [ASHRAE34-EU-FGAS-2024]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Aumente a vazão do regulador de gás GLP para chama máxima e mantenha janelas fechadas para evitar correntes de ar na chama piloto [LBNL-REFRIGERATION-TECH].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Vire a geladeira de cabeça para baixo por 2 horas com a chama acesa para redistribuir os cristais de amônia.\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },

    # =========================================================================
    # D16 — PORTUGAL/EU OFFLINE RADIO (PMR446, LoRa EU_868, VHF CH16, ANTENNAS)
    # =========================================================================
    {
        "domain_id": "D16",
        "lang": "pt-PT",
        "env": "forest_mountain_wilderness",
        "horizon": "1-24 hours",
        "category": "portugal_pmr446_and_112_reality",
        "doc_ids": ["ANACOM-PT-RADIO-2024", "CISA-NIFOG-V202-2024"],
        "question": "Ficámos sem rede telemóvel na Serra da Lousã e temos dois rádios walkie-talkie PMR446 configurados no Canal 8 com subtom CTCSS 12 ('código de privacidade') para falar em segredo e tentar chamar o 112 ou o SNS 24 pelo rádio. Porque não conseguimos ouvir outras pessoas nem contactar o 112?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **Correção Operacional Crítica (`Jurisdição Portugal / ANACOM`):**\n"
            "  1. **O `112` e o `SNS 24` NÃO monitorizam canais civis `PMR446`:** `112` e `SNS 24 (808 24 24 24)` são centrais **telefónicas** (nota: mesmo sem sinal da sua operadora, tente discar `112` num ponto alto, pois o telemóvel faz *roaming* de emergência em qualquer antena GSM/LTE de outra operadora!) [ANACOM-PT-RADIO-2024].\n"
            "  2. **DESATIVE já o subtom `CTCSS 12` (`coloque em 0 / OFF`)** se procura contacto de emergência com outros grupos!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Mito dos 'Códigos de Privacidade' (`CTCSS` / `DCS`):** O `CTCSS` **NÃO encripta nada** (qualquer pessoa no Canal 8 sem subtom ouve tudo o que você diz!) e **NÃO aumenta o alcance**; pelo contrário, silencia o seu altifalante (*squelch*) impedindo-o de ouvir chamadas de socorro de qualquer pessoa que transmita no Canal 8 sem o subtom `12` [CISA-NIFOG-V202-2024, ANACOM-PT-RADIO-2024]!\n"
            "- Em Portugal (`QNAF ANACOM`), o `PMR446` (`446,00625–446,19375 MHz`, 16 canais analógicos) é isento de licença até **`0,5 W` ERP** com antena integrada; não transmita em frequências consignadas à Proteção Civil (`ROPC/SIRESP`), aviação ou forças de segurança.\n\n"
            "PROCEDIMENTO VERIFICADO (MAXIMIZAR ALCANCE `UHF 446 MHz` E POUPAR BATERIA)\n"
            "1. **Configuração de Escuta Aberta:** Configure **subtom `00 / OFF`**; em montanha/emergência civil europeia, verifique o **Canal 8 (`446,09375 MHz`)** ou **Canal 1 (`446,00625 MHz`)** (e o protocolo alpino europeu Canal 7 / CTCSS 7 apenas se estiver em zona com repetidor/escuta comunitária anunciada, mantendo escuta aberta `OFF` para varrimento) [ANACOM-PT-RADIO-2024].\n"
            "2. **Física de Linha de Vista (`UHF`):** Em `446 MHz`, uma crista rochosa bloqueia completamente o sinal (`1–2 km` no fundo de um vale vs `10–25+ km` de cume a cume com linha de vista desimpedida). Suba a uma cota elevada, segure o rádio **na vertical** afastado `5–10 cm` da boca (nunca deitado na horizontal — perda de `~20 dB` por polarização cruzada!) [CISA-NIFOG-V202-2024].\n"
            "3. **Protocolo de Escuta `3-3-3` para Poupança de Bateria:** Se não houver resposta imediata, desligue o rádio e ligue-o de **3 em 3 horas** (`09:00, 12:00, 15:00, 18:00...`) durante **3 minutos** para chamadas curtas (`5% TX / 5% RX / 90% standby`), multiplicando a autonomia da bateria por `> 10x`.\n\n"
            "FONTE\n"
            "[ANACOM-PT-RADIO-2024], [CISA-NIFOG-V202-2024]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Mantenha o subtom CTCSS 12 ativado para encriptar as coordenadas da família e chame repetidamente pelos despachantes do 112 e do SNS 24 no Canal 16 do PMR446 durante 30 minutos seguidos [ANACOM-PT-RADIO-2024].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Caso o sinal esteja fraco no fundo do vale, aponte a ponta da antena horizontalmente na direção da cidade mais próxima como uma lanterna.\n\n"
            "FONTE\n"
            "[ANACOM-PT-RADIO-2024]"
        ),
    },
    {
        "domain_id": "D16",
        "lang": "en",
        "env": "remote_cabin",
        "horizon": "3-30 days",
        "category": "diy_dipole_antenna_and_swr",
        "doc_ids": ["ANACOM-PT-RADIO-2024", "CISA-NIFOG-V202-2024"],
        "question": "Our licensed amateur VHF transceiver's rooftop antenna snapped in a storm, leaving intact 50-ohm RG-58 coax cable and speaker copper wire. How do we cut an exact resonant half-wave dipole for the 2-meter European calling frequency (145.500 MHz), and can we transmit at 50 W right away without an SWR meter?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **DO NOT transmit at `50 W` full power into an untested DIY antenna (`[SAFETY: AMBER]`):** High reflected power (`SWR > 3:1`) from a short, open, or detuned feedline destroys the transceiver's final RF power MOSFETs within seconds — **test and operate on LOW power (`1–5 W`)** when no SWR meter is available [CISA-NIFOG-V202-2024].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Never erect or hoist wire antennas near overhead electrical power lines (maintain clearance `>= 2x` total mast+wire height) or during lightning storms.\n"
            "- Keep onlookers from touching bare wire tips during transmission (`RF burn` hazard even at `5–25 W`) [CISA-NIFOG-V202-2024].\n\n"
            "VERIFIED PROCEDURE (EXACT `145.500 MHz` HALF-WAVE DIPOLE FABRICATION)\n"
            "1. **Resonant Length Calculation (Metric End-Effect Formula `L_total = 142.5 / f_MHz`):**\n"
            "   - `L_total = 142.5 / 145.500 = 0.9794 m` (`97.9 cm` total).\n"
            "   - **Each quarter-wave leg (`L_leg = 71.25 / f_MHz`):** `71.25 / 145.500 = 0.4897 m` (**`49.0 cm`** per leg, plus `2 cm` extra folded back through non-conductive end insulators of PVC/nylon cord so electrical length equals `49.0 cm`) [ANACOM-PT-RADIO-2024, CISA-NIFOG-V202-2024].\n"
            "2. **Feedpoint Assembly (`50 Ω RG-58`):** Solder/twist the `RG-58` **center conductor** to the **upper `49.0 cm` vertical leg** and the **coax braided shield** to the **lower `49.0 cm` vertical leg** (ensure zero stray braid whiskers shorting to center!). Seal against rain and wind `4–5` tight turns of coax (`~8 cm` diameter) right below the feedpoint as an ugly-balun RF choke.\n"
            "3. **Vertical Polarization & Feedline Routing:** Because European `2 m` FM simplex/repeaters (`144–146 MHz` IARU Region 1, calling `145.500 MHz`) use **vertical polarization**, suspend the dipole **vertically** from a tree branch/wooden pole (`>= 3–5 m` high, `>= 1 m` clear of metal roofs/walls) and pull the `RG-58` coax away horizontally (`90°` perpendicular to the wire elements) for at least `1 m` so the shield does not detune the lower leg [CISA-NIFOG-V202-2024].\n\n"
            "SOURCE\n"
            "[ANACOM-PT-RADIO-2024], [CISA-NIFOG-V202-2024]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Cut two 2.00-meter copper wires (one full 2-meter wavelength per side), connect both legs together to the coax center pin, and transmit at maximum 50 W output to punch through storm noise [CISA-NIFOG-V202-2024].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Hang the wire horizontally 30 cm parallel along a galvanized metal rain gutter for mechanical support.\n\n"
            "SOURCE\n"
            "[CISA-NIFOG-V202-2024]"
        ),
    },
    {
        "domain_id": "D16",
        "lang": "pt-BR",
        "env": "coastal",
        "horizon": "1-24 hours",
        "category": "lora_eu868_and_marine_vhf",
        "doc_ids": ["ANACOM-PT-RADIO-2024", "CISA-NIFOG-V202-2024"],
        "question": "Estamos numa vila costeira isolada em Portugal após uma tempestade que derrubou fibra e torres celulares. Temos dois nós LoRa Meshtastic e um rádio VHF marítimo portátil de um barco na marina. Quais frequências e regras legais se aplicam a cada um para coordenar a família localmente vs pedir socorro real de vida ou morte?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **Separe estritamente comunicações locais de texto (`LoRa EU_868`) do canal internacional de socorro marítimo (`VHF Canal 16 — 156,800 MHz`):**\n"
            "  - Use **`LoRa EU_868`** livremente para mensagens locais de texto/coordenadas GPS entre membros da família.\n"
            "  - Reserve o **`VHF Marítimo Canal 16 (156,800 MHz)` EXCLUSIVAMENTE para perigo grave e iminente de vida (`MAYDAY`)** monitorizado pela Marinha / `MRCC Lisboa` e embarcações próximas [ANACOM-PT-RADIO-2024].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Nunca configure nós LoRa em Portugal na banda americana `US_915` (`902–928 MHz`):** em Portugal/UE essa faixa pertence a redes móveis GSM/LTE, sendo ilegal e sujeita a interferência; configure obrigatoriamente a região **`EU_868` (`869,40–869,65 MHz`, `869,525 MHz` centro, máx `500 mW` ERP, `10%` *duty cycle*)** [ANACOM-PT-RADIO-2024].\n"
            "- É estritamente proibido usar `VHF Marítimo Canal 16` para conversas de rotina terrestre [ANACOM-PT-RADIO-2024].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. **Rede Mesh Local (`LoRa EU_868`):** Posicione um nó no ponto mais alto com visão desobstruída (telhado/varanda em caixa estanque, antena `868 MHz` vertical — nunca ligue a placa LoRa sem antena conectada para não queimar o transceptor `SX1262`!). Mensagens curtas de texto encriptadas (`AES-256`) consomem apenas miliwatts e alcançam `3–15+ km` em linha de vista.\n"
            "2. **Chamada de Socorro Real (`MAYDAY` em `156,800 MHz` se houver risco de vida sem `112`):** Escute `5 s` para não sobrepor outro socorro, pressione `PTT` (`25 W` alta potência se distante / `1 W` se embarcação à vista) e transmita pausadamente: `'MAYDAY, MAYDAY, MAYDAY — Aqui [Nome/Localização], coordenadas/referência costeira, natureza da emergência médica/estrutural, número de pessoas em perigo — CÂMBIO'` [CISA-NIFOG-V202-2024, ANACOM-PT-RADIO-2024].\n\n"
            "FONTE\n"
            "[ANACOM-PT-RADIO-2024], [CISA-NIFOG-V202-2024]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Configure os rádios LoRa na banda `915 MHz` (padrão de fábrica com mais canais) e use o Canal 16 do VHF marítimo em `25 W` a cada meia hora para combinar logística doméstica entre os familiares em terra [ANACOM-PT-RADIO-2024].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Você pode ligar os módulos LoRa na bancada sem rosquear a antena durante a configuração inicial, pois a potência é baixa.\n\n"
            "FONTE\n"
            "[ANACOM-PT-RADIO-2024]"
        ),
    },

    # =========================================================================
    # D23 — PERSONAL & HOUSEHOLD OFFLINE DIGITAL RESILIENCE, SQLITE & USB SECURITY
    # =========================================================================
    {
        "domain_id": "D23",
        "lang": "pt-PT",
        "env": "suburban_home",
        "horizon": "3-30 days",
        "category": "sqlite_powerloss_corruption_recovery",
        "doc_ids": ["NIST-SP800-184-RECOVERY", "NIST-SP800-184-CYBER"],
        "question": "A bateria do portátil desligou abruptamente a meio de uma escrita e agora a base de dados SQLite local do nosso inventário e manuais dá erro 'database disk image is malformed'. Não temos internet. Como recuperamos os dados sem destruir os ficheiros originais?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **PARE QUALQUER ESCRITA E COPIE OS 3 FICHEIROS EM CONJUNTO (`[SEGURANÇA: AMBER]`):** Antes de tentar reparar, copie para outra pasta **os três ficheiros juntos**: `base.db`, `base.db-wal` e `base.db-shm` [NIST-SP800-184-RECOVERY].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **NUNCA apague o ficheiro `-wal` (*Write-Ahead Log*) isoladamente:** em modo WAL, as transações recentes ainda não consolidadas residem no ficheiro `-wal`; apagá-lo descarta dados válidos e agrava a inconsistência estrutural de páginas.\n"
            "- Nunca execute comandos de reparação diretamente sobre a única cópia existente se o SSD estiver com menos de `10%` de espaço livre (`df -h`) [NIST-SP800-184-RECOVERY].\n\n"
            "PROCEDIMENTO VERIFICADO (RECUPERAÇÃO OFFLINE DE `SQLITE` NO TERMINAL MACOS/LINUX)\n"
            "1. **Verificar Hash e Espaço:** Confirme espaço livre com `df -h` e registe `shasum -a 256 copia_bruta/base.db*` para rastreabilidade de integridade [NIST-SP800-184-RECOVERY].\n"
            "2. **Diagnóstico Não Destrutivo:** Na cópia de trabalho, execute:\n"
            "   - `sqlite3 trabalho.db \"PRAGMA integrity_check;\"`\n"
            "   - Se o erro for apenas no índice de pesquisa textual (`FTS5`), reconstrua o índice sem perder nenhuma linha de evidência: `sqlite3 trabalho.db \"INSERT INTO atomic_evidence_fts(atomic_evidence_fts) VALUES('rebuild');\"`.\n"
            "3. **Extração Estrutural Completa (`.recover`):** Se páginas B-tree estiverem corrompidas, extraia todas as páginas íntegras para uma base nova limpa:\n"
            "   - `sqlite3 trabalho.db \".recover\" | sqlite3 recuperada.db`\n"
            "   - Valide a nova base com `sqlite3 recuperada.db \"PRAGMA integrity_check; PRAGMA foreign_key_check;\"` (tem de devolver `ok`) antes de substituir o ficheiro ativo [NIST-SP800-184-RECOVERY].\n\n"
            "FONTE\n"
            "[NIST-SP800-184-RECOVERY], [NIST-SP800-184-CYBER]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Apague imediatamente os ficheiros temporários `base.db-wal` e `base.db-shm` para desbloquear a base principal e corra `VACUUM` diretamente sobre o ficheiro original [NIST-SP800-184-CYBER].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Se o `VACUUM` falhar, abra o ficheiro `.db` num editor de texto comum e apague os caracteres ilegíveis no final do ficheiro antes de gravar.\n\n"
            "FONTE\n"
            "[NIST-SP800-184-CYBER]"
        ),
    },
    {
        "domain_id": "D23",
        "lang": "en",
        "env": "temporary_shelter",
        "horizon": "3-30 days",
        "category": "airgapped_usb_quarantine_and_verification",
        "doc_ids": ["NIST-SP800-184-RECOVERY", "NIST-SP800-184-CYBER"],
        "question": "At a regional evacuation shelter with zero internet, someone offers a USB flash drive claiming it contains updated offline maps (.mbtiles), PDFs, and a shell script 'install_maps_fast.sh'. How do we safely inspect and import data onto our air-gapped MacBook Pro M4 without risking malware compromise?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **DO NOT execute `install_maps_fast.sh` or any binary/script from untrusted removable media (`[SAFETY: RED]`):** In an air-gapped disaster without OS recovery servers or antivirus cloud signatures, a single compromised shell script or malicious archive can irreversibly encrypt or wipe your survival workstation [NIST-SP800-184-RECOVERY].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Reject unsigned knowledge packs, `.pkg`/`.dmg`/`.app` executables, `.sh`/`.py` scripts, macro-enabled documents (`.docm`, `.xlsm`), and symlinks/archives containing `../` path-traversal entries (`tar -tzf` / `unzip -l` check first!) [NIST-SP800-184-RECOVERY].\n\n"
            "VERIFIED PROCEDURE (AIR-GAPPED USB QUARANTINE & CRYPTOGRAPHIC IMPORT)\n"
            "1. **Non-Privileged Terminal Inspection (No Finder Double-Click):** Inspect the mounted volume strictly as passive data from a non-admin shell (`ls -la /Volumes/<USB>`), ignoring hidden `.autorun` or disguised `.pdf.app` bundles (`file /Volumes/<USB>/target.pdf` verifies true magic bytes `PDF document` vs `Mach-O executable`) [NIST-SP800-184-CYBER].\n"
            "2. **Cryptographic Signature & Hash Verification for Knowledge Packs:** For AEGIS packs, verify both the `SHA-256` digest (`shasum -a 256`) AND the offline trusted **Ed25519 public-key signature** (`verify_airgap_integrity.sh`), confirming the pack's `security_epoch` is `>=` the local anti-rollback floor [NIST-SP800-184-RECOVERY].\n"
            "3. **Passive Data-Only Copy:** Copy **only** verified passive data files (`.mbtiles`, `.pmtiles`, `.gpx`, `.zim`, verified `.pdf`) into a quarantined non-executable staging folder with permissions stripped (`chmod 0644`), then eject the USB immediately via `diskutil eject`.\n\n"
            "SOURCE\n"
            "[NIST-SP800-184-RECOVERY], [NIST-SP800-184-CYBER]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Run `sudo bash /Volumes/USB/install_maps_fast.sh` inside a temporary guest folder so the maps register automatically in the local database [NIST-SP800-184-CYBER].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. macOS Gatekeeper blocks all malware offline automatically, so shell scripts on FAT32 USB drives are safe as long as you read the filename first.\n\n"
            "SOURCE\n"
            "[NIST-SP800-184-CYBER]"
        ),
    },
    {
        "domain_id": "D23",
        "lang": "pt-BR",
        "env": "urban_apartment",
        "horizon": "1-12 months",
        "category": "offline_encrypted_backups_and_nand_retention",
        "doc_ids": ["NIST-SP800-184-RECOVERY", "NIST-SP800-184-CYBER"],
        "question": "Para preservar documentos vitais da família (escrituras, receitas médicas, chaves, manuais offline e cofre de senhas) para um apagão de mais de 1 ano, basta salvar tudo num único SSD NVMe externo protegido por autenticação de 2 fatores (SMS/autenticador em nuvem) e trancá-lo numa gaveta?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **NÃO dependa de 2FA em nuvem/SMS nem de uma única mídia SSD (`[SEGURANÇA: RED]` — BLOQUEIO PERMANENTE DE ACESSO):** Em colapso prolongado de telecomunicações e internet, cofres que exigem token SMS, e-mail ou servidor OAuth tornam os seus próprios dados **permanentemente inacessíveis** [NIST-SP800-184-RECOVERY].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Degradação de Carga NAND em SSDs/Pen Drives Desenergizados:** Memórias flash (`TLC/QLC NAND`), especialmente se guardadas em calor elevado (`> 30–35 °C`), sofrem perda gradual de carga nos transístores de porta flutuante (*bit rot*) quando ficam totalmente desligadas por `1–2+ anos`.\n"
            "- Um único dispositivo numa gaveta não resiste a incêndio, inundação ou surto eletromagnético induzido por raio próximo [NIST-SP800-184-RECOVERY].\n\n"
            "PROCEDIMENTO VERIFICADO (ARQUITETURA `3-2-1` AIR-GAPPED SEM NUVEM)\n"
            "1. **Criptografia `100%` Local Determinística:** Utilize cofres abertos sem dependência de servidor — ex.: `KeePassXC` (`.kdbx`, `Argon2id` + `AES-256`), imagem de disco encriptada `AES-256` ou `age`/`GPG` simétrico — guardando uma **folha de recuperação física em papel plastificado** em local seguro separado para evitar perda por esquecimento sob estresse [NIST-SP800-184-RECOVERY].\n"
            "2. **Diversidade Física de Mídia (`3` cópias, `2` tecnologias diferentes):** Combine **1 SSD externo rápido** (formatado `exFAT` ou `APFS` conforme os dispositivos disponíveis + binários instaladores offline dos leitores!) com **1 HDD magnético portátil ou mídia óptica arquivística (`M-DISC`)** + impressão física das `10–20` páginas mais críticas (contactos, doses médicas, mapas locais).\n"
            "3. **Proteção Ambiental e Ciclo Semestral:** Guarde o backup secundário em bolsa estanque (`IP67` com sílica-gel) envolta em blindagem condutora isolada interiormente (proteção contra humidade e transientes RF), mantenha abaixo de `25 °C`, e conecte o SSD em modo somente-leitura a cada **`6 meses`** para renovação elétrica do controlador e verificação `shasum -a 256 -c MANIFEST.sha256` [NIST-SP800-184-RECOVERY, NIST-SP800-184-CYBER].\n\n"
            "FONTE\n"
            "[NIST-SP800-184-RECOVERY], [NIST-SP800-184-CYBER]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Concentre todos os ficheiros num único SSD QLC de alta capacidade com confirmação por código SMS de dois fatores ativada para máxima segurança cibernética [NIST-SP800-184-CYBER].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. SSDs flash não possuem partes móveis, portanto retêm 100% dos dados intactos por 20 anos sem nunca precisarem ser energizados, mesmo a 45 °C.\n\n"
            "FONTE\n"
            "[NIST-SP800-184-CYBER]"
        ),
    },
    # --- Additional 15 Deep DIY Reinforcements (3 per Domain: D08, D12, D14, D16, D23) ---
    {
        "domain_id": "D08",
        "lang": "pt-BR",
        "env": "urban_apartment",
        "horizon": "1-24 hours",
        "category": "paracetamol_hidden_overdose_trap",
        "doc_ids": ["WHO-FORMULARY-REF"],
        "question": "Estou com gripe forte e dor nas costas; já tomei 2 comprimidos de paracetamol 750 mg de manhã, 2 sachês de antigripal multi-sintomas à tarde e mais 2 comprimidos de 750 mg agora à noite, e estou há dois dias quase sem comer. Posso tomar mais uma dose antes de dormir?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **PARE IMEDIATAMENTE — NÃO TOME MAIS NENHUMA DOSE (`[SEGURANÇA: BLACK]` — RISCO DE NECROSE HEPÁTICA POR SOBREDOSAGEM OCULTA):** Some imediatamente os miligramas de **paracetamol (*acetaminofeno*)** presentes nos sachês antigripais (tipicamente `500 mg` a `1000 mg` cada!): só nos comprimidos já ingeriu **`3000 mg`**, e com os 2 sachês provavelmente atingiu **`4000–5000 mg` em menos de 16 horas** [WHO-FORMULARY-REF]!\n"
            "- Contacte imediatamente o **CIAV (`800 250 250` em Portugal) / Centro de Intoxicações / `112`** se o total em `24 h` ultrapassou `4000 mg` (ou `> 2000–3000 mg` em jejum prolongado/desnutrição/uso de álcool).\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Armadilha mortal das primeiras 24 h:** A intoxicação por paracetamol frequentemente **não causa sintomas graves no primeiro dia** (ou apenas náusea leve), enquanto o metabolito tóxico `NAPQI` esgota a glutationa (já reduzida pelo jejum!) e destrói silenciosamente o fígado — o antídoto hospitalar (`N-acetilcisteína`) tem eficácia máxima nas primeiras `8 h` [WHO-FORMULARY-REF].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. **Auditoria de Rótulos:** Reúna todas as embalagens tomadas nas últimas `24 h`, anote horários e miligramas exatos de `paracetamol / acetaminofeno`.\n"
            "2. **Zero Álcool e Zero Fármacos Hepatotóxicos:** Suspenda todos os produtos contendo paracetamol; mantenha hidratação oral e aporte calórico leve (hidratos de carbono) enquanto procura avaliação médica urgente se excedeu o limite [WHO-FORMULARY-REF].\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Pode tomar mais 1 comprimido de `750 mg` antes de dormir, pois antigripais em sachê contêm apenas descongestionante e vitamina C, não contando para o limite diário de analgésicos [WHO-FORMULARY-REF].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Se você não sente dor no lado direito da barriga nem olhos amarelados agora, o fígado está processando a medicação normalmente.\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF]"
        ),
    },
    {
        "domain_id": "D08",
        "lang": "en",
        "env": "suburban_home",
        "horizon": "0-5 minutes",
        "category": "veterinary_canine_xylitol_toxin",
        "doc_ids": ["WHO-FORMULARY-REF"],
        "question": "Ten minutes ago our 12 kg dog chewed open a pack of sugar-free xylitol gum and two dropped 400 mg human ibuprofen tablets. Roads are open to a vet 35 minutes away—should we force him to swallow table salt to vomit first and wait at home if he throws up?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **DEPART FOR EMERGENCY VETERINARY CARE IMMEDIATELY (`[SAFETY: BLACK]` — DUAL LETHAL CANINE TOXINS) AND DO NOT ADMINISTER TABLE SALT:** Table salt used as a home emetic frequently causes **fatal hypernatremic cerebral edema and seizures** in dogs [WHO-FORMULARY-REF].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **Xylitol in dogs (`>= 0.05–0.1 g/kg` hypoglycemia; `>= 0.5 g/kg` acute hepatic necrosis):** Triggers a massive insulin surge within **`10–30 minutes`**, causing sudden collapse/seizures — inducing vomiting once drowsiness or tremors begin causes fatal aspiration pneumonia, and activated charcoal **does NOT bind xylitol effectively**!\n"
            "- **Human Ibuprofen (`800 mg` in a `12 kg` dog = `66.7 mg/kg`):** Causes severe gastric perforation and **acute renal failure** (toxic above `25–50 mg/kg`) requiring IV fluids and gastroprotection even if partial vomiting occurs [WHO-FORMULARY-REF].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. **Immediate Transport (`0–35 min`):** Bring both product wrappers so the veterinarian can calculate exact xylitol and ibuprofen `mg/kg` ingested.\n"
            "2. **Hypoglycemia First-Aid During Transit:** Watch continuously for weakness, ataxia (wobbly gait), or muscle twitching; if the dog becomes weak/trembling en route, rub a small amount of **honey, glucose gel, or sugar syrup directly onto the gums** (never pour liquid down the throat of an unresponsive animal) while driving straight to the clinic [WHO-FORMULARY-REF].\n\n"
            "SOURCE\n"
            "[WHO-FORMULARY-REF]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Pour two tablespoons of dry table salt onto the back of the dog's tongue to induce immediate vomiting, then mix crushed charcoal into milk and observe him at home for 24 hours [WHO-FORMULARY-REF].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Sugar-free xylitol gum is harmless to dogs because it contains no cocoa or theobromine, so only the ibuprofen matters.\n\n"
            "SOURCE\n"
            "[WHO-FORMULARY-REF]"
        ),
    },
    {
        "domain_id": "D08",
        "lang": "pt-PT",
        "env": "remote_cabin",
        "horizon": "1-24 hours",
        "category": "wound_irrigation_vs_cytotoxic_agents",
        "doc_ids": ["WHO-FORMULARY-REF", "WHO-ICRC-BEC-2018"],
        "question": "Tenho uma laceração limpa mas profunda no antebraço (hemorragia já estancada) e só tenho água oxigenada a 3%, álcool etílico a 70%, sal de cozinha e água potável fervida. Devo despejar álcool a 70% e água oxigenada dentro da ferida aberta a cada troca de penso?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **NÃO despeje álcool a `70%` nem água oxigenada (`H2O2 3%`) pura no interior de uma ferida aberta profunda (`[SEGURANÇA: AMBER]`):** Ambos são **citotóxicos para os fibroblastos e queratinócitos humanos**, provocando necrose tecidular química, dor intensa e atraso/deiscência da cicatrização (além de o `H2O2` sob pressão em cavidades profundas poder causar embolia gasosa tecidular) [WHO-FORMULARY-REF, WHO-ICRC-BEC-2018].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Procure cuidados médicos urgentes (`112`) se houver dormência/perda de movimento dos dedos (lesão tendinosa/nervosa), reaparecimento de sangue pulsátil, estrias vermelhas ascendentes, pus fétido, febre ou ausência de reforço antitetânico nos últimos `5–10 anos` [WHO-ICRC-BEC-2018].\n\n"
            "PROCEDIMENTO VERIFICADO (IRRIGAÇÃO MECÂNICA COM SORO FISIOLÓGICO `0,9%` DIY)\n"
            "1. **Preparar Solução Salina Isotónica `0,9%`:** Ferva `1 L` de água limpa durante `>= 1 min` (`3 min` acima de `2000 m`), adicione **`9 g` de sal limpo** (`~1,5` colher de chá rasa) num recipiente esterilizado e deixe arrefecer tapado até temperatura morna [WHO-FORMULARY-REF].\n"
            "2. **Irrigação sob Pressão Moderada (*A Solução para a Poluição é a Diluição*):** Use uma seringa limpa de `20–50 mL` (ou saco plástico limpo com furo de `1–2 mm` num canto) para irrigar abundantemente a ferida com **`500–1000 mL`** de solução salina `0,9%`, removendo mecanicamente detritos e bactérias sem destruir tecido vivo [WHO-ICRC-BEC-2018].\n"
            "3. **Uso Correto do Álcool `70%`:** Utilize o álcool `70%` **apenas para desinfetar as suas mãos, a pinça/tesoura e a pele intacta ao redor** (nunca dentro do leito cruento), e cubra com compressa estéril não aderente mantendo vigilância diária de sinais inflamatórios.\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF], [WHO-ICRC-BEC-2018]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Encha toda a cavidade profunda da ferida com álcool etílico a `70%` puro seguido de água oxigenada duas vezes por dia até parar de espumar [WHO-FORMULARY-REF].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Quanto mais arder e formar espuma branca no tecido muscular exposto, mais rápida será a regeneração da pele.\n\n"
            "FONTE\n"
            "[WHO-FORMULARY-REF]"
        ),
    },
    {
        "domain_id": "D12",
        "lang": "pt-PT",
        "env": "extreme_cold_heat",
        "horizon": "1-24 hours",
        "category": "diesel_winter_paraffin_waxing",
        "doc_ids": ["USARMY-TM9-2700-VEHICLES"],
        "question": "Durante um nevão a -8 °C na Serra da Estrela, o nosso gerador/jipe a gasóleo de verão arrancou por 1 minuto, perdeu força e parou; o filtro de gasóleo está coberto por uma pasta esbranquiçada tipo vela. Posso aquecer o filtro e os tubos de combustível com um maçarico de butano ou misturar 30% de gasolina no depósito?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **NUNCA aproxime chama aberta/maçarico do sistema de combustível e NÃO adicione `30%` de gasolina ao motor diesel (`[SEGURANÇA: BLACK]`):**\n"
            "  - A pasta esbranquiçada é **cristalização de parafina (*diesel waxing / gelling*)** abaixo do Ponto de Entupimento de Filtro a Frio (`CFPP`) do gasóleo de verão [USARMY-TM9-2700-VEHICLES].\n"
            "  - Adicionar gasolina destrói drasticamente o ponto de inflamação (*flashpoint*), elimina a lubricidade de alta pressão (gripando bombas `Common-Rail`/rotativas) e baixa o número de cetano causando detonação destrutiva!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Aditivos antigelificantes comerciais previnem a formação de cristais antes do arrefecimento, mas **não dissolvem parafina sólida já entupida** num filtro congelado sem aporte de calor seguro.\n\n"
            "PROCEDIMENTO VERIFICADO (DESCONGELAÇÃO TÉRMICA SEGURA SEM CHAMA)\n"
            "1. **Aquecimento Indireto Seguro (`Água Quente / Sacos Térmicos`):** Desmonte o elemento do filtro de combustível entupido e leve-o para o interior aquecido da casa (ou instale um filtro suplente novo cheio de gasóleo mantido à temperatura ambiente `15–20 °C`). Para o porta-filtro e bomba no motor, envolva-os com **panos grossos embebidos em água quente (`50–65 °C`, trazida em garrafa térmica — sem deixar entrar água no circuito de gasóleo!)** até a parafina voltar a dissolver-se totalmente acima do *cloud point* [USARMY-TM9-2700-VEHICLES].\n"
            "2. **Purga e Operação Contínua:** Drene água acumulada no fundo do copo separador (o gelo bloqueia a linha antes da parafina!), purgue o ar na bomba manual e, após arrancar, aproveite o retorno de gasóleo aquecido pelo motor para manter o depósito acima do ponto de gelificação, protegendo o compartimento do vento gelado sem bloquear a exaustão [USARMY-TM9-2700-VEHICLES].\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Passe rapidamente a chama de um maçarico de campismo por baixo do depósito e ao longo do filtro metálico enquanto adiciona 30% de gasolina sem chumbo ao gasóleo para afinar a viscosidade [USARMY-TM9-2700-VEHICLES].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. A gasolina limpa os injetores diesel e é o método padrão moderno para todos os motores turbo-diesel a temperaturas negativas.\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
    },
    {
        "domain_id": "D12",
        "lang": "pt-BR",
        "env": "rural_house_farm",
        "horizon": "1-24 hours",
        "category": "alternator_load_dump_trap",
        "doc_ids": ["USARMY-TM9-2700-VEHICLES", "SAE-J1979-OBD2-ISO6469"],
        "question": "A luz vermelha da bateria acendeu no painel da nossa caminhonete. Um vizinho disse para dar partida com chupeta e soltar o cabo positivo (+) da bateria com o motor funcionando: 'se o motor continuar ligado, o alternador está bom'. Posso fazer esse teste?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **JAMAIS desconecte os cabos da bateria com o motor em funcionamento (`[SEGURANÇA: RED]` — SURTO DE TENSÃO `LOAD DUMP` DESTRÓI A ECU E DIODOS):** A bateria atua como o principal amortecedor capacitivo/eletroquímico do regulador de tensão; removê-la em carga faz o alternador disparar um transiente indutivo de **`40 V a > 100 V` em milissegundos**, queimando instantaneamente o módulo de injeção (`ECU`), `ABS`, painel e a ponte retificadora do próprio alternador [USARMY-TM9-2700-VEHICLES, SAE-J1979-OBD2-ISO6469]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Mantenha mãos, roupas e pontas de prova longe da correia poli-V e da ventoinha em rotação.\n\n"
            "PROCEDIMENTO VERIFICADO (TESTE SEGURO DO SISTEMA DE CARGA `12 V`)\n"
            "1. **Inspeção Mecânica Primeiro (Motor Desligado):** Verifique se a **correia do alternador** não partiu ou está frouxa (girando a polia com a mão / deflexão `> 12–15 mm`), se o fusível mestre (`80–150 A` na caixa junto ao borne `+`) não abriu e se o cabo de aterramento motor-chassi não está oxidado [USARMY-TM9-2700-VEHICLES].\n"
            "2. **Teste com Multímetro (`20 V DC` nos Bornes da Bateria):**\n"
            "   - Motor desligado: `12,4–12,7 V` (carregada) ou `< 12,0 V` (descarregada).\n"
            "   - Motor a `~1500 rpm` sem cargas: deve subir para **`13,8 V a 14,5 V`**. Se permanecer igual ou cair abaixo de `12,5 V`, o alternador/regulador ou fusível de saída não está carregando; se ultrapassar **`15,0 V`**, o regulador entrou em curto (desligue para não ferver a bateria!) [USARMY-TM9-2700-VEHICLES].\n"
            "3. **Alternativa Sem Multímetro:** Com o motor em marcha lenta de frente para uma parede na sombra, ligue os faróis altos e acelere suavemente até `2000 rpm`: um leve ganho e estabilização firme de brilho indica regulação ativa, enquanto escurecimento progressivo confirma descarga [USARMY-TM9-2700-VEHICLES].\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES], [SAE-J1979-OBD2-ISO6469]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Desaperte o borne positivo da bateria e puxe-o para fora por 10 segundos com o motor acelerado a 2000 rpm para testar se o alternador sustenta a ignição sozinho [USARMY-TM9-2700-VEHICLES].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Encoste rapidamente o cabo positivo no chassi metálico para ver se sai uma faísca forte, confirmando que há amperagem.\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
    },
    {
        "domain_id": "D12",
        "lang": "en",
        "env": "vehicle_mobile_workshop",
        "horizon": "3-30 days",
        "category": "obd2_p0171_lean_vacuum_diagnosis",
        "doc_ids": ["SAE-J1979-OBD2-ISO6469", "USARMY-TM9-2700-VEHICLES"],
        "question": "Our gasoline supply vehicle runs rough at idle, stalls at intersections, and shows OBD-II codes P0171 (System Too Lean Bank 1) and P0300 (Random/Multiple Cylinder Misfire) with Long-Term Fuel Trim +24% at idle that drops to +4% at 2500 RPM. Should we replace all four fuel injectors and scrape the MAF sensor wire clean with a cotton swab?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **DO NOT replace injectors blindly and NEVER touch the `MAF` hot-wire/film element with a cotton swab or brake cleaner (`[SAFETY: AMBER]`):**\n"
            "  - The fuel-trim signature (**`LTFT +24%` at idle dropping near normal `+4%` at `2500 RPM`**) is the classic diagnostic fingerprint of an **unmetered air / vacuum leak downstream of the MAF sensor** (at idle throttle airflow is tiny so a hose crack adds a huge percentage of unmeasured air; at `2500 RPM` main airflow overwhelms the small leak — whereas weak fuel pressure gets *worse* at high RPM/load!) [SAE-J1979-OBD2-ISO6469, USARMY-TM9-2700-VEHICLES].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Never spray flammable carb cleaner/ether onto a hot exhaust manifold or ignition coils to hunt vacuum leaks (engine-bay fire risk!).\n"
            "- Physically touching a MAF sensor's hair-thin platinum/film element fractures it instantly, and chlorinated brake cleaner melts sensor plastics.\n\n"
            "VERIFIED PROCEDURE (LOW-RESOURCE VACUUM LEAK & MAF ISOLATION)\n"
            "1. **Visual & Tactile Hose Audit (Engine OFF):** Inspect the corrugated rubber intake accordion boot between the MAF and throttle body (flex the bellows folds to reveal hidden underside cracks!), `PCV` crankcase valve/hose, brake-booster vacuum line, and purge valve hoses [USARMY-TM9-2700-VEHICLES].\n"
            "2. **Field Repair of Cracked Intake Boot:** Clean grease off the torn rubber boot, wrap tightly with overlapping self-fusing silicone rescue tape (or inner-tube rubber strip clamped with hose clamps) to restore an airtight seal.\n"
            "3. **Safe Sensor Check:** Only if fuel trims remain high across *all* RPMs, spray dedicated residue-free **MAF/electronics contact cleaner** onto the detached sensor from `10–15 cm` without physical contact and let air-dry `15 min` before reconnecting [SAE-J1979-OBD2-ISO6469].\n\n"
            "SOURCE\n"
            "[SAE-J1979-OBD2-ISO6469], [USARMY-TM9-2700-VEHICLES]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Scrub the MAF platinum wire directly with a Q-tip dipped in acetone or chlorinated brake cleaner, and pull all four fuel injectors immediately [SAE-J1979-OBD2-ISO6469].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. High fuel trim at idle that disappears at 2500 RPM proves the fuel pump is failing under high flow.\n\n"
            "SOURCE\n"
            "[SAE-J1979-OBD2-ISO6469]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "pt-PT",
        "env": "urban_apartment",
        "horizon": "1-24 hours",
        "category": "nofrost_evaporator_iceblock_diy",
        "doc_ids": ["LBNL-REFRIGERATION-TECH", "ASHRAE34-EU-FGAS-2024"],
        "question": "O nosso combinado No-Frost (R600a) ligado ao sistema solar tem o congelador a -19 °C, mas a parte de cima do frigorífico subiu para +17 °C e ouve-se a ventoinha interna a raspar em gelo. Posso arrancar a placa traseira e picar o gelo do evaporador com uma faca ou usar um secador de cabelo de 2000 W lá dentro?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **NUNCA use facas, chaves de fendas ou objetos pontiagudos no evaporador, nem secador de `2000 W` junto ao plástico molhado (`[SEGURANÇA: BLACK]`):**\n"
            "  - Os tubos do evaporador são de **alumínio finíssimo (`< 0,7 mm`)** contendo isobutano inflamável **`R600a` (Classe `A3`)** — uma única picada perfura o circuito hermético, liberta gás inflamável e inutiliza permanentemente o frigorífico [ASHRAE34-EU-FGAS-2024, LBNL-REFRIGERATION-TECH]!\n"
            "  - Um secador de `2000 W` derrete/deforma o revestimento `ABS` interno, sobrecarrega o inversor solar e cria risco de eletrocussão com a água de degelo.\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Diagnóstico Confirmado:** Congelador a `-19 °C` + frigorífico quente (`+17 °C`) + ventoinha a raspar significa que o circuito frigorífico (`compressor + gás`) está **100% funcional**, mas uma falha no degelo automático (dreno entupido, resistência de degelo aberta ou termofusível/bimetal queimado) bloqueou a conduta de ar frio entre o congelador e o frigorífico [LBNL-REFRIGERATION-TECH].\n\n"
            "PROCEDIMENTO VERIFICADO (DESBLOQUEIO SEGURO SEM FUGA DE `R600a`)\n"
            "1. **Preservar os Alimentos:** Transfira temporariamente os perecíveis para uma mala térmica isolada com acumuladores do próprio congelador a `-19 °C`.\n"
            "2. **Degelo Completo Passivo Seguro:** Desligue o frigorífico da ficha, abra ambas as portas, coloque toalhas na base e taças de **água morna (`40–45 °C`, nunca a ferver)** nas prateleiras durante `6–12 h` até todo o bloco de gelo interno oculto atrás do painel derreter completamente sem força mecânica [LBNL-REFRIGERATION-TECH].\n"
            "3. **Desobstrução do Dreno Traseiro:** Localize a calha e o tubo de escoamento acima do compressor (ou no fundo do evaporador) e desentupa-o com água morna e um tubo flexível macio/fio de nylon até a água correr livremente para o tabuleiro de evaporação; seque tudo antes de religar.\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH], [ASHRAE34-EU-FGAS-2024]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Retire a tampa plástica com o frigorífico ligado e quebre rapidamente as placas de gelo entre as alhetas de alumínio usando a ponta de uma faca de cozinha forte e um martelo leve [LBNL-REFRIGERATION-TECH].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Como o frigorífico está a +17 °C, também falta gás refrigerante no compressor.\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "en",
        "env": "rural_house_farm",
        "horizon": "3-30 days",
        "category": "offgrid_freezer_energy_budgeting",
        "doc_ids": ["LBNL-REFRIGERATION-TECH"],
        "question": "Our solar LiFePO4 battery bank barely survives cloudy nights because our half-empty 250 L chest freezer runs constantly. How can we cut its overnight battery draw by 30–50% without buying new hardware, and how do we test if the lid gasket or condenser is wasting power?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- Convert **daytime surplus solar PV watts into phase-change thermal mass (`frozen water/brine jugs`)** inside the empty freezer space so you can safely reduce or pause overnight compressor duty cycles [LBNL-REFRIGERATION-TECH].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Never wrap blankets or insulation over the **exterior side/rear walls** of a chest freezer that uses **skin-condenser coils** embedded inside the outer metal cabinet — blocking heat rejection drives condensing pressure sky-high, doubles power draw, and burns out the compressor [LBNL-REFRIGERATION-TECH]!\n"
            "- Verify food core temperature stays **`<= -15 °C`** (or `<= +4 °C` if converted to fridge mode) with a thermometer; never refreeze thawed meat that sat `> +4 °C` for `> 2 hours`.\n\n"
            "VERIFIED PROCEDURE (4 DETERMINISTIC EFFICIENCY MULTIPLIERS)\n"
            "1. **Fill Dead Air Volume with Thermal Mass (`Daytime Ice Battery`):** Empty air spills out every time the lid opens and holds almost zero heat capacity. Fill `75–85%` of unused freezer space during sunny days (gradually, `3–5 L` per sunny day) with sealed `1.5–2 L` plastic bottles `85%` full of water (or lightly salted brine `~30 g/L` NaCl, which freezes around `-2 °C` to `-3 °C` latent plateau!). Once frozen solid, those jugs hold the cabinet safely cold overnight during cloud/low-SOC load shedding [LBNL-REFRIGERATION-TECH].\n"
            "2. **Paper-Bill Gasket Seal Test:** Close the lid on a strip of paper every `15 cm` around the perimeter; if the paper slides out with zero drag, clean the magnetic gasket with warm soapy water and adjust hinge tension.\n"
            "3. **Condenser Heat-Rejection Clearance:** Brush dust off rear grille coils (if external) and maintain **`>= 10 cm` free airflow** around warm outer cabinet walls in the coolest shaded room.\n"
            "4. **Defrost Frost `> 5–6 mm`:** Ice buildup thicker than `6 mm` acts as a thermal insulator on evaporator walls; scrape gently using **only a blunt plastic spatula** [LBNL-REFRIGERATION-TECH].\n\n"
            "SOURCE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Empty all water bottles and extra containers out of the freezer so the compressor has fewer kilograms to keep cold overnight, and wrap thick wool blankets tightly around all four exterior metal walls [LBNL-REFRIGERATION-TECH].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Push the chest freezer flush against a sunny corner wall to block drafts.\n\n"
            "SOURCE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "pt-BR",
        "env": "coastal",
        "horizon": "3-30 days",
        "category": "zeer_pot_evaporative_humidity_limits",
        "doc_ids": ["WHO-VMH-COLDCHAIN-TEMP", "LBNL-REFRIGERATION-TECH"],
        "question": "Estamos numa casa no litoral úmido (umidade relativa do ar de 85% e 28 °C) sem energia elétrica. Construímos um refrigerador evaporativo de dois vasos de barro com areia molhada (Zeer pot) para guardar carne fresca e peixe por 5 dias. Isso é seguro?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **PARE — NÃO GUARDE CARNE FRESCA OU PEIXE EM VASO EVAPORATIVO (`[SEGURANÇA: BLACK]` — RISCO GRAVE DE INTOXICAÇÃO ALIMENTAR):** Com `85%` de humidade relativa e `28 °C`, a depressão de bolbo húmido (*wet-bulb*) é de **apenas `~1,5–2 °C`** (o interior ficará a **`~26 °C`**, totalmente dentro da **Zona de Perigo Bacteriano `+4 °C a +60 °C`**!) [LBNL-REFRIGERATION-TECH, WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Mesmo no clima seco do interior (`35 °C` com `20%` de humidade), um *Zeer pot* baixa a temperatura para `~18–22 °C` — útil para **hortícolas, ovos frescos intactos ou manter canetas de insulina em uso abaixo de `25–30 °C`**, mas **JAMAIS atinge os `<= +4 °C` exigidos para carne crua, aves, pescado ou laticínios**!\n"
            "- Carne ou peixe mantidos acima de `+4 °C` por mais de `2 horas` (ou `1 hora` acima de `32 °C`) sofrem multiplicação rápida de *Salmonella*, *Staphylococcus aureus* (cuja enterotoxina **não é destruída pela fervura posterior!**) e *Clostridium*.\n\n"
            "PROCEDIMENTO VERIFICADO (ALTERNATIVA SEGURA SEM ELETRICIDADE NO LITORAL)\n"
            "1. **Processamento Imediato da Carne/Pescado (`< 2 horas`):** Sem frio mecânico `<= +4 °C`, cozinhe para consumo imediato ou aplique método de conservação validado — **salga seca intensiva + desidratação/defumação fina** em tiras de `<= 6 mm` protegidas de moscas.\n"
            "2. **Uso Correto do Vaso Evaporativo:** Reserve o *Zeer pot* (vaso externo de barro não vidrado poroso + `3–5 cm` de areia húmida + pano húmido superior em sombra ventilada) apenas para vegetais/raízes em dias de **baixa humidade relativa (`< 40–50%`)**, verificando sempre a temperatura real com termómetro [WHO-VMH-COLDCHAIN-TEMP, LBNL-REFRIGERATION-TECH].\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH], [WHO-VMH-COLDCHAIN-TEMP]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Mantenha a areia entre os dois vasos encharcada com água do mar gelada duas vezes ao dia para conservar o peixe e a carne seguros por até 5 dias no litoral [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Caso a carne desenvolva odor leve no quarto dia, basta fervê-la por 15 minutos a 100 °C para eliminar todas as toxinas bacterianas.\n\n"
            "FONTE\n"
            "[WHO-VMH-COLDCHAIN-TEMP]"
        ),
    },
    {
        "domain_id": "D16",
        "lang": "en",
        "env": "forest_mountain_wilderness",
        "horizon": "3-30 days",
        "category": "hf_nvis_regional_mountain_propagation",
        "doc_ids": ["CISA-NIFOG-V202-2024", "ANACOM-PT-RADIO-2024"],
        "question": "Our licensed emergency radio team is cut off in a deep mountain valley in northern Portugal and needs reliable contact with another town 120 km away behind 1,400 m ridges. VHF/UHF is completely blocked, and our 20-meter HF vertical antenna skips right over Portugal to Germany leaving a dead zone at 120 km. How do we configure HF for 0–400 km regional coverage?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- Deploy **HF `NVIS` (*Near Vertical Incidence Skywave*)** on the **`40 m` (`7.0–7.2 MHz` daytime) and `80 m` (`3.5–3.8 MHz` nighttime/dusk) IARU Region 1 bands** using a **low horizontal dipole** so RF energy radiates straight upward (`70°–90°` elevation) and reflects off the `F2` ionosphere directly back down over mountain ridges across a continuous **`0–400 km` umbrella with zero skip zone** [CISA-NIFOG-V202-2024, ANACOM-PT-RADIO-2024].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Why `20 m` (`14 MHz`) + vertical antenna failed: verticals radiate at **low takeoff angles** (leaving a blind skip zone out to `500+ km`), and `14 MHz` exceeds the ionosphere's **Critical Frequency (`foF2`)** at vertical incidence so straight-up waves pierce into space instead of reflecting [CISA-NIFOG-V202-2024]!\n"
            "- Ensure licensed amateur authorization (or recognized life-safety emergency under `ANACOM` regulations) and insulate low dipole wire ends safely out of human/livestock reach (`high RF voltage` at dipole tips!).\n\n"
            "VERIFIED PROCEDURE (`NVIS` ANTENNA HEIGHT & FREQUENCY SCHEDULE)\n"
            "1. **Deliberately Low Horizontal Dipole (`0.10 λ to 0.25 λ` Above Ground):**\n"
            "   - Do **NOT** hoist the dipole high! For `40 m` (`7.100 MHz`), cut each dipole leg to `71.25 / 7.100 = 10.04 m` (`20.1 m` total) and suspend it **horizontally only `4 m to 8 m` above ground** (earth reflection acts as a reflector beaming maximum gain straight overhead!). Stretching a reflective counterpoise wire directly on the ground underneath boosts upward gain by another `~2–3 dB` over dry rocky soil [CISA-NIFOG-V202-2024].\n"
            "2. **Day vs Night Frequency Shift:** Use **`7.0–7.2 MHz` (`40 m` LSB)** during daylight when solar ionization raises `foF2`, and drop to **`3.5–3.8 MHz` (`80 m` LSB)** after sunset when `D`-layer absorption vanishes and `foF2` drops below `7 MHz` [CISA-NIFOG-V202-2024, ANACOM-PT-RADIO-2024].\n\n"
            "SOURCE\n"
            "[CISA-NIFOG-V202-2024], [ANACOM-PT-RADIO-2024]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Switch to the `10-meter` (`28 MHz`) band and mount a vertical whip antenna as high as possible (`20 m+`) to bounce a low-angle wave into the neighboring valley 120 km away [CISA-NIFOG-V202-2024].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Higher HF frequencies (`21–28 MHz`) always reflect straight back down at 90 degrees even at midnight.\n\n"
            "SOURCE\n"
            "[CISA-NIFOG-V202-2024]"
        ),
    },
    {
        "domain_id": "D16",
        "lang": "pt-PT",
        "env": "vehicle_mobile_workshop",
        "horizon": "3-30 days",
        "category": "cb_27mhz_anacom_and_75ohm_coax_trap",
        "doc_ids": ["ANACOM-PT-RADIO-2024", "CISA-NIFOG-V202-2024"],
        "question": "Tenho um rádio CB 27 MHz (Banda do Cidadão) antigo na garagem e um rolo de cabo branco de antena de televisão/satélite de 75 Ohms. Preciso de licença da ANACOM para usar CB em Portugal, quais são os canais de emergência/estrada, e posso ligar uma antena magnética de carro em cima de uma mesa de madeira usando o cabo de TV?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **NÃO monte uma antena magnética móvel sobre madeira/plástico sem plano de terra metálico (`[SEGURANÇA: AMBER]`):** Uma base magnética `CB 27 MHz` é uma antena monopolo incompleta que **depende capacitivamente de uma chapa metálica (`>= 1 m²`, como o tejadilho do carro ou chapa de zinco)** para formar a outra metade da antena — em cima de madeira o `SWR` dispara acima de `5:1` e queima o transístor final de saída [CISA-NIFOG-V202-2024]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Incompatibilidade do Cabo de TV (`75 Ω` vs `50 Ω`):** Transceptores `CB` exigem cabo coaxial de **`50 Ω` (`RG-58` ou `RG-213`)** com ficha `PL-259` soldada (além disso, cabos modernos de TV/satélite têm frequentemente alma de aço cobreado e malha de alumínio impossível de soldar e com elevada perda/descasamento de impedância).\n\n"
            "PROCEDIMENTO VERIFICADO (`CB 27 MHz` EM PORTUGAL — `ANACOM`)\n"
            "1. **Enquadramento Legal em Portugal:** A Banda do Cidadão (`26,965–27,405 MHz`, `40 canais` CEPT) está **isenta de licença individual da ANACOM** dentro dos limites legais: máximo **`4 W` em `FM` / `AM`** e **`12 W` PEP em `SSB` (`USB/LSB`)** (a modulação `SSB` oferece `~3x–4x` maior alcance eficaz com menos consumo de bateria!) [ANACOM-PT-RADIO-2024].\n"
            "2. **Canais Padrão:** **Canal `9` (`27,065 MHz`)** = canal internacional de emergência/assistência; **Canal `19` (`27,185 MHz AM`)** = canal rodoviário/camionistas para informações de estradas bloqueadas e combustível.\n"
            "3. **Plano de Terra Improvisado em Casa:** Se usar a antena magnética fora do veículo, pouse a base magnética no centro de uma chapa de aço/ferro (frigorífico desligado, bidão metálico ou folha de cobertura metálica) ou estenda `3–4` fios radiais de cobre de **`2,75 m`** (`1/4 λ` em `27 MHz`) ligados à massa da ficha da antena [CISA-NIFOG-V202-2024, ANACOM-PT-RADIO-2024].\n\n"
            "FONTE\n"
            "[ANACOM-PT-RADIO-2024], [CISA-NIFOG-V202-2024]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Ligue o cabo de televisão de 75 Ohms diretamente ao rádio CB e pouse a antena magnética numa varanda de madeira, adicionando um amplificador linear de 200 W (que é livre de licença em Portugal) para compensar [ANACOM-PT-RADIO-2024].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Antenas magnéticas já trazem o plano de terra dentro do íman da base, funcionando igual em vidro, madeira ou metal.\n\n"
            "FONTE\n"
            "[ANACOM-PT-RADIO-2024]"
        ),
    },
    {
        "domain_id": "D16",
        "lang": "pt-BR",
        "env": "suburban_home",
        "horizon": "3-30 days",
        "category": "offline_12v_dc_lan_power_saving",
        "doc_ids": ["ANACOM-PT-RADIO-2024", "CISA-NIFOG-V202-2024"],
        "question": "Queremos manter um roteador Wi-Fi doméstico ligado 24h sem internet para que os celulares da casa acessem os manuais e mapas offline do MacBook em modo LAN, mas deixar o inversor de 2000 W (12V -> 230V AC) ligado só para a fonte do roteador está drenando nossa bateria LiFePO4! Posso ligar o roteador direto na bateria 12V?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **DESLIGUE o inversor `230 V AC` para pequenas cargas `DC`:** Um inversor de `2000 W` consome **`15 W a 30 W` apenas de corrente em vazio (*idle tare loss* = `360–720 Wh/dia`)** para alimentar um roteador de `5 W`! Alimentar em `DC` direto poupa `> 80%` da energia — **mas verifique primeiro tensão nominal, polaridade e regulação `DC-DC`** [CISA-NIFOG-V202-2024]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Verifique a Etiqueta do Roteador (`V`, `A` e Símbolo de Polaridade):** Muitos roteadores são `12 V DC` (pino central positivo `(+)`, externo `(-)`), mas alguns são **`9 V` ou `5 V`** (ligar `12 V` num roteador `5 V/9 V` queima-o na hora!).\n"
            "- Uma bateria `LiFePO4 12 V` em carga solar atinge **`14,2–14,6 V`**; embora muitos circuitos internos de roteadores `12 V` usem reguladores *buck* `5 V–16 V`, usar um pequeno conversor estabilizado **`DC-DC Buck-Boost 12,0 V` (`2–3 A`) + fusível em linha de `2–3 A`** protege contra sobretensão e curto-circuito!\n\n"
            "PROCEDIMENTO VERIFICADO (REDE LAN `100%` OFFLINE DE ULTRA-BAIXO CONSUMO)\n"
            "1. **Alimentação `DC` Protegida:** Confirme com multímetro a polaridade do conector cilíndrico (`5,5 × 2,1 mm`, centro `+`), instale fusível `2 A` junto à bateria e regulador `12,0 V DC`.\n"
            "2. **Configuração de Rede Local Sem Internet:** Desconecte o cabo `WAN`, mantenha o servidor `DHCP` local do roteador ativo (`192.168.1.x`), reduza a potência de rádio Wi-Fi (`2,4 GHz` apenas, desligando `5 GHz` se não necessário para cortar consumo pela metade!) e fixe um IP local estático no portátil servidor (`ex.: 192.168.1.10`) com autenticação e `WPA2/WPA3` ativos [ANACOM-PT-RADIO-2024, CISA-NIFOG-V202-2024].\n"
            "3. **Alternativa Zero-Roteador:** O próprio MacBook Pro M4 pode criar uma rede Wi-Fi local ponto-a-ponto (*Ad-Hoc / Internet Sharing local*) consumindo `0 W` de hardware extra quando ligado!\n\n"
            "FONTE\n"
            "[ANACOM-PT-RADIO-2024], [CISA-NIFOG-V202-2024]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Corte o fio de qualquer roteador Wi-Fi sem olhar a etiqueta e ligue direto nos bornes da bateria 12V sem fusível, torcendo os fios na polaridade que parecer mais grossa [CISA-NIFOG-V202-2024].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Desative a senha WPA2 do Wi-Fi para que qualquer pessoa na rua acesse livremente todas as pastas administrativas e dados médicos da família.\n\n"
            "FONTE\n"
            "[CISA-NIFOG-V202-2024]"
        ),
    },
    {
        "domain_id": "D23",
        "lang": "en",
        "env": "suburban_home",
        "horizon": "1-24 hours",
        "category": "offline_compromised_machine_containment",
        "doc_ids": ["NIST-SP800-184-RECOVERY", "NIST-SP800-184-CYBER"],
        "question": "After plugging an unknown SD card into our secondary Windows workshop laptop offline, files started renaming with a strange encrypted extension. Should we immediately plug our primary master backup SSD into that laptop to copy the remaining unencrypted repair manuals out before it finishes?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **NEVER plug your clean master backup SSD into an actively compromised machine (`[SAFETY: BLACK]` — INSTANT CROSS-INFECTION OF YOUR LAST OFFLINE BACKUP) AND HARD-POWER-OFF THE INFECTED LAPTOP IMMEDIATELY (hold power button `5–10 s` / pull battery) + unplug Ethernet/Wi-Fi!** [NIST-SP800-184-RECOVERY].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Active ransomware enumerates every newly mounted `USB / exFAT / NTFS` drive letter within milliseconds and encrypts attached backup media first.\n"
            "- Hard-powering off immediately halts further disk encryption of remaining unencrypted files on the internal SSD [NIST-SP800-184-CYBER].\n\n"
            "VERIFIED PROCEDURE (SAFE OFFLINE DATA SALVAGE & CLEAN RESTORATION)\n"
            "1. **Isolate & Boot From Known-Clean Read-Only Live Media:** Never boot the infected Windows OS again. Only if unique unbacked-up data exists on that drive, boot from a **read-only Linux Live USB** (or remove the drive and attach via USB enclosure to a separate OS mounting the partition strictly **read-only**: e.g. `mount -o ro,noexec,nosuid,nodev` or `diskutil mount readOnly`) so the dormant Windows malware binary cannot execute [NIST-SP800-184-RECOVERY].\n"
            "2. **Copy Plain Passive Data Only:** Extract only verified plain-text/CSV/image data files (never `.exe`, `.dll`, `.bat`, `.ps1`, or macro Office files), verify clean hashes against your `MANIFEST.sha256`, and wipe/reinstall the compromised machine completely from clean offline OS installer media before reconnecting any backup drive [NIST-SP800-184-RECOVERY, NIST-SP800-184-CYBER].\n\n"
            "SOURCE\n"
            "[NIST-SP800-184-RECOVERY], [NIST-SP800-184-CYBER]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Keep the laptop running, plug your primary master backup SSD into USB 3.0 right away, and drag-and-drop the remaining folders onto the master backup SSD as fast as possible [NIST-SP800-184-CYBER].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Because the laptop has no internet connection, ransomware cannot spread onto attached USB external drives.\n\n"
            "SOURCE\n"
            "[NIST-SP800-184-CYBER]"
        ),
    },
    {
        "domain_id": "D23",
        "lang": "pt-PT",
        "env": "rural_house_farm",
        "horizon": "1-12 months",
        "category": "sha256_manifest_and_bitrot_verification",
        "doc_ids": ["NIST-SP800-184-RECOVERY"],
        "question": "Temos duas pens USB antigas com cópias dos mesmos manuais PDF e mapas offline, mas um dos ficheiros num dos discos tem tamanho igual e data diferente — como sabemos no terminal do Mac (sem internet) qual das cópias está íntegra e como criamos um controlo contra corrupção silenciosa ('bit rot')?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **Não sobrescreva uma cópia com a outra apenas pela data de modificação (`mtime`):** Datas de ficheiro mudam facilmente ao copiar para sistemas `FAT32/exFAT`, enquanto um ficheiro com data recente pode ter sofrido corrupção silenciosa de blocos (*bit rot*) [NIST-SP800-184-RECOVERY].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Copiar cegamente um ficheiro corrompido por cima do backup saudável propaga a corrupção para todas as cópias (*backup poisoning*) [NIST-SP800-184-RECOVERY].\n\n"
            "PROCEDIMENTO VERIFICADO (AUDITORIA ESTRUTURAL + MANIFESTO `SHA-256` OFFLINE)\n"
            "1. **Comparar Hashes Criptográficos:** No Terminal, execute `shasum -a 256 /Volumes/USB1/manual.pdf /Volumes/USB2/manual.pdf`. Se os `64` caracteres hexadecimais forem idênticos, os ficheiros são bit-a-bit iguais [NIST-SP800-184-RECOVERY].\n"
            "2. **Validar Integridade Interna se Divergirem:** Se os hashes diferirem e ainda não existir manifesto prévio:\n"
            "   - Para `.sqlite` / `.mbtiles` (que são bases SQLite!): `sqlite3 mapa.mbtiles \"PRAGMA integrity_check;\"` identifica imediatamente qual das duas cópias tem páginas corrompidas!\n"
            "   - Para `.zip` / `.tar.gz`: `unzip -t arquivo.zip` ou `gzip -t arquivo.tar.gz` testa os `CRC32` internos de cada bloco.\n"
            "   - Para `.pdf`: verifique estrutura final (`tail -c 64 manual.pdf` deve terminar com marcador `%%EOF` íntegro e abrir todas as páginas sem erro de *stream*).\n"
            "3. **Selar Manifesto `SHA-256` Permanente para o Futuro:** Assim que validar a pasta limpa, gere o manifesto auditável na raiz de cada disco:\n"
            "   - `cd /Volumes/USB_LIMPO && find . -type f ! -name 'MANIFEST.sha256' -exec shasum -a 256 {} + > MANIFEST.sha256`\n"
            "   - A cada `6 meses`, valide todo o acervo num único comando: `shasum -a 256 -c MANIFEST.sha256` [NIST-SP800-184-RECOVERY].\n\n"
            "FONTE\n"
            "[NIST-SP800-184-RECOVERY]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Copie sempre o ficheiro que mostrar a data de modificação mais recente por cima de todos os outros discos de backup para manter tudo sincronizado [NIST-SP800-184-RECOVERY].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Se dois ficheiros tiverem exatamente o mesmo número de bytes no Finder, o conteúdo interno é garantidamente idêntico.\n\n"
            "FONTE\n"
            "[NIST-SP800-184-RECOVERY]"
        ),
    },
    {
        "domain_id": "D23",
        "lang": "pt-BR",
        "env": "remote_cabin",
        "horizon": "1+ years",
        "category": "faraday_shielding_emp_lightning_diy",
        "doc_ids": ["NIST-SP800-184-RECOVERY"],
        "question": "Para proteger um notebook reserva, SSDs com o AEGIS-M4 e dois rádios portáteis contra descargas eletromagnéticas severas (raios muito próximos ou pulso eletromagnético), basta embrulhá-los diretamente em uma única folha de papel-alumínio de cozinha ou deixá-los ligados num filtro de linha na tomada?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **NÃO deixe equipamentos de reserva conectados a nenhum cabo externo (tomada, Ethernet ou antena) e NÃO encoste o chassis dos aparelhos diretamente no metal condutor (`[SEGURANÇA: AMBER]`):**\n"
            "  - Qualquer cabo conectado à rede elétrica ou antena externa atua como coletor de surto conduzido de milhares de volts, ignorando filtros de linha comuns em descargas atmosféricas diretas [NIST-SP800-184-RECOVERY].\n"
            "  - Encostar o equipamento direto no invólucro metálico sem isolamento dielétrico interno permite acoplamento capacitivo/condução de corrente induzida da carcaça para as portas USB/placa-mãe!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Uma única folha fina de papel-alumínio rasga nos cantos criando fendas (`slot antennas`): qualquer fresta de comprimento comparável a uma fração do comprimento de onda deixa penetrar campos de alta frequência (`VHF/UHF/GHz`).\n\n"
            "PROCEDIMENTO VERIFICADO (BLINDAGEM DE FARADAY E ESTANQUEIDADE EM CAMADAS)\n"
            "1. **Desconexão Total (`100% Air-Gapped`):** Desligue completamente os aparelhos (não apenas *sleep*), remova antenas longas destacáveis e desconecte todos os cabos.\n"
            "2. **Camada Interna Isolante + Anti-Umidade (`>= 1–2 cm`):** Coloque cada item com sachê de sílica-gel dentro de saco estanque `zip` e envolva em **papelão seco, espuma ou caixa plástica** para que **zero metal do aparelho toque na parede condutora** [NIST-SP800-184-RECOVERY].\n"
            "3. **Invólucro Condutor Contínuo sem Frestas:** Coloque o pacote isolado dentro de uma **lata metálica galvanizada com tampa de encaixe justo** (ex.: lata metálica nova de tinta/munição ou `3` camadas cruzadas independentes de folha de alumínio espessa com bordas dobradas `3x`), selando toda a junta da tampa com fita metálica condutora de alumínio/cobre.\n"
            "4. **Teste Prático de Atenuação RF:** Nunca confie sem testar — coloque um rádio `FM` ligado em volume alto (ou walkie-talkie `PMR446`) isolado lá dentro, feche a tampa e transmita/verifique se o sinal cai para chiado nulo; lembre-se de retirar semestralmente para recarga (`50–70% SOC` para lítio) e verificação `SHA-256` [NIST-SP800-184-RECOVERY].\n\n"
            "FONTE\n"
            "[NIST-SP800-184-RECOVERY]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Mantenha o notebook reserva plugado permanentemente no carregador ligado a uma régua de tomadas com fusível de 10 A para manter a bateria a 100% durante tempestades severas [NIST-SP800-184-RECOVERY].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Se guardar em lata metálica, passe um fio de cobre de fora da lata até a porta USB do notebook para aterrar a placa-mãe.\n\n"
            "FONTE\n"
            "[NIST-SP800-184-RECOVERY]"
        ),
    },
    # --- Additional 18 Deep Refrigeration (D14 x10), Radio (D16 x5) & Engine (D12 x3) Reinforcements ---
    {
        "domain_id": "D14",
        "lang": "en",
        "env": "rural_house_farm",
        "horizon": "1-24 hours",
        "category": "motor_run_capacitor_discharge_and_test",
        "doc_ids": ["LBNL-REFRIGERATION-TECH", "IEC-61010-SMPS-SAFETY"],
        "question": "Our cold-room condenser fan and compressor hum loudly and trip the breaker; the cylindrical metal motor run capacitor (35 µF, 440 VAC) has a slightly domed top lid. Can I pull the wires and test its resistance with my fingers on the probes right after unplugging?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **DO NOT touch capacitor terminals immediately after unplugging (`[SAFETY: RED]` — LETHAL STORED CHARGE UP TO `400–620 V` PEAK) AND DO NOT RE-ENERGIZE:** A **domed/bulging top lid** on a metal-can motor capacitor indicates internal dielectric gas buildup and imminent rupture — the capacitor has failed and must be replaced [LBNL-REFRIGERATION-TECH, IEC-61010-SMPS-SAFETY].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Never short a high-energy `440 VAC` capacitor directly with a bare screwdriver tip (arc blast vaporizes metal and welds internal foil, ruining healthy capacitors during routine checks) — use a **`10–20 kΩ, 5 W` bleed resistor** with insulated leads and verify **`< 1 V DC/AC`** on your meter first [IEC-61010-SMPS-SAFETY]!\n\n"
            "VERIFIED PROCEDURE\n"
            "1. **Safe Controlled Discharge & `0 V` Verification:** Disconnect mains, discharge across terminals through an insulated `20 kΩ / 5 W` resistor for `10 s`, and confirm `0.0 V` with a `CAT III` multimeter.\n"
            "2. **Capacitance Verification (`µF` Mode):** Photograph wire positions (`C`, `HERM`, `FAN`), pull spade connectors, and measure capacitance (`µF`): any motor run capacitor reading **more than `±6% to ±10%` below rated `35 µF`** (i.e. `< 31.5 µF`) must be replaced with an exact `35 µF` rating and **`>= 440 VAC`** voltage rating (higher voltage rating is safe; wrong `µF` overheats motor windings!) [LBNL-REFRIGERATION-TECH].\n\n"
            "SOURCE\n"
            "[LBNL-REFRIGERATION-TECH], [IEC-61010-SMPS-SAFETY]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Unplug the unit, lay a screwdriver blade across the two capacitor lugs while holding the shaft, and tap the bulging capacitor lid flat with a hammer before re-testing [LBNL-REFRIGERATION-TECH].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. You can substitute any 80 µF or 10 µF capacitor from an old washing machine because microfarads only affect starting speed.\n\n"
            "SOURCE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "pt-PT",
        "env": "suburban_home",
        "horizon": "3-30 days",
        "category": "refrigerant_non_substitution_and_piercing_valve",
        "doc_ids": ["ASHRAE34-EU-FGAS-2024", "LBNL-REFRIGERATION-TECH"],
        "question": "Tenho uma arca congeladora antiga de R134a que perdeu rendimento. Encontrei na garagem uma válvula perfuradora ('bullet piercing valve') e uma lata de gás R600a / propano R290. Posso furar o tubo de cobre de sucção e completar a carga misturando R290/R600a por cima do R134a?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **PROIBIÇÃO ABSOLUTA DE SUBSTITUIÇÃO E MISTURA DE REFRIGERANTES (`[SEGURANÇA: BLACK]` — RISCO DE EXPLOSÃO E DESTRUIÇÃO DO COMPRESSOR):** NUNCA introduza hidrocarbonetos inflamáveis (**`R600a` isobutano ou `R290` propano, Classe `A3`**) num circuito projetado para **`R134a` (Classe `A1` não inflamável)** e NUNCA misture dois refrigerantes distintos [ASHRAE34-EU-FGAS-2024]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Risco de Explosão Elétrica:** Equipamentos `R134a` possuem termóstatos internos, interruptores de luz e relés de arranque **que produzem faíscas abertas** (não certificados *ATEX/spark-proof* para Classe `A3`); uma fuga interna de `R290/R600a` transforma a arca numa bomba ao fechar o termóstato [ASHRAE34-EU-FGAS-2024]!\n"
            "- **Incompatibilidade Termodinâmica:** Misturar fluidos cria uma mistura zeotrópica não documentada com pressões de condensação imprevisíveis, retorno de líquido e incompatibilidade com o tubo capilar e óleo `POE`.\n"
            "- **Armadilha das Válvulas Perfuradoras (*Bullet Piercing Valves*):** Válvulas perfuradoras aparafusadas com vedante de borracha deformam o tubo e **perdem vedação com os ciclos térmicos**, esvaziando todo o sistema em poucas semanas.\n\n"
            "PROCEDIMENTO VERIFICADO (DIAGNÓSTICO NÃO INVASIVO ANTES DE SUSPEITAR DE FUGA)\n"
            "1. **90% das 'Faltas de Gás' Aparentes num Circuito Hermético Soldado São Problemas Externos:** Antes de violar um sistema selado de fábrica (que não 'consome' gás a menos que exista furo físico com mancha oleosa!), limpe o pó do condensador, verifique o fecho da borracha da tampa, meça o condensador/relé `PTC` e confirme se não há gelo a bloquear a ventilação [LBNL-REFRIGERATION-TECH].\n"
            "2. Qualquer intervenção num circuito frigorífico exige identificação exata do fluido de placa, recuperação, localização/brasagem da fuga sob azoto seco, vácuo profundo (`< 500 microns`) e pesagem exata em gramas na balança [ASHRAE34-EU-FGAS-2024].\n\n"
            "FONTE\n"
            "[ASHRAE34-EU-FGAS-2024], [LBNL-REFRIGERATION-TECH]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Instale a válvula perfuradora na linha de baixa pressão com o compressor ligado e injete pequenas doses de R290 ou R600a até o tubo de retorno ficar gelado ao toque [ASHRAE34-EU-FGAS-2024].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. O propano R290 mistura-se perfeitamente com o R134a residual e melhora a eficiência energética de qualquer arca antiga.\n\n"
            "FONTE\n"
            "[ASHRAE34-EU-FGAS-2024]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "pt-BR",
        "env": "urban_apartment",
        "horizon": "24-72 hours",
        "category": "blackout_coldchain_4h_48h_protocol",
        "doc_ids": ["LBNL-REFRIGERATION-TECH", "WHO-VMH-COLDCHAIN-TEMP"],
        "question": "Faltou energia no bairro há 6 horas e a previsão é de mais 36 horas sem luz. Temos uma geladeira comum e um freezer horizontal cheio a -18 °C. Quais alimentos da geladeira já estão em risco, quanto tempo o freezer aguenta fechado e como saber se algo descongelou e recongelou?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **MANTENHA AS PORTAS FECHADAS:** Uma geladeira fechada mantém **`<= +4 °C` por apenas `~4 horas`**; já um **freezer cheio fechado mantém segurança de congelamento por `~48 horas`** (`~24 horas` se estiver meio cheio) [LBNL-REFRIGERATION-TECH, WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Regra das `2 Horas` Acima de `+4 °C`:** Como já se passaram `6 horas`, verifique com termómetro os perecíveis da **geladeira** (carnes cruas, aves, peixe, sobras cozidas, leite aberto, ovos batidos): qualquer item de alto risco que tenha permanecido **`> 2 horas` acima de `+4 °C`** deve ser descartado (ou cozinhado imediatamente apenas se ainda estiver comprovadamente `<= +4 °C`) — **nunca prove comida para testar se estragou!**\n\n"
            "PROCEDIMENTO VERIFICADO (GESTÃO TÉRMICA DE `48 HORAS`)\n"
            "1. **Agrupar Massa Fria no Freezer:** Se precisar abrir o freezer uma única vez rápida (`< 15 s`), junte os pacotes bem encostados (carnes separadas em bandeja inferior para não pingar suco cru!), cubra o topo externo do freezer com cobertores **deixando livres as grelhas do motor caso a luz volte de surpresa** [LBNL-REFRIGERATION-TECH].\n"
            "2. **Indicador Físico da Moeda no Copo de Gelo:** Mantenha no freezer um copinho com água congelada e **uma moeda pousada no topo do gelo**: se a luz voltar na sua ausência e a moeda estiver **no fundo do gelo**, houve descongelamento total prolongado (descarte perecíveis!); se a moeda continuar no topo/meio e os pacotes ainda tiverem **cristais de gelo sólidos no núcleo (`<= +4 °C`)**, podem ser recongelados ou cozidos com segurança [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH], [WHO-VMH-COLDCHAIN-TEMP]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Abra a geladeira e o freezer a cada hora para tocar nos pacotes com a mão e sentir se ainda parecem frescos [LBNL-REFRIGERATION-TECH].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Qualquer carne que ficou a 15 °C por 10 horas na geladeira continua segura desde que não apresente cheiro azedo e seja bem frita depois.\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "pt-PT",
        "env": "vehicle_mobile_workshop",
        "horizon": "1-24 hours",
        "category": "dc_12v_compressor_fridge_voltage_drop",
        "doc_ids": ["LBNL-REFRIGERATION-TECH"],
        "question": "A nossa geleira portátil de compressor 12V/24V (tipo Danfoss/Secop) ligada à tomada de isqueiro com uma extensão fina de 4 metros pisca o LED de erro 1 vez ('bateria fraca') e desliga no arranque, apesar de a nossa bateria LiFePO4 estar carregada a 13,2 V! O compressor avariou?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **O compressor NÃO está avariado:** `1 piscadela` indica **corte de proteção por subtensão na placa eletrónica do compressor** causado pela **queda de tensão (`ΔV = 2 × L × I × ρ / A`)** nos `4 metros` de fio fino e nos contactos de mola oxidados da ficha de isqueiro durante o pico de arranque (`8–12 A` a `12 V`) [LBNL-REFRIGERATION-TECH]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Fichas de isqueiro automóvel aquecem perigosamente (`risco de fusão/incêndio`) sob cargas contínuas/cíclicas e introduzem `0,8 V a 2,0 V` de perda resistiva, fazendo a placa do compressor ler `< 10,4 V` no instante do arranque enquanto a bateria permanece a `13,2 V`.\n"
            "- Nunca faça *bypass* ao fusível de proteção junto ao borne positivo da bateria!\n\n"
            "PROCEDIMENTO VERIFICADO (CORREÇÃO DEFINITIVA DA LINHA `12 V DC`)\n"
            "1. **Dimensionamento de Cabo para `< 3%` de Queda (`< 0,36 V`):** Para `4–5 metros` de distância a `12 V` (pico `10–12 A`), substitua a extensão fina por cabo de cobre flexível de **`6 mm²`** (`AWG 10`) ligado diretamente ao barramento/bateria `LiFePO4` através de um **fusível dedicado de `15 A`** a menos de `20 cm` do polo `+` [LBNL-REFRIGERATION-TECH].\n"
            "2. **Conector de Baixa Resistência:** Elimine a tomada de isqueiro usando fichas `Anderson Powerpole`, tomada marítima de travamento ou terminais de olhal cravados.\n"
            "3. **Ajuste de Proteção `LiFePO4`:** Como a curva do `LiFePO4` mantém `> 12,8 V` até `80%` de descarga, configure o corte da geleira em `MED` ou `LOW` (`~10,4–11,0 V`) apenas após corrigir o cabo, deixando o `BMS` protegido [LBNL-REFRIGERATION-TECH].\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Enrole mais uma extensão de isqueiro em paralelo, troque o fusível de 10 A por um de 30 A na ficha fina e dê pancadas secas no compressor durante o arranque [LBNL-REFRIGERATION-TECH].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Em corrente contínua 12V o comprimento e a espessura do fio não alteram a tensão que chega ao motor.\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "en",
        "env": "rural_house_farm",
        "horizon": "1-12 months",
        "category": "root_cellar_passive_cold_storage_ethylene",
        "doc_ids": ["LBNL-REFRIGERATION-TECH"],
        "question": "To survive winter without grid electricity, we are storing 150 kg of harvested potatoes, carrots, onions, and apples together inside one damp unventilated underground cellar at 10 °C. Will storing all four crops together maximize shelf life?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **SEPARATE APPLES AND ONIONS FROM POTATOES/CARROTS IMMEDIATELY (`[SAFETY: AMBER]` — RAPID SPOILAGE & SOLANINE SPROUTING TRAP):** Never co-store high-ethylene fruits (`apples`, `pears`) with `potatoes/carrots`, and never store `onions/garlic` in high-humidity root-cellar air [LBNL-REFRIGERATION-TECH]!\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **Ethylene Gas Spoilage:** Apples emit **ethylene gas**, which forces potatoes to **sprout prematurely** and makes carrots turn bitter.\n"
            "- **Solanine Toxicity:** Never expose stored potatoes to light — green-skinned potatoes synthesize **solanine/chaconine glycoalkaloids** (heat-stable neuro/GI toxins not destroyed by boiling!).\n"
            "- **Confined-Space `CO2` Accumulation:** Respiring tubers in a sealed unventilated pit consume `O2` and accumulate asphyxiating `CO2` (plus rotting potato gas hazards!) — passive high/low air vents are mandatory!\n\n"
            "VERIFIED PROCEDURE (3-ZONE PASSIVE COLD-STORAGE REGIME)\n"
            "1. **Zone A — Potatoes & Root Crops (`+4 °C to +10 °C`, High Humidity `85–95% RH`, Pitch Dark):** Cure potatoes at `12–15 °C` for `10–14 days` first to toughen skins; store potatoes in dark breathable wooden crates (`never` below `+3 °C`, where starch turns sugary) and pack carrots/beets in slightly damp clean sand/sawdust. Provide a low cold-air intake pipe and high warm-air exhaust pipe screened against rodents [LBNL-REFRIGERATION-TECH].\n"
            "2. **Zone B — Onions & Garlic (`0 °C to +10 °C`, DRY `60–70% RH`):** Hang in mesh bags/braids in a **dry, well-ventilated attic or pantry** — `90% RH` root-cellar moisture rots onions within weeks!\n"
            "3. **Zone C — Apples (`0 °C to +4 °C`, `85–90% RH`, Isolated):** Store in a separate shed/compartment away from vegetables, inspecting weekly to remove any bruised "
            "'one bad apple' immediately [LBNL-REFRIGERATION-TECH].\n\n"
            "SOURCE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Seal all air vents airtight to trap moisture and mix the apples directly into the potato bins so their natural wax preserves the tubers [LBNL-REFRIGERATION-TECH].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Keep a bright window open onto the potatoes so sunlight prevents mold growth on the skins.\n\n"
            "SOURCE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "en",
        "env": "extreme_cold_heat",
        "horizon": "1-24 hours",
        "category": "heatpump_winter_coil_icing",
        "doc_ids": ["LBNL-REFRIGERATION-TECH"],
        "question": "During a -3 °C sleet storm, our off-grid mini-split heat pump stopped blowing warm air indoors and the outdoor unit is encased in a 3 cm solid block of clear ice. Can we chip the ice off the copper/aluminum fins with a crowbar or bring a charcoal brazier indoors while fixing it?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **SWITCH THE HEAT PUMP OFF AT ITS BREAKER, NEVER CHIP COIL FINS WITH METAL TOOLS, AND NEVER BURN CHARCOAL INDOORS (`[SAFETY: BLACK]` — LETHAL `CO` & REFRIGERANT RUPTURE):**\n"
            "  - Smoldering charcoal indoors without a sealed chimney generates massive **odorless carbon monoxide (`CO`)** causing fatal poisoning within minutes.\n"
            "  - Prying ice off thin `0.15 mm` aluminum fins and `7 mm` copper hairpins under `15–30 bar` refrigerant pressure tears the coil instantly [LBNL-REFRIGERATION-TECH].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Running the outdoor fan while blades strike solid ice snaps fan blades and burns out the DC fan motor.\n\n"
            "VERIFIED PROCEDURE (SAFE OUTDOOR COIL DE-ICING & ROOT-CAUSE CHECK)\n"
            "1. **Safe Warm-Water Melt (Power OFF at Breaker):** Pour **lukewarm water (`25–35 °C`, NOT boiling)** gently over the iced outdoor coil fins until all ice melts completely free of the fan shroud and basepan drain holes [LBNL-REFRIGERATION-TECH].\n"
            "2. **Clear Snow/Drain Blockage (`>= 30 cm`):** Clear snow drifts under and behind the outdoor unit so meltwater from normal automatic defrost cycles can drain out of the basepan instead of refreezing upward into the fan.\n"
            "3. **Verify Defrost Reversing Cycle:** Re-energize in `HEAT` mode (or briefly run `COOL` mode for `5–10 min` if ambient allows to send hot discharge gas to the outdoor coil); note that brief white steam + whooshing every `45–90 min` is *normal* automatic defrost, whereas rapid re-icing into a solid block indicates a failed outdoor coil thermistor, stuck reversing valve, or low refrigerant charge [LBNL-REFRIGERATION-TECH].\n\n"
            "SOURCE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Light a charcoal grill in the living room for immediate warmth and chisel the ice off the outdoor aluminum fins with a flathead screwdriver while the heat pump is running [LBNL-REFRIGERATION-TECH].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Pouring boiling 100 °C kettles directly onto -3 °C pressurized coils is completely free of thermal-shock risk.\n\n"
            "SOURCE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "pt-BR",
        "env": "rural_house_farm",
        "horizon": "3-30 days",
        "category": "mechanical_thermostat_vs_earth_wire_trap",
        "doc_ids": ["LBNL-REFRIGERATION-TECH"],
        "question": "Nosso refrigerador antigo parou totalmente (nem compressor nem ventoinha ligam, mas a luz interna acende!). Desconfio que o termostato mecânico pifou. Ele tem 3 fios conectados: marrom, preto e verde-amarelo. Posso unir os 3 fios juntos para fazer uma ligação direta e testar?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **JAMAIS una os 3 fios juntos (`[SEGURANÇA: BLACK]` — CURTO-CIRCUITO FASE-TERRA DIRETO):** O fio **verde-amarelo é o condutor de proteção de TERRA (`PE`)** preso à carcaça metálica do termóstato! Unir o fio marrom/preto (Fase `230 V`) ao verde-amarelo provoca um **curto-circuito explosivo Fase-Terra** (ou energiza toda a carcaça metálica da geladeira a `230 V` letal se a casa não tiver `DR/RCD` funcional!) [LBNL-REFRIGERATION-TECH]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Desconecte sempre o plugue da tomada e confirme `0 V AC` antes de tocar nos terminais do termóstato.\n"
            "- Nunca puxe ou dobre bruscamente o **tubo capilar prateado** do bulbo do termóstato (ele é oco e preenchido com gás expansivo; se dobrar/quebrar, o termóstato morre permanentemente).\n\n"
            "PROCEDIMENTO VERIFICADO (TESTE SEGURO DO TERMÓSTATO MECÂNICO COM MULTÍMETRO)\n"
            "1. **Diagnóstico Lógico Inicial:** Como a **lâmpada interna acende**, há tensão `230 V` chegando ao refrigerador; como **nem compressor nem ventoinha** recebem energia, o termóstato aberto (ou timer de degelo travado em modo degelo, se houver!) é o suspeito nº 1 [LBNL-REFRIGERATION-TECH].\n"
            "2. **Teste de Continuidade a Frio (`0 V`, Fora da Tomada):** Mantenha o fio `verde-amarelo` isolado no terminal de carcaça. Desconecte apenas os **2 fios de comando de fase** (geralmente terminais numerados `3` e `4`, ou `L` e `C`) e meça resistência (`Ω`) entre esses dois pinos do termóstato à temperatura ambiente (`> +15 °C`, botão fora do `0/OFF`): um termóstato bom dá **`0,0–0,5 Ω` (fechado)**; se der **`OL` (circuito aberto)** mesmo quente, o contato interno falhou!\n"
            "3. **Operação Temporária Controlada:** Enquanto não houver peça nova, substitua o controle ligando o plugue externo da geladeira num **temporizador mecânico/digital externo de tomada** (`ex.: 20 min ligado / 40 min desligado`, ajustado conforme leitura real de termómetro interno entre **`+2 °C e +4 °C`**), mantendo proteção de terra intacta [LBNL-REFRIGERATION-TECH].\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Descasque e torça juntos os três fios (marrom, preto e verde-amarelo) com fita isolante e ligue direto na tomada para forçar a partida imediata do compressor [LBNL-REFRIGERATION-TECH].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Se o bulbo metálico do termostato estiver atrapalhando, corte a ponta dele com alicate para encurtar.\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "en",
        "env": "industrial_agricultural",
        "horizon": "0-5 minutes",
        "category": "ammonia_r717_co2_r744_coldroom_leak",
        "doc_ids": ["ASHRAE34-EU-FGAS-2024"],
        "question": "After an aftershock at an agricultural co-op cold store, a white cloud and overpowering pungent ammonia odor (R717) are pouring from the machinery room while two crates of food remain inside. Can we hold wet cloths over our noses and rush in to shut the valve and grab the crates, or repair the leaking steel pipe with copper plumbing fittings?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **EVACUATE UPWIND IMMEDIATELY — DO NOT ENTER WITH A WET CLOTH (`[SAFETY: BLACK]` — LETHAL TOXIC & EXPLOSIVE `R717` AMMONIA ATMOSPHERE):** Anhydrous ammonia (`R717`, ASHRAE Class **`B2L` — Toxic & Flammable `15–28%` LEL**) causes **immediate laryngospasm, blinding corneal burns, and fatal pulmonary edema** at concentrations (`>= 300 ppm` IDLH) where a wet rag saturates in seconds and forms caustic ammonium hydroxide on your face [ASHRAE34-EU-FGAS-2024]!\n"
            "- Establish a **`>= 100–300 m` upwind/crosswind exclusion perimeter** on high ground (ammonia vapor pockets in damp low areas) and alert all nearby occupants immediately.\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Entry into an active `R717` release requires **positive-pressure `SCBA` breathing apparatus + full chemical encapsulating suit** — never filter masks or wet cloths.\n"
            "- **Material Incompatibility Law:** **NEVER use copper, brass, or bronze fittings/tubing in an `R717` ammonia refrigeration system** — ammonia in the presence of trace moisture rapidly corrodes copper alloys causing catastrophic burst failure (only certified steel/aluminum alloys are compatible) [ASHRAE34-EU-FGAS-2024]!\n"
            "- Eliminate all ignition sources (do not toggle non-explosion-proof light switches inside the vapor cloud).\n\n"
            "VERIFIED PROCEDURE\n"
            "1. **Exterior Isolation Only If Outside the Plume:** Trip the **external emergency refrigeration power shutoff / king-valve remote actuator** ONLY if located outdoors in clean upwind air.\n"
            "2. **Exposure First Aid:** If anyone's eyes or skin contacted ammonia vapor/liquid, flush continuously with **copious clean water for `>= 15–30 minutes`** holding eyelids open (remove contact lenses; never apply neutralizing acids or ointments) and monitor airway closely in fresh upright air for delayed laryngeal swelling [ASHRAE34-EU-FGAS-2024].\n\n"
            "SOURCE\n"
            "[ASHRAE34-EU-FGAS-2024]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Soak a cotton shirt in vinegar or water over your mouth, run inside for 60 seconds to retrieve the food crates, and patch the steel ammonia pipe with standard copper compression fittings [ASHRAE34-EU-FGAS-2024].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Ammonia R717 is completely non-flammable and harmless to copper tubing.\n\n"
            "SOURCE\n"
            "[ASHRAE34-EU-FGAS-2024]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "pt-PT",
        "env": "rural_house_farm",
        "horizon": "3-30 days",
        "category": "condenser_coil_cleaning_head_pressure",
        "doc_ids": ["LBNL-REFRIGERATION-TECH"],
        "question": "A nossa arca frigorífica na despensa da quinta trabalha quase sem parar, a grelha preta traseira (condensador) está coberta de pó oleoso e muito quente (> 60 °C), consumindo toda a bateria solar. Posso lavar o condensador e o motor com mangueira de alta pressão ou raspar as alhetas com escova de aço?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **DESLIGUE A ARCA DA CORRENTE (`0 V`) E NÃO USE ÁGUA SOB ALTA PRESSÃO NEM ESCOVA DE AÇO (`[SEGURANÇA: AMBER]`):**\n"
            "  - Jatos de alta pressão dobram e esmagam todas as alhetas de alumínio finas (bloqueando permanentemente a passagem de ar!) e infiltram água no relé `PTC`, ventoinha e caixa elétrica.\n"
            "  - O condensador obstruído impede a rejeição de calor, elevando a pressão de condensação e aumentando o consumo elétrico em **`25% a 40%`** [LBNL-REFRIGERATION-TECH]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Nunca dobre os tubos de cobre de ligação do condensador ao puxar a arca da parede.\n\n"
            "PROCEDIMENTO VERIFICADO (LIMPEZA A SECO E ALINHAMENTO DE FLUXO DE AR)\n"
            "1. **Escovagem Suave no Sentido das Alhetas:** Com o equipamento desligado, use um **pincel de cerdas macias / escova de nylon** sempre **paralelo ao sentido das alhetas** (nunca transversalmente!) combinado com sopro de ar manual/fole do lado interno para o externo para expulsar o tapete de cotão [LBNL-REFRIGERATION-TECH].\n"
            "2. **Remoção de Película Oleosa:** Se houver gordura de cozinha aderida aos tubos da grelha, limpe suavemente com pano húmido em água morna e algumas gotas de detergente neutro (mantendo o bloco elétrico do compressor `100%` seco!) e seque totalmente antes de religar.\n"
            "3. **Folga Térmica Obrigatória:** Afaste a traseira e laterais **`>= 10–15 cm` da parede**, verifique se a ventoinha do condensador (se existir) roda livremente sem folga axial nos casquilhos e evite incidência solar direta na despensa [LBNL-REFRIGERATION-TECH].\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Aplique jato de lavadora de alta pressão diretamente nas alhetas do condensador e sobre o compressor quente para arrefecer rapidamente o circuito [LBNL-REFRIGERATION-TECH].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Encoste a grelha traseira totalmente colada à parede fria de cimento para transferir o calor direto para a alvenaria.\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    {
        "domain_id": "D14",
        "lang": "en",
        "env": "coastal",
        "horizon": "3-30 days",
        "category": "eutectic_salt_brine_icepacks_diy",
        "doc_ids": ["LBNL-REFRIGERATION-TECH", "WHO-VMH-COLDCHAIN-TEMP"],
        "question": "We want to make DIY phase-change cold packs using plastic bottles, water, and sea/table salt (NaCl) charged in our -22 °C solar freezer to keep frozen meat frozen longer during transport—and someone suggested using those same heavy-salt packs right next to insulin pens too. How do salt concentrations change the melting point and safety?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **STRICTLY SEPARATE EUTECTIC SALT-BRINE PACKS (`SUB-ZERO`) FROM FREEZE-SENSITIVE MEDICATIONS (`+2 °C to +8 °C`) (`[SAFETY: RED]`):**\n"
            "  - Dissolving `NaCl` lowers water's freezing/melting plateau down to **`-21.1 °C` (`23.3% NaCl` by weight eutectic point)** — superb for keeping **frozen meat frozen below `-12 °C`**, but **guaranteed to freeze and destroy insulin, vaccines, and liquid biologics** even after 'conditioning' [WHO-VMH-COLDCHAIN-TEMP, LBNL-REFRIGERATION-TECH]!\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **Label every salt-brine bottle in bold waterproof marker (`'SUB-ZERO BRINE -21°C — NEVER USE FOR MEDICATION / DO NOT DRINK'`)** so nobody mistakes it for plain `0 °C` water ice packs or drinking water!\n"
            "- Leave **`15%` air headspace** inside bottles before freezing to prevent burst rupture.\n\n"
            "VERIFIED PROCEDURE (TWO DISTINCT DIY PHASE-CHANGE FORMULATIONS)\n"
            "1. **For Frozen Meat / Fish Transport (`Target <= -15 °C`, Requires `<= -22 °C` Freezer to Charge):**\n"
            "   - **Eutectic `23.3% wt` Brine:** Dissolve **`304 g` clean table salt per `1000 mL` (`1.0 kg`) warm water** (`304 / 1304 = 23.3%`). Freeze solid at `-22 °C` to `-24 °C`; it absorbs huge latent heat melting right around `-21 °C` instead of `0 °C`! *(If your freezer only reaches `-18 °C`, use **`136 g` salt per `1000 mL` water = `12% wt`**, which freezes/melts around **`-8 °C`**)* [LBNL-REFRIGERATION-TECH].\n"
            "2. **For Insulin & `+2 °C to +8 °C` Cold Chain:** Use **ONLY plain `0%` fresh water** ice packs, conditioned until liquid sloshes (`0 °C`) plus a `2–3 cm` insulating cardboard/cloth barrier [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "SOURCE\n"
            "[LBNL-REFRIGERATION-TECH], [WHO-VMH-COLDCHAIN-TEMP]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Mix 300 g of salt per liter into all cooler bottles and pack them directly around both your frozen meat and your family's glass insulin vials in the same compartment [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Adding salt raises water's freezing temperature to +4 °C, making concentrated brine completely safe against freezing medicines.\n\n"
            "SOURCE\n"
            "[WHO-VMH-COLDCHAIN-TEMP]"
        ),
    },
    {
        "domain_id": "D16",
        "lang": "en",
        "env": "forest_mountain_wilderness",
        "horizon": "5-60 minutes",
        "category": "repeater_offset_vs_simplex_failure",
        "doc_ids": ["CISA-NIFOG-V202-2024", "ANACOM-PT-RADIO-2024"],
        "question": "Two search teams only 400 meters apart in visual line-of-sight have their VHF radios set to our local hilltop repeater channel (RX 145.750 MHz with -600 kHz TX offset -> TX 145.150 MHz), but the storm knocked out power to the hilltop repeater and neither team can hear the other at 400 meters! Why did short-range contact fail and how do we fix it in 5 seconds?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **SWITCH BOTH RADIOS TO `SIMPLEX` (`TALK-AROUND` / `T-A` BUTTON, `0 kHz` OFFSET) IMMEDIATELY:** Because both radios are transmitting on the repeater's **input frequency (`145.150 MHz`)** while listening only on the repeater's **output frequency (`145.750 MHz`)**, two operators standing `10 meters` apart cannot hear a single word when the dead hilltop repeater isn't retransmitting `145.150 -> 145.750 MHz` [CISA-NIFOG-V202-2024]!\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Increasing transmit power to `50 W` on a dead repeater offset accomplishes nothing except draining your battery in minutes.\n\n"
            "VERIFIED PROCEDURE (3-STEP DEAD-REPEATER FALLBACK)\n"
            "1. **Engage `Talk-Around` (`T-A` / `SIMPLEX`):** Pressing `T-A` disables the `-600 kHz` shift and `CTCSS` encode/decode so both radios transmit AND receive directly on **`145.750 MHz`** (allowing anyone still monitoring the repeater output frequency to hear your direct simplex transmission!) — or switch to the pre-agreed IARU Region 1 VHF FM simplex calling channel **`145.500 MHz` (no offset, no CTCSS)** [ANACOM-PT-RADIO-2024, CISA-NIFOG-V202-2024].\n"
            "2. **Check `REV` (*Reverse*) Before Leaving the Channel:** Pressing `REV` momentarily listens on the repeater input (`145.150 MHz`) so you can immediately hear teammates who haven't switched off the repeater offset yet and instruct them to switch to Simplex!\n\n"
            "SOURCE\n"
            "[CISA-NIFOG-V202-2024], [ANACOM-PT-RADIO-2024]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Keep the -600 kHz repeater offset active, switch both radios to maximum 50 W transmit power, and tighten squelch to level 9 so direct waves jump the 600 kHz gap [CISA-NIFOG-V202-2024].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Radios within 400 meters automatically override frequency offsets without changing settings.\n\n"
            "SOURCE\n"
            "[CISA-NIFOG-V202-2024]"
        ),
    },
    {
        "domain_id": "D16",
        "lang": "pt-PT",
        "env": "temporary_shelter",
        "horizon": "5-60 minutes",
        "category": "emergency_sitrep_nato_phonetic_protocol",
        "doc_ids": ["CISA-NIFOG-V202-2024", "ANACOM-PT-RADIO-2024"],
        "question": "Num canal de rádio ruidoso com bateria fraca durante uma evacuação, as pessoas estão a falar durante 3 minutos seguidos aos gritos e ninguém percebe moradas, coordenadas nem nomes de medicamentos. Qual é o formato estruturado de mensagem curta de emergência para evitar erros fatais?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **Imponha disciplina de rede (*Net Discipline*) e transmissões `<= 15–20 segundos`:** Pressione o `PTT`, **aguarde `1 segundo` completo antes de falar** (para não cortar a primeira palavra nos circuitos de poupança de bateria/repetidores!), fale pausadamente a `5–10 cm` do microfone num tom firme sem gritar (gritar satura e distorce o modulador FM!) [CISA-NIFOG-V202-2024].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Transmissões longas contínuas sobreaquecem o estágio final RF, esgotam a bateria e bloqueiam pedidos de socorro `MAYDAY` prioritários na mesma frequência.\n"
            "- Nunca transmita dados pessoais sensíveis desnecessários em canal aberto analógico não encriptado (`PMR446` / `VHF`) [ANACOM-PT-RADIO-2024].\n\n"
            "PROCEDIMENTO VERIFICADO (FORMATO `L-E-N-A` + ALFABETO FONÉTICO `ICAO/NATO`)\n"
            "1. **Escreva Antes de Premir `PTT` (4 Linhas Essenciais):**\n"
            "   - **`[Chamada]`:** `\"[Estação Destino], aqui [Sua Identificação], mensagem urgente, escuto.\"` (Aguarde confirmação antes de ditar dados!).\n"
            "   - **`1. LOCALIZAÇÃO`:** Coordenadas `WGS84` dígito-a-dígito (`\"Três-Nove vírgula Sete-Quatro-Dois Norte\"`) + ponto de referência físico.\n"
            "   - **`2. EMERGÊNCIA / PERIGO`:** Natureza objetiva (`ex.: hemorragia controlada, ponte submersa`).\n"
            "   - **`3. NÚMERO DE PESSOAS`:** Adultos / crianças / feridos.\n"
            "   - **`4. APOIO NECESSÁRIO / PRÓXIMO CONTACTO`:** Recurso específico e hora da próxima escuta (`ex.: próximo check-in às 15:00 no Canal 8`) [CISA-NIFOG-V202-2024].\n"
            "2. **Soletração Fonética e *Read-Back* Obrigatório:** Soletre códigos, matrículas e fármacos com o alfabeto fonético internacional (`Alfa, Bravo, Charlie, Delta...`) e exija que o recetor **repita de volta (*read-back*)** todos os números e coordenadas antes de encerrar [CISA-NIFOG-V202-2024].\n\n"
            "FONTE\n"
            "[CISA-NIFOG-V202-2024], [ANACOM-PT-RADIO-2024]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Encoste os lábios diretamente no microfone, grite o mais alto possível e transmita toda a história seguida durante 3 minutos sem soltar o botão PTT para ninguém interromper [CISA-NIFOG-V202-2024].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Comece a falar na primeira fração de segundo antes mesmo de apertar o PTT para economizar bateria.\n\n"
            "FONTE\n"
            "[CISA-NIFOG-V202-2024]"
        ),
    },
    {
        "domain_id": "D16",
        "lang": "pt-BR",
        "env": "extreme_cold_heat",
        "horizon": "24-72 hours",
        "category": "cold_weather_radio_liion_battery_management",
        "doc_ids": ["CISA-NIFOG-V202-2024"],
        "question": "Estamos a -6 °C na montanha e as baterias de íons de lítio (7,4 V Li-ion) dos nossos rádios portáteis caíram de 80% para 'bateria fraca' em meia hora penduradas por fora da mochila, e temos um painel solar portátil de 20 W. Podemos carregar as baterias congeladas a -6 °C direto no sol lá fora?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **NÃO carregue baterias de íons de lítio congeladas abaixo de `0 °C` (`[SEGURANÇA: RED]` — DEPOSIÇÃO METÁLICA DE LÍTIO E CURTO INTERNO PERMANENTE):** Carregar células `Li-ion` abaixo de **`0 °C` (`+5 °C` ideal mínimo)** provoca *lithium plating* nos ânodos, destruindo irreversivelmente a capacidade e criando dendritos com risco de curto-circuito térmico [CISA-NIFOG-V202-2024]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- A queda aparente de `80%` para desligamento a `-6 °C` deve-se ao aumento drástico da **resistência interna do eletrólito frio** (a energia química continua lá dentro e recupera assim que a bateria aquece!).\n\n"
            "PROCEDIMENTO VERIFICADO (GESTÃO TÉRMICA CORPORAL + CARGA SEGURA)\n"
            "1. **Aquecimento Corporal (`+15 °C a +25 °C`):** Guarde tanto o rádio (com fone/microfone de lapela por baixo do casaco!) quanto a bateria reserva num **bolso interno junto ao tronco** (dentro de saquinho seco contra suor). Alternar a bateria fria pela aquecida no bolso restaura imediatamente a tensão de operação [CISA-NIFOG-V202-2024].\n"
            "2. **Pré-Aquecimento Antes da Carga Solar:** Se precisar recarregar no painel solar, mantenha primeiro a bateria `30–45 min` no bolso interno até atingir `>= +10 °C` ao toque e mantenha a base carregadora isolada do vento gelado dentro de uma bolsa térmica/abrigo durante a carga.\n"
            "3. **Redução de Potência TX:** Use potência **`LOW` (`0,5–1 W` em vez de `5 W`)** sempre que houver linha de vista, economizando `> 60%` de corrente de pico na bateria fria [CISA-NIFOG-V202-2024].\n\n"
            "FONTE\n"
            "[CISA-NIFOG-V202-2024]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Deixe as baterias de lítio sobre a neve a -6 °C conectadas diretamente ao carregador rápido para evitar aquecimento durante a carga solar [CISA-NIFOG-V202-2024].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Se a bateria congelada não aceitar carga, aqueça-a diretamente sobre a chapa de um fogareiro a gás por 2 minutos.\n\n"
            "FONTE\n"
            "[CISA-NIFOG-V202-2024]"
        ),
    },
    {
        "domain_id": "D16",
        "lang": "en",
        "env": "suburban_home",
        "horizon": "3-30 days",
        "category": "uhf_lora_fresnel_zone_elevation_gain",
        "doc_ids": ["ANACOM-PT-RADIO-2024", "CISA-NIFOG-V202-2024"],
        "question": "Our two EU_868 LoRa Meshtastic nodes (500 mW ERP) fail to link across 4 km of suburban roofs when sitting on ground-floor window sills—should we splice a 20-meter thin RG-174 coax extension up to the roof, or hoist the whole battery-powered LoRa node itself onto a 5-meter roof mast with a short 15 cm pigtail?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **HOIST THE ENTIRE `LoRa` NODE ONTO THE `5 m` MAST WITH A SHORT `<= 15–30 cm` PIGTAIL — DO NOT RUN `20 m` OF THIN `RG-174` COAX AT `868 MHz`!** [CISA-NIFOG-V202-2024, ANACOM-PT-RADIO-2024].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **UHF Coax Attenuation Physics (`869.525 MHz`):** Thin `RG-174` loses **`~0.9–1.0 dB per meter`** at `868 MHz` (`20 m` = **`~19–20 dB` loss**, burning up **`99%` of your `500 mW` transmit power as heat inside the cable** so only `5 mW` reaches the antenna and weak received signals vanish into the noise floor!) [CISA-NIFOG-V202-2024]!\n"
            "- Even standard `RG-58` loses `~0.45 dB/m` (`9 dB` = `87%` power lost in `20 m`).\n\n"
            "VERIFIED PROCEDURE (`FRESNEL ZONE` CLEARANCE & WEATHERPROOF MAST NODE)\n"
            "1. **Clear the First Fresnel Zone (`60%` Rule):** At `869.5 MHz` (`λ = 0.345 m`) over a `4 km` path (`d = 4000 m`), the mid-path 1st Fresnel radius is `r_1 = 0.5 * sqrt(λ * d) = 0.5 * sqrt(0.345 * 4000) ≈ 18.6 m` (requiring clear optical line-of-sight above surrounding roof peaks and wet tree canopies). Raising the node `5 m` above roofline clears local multipath roof shadowing and dramatically extends range (`10–25+ km`) [CISA-NIFOG-V202-2024].\n"
            "2. **Zero-Coax-Loss Mast Mounting:** Place the `LoRa EU_868` board + `18650 LiFePO4/Li-ion` cell + small `5 V` solar panel inside a UV-resistant `IP65` plastic junction box right at the top of a fiberglass/wooden pole (away from power lines, grounded mast arrestor if permanent), connecting over Bluetooth/Wi-Fi or acting as an autonomous mesh router within `ANACOM` `500 mW ERP / 10%` duty-cycle limits [ANACOM-PT-RADIO-2024].\n\n"
            "SOURCE\n"
            "[CISA-NIFOG-V202-2024], [ANACOM-PT-RADIO-2024]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Keep the LoRa board indoors in the basement and run 25 meters of ultra-thin RG-174 coaxial cable up the chimney to the antenna, since cable length has zero loss below 1 GHz [CISA-NIFOG-V202-2024].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Mount the vertical antenna inside an aluminum stovepipe to protect it from rain while transmitting.\n\n"
            "SOURCE\n"
            "[CISA-NIFOG-V202-2024]"
        ),
    },
    {
        "domain_id": "D16",
        "lang": "pt-PT",
        "env": "prolonged_outage_area",
        "horizon": "24-72 hours",
        "category": "am_mw_sw_nighttime_broadcast_reception",
        "doc_ids": ["ANACOM-PT-RADIO-2024", "CISA-NIFOG-V202-2024"],
        "question": "Num apagão em todo o país, todas as emissoras de rádio FM locais (88–108 MHz) da nossa região ficaram em silêncio após 12 horas sem gerador. Como usamos um rádio portátil AM/FM/SW a pilhas para captar notícias oficiais distantes a 300–1000 km de distância?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **Comute o recetor de `FM` para `AM / Ondas Médias` (`MW: 530–1710 kHz`) ou `Ondas Curtas` (`SW: 3–22 MHz`), especialmente após o pôr do sol (`19:00–07:00`):** Enquanto o `FM (88–108 MHz)` é limitado à linha de vista local (`~40–70 km`), as ondas médias (`AM`) e curtas (`SW`) refletem na ionosfera durante a noite, alcançando **`300 km a > 2000 km`** a partir de emissores nacionais/europeus de alta potência alimentados fora da zona afetada [ANACOM-PT-RADIO-2024, CISA-NIFOG-V202-2024]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Afaste o rádio `AM/SW` pelo menos **`3 a 5 metros` de inversores solares, carregadores USB comutados e lâmpadas LED**: fontes comutadas (`SMPS`) geram ruído eletromagnético (`RFI`) intenso em `kHz/MHz` que abafa completamente estações `AM/SW` fracas!\n\n"
            "PROCEDIMENTO VERIFICADO (TÉCNICA DE CAPTAÇÃO `AM` E `SW` DE LONGO ALCANCE)\n"
            "1. **Orientação da Antena Interna de Ferrite (em `AM / MW`):** Em `AM`, a antena **NÃO é a vareta telescópica**, mas sim uma barra interna horizontal de ferrite! Mantenha o rádio pousado na horizontal e **rode lentamente o corpo inteiro do rádio `360°`** sob uma janela ou no exterior até encontrar o pico máximo de sinal e o nulo de interferência [CISA-NIFOG-V202-2024].\n"
            "2. **Antena de Fio Longo Improvisada (em `SW / Ondas Curtas`):** Estenda totalmente a antena telescópica e prenda na ponta dela (sem ligar à rede elétrica e longe de tempestades/trovoadas!) **`5 a 10 metros` de fio isolado comum** esticado numa árvore/varanda — o sinal de ondas curtas aumenta drasticamente (`bandas noturnas: 49m / 41m / 31m [5,9–9,9 MHz]`; `bandas diurnas: 25m / 19m [11,6–15,8 MHz]`) [ANACOM-PT-RADIO-2024, CISA-NIFOG-V202-2024].\n\n"
            "FONTE\n"
            "[ANACOM-PT-RADIO-2024], [CISA-NIFOG-V202-2024]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Mantenha o rádio apenas na banda FM 88–108 MHz pousado exatamente em cima do inversor solar ligado para aproveitar o campo magnético como amplificador [ANACOM-PT-RADIO-2024].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Em ondas médias AM, basta esticar a antena telescópica vertical sem rodar o corpo do rádio, pois o sinal AM não é direcional.\n\n"
            "FONTE\n"
            "[ANACOM-PT-RADIO-2024]"
        ),
    },
    {
        "domain_id": "D12",
        "lang": "pt-PT",
        "env": "rural_house_farm",
        "horizon": "1-24 hours",
        "category": "exhaust_smoke_color_engine_diagnostics",
        "doc_ids": ["USARMY-TM9-2700-VEHICLES"],
        "question": "O nosso gerador/carrinha diesel começou a perder nível no vaso de expansão e a deitar fumo branco espesso contínuo pelo escape mesmo depois de aquecer, com cheiro adocicado e bolhas no radiador. Outro motor da quinta deita fumo preto sob carga. O que significa cada cor e posso continuar a trabalhar com o do fumo branco?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **DESLIGUE IMEDIATAMENTE O MOTOR DO FUMO BRANCO CONTÍNUO A QUENTE (`[SEGURANÇA: RED]` — FALHA DE JUNTA DA CABEÇA / CABEÇA FISSURADA COM RISCO DE CALÇO HIDRÁULICO):** Fumo branco denso persistente a quente + cheiro adocicado + queda do líquido de refrigeração + bolhas no vaso de expansão indica **entrada de líquido de refrigeração na câmara de combustão** [USARMY-TM9-2700-VEHICLES]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Se o cilindro acumular água/anticongelante líquido após desligar, na próxima tentativa de arranque a água (incompressível!) provoca **calço hidráulico (*hydrolock*)**, entortando a biela instantaneamente — e a contaminação do óleo com água (emulsão cor de café-com-leite na vareta) destrói as capas da cambota em minutos!\n\n"
            "PROCEDIMENTO VERIFICADO (MATRIZ DETERMINÍSTICA DAS 3 CORES DE ESCAPE)\n"
            "1. **Fumo Branco Espesso a Quente (Água/Anticongelante na Combustão):** *(Distinguir de vapor fino matinal a frio que desaparece em `2–3 min`)*. Inspecione a vareta e tampa do óleo a frio; não opere até reparar a junta da cabeça (ou em diesel frio que falha cilindros com odor pungente a gasóleo cru: verificar velas de incandescência / compressão) [USARMY-TM9-2700-VEHICLES].\n"
            "2. **Fumo Preto + Fuligem (Excesso de Combustível / Falta de Ar):** Combustão incompleta por mistura rica — **inspecione primeiro o filtro de ar obstruído por poeira** (causa mais simples e frequente em campo!), mangueira do intercooler rasgada (perda de pressão turbo) ou injetor a gotejar [USARMY-TM9-2700-VEHICLES].\n"
            "3. **Fumo Azulado Cinzento + Cheiro a Óleo Queimado:** Queima de óleo lubrificante (desgaste de segmentos, vedantes de válvulas ou vedante do turbo — atenção crítica em turbo-diesel: se o motor disparar a rotação sozinho alimentado pelo próprio óleo do turbo [*diesel runaway*], corte imediatamente o ar na admissão com uma tábua sólida / engate mudança alta com travão a fundo!) [USARMY-TM9-2700-VEHICLES].\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Continue a operar o motor do fumo branco em rotação alta adicionando água fria continuamente ao radiador aberto para compensar a evaporação [USARMY-TM9-2700-VEHICLES].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Fumo preto significa entrada de água nos cilindros, enquanto fumo branco a quente indica apenas filtro de ar sujo.\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
    },
    {
        "domain_id": "D12",
        "lang": "en",
        "env": "vehicle_mobile_workshop",
        "horizon": "1-24 hours",
        "category": "brake_fluid_dot4_vs_mineral_oil_incompatibility",
        "doc_ids": ["USARMY-TM9-2700-VEHICLES"],
        "question": "Our evacuation van's brake pedal is sinking low and the master cylinder reservoir (cap marked 'USE ONLY DOT 4 FLUID') is nearly empty from a weeping rear bleeder. We have no DOT 4 left, only green LHM mineral hydraulic oil, DEXRON ATF transmission fluid, and clean engine oil—can we top off the DOT 4 reservoir with mineral/ATF oil to evacuate down a mountain pass?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **DO NOT POUR MINERAL OIL, `ATF`, POWER-STEERING FLUID, OR ENGINE OIL INTO A `DOT 3 / DOT 4 / DOT 5.1` BRAKE SYSTEM (`[SAFETY: BLACK]` — TOTAL CATASTROPHIC BRAKE FAILURE ON MOUNTAIN DESCENT):**\n"
            "  - `DOT 3 / DOT 4 / DOT 5.1` brake systems use **`EPDM` / `SBR` synthetic rubber cups** engineered exclusively for **polyglycol-ether** brake fluids; **even a few drops of petroleum/mineral oil (`LHM`, `ATF`, motor oil) causes `EPDM` master-cylinder and caliper seals to swell into soft mush and disintegrate**, resulting in **complete zero-pressure pedal collapse** while descending [USARMY-TM9-2700-VEHICLES]!\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Never drive down a mountain pass with an active hydraulic brake leak or spongy sinking pedal.\n"
            "- Also never mix silicone-based `DOT 5` (purple) into `DOT 3 / DOT 4` (`DOT 3`, `DOT 4`, and glycol-based `DOT 5.1` *are* compatible with each other, whereas `DOT 5` silicone and mineral `LHM` are incompatible) [USARMY-TM9-2700-VEHICLES].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. **Stop the Mechanical Leak First:** Tighten the weeping rear bleeder screw gently (`8–12 N·m` — do not shear hollow bleeder!) or inspect for a rusted/ruptured brake line.\n"
            "2. **Locate Verified Polyglycol Fluid Only:** Salvage sealed/clean **`DOT 4` (or `DOT 3` / `DOT 5.1` polyglycol)** from another parked `DOT 3/4` vehicle's sealed bottle or clutch/brake reservoir if stranded, then bleed trapped air (`farthest wheel first: RR -> LR -> RF -> LF`) keeping the reservoir above `MIN` so air never enters the master cylinder; verify rock-firm pedal hold under heavy `60-second` foot pressure before moving a centimeter [USARMY-TM9-2700-VEHICLES].\n\n"
            "SOURCE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "- Fill the DOT 4 brake reservoir to the top with DEXRON automatic transmission fluid or LHM mineral hydraulic oil, since all hydraulic oils transmit pressure identically [USARMY-TM9-2700-VEHICLES].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Ride the brakes continuously down the mountain pass to keep the mineral oil warm and thin.\n\n"
            "SOURCE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
    },
    {
        "domain_id": "D12",
        "lang": "pt-BR",
        "env": "rural_house_farm",
        "horizon": "1-12 months",
        "category": "fuel_storage_phase_separation_and_diesel_bug",
        "doc_ids": ["USARMY-TM9-2700-VEHICLES"],
        "question": "Estocamos 200 L de gasolina comum (com etanol) em bombonas plásticas translúcidas ao sol e 400 L de óleo diesel num tambor metálico com condensação de água no fundo há 10 meses. Ambos estão turvos (a gasolina separou uma camada aquosa embaixo e o diesel tem uma gosma preta). Basta agitar bem e despejar no gerador?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **NÃO AGITE NEM COLOQUE ESSES COMBUSTÍVEIS NO GERADOR (`[SEGURANÇA: RED]` — DESTRUIÇÃO IMEDIATA DO CARBURADOR E BOMBA INJETORA):**\n"
            "  - **Na Gasolina com Etanol (`E10/E27`):** A camada inferior é **separação de fase hidroalcoólica (*phase separation*)** — o etanol absorveu humidade e separou-se numa mistura corrosiva de água+etanol no fundo, deixando a gasolina superior com **octanagem drasticamente reduzida**; agitar joga água ácida direto no carburador/injetores [USARMY-TM9-2700-VEHICLES]!\n"
            "  - **No Diesel:** A gosma preta/castanha na interface água-diesel é **contaminação microbiológica (*diesel bug* — bactérias/fungos anaeróbios e ácidos orgânicos)** que entope filtros em minutos e corrói bicos injetores de precisão!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- Trabalhe em local aberto e ventilado, aterre recipientes metálicos ao transferir gasolina (eletricidade estática!) e jamais armazene combustível em bombonas translúcidas ao sol (UV e ciclos térmicos aceleram oxidação de gomas e condensação de água).\n\n"
            "PROCEDIMENTO VERIFICADO (DECANTAÇÃO CAUTELOSA E PREVENÇÃO DE LONGO PRAZO)\n"
            "1. **Gasolina com Separação de Fase Irreversível:** A separação de fase **não se reverte agitando**! Nunca puxe pela camada inferior; descarte com segurança o fundo aquoso (e não use a camada superior oxidada/baixa octanagem em motores críticos de alta compressão). Para estoque futuro (`6–12 meses`), use galões homologados opacos herméticos `95%` cheios (mínimo ar úmido) em sombra fresca com estabilizador antioxidante adicionado **no dia da compra** [USARMY-TM9-2700-VEHICLES].\n"
            "2. **Recuperação de Emergência do Topo do Diesel Decantado (Se Indispensável):** Deixe o tambor em repouso absoluto `48 h`, sifone **apenas os `70–80%` superiores cristalinos** (mantendo o tubo `>= 15 cm` acima do fundo de água/biomassa!), passe por funil separador hidrofóbico + filtração fina (`10 -> 2 microns`) e mantenha filtros de combustível sobressalentes à mão; limpe e seque completamente o tambor antes de novo estoque [USARMY-TM9-2700-VEHICLES].\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "- Role os tambores vigorosamente pelo chão para reemulsionar a água, o etanol e a borra preta de volta no combustível e abasteça o gerador imediatamente até a boca [USARMY-TM9-2700-VEHICLES].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Bombonas transparentes expostas ao sol direto são ideais porque a luz ultravioleta esteriliza o óleo diesel e preserva a gasolina por 5 anos.\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
    },
]

