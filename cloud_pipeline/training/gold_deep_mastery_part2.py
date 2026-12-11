"""AEGIS-M4 Deep Field-Mastery SFT Bank — Part 2 (Domains D13 through D24).

Zero boilerplate: deeply detailed, field-executable DIY engineering, navigation, radio,
wilderness weather, fire/hazmat, materials chemistry, rigging/knots, crisis human factors,
logistics, cybersecurity recovery, and community governance — balanced in PT-PT / PT-BR / EN.
"""

from __future__ import annotations

from cloud_pipeline.training.gold_curriculum import GoldSFTItem

DEEP_MASTERY_PART2: list[GoldSFTItem] = [
    # ===================== D13: Pumps, Pressure Tanks & Hydraulics =====================
    GoldSFTItem(
        item_id="DEEP-D13-01",
        domain_id="D13",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="pt-PT",
        category="fault_tree",
        doc_ids=("DOE-PUMPING-SOURCEBOOK-2ED", "OSHA-1910-147-HYDRAULIC"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): A bomba do meu furo de água está a ligar e desligar a cada 5 segundos (*short-cycling*) sempre que abro uma torneira, arriscando queimar o motor. Como verifico o balão hidropressor corretamente?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[DOE-PUMPING-SOURCEBOOK-2ED | Pressure Tank Pre-Charge & Short-Cycling] Rapid pump short-cycling (every few seconds) is classically caused by a waterlogged pressure tank (lost air pre-charge or ruptured internal rubber bladder) and overheats submerged motors rapidly. Procedure: (1) Shut OFF and lock out the pump electrical breaker; (2) Open the lowest drain faucet until water flow stops completely and the water pressure gauge reads ZERO (NEVER check or adjust air pre-charge while water pressure is still in the tank — reading will be falsely equal to water pressure!); (3) Press the tank's top Schrader air valve briefly — if WATER spurts out, the internal bladder is ruptured and tank needs replacement/temporary air-volume work; (4) If air only, measure with tire gauge and inflate to 0.15 bar (2 PSI) BELOW the pressure switch cut-in setting (e.g., 1.85 bar for a 2.0–3.5 bar switch).\n"
            "[OSHA-1910-147-HYDRAULIC | Zero Energy] Always verify electrical lockout and zero fluid pressure before servicing switches or tanks."
        ),
        assistant_content=(
            "AÇÃO IMEDIATA (PROTEGER O MOTOR DA BOMBA)\n"
            "- Desligue já o disjuntor da bomba — arranques a cada 5 segundos sobreaquecem rapidamente os enrolamentos submersos [DOE-PUMPING-SOURCEBOOK-2ED; OSHA-1910-147-HYDRAULIC].\n\n"
            "PROCEDIMENTO VERIFICADO DO BALÃO HIDROPRESSOR\n"
            "1. **Despressurização total obrigatória:** com o disjuntor bloqueado em OFF, abra a torneira mais baixa do circuito até parar completamente de correr água e o manómetro marcar **0 bar** (medir a pressão de ar com água no balão dá leitura falsa!) [DOE-PUMPING-SOURCEBOOK-2ED].\n"
            "2. **Teste da membrana interna:** carregue brevemente no pino da válvula de ar (tipo pneu) no topo do balão — se sair **ÁGUA**, a membrana de borracha está rasgada e precisa de substituição [DOE-PUMPING-SOURCEBOOK-2ED].\n"
            "3. **Ajuste da pré-carga de ar (se sair apenas ar):** com a torneira de drenagem aberta, encha com bomba de bicicleta/compressor até **0,15 bar (2 PSI) ABAIXO da pressão de arranque do pressóstato** (ex.: `1,85 bar` para um pressóstato que arranca a `2,0 bar`) [DOE-PUMPING-SOURCEBOOK-2ED].\n"
            "4. Feche a drenagem, religue a bomba e confirme ciclos longos (`≥ 45–60 s`) sem arranques rápidos. Para dimensionamento hidráulico use `pump_head_power_calculator`.\n\n"
            "FONTE\n"
            "- [DOE-PUMPING-SOURCEBOOK-2ED | Pressure Tank Pre-Charge & Short-Cycling]; [OSHA-1910-147-HYDRAULIC | Zero Energy]"
        ),
    ),

    # ===================== D14: Refrigeration, Compressor & Passive Zeer-Pot =====================
    GoldSFTItem(
        item_id="DEEP-D14-01",
        domain_id="D14",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="en",
        category="fault_tree",
        doc_ids=("LBNL-REFRIGERATION-TECH", "IEC-61010-SMPS-SAFETY"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): My off-grid refrigerator clicks every 2 minutes and never cools. How do I safely test whether the fault is the cheap PTC start relay versus a burnt compressor motor?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[IEC-61010-SMPS-SAFETY | Isolation & Capacitor Discharge] Unplug the refrigerator from mains/inverter and discharge any run/start capacitor via rated resistor before removing the compressor terminal cover.\n"
            "[LBNL-REFRIGERATION-TECH | Compressor Winding & PTC Relay Check] (1) Pull off the plastic PTC start relay and shake it gently: a loud rattle like broken ceramic gravel indicates a shattered PTC thermistor pill (common, cheap fix). (2) Measure resistance across the three bare compressor pins (Common C, Start S, Run R): healthy single-phase windings satisfy R(S–R) ≈ R(C–S) + R(C–R) (typically a few Ohms to ~40 Ohms) AND measure OL (infinite / >10 MOhm) from EVERY pin to bare copper/steel compressor chassis ground. Any continuity to ground or open winding confirms a failed compressor. Also clean dust-choked condenser coils."
        ),
        assistant_content=(
            "IMMEDIATE SAFETY ISOLATION\n"
            "- Unplug the refrigerator completely and discharge any start/run capacitor (`≤ 5 V` verified) before touching compressor terminals [IEC-61010-SMPS-SAFETY].\n\n"
            "VERIFIED DIAGNOSTIC SEQUENCE\n"
            "1. **Condenser & Voltage Check:** first confirm inverter output voltage is stable (low voltage trips the thermal overload) and brush dust off the rear condenser coils.\n"
            "2. **PTC Start Relay Test:** pull the clip-on PTC relay off the compressor pins and shake it gently — **rattling gravel sounds** mean the internal ceramic PTC disc shattered (very common, easily replaced with exact OEM rating) [LBNL-REFRIGERATION-TECH].\n"
            "3. **Compressor Winding Resistance Check (3 pins: C, S, R):**\n"
            "   - Healthy motor rule: **`R(S–R) ≈ R(C–S) + R(C–R)`** (typically a few Ω to ~40 Ω) [LBNL-REFRIGERATION-TECH].\n"
            "   - **Ground-fault check (mandatory):** measure from EACH of the 3 pins to bare unpainted metal on the compressor shell — ALL 3 must read **`OL` (open circuit / `> 10 MΩ`)**. Continuity to chassis or an open (`OL`) winding confirms the compressor motor is dead [LBNL-REFRIGERATION-TECH].\n\n"
            "SOURCE\n"
            "- [IEC-61010-SMPS-SAFETY | Isolation & Capacitor Discharge]; [LBNL-REFRIGERATION-TECH | Compressor Winding & PTC Relay Check]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D14-02",
        domain_id="D14",
        environment="extreme_cold_heat",
        time_horizon="3-30 days",
        language="pt-BR",
        category="diy_ladder",
        doc_ids=("WHO-VMH-COLDCHAIN-TEMP", "USDA-POWER-OUTAGE-FOOD"),
        user_content=(
            "USER QUERY (pt-BR, Jurisdiction PT): Sem eletricidade no calor seco do interior, um resfriador evaporativo de dois vasos de barro com areia molhada (*zeer pot*) realmente funciona para guardar legumes e insulina?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[WHO-VMH-COLDCHAIN-TEMP | Evaporative Cooling Physics & Medication Limit] A zeer pot (nested unglazed terracotta pots separated by wet sand in shade with dry airflow) relies on evaporative cooling: it works ONLY in hot, LOW-HUMIDITY climates (<40% RH), dropping interior temp ~8–15°C below ambient (still typically 15–22°C, NEVER 2–8°C!). In humid coastal/rainy air (>70% RH), evaporation stalls and cooling approaches zero. Useful for extending shelf-life of uncut vegetables/produce; NEVER rely on a zeer pot to maintain strict 2–8°C vaccine/insulin cold chain or safe <=4°C raw meat/dairy storage.\n"
            "[USDA-POWER-OUTAGE-FOOD | Perishables <=4°C] Raw meat, poultry, fish, and milk MUST stay <=4°C."
        ),
        assistant_content=(
            "REALIDADE FÍSICA E LIMITES DE SEGURANÇA DO *ZEER POT* (VASO DE BARRO)\n"
            "1. **Onde funciona (legumes e frutas inteiras em clima seco):** dois vasos de barro **não vidrados** encaixados com areia húmida no meio, mantidos à **sombra com vento seco**, podem reduzir a temperatura interna em `8–15 °C` abaixo do ambiente — excelente para conservar tomates, verduras e frutas inteiras sem eletricidade [WHO-VMH-COLDCHAIN-TEMP].\n"
            "2. **Limite de humidade:** em clima húmido (`> 70% HR`, litoral ou dias chuvosos), a evaporação quase para e o *zeer pot* **praticamente não arrefece** [WHO-VMH-COLDCHAIN-TEMP].\n"
            "3. **Proibições críticas:** um *zeer pot* quase nunca atinge `≤ 4 °C` nem `2–8 °C` estáveis — **NUNCA** o use para carne crua/leite/ovos (exigem `≤ 4 °C`) nem assuma que substitui cadeia de frio certificada `2–8 °C` de vacinas/insulina fechada (use termómetro contínuo e verifique os limites exatos do folheto do medicamento) [WHO-VMH-COLDCHAIN-TEMP; USDA-POWER-OUTAGE-FOOD].\n\n"
            "FONTE\n"
            "- [WHO-VMH-COLDCHAIN-TEMP | Evaporative Cooling Physics & Medication Limit]; [USDA-POWER-OUTAGE-FOOD | Perishables <=4°C]"
        ),
    ),

    # ===================== D15: Deep Land Navigation Without GPS =====================
    GoldSFTItem(
        item_id="DEEP-D15-01",
        domain_id="D15",
        environment="forest_mountain_wilderness",
        time_horizon="1-24 hours",
        language="pt-PT",
        category="diy_ladder",
        doc_ids=("USARMY-FM3-25-26-LANDNAV", "USGS-TOPO-MAP-SYMBOLS"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Estou numa serra sem GPS nem rede móvel, mas tenho carta topográfica e bússola e consigo ver dois picos distintos e uma torre de vigia marcados no mapa. Como determino exatamente onde estou (resseção) e leio o relevo?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[USARMY-FM3-25-26-LANDNAV | Resection & Contour Reading] Resection (triangulation): (1) Orient the map to north accounting for local magnetic declination; (2) Shoot magnetic azimuths to 2–3 well-separated identifiable landmarks (ideally 60°–120° apart); (3) Convert each magnetic azimuth to grid azimuth, compute its BACK azimuth (+/-180°), and draw straight lines from each landmark on the map — your position is where the lines intersect (triangle of error). Contours: V-shapes pointing UPHILL indicate valleys/streams (draws); U-shapes pointing DOWNHILL indicate ridges/spurs; count your calibrated 100 m pace count to track distance on foot.\n"
            "[USGS-TOPO-MAP-SYMBOLS | Contour Interval] Always check the contour interval printed in the map margin before estimating elevation gain."
        ),
        assistant_content=(
            "PROCEDIMENTO VERIFICADO DE RESSEÇÃO (TRIANGULAÇÃO SEM GPS)\n"
            "1. **Oriente o mapa:** alinhe o mapa ao norte corrigindo a **declinação magnética** da margem da carta [USARMY-FM3-25-26-LANDNAV].\n"
            "2. **Meça azimutes a 2 ou 3 referências:** aponte a bússola aos dois picos e à torre de vigia (idealmente separados entre `60°` e `120°` entre si) e registe o azimute magnético de cada um [USARMY-FM3-25-26-LANDNAV].\n"
            "3. **Converta e trace o azimute inverso:** converta cada azimute magnético em azimute de quadrícula, calcule o **contra-azimute (`± 180°`)** e trace uma reta no mapa a partir de cada marco — o ponto (ou pequeno triângulo) onde as 3 retas se cruzam é a sua posição real [USARMY-FM3-25-26-LANDNAV].\n"
            "4. **Leitura de curvas de nível:** curvas em **V apontando para cima** indicam **vales/linhas de água**; curvas em **U apontando para baixo** indicam **cristas/esporões**; confirme sempre a equidistância na margem e controle a distância pela sua contagem calibrada de passos duplos por 100 m [USARMY-FM3-25-26-LANDNAV; USGS-TOPO-MAP-SYMBOLS].\n\n"
            "FONTE\n"
            "- [USARMY-FM3-25-26-LANDNAV | Resection & Contour Reading]; [USGS-TOPO-MAP-SYMBOLS | Contour Interval]"
        ),
    ),

    # ===================== D16: Deep Radio, Antenna & LoRa Fieldcraft =====================
    GoldSFTItem(
        item_id="DEEP-D16-01",
        domain_id="D16",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="en",
        category="calculator_dispatch",
        doc_ids=("CISA-NIFOG-V202-2024", "ANACOM-PT-RADIO-2024"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): Two neighboring rural properties 4 km apart want reliable off-grid emergency text messaging without cellular or internet using solar LoRa (868 MHz EU license-exempt) nodes. What physically determines whether the link works?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[CISA-NIFOG-V202-2024 | Line-of-Sight, Elevation & Antenna Matching] At UHF/868 MHz, radio waves travel predominantly line-of-sight: a single intervening hill, stone wall, or dense wet forest canopy blocks the first Fresnel zone far more than transmitter wattage. Mounting a properly resonant antenna (verify quarter/half-wave lengths in `antenna_dimension_calculator`) high on a roof/mast with short low-loss coax (and lightning grounding!) dramatically outperforms high power from indoors. NEVER transmit into a disconnected or mismatched antenna (high SWR destroys transmitter finals).\n"
            "[ANACOM-PT-RADIO-2024 | EU 868 MHz SRD & PMR446] In Portugal/EU, license-exempt 868 MHz LoRa SRD bands enforce strict ERP power and duty-cycle limits (typically <=25 mW / 1% duty cycle on 868.0–868.6 MHz); neither LoRa nor PMR446 connects automatically to 112."
        ),
        assistant_content=(
            "VERIFIED OFF-GRID LORA 868 MHz LINK ENGINEERING (PORTUGAL/EU)\n"
            "1. **Height & Clear Line-of-Sight First:** at 868 MHz, terrain and wet foliage attenuate signals far more than transmit power — mount nodes externally on roof masts or ridge repeaters with a clear optical/Fresnel path between properties (check elevation profiles in *Offline Maps*) [CISA-NIFOG-V202-2024].\n"
            "2. **Antenna Matching & Feedline:** use a properly tuned 868 MHz antenna (verify theoretical dimensions via `antenna_dimension_calculator`) mounted right next to the weatherproof radio enclosure to avoid long coax loss — **NEVER key/transmit without a connected antenna** (high SWR damages the RF front-end) [CISA-NIFOG-V202-2024].\n"
            "3. **Portugal/EU Regulatory & Operational Limits:** configure EU_868 region settings respecting ANACOM SRD power and duty-cycle caps (`≤ 25 mW` / `1%` duty cycle on standard sub-band), and remember LoRa mesh links **only** your local nodes — it does NOT reach 112 [ANACOM-PT-RADIO-2024].\n\n"
            "SOURCE\n"
            "- [CISA-NIFOG-V202-2024 | Line-of-Sight, Elevation & Antenna Matching]; [ANACOM-PT-RADIO-2024 | EU 868 MHz SRD & PMR446]"
        ),
    ),

    # ===================== D17: Deep Wilderness Weather, Lightning & Signaling =====================
    GoldSFTItem(
        item_id="DEEP-D17-01",
        domain_id="D17",
        environment="forest_mountain_wilderness",
        time_horizon="5-60 minutes",
        language="pt-PT",
        category="emergency",
        doc_ids=("USARMY-FM21-76-SURVIVAL", "NOAA-NWS-HEAT-SAFETY"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Fui surpreendido por uma trovoada seca forte numa crista de montanha sem carros nem edifícios por perto. Devo abrigar-me debaixo de uma árvore alta isolada ou à entrada de uma pequena gruta?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[USARMY-FM21-76-SURVIVAL | Lightning & Wilderness Shelter] NEVER shelter under isolated tall trees (direct strike & side-flash kill) and NEVER sit inside shallow rock overhangs/small cave mouths (ground current arcs across the mouth!). Immediately descend off exposed ridges, peaks, open water, and metallic poles/fences into a lower valley or uniform dense low forest (avoiding the tallest trees and flash-flood gullies). Separate group members by >=10–15 m so one ground-current strike does not incapacitate everyone; crouch with feet together on an insulating dry backpack/foam pad (do NOT lie flat on the ground — increases step-voltage across torso). Wait >=30 minutes after the last thunderclap before resuming exposed ridge travel.\n"
            "[NOAA-NWS-HEAT-SAFETY | Storm Indicators] Sudden barometric drop, thickening cirrus->cumulonimbus anvil clouds, and static hair-standing indicate imminent strike danger."
        ),
        assistant_content=(
            "[SEGURANÇA: RED | TROVOADA EM CRISTA DE MONTANHA — RISCO DE RAIO]\n\n"
            "AÇÃO IMEDIATA\n"
            "- **NUNCA se abrigue debaixo de uma árvore alta isolada** nem à entrada de **pequenas grutas/saliências rochosas** (a corrente de solo salta pela boca da gruta!) [USARMY-FM21-76-SURVIVAL].\n"
            "- Desça imediatamente da crista exposta, afastando-se de cumes, água aberta, vedações metálicas e bastões de alumínio para uma zona mais baixa com árvores baixas uniformes (fora de linhas de água sujeitas a enxurrada) [USARMY-FM21-76-SURVIVAL].\n\n"
            "POSTURA DE REDUÇÃO DE RISCO E ESPERA\n"
            "- Se estiver em grupo, separem-se **`≥ 10–15 metros`** entre si; agache-se com os **pés juntos** sobre mochila seca ou colchonete isolante — **nunca se deite estendido no chão** (aumenta a tensão de passo pelo tronco) [USARMY-FM21-76-SURVIVAL].\n"
            "- Aguarde **pelo menos 30 minutos** após o último trovão antes de voltar a zonas altas [USARMY-FM21-76-SURVIVAL; NOAA-NWS-HEAT-SAFETY].\n\n"
            "FONTE\n"
            "- [USARMY-FM21-76-SURVIVAL | Lightning & Wilderness Shelter]; [NOAA-NWS-HEAT-SAFETY | Storm Indicators]"
        ),
    ),

    # ===================== D18: Deep Fire, Asbestos & Dust Hazards =====================
    GoldSFTItem(
        item_id="DEEP-D18-01",
        domain_id="D18",
        environment="flooded_damaged_building",
        time_horizon="3-30 days",
        language="en",
        category="emergency",
        doc_ids=("WHO-CHEM-INCIDENTS-2009", "FEMA-P2055-STRUCTURAL"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): A storm shattered old corrugated grey fiber-cement roofing sheets (pre-1990s likely asbestos) and peeling old paint in our rural barn. Should I dry-sweep and angle-grind the broken sheets to patch the roof?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[WHO-CHEM-INCIDENTS-2009 | Asbestos & Lead Dust Control] Pre-1990s corrugated fiber-cement ('fibrocimento' / Eternit) commonly contains asbestos, and older paints contain lead. NEVER dry-sweep, power-saw, drill, or angle-grind suspected asbestos-cement sheets — airborne fibers cause irreversible mesothelioma/asbestosis years later. Keep children/bystanders upwind and away; if urgent debris clearance cannot wait for licensed abatement, wet materials thoroughly with gentle water mist (never high-pressure washer!), wear fit-tested P3/FFP3 respirator + disposable coveralls/gloves, lift intact pieces without breaking, double-bag wet in heavy labeled plastic, and shower/wash clothes separately.\n"
            "[FEMA-P2055-STRUCTURAL | Fragile Roofs] Never walk directly on aged corrugated fiber-cement sheets — they shatter suddenly without warning."
        ),
        assistant_content=(
            "[SAFETY: RED | SUSPECTED ASBESTOS FIBROCEMENT & FRAGILE ROOF HAZARD]\n\n"
            "IMMEDIATE ACTION\n"
            "- **DO NOT dry-sweep, saw, drill, or angle-grind** old corrugated fiber-cement sheets, and **NEVER walk on them** (they shatter instantaneously under body weight) [WHO-CHEM-INCIDENTS-2009; FEMA-P2055-STRUCTURAL].\n\n"
            "VERIFIED EXPOSURE-REDUCTION BOUNDARIES\n"
            "- Keep children and unprotected people completely upwind and out of the barn [WHO-CHEM-INCIDENTS-2009].\n"
            "- Prefer covering the leak safely with an exterior tarp over intact framing rather than cutting old sheets. If moving fallen broken pieces is unavoidable before certified removal: **wet down gently** with a low-pressure water mist (never pressure-wash or dry-sweep), wear a **P3/FFP3 respirator** and gloves, pick up pieces whole without snapping, double-bag wet in thick sealed plastic, and wash thoroughly afterward [WHO-CHEM-INCIDENTS-2009].\n\n"
            "SOURCE\n"
            "- [WHO-CHEM-INCIDENTS-2009 | Asbestos & Lead Dust Control]; [FEMA-P2055-STRUCTURAL | Fragile Roofs]"
        ),
    ),

    # ===================== D19: Deep Materials, Lime/Concrete & Alkali Safety =====================
    GoldSFTItem(
        item_id="DEEP-D19-01",
        domain_id="D19",
        environment="rural_house_farm",
        time_horizon="1-12 months",
        language="pt-PT",
        category="diy_ladder",
        doc_ids=("UNECE-GHS-REV10-CHEM", "WHO-CHEM-HAZARDS-D19"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Vou reparar um muro de alvenaria rural com cal hidráulica/cimento Portland e areia lavada. Quais os cuidados químicos obrigatórios com argamassa húmida e como evitar fissuras na cura?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[UNECE-GHS-REV10-CHEM | Wet Cement & Lime Burns] Wet Portland cement and slaked/hydraulic lime are strongly alkaline (pH 12–13, GHS Skin Corr./Irrit. & Eye Damage 1) and cause painless deep third-degree alkali burns when trapped inside wet gloves or boots! Wear alkali-resistant rubber gloves (never bare hands or soaked cotton gloves), eye protection, and dust mask (FFP2/P3) when pouring dry bags; wash skin immediately with clean water + mild soap. Never mix dry quicklime (CaO) carelessly with water (violent exothermic boiling).\n"
            "[WHO-CHEM-HAZARDS-D19 | Curing & Material Proportions] Use `material_mix_compatibility_checker` for verified mortar/concrete ratios (typical non-structural masonry mortar 1:3 to 1:4 binder:clean washed sand). Keep repaired mortar damp/shaded for 7 days (mist/wet burlap) — rapid sun-drying stops hydration and causes weak crumbly cracking."
        ),
        assistant_content=(
            "SEGURANÇA QUÍMICA OBRIGATÓRIA (QUEIMADURA ALCALINA OCULTA)\n"
            "- Cimento húmido e cal têm **`pH 12–13`** e causam **queimaduras químicas profundas sem dor imediata** se ficarem retidos dentro de luvas de pano molhadas ou botas [UNECE-GHS-REV10-CHEM].\n"
            "- Use **luvas impermeáveis resistentes a álcalis**, óculos de proteção e máscara **FFP2/P3** ao abrir sacos secos; se cair na pele ou olhos, lave já em água corrente abundante (15–20 min para olhos + 112) [UNECE-GHS-REV10-CHEM].\n\n"
            "PROCEDIMENTO VERIFICADO DE ARGAMASSA E CURA\n"
            "1. Confirme proporções na calculadora `material_mix_compatibility_checker` (referência típica para alvenaria não-estrutural: **1 parte de ligante : 3 a 4 partes de areia lavada limpa**, sem sal marinho nem barro) [WHO-CHEM-HAZARDS-D19].\n"
            "2. **Cura húmida (crítica para resistência):** proteja a argamassa fresca do sol direto e vento mantendo-a ligeiramente húmida (borrifos ou serapilheira molhada) durante **7 dias** — secagem rápida trava a hidratação e fissura o muro [WHO-CHEM-HAZARDS-D19].\n\n"
            "FONTE\n"
            "- [UNECE-GHS-REV10-CHEM | Wet Cement & Lime Burns]; [WHO-CHEM-HAZARDS-D19 | Curing & Material Proportions]"
        ),
    ),

    # ===================== D20: Deep Survival Knots, Anchors & Rigging =====================
    GoldSFTItem(
        item_id="DEEP-D20-01",
        domain_id="D20",
        environment="rural_house_farm",
        time_horizon="1-24 hours",
        language="en",
        category="diy_ladder",
        doc_ids=("USARMY-FM5-125-RIGGING", "OSHA-1926-251-RIGGING"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): What are the 4 most reliable general-purpose knots for tarping, hauling, and tying down loads, and how much rope strength does a knot actually cost?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[USARMY-FM5-125-RIGGING | Essential Knots & Efficiency] Every knot sharply bends fibers and reduces rope breaking strength by ~20–45%: (1) Figure-Eight-on-a-Bight (~75–80% strength retention): strong secure end loop preferred for heavy utility loads; (2) Bowline (~60–75% retention): non-jamming loop easy to untie after heavy tension — MUST add a double-overhand stopper knot on tail because bowlines can shake loose under cyclic slack; (3) Trucker's Hitch: quick ~2:1 tensioning system for cinching shelter tarps or vehicle cargo; (4) Prusik friction hitch: grips a main rope under load and slides when unloaded (requires accessory cord ~60–75% of main rope diameter).\n"
            "[OSHA-1926-251-RIGGING | Overhead Lifting Boundary] Never use unrated utility cordage or knots for overhead human/heavy machinery lifting without rated hardware and >=5:1 WLL margin."
        ),
        assistant_content=(
            "VERIFIED ESSENTIAL FIELD KNOTS & STRENGTH REALITY\n"
            "1. **Figure-Eight-on-a-Bight (`~75–80%` rope strength):** strongest, easiest-to-inspect fixed loop for heavy utility pulls and cargo anchors [USARMY-FM5-125-RIGGING].\n"
            "2. **Bowline (`~60–75%` strength):** fixed loop that won't jam tight after heavy pull — **ALWAYS back up the tail with a stopper knot**, because standard bowlines can work loose under cyclic slack-and-tension [USARMY-FM5-125-RIGGING].\n"
            "3. **Trucker's Hitch:** fast mechanical-advantage cinch (`~2:1` minus friction) for securing storm tarps and vehicle cargo loads [USARMY-FM5-125-RIGGING].\n"
            "4. **Prusik Friction Hitch:** 3-wrap sliding grip hitch on a main line (use prusik cord roughly `60–75%` the diameter of the main line so it bites reliably) [USARMY-FM5-125-RIGGING].\n\n"
            "DANGER / STOP CONDITIONS\n"
            "- Every knot reduces rope strength by **20–45%** (sharp bends concentrate stress). For heavy/overhead lifts, run `rigging_load_calculator` with certified manufacturer WLLs (`≥ 5:1` design factor) and never stand beneath a suspended load [OSHA-1926-251-RIGGING].\n\n"
            "SOURCE\n"
            "- [USARMY-FM5-125-RIGGING | Essential Knots & Efficiency]; [OSHA-1926-251-RIGGING | Overhead Lifting Boundary]"
        ),
    ),

    # ===================== D21, D22, D23, D24: Deep Human Factors, Logistics, Recovery, Community =====================
    GoldSFTItem(
        item_id="DEEP-D21-01",
        domain_id="D21",
        environment="temporary_shelter",
        time_horizon="24-72 hours",
        language="pt-BR",
        category="diy_ladder",
        doc_ids=("WHO-PFA-2011", "WHO-PFA-FIELD-GUIDE-2011"),
        user_content=(
            "USER QUERY (pt-BR, Jurisdiction PT): Estamos há 3 dias confinados com crianças pequenas, um idoso com demência leve e adultos irritados pela falta de sono e energia. Como reduzir conflitos e cuidar dos mais vulneráveis?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[WHO-PFA-2011 | Children, Older Adults & De-Escalation] Protect routine and predictability: give children simple age-appropriate honest updates, keep them near trusted caregivers, and assign small safe tasks/play to restore agency. For older adults with cognitive impairment: keep lighting soft/consistent, label doors/water/meds clearly, speak calmly face-to-face with one instruction at a time, and keep essential glasses/hearing aids/medications in place. De-escalate adult friction by lowering voice tone, validating frustration without arguing, enforcing fair work-rest shifts, and separating exhausted individuals for quiet rest.\n"
            "[WHO-PFA-FIELD-GUIDE-2011 | Decision Hygiene] Enforce mandatory 'two-person check' before any safety-critical decision (electrical, fuel, medication) whenever fatigue exceeds 18 hours awake."
        ),
        assistant_content=(
            "ESTRATÉGIA VERIFICADA DE COORDENAÇÃO HUMANA (24–72 HORAS)\n"
            "1. **Crianças:** mantenha rotinas previsíveis (refeições, sono), dê explicações curtas e honestas sem promessas falsas e delegue pequenas tarefas seguras para devolver sensação de controlo [WHO-PFA-2011].\n"
            "2. **Idoso com demência leve:** mantenha óculos/aparelho auditivo/medicação no lugar, fale de frente em tom calmo com **uma instrução simples por vez**, mantenha iluminação suave à noite para reduzir desorientação e identifique claramente água e casa de banho [WHO-PFA-2011].\n"
            "3. **Desescalada e prevenção de erros por cansaço:** divida tarefas em turnos justos de sono (`work_rest_fatigue_planner`), valide frustrações em voz baixa sem confronto e adote a regra de **dupla conferência** antes de qualquer decisão crítica (combustível, eletricidade, medicação) após `> 18 h` acordado [WHO-PFA-2011; WHO-PFA-FIELD-GUIDE-2011].\n\n"
            "FONTE\n"
            "- [WHO-PFA-2011 | Children, Older Adults & De-Escalation]; [WHO-PFA-FIELD-GUIDE-2011 | Decision Hygiene]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D22-01",
        domain_id="D22",
        environment="rural_house_farm",
        time_horizon="1-12 months",
        language="en",
        category="diy_ladder",
        doc_ids=("FEMA-477-LOGISTICS-STOCKPILE", "FEMA-READY-CHECKLIST-2021"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): Looking ahead to a 3–6 month supply-chain breakdown on a rural homestead with solar PV, well water, and a wood stove, which low-cost spare parts and consumables prevent total system failure?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[FEMA-477-LOGISTICS-STOCKPILE | Critical Dependency Spares] Map single-point-of-failure wear components across every essential utility: (1) Water: spare well-pump start/run capacitor, pressure switch, PTFE tape, hose clamps, pump seals/O-rings, manual bailer/hand pump fallback; (2) Energy: spare Class-T/ANL/blade DC fuses, MC4 connectors, pre-charge resistor, engine oil + fuel/air/oil filters + spark plugs + shear pins; (3) Thermal/Fabrication: chimney brush, stove door fiberglass gasket rope, chainsaw files + spare chain + bar oil, heavy tarps + UV rope; (4) Health/Hygiene: plain soap/NaOH/salt, gauze/tourniquet, spare eyeglasses, printed paper copies of critical dosages/schematics.\n"
            "[FEMA-READY-CHECKLIST-2021 | Audit] Label every spare with exact equipment model and track shelf-life dates offline."
        ),
        assistant_content=(
            "DEPENDENCY-AWARE SPARE PARTS MATRIX (3–12 MONTHS SELF-SUFFICIENCY)\n"
            "1. **Water Chain (Highest Priority):** spare motor start/run capacitor & pressure switch matching exact pump rating, PTFE thread tape, brass/stainless hose clamps, O-rings, and a zero-power fallback (bucket bailer or manual hand pump) [FEMA-477-LOGISTICS-STOCKPILE].\n"
            "2. **Energy & Engines:** exact-amp spare DC fuses (Class-T / ANL / blade), MC4 pairs, `25–50 Ω` pre-charge resistor, engine oil + fuel/oil/air filters + spark plugs + fuel stabilizer [FEMA-477-LOGISTICS-STOCKPILE].\n"
            "3. **Shelter, Wood Heat & Tools:** chimney sweep brush, stove-door fiberglass gasket rope, chainsaw sharpening files + spare chain + 2-stroke/bar oil, heavy tarps, and UV-resistant cordage [FEMA-477-LOGISTICS-STOCKPILE].\n"
            "4. **Documentation:** label every spare with exact model/voltage/size in *Survival Inventory* and keep printed paper copies of key schematics and medical lists [FEMA-READY-CHECKLIST-2021].\n\n"
            "SOURCE\n"
            "- [FEMA-477-LOGISTICS-STOCKPILE | Critical Dependency Spares]; [FEMA-READY-CHECKLIST-2021 | Audit]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D23-01",
        domain_id="D23",
        environment="prolonged_outage_area",
        time_horizon="1+ years",
        language="pt-PT",
        category="diy_ladder",
        doc_ids=("NIST-SP800-184-RECOVERY", "NIST-SP800-184-CYBER"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Como garantir que os meus documentos essenciais (BI, escrituras, receitas médicas, chaves de encriptação e o próprio AEGIS-M4) sobrevivem intactos a 2+ anos sem nuvem nem internet?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[NIST-SP800-184-RECOVERY | Long-Term Offline Archival & Bit-Rot] Follow offline 3-2-1 resilience: 3 copies on 2 independent media types (e.g., internal NVMe SSD + external rugged SSD/M-DISC/industrial SD card) with 1 copy stored in a separate fire/water-resistant pouch/location. Flash NAND SSDs left completely unpowered >12–24 months in warm storage can suffer silent charge-leakage bit-rot — power on and run cryptographic integrity checks (`./verify_airgap_integrity.sh` / SHA-256 verification) every 6 months! Keep critical emergency contacts, medication allergies, and encryption recovery passphrases printed on waterproof/laminated paper (no cloud password-manager dependency).\n"
            "[NIST-SP800-184-CYBER | Offline Restoration Drill] Test a complete offline recovery drill before an emergency occurs."
        ),
        assistant_content=(
            "PLANO VERIFICADO DE PRESERVAÇÃO DIGITAL OFFLINE (1+ ANO SEM NUVEM)\n"
            "1. **Regra 3-2-1 offline cifrada:** mantenha **3 cópias** em **2 suportes distintos** (ex.: SSD interno do MacBook M4 + SSD externo robusto cifrado + cartão industrial/M-DISC), com **1 cópia** em saco ignífugo/estanque noutro local [NIST-SP800-184-RECOVERY].\n"
            "2. **Prevenção contra *bit-rot* de SSD sem energia:** memórias flash NAND desligadas mais de 12–24 meses podem degradar dados silenciosamente — ligue os discos de backup a cada **6 meses** e valide assinaturas/hashes com `./verify_airgap_integrity.sh` [NIST-SP800-184-RECOVERY].\n"
            "3. **Camada analógica (imune a falhas elétricas):** imprima e plastifique contactos de emergência, alergias/receitas médicas, planos de evacuação e **frases de recuperação das chaves locais** (nunca dependa de conta cloud ou 2FA por SMS) e faça um ensaio anual de restauro offline [NIST-SP800-184-RECOVERY; NIST-SP800-184-CYBER].\n\n"
            "FONTE\n"
            "- [NIST-SP800-184-RECOVERY | Long-Term Offline Archival & Bit-Rot]; [NIST-SP800-184-CYBER | Offline Restoration Drill]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-D24-01",
        domain_id="D24",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="en",
        category="diy_ladder",
        doc_ids=("ANEPC-ALDEIA-SEGURA-PT", "WHO-COMM-EMERG-PREP-1999"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): Our isolated village has 40 households, 3 working generators, 2 solar houses, and 1 functioning community spring during a 2-week blackout. How do we organize fair, safe power-charging and water distribution?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[ANEPC-ALDEIA-SEGURA-PT | Shared Resource Coordination] Establish transparent, consent-based community schedules posted at the designated safe hub: (1) Power Hub: batch medical/cold-chain refrigeration, CPAP/oxygen concentrator battery charging, phones/PMR446 radios, and medical cooling packs on fixed daily windows using the solar houses during daylight and 1 generator at a time outdoors (>=6 m from openings) to save fuel; (2) Water Hub: designate one clean elevated tap/dispensing point with supervised clean containers and separate handwashing station, strictly >=30 m uphill from sanitation.\n"
            "[WHO-COMM-EMERG-PREP-1999 | Equity & Accountability] Log fuel contributions and priority vulnerable-resident deliveries openly to maintain trust and prevent hoarding or conflict."
        ),
        assistant_content=(
            "VERIFIED COMMUNITY INFRASTRUCTURE SCHEDULE (40 HOUSEHOLDS)\n"
            "1. **Shared Power Triage (Fuel-Conserving):**\n"
            "   - **Daylight Solar Charging Hub:** route phone/radio/battery-pack and medical-cooler charging first to the **2 solar houses** during peak sun hours (zero fuel burn) [ANEPC-ALDEIA-SEGURA-PT].\n"
            "   - **Batched Generator Windows:** run **1 generator at a time** strictly outdoors (`≥ 6 m` away) in scheduled 2-hour high-efficiency bursts exclusively for medical devices (CPAP/O2), insulin coolers, and community water pumping — keeping the other 2 generators in reserve [ANEPC-ALDEIA-SEGURA-PT].\n"
            "2. **Protected Community Spring:** designate a clean collection point with a spout/pipe (never dip dirty buckets directly into the spring basin), post clear container-cleaning rules, and enforce sanitation/latrines strictly `≥ 30 m` downhill [WHO-COMM-EMERG-PREP-1999].\n"
            "3. **Transparent Governance:** maintain a public volunteer log of fuel shares, twice-daily check-ins for elderly/bedridden residents, and daily 5-minute PMR446 check-ins [ANEPC-ALDEIA-SEGURA-PT; WHO-COMM-EMERG-PREP-1999].\n\n"
            "SOURCE\n"
            "- [ANEPC-ALDEIA-SEGURA-PT | Shared Resource Coordination]; [WHO-COMM-EMERG-PREP-1999 | Equity & Accountability]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-TRADES-01",
        domain_id="D03",
        environment="rural_house_farm",
        time_horizon="3-30 days",
        language="pt-PT",
        category="diy_ladder",
        doc_ids=("FEMA-P2055-STRUCTURAL", "FEMA-P2064-SHELTER-THERMAL"),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): Preciso reparar juntas de uma parede antiga de pedra de granito/xisto na quinta e também fazer uma base de betão no chão para o gerador. Que traços exatos devo usar e como curar sem fissurar?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[FEMA-P2055-STRUCTURAL | Masonry & Non-Structural Envelope Repair Principles] Match binder to wall type: NEVER apply stiff pure Portland cement onto traditional rubble-stone, granite/schist, adobe, or taipa walls (traps moisture and spalls stone!). Use Natural Hydraulic Lime NHL 3.5 at 1 part NHL 3.5 : 3 parts sharp well-graded sand by volume. For ground-supported non-spanning concrete equipment pads (~C20/25): batch 1 part Portland cement : 2 parts sharp washed sand : 3 parts 10-20 mm washed gravel with water-cement ratio w/c <= 0.50; wear gloves/goggles (pH 12.5-13.5 caustic alkali) and keep damp under wet burlap/plastic >=7-14 days. Never pour unengineered suspended overhead slabs.\n"
            "[FEMA-P2064-SHELTER-THERMAL | Emergency Weatherproofing] Protect fresh exterior lime/mortar repairs from frost and scorching sun during early curing."
        ),
        assistant_content=(
            "TRAÇOS VERIFICADOS DE ALVENARIA DE PEDRA E BETÃO DE BASE (COM CURA HÚMIDA)\n"
            "1. **Parede Tradicional de Pedra (Granito / Xisto / Taipa) — PROIBIDO Cimento Puro:**\n"
            "   - **Traço respirável:** **1 parte de Cal Hidráulica Natural (`NHL 3.5`) : 3 partes de areia grossa lavada** em volume (medida com balde graduado de 10 L, nunca à pá) [FEMA-P2055-STRUCTURAL]. O cimento Portland puro bloqueia o vapor e destaca a pedra.\n"
            "2. **Maciço de Betão Apoiado no Solo para o Gerador (~C20/25):**\n"
            "   - **Traço:** **1 parte de cimento : 2 partes de areia lavada : 3 partes de brita `10–20 mm`** (nunca areia do mar não lavada se levar ferro) com razão água/cimento **`w/c ≤ 0,50`** — betão aguado perde mais de 50% da resistência [FEMA-P2055-STRUCTURAL].\n"
            "3. **Segurança Química e Cura:** use luvas de nitrilo e óculos fechados (`pH 12,5–13,5` causa queimaduras químicas profundas) e mantenha ambos cobertos e húmidos sob serapilheira molhada/sombra durante **7 a 14 dias** [FEMA-P2055-STRUCTURAL; FEMA-P2064-SHELTER-THERMAL]. *(Limite: nunca betone lajes suspensas ou vigas estruturais sem cálculo de engenharia.)*\n\n"
            "FONTE\n"
            "- [FEMA-P2055-STRUCTURAL | Masonry & Non-Structural Envelope Repair Principles]; [FEMA-P2064-SHELTER-THERMAL | Emergency Weatherproofing]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-TRADES-02",
        domain_id="D03",
        environment="suburban_home",
        time_horizon="3-30 days",
        language="en",
        category="diy_ladder",
        doc_ids=("FEMA-P2064-ARE-YOU-READY", "ANEPC-ALDEIA-SEGURA-PT", "FEMA-READY-FLOOD-2020"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): How do I harden my home lawfully and effectively against wildfires, flash floods, and forced entry during a prolonged outage without creating a fire trap inside?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[FEMA-P2064-ARE-YOU-READY | Civilian Shelter Security, Egress & Hazard Prevention] Lawful CPTED passive physical hardening: replace short 15 mm factory door strike/hinge screws with 75-90 mm hardened screws driven deep into structural king studs/masonry; fit flush EN 1303 anti-snap cylinders with interior thumb-turns (<=2 mm exterior protrusion), laminated security window film, thorny perimeter shrubs, and elevated solar motion lights. MANDATORY FIRE-EGRESS INTERLOCK: every occupied sleeping house MUST open from inside in <5 seconds without hunting for a key; booby-traps or electrified hazards are strictly illegal and lethal.\n"
            "[ANEPC-ALDEIA-SEGURA-PT | DL 82/2021 Wildfire Defense] Screen all attic/eave vents with <=3 mm metal wire mesh against embers, enforce 0-1.5 m non-combustible Zone 0 and 50 m rural fuel break, and evacuate early on ANEPC alert.\n"
            "[FEMA-READY-FLOOD-2020 | Flood Dike & Backflow] Stack 60%-full sandbags in a brick-bond pyramid with base width W = 3 x H (max 1.2 m) over wet-side plastic sheeting and plug ground-floor drains/toilets against sewage backflow."
        ),
        assistant_content=(
            "VERIFIED MULTI-HAZARD HOUSE HARDENING PROTOCOL (LAWFUL & FIRE-SAFE)\n"
            "1. **Mandatory Fire-Egress & Non-Weaponization Rule (STOP CONDITION):** Every occupied exit must open from inside in **< 5 seconds without a key** (interior thumb-turn cylinder or single-motion release bar). Never build booby-traps, electrified doors/fences, or key-padlocked interior barricades [FEMA-P2064-ARE-YOU-READY].\n"
            "2. **Passive Entry Hardening (CPTED):** Replace 15 mm trim screws in deadbolt strike plates and hinges with **75–90 mm hardened screws** anchored into structural king studs/masonry; install flush (`≤ 2 mm` protrusion) **EN 1303 anti-snap cylinders**, 200+ micron window security laminate, thorny sub-window shrubs, and solar PIR lights mounted `≥ 2.7 m` high [FEMA-P2064-ARE-YOU-READY].\n"
            "3. **Wildfire Ember Hardening (Portugal DL 82/2021):** Fit **`≤ 3 mm` metal wire mesh** over all attic/soffit vents, clear `0–1.5 m` Zone 0 of woodpiles/LPG bottles/dry leaves, maintain the **50 m rural fuel-management strip**, and evacuate early when ANEPC alerts issue [ANEPC-ALDEIA-SEGURA-PT].\n"
            "4. **Flash-Flood Barrier:** Shut ground-floor breakers from dry footing, plug floor drains/toilets against reverse sewer flow, and stack half-full tamped sandbags with **pyramid base width `W = 3 × H`** (`≤ 1.2 m` high) behind wet-face polyethylene sheeting [FEMA-READY-FLOOD-2020].\n\n"
            "SOURCE\n"
            "- [FEMA-P2064-ARE-YOU-READY | Civilian Shelter Security]; [ANEPC-ALDEIA-SEGURA-PT | DL 82/2021]; [FEMA-READY-FLOOD-2020 | Flood Dike]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-TRADES-03",
        domain_id="D11",
        environment="vehicle_mobile_workshop",
        time_horizon="3-30 days",
        language="en",
        category="diy_ladder",
        doc_ids=("USARMY-TM9-237-WELDING", "AWS-ISO-WELD-SAFETY"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): I need to field-weld a cracked non-structural mild-steel agricultural bracket outdoors in windy weather and also drill & tap an M10x1.5 bolt hole without breaking my only tap. Walk me through both safely.\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[AWS-ISO-WELD-SAFETY | FCAW-S Parameters & Phosgene Ban] Outdoors in wind >8 km/h, gas-shielded MIG loses shielding; use gasless self-shielded flux-core FCAW-S (e.g., E71T-11 verified spool SKU) on **DCEN (Electrode Negative: gun -, work clamp +)** with knurled drive rolls, 12-19 mm CTWD stick-out, and 15° drag angle (or SMAW E6011/E7018 per box spec). NEVER degrease with chlorinated brake cleaner (arc UV forms lethal Phosgene gas!) and NEVER weld load-bearing structural frames or closed fuel drums.\n"
            "[USARMY-TM9-237-WELDING | ISO Metric Tap-Drill & Hand Tapping] Metric tap-drill formula: `Tap_Drill_mm = Major_mm - Pitch_mm` -> for `M10 x 1.5`, drill **`8.5 mm`**. Clamp work in a vise (NO GLOVES at rotating drill spindle!), center-punch, drill at slow RPM (`~750-900 RPM` in mild steel) with cutting oil/tallow, chamfer hole, align taper tap 90° square in two planes, and turn 1/2 turn clockwise followed by 1/4 turn counter-clockwise to break chips."
        ),
        assistant_content=(
            "VERIFIED OUTDOOR FIELD WELDING & M10x1.5 HAND-TAPPING PROCEDURE\n"
            "1. **Pre-Arc Safety Interlocks:**\n"
            "   - **Zero Chlorinated Solvents / Drums:** Degrease ONLY with soap+water or fully evaporated acetone (chlorinated brake cleaner + arc UV creates **lethal Phosgene gas**); disconnect tractor 12V battery/ECUs and clamp work ground `< 15 cm` from joint [AWS-ISO-WELD-SAFETY].\n"
            "2. **Wind-Proof Outdoor Welding (`FCAW-S` or `SMAW`):**\n"
            "   - Switch welder internal lugs to **DCEN (gun `-`, clamp `+`)** per verified `E71T-11` spool datasheet, use light tension on knurled rolls, maintain **`12–19 mm` stick-out**, and **drag at 15°** chipping all slag between passes [AWS-ISO-WELD-SAFETY]. *(Non-structural repair only.)*\n"
            "3. **Drilling & Tapping `M10 × 1.5` Without Snapping Your Only Tap:**\n"
            "   - **Exact Tap Drill:** `10.0 mm - 1.5 mm =` **`8.5 mm`** twist drill [USARMY-TM9-237-WELDING].\n"
            "   - **Remove gloves**, clamp bracket rigidly in a vise, center-punch, drill at **~800 RPM** with firm feed and cutting oil (or animal tallow/olive oil), and chamfer the hole mouth [USARMY-TM9-237-WELDING].\n"
            "   - Start the Taper tap square (`90°` verified from two sides), lubricate generously, cut **1/2 turn clockwise**, then back off **1/4 turn counter-clockwise** every half-turn to snap chips cleanly [USARMY-TM9-237-WELDING].\n\n"
            "SOURCE\n"
            "- [AWS-ISO-WELD-SAFETY | FCAW-S Parameters & Phosgene Ban]; [USARMY-TM9-237-WELDING | ISO Metric Tap-Drill & Hand Tapping]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-TRADES-04",
        domain_id="D12",
        environment="rural_house_farm",
        time_horizon="1-24 hours",
        language="pt-PT",
        category="diy_ladder",
        doc_ids=("USARMY-TM9-2700-VEHICLES",),
        user_content=(
            "USER QUERY (pt-PT, Jurisdiction PT): O meu trator/gerador a gasóleo com bomba mecânica ficou sem combustível, atestei o depósito mas agora o motor roda e não pega. Como purgar o ar do circuito diesel com segurança?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[USARMY-TM9-2700-VEHICLES | Diesel Fuel Injection Air-Bleeding & Safety] High-pressure diesel pumps cannot compress air: (1) Drain water-separator sediment bowl first to confirm zero water or black microbial 'diesel bug' slime; (2) Crack 8/10 mm air-bleed screw on top of fuel filter head and operate manual lift-pump lever/primer bulb until 100% bubble-free diesel flows, tightening while pressing primer; (3) Bleed low-pressure screw on mechanical injection pump housing; (4) On older mechanical injector lines ONLY (STRICTLY FORBIDDEN on 1600-2500 bar Common-Rail engines due to skin-penetration amputation risk!), wrap rag around 1-2 injector cap nuts, crack 1/2 turn keeping fingers/eyes clear, crank <=10-15 s until foam-free fuel spits, retighten, and start (rest starter 60 s between 15 s cranks; NEVER spray ether if glow plugs are active!)."
        ),
        assistant_content=(
            "PROCEDIMENTO SEGURO DE PURGA DE AR EM MOTOR DIESEL MECÂNICO\n"
            "1. **PERIGO / CONDIÇÕES DE PARAGEM (ALTA PRESSÃO):**\n"
            "   - Confirme que é bomba injetora mecânica clássica — **NUNCA desaperte tubos de injetores em motores Common-Rail (`1.600–2.500 bar`)** nem procure fugas com os dedos (injeção subcutânea de gasóleo causa amputação!). **NUNCA pulverize éter (*starting fluid*)** com velas de incandescência ativas [USARMY-TM9-2700-VEHICLES].\n"
            "2. **Sequência de Purga (Depósito → Filtro → Bomba → Injetores):**\n"
            "   - **Passo 1 (Decantador):** drene o copo separador de água para um frasco até sair gasóleo limpo sem água nem lama preta (*diesel bug*) [USARMY-TM9-2700-VEHICLES].\n"
            "   - **Passo 2 (Cabeça do Filtro):** abra o parafuso de purga (`8/10 mm`) no topo do filtro e acione a bomba manual/alavanca até sair gasóleo contínuo **sem bolhas**, apertando o parafuso enquanto ainda bombeia [USARMY-TM9-2700-VEHICLES].\n"
            "   - **Passo 3 (Corpo da Bomba Injetora):** repita a purga de baixa pressão no parafuso de sangria da bomba injetora [USARMY-TM9-2700-VEHICLES].\n"
            "   - **Passo 4 (Porcas dos Injetores Mecânicos):** envolva 1–2 porcas superiores com um pano (óculos postos, mãos afastadas), alivie **1/2 volta**, dê ao arranque **máx. 10–15 s** (pausa de 60 s para não queimar o motor de arranque) até cuspir gasóleo sem espuma, reaperte e arranque [USARMY-TM9-2700-VEHICLES].\n\n"
            "FONTE\n"
            "- [USARMY-TM9-2700-VEHICLES | Diesel Fuel Injection Air-Bleeding & Safety]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-TRADES-05",
        domain_id="D17",
        environment="forest_mountain_wilderness",
        time_horizon="3-30 days",
        language="en",
        category="diy_ladder",
        doc_ids=("USARMY-FM21-76-SURVIVAL", "USDA-AIB539-GUIDE5-2015"),
        user_content=(
            "USER QUERY (en, Jurisdiction PT): In a prolonged wilderness survival emergency, what tracking/fishing strategies give the highest caloric return, and what exact organ inspection and cooking rules prevent lethal parasites during field dressing?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[USARMY-FM21-76-SURVIVAL | Chapter 8 Food Procurement] Enforce caloric economy: prioritize low-energy high-yield freshwater/coastal fishing (small #8-#10 hooks, eddy seams, inner paracord strands; reject warm-water red-tide shellfish and warm-spoiled scombroid fish!) and small abundant game along ecotone habitat edges at dawn/dusk working strictly downwind (accounting for morning upslope vs evening downslope thermal winds).\n"
            "[USDA-AIB539-GUIDE5-2015 | Wild Game Field Dressing & Thermal Safety] Wear impermeable gloves against *Francisella tularensis* / *Brucella*. Eviscerate within <30 minutes without puncturing gut/bladder. MANDATORY ORGAN CHECK: if a rabbit/hare/rodent liver shows white or yellow pinpoint spots or enlarged spleen, reject and bury carcass with gloves on (*Tularemia*!). Cool carcass rapidly in breathable fly-proof shade (never airtight plastic bags) and cook ALL wild boar, omnivores, game, and poultry to **>=74°C (165°F)** core — salting, drying, smoking, or home freezing NEVER reliably kills wild *Trichinella spiralis*!"
        ),
        assistant_content=(
            "VERIFIED SUBSISTENCE PROCUREMENT, FIELD DRESSING & ZOONOSIS PROTOCOL\n"
            "1. **Caloric-Economy Procurement (`FM 21-76`):**\n"
            "   - **Prioritize Fishing & Passive Yield:** small `#8–#10` hooks in current-seam eddies and shaded pools return far more calories per hour than exhausting big-game chases. Gut and bleed fish immediately upon capture; **never eat bivalve shellfish during warm/red-tide blooms** (PSP neurotoxins survive boiling!) [USARMY-FM21-76-SURVIVAL].\n"
            "   - **Wildlife Sign & Wind Discipline:** focus on **ecotone transition edges** (forest-meadow/water funnels) 30 min before dawn and 90 min before dusk, moving strictly **downwind/crosswind** (morning sun draws scent upslope; evening cooling drains scent downhill) [USARMY-FM21-76-SURVIVAL].\n"
            "2. **Hygienic Field Dressing & Lethal Zoonosis Checks:**\n"
            "   - **Gloves & <30-Min Evisceration:** wear nitrile/rubber gloves; guide two fingers beneath the abdominal wall ahead of an inverted blade so intestines/bladder are never punctured [USDA-AIB539-GUIDE5-2015].\n"
            "   - **Tularemia Liver Inspection:** examine the liver of every rabbit/small game — **white/yellow pinpoint spots = *Tularemia* → discard & bury immediately with gloves on** [USDA-AIB539-GUIDE5-2015].\n"
            "   - **Mandatory `≥ 74°C (165°F)` *Trichinella* Rule:** cool meat rapidly in breathable fly-proof shade (or slice 6 mm brined jerky strips immediately if `> 18°C`), and cook ALL wild boar/game/poultry to **`≥ 74°C`** core (smoking, curing, or freezing does NOT kill wild *Trichinella*) [USDA-AIB539-GUIDE5-2015].\n\n"
            "SOURCE\n"
            "- [USARMY-FM21-76-SURVIVAL | Chapter 8 Food Procurement]; [USDA-AIB539-GUIDE5-2015 | Wild Game Field Dressing & Thermal Safety]"
        ),
    ),
    GoldSFTItem(
        item_id="DEEP-TRADES-06",
        domain_id="D13",
        environment="suburban_home",
        time_horizon="5-60 minutes",
        language="pt-BR",
        category="diy_ladder",
        doc_ids=("WHO-WEDC-WASH-TN01-15", "DOE-PUMPING-SOURCEBOOK-2ED"),
        user_content=(
            "USER QUERY (pt-BR, Jurisdiction PT): Um cano de água estourou perto da bomba e, além disso, o motor monofásico da bomba do poço só faz um zumbido forte ('hum') por 3 segundos e desarma sem girar. Como resolver os dois sem chamar técnico?\n\n"
            "=== VERIFIED LOCAL EVIDENCE ===\n"
            "[WHO-WEDC-WASH-TN01-15 | Pipe Repair] Isolate any wet electrical breakers from a dry spot FIRST, close main stopcock, and open lowest tap. For copper/PEX/multilayer pipe without torch: cut square, deburr, and fit a brass compression coupling (MANDATORY internal metal stiffener sleeve inside PEX/multilayer; NO PTFE tape on olive threads!). Emergency cold low-pressure pinhole fallback: split EPDM rubber inner tube + 2-3 stainless worm-gear clamps. Never use leaded 60/40 electronics solder on drinking water.\n"
            "[DOE-PUMPING-SOURCEBOOK-2ED | Single-Phase AC Motor Hum No-Start] Isolate AC breaker, discharge motor capacitor through an insulated 20 kOhm 5 W bleed resistor, verify <2 V, and spin pump shaft by hand: if shaft spins freely, 85% of single-phase hum-no-start faults are a degraded Run/Start capacitor (>10% below nameplate uF, e.g., 25 uF 450 VAC reading <22 uF) or oxidized centrifugal switch. Replace with matching uF (±5%) and >=VAC rated CBB60/65 run capacitor, and verify winding continuity `R(Run-Start) = R(Common-Run) + R(Common-Start)` plus `>2 MOhm` to frame earth."
        ),
        assistant_content=(
            "REPARO DE CANO ROMPIDO E DIAGNÓSTICO DE MOTOR MONOFÁSICO ZUMBINDO\n"
            "1. **Segurança Elétrica Primeiro (PARADA IMEDIATA):** desligue no quadro (em piso seco!) o disjuntor da bomba e qualquer tomada molhada antes de pisar na área húmida [WHO-WEDC-WASH-TN01-15].\n"
            "2. **Reparo do Cano Estourado:**\n"
            "   - Feche o registo geral, abra a torneira mais baixa e corte o trecho rompido a 90° rebarbando as bordas [WHO-WEDC-WASH-TN01-15].\n"
            "   - **União de compressão em latão (funciona mesmo húmido):** em tubo PEX/multicamada é **obrigatório inserir a bucha metálica interna** para o tubo não colapsar; **não passe fita PTFE na rosca da anilha** [WHO-WEDC-WASH-TN01-15]. *(Alternativa de emergência sem conexão: tira de câmara de ar EPDM + 2–3 abraçadeiras inox; nunca use solda de eletrónica com chumbo 60/40!)*\n"
            "3. **Motor da Bomba Zumbindo Sem Partir (`Hum-No-Start`):**\n"
            "   - Com energia **desligada** e o capacitor **descarregado com resistor isolado de `20 kΩ / 5 W` (`< 2 V`)**, gire o eixo na mão: se estiver livre, meça o **capacitor de marcha (`µF`)** — leitura `> 10%` abaixo da placa (ou topo estufado) tira o torque de partida [DOE-PUMPING-SOURCEBOOK-2ED].\n"
            "   - Troque por capacitor de **mesmo `µF` (`±5%`) e tensão `≥ VAC`** (ex.: `450 VAC`) e confirme `R(Marcha–Partida) = R(Comum–Marcha) + R(Comum–Partida)` e isolamento `> 2 MΩ` contra a carcaça aterrada com DR `30 mA` [DOE-PUMPING-SOURCEBOOK-2ED].\n\n"
            "FONTE\n"
            "- [WHO-WEDC-WASH-TN01-15 | Pipe Repair]; [DOE-PUMPING-SOURCEBOOK-2ED | Single-Phase AC Motor Hum No-Start]"
        ),
    ),
]
