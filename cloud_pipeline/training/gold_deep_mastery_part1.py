"""AEGIS-M4 Deep Field-Mastery SFT Bank — Part 1 (Domains D01 through D12).

Zero boilerplate: every item is a deeply detailed, field-executable survival or DIY engineering
procedure grounded strictly in verified `doc_id`s, with concrete thresholds, verification steps,
stop conditions, missing-tool fallbacks (Law 9), and native PT-PT / PT-BR / EN fluency.
"""

from __future__ import annotations

from cloud_pipeline.training.gold_curriculum import GoldSFTItem

DEEP_MASTERY_PART1: list[GoldSFTItem] = [
    # ===================== D01: Emergency Response =====================
    GoldSFTItem(
        item_id="DEEP-D01-01",
        domain_id="D01",
        environment="urban_apartment",
        time_horizon="0-5 minutes",
        language="pt-PT",
        category="emergency",
        doc_ids=("ANEPC-PT-EMERG-2024", "FEMA-P2064-ARE-YOU-READY"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Começou agora um sismo forte enquanto estou no 4.º andar de um prédio em Lisboa. Devo correr logo pelas escadas ou ficar debaixo do batente da porta?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[FEMA-P2064-ARE-YOU-READY | Earthquake Drop-Cover-Hold] During active shaking: DO NOT run down stairs or run outdoors (falling facade glass/masonry kills); modern doorways are NO stronger than the rest of the room. Immediately DROP to hands and knees, take COVER under a sturdy table/desk away from windows/heavy shelves, and HOLD ON until shaking stops completely. Evacuate by stairs (never elevator) AFTER shaking stops if structural damage, fire, or gas leak is suspected.\n"
            "[ANEPC-PT-EMERG-2024 | Sismo Portugal] Após o sismo, corte gás/eletricidade/água se seguro, leve kit de emergência e calçado resistente (vidros partidos), e aguarde réplicas em espaço aberto."
        ),
        assistant_content=(
            "AÇÃO IMEDIATA (DURANTE O ABALO — 0 A 5 MINUTOS)\n"
            "- **NÃO corra para as escadas nem para a rua** durante o abalo e **NÃO fique no vão da porta** (as portas modernas não são mais resistentes e batem com violência) [FEMA-P2064-ARE-YOU-READY].\n"
            "- Execute já **BAIXAR, PROTEGER, AGUARDAR:** baixe-se de joelhos, proteja cabeça e pescoço debaixo de uma mesa robusta (ou junto a parede interior longe de janelas, espelhos e estantes altas) e agarre-se até o abalo parar completamente [FEMA-P2064-ARE-YOU-READY].\n\n"
            "APÓS O ABALO PARAR\n"
            "1. Calce sapatos fechados/sola grossa (vidros partidos no chão), desligue gás e eletricidade apenas se acessível sem risco de faísca [ANEPC-PT-EMERG-2024].\n"
            "2. Desça pelas **escadas (nunca elevador)** e dirija-se a espaço aberto afastado de fachadas, chaminés e cabos elétricos; prepare-se para réplicas fortes [ANEPC-PT-EMERG-2024; FEMA-P2064-ARE-YOU-READY].\n\n"
            "FONTE\n"
            "- [FEMA-P2064-ARE-YOU-READY | Earthquake Drop-Cover-Hold]; [ANEPC-PT-EMERG-2024 | Sismo Portugal]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D01-02",
        domain_id="D01",
        environment="rural_house_farm",
        time_horizon="5-60 minutes",
        language="en",
        category="emergency",
        doc_ids=("FEMA-P2064-ARE-YOU-READY", "ANEPC-PT-EMERG-2024"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): A severe flood and storm forced us to evacuate our rural house in 15 minutes with two elderly parents and limited trunk space. What is the exact go-bag priority and utility shutoff sequence?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[FEMA-P2064-ARE-YOU-READY | Rapid Evacuation & Shutoff] Utility shutoff order only if dry/safe: (1) Main electrical breaker OFF (never stand in water), (2) Main water valve OFF to protect indoor lines from contamination, (3) Gas valve OFF ONLY if gas smell/damage suspected. Grab-priority hierarchy: (1) Prescription medications + glasses/hearing aids + medical devices, (2) Potable water (>=3 days/person if possible) & IDs/cash, (3) Warm dry layers/rain gear + flashlights/radio/powerbank + AEGIS-M4.\n"
            "[ANEPC-PT-EMERG-2024 | Accountability] Inform an out-of-area family contact of departure time, route, and destination; never drive through flooded roads ('Turn Around, Don't Drown')."
        ),
        assistant_content=(
            "IMMEDIATE ACTION (15-MINUTE EVACUATION PRIORITY)\n"
            "1. **People & Life-Critical Meds First (Minutes 0–5):** pack ALL prescription medications (especially blood pressure, heart, insulin, inhalers), glasses/hearing aids, mobility aids, and printed ID/medical lists [FEMA-P2064-ARE-YOU-READY].\n"
            "2. **Water, Dry Warmth & Comms (Minutes 5–10):** load sealed drinking water, dry warm jackets/blankets, sturdy boots, headlamp/flashlight, powerbank + cables, cash, and AEGIS-M4 [FEMA-P2064-ARE-YOU-READY].\n"
            "3. **Safe Utility Isolation (Minutes 10–13 — DRY AREAS ONLY):** flip the main electrical breaker OFF only if dry, close the main water stopcock, and leave gas ON unless you smell gas or suspect pipe damage [FEMA-P2064-ARE-YOU-READY].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- **NEVER drive into flooded roadways:** 30 cm of moving water floats passenger cars and hides washed-out pavement. Send departure time and destination to an outside contact before signal drops [ANEPC-PT-EMERG-2024].\n\n"
            "SOURCE\n"
            "- [FEMA-P2064-ARE-YOU-READY | Rapid Evacuation & Shutoff]; [ANEPC-PT-EMERG-2024 | Accountability]"
        ),
    ),

    # ===================== D02: Deep Water Engineering & Sanitation =====================
    GoldSFTItem(
        item_id="DEEP-D02-01",
        domain_id="D02",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="pt-PT",
        category="diy_ladder",
        doc_ids=("WHO-HWTS-SODIS-BIOSAND-2011", "WHO-WEDC-WASH-TN01-15"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Num apagão de várias semanas, construí um filtro lento de areia (bio-sand) caseiro num bidão alimentar com brita no fundo e areia fina no topo. A água sai cristalina — posso bebê-la logo sem ferver nem clorar?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[WHO-HWTS-SODIS-BIOSAND-2011 | Bio-Sand Filtration] A properly built bio-sand filter (fine washed sand 0.15–0.30 mm depth >=50 cm over graded gravel underdrain + diffuser plate + 5 cm standing water layer) develops a biological schmutzdecke layer over 2–4 weeks that removes ~90–98% of bacteria and protozoa (>99% Cryptosporidium/Giardia) and turbidity, BUT viral removal is incomplete (~70–90% max) and chemical toxins are NOT removed. Always pair bio-sand filtration with secondary disinfection (boiling, SODIS, or verified chlorination) for high-reliability drinking water.\n"
            "[WHO-WEDC-WASH-TN01-15 | Multi-Barrier WASH] Multi-barrier treatment (clarification/filtration -> disinfection -> safe covered narrow-neck storage) is mandatory in austere settings."
        ),
        assistant_content=(
            "AÇÃO IMEDIATA\n"
            "- **NÃO beba água diretamente do filtro de areia sem desinfeção secundária** — água visualmente cristalina ainda pode conter **vírus entéricos** e bactérias, sobretudo nas primeiras 2 a 4 semanas antes da camada biológica (*schmutzdecke*) amadurecer [WHO-HWTS-SODIS-BIOSAND-2011].\n\n"
            "PROCEDIMENTO VERIFICADO (TRATAMENTO MULTI-BARREIRA)\n"
            "1. **Construção correta da barreira física (filtro bio-sand):** garanta `≥ 50 cm` de areia fina lavada (`0,15–0,30 mm`) sobre camadas graduadas de gravilha/brita, placa difusora no topo (para não escavar a areia ao verter água) e nível de água permanente ~5 cm acima da areia para manter viva a camada biológica [WHO-HWTS-SODIS-BIOSAND-2011].\n"
            "2. **Desinfeção obrigatória pós-filtração:** como a filtração reduziu a turbidez (`< 5 NTU`), a desinfeção seguinte torna-se muito mais eficaz — escolha **fervura (1 min)**, **SODIS (garrafa PET transparente `≥ 6 h` ao sol)** ou **cloração calculada com `% NaOCl` conhecido** em `water_chlorination_calculator` [WHO-WEDC-WASH-TN01-15].\n"
            "3. **Armazenamento seguro:** guarde em recipiente limpo de gargalo estreito com torneira para evitar recontaminação pelas mãos [WHO-WEDC-WASH-TN01-15].\n\n"
            "CONDIÇÕES DE PARAGEM\n"
            "- Filtros de areia e fervura **NÃO removem** combustíveis, pesticidas nem metais pesados — nunca trate água com suspeita química [WHO-HWTS-SODIS-BIOSAND-2011].\n\n"
            "FONTE\n"
            "- [WHO-HWTS-SODIS-BIOSAND-2011 | Bio-Sand Filtration]; [WHO-WEDC-WASH-TN01-15 | Multi-Barrier WASH]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D02-02",
        domain_id="D02",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="en",
        category="diy_ladder",
        doc_ids=("WHO-WEDC-WASH-TN01-15", "WHO-TN-WASH-2013"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): Floodwater submerged our rural dug well (no fuel sheen, muddy surface runoff). Once floodwaters recede, what are the exact steps to remediate and shock-chlorinate the well safely?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[WHO-WEDC-WASH-TN01-15 | TN01 Well Cleaning & Rehabilitation] After flooding: (1) Verify electrical isolation of any submersible pump before work; (2) Confirm NO fuel/pesticide/industrial chemical contamination (if chemical contamination is suspected, shock chlorination WILL NOT make the well safe); (3) Inspect and repair damaged concrete apron/wellhead seal; (4) Pump/bail out muddy stagnant floodwater until incoming water runs visually clear; (5) Calculate well water column volume (V = pi * r^2 * h) and dose to 50–100 mg/L shock chlorine (wash inner walls too), hold 12–24 hours; (6) Pump to waste away from septic/streams until chlorine odor drops to normal potable range (<0.5 mg/L). Do NOT declare water safe without coliform testing — boil or disinfect all drinking water at point-of-use until lab-cleared.\n"
            "[WHO-TN-WASH-2013 | Residual vs Potability] Shock chlorination without post-remediation bacterial testing does not prove sustained potability."
        ),
        assistant_content=(
            "IMMEDIATE ACTION & PRECONDITIONS\n"
            "- Isolate any submerged electric well pump upstream from a dry panel first [WHO-WEDC-WASH-TN01-15].\n"
            "- Confirm NO hydrocarbon sheen, solvent odor, or nearby agricultural pesticide spill entered the well — shock chlorination treats **biological pathogens ONLY** [WHO-WEDC-WASH-TN01-15].\n\n"
            "VERIFIED WELL REMEDIATION PROCEDURE (WHO TN01)\n"
            "1. **Inspect & seal wellhead:** repair cracked concrete aprons, loose covers, and drainage slope so surface runoff cannot re-enter.\n"
            "2. **Pump out silt/mud:** pump or bail out turbid floodwater (avoid pumping dry so fast that walls collapse) until recharge water turns clear.\n"
            "3. **Shock chlorination (50–100 mg/L):** measure well radius and standing water depth to compute exact volume (`V = pi * r^2 * h`), mix verified unscented `% NaOCl` in a bucket, scrub/rinse the upper well lining, pour into the well, agitate, and **let stand 12–24 hours** (prohibit all drinking/bathing during contact time) [WHO-WEDC-WASH-TN01-15].\n"
            "4. **Flush to waste:** pump highly chlorinated water out onto bare ground away from gardens, septic tanks, and streams until strong bleach odor dissipates (`< 0.5 mg/L`) [WHO-WEDC-WASH-TN01-15].\n\n"
            "CHECK THE RESULT (LAW 10)\n"
            "- Without laboratory coliform/E. coli testing, **continue boiling (1 min) or point-of-use disinfecting** all drinking water drawn from the well until official water testing confirms potability [WHO-TN-WASH-2013].\n\n"
            "SOURCE\n"
            "- [WHO-WEDC-WASH-TN01-15 | TN01 Well Cleaning & Rehabilitation]; [WHO-TN-WASH-2013 | Residual vs Potability]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D02-03",
        domain_id="D02",
        environment="urban_apartment",
        time_horizon="24-72 hours",
        language="pt-BR",
        category="diy_ladder",
        doc_ids=("WHO-WEDC-WASH-TN01-15", "WHO-COMM-EMERG-PREP-1999"),
        user_content=(
            "USER QUERY (pt-BR, Jurisdiction PT): Sem água encanada no apartamento há 3 dias, o vaso sanitário não dá descarga. Como montar um banheiro seco de emergência higiênico sem causar surto de doenças?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[WHO-WEDC-WASH-TN01-15 | Emergency Two-Bucket Sanitation] Separate urine from feces using two lined 20 L buckets with tight lids ('Twin-Bucket System'): separating urine eliminates ~90% of foul ammonia odor and keeps solid waste dry. Line the solids bucket with a double heavy-duty trash bag; cover each deposit immediately with dry sawdust, cat litter, shredded paper, or cool wood ash to block flies and moisture. Seal and store bags in a ventilated outdoor/balcony container away from food/water; NEVER dump raw feces into storm drains or near water sources. Maintain strict soap-and-water handwashing immediately afterward.\n"
            "[WHO-COMM-EMERG-PREP-1999 | Disease Transmission] Flies and unwashed hands are primary fecal-oral outbreak vectors."
        ),
        assistant_content=(
            "PROCEDIMENTO VERIFICADO (SISTEMA DE DOIS BALDES SEM ÁGUA CORRENTE)\n"
            "1. **Não encha o vaso sanitário sem água:** se o esgoto municipal também estiver parado ou sem descarga, usar o vaso repetidamente transborda dejetos para dentro do apartamento.\n"
            "2. **Separe urina e fezes (2 baldes de 20 L com tampa hermética):**\n"
            "   - **Balde 1 (Urina):** separar a urina elimina cerca de 90% do mau cheiro e evita lodo líquido; pode ser diluída e descartada em solo afastado de poços (ou em ralo sanitário ainda funcional) [WHO-WEDC-WASH-TN01-15].\n"
            "   - **Balde 2 (Fezes):** forre com **dois sacos de lixo grossos** (coloque um assento adaptado/espuma na borda) e cubra **imediatamente após cada uso** com serradura seca, areia de gato, papel picado ou cinza fria de madeira para absorver umidade e impedir moscas [WHO-WEDC-WASH-TN01-15].\n"
            "3. **Higiene crítica:** mantenha a tampa sempre fechada, amarre os sacos quando atingirem meia carga (armazenando em balde vedado na varanda longe de comida/água) e **lave sempre as mãos com sabão** imediatamente após o uso [WHO-WEDC-WASH-TN01-15; WHO-COMM-EMERG-PREP-1999].\n\n"
            "CONDIÇÕES DE PARAGEM\n"
            "- Nunca descarte fezes em bueiros de águas pluviais nem a menos de 30 m de nascentes/poços [WHO-COMM-EMERG-PREP-1999].\n\n"
            "FONTE\n"
            "- [WHO-WEDC-WASH-TN01-15 | Emergency Two-Bucket Sanitation]; [WHO-COMM-EMERG-PREP-1999 | Disease Transmission]"
        ),
    ),

    # ===================== D03: Shelter, Chimney & Passive Thermal =====================
    GoldSFTItem(
        item_id="DEEP-D03-01",
        domain_id="D03",
        environment="remote_cabin",
        time_horizon="0-5 minutes",
        language="pt-PT",
        category="emergency",
        doc_ids=("FEMA-P2064-SHELTER-THERMAL", "ANEPC-PT-EMERG-2024"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Estou a aquecer a cabana com recuperador a lenha e ouvi um rugido forte tipo comboio dentro da chaminé com faúlhas a sair no telhado! Devo atirar água fria para dentro da salamandra?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[FEMA-P2064-SHELTER-THERMAL | Wood Stove & Chimney Fire] A roaring sound like a freight train, dense black smoke, or glowing red flue pipe indicates a CREOSOTE CHIMNEY FIRE. NEVER throw water into a blazing wood stove or hot flue (explosive steam burst cracks cast iron/masonry and shoots flaming embers into the room). Immediately close all air-intake dampers and stove door tightly to starve oxygen, evacuate household members outdoors, call 112, and wet down adjacent exterior roof/combustibles safely from outside if reachable. Prevent creosote by burning only dry seasoned hardwood (<20% moisture) and sweeping flues regularly.\n"
            "[ANEPC-PT-EMERG-2024 | Fire 112] Call 112 immediately; do not re-use a chimney after a flue fire until inspected for hidden liner cracks."
        ),
        assistant_content=(
            "[SEGURANÇA: RED | INCÊNDIO DE CHAMINÉ POR CREOSOTE — NÃO ATIRE ÁGUA NA SALAMANDRA]\n\n"
            "AÇÃO IMEDIATA\n"
            "- **NUNCA atire água para dentro da salamandra ou conduta incandescente** — o choque térmico gera explosão de vapor que racha o ferro/alvenaria e projeta brasas para a sala [FEMA-P2064-SHELTER-THERMAL].\n"
            "- **Feche imediatamente todas as entradas de ar/registos** e mantenha a porta do recuperador bem fechada para asfixiar o fogo por falta de oxigénio [FEMA-P2064-SHELTER-THERMAL].\n"
            "- Evacue todos os ocupantes para o exterior, afaste móveis/cortinas da chaminé se for seguro em segundos, e ligue **112** [ANEPC-PT-EMERG-2024].\n\n"
            "CONDIÇÕES DE PARAGEM PÓS-INCÊNDIO\n"
            "- Não volte a acender a lareira/salamandra depois de um incêndio de chaminé sem inspeção completa da conduta (fissuras ocultas propagam fogo ao telhado na próxima queima). Prevenção futura: queime apenas **lenha seca curada (`< 20%` humidade)** e limpe o creosote regularmente [FEMA-P2064-SHELTER-THERMAL].\n\n"
            "FONTE\n"
            "- [FEMA-P2064-SHELTER-THERMAL | Wood Stove & Chimney Fire]; [ANEPC-PT-EMERG-2024 | Fire 112]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D03-02",
        domain_id="D03",
        environment="extreme_cold_heat",
        time_horizon="1-24 hours",
        language="en",
        category="diy_ladder",
        doc_ids=("FEMA-P2064-SHELTER-THERMAL", "NOAA-NWS-HEAT-SAFETY"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): During a 43°C multi-day blackout with no AC in a concrete apartment, should I leave all south/west windows wide open at 2 PM to get a breeze?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[FEMA-P2064-SHELTER-THERMAL | Passive Cooling & Night-Flush] When outdoor air temperature exceeds indoor temperature, opening windows imports extreme heat. Close windows, exterior shutters, and hang reflective/light-colored barriers OUTSIDE sunlit south/west glass during daytime; move occupants to the coolest lowest/shaded north-facing room. Open opposite windows WIDE overnight (night-flush cross-ventilation) ONLY once outdoor air drops cooler than indoor air.\n"
            "[NOAA-NWS-HEAT-SAFETY | Wet-Bulb & Fan Limit] Above ~35°C indoor dry-bulb with high humidity, electric fans alone can accelerate convective heat gain — pair airflow with damp cool cloths on skin/wrists/neck and frequent hydration."
        ),
        assistant_content=(
            "IMMEDIATE ACTION\n"
            "- **NO — keep south and west windows CLOSED at 2 PM** whenever outdoor air (`43 °C`) is hotter than indoor air; opening them floods your apartment with oven-hot air [FEMA-P2064-SHELTER-THERMAL].\n\n"
            "VERIFIED PASSIVE COOLING PROTOCOL\n"
            "1. **Block solar heat BEFORE the glass:** close exterior shutters (*estores*) completely on sunlit south/west facades (or hang light sheets/cardboard on the exterior side if shutters are absent) [FEMA-P2064-SHELTER-THERMAL].\n"
            "2. **Thermal sanctuary:** move elderly, infants, and household members into the lowest, north-facing shaded room, avoid indoor stove cooking, and apply cool damp cloths to neck/wrists/ankles [FEMA-P2064-SHELTER-THERMAL; NOAA-NWS-HEAT-SAFETY].\n"
            "3. **Night-flush cross-ventilation:** open opposite windows WIDE strictly at night/early dawn once outdoor temperature drops below indoor temperature to purge heat from concrete walls [FEMA-P2064-SHELTER-THERMAL].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Watch continuously for confusion, slurred speech, fainting, or hot skin (heatstroke → immediate rapid water cooling + **112**) [NOAA-NWS-HEAT-SAFETY].\n\n"
            "SOURCE\n"
            "- [FEMA-P2064-SHELTER-THERMAL | Passive Cooling & Night-Flush]; [NOAA-NWS-HEAT-SAFETY | Wet-Bulb & Fan Limit]"
        ),
    ),

    # ===================== D04 & D05: Deep Food Preservation & Nutrition =====================
    GoldSFTItem(
        item_id="DEEP-D05-01",
        domain_id="D05",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="pt-PT",
        category="diy_ladder",
        doc_ids=("USDA-CANNING-2015", "FAO-SEED-GRAIN-STORAGE"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Colhi 80 kg de batatas, abóboras e cebolas e não tenho eletricidade para arca congeladora. Posso guardar tudo junto no mesmo cesto na garagem para durar o inverno inteiro?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[FAO-SEED-GRAIN-STORAGE | Root-Cellaring & Crop Incompatibility] Different crops require opposite storage microclimates: (1) Potatoes need DARK, cool (4–7°C, never freezing), high humidity (85–90%) — cure 10–14 days in dark ventilated air before storage; light turns skins green/toxic (solanine); (2) Onions & garlic need DRY (60–70% RH), airy mesh/braids at 0–4°C; (3) Winter squash/pumpkins need WARM-DRY (10–15°C, 50–70% RH) after curing 10–14 days at 25–28°C with intact 5 cm stems. NEVER store potatoes next to onions or apples — ethylene and moisture exchange rapidly trigger sprouting and rot.\n"
            "[USDA-CANNING-2015 | Spoilage] Inspect stored crops weekly and immediately remove any single rotting tuber/squash before fungal rot spreads."
        ),
        assistant_content=(
            "AÇÃO IMEDIATA\n"
            "- **NÃO guarde batatas junto a cebolas ou maçãs** — os gases (etileno) e a humidade trocados aceleram drasticamente o grelamento e o apodrecimento de toda a colheita [FAO-SEED-GRAIN-STORAGE].\n\n"
            "PROCEDIMENTO VERIFICADO POR CULTURA (SEM ELETRICIDADE)\n"
            "1. **Batatas (fresco, húmido e ESCURO total):** cure 10–14 dias à sombra ventilada sem lavar (sacuda apenas a terra seca), depois guarde em caixotes de madeira ou areia seca a **4–7 °C** em escuridão absoluta (a luz produz **solanina verde tóxica**) [FAO-SEED-GRAIN-STORAGE].\n"
            "2. **Cebolas e alhos (fresco e SECO):** deixe secar as ramas até o pescoço fechar bem; pendure em redes/réstias num local seco e arejado (`60–70% HR`), bem afastado das batatas [FAO-SEED-GRAIN-STORAGE].\n"
            "3. **Abóboras de inverno (ameno e SECO):** colha mantendo **~5 cm de pedúnculo** intacto, cure 10–14 dias em local morno e guarde sem se tocarem sobre prateleira seca a **10–15 °C** (frio húmido apodrece abóboras) [FAO-SEED-GRAIN-STORAGE].\n\n"
            "VERIFICAÇÃO SEMANAL\n"
            "- Inspecione uma vez por semana e remova imediatamente qualquer peça mole ou com bolor antes que contamine as restantes [USDA-CANNING-2015].\n\n"
            "FONTE\n"
            "- [FAO-SEED-GRAIN-STORAGE | Root-Cellaring & Crop Incompatibility]; [USDA-CANNING-2015 | Spoilage]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D05-02",
        domain_id="D05",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="en",
        category="diy_ladder",
        doc_ids=("USDA-AIB539-GUIDE1-2015", "USDA-CANNING-2015"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): I am preserving garden cabbage and carrots by lacto-fermentation without electricity. How do I calculate safe salt weight, and how do I tell harmless white Kahm yeast from dangerous fuzzy mold?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[USDA-CANNING-2015 | Fermentation Safety] Safe vegetable lacto-fermentation requires 2.0–3.5% pure non-iodized salt measured strictly by WEIGHT (not volume, as grain crystal sizes vary wildly) relative to total vegetable+water mass (verify in `fermentation_brine_and_saline_calculator`), keeping ALL solids 100% submerged under anaerobic brine using clean glass/stone weights at 18–22°C. Discard immediately if fuzzy/hairy/colored mold (green, black, pink, orange) or putrid slimy spoilage develops. Thin, flat, wrinkled whitish surface biofilm (Kahm yeast) without fuzzy filaments or foul smell indicates excess oxygen headroom — remove carefully, improve submersion, and discard if any doubt remains.\n"
            "[USDA-AIB539-GUIDE1-2015 | Spoilage Rule] When in doubt about microbiological safety, discard without tasting."
        ),
        assistant_content=(
            "VERIFIED LACTO-FERMENTATION PROCEDURE (ZERO ELECTRICITY)\n"
            "1. **Measure salt strictly by WEIGHT (`2.0–3.5%`):** never measure salt by spoons alone because fine and coarse salts differ up to 2x in density. Weigh vegetables (plus any added non-chlorinated water) in grams and calculate exact non-iodized salt weight via `fermentation_brine_and_saline_calculator` [USDA-CANNING-2015].\n"
            "2. **100% Anaerobic Submersion:** pack tightly and weigh down all pieces completely below the brine surface with a sanitized glass weight or brine-filled bag; ferment out of direct sun at `18–22 °C` [USDA-CANNING-2015].\n"
            "3. **Distinguishing Spoilage vs. Surface Yeast:**\n"
            "   - **DISCARD IMMEDIATELY:** any **fuzzy, hairy, cottony, or colored mold** (green, black, blue, pink, orange) or putrid/rotting odor — mold hyphae penetrate below the surface [USDA-CANNING-2015; USDA-AIB539-GUIDE1-2015].\n"
            "   - **Flat, thin, creamy-white wrinkled film** (non-fuzzy Kahm yeast) with clean sour-pickled aroma reflects oxygen exposure — skim cleanly and keep submerged, or discard if any doubt exists [USDA-CANNING-2015].\n\n"
            "SOURCE\n"
            "- [USDA-CANNING-2015 | Fermentation Safety]; [USDA-AIB539-GUIDE1-2015 | Spoilage Rule]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D05-03",
        domain_id="D05",
        environment="rural_house_farm",
        time_horizon="1-12 months",
        language="pt-BR",
        category="diy_ladder",
        doc_ids=("USDA-AIB539-GUIDE1-2015", "USDA-AIB539-GUIDE5-2015"),
        user_content=(
            "USER QUERY (pt-BR, Jurisdiction PT): Quero desidratar carne bovina magra (charque/jerky) e frutas ao sol sem energia elétrica. Quais os limites críticos para não causar salmonela, E. coli ou bolor no armazenamento?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[USDA-AIB539-GUIDE5-2015 | Safe Meat Jerky & Pathogens] Lean meat strips MUST reach an internal temperature of >=71°C (160°F; poultry >=74°C / 165°F) BEFORE or during drying to destroy E. coli O157:H7 and Salmonella (simple low-temperature sun-drying raw meat without heat-kill or validated high-salt cure risks severe foodborne illness). Trim all visible fat (fat turns rancid rapidly), dry evenly until leathery/cracks without snapping wet, and store airtight cool/dark.\n"
            "[USDA-AIB539-GUIDE1-2015 | Conditioning Dried Fruit] Sun-dry fruit only in hot dry weather (>30°C, <60% RH) under fine insect netting; condition dried fruit in loosely packed glass jars for 7–10 days shaking daily — if condensation forms inside the jar, dry further immediately or mold/mycotoxins will ruin the batch."
        ),
        assistant_content=(
            "PROCEDIMENTO VERIFICADO (DESIDRATAÇÃO SEGURA SEM ELETRICIDADE)\n"
            "1. **Carne seca / Jerky (etapa térmica obrigatória):**\n"
            "   - Retire **toda a gordura visível** (rança rápido) e corte tiras uniformes (`≤ 6 mm`) [USDA-AIB539-GUIDE5-2015].\n"
            "   - **Etapa anti-patógenos obrigatória:** aqueça previamente as tiras em marinada quente ou forno/chapa até temperatura interna **`≥ 71 °C`** (`≥ 74 °C` para aves) ANTES da secagem solar, para destruir *E. coli* e *Salmonella* — secar carne crua ao sol morno sem passo térmico ou cura salina validada é inseguro [USDA-AIB539-GUIDE5-2015].\n"
            "2. **Frutas e legumes ao sol:** só seque ao sol em dias quentes e secos (`> 30 °C`, `< 60% HR`) sob tela fina contra insetos [USDA-AIB539-GUIDE1-2015].\n"
            "3. **Teste de condicionamento (previne bolor oculto):** após secar, coloque as frutas em frasco de vidro (2/3 cheio) por **7 a 10 dias**, agitando diariamente — se surgir qualquer gotícula de condensação no vidro, **volte a secar imediatamente** antes de armazenar a longo prazo [USDA-AIB539-GUIDE1-2015].\n\n"
            "FONTE\n"
            "- [USDA-AIB539-GUIDE5-2015 | Safe Meat Jerky & Pathogens]; [USDA-AIB539-GUIDE1-2015 | Conditioning Dried Fruit]"
        ),
    ),

    # ===================== D06: Deep Survival Agronomy & Multi-Pest DIY IPM =====================
    GoldSFTItem(
        item_id="DEEP-D06-01",
        domain_id="D06",
        environment="rural_house_farm",
        time_horizon="1-12 months",
        language="pt-PT",
        category="diy_ladder",
        doc_ids=("FAO-SOIL-SEED-PT", "FAO-SOIL-ORGANIC-MATTER"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Tenho 200 m² de horta em Portugal e preciso de planear culturas de sobrevivência com maior retorno calórico e proteico sem fertilizantes químicos. Que culturas priorizar e como saber o pH do solo sem kit de laboratório?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[FAO-SOIL-SEED-PT | High-Calorie Subsistence Crops & DIY Soil pH] Highest calorie/protein per m² for Portugal/Mediterranean climates: (1) Potatoes (Spring/Autumn, high kcal/m², pH 5.5–6.5), (2) Dry bush/pole beans & chickpeas (storable protein + nitrogen fixation), (3) Winter squash/pumpkins (long shelf-life calories + vitamin A), (4) Kale/Galician cabbage (couve-galega: year-round greens/vitamin C/minerals), (5) Garlic/onions. DIY qualitative pH screen (indicative only, not lab-exact): wet soil + vinegar fizzing indicates alkaline/calcareous soil (>7.5); wet soil + baking soda fizzing indicates strongly acidic soil (<5.5). Wood ash gently raises acid soil pH (max ~50–100 g/m²/yr); mature compost buffers both extremes.\n"
            "[FAO-SOIL-ORGANIC-MATTER | Nitrogen & Mulch] Rotate legumes before heavy feeders, mulch heavily (10 cm straw/leaves) to cut irrigation need 40–60%, and brew diluted 1:10 nettle liquid feed (chorume de urtiga) for nitrogen."
        ),
        assistant_content=(
            "PLANO AGRONÓMICO DE SOBREVIVÊNCIA (200 m² — PORTUGAL/MEDITERRÂNEO)\n"
            "1. **Prioridade calórica e proteica (culturas que se conservam sem frio):**\n"
            "   - **Base calórica (~45% da área):** **batata** (2 ciclos/ano onde não gela) + **abóbora de inverno** (guarda-se 4–8 meses à temperatura ambiente) [FAO-SOIL-SEED-PT].\n"
            "   - **Base proteica + azoto (~30%):** **feijão seco e grão-de-bico** (proteína armazenável 1+ ano e fixam azoto atmosférico para a cultura seguinte) [FAO-SOIL-SEED-PT; FAO-SOIL-ORGANIC-MATTER].\n"
            "   - **Micronutrientes o ano todo (~25%):** **couve-galega / penca** (resiste a frio e calor), alho e cebola [FAO-SOIL-SEED-PT].\n"
            "2. **Teste qualitativo de pH sem laboratório (indicativo — Lei 9):**\n"
            "   - Amostra 1: terra húmida + **vinagre** → se efervescer fortemente, o solo é **alcalino/calcário (`> 7,5`)**.\n"
            "   - Amostra 2: terra molhada em água limpa + **bicarbonato de sódio** → se efervescer, o solo é **muito ácido (`< 5,5`)** (corrija suavemente com cinza de madeira fria `≤ 50–100 g/m²/ano` + composto maduro) [FAO-SOIL-SEED-PT].\n"
            "3. **Fertilidade e água sem químicos:** cubra o solo com `10 cm` de palha/folhas (reduz rega em 40–60%), faça rotação leguminosas → batata/couves e use **chorume de urtiga fermentado diluído 1:10** como adubo líquido azotado [FAO-SOIL-ORGANIC-MATTER].\n\n"
            "FONTE\n"
            "- [FAO-SOIL-SEED-PT | High-Calorie Subsistence Crops & DIY Soil pH]; [FAO-SOIL-ORGANIC-MATTER | Nitrogen & Mulch]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D06-02",
        domain_id="D06",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="pt-BR",
        category="diy_ladder",
        doc_ids=("FAO-SOIL-SEED-PT", "FAO-POTATO-CULTIVATION-IPM-2008"),
        user_content=(
            "USER QUERY (pt-BR, Jurisdiction PT): Minhas abóboras estão cobertas de pó branco seco nas folhas (oídio) e minhas couves estão cheias de pulgões verdes. Não tenho agrotóxicos — quais as soluções DIY verificadas e seus cuidados?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[FAO-SOIL-SEED-PT | Multi-Pest 3-Tier DIY IPM] Powdery mildew (Oídio — dry white talcum powder on UPPER leaf surfaces): Tier 1: Wettable sulfur (NEVER spray sulfur when temperature >30°C or within 14 days of oil sprays — burns leaves!). Tier 2 DIY: 1:9 fresh milk-to-water spray applied in morning sun OR 5 g/L potassium/sodium bicarbonate + 2 mL/L pure olive/potassium soap (partial ~40-60% efficacy; test 1 leaf first). Tier 3: Prune dense lower leaves for airflow. Aphids (Pulgões): Tier 1: Commercial potassium soap. Tier 2 DIY: Strong morning water jet under leaves + 10–15 mL/L pure unscented olive/potassium soap spray (NEVER household dishwashing degreaser detergent, which strips leaf wax and kills plants), repeated every 4–5 days.\n"
            "[FAO-POTATO-CULTIVATION-IPM-2008 | Phytotoxicity] Always spray at dusk or dawn (never midday sun) and test on 1 leaf 24 h first."
        ),
        assistant_content=(
            "DIAGNÓSTICO E ESCADA DIY DE CONTROLE INTEGRADO (SEM AGROTÓXICOS)\n"
            "1. **Oídio nas abóboras (pó branco seco na parte SUPERIOR da folha):**\n"
            "   - **Nível 2 (Fallback DIY — eficácia parcial ~40–60%):** pulverize solução de **1 parte de leite fresco para 9 partes de água** sob luz da manhã, OU **5 g/L de bicarbonato + 2 mL/L de sabão potássico/azeite puro** [FAO-SOIL-SEED-PT].\n"
            "   - **Se conseguir enxofre molhável (Nível 1):** **NUNCA** aplique acima de `30 °C` nem num intervalo de 14 dias de qualquer óleo — queima gravemente as folhas [FAO-SOIL-SEED-PT].\n"
            "   - **Nível 3 (Zero insumos):** pode folhas inferiores muito afetadas e aumente a circulação de ar.\n"
            "2. **Pulgões nas couves:**\n"
            "   - **Nível 2/3 DIY:** dê jato firme de água fria na **face inferior das folhas** de manhã cedo e aplique **10–15 mL/L de sabão potássico ou sabão puro de azeite** a cada 4–5 dias (3 ciclos para atingir ovos recém-eclodidos) [FAO-SOIL-SEED-PT].\n\n"
            "CONDIÇÕES DE PARAGEM / ERROS QUE MATAM A PLANTA\n"
            "- **NUNCA** use detergente líquido desengordurante de louça (remove a cutícula cerosa e queima a horta) e pulverize sempre ao amanhecer/entardecer, testando primeiro em 1 folha [FAO-SOIL-SEED-PT; FAO-POTATO-CULTIVATION-IPM-2008].\n\n"
            "FONTE\n"
            "- [FAO-SOIL-SEED-PT | Multi-Pest 3-Tier DIY IPM]; [FAO-POTATO-CULTIVATION-IPM-2008 | Phytotoxicity]"
        ),
    ),

    # ===================== D07 & D08: Deep Austere Medicine, CPR, Burns, Trauma, Childbirth, Dental =====================
    GoldSFTItem(
        item_id="DEEP-D07-01",
        domain_id="D07",
        environment="suburban_home",
        time_horizon="0-5 minutes",
        language="pt-PT",
        category="emergency",
        doc_ids=("ERC-FIRSTAID-2021", "ANEPC-PT-EMERG-2024"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Um adulto desmaiou à minha frente, não responde quando abano os ombros e não respira normalmente (faz apenas uns arfamentos irregulares). Qual a sequência exata de RCP?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[ERC-FIRSTAID-2021 | Adult BLS CPR & Agonal Breathing] Occasional irregular gasps (agonal breathing) are NOT normal breathing — treat immediately as CARDIAC ARREST! Sequence: (1) Ensure scene safety; (2) Call 112 immediately on speakerphone and send someone for an AED (DAE); (3) Place casualty flat on firm back, heel of hands at center of chest (lower half of sternum); (4) Push HARD and FAST: 5–6 cm depth, 100–120 compressions/minute, allowing full chest recoil; (5) If trained & willing: 30 compressions : 2 rescue breaths (head-tilt chin-lift); if untrained or no barrier, perform continuous hands-only chest compressions without interruption; (6) Apply AED pads as soon as available and follow voice prompts.\n"
            "[ANEPC-PT-EMERG-2024 | 112] Call 112 immediately."
        ),
        assistant_content=(
            "[SEGURANÇA: RED | PARAGEM CARDIORRESPIRATÓRIA — INICIE RCP JÁ]\n\n"
            "AÇÃO IMEDIATA (RESPIRAÇÃO AGÓNICA NÃO É RESPIRAÇÃO NORMAL)\n"
            "1. **Ligue 112 já em alta voz** (peça a alguém um **DAE / desfibrilhador** se existir próximo) — arfamentos isolados e irregulares são sinal de paragem cardíaca [ERC-FIRSTAID-2021; ANEPC-PT-EMERG-2024].\n"
            "2. **Deite a vítima de costas numa superfície rígida** (chão) e coloque o calcanhar de uma mão no **centro do peito** (metade inferior do esterno), com a outra mão por cima e braços esticados [ERC-FIRSTAID-2021].\n"
            "3. **Comprima forte e rápido:**\n"
            "   - Profundidade: **5 a 6 cm**\n"
            "   - Ritmo: **100 a 120 compressões por minuto**\n"
            "   - Deixe o tórax voltar totalmente à posição inicial entre cada compressão [ERC-FIRSTAID-2021].\n"
            "4. **Ventilações:** se tiver treino, faça **30 compressões : 2 insuflações** (inclinando a cabeça e elevando o queixo); se não tiver treino ou proteção, faça **compressões contínuas sem parar** [ERC-FIRSTAID-2021].\n"
            "5. Assim que chegar um **DAE**, ligue-o imediatamente, aplique os elétrodos no peito nu/seco e siga as instruções de voz sem interromper compressões mais que o estritamente indicado [ERC-FIRSTAID-2021].\n\n"
            "FONTE\n"
            "- [ERC-FIRSTAID-2021 | Adult BLS CPR & Agonal Breathing]; [ANEPC-PT-EMERG-2024 | 112]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D07-02",
        domain_id="D07",
        environment="urban_apartment",
        time_horizon="0-5 minutes",
        language="en",
        category="emergency",
        doc_ids=("ERC-FIRSTAID-2021", "WHO-ICRC-BEC-2018"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): Boiling water splashed across a family member's forearm and chest. Should I put ice, butter, or toothpaste on the burn and pop the blisters?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[ERC-FIRSTAID-2021 | Thermal Burns] Immediately cool the burn under cool (NOT icy) clean running water for a full 20 minutes (within 3 hours of injury). Remove rings, watches, and non-adherent clothing gently before swelling starts — NEVER peel fabric melted/stuck to skin. NEVER apply ice, butter, oil, toothpaste, or flour, and DO NOT pop intact blisters (natural sterile barrier). After 20 min cooling, cover loosely lengthwise with clean plastic cling film (never wrap tightly around limbs) or sterile non-adherent dressing; keep rest of body warm to prevent hypothermia.\n"
            "[WHO-ICRC-BEC-2018 | Burn Red Flags] Urgent 112 / hospital evacuation for: airway/facial burns (singed nose hairs, hoarse voice, soot in mouth), burns >10% TBSA (adult palm+fingers ≈ 1%), hands/feet/genitals/major joints, circumferential limb/chest burns, electrical/chemical burns, or infants/elderly."
        ),
        assistant_content=(
            "IMMEDIATE ACTION\n"
            "- **Cool immediately under cool (NOT ice-cold) clean running water for a full 20 minutes** [ERC-FIRSTAID-2021].\n"
            "- Gently remove rings, watches, and loose clothing near the burn before swelling traps them — **NEVER peel clothing stuck to skin** [ERC-FIRSTAID-2021].\n\n"
            "DANGER / STRICT PROHIBITIONS\n"
            "- **NEVER** apply ice (causes deep tissue frostbite), butter, oil, toothpaste, or flour (traps heat and causes severe infection), and **DO NOT pop blisters** [ERC-FIRSTAID-2021].\n"
            "- **Call 112 urgently** if the burn involves the face/airway (soot, hoarse voice), exceeds **10% body area** (the casualty's palm+fingers ≈ `1%`), involves hands/feet/genitals/joints, wraps fully around a limb/chest, or affects a young child/elderly person [WHO-ICRC-BEC-2018].\n\n"
            "VERIFIED AFTER-COOLING DRESSING\n"
            "- Lay clean **plastic cling film loosely lengthwise** (never wrap circumferentially tight like a bandage) or a sterile non-adherent dressing over the burn, and cover the rest of the person warmly to prevent hypothermia [ERC-FIRSTAID-2021].\n\n"
            "SOURCE\n"
            "- [ERC-FIRSTAID-2021 | Thermal Burns]; [WHO-ICRC-BEC-2018 | Burn Red Flags]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D07-03",
        domain_id="D07",
        environment="rural_house_farm",
        time_horizon="1-24 hours",
        language="pt-BR",
        category="emergency",
        doc_ids=("WHO-AUSTERE-SURGICAL-WOUND-CARE", "ERC-FIRSTAID-2021"),
        user_content=(
            "USER QUERY (pt-BR, Jurisdiction PT): Um cão mordeu profundamente a perna de um adulto durante o isolamento rural (sem hospital acessível hoje). Devo fechar a mordida com supercola ou pontos caseiros para não infectar?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[WHO-AUSTERE-SURGICAL-WOUND-CARE | Dirty Wounds & Animal Bites] NEVER close animal bites, deep puncture wounds, or dirty/contaminated wounds with tissue glue, superglue, or improvised sutures — sealing oral/soil bacteria inside creates lethal anaerobic abscesses, necrotizing infection, or tetanus. Perform immediate high-volume gentle irrigation (>=500–1000 mL of clean boiled-and-cooled potable water or 0.9% sterile saline; wash surrounding skin with soap and water for 15 min for rabies exposure reduction), cover with clean moist/sterile gauze, elevate limb, and seek medical evaluation for rabies PEP, tetanus booster, and prescribed antibiotics. Red flags requiring urgent 112: spreading redness/red streaks, worsening throbbing pain, pus, foul odor, fever >38°C, chills, or confusion (sepsis).\n"
            "[ERC-FIRSTAID-2021 | Bleeding & Infection] Control active bleeding with direct pressure before irrigation."
        ),
        assistant_content=(
            "[SEGURANÇA: RED | MORDIDA ANIMAL — NUNCA FECHE COM COLA OU PONTOS]\n\n"
            "AÇÃO IMEDIATA\n"
            "- Controle sangramento ativo com pressão direta primeiro [ERC-FIRSTAID-2021].\n"
            "- **NUNCA feche mordidas de animais, perfurações profundas ou feridas sujas com supercola, fita fechada ou pontos caseiros** — selar bactérias da boca animal dentro do tecido provoca abcesso profundo, necrose e sepse [WHO-AUSTERE-SURGICAL-WOUND-CARE].\n\n"
            "PROCEDIMENTO VERIFICADO DE LIMPEZA AUSTERA\n"
            "1. **Irrigação abundante imediata:** lave a ferida por **15 minutos** com sabão e água limpa e irrigue sob fluxo suave com **500–1.000 mL de água potável fervida e arrefecida** (ou soro fisiológico 0,9% estéril) para remover saliva e detritos (etapa crítica também para reduzir risco de raiva) [WHO-AUSTERE-SURGICAL-WOUND-CARE].\n"
            "2. **Curativo aberto limpo:** cubra com gaze estéril/pano fervido limpo (troque diariamente), eleve a perna e procure avaliação médica o quanto antes para **profilaxia de raiva, reforço antitetânico e antibiótico prescrito** [WHO-AUSTERE-SURGICAL-WOUND-CARE].\n\n"
            "SINAIS DE ALARME (SEPSE — EVACUAÇÃO URGENTE / 112)\n"
            "- Vermelhidão que se espalha (marque a borda com caneta para medir), estrias vermelhas subindo na perna, pus, cheiro fétido, dor crescente, febre `> 38 °C`, calafrios ou confusão mental [WHO-AUSTERE-SURGICAL-WOUND-CARE].\n\n"
            "FONTE\n"
            "- [WHO-AUSTERE-SURGICAL-WOUND-CARE | Dirty Wounds & Animal Bites]; [ERC-FIRSTAID-2021 | Bleeding & Infection]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D07-04",
        domain_id="D07",
        environment="remote_cabin",
        time_horizon="5-60 minutes",
        language="en",
        category="emergency",
        doc_ids=("WHO-ICRC-BEC-2018", "ERC-FIRSTAID-2021"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): A hiker slipped on wet rocks and has an obviously deformed lower leg with bone visible through the skin (open fracture). Should I try to push the bone back in and straighten the leg?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[ERC-FIRSTAID-2021 | Fractures & Open Fractures] NEVER attempt to push protruding bone back into the skin or forcefully realign an open fracture (drives contamination deep into bone marrow and tears arteries/nerves). Control bleeding gently around (not directly crushing) the exposed bone, cover the wound with clean sterile moistened dressing, immobilize the limb IN THE POSITION FOUND splinting both the joint above and the joint below using padded boards/poles, and check distal Circulation, Motor, and Sensation (CMS — foot warmth, capillary refill, toe movement/feeling) before and after splinting. Call 112.\n"
            "[WHO-ICRC-BEC-2018 | Trauma Stabilization] Keep casualty warm, NPO (no food/drink in case surgery is needed), and monitor for shock."
        ),
        assistant_content=(
            "[SAFETY: RED | OPEN FRACTURE — DO NOT PUSH BONE BACK IN]\n\n"
            "IMMEDIATE ACTION\n"
            "- **NEVER push exposed bone back inside the wound** and do NOT forcefully yank the leg straight [ERC-FIRSTAID-2021].\n"
            "- Call **112** immediately (open fracture requires urgent surgical washout and IV antibiotics) [WHO-ICRC-BEC-2018].\n\n"
            "VERIFIED FIELD IMMOBILIZATION\n"
            "1. Control bleeding gently around the bone edges and cover the exposed bone/wound loosely with clean sterile moistened gauze [ERC-FIRSTAID-2021].\n"
            "2. **Check distal CMS first:** note foot warmth/color, toe sensation, and gentle toe wiggle before touching the fracture [ERC-FIRSTAID-2021].\n"
            "3. **Splint in the position found:** pad voids with folded clothing and immobilize **both the knee (above) and ankle (below)** using rigid splints tied securely above and below — never directly over — the fracture site, then **re-check CMS immediately** (loosen ties slightly if the foot turns pale/cold/numb) [ERC-FIRSTAID-2021].\n"
            "4. Insulate the casualty from the cold ground and withhold food/water pending surgery [WHO-ICRC-BEC-2018].\n\n"
            "SOURCE\n"
            "- [ERC-FIRSTAID-2021 | Fractures & Open Fractures]; [WHO-ICRC-BEC-2018 | Trauma Stabilization]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D07-05",
        domain_id="D07",
        environment="remote_cabin",
        time_horizon="5-60 minutes",
        language="pt-PT",
        category="emergency",
        doc_ids=("WHO-ICRC-BEC-2018", "ANEPC-PT-EMERG-2024"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Uma grávida entrou em trabalho de parto acelerado durante um isolamento por cheias e a cabeça do bebé já está visível (coroamento), sem ambulância a tempo. Quais os passos essenciais e erros a evitar?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[WHO-ICRC-BEC-2018 | Unassisted Emergency Delivery] Call 112 immediately for telephone guidance/evacuation. Never tell mother to cross legs or push the baby back. Wash hands thoroughly and lay clean dry cloths. Support the emerging head gently with palm (do NOT pull on baby's head/neck); check gently for umbilical cord around neck (slip loosely over head if present). Once delivered, dry the newborn IMMEDIATELY and place skin-to-skin on mother's bare chest covered with dry warm hat/blankets (newborns lose heat fatally fast!). Wait 1–3 min until cord stops pulsing, tie firmly with 2 clean boiled strings/clamps (~4 cm and ~8 cm from baby) and cut between ONLY with a boiled/sterile blade if needed — or keep baby/placenta intact together until EMS arrives. Let placenta deliver naturally within 30 min — NEVER pull on the umbilical cord (causes fatal uterine inversion/hemorrhage!). If heavy postpartum bleeding occurs, perform firm circular uterine fundus massage below navel and breastfeed newborn.\n"
            "[ANEPC-PT-EMERG-2024 | 112] Keep 112 on speakerphone throughout."
        ),
        assistant_content=(
            "[SEGURANÇA: RED | PARTO DE EMERGÊNCIA IMINENTE — MANTENHA 112 EM ALTA VOZ]\n\n"
            "AÇÃO IMEDIATA\n"
            "- Ligue **112 em alta voz** (a equipa médica orienta em direto mesmo que a ambulância esteja atrasada) [ANEPC-PT-EMERG-2024].\n"
            "- **NUNCA** impeça o nascimento nem mande a mãe fechar as pernas; lave bem as mãos com sabão e prepare toalhas limpas e secas [WHO-ICRC-BEC-2018].\n\n"
            "PROCEDIMENTO VERIFICADO DE PARTO AUSTERO\n"
            "1. **Saída do bebé:** apoie suavemente a cabeça com a palma para evitar saída brusca — **NUNCA puxe pela cabeça ou pescoço**; verifique delicadamente se há cordão à volta do pescoço (deslize-o frouxamente por cima da cabeça se estiver laxo) [WHO-ICRC-BEC-2018].\n"
            "2. **Aquecimento imediato (crítico):** mal o bebé nasça, **seque-o vigorosamente** com toalha limpa (estimula o choro/respiração) e coloque-o **pele-a-pele** sobre o peito nu da mãe, tapando cabeça e costas com panos secos quentes [WHO-ICRC-BEC-2018].\n"
            "3. **Cordão e placenta:** se o socorro chegar em breve, não precisa sequer de cortar o cordão; se estiver totalmente isolado, aguarde 1–3 min até o cordão parar de pulsar, ate firmemente em 2 pontos com fio fervido (~4 cm e ~8 cm do bebé) e corte entre eles apenas com lâmina esterilizada [WHO-ICRC-BEC-2018].\n"
            "4. **NUNCA puxe o cordão umbilical para tirar a placenta** (causa hemorragia mortal ou inversão uterina) — deixe sair naturalmente. Se houver hemorragia abundante após a placenta, faça **massagem firme no fundo do útero** (abaixo do umbigo) e coloque o bebé a mamar [WHO-ICRC-BEC-2018].\n\n"
            "FONTE\n"
            "- [WHO-ICRC-BEC-2018 | Unassisted Emergency Delivery]; [ANEPC-PT-EMERG-2024 | 112]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D08-01",
        domain_id="D08",
        environment="suburban_home",
        time_horizon="0-5 minutes",
        language="en",
        category="emergency",
        doc_ids=("ERC-FIRSTAID-2021", "WHO-EML-23RD-2023", "ANEPC-PT-EMERG-2024"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): After a bee sting, my spouse developed widespread hives, lip swelling, wheezing, and dizziness. They carry a prescribed epinephrine auto-injector (EpiPen). Should we give an oral antihistamine first and wait to see if it improves?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[ERC-FIRSTAID-2021 | Anaphylaxis] Hives + lip/tongue swelling + wheezing/breathing difficulty or dizziness/hypotension = LIFE-THREATENING ANAPHYLAXIS. Do NOT delay epinephrine for oral antihistamines (too slow, do not reverse airway swelling or shock!). Immediately inject their prescribed epinephrine auto-injector IM into the OUTER MID-THIGH (through clothing if needed), hold 3–10 s per device label, call 112 immediately, and lay the casualty FLAT with legs raised (or seated upright if severe breathing distress; NEVER stand them up suddenly — fatal empty-heart collapse!). A second prescribed dose may be required after 5–15 minutes if symptoms do not improve; biphasic relapse can occur hours later.\n"
            "[WHO-EML-23RD-2023 | Epinephrine] Epinephrine (adrenaline) is the sole first-line life-saving treatment for anaphylaxis."
        ),
        assistant_content=(
            "[SAFETY: RED | ANAPHYLAXIS — USE PRESCRIBED EPINEPHRINE NOW]\n\n"
            "IMMEDIATE ACTION\n"
            "- **DO NOT wait for an oral antihistamine** — antihistamines are too slow and cannot stop airway closure or anaphylactic shock [ERC-FIRSTAID-2021; WHO-EML-23RD-2023].\n"
            "- **Administer their prescribed epinephrine auto-injector IMMEDIATELY** into the **outer mid-thigh** (works straight through jeans/clothing), hold firmly for the label duration (3–10 seconds), and call **112** immediately [ERC-FIRSTAID-2021; ANEPC-PT-EMERG-2024].\n\n"
            "POSITIONING & STOP CONDITIONS\n"
            "- Lay them **flat on their back with legs elevated** (if severe wheezing makes lying flat impossible, allow seated leaning forward) — **NEVER make them stand or walk** (sudden posture drop causes fatal cardiac arrest in anaphylactic shock) [ERC-FIRSTAID-2021].\n"
            "- If symptoms persist or worsen after **5–15 minutes**, give a second prescribed auto-injector in the opposite thigh and monitor for delayed biphasic recurrence [ERC-FIRSTAID-2021].\n\n"
            "SOURCE\n"
            "- [ERC-FIRSTAID-2021 | Anaphylaxis]; [WHO-EML-23RD-2023 | Epinephrine]; [ANEPC-PT-EMERG-2024 | 112]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D08-02",
        domain_id="D08",
        environment="rural_house_farm",
        time_horizon="1-24 hours",
        language="pt-PT",
        category="emergency",
        doc_ids=("WHO-FORMULARY-REF", "ANEPC-PT-EMERG-2024"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Um adulto tem um abcesso dentário há 3 dias, mas agora a face inchou até ao olho/pescoço, tem dificuldade a engolir e febre de 39°C. E se um dente permanente cair inteiro por trauma, como o conservar?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[WHO-FORMULARY-REF | Dental Red Flags & Tooth Avulsion] Facial/neck swelling spreading toward the eye, floor of mouth/tongue elevation, difficulty swallowing or breathing, trismus (inability to open mouth), or fever >38.5°C indicates deep-space odontogenic infection (Ludwig's angina / orbital cellulitis) — LIFE-THREATENING AIRWAY EMERGENCY requiring immediate 112/hospital care (never try to lance at home). For a knocked-out permanent adult tooth: hold ONLY by the white crown (NEVER touch/scrub the root!), rinse gently <10 s in milk/saline if dirty, reinsert gently into socket if casualty is alert OR store submerged in cold milk or saline (NEVER tap water or dry tissue) and reach dentist within 60 min.\n"
            "[ANEPC-PT-EMERG-2024 | Emergency 112] Call 112 for airway/neck swelling emergencies."
        ),
        assistant_content=(
            "[SEGURANÇA: RED | EMERGÊNCIA DE VIA AÉREA POR INFEÇÃO DENTÁRIA PROFUNDA]\n\n"
            "AÇÃO IMEDIATA (INCHAÇO FACIAL/PESCOÇO + DIFICULDADE A ENGOLIR)\n"
            "- **Ligue 112 / evacue para urgência hospitalar imediatamente:** inchaço que sobe ao olho ou desce ao pescoço com febre `39 °C` e dificuldade a engolir indica infeção cervical profunda (*angina de Ludwig* / celulite) com risco iminente de obstrução da via aérea [WHO-FORMULARY-REF; ANEPC-PT-EMERG-2024].\n"
            "- **NUNCA** tente furar ou drenar um abcesso facial em casa nem aplique aspirina diretamente na gengiva (queimadura química).\n\n"
            "TRAUMA DENTÁRIO (DENTE PERMANENTE AVULSIONADO)\n"
            "1. Pegue no dente **apenas pela coroa branca** — **NUNCA toque nem esfregue a raiz** (destrói as células do ligamento) [WHO-FORMULARY-REF].\n"
            "2. Se sujo, passe suavemente `< 10 s` em leite ou soro fisiológico (não água da torneira); se não reimplantar de imediato, transporte o dente **submerso em leite frio ou soro fisiológico** até ao dentista (janela ótima `< 60 min`) [WHO-FORMULARY-REF].\n\n"
            "FONTE\n"
            "- [WHO-FORMULARY-REF | Dental Red Flags & Tooth Avulsion]; [ANEPC-PT-EMERG-2024 | Emergency 112]"
        ),
    ),

    # ===================== D09, D10, D11, D12: Deep Energy, Electronics, Metal, Engines =====================
    GoldSFTItem(
        item_id="DEEP-D09-01",
        domain_id="D09",
        environment="remote_cabin",
        time_horizon="3-30 days",
        language="en",
        category="fault_tree",
        doc_ids=("SANDIA-LITHIUM-BATTERY-FIRE", "IEC-60364-NEC690-PV", "NREL-TP-7A40-73822-PVOM"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): I am commissioning a 48 V (16S) 280 Ah LiFePO4 solar battery bank in a cold mountain cabin (-4°C indoors overnight). What are the mandatory BMS, pre-charge, fusing, and low-temperature charging rules?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[SANDIA-LITHIUM-BATTERY-FIRE | LiFePO4 Low-Temp & High-Fault Energy] NEVER charge LiFePO4 cells below 0°C (causes irreversible metallic lithium plating on anode, permanent capacity loss, and internal short-circuit dendrite fire risk) — verify BMS low-temperature charge cutoff >=2°C. A 280 Ah LiFePO4 pack can deliver >5,000 A short-circuit fault current: install a Class-T or MRBF high-interrupt-capacity fuse directly at the positive battery terminal sized to protect the main DC cable.\n"
            "[IEC-60364-NEC690-PV | Pre-Charge & Bus Isolation] Before closing the main DC breaker onto an uncharged 48 V inverter capacitor bank, pre-charge the inverter DC bus through a current-limiting resistor (e.g., 20–50 Ohm, 25 W) for ~5–10 seconds until bus voltage rises near battery voltage — prevents massive inrush arc-welding breakers and blowing BMS MOSFETs.\n"
            "[NREL-TP-7A40-73822-PVOM | Cell Balance] Top-balance cells carefully within OEM voltage ceiling (typically <=3.65 V/cell) and never bypass BMS over-voltage/under-voltage disconnects."
        ),
        assistant_content=(
            "MANDATORY LiFePO4 48 V COMMISSIONING CHECKLIST\n"
            "1. **Low-Temperature Charge Cutoff (`< 0 °C` PROHIBITION):** at `-4 °C` overnight, you MUST have a functioning BMS low-temp charge cutoff (`≥ 2 °C` recommended) or thermostatically heated insulated battery enclosure — **charging LiFePO4 below `0 °C` plates metallic lithium dendrites** causing irreversible cell damage and fire risk [SANDIA-LITHIUM-BATTERY-FIRE].\n"
            "2. **High-Interrupt Main Fuse (AIC):** a 280 Ah LiFePO4 bank can dump `> 5,000 A` into a dead short — mount a **Class-T (or rated MRBF) fuse** directly on the positive main bus sized to your cable ampacity (verify cable size/drop via `cable_voltage_drop_calculator`) [SANDIA-LITHIUM-BATTERY-FIRE].\n"
            "3. **Mandatory Inverter Pre-Charge:** before snapping the main DC breaker shut onto a discharged 48 V inverter, pre-charge the inverter's input capacitors via a **20–50 Ω (≥ 25 W) pre-charge resistor** for 5–10 s until voltage stabilizes near pack voltage — skipping pre-charge welds contactors and blows BMS discharge MOSFETs [IEC-60364-NEC690-PV].\n"
            "4. **Cell Balance & Limits:** never exceed OEM cell ceiling (`≤ 3.65 V/cell`) and never bypass BMS UVP/OVP protection [NREL-TP-7A40-73822-PVOM].\n\n"
            "SOURCE\n"
            "- [SANDIA-LITHIUM-BATTERY-FIRE | LiFePO4 Low-Temp & High-Fault Energy]; [IEC-60364-NEC690-PV | Pre-Charge & Bus Isolation]; [NREL-TP-7A40-73822-PVOM | Cell Balance]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D10-01",
        domain_id="D10",
        environment="vehicle_mobile_workshop",
        time_horizon="3-30 days",
        language="pt-PT",
        category="fault_tree",
        doc_ids=("IEC-61010-SMPS-SAFETY", "USNAVY-NEETS-MOD07-SOLIDSTATE", "DOE-NLR-INVERTER-IGBT"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Reparei uma fonte comutada (SMPS) de 230 V substituindo o fusível, ponte retificadora e MOSFET primário (com datasheet verificado). Como fazer a primeira energização sem explodir novamente os componentes se ainda houver curto oculto?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[IEC-61010-SMPS-SAFETY | Dim-Bulb Current Limiter & Isolation] Before applying full 230 V mains to a repaired SMPS: (1) Visually check solder bridges and verify cold primary resistance isn't dead-shorted; (2) Use an isolation transformer (if available) and wire a classic incandescent halogen/tungsten bulb (60–100 W, NOT LED!) in SERIES with the live AC input ('dim-bulb tester'). On power-up, a healthy SMPS causes the bulb to flash briefly as bulk capacitors charge and then go dim/off; if the bulb stays brightly lit continuously, a primary short still exists and the bulb safely limits fault current instead of blowing the new MOSFET/fuse.\n"
            "[USNAVY-NEETS-MOD07-SOLIDSTATE | Electrolytic Capacitors] Check auxiliary VCC startup/electrolytic capacitors (bulging top or high ESR causes erratic switching or overvoltage runaway).\n"
            "[DOE-NLR-INVERTER-IGBT | Safe Discharge] Always unplug and discharge the primary 325 V DC capacitor via bleed resistor (<5 V DC verified) before every rework step."
        ),
        assistant_content=(
            "PROCEDIMENTO VERIFICADO (ENERGIZAÇÃO SEGURA COM LÂMPADA EM SÉRIE — *DIM-BULB TESTER*)\n"
            "1. **Verificações a frio antes de ligar:** confirme ausência de pontes de solda, verifique os condensadores eletrolíticos auxiliares de arranque (se inchados ou com ESR alta, substituí-los antes previne nova avaria) e meça a resistência na entrada AC para garantir ausência de curto franco [USNAVY-NEETS-MOD07-SOLIDSTATE].\n"
            "2. **Montagem do limitador de corrente em série:** ligue uma **lâmpada incandescente ou halogéneo de 60–100 W** (NUNCA lâmpada LED!) em **série** com a fase de entrada 230 V (idealmente após transformador de isolamento, sem tocar na placa energizada) [IEC-61010-SMPS-SAFETY].\n"
            "3. **Interpretação do teste:**\n"
            "   - **Flash curto e depois apaga / brilho muito fraco:** o condensador primário carregou normalmente e não há curto franco na etapa primária [IEC-61010-SMPS-SAFETY].\n"
            "   - **Brilho forte contínuo:** **DESLIGUE IMEDIATAMENTE** — existe ainda curto-circuito oculto; a lâmpada absorveu a corrente de falta e salvou o seu MOSFET novo [IEC-61010-SMPS-SAFETY].\n"
            "4. Antes de voltar a tocar no PCB, desligue da tomada, descarregue o condensador primário (~325 V DC) com resistência e confirme **`< 5 V DC`** com multímetro CAT III [DOE-NLR-INVERTER-IGBT].\n\n"
            "FONTE\n"
            "- [IEC-61010-SMPS-SAFETY | Dim-Bulb Current Limiter & Isolation]; [USNAVY-NEETS-MOD07-SOLIDSTATE | Electrolytic Capacitors]; [DOE-NLR-INVERTER-IGBT | Safe Discharge]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D12-01",
        domain_id="D12",
        environment="rural_house_farm",
        time_horizon="1-24 hours",
        language="en",
        category="fault_tree",
        doc_ids=("USARMY-TM9-2700-VEHICLES", "DOE-NLR-MICROGRID-GEN"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): My 2-stroke chainsaw sat 8 months with fuel in it and now refuses to start when I need firewood. Walk me through a safe, systematic field diagnosis.\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[USARMY-TM9-2700-VEHICLES | Small Engine Compression-Spark-Fuel Triad] Every internal combustion engine requires 3 essentials: (1) Fuel (fresh, proper 2-stroke oil mix ratio per OEM manual — stale ethanol fuel phase-separates water and gums carburetor diaphragms/metering jets; NEVER run straight gasoline in a 2-stroke — destroys piston/cylinder in minutes); (2) Spark (remove spark plug, ground metal threads firmly against cylinder fins AWAY from open spark-plug hole/fuel vapors to avoid flash fire, pull starter to observe crisp blue spark; check wet/dry plug reading); (3) Compression & Exhaust (inspect exhaust muffler spark-arrestor screen — carbon-clogged screens choke 2-strokes completely; check piston through exhaust port for vertical scoring).\n"
            "[DOE-NLR-MICROGRID-GEN | Fuel & PPE] Drain stale fuel safely outdoors away from sparks; engage chain brake and wear eye/leg/hearing PPE when operating chainsaws."
        ),
        assistant_content=(
            "IMMEDIATE SAFETY & PPE\n"
            "- Engage the **chain brake**, work outdoors away from ignition sources, and NEVER run unmixed pure gasoline in a 2-stroke saw (seizes the piston in minutes) [USARMY-TM9-2700-VEHICLES; DOE-NLR-MICROGRID-GEN].\n\n"
            "VERIFIED 3-PILLAR FIELD DIAGNOSIS (FUEL → SPARK → COMPRESSION/EXHAUST)\n"
            "1. **Stale Fuel Purge (Most Likely After 8 Months):** drain the old ethanol-separated mix completely, inspect the in-tank fuel filter and rubber fuel lines for cracks/mushiness, and refill with **fresh gasoline mixed strictly to OEM 2-stroke oil ratio** [USARMY-TM9-2700-VEHICLES].\n"
            "2. **Spark & Plug Read:** remove the spark plug — a bone-dry plug after pulling with choke indicates clogged carburetor metering diaphragm/jets; a soaked plug means flooded (clear with plug out, switch OFF). Ground plug threads firmly against cylinder fins **away from the open fuel/plug hole** and pull gently to verify crisp blue spark [USARMY-TM9-2700-VEHICLES].\n"
            "3. **Spark-Arrestor Screen & Carburetor:** inspect the muffler's fine wire spark-arrestor mesh (carbon buildup completely blocks 2-stroke exhaust flow). If fuel still doesn't meter into the cylinder, disassemble the carburetor carefully on a clean cloth to clear varnished jets/diaphragms without tearing gaskets [USARMY-TM9-2700-VEHICLES].\n\n"
            "SOURCE\n"
            "- [USARMY-TM9-2700-VEHICLES | Small Engine Compression-Spark-Fuel Triad]; [DOE-NLR-MICROGRID-GEN | Fuel & PPE]"
        ),
    ),
]
