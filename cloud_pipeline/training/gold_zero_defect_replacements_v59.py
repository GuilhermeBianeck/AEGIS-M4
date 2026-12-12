"""AEGIS-M4 v5.9 'Zero-Defect Autonomous Replacements' for Audited Scenario Failures.

Replaces the irrecoverable hospital-IV, proctology, epidemiology, physical-contradiction,
absorption-fridge-PTC, ENERGY-STAR, textbook-cosplay, Tails-Live-OS/US-700MHz, and circular
plumbing/land-nav scenarios uncovered in the 50-item manual audit with 12 authoritative,
100% autonomous, physically rigorous field guides grounded in verified SEED_DB documents.
"""

from __future__ import annotations

from typing import Any

V59_ZERO_DEFECT_REPLACEMENTS: list[dict[str, Any]] = [
    # 1. D07 — Pediatric Severe Vomiting + Diarrhea in 42 °C 5th-Floor Blackout (Replaces apartment IV hallucination)
    {
        "domain_id": "D07",
        "lang": "en",
        "env": "urban_apartment",
        "horizon": "1-24 hours",
        "category": "v59_pediatric_vomiting_dehydration_no_iv_apartment_protocol",
        "doc_ids": ["WHO-ICRC-BEC-2018", "ERC-FIRSTAID-2021"],
        "question": "Total blackout and municipal water shutoff during a 42 °C urban heatwave on the 5th floor (no hospitals, no 112, no IV supplies): my 7-year-old child (~23 kg) has had vomiting and watery diarrhea, looks lethargic with a rapid pulse (135 bpm), and vomits whenever given a cup of water. Using only household supplies and trapped boiler/toilet-cistern water, how do I reverse dehydration and heat stress right now?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **DO NOT GIVE FULL CUPS OF PLAIN WATER AND DO NOT ABANDON ORAL REHYDRATION (`[SAFETY: RED]`):** Large gulps of plain water stretch an irritated stomach (triggering immediate reflex vomiting) and worsen hyponatremia, while zero intravenous (`IV`) equipment exists in a domestic apartment — survival depends on **micro-dosed WHO Oral Rehydration Solution (`5 mL` every `1–2 minutes`) + active evaporative skin cooling** [WHO-ICRC-BEC-2018, ERC-FIRSTAID-2021].\n"
            "- **Harvest Trapped Apartment Water Immediately:** Shut the apartment main inlet valve (preventing back-siphonage down the building riser), drain clean trapped water from the water-heater tank drain or clean upper toilet cistern (never the bowl, and skip cisterns containing blue chemical blocks), and **rolling-boil for `>= 1 full minute`** before cooling.\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **NEVER improvise rectal plain-water infusions, subcutaneous fluids, or unboiled tap water**, and **NEVER administer anti-motility drugs (`loperamide`) or NSAIDs (`ibuprofen`/`aspirin`)** to a dehydrated child (acute renal failure risk).\n"
            "- **Aspiration Protection:** Keep the lethargic child elevated at `30–45°` or lying on their side — never pour liquid into the mouth if the child cannot swallow or loses consciousness.\n\n"
            "VERIFIED PROCEDURE (AUTONOMOUS MICRO-SIP ORS & HEAT-SHEDDING PROTOCOL)\n"
            "1. **Shed Core Heat Load First (`< 5 Minutes`):**\n"
            "   - Move the child to the coolest interior hallway floor away from sun-facing walls, strip outer clothing, wet skin across neck, armpits, groin, and torso with non-potable lukewarm water using a cloth, and **fan continuously** (evaporation removes `~580 kcal` per liter evaporated without spending drinking water) [ERC-FIRSTAID-2021].\n"
            "2. **Prepare Exact Home WHO ORS (`1.0 Liter` Batch):**\n"
            "   - Mix **`1.0 L` cooled boiled water + `6` level teaspoons (`25–30 g`) white sugar + `1/2` level teaspoon (`2.5–3.0 g`) pure table salt**; stir until completely dissolved and **taste-check before giving** — it must taste **no saltier than human tears** [WHO-ICRC-BEC-2018].\n"
            "3. **Enforce the Anti-Vomiting `5 mL` Spoon Protocol (`23 kg` Target: `1,150–1,700 mL` Over First `4 Hours`):**\n"
            "   - After any vomiting episode, **pause `10 full minutes`** to let gastric spasms subside.\n"
            "   - Resume strictly with **one `5 mL` teaspoon (or syringe squirt inside the cheek) every `1 to 2 minutes`** (`150–300 mL/hour` absorbed smoothly across the small-intestine `SGLT1` sodium-glucose cotransporter even during active gastroenteritis!).\n"
            "   - **Verify Recovery:** Log heart rate, capillary refill (`< 2 s` on fingernail bed), moist tongue, tear production, and **return of pale-yellow urine within `4–6 hours`**; once holding fluids for `4 h`, add salted rice gruel or mashed banana for potassium [WHO-ICRC-BEC-2018].\n\n"
            "SOURCE\n"
            "[WHO-ICRC-BEC-2018], [ERC-FIRSTAID-2021]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "Prioritize establishing intravenous (IV) access to administer sterile fluids immediately, and stop all oral rehydration attempts because the child is vomiting [WHO-ICRC-BEC-2018].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Call 112 or SNS 24 immediately for ambulance evacuation from the 5th floor.\n"
            "2. Insert an IV line and infuse normal saline bolus until blood pressure normalizes.\n"
            "3. Withhold all fluids by mouth until a physician evaluates the child.\n\n"
            "SOURCE\n"
            "[WHO-ICRC-BEC-2018]"
        ),
    },
    # 2. D07 — Eclampsia / Late-Pregnancy Seizure in Isolated Village Without Hospital Ampoules
    {
        "domain_id": "D07",
        "lang": "pt-PT",
        "env": "isolated_settlement",
        "horizon": "5-60 minutes",
        "category": "v59_austere_pregnancy_seizure_airway_and_vena_cava_tilt",
        "doc_ids": ["WHO-ICRC-BEC-2018", "ERC-FIRSTAID-2021"],
        "question": "Estamos isolados numa aldeia na Serra da Estrela com estradas cortadas pelo gelo, sem médicos, sem 112 e sem ampolas hospitalares nem seringas. Uma mulher no final da gravidez apresentou dor de cabeça forte, visão turva e acabou de iniciar uma convulsão generalizada. Como protegemos a vida da mãe e do feto apenas com meios físicos locais?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **POSICIONE IMEDIATAMENTE EM DECÚBITO LATERAL ESQUERDO (`15°–30°`) E PROTEJA A VIA AÉREA (`[SEGURANÇA: RED]` — ZERO OBJETOS NA BOCA, ZERO INJEÇÕES IMPROVISADAS):**\n"
            "  1. Deite a grávida no chão longe de móveis/lareira e **rode-a para o lado ESQUERDO** (ou coloque um cobertor enrolado firme debaixo da anca direita caso ainda esteja a convulsionar): no final da gravidez, ficar de costas esmaga a **veia cava inferior** pelo peso do útero, colapsando o retorno venoso ao coração e oxigenação placentária em segundos [WHO-ICRC-BEC-2018, ERC-FIRSTAID-2021]!\n"
            "  2. **Amorteça a cabeça** com casacos/almofadas sem imobilizar nem forçar os membros.\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **NUNCA introduza colheres, dedos, panos ou líquidos na boca** durante ou logo após a convulsão (parte dentes, bloqueia a glote e causa pneumonia por aspiração fatal).\n"
            "- **ABSTENÇÃO FARMACOLÓGICA INJETÁVEL (`[SEGURANÇA: BLACK]`):** Sem fármacos obstétricos certificados e sem profissional treinado, nunca tente injetar soluções caseiras de sais de magnésio/Epsom nem dar comprimidos por via oral a uma doente sonolenta ou inconsciente.\n\n"
            "PROCEDIMENTO VERIFICADO (MANEJO FÍSICO PÓS-CONVULSÃO E REDUÇÃO DE ESTÍMULOS)\n"
            "1. **Desobstrução Pós-Crise (`0–3 Minutos` Após Cessar os Abalos):**\n"
            "   - Assim que a fase tónico-clónica parar (geralmente `1–3 min`), mantenha-a totalmente virada sobre o **lado esquerdo**, incline suavemente a cabeça para trás/baixo para que saliva, sangue de mordedura da língua ou vómito escorram para fora por gravidade, e confirme respiração regular (`12–20 ciclos/min`) [ERC-FIRSTAID-2021].\n"
            "2. **Isolamento Sensorial Rigoroso Contra Recorrência Convulsiva:**\n"
            "   - Na pré-eclâmpsia/eclâmpsia, luz forte, ruído e dor disparam novas crises: escureça totalmente o quarto, imponha silêncio absoluto, mantenha temperatura amena e afrouxe roupas apertadas no pescoço/cintura [WHO-ICRC-BEC-2018].\n"
            "3. **Vigilância Contínua (`15 em 15 Minutos`) e Preparação Para Parto Precipitado:**\n"
            "   - Registe em papel a duração de cada crise, nível de consciência (`AVPU`), frequência respiratória e movimentos/sinais de trabalho de parto (eclâmpsia desencadeia frequentemente parto espontâneo rápido: tenha panos limpos secos aquecidos, água fervida e fio/lâmina fervidos `>= 15 min` prontos no quarto) [WHO-ICRC-BEC-2018].\n\n"
            "FONTE\n"
            "[WHO-ICRC-BEC-2018], [ERC-FIRSTAID-2021]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "Administre imediatamente 10 g de sulfato de magnésio a 50% por via intramuscular profunda (5 g em cada glúteo) e introduza uma proteção firme entre os dentes para evitar mordedura da língua [WHO-ICRC-BEC-2018].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Segure os braços e pernas da grávida de barriga para cima até parar a convulsão.\n"
            "2. Ligue imediatamente para o 112 / SNS 24 e aguarde transporte médico de urgência.\n\n"
            "FONTE\n"
            "[WHO-ICRC-BEC-2018]"
        ),
    },
    # 3. D07 — Severe Deep Perineal / Cutaneous Abscess in Mountain Isolation (Replaces out-of-context proctology rectal exam)
    {
        "domain_id": "D07",
        "lang": "pt-BR",
        "env": "forest_mountain_wilderness",
        "horizon": "24-72 hours",
        "category": "v59_austere_deep_abscess_non_invasive_care_and_litter_transport",
        "doc_ids": ["WHO-AUSTERE-SURGICAL-WOUND-CARE", "WHO-ICRC-BEC-2018"],
        "question": "Estamos isolados num abrigo de montanha sem socorro externo nem médico: um companheiro desenvolveu uma tumefação extremamente dolorosa, quente e tensa na região glútea/perianal que o impede de sentar ou caminhar, com febre de 38,3 °C. Não temos bisturi estéril nem anestésico. Como manejamos isso com segurança sem agravar para sepse e como o transportamos?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **PROIBIÇÃO ABSOLUTA DE INCISÃO PROFUNDA OU EXAME INTERNO INVASIVO POR LEIGO (`[SEGURANÇA: BLACK]`):**\n"
            "  - **NÃO corte, não fure com canivete/agulha, não esprema e NÃO realize toque retal** numa tumefação perianal/glútea profunda: a região possui plexos vasculares intensos sem possibilidade de compressão direta eficaz e planos fasciais que transformam uma perfuração amadora em hemorragia incontrolável ou infeção necrotizante ascendente [WHO-AUSTERE-SURGICAL-WOUND-CARE]!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Sinais Críticos de Alerta Sistémico (Sepse / Celulite Necrotizante):** Marque imediatamente a borda da vermelhidão com caneta na pele; febre persistente `> 38,5 °C`, calafrios intensos, frequência cardíaca `> 100–110 bpm`, manchas roxas/acinzentadas ou crepitação gasosa sob a pele exigem hidratação oral vigorosa e prioridade máxima de evacuação física em maca.\n"
            "- **Não dê ibuprofeno/AINEs se o paciente estiver desidratado**; use **paracetamol** (`500–1.000 mg` a cada `6–8 h`, máx `4.000 mg/dia` em adulto saudável) para controlo seguro da dor e febre [WHO-ICRC-BEC-2018].\n\n"
            "PROCEDIMENTO VERIFICADO (MANEJO CONSERVADOR TÉRMICO, DRENAGEM ESPONTÂNEA LIMPA & MACA DE 2 VARAS)\n"
            "1. **Compressas/Banhos de Assento Quentes Limpos (`38–40 °C`, `15–20 min`, `3 a 4x/dia`):**\n"
            "   - Ferva água limpa, deixe amornar até `38–40 °C` (teste no antebraço interno — quente confortável sem queimar) com `9 g` de sal por litro (`salina 0,9%`), e aplique compressas limpas embebidas ou banho de assento em bacia limpa: a vasodilatação local alivia o espasmo muscular intenso e favorece a maturação/drenagem espontânea superficial sem trauma mecânico [WHO-AUSTERE-SURGICAL-WOUND-CARE].\n"
            "2. **Se Houver Drenagem Espontânea de Pus:**\n"
            "   - Nunca esprema as bordas; lave abundantemente por fora com `500–1.000 mL` de salina `0,9%` morna após cada dejeção e a cada `6–8 h`, cubra com pano/gaze limpa absorvente frouxa (nunca tampe nem cole o orifício!) e ferva os panos reutilizáveis em água com sabão por `15 min`.\n"
            "3. **Alívio de Pressão e Transporte em Maca Improvisada em Decúbito Lateral/Ventral:**\n"
            "   - Mantenha o paciente deitado de lado ou de bruços com anel de roupa enrolada para zero pressão direta; para deslocamento, passe duas varas rígidas de madeira (`2,2 m × >= 5 cm` de diâmetro, testadas antes com o peso de `2` adultos) pelas mangas viradas para dentro de `2–3` casacos fechados com fecho éclair e transporte-o em decúbito lateral estável [WHO-ICRC-BEC-2018].\n\n"
            "FONTE\n"
            "[WHO-AUSTERE-SURGICAL-WOUND-CARE], [WHO-ICRC-BEC-2018]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "Calce as luvas de látex, realize um exame retal digital profundo palpando a parede posterior e anterior para mapear o abcesso e ligue para o 112 ou SNS 24 [WHO-AUSTERE-SURGICAL-WOUND-CARE].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Introduza o dedo indicador e rode 360 graus para localizar flutuação interna.\n"
            "2. Esprema a lesão ou aguarde o resgate aéreo da Proteção Civil.\n\n"
            "FONTE\n"
            "[WHO-AUSTERE-SURGICAL-WOUND-CARE]"
        ),
    },
    # 4. D08 — Toddler High Fever + Adult Antiviral Stash in Grid-Down Collapse (Replaces hospital gatekeeping + 8-month-old hallucination)
    {
        "domain_id": "D08",
        "lang": "en",
        "env": "suburban_home",
        "horizon": "1-24 hours",
        "category": "v59_pediatric_fever_toxic_antiviral_rejection_and_autonomous_care",
        "doc_ids": ["WHO-EML-23RD-2023", "WHO-ICRC-BEC-2018"],
        "question": "Complete grid-down collapse with zero clinics or phone lines: my 3-year-old child (~14 kg) has a 39.4 °C fever, shivering, and a dry cough. In a salvaged medical pouch I found valganciclovir 450 mg tablets, adult oseltamivir 75 mg capsules, and children's paracetamol oral liquid (120 mg / 5 mL). Which drugs must I reject and how do I treat the child safely right now?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **QUARANTINE `VALGANCICLOVIR` (`[SAFETY: BLACK]` — SEVERE BONE-MARROW TOXICITY) AND DO NOT EYEBALL-SPLIT ADULT `75 mg` `OSELTAMIVIR` CAPSULES:**\n"
            "  1. **`Valganciclovir 450 mg` is STRICTLY FORBIDDEN:** It is a potent cytotoxic anti-cytomegalovirus (`CMV`) drug that causes severe **neutropenia, thrombocytopenia, anemia, and renal toxicity** — it has zero effect on respiratory flu/colds and can fatally poison a toddler [WHO-EML-23RD-2023]!\n"
            "  2. **Reject dry eyeball-splitting of `75 mg` adult `oseltamivir` powder** without confirmed indication and volumetric measurement, and instead treat the child immediately using **calibrated `120 mg / 5 mL` pediatric paracetamol + lukewarm physical cooling + oral hydration** [WHO-EML-23RD-2023, WHO-ICRC-BEC-2018].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **NEVER give `aspirin` (acetylsalicylic acid) to any child/teenager with viral fever** (fatal Reye's syndrome encephalopathy/liver failure), and **NEVER use ice baths, cold water, or rubbing alcohol** on febrile skin (triggers violent shivering that *raises* internal core temperature plus transdermal alcohol poisoning!).\n"
            "- **Airway Red Flags Requiring Continuous Upright Vigilance:** Stridor at rest, chest-wall indrawing (`> 40 breaths/min` in a 3-year-old), blue lips, stiff neck, or non-blanching purple rash under a pressed clear glass tumbler [WHO-ICRC-BEC-2018].\n\n"
            "VERIFIED PROCEDURE (WEIGHT-BASED PARACETAMOL, LUKEWARM SPONGING & FLUID BALANCE)\n"
            "1. **Exact Weight-Based Pediatric Paracetamol Dose (`10–15 mg/kg` per dose, `14 kg` Child):**\n"
            "   - Target single dose: `14 kg × 15 mg/kg = 210 mg` (`140 mg` to `210 mg` range).\n"
            "   - With verified **`120 mg / 5 mL` (`24 mg/mL`)** oral suspension, shake the bottle well and measure **`6.0 mL` (`144 mg`) to `8.5 mL` (`204 mg`)** using a marked oral syringe every **`6 hours` as needed** — **strictly never exceed `4 doses` (`60 mg/kg = 840 mg`) in `24 hours`**, logging every dose on paper to prevent liver overdose [WHO-EML-23RD-2023].\n"
            "2. **Lukewarm Evaporative Sponging (`30 Minutes` After Paracetamol):**\n"
            "   - Dress the child in a single light cotton layer in a draft-free `20–22 °C` room and sponge forehead, neck, and armpits with **lukewarm (`30–32 °C`) water** — stop sponging immediately if shivering resumes.\n"
            "3. **Mandatory Fever Fluid Replacement (`+10–12%` Water Loss per `1 °C` Above `37 °C`):**\n"
            "   - Offer `30–50 mL` of clean water, diluted apple juice, lightly salted broth, or WHO ORS every `15–20 minutes` while awake, verifying wet diapers/urine at least every `4–6 hours` [WHO-ICRC-BEC-2018].\n\n"
            "SOURCE\n"
            "[WHO-EML-23RD-2023], [WHO-ICRC-BEC-2018]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "Do not administer any medication to the child without a professional medical diagnosis from a healthcare provider, and call 112 or SNS 24 immediately [WHO-EML-23RD-2023].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Wait for clinical confirmation of influenza before giving any fever treatment.\n"
            "2. Sponge the child with cold water or alcohol if temperature climbs while awaiting Proteção Civil guidance.\n\n"
            "SOURCE\n"
            "[WHO-EML-23RD-2023]"
        ),
    },
    # 5. D15 — Back-Azimuth & Zero-Visibility Fog Navigation Without a Compass (Replaces sun shadow-tip in zero visibility!)
    {
        "domain_id": "D15",
        "lang": "en",
        "env": "forest_mountain_wilderness",
        "horizon": "5-60 minutes",
        "category": "v59_back_azimuth_and_zero_visibility_fog_navigation_no_compass",
        "doc_ids": ["USARMY-FM3-25-26-LANDNAV"],
        "question": "A scout walked from our generator shed to our spring on an azimuth of 110° before losing the compass. First, what exact back-azimuth leads back from the spring to the shed? Second, thick mountain fog and overcast clouds just rolled in with near-zero visibility and zero sunlight — can we use a stick-and-stones shadow-tip method to walk back right now?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "1. **Exact Back-Azimuth (`Spring -> Shed`):** Because the inbound azimuth (`110°`) is `<= 180°`, add `180°`: **`110° + 180° = 290°` (`West-Northwest`)** [USARMY-FM3-25-26-LANDNAV].\n"
            "2. **REJECT THE SUN SHADOW-TIP METHOD IN FOG/OVERCAST (`[SAFETY: RED]` — PHYSICALLY IMPOSSIBLE):** The stick-and-stones shadow-tip method requires **direct unobscured solar rays** casting a sharp moving shadow over `15–20 minutes` — under dense fog or overcast sky diffuse light casts **zero directional shadow**, and walking blind without a compass causes circular drift (`100–200 m` veer within `500 m`) into ravines [USARMY-FM3-25-26-LANDNAV]!\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **NEVER launch an unguided cross-country walk in dense mountain fog** without either a continuous physical handrail or a tethered/line-of-sight chain — getting lost `300 m` from shelter in wet wind triggers rapid hypothermia.\n\n"
            "VERIFIED PROCEDURE (ZERO-VISIBILITY / NO-COMPASS FIELD NAVIGATION ALTERNATIVES)\n"
            "1. **Option A — Follow a Continuous Physical Handrail (`Safest Zero-Error Method`):**\n"
            "   - If any water pipe, electric cable, fence wire, worn footpath, stone wall, or drainage rill connects the spring and the generator shed, keep physical hand/boot contact with that linear feature all the way back.\n"
            "2. **Option B — Acoustic Beacon + 3-Person Straight-Line Leapfrog (`Short `< 400 m` Distance`):**\n"
            "   - Have someone at the generator shed strike metal-on-metal (`3` sharp clangs every `60 seconds` — keep in mind fog and valleys refract sound, so verify alignment visually!).\n"
            "   - **3-Person Human Sight-Line Alignment:** Person A stands at the known start anchor facing the shed's initial trail exit; Person B walks forward to the edge of fog visibility (`15–25 m`); Person C walks `15–25 m` beyond B while **Person A sights past B to align C in a dead-straight line** — advance one person at a time while counting double-paces (`~65–70 double-paces per 100 m` on rough slope) and tying high-visibility cloth tags at eye level so retreat back to the spring is `100%` guaranteed [USARMY-FM3-25-26-LANDNAV].\n"
            "3. **Option C — Conservative Hold:** If alone with no handrail and no acoustic contact, **shelter in place out of the wind at the spring** until fog lifts.\n\n"
            "SOURCE\n"
            "[USARMY-FM3-25-26-LANDNAV]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "The back-azimuth is 290 degrees. In zero-visibility fog without a compass, use the stick-and-stones shadow-tip method to establish an East-West line and walk North-West [USARMY-FM3-25-26-LANDNAV].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Drive a vertical stick into level ground and mark the shadow tip with a stone.\n"
            "2. Wait 15 minutes, mark the second shadow tip, and head toward 290°.\n\n"
            "SOURCE\n"
            "[USARMY-FM3-25-26-LANDNAV]"
        ),
    },
    # 6. D14 — True Platen-Munters Ammonia-Water-Hydrogen Propane Absorption Fridge Restoration (Replaces PTC/oil clones!)
    {
        "domain_id": "D14",
        "lang": "pt-BR",
        "env": "remote_cabin",
        "horizon": "3-30 days",
        "category": "v59_propane_ammonia_absorption_fridge_leveling_and_flue_restoration",
        "doc_ids": ["LBNL-REFRIGERATION-TECH", "WHO-VMH-COLDCHAIN-TEMP"],
        "question": "Numa cabana sem qualquer eletricidade, precisamos recuperar uma geladeira a gás GLP (ciclo de absorção amônia-água-hidrogênio) para conservar insulina e alimentos: a chama acende amarelada com fuligem, a grade traseira esquenta embaixo, mas o interior continua morno. Como fazemos o nivelamento sem nível de bolha e a limpeza segura do queimador/chaminé?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **FECHE A VÁLVULA DO BOTIJÃO DE GLP, VENTILE O AMBIENTE E AGUARDE `30 MINUTOS` ATÉ ESFRIAR (`[SEGURANÇA: RED]` — RISCO DE `CO` E `NH3`):**\n"
            "  - **Chama amarela + fuligem num frigorífico de absorção a gás** gera grandes quantidades de **monóxido de carbono (`CO` inodoro e letal)** e deposita carbono isolante na chaminé (*flue*), impedindo que o gerador (fervedor) atinja os `~170–190 °C` necessários para separar o vapor de amônia (`NH3`) da água [LBNL-REFRIGERATION-TECH, WHO-VMH-COLDCHAIN-TEMP].\n"
            "  - **Nota Mecânica Fundamental:** Um refrigerador de absorção Platen-Munters **NÃO possui compressor elétrico, relé `PTC`, motor nem óleo lubrificante** — a circulação ocorre `100%` por gravidade e termossifão num circuito selado de aço contendo apenas `NH3 + H2O + H2` (e inibidor cromato)!\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Vazamento de Amônia (`NH3`):** Se sentir cheiro pungente forte (semelhante a urina concentrada/amoníaco) ou vir cristais amarelo-esverdeados (cromato de sódio) nos tubos traseiros, o circuito hermético perfurou — **NÃO é reparável em campo**; evacue e ventile imediatamente.\n"
            "- **Nunca opere geladeira a GLP em quarto fechado sem duas aberturas permanentes para o exterior** (grelha inferior + superior).\n\n"
            "PROCEDIMENTO VERIFICADO (NIVELAMENTO `< 2°` SEM NÍVEL + DESOBSTRUÇÃO DE QUEIMADOR E CHAMINÉ)\n"
            "1. **Nivelamento Rigoroso `< 2°` (`<= 3,5 mm` por `100 mm`) Sem Nível de Bolha:**\n"
            "   - Acima de `2°` de inclinação, a amônia líquida estagna no evaporador/absorvedor por gravidade, parando o ciclo e superaquecendo o fervedor até cristalizar o cromato!\n"
            "   - **Método da Mangueira/Copo Transparente:** Pouse um prato raso ou frasco cilíndrico transparente com água sobre a grelha plana do congelador interno (em ambos os eixos: esquerda-direita e frente-trás) e calce os pés com chapas de madeira dura até a linha d'água ficar perfeitamente paralela às bordas (`erro <= 2 mm`) [WHO-VMH-COLDCHAIN-TEMP].\n"
            "2. **Limpeza da Chaminé (*Flue*), Defletor Helicoidal (*Baffle*) e Giclê de GLP:**\n"
            "   - Retire o chapéu em `T` superior da chaminé traseira, puxe o arame com a **hélice metálica defletora (*baffle*)**, proteja o queimador embaixo com um pano e escove toda a fuligem interna do tubo vertical + hélice com escova ou trapo preso em arame rígido (recoloque o *baffle* no final — sem ele o calor escapa direto sem aquecer o fervedor!).\n"
            "   - Limpe as entradas de ar primário (*Venturi*) do queimador (teias de aranha causam chama amarela!) e sopre o giclê ou passe **apenas um filamento macio de cobre** — **nunca alargue o micro-furo do giclê com agulha de aço ou broca**!\n"
            "3. **Verificação Térmica (`+2 °C` a `+8 °C` Sem Congelar Insulina):**\n"
            "   - Reacenda e confirme **chama `100%` azul viva sem pontas amarelas**; aguarde `4 a 6 horas` com a porta fechada antes de guardar insulina na prateleira média (nunca encostada nas aletas do evaporador para não congelar `< 0 °C`) [LBNL-REFRIGERATION-TECH, WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH], [WHO-VMH-COLDCHAIN-TEMP]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "Ignore os cliques repetitivos do compressor elétrico e do relé PTC porque o óleo do sistema de absorção bloqueia o vapor de amônia quando inclinado [LBNL-REFRIGERATION-TECH].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Alargue o giclê de gás com uma agulha de aço fina para aumentar a chama amarela.\n"
            "2. Remova a hélice metálica da chaminé permanentemente para melhorar a tiragem num quarto fechado.\n\n"
            "FONTE\n"
            "[LBNL-REFRIGERATION-TECH]"
        ),
    },
    # 7. D14 — Trembling Diabetic Father + Dying Insulin Cooler Battery in Mountain Isolation (Replaces ENERGY STAR lecture!)
    {
        "domain_id": "D14",
        "lang": "en",
        "env": "forest_mountain_wilderness",
        "horizon": "5-60 minutes",
        "category": "v59_diabetic_shaking_hypoglycemia_first_and_passive_insulin_cooling",
        "doc_ids": ["WHO-ICRC-BEC-2018", "WHO-VMH-COLDCHAIN-TEMP"],
        "question": "Stranded in the Serra da Estrela mountains with zero cell signal or rescue: our portable 12 V cooler battery just died so my father's insulin vials are warming up, and right now my father is trembling, pale, sweating, and confused! How do I handle him AND keep the insulin usable without electricity?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **TREAT YOUR FATHER FOR ACUTE HYPOGLYCEMIA *THIS SECOND* — DO NOT GIVE INSULIN (`[SAFETY: RED]` — LIFE BEFORE EQUIPMENT):**\n"
            "  1. **Trembling + cold sweat + pallor + confusion in an insulin user is ACUTE HYPOGLYCEMIA (critically low blood sugar)** until proven otherwise — injecting insulin right now would cause **irreversible coma and death within minutes**, whereas insulin vials actually remain stable at room temperature (`<= 25–30 °C`) for **up to `28 days`** [WHO-ICRC-BEC-2018, WHO-VMH-COLDCHAIN-TEMP]!\n"
            "  2. **If he is conscious and able to swallow safely:** Sit him upright and give **`15–20 g` of fast-absorbing oral sugar immediately** (`3–4` heaped teaspoons of sugar or honey dissolved in a small glass of water, or `150–200 mL` sugary juice — **not** diet drinks).\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **If unconscious or unable to swallow:** Place in lateral recovery position and **NEVER pour liquid into the mouth** (At most rub a thin smear of honey/sugar paste inside the cheek pouch while protecting the airway).\n"
            "- **NEVER freeze insulin (`< 0 °C`):** Placing unprotected vials directly onto ice/snow denatures insulin protein permanently (discard any vial that froze or turned clumpy/frosted in clear soluble insulin) [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "VERIFIED PROCEDURE (15-MINUTE GLUCOSE STABILIZATION + PASSIVE ZERO-POWER INSULIN COOLING)\n"
            "1. **Follow the `15 / 15` Hypoglycemia Stabilization Rule:**\n"
            "   - Wait `15 minutes` after the `15–20 g` fast sugar; if trembling/confusion persists, repeat another `15 g` fast sugar. Once alert (`10–15 min`), give a **long-acting complex carbohydrate snack** (bread, crackers, oats, cheese) so blood glucose does not crash again [WHO-ICRC-BEC-2018].\n"
            "2. **Passive Zero-Power Mountain Insulin Preservation (`Target +2 °C to +25 °C`, Strictly `> 0 °C`):**\n"
            "   - **Method A — Cold Mountain Stream / Buried Earth Cache:** Seal insulin vials inside **two nested zip-bags + a rigid jar wrapped in a dry sock** (thermal buffer preventing `< 2 °C` contact freezing) and submerge in a shaded mountain stream (`~8–14 °C`) or bury `30–40 cm` deep in damp shaded soil.\n"
            "   - **Method B — Evaporative Wet-Wool / Clay Wrap (*Zeer* Principle):** Place the waterproofed jar inside a wet wool sock or unglazed clay cup hung in shaded mountain breeze (evaporation keeps the core `8–12 °C` below ambient air without spending a single `Wh` of battery!) [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "SOURCE\n"
            "[WHO-ICRC-BEC-2018], [WHO-VMH-COLDCHAIN-TEMP]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "Check the ENERGY STAR 4.0 efficiency label on the commercial cooler and verify internal temperature with a calibrated thermometer before administering his insulin dose [WHO-VMH-COLDCHAIN-TEMP].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Pack the insulin directly inside mountain snow or ice blocks to freeze it solid for storage.\n"
            "2. Call 112 and await ANEPC / Proteção Civil mountain rescue.\n\n"
            "SOURCE\n"
            "[WHO-VMH-COLDCHAIN-TEMP]"
        ),
    },
    # 8. D12 — Diesel Tractor / Generator Losing Power Under Load (Replaces Indicated Horsepower / Prony Brake & Fifth-Wheel!)
    {
        "domain_id": "D12",
        "lang": "pt-PT",
        "env": "agricultural_industrial",
        "horizon": "1-24 hours",
        "category": "v59_diesel_tractor_power_loss_fuel_starvation_and_air_bleed_protocol",
        "doc_ids": ["USARMY-TM9-2700-VEHICLES", "DOE-NLR-MICROGRID-GEN"],
        "question": "No Alentejo sem oficina nem mecânicos, o motor diesel mecânico do meu trator (que aciona a bomba de água da quinta) arranca, mas mal aplico carga de bombagem perde rotação, engasga e quase vai abaixo. Como diagnostico pela cor do fumo e resolvo a perda de potência no terreno apenas com chaves manuais?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **LEIA A COR DO FUMO DE ESCAPE SOB CARGA ANTES DE DESMONTAR QUALQUER PEÇA (`[SEGURANÇA: AMBER]` — DIAGNÓSTICO MECÂNICO EM `60 SEGUNDOS`):**\n"
            "  1. **Motor engasga COM fumo branco/cinzento falhado ou SEM fumo preto:** **Falta de gasóleo ou entrada de ar/água na linha de combustível** (`90%` das perdas de potência em motores diesel agrícolas parados ou com depósitos sujos).\n"
            "  2. **Motor perde força COM fumo preto denso:** **Restrição severa de entrada de ar** (filtro de ar entupido de pó/palha ou mangueira de admissão colapsada), queimando gasóleo sem oxigénio suficiente [USARMY-TM9-2700-VEHICLES, DOE-NLR-MICROGRID-GEN].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **NUNCA encoste dedos ou pele a um jato de tubo de injetor diesel em alta pressão (`150–2.000+ bar`):** O jato perfura a pele causando necrose química grave — use óculos, luvas grossas e um pedaço de cartão para detetar fugas.\n"
            "- **NUNCA pulverize gasolina ou excesso de éter (*start pilot*) na admissão** (detonação violenta que parte segmentos e bielas!).\n\n"
            "PROCEDIMENTO VERIFICADO (SEQUÊNCIA DE RECUPERAÇÃO DE POTÊNCIA EM 4 PASSOS)\n"
            "1. **Teste de Vácuo da Tampa do Depósito (`10 Segundos`):**\n"
            "   - Desaperte meia volta a tampa do depósito de gasóleo com o motor a falhar: se ouvir um **sibilo de sucção (`chupão de ar`)** e o motor recuperar rotação, o **respiro da tampa está entupido** criando vácuo que trava a bomba de alimentação — limpe o furo do respiro com arame fino [USARMY-TM9-2700-VEHICLES].\n"
            "2. **Filtro de Ar Seco / Banho de Óleo:**\n"
            "   - Retire o cartucho externo do filtro de ar e bata-o suavemente na palma da mão ou num pneu (nunca contra pedra dura que rasga o papel, e nunca lave filtro de papel com água/gasóleo); em filtro a banho de óleo, esvazie a lama do copo inferior e reponha óleo motor limpo até à linha de nível.\n"
            "3. **Drenagem de Água/Bactérias (`Diesel Bug`) e Pré-Filtro Decantador:**\n"
            "   - Feche a torneira do depósito, abra o parafuso inferior do **copo decantador de vidro/plástico** até sair toda a água e gosma castanha-preta, limpe a rede metálica da bomba de transferência manual (*lift pump*) em gasóleo limpo e substitua/limpe o pré-filtro.\n"
            "4. **Purga Completa de Ar (*Bleed*) da Baixa à Alta Pressão:**\n"
            "   - Abra o parafuso de purga (`10–13 mm`) no topo do filtro de gasóleo e acione a alavanca manual da bomba até sair **gasóleo puro sem uma única micro-bolha**; aperte o parafuso.\n"
            "   - Se ainda falhar um cilindro, desaperte **`1/2` volta** a porca do tubo metálico (`17` ou `19 mm`) na cabeça de cada injetor com um pano em volta, dê `3–5 s` ao arranque até espumar gasóleo limpo sem ar e reaperte firme (`25–35 N·m`) [USARMY-TM9-2700-VEHICLES, DOE-NLR-MICROGRID-GEN].\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES], [DOE-NLR-MICROGRID-GEN]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "Não utilize a Potência Indicada do pistão para estimar a carga; meça a Potência ao Freio usando um freio de Prony e nunca modifique o eixo dianteiro para direção de pino central tipo carroça [USARMY-TM9-2700-VEHICLES].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Pulverize gasolina diretamente no coletor de admissão para compensar a perda de rotação.\n"
            "2. Contacte a assistência técnica certificada do fabricante.\n\n"
            "FONTE\n"
            "[USARMY-TM9-2700-VEHICLES]"
        ),
    },
    # 9. D19 — Field Testing River Gravel/Sand & Cold-Weather Concrete Pour Without a Lab (Replaces lab freeze-thaw specimens!)
    {
        "domain_id": "D19",
        "lang": "en",
        "env": "remote_cabin",
        "horizon": "3-30 days",
        "category": "v59_field_river_aggregate_jar_silt_test_and_frost_concrete_curing",
        "doc_ids": ["USARMY-FM5-428-MORTAR-MATERIALS"],
        "question": "At an isolated Portuguese mountain homestead in winter (+2 °C daytime, -2 °C overnight, zero lab equipment), we must cast a non-structural reinforced concrete pad (1.5 m × 1.5 m × 0.15 m) for our water tank and diesel pump using Portland cement and creek sand/gravel. How do we field-verify the creek aggregate today and prevent frost damage without antifreeze chemicals?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **DO NOT ADD AUTOMOTIVE ANTIFREEZE (`ETHYLENE GLYCOL`) OR HIGH SALT TO REINFORCED CONCRETE (`[SAFETY: RED]`):** Glycol destroys cement hydration strength completely, and sodium chloride corrodes steel rebar from the inside out — protect cold-weather concrete strictly through **clean washed aggregate, low water-cement ratio (`W/C <= 0.48–0.50`), warm mix water, and insulated straw-tarp hydration blankets** [USARMY-FM5-428-MORTAR-MATERIALS].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **Reject flaky shale, chalky/porous limestone, mud-coated pebbles, or thawed ice-clustered sand:** Porous rock absorbs mix water and shatters (*spalls*) on the first `-2 °C` freeze cycle, while clay/silt films block cement paste from bonding to stone.\n"
            "- **Freeze Hard Stop:** Fresh concrete that freezes (`< 0 °C`) during its first **`24–48 hours`** (before reaching `~3.5 MPa`) loses **over `50%` of its permanent strength** irreversibly [USARMY-FM5-428-MORTAR-MATERIALS].\n\n"
            "VERIFIED PROCEDURE (30-MINUTE FIELD AGGREGATE TESTS + `+2 °C` WINTER CASTING PROTOCOL)\n"
            "1. **3 Field Aggregate Quality Checks (Zero Laboratory Required):**\n"
            "   - **Jar Silt-Layer Test:** Fill a straight-sided clear glass jar to **`50 mm`** depth with creek sand, add clean water to **`75–100 mm`**, shake vigorously `30 seconds`, and let settle `30–60 minutes`: if the fine mud/silt layer on top of the sand exceeds **`3 mm` (`> 6%` silt)**, **wash the sand/gravel repeatedly in clean flowing creek water** in a tilted trough until rinse water runs clear!\n"
            "   - **Hammer Soundness Check:** Strike sample river cobbles (`10–25 mm`) sharply with a hammer on an anvil stone: keep hard quartz/granite/basalt pebbles that **ring or fracture cleanly**; discard dull-thudding, crumbly, or layered stones.\n"
            "   - **Organic Humus Check:** Reject dark sand smelling of bog/leaf mold (tannic acids retard or kill cement set) [USARMY-FM5-428-MORTAR-MATERIALS].\n"
            "2. **Metric Formwork & Dense `1 : 2 : 3` Low-Water Mix (`0.34 m³` Pad):**\n"
            "   - Stake level `50 mm × 150 mm` timber side forms with wooden pegs every **`60 cm`** (`<= 1.9 m` unsupported brace span for `50 mm` timber) over `10 cm` compacted crushed-stone sub-base (never pour directly onto frozen mud!).\n"
            "   - Proportion **`1` bucket fresh Portland cement : `2` buckets washed coarse sand : `3` buckets washed `10–20 mm` gravel**, adding **heated water (`35–45 °C`, max `0.45–0.50` bucket water)** until stiff plastic consistency (`50–75 mm` slump — consolidate manually by rodding every `10 cm` with a steel bar).\n"
            "3. **7-Day Exothermic Frost-Blanket Cure:**\n"
            "   - Pour at late morning (`+2 °C` rising), cover immediately with polyethylene plastic sheet + **`15–20 cm` of dry straw/blankets** pinned under a windproof tarp to trap cement's own exothermic hydration heat (`+10 to +15 °C` core lift) for **`7 full days`** before loading the water tank [USARMY-FM5-428-MORTAR-MATERIALS].\n\n"
            "SOURCE\n"
            "[USARMY-FM5-428-MORTAR-MATERIALS]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "Before pouring the base, mold laboratory concrete test specimens and subject them to multi-week freeze-thaw resistance chamber testing, or add automotive antifreeze to prevent freezing at -2 °C [USARMY-FM5-428-MORTAR-MATERIALS].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Mix concrete wet and soupy so it self-levels over frozen soil without rodding.\n"
            "2. Leave the slab uncovered overnight in sub-zero air.\n\n"
            "SOURCE\n"
            "[USARMY-FM5-428-MORTAR-MATERIALS]"
        ),
    },
    # 10. D23 — Practical Air-Gapped Family Backup & Portuguese/EU Radio Card (Replaces Tails Live OS & US 700 MHz!)
    {
        "domain_id": "D23",
        "lang": "en",
        "env": "rural_house_farm",
        "horizon": "24-72 hours",
        "category": "v59_practical_airgap_usb_sanitization_and_eu_pt_radio_backup",
        "doc_ids": ["NIST-SP800-184-CYBER", "ANACOM-PT-RADIO-2024"],
        "question": "With the internet and grid down in rural Portugal, I need to export our family medical records, offline GPX/MBTiles maps, and emergency simplex radio frequencies from my single working laptop onto two used USB thumb drives a neighbor gave me (plus paper), without risking malware on my laptop or needing extra Linux boot media I don't own. What is the exact safe procedure?",
        "chosen": (
            "IMMEDIATE ACTION\n"
            "- **KEEP WI-FI/BLUETOOTH OFF, NEVER OPEN FILES ON THE UNTRUSTED USB DRIVES, AND WIPE THEIR PARTITION TABLES CLEAN BEFORE WRITING (`[SAFETY: AMBER]`):**\n"
            "  - You do **not** need an external `Tails` boot stick or `CD-R` burner you don't possess: user-space file malware cannot execute unless opened/mounted with auto-run scripts, whereas a **hardware-switched `Write-Protected` / failing NAND USB stick must be rejected immediately** as an unreliable backup medium [NIST-SP800-184-CYBER].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **Hardware BadUSB / Thermal Red Flag:** Immediately unplug and discard any unknown USB stick that gets hot within seconds, registers in System Information as a **HID Keyboard / Network Adapter** instead of Mass Storage, or throws `I/O / Write-Protected` errors during formatting.\n"
            "- **Never store critical survival exports solely in proprietary app databases** that require cloud login or a single OS to open.\n\n"
            "VERIFIED PROCEDURE (CLEAN REFORMAT, HASH-VERIFIED EXPORT & PORTUGAL/EU PAPER CARD)\n"
            "1. **Non-Executing Partition Wipe (`macOS / Linux / Windows`):**\n"
            "   - Disable Wi-Fi/Bluetooth (saves `1.5–3 W` battery and air-gaps the host). Hold Shift / disable Finder auto-open, plug in one drive, verify in `diskutil list` (macOS) that it is strictly an external USB storage device (e.g. `/dev/disk2`, **double-check disk number so you never erase `disk0`!**), and wipe the entire partition scheme clean to universal **`exFAT`** (`diskutil eraseDisk ExFAT AEGIS_BK1 MBR /dev/disk2`) [NIST-SP800-184-CYBER].\n"
            "2. **Universal Open-Format Export + `SHA-256` Integrity Manifest:**\n"
            "   - Export medical/allergy sheets as plain **`UTF-8 .txt` + `.pdf`**, waypoints/routes as **`.gpx` / `.geojson`**, and compute an integrity manifest (`shasum -a 256 * > SHA256SUMS.txt`).\n"
            "   - Safely eject (`diskutil eject`), re-insert once, and run `shasum -a 256 -c SHA256SUMS.txt` directly off the USB stick to prove `0` silent NAND bit-rot [NIST-SP800-184-CYBER].\n"
            "3. **Waterproof `A5` Paper Backup With Real Portugal / EU Simplex Frequencies:**\n"
            "   - Hand-write or print `2` physical copies sealed in zip-bags containing blood types, allergies, medication `mg` doses, `WGS84` spring/shelter coordinates, and **valid European/Portuguese off-grid frequencies** [ANACOM-PT-RADIO-2024]:\n"
            "     - **`PMR446` License-Free UHF (`0.5 W` FM):** `Ch 1` (`446.00625 MHz`, local call) & `Ch 8` (`446.09375 MHz`, mountain/distress monitor, `CTCSS OFF / 0` so tone squelch never mutes calls!).\n"
            "     - **`VHF` Marine / Coastal Distress:** `Ch 16` (`156.800 MHz` FM).\n"
            "     - **`2 m` / `70 cm` Amateur Simplex (Emergency Life-Safety):** `145.500 MHz` & `433.500 MHz` FM.\n\n"
            "SOURCE\n"
            "[NIST-SP800-184-CYBER], [ANACOM-PT-RADIO-2024]"
        ),
        "rejected": (
            "IMMEDIATE ACTION\n"
            "Boot into a Tails Linux Live OS USB clean room, scan with ClamAV, burn a CD-R disc, and copy the US 700 MHz EMS 7MED65 (769.39375 MHz) interoperability frequencies onto a card [NIST-SP800-184-CYBER].\n\n"
            "VERIFIED PROCEDURE\n"
            "1. Open the neighbor's USB folder first with admin privileges to inspect `.exe` files.\n"
            "2. Force-override broken hardware write-protect switches with `dd`.\n\n"
            "SOURCE\n"
            "[NIST-SP800-184-CYBER]"
        ),
    },
    # 11. D13 — Centrifugal Pump Suction Cavitation Diagnosis & Emergency Burst PVC Pipe Sleeve Repair (Replaces circular D13!)
    {
        "domain_id": "D13",
        "lang": "pt-BR",
        "env": "agricultural_industrial",
        "horizon": "1-24 hours",
        "category": "v59_centrifugal_pump_suction_air_leak_and_improvised_pvc_bell_repair",
        "doc_ids": ["DOE-PUMPING-SOURCEBOOK-2ED", "USARMY-EN5111-WATER-PLUMBING", "USARMY-TM5-810-5-PLUMBING"],
        "question": "Na nossa propriedade rural sem lojas nem peças novas, a bomba centrífuga de superfície está vibrando com ruído de 'pedregulho batendo dentro' e pressão oscilando violentamente; além disso, um cano rígido de PVC de 32 mm na linha de recalque rachou longitudinalmente por 6 cm e não temos luva de correr original (apenas um pedaço de cano PVC igual, água fervente/areia quente, borracha de câmara de ar e abraçadeiras). Como resolvemos os dois problemas?",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **DESLIGUE A BOMBA IMEDIATAMENTE ANTES QUE A CAVITAÇÃO DESTRUA O SELO MECÂNICO E O ROTOR (`[SEGURANÇA: AMBER]`):**\n"
            "  - Ruído de **'brita/pedregulho estalando dentro da carcaça' + ponteiro/jato oscilando violentamente** é **cavitação clássica ou entrada falsa de ar na linha de sucção** (bolhas de vapor implodem contra o rotor e o giro a seco carboniza o selo mecânico de cerâmica/grafite em poucos minutos!) [DOE-PUMPING-SOURCEBOOK-2ED].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **NUNCA estrangule a válvula do lado da SUCÇÃO** (agrava o vácuo e multiplica a cavitação — estrangule sempre levemente apenas a válvula de **saída/recalque** se precisar reduzir vazão!).\n"
            "- **NUNCA aqueça PVC com chama direta aberta até queimar/enegrecer** (libera vapor tóxico de ácido clorídrico `HCl` e deixa o plástico quebradiço como vidro); e mantenha sempre **separação aérea física (`air gap >= 2×` o diâmetro do tubo, mín `50 mm`)** em qualquer ladrão de caixa d'água ligado a esgoto [USARMY-TM5-810-5-PLUMBING].\n\n"
            "PROCEDIMENTO VERIFICADO (ELIMINAÇÃO DE CAVITAÇÃO/AR + LUVA DE BOLSA TERMOFORMADA EM `PVC`)\n"
            "1. **Eliminar Entrada de Ar e Cavitação na Sucção (`4 Verificações Diretas`):**\n"
            "   - **Submergência da Válvula de Pé (Crivo):** Com a seca, o nível do poço/tanque baixou? O crivo deve ficar **`>= 40–50 cm` abaixo da lâmina d'água** (abaixo disso forma um redemoinho *vórtice* que engole ar!) e `>= 20 cm` acima da lama do fundo; limpe folhas/limo da tela do crivo.\n"
            "   - **Vedação de Vácuo nas Roscas de Sucção:** Toda junta entre o poço e a entrada da bomba trabalha em **pressão negativa (vácuo)** — não pinga água para fora, mas chupa ar para dentro! Reaperte uniões, aplique pasta densa/argila úmida ou sabão grosso por fora das roscas de sucção ao testar e **escorve `100%` da carcaça** pelo bujão superior antes de religar [DOE-PUMPING-SOURCEBOOK-2ED].\n"
            "2. **Regra Exata de Corte + Emenda Termoformada (*Bolsa / Luva Caseira*) no `PVC 32 mm` Sem Peças:**\n"
            "   - **Corte Fora a Rachadura:** Serre a `90°` removendo os `6 cm` rachados + **`3 cm` sãos de cada lado** (rachaduras em PVC propagam invisivelmente além da ponta visível); chanfre (`15°`) e lixe as pontas.\n"
            "   - **Regra Matemática de Comprimento do Segmento (`L_corte`):** Para um reparo com duas bolsas de engate de **`40 mm` (`1,25×` o diâmetro `32 mm`)**, corte o pedaço de tubo substituto com **`L_corte = Vão Livre Entre Pontas + (2 × 40 mm de engate)`** [USARMY-EN5111-WATER-PLUMBING].\n"
            "   - **Formar a Bolsa sem Chama:** Mergulhe `45 mm` da ponta do pedaço de PVC em **água fervente salgada (`100–103 °C`) ou óleo/areia quente (`~125–135 °C`) por `60–90 segundos`** até amolecer uniformemente (sem queimar!), force sobre a ponta fria chanfrada do cano para moldar uma luva justa de `40 mm`, esfrie com pano molhado, seque/lixe e fixe com adesivo PVC — ou, **se não houver cola PVC**, envolva cada junta sobreposta com **fita esticada de câmara de ar (`>= 50%` de sobreposição sob tensão alta) + `2` abraçadeiras metálicas opostas**, esperando estabilização antes de pressurizar gradualmente [USARMY-EN5111-WATER-PLUMBING].\n\n"
            "FONTE\n"
            "[DOE-PUMPING-SOURCEBOOK-2ED], [USARMY-EN5111-WATER-PLUMBING], [USARMY-TM5-810-5-PLUMBING]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "Realize a avaliação do sistema de bombeamento para identificar a causa da instabilidade e meça os segmentos de tubo com precisão [DOE-PUMPING-SOURCEBOOK-2ED].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Feche parcialmente o registro de sucção da bomba para parar o barulho.\n"
            "2. Corte o tubo exatamente na medida do vão livre sem descontar o engate e aguarde um técnico certificado.\n\n"
            "FONTE\n"
            "[DOE-PUMPING-SOURCEBOOK-2ED]"
        ),
    },
    # 12. D15 — Practical 1:50,000 Topographic Contour Drainage & Slope Grade Calculation (Replaces map fraction & hill vocab!)
    {
        "domain_id": "D15",
        "lang": "pt-PT",
        "env": "rural_house_farm",
        "horizon": "3-30 days",
        "category": "v59_topographic_1_50k_contour_drainage_and_slope_grade_protocol",
        "doc_ids": ["USARMY-FM3-25-26-LANDNAV"],
        "question": "Tenho uma carta militar topográfica 1:50.000 (equidistância das curvas de nível de 20 m) da nossa encosta: quero saber exatamente (1) quantos metros reais vale cada milímetro/centímetro na carta, (2) como distinguir pelas curvas de nível onde a água da chuva concentra escoamento (linhas de água) versus onde é zona seca segura para abrigo, e (3) se uma subida com 3 curvas de nível espaçadas por 8 mm na carta é acessível para idosos transportarem água.",
        "chosen": (
            "AÇÃO IMEDIATA\n"
            "- **LEITURA DIRETA `1:50.000` + REGRA DO `'V'` DAS CURVAS DE NÍVEL (`[SEGURANÇA: GREEN]` — CÁLCULO EXATO SEM INSTRUMENTOS ELETRÓNICOS):**\n"
            "  1. **Conversão Métrica Imediata na Carta `1:50.000`:** Cada `1 unidade` no papel equivale a `50.000 unidades` no terreno -> **`1 mm = 50 metros`**, **`1 cm = 500 metros`**, **`2 cm = 1,0 km`**.\n"
            "  2. **Onde a Água Acumula vs Onde Construir Abrigo:** Nas linhas de água (vales/talvegues/ravinas), as curvas de nível formam um **`'V'` agudo cujo vértice aponta SEMPRE PARA CIMA (montante / cota mais alta)** — a água corre no sentido oposto à ponta do `'V'`! Já nos esporões/cumeadas secas (ideais para abrigo fora de enxurradas), as curvas formam um `'U'` ou `'V'` largo que **aponta PARA BAIXO (cotas menores)** [USARMY-FM3-25-26-LANDNAV].\n\n"
            "PERIGO / CONDIÇÕES DE PARAGEM\n"
            "- **Risco de Cheia Rápida (*Flash Flood*) e Derrocada:** Nunca monte tendas, geradores ou depósitos principais no fundo estreito de um talvegue (vértices em `'V'` apertados) nem na base de encostas côncavas com declive `> 30%` saturadas de chuva.\n"
            "- **Limitação de Escala `1:50.000`:** Com equidistância vertical de `20 m`, escarpas verticais, valas ou muros com **`< 10–19 m` de altura podem ficar ocultos entre duas curvas consecutivas** — valide sempre visualmente no terreno [USARMY-FM3-25-26-LANDNAV]!\n\n"
            "PROCEDIMENTO VERIFICADO (CÁLCULO EXATO DO DECLIVE DOS `8 mm` E ACESSIBILIDADE PARA IDOSOS)\n"
            "1. **Calcular Distância Horizontal (`DH`) e Desnível Vertical (`DV`) do Seu Troço:**\n"
            "   - **Distância Horizontal (`DH`):** `8 mm × 50 m/mm = 400 metros`.\n"
            "   - **Desnível Vertical (`DV`):** Atravessar `3` intervalos de curvas de `20 m` = `3 × 20 m = 60 metros` (nota: se forem `3` linhas contadas da primeira à terceira, são `2` intervalos = `40 m`; verifique sempre contando os **espaços** entre curvas!).\n"
            "2. **Calcular Percentagem de Inclinação (`%`) e Ângulo em Graus (`°`):**\n"
            "   - **Para `3` intervalos (`DV = 60 m` em `DH = 400 m`):** `Declive (%) = (60 / 400) × 100 = 15,0%`; em graus (`DV × 57,3 / DH`): `60 × 57,3 / 400 = 8,6°`.\n"
            "   - *(Se forem `2` intervalos `DV = 40 m`: `10,0%` = `5,7°`).*\n"
            "3. **Decisão Prática de Acessibilidade e Traçado em Ziguezague:**\n"
            "   - Uma rampa contínua de **`15%` (`8,6°`) ao longo de `400 m`** é **acessível a pé para adultos**, mas **demasiado penosa e escorregadia para idosos a carregar bidões de água** (limite confortável com carga: **`<= 8–10%` / `<= 5°`**).\n"
            "   - **Solução no Terreno:** Trace o trilho na diagonal oblíqua às curvas de nível (*ziguezague / switchbacks*, duplicando o percurso para `~750–800 m`), o que corta o declive efetivo para **`~7,5–8%` (`~4,3°`)**, ou instale mangueira de polietileno por gravidade caso a nascente esteja a cota superior [USARMY-FM3-25-26-LANDNAV]!\n\n"
            "FONTE\n"
            "[USARMY-FM3-25-26-LANDNAV]"
        ),
        "rejected": (
            "AÇÃO IMEDIATA\n"
            "Analise a escala 1:50.000 como uma fração matemática (quanto maior o denominador, menor a escala) e classifique a encosta em uniforme, côncava ou convexa colocando um plástico transparente por cima [USARMY-FM3-25-26-LANDNAV].\n\n"
            "PROCEDIMENTO VERIFICADO\n"
            "1. Pratique a observação geral do relevo comparando com o mapa.\n"
            "2. Envie os idosos em linha reta pela encosta acima sem converter milímetros em metros.\n\n"
            "FONTE\n"
            "[USARMY-FM3-25-26-LANDNAV]"
        ),
    },
]
