"""AEGIS-M4 Worked Deterministic Calculator Training Scenarios (All 31 Tools x EN + PT = 62 Records).

Every record executes `ToolRegistry.execute(tool_id, inputs)` live at dataset build time so:
  1. Zero arithmetic drift or fake outputs can ever exist (Law 3 & Law 6).
  2. Prompts use the exact `=== DETERMINISTIC TOOL RESULT ===` + `=== VERIFIED LOCAL EVIDENCE ===`
     structure produced at runtime by `AegisOrchestrator.query()` (`edge_runtime/inference/orchestrator.py`).
  3. Each English and Portuguese (`pt-PT` / `pt-BR`) scenario uses distinct realistic physical numbers,
     diverse natural openings, concrete action synthesis, and domain-accurate `[doc_id]` citations.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from edge_runtime.calculators import build_default_tool_registry


@dataclass(frozen=True)
class WorkedCalcCase:
    tool_id: str
    doc_id: str
    doc_section: str
    en_question: str
    en_inputs: dict[str, Any]
    en_context_note: str
    pt_lang: str  # "pt-PT" | "pt-BR"
    pt_question: str
    pt_inputs: dict[str, Any]
    pt_context_note: str


WORKED_CALCULATOR_CASES: list[WorkedCalcCase] = [
    WorkedCalcCase(
        tool_id="pv_cold_voc_calculator",
        doc_id="IEC-60364-NEC690-PV",
        doc_section="Cold-Temperature Open-Circuit Voltage Sizing",
        en_question=(
            "I want to wire 9 monocrystalline panels in series (each Voc = 49.5 V at 25°C, beta = -0.29 %/°C) "
            "into a 500 V max MPPT charge controller at a mountain cabin that drops to -12°C. Is this string within safe cold Voc limits?"
        ),
        en_inputs={
            "modules_in_series": 9,
            "voc_stc": {"value": 49.5, "unit": "V"},
            "beta_voc_pct_per_c": {"value": -0.29, "unit": "%/degC"},
            "t_min": {"value": -12, "unit": "degC"},
            "inverter_vmax_dc": {"value": 500, "unit": "V"},
        },
        en_context_note=(
            "Even when nominal cold Voc stays under 500 V, verify the +5% irradiance/tolerance margin at dawn before closing the PV DC isolator."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Na Serra da Estrela (-8°C mínimos), posso ligar 4 painéis solares de 42,5 V Voc (beta -0,31 %/°C) "
            "em série num controlador MPPT cujo limite máximo absoluto é 180 V DC?"
        ),
        pt_inputs={
            "modules_in_series": 4,
            "voc_stc": {"value": 42.5, "unit": "V"},
            "beta_voc_pct_per_c": {"value": -0.31, "unit": "%/degC"},
            "t_min": {"value": -8, "unit": "degC"},
            "inverter_vmax_dc": {"value": 180, "unit": "V"},
        },
        pt_context_note=(
            "Reconfigure para 2S2P (duas strings de 2 painéis em paralelo com fusíveis gPV) se a margem de sobretensão com tolerância de +5% violar os 180 V."
        ),
    ),
    WorkedCalcCase(
        tool_id="cable_voltage_drop_calculator",
        doc_id="IEC-60364-NEC690-PV",
        doc_section="DC Conductor Sizing & Voltage Drop",
        en_question=(
            "My 24 V DC well-house feeder carries 28 A across a 16 m one-way copper cable of 10 mm². "
            "What is the round-trip voltage drop and percentage loss?"
        ),
        en_inputs={
            "system_voltage": {"value": 24, "unit": "V"},
            "current": {"value": 28, "unit": "A"},
            "one_way_length": {"value": 16, "unit": "m"},
            "cross_section": {"value": 10, "unit": "mm**2"},
            "material": "copper",
        },
        en_context_note=(
            "For critical 24 V DC feeders exceeding 3–5% drop, step up to 16 mm² or 25 mm² copper and protect the cable at the battery bus with a DC-rated fuse below conductor ampacity."
        ),
        pt_lang="pt-BR",
        pt_question=(
            "Vou alimentar um inversor em 48 V DC puxando 45 A por 12 metros (só ida) com cabo de cobre de 16 mm². "
            "A queda de tensão fica abaixo de 3%?"
        ),
        pt_inputs={
            "system_voltage": {"value": 48, "unit": "V"},
            "current": {"value": 45, "unit": "A"},
            "one_way_length": {"value": 12, "unit": "m"},
            "cross_section": {"value": 16, "unit": "mm**2"},
            "material": "copper",
        },
        pt_context_note=(
            "Confirme também a ampacidade térmica segundo o método de instalação (eletroduto vs. ar livre) e instale fusível DC junto ao polo positivo da bateria."
        ),
    ),
    WorkedCalcCase(
        tool_id="battery_runtime_calculator",
        doc_id="NREL-TP-7A40-73822-PVOM",
        doc_section="Off-Grid Storage Autonomy & Reserve Floor",
        en_question=(
            "Our 48 V / 100 Ah LiFePO4 bank is currently at 78% SOC. If our inverter idles at 22 W (90% efficiency) "
            "and drives a 180 W medical fridge plus LED lighting, how many usable hours remain above the safe reserve floor?"
        ),
        en_inputs={
            "nominal_voltage": {"value": 48, "unit": "V"},
            "capacity": {"value": 100, "unit": "A * hour"},
            "chemistry": "lifepo4",
            "current_soc_pct": 78,
            "load_power": {"value": 180, "unit": "W"},
            "inverter_idle_power": {"value": 22, "unit": "W"},
            "inverter_efficiency": 0.90,
        },
        en_context_note=(
            "Cycle the fridge thermostat or turn off the AC inverter entirely between cooling windows to eliminate the continuous 22 W idle drain overnight."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Tenho duas baterias de chumbo-ácido em 24 V / 200 Ah a 85% de estado de carga, alimentando 140 W contínuos "
            "num inversor com 20 W em vazio (rendimento 0,86). Qual a autonomia útil sem degradar as placas?"
        ),
        pt_inputs={
            "nominal_voltage": {"value": 24, "unit": "V"},
            "capacity": {"value": 200, "unit": "A * hour"},
            "chemistry": "lead_acid",
            "current_soc_pct": 85,
            "load_power": {"value": 140, "unit": "W"},
            "inverter_idle_power": {"value": 20, "unit": "W"},
            "inverter_efficiency": 0.86,
        },
        pt_context_note=(
            "Em chumbo-ácido o piso de reserva conservador (50% DoD) evita sulfatação irreversível; corte cargas não essenciais assim que a tensão sob carga baixa aproximar o corte."
        ),
    ),
    WorkedCalcCase(
        tool_id="solar_production_estimator",
        doc_id="NREL-TP-7A40-73822-PVOM",
        doc_section="Seasonal PV Yield & Cloud Derating",
        en_question=(
            "During December in northern Portugal, how much daily kWh can I realistically expect from a 2.4 kW solar array "
            "with a 0.72 system derate, especially on heavy overcast days?"
        ),
        en_inputs={
            "array_power": {"value": 2.4, "unit": "kW"},
            "region": "portugal_north",
            "season": "winter",
            "system_derate": 0.72,
        },
        en_context_note=(
            "Budget daily essential loads around the heavy-overcast yield rather than clear-sky averages so multi-day Atlantic storms do not collapse your battery reserve."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "No centro de Portugal no inverno, quanta energia diária realista gera um campo solar de 1,8 kW (fator global 0,74) "
            "para dimensionar o racionamento elétrico da casa?"
        ),
        pt_inputs={
            "array_power": {"value": 1.8, "unit": "kW"},
            "region": "portugal_central",
            "season": "winter",
            "system_derate": 0.74,
        },
        pt_context_note=(
            "Limpe sujidade, folhas ou sombras parciais nos módulos e agende bombagem de água apenas na janela solar das 11h às 15h."
        ),
    ),
    WorkedCalcCase(
        tool_id="water_supply_planner",
        doc_id="WHO-WEDC-WASH-TN01-15",
        doc_section="TN09 Minimum Emergency Water Quantities",
        en_question=(
            "Four people (including 1 lactating mother) are sheltering during hot weather with 130 liters of sealed drinking water. "
            "How many days of drinking-only vs full basic survival hydration/hygiene does that cover?"
        ),
        en_inputs={
            "stored_potable_water": {"value": 130, "unit": "liter"},
            "num_people": 4,
            "climate": "hot",
            "vulnerable_occupants": 1,
        },
        en_context_note=(
            "Never ration drinking intake below physiological thirst; restrict wash water instead and start rainwater/well treatment immediately."
        ),
        pt_lang="pt-BR",
        pt_question=(
            "Somos 5 pessoas (2 idosos vulneráveis) sob onda de calor extremo com 160 litros de água potável estocada. "
            "Qual nossa autonomia real de água?"
        ),
        pt_inputs={
            "stored_potable_water": {"value": 160, "unit": "liter"},
            "num_people": 5,
            "climate": "extreme_heat",
            "vulnerable_occupants": 2,
        },
        pt_context_note=(
            "Sob calor extremo mantenha hidratação plena hoje para evitar insuficiência renal e desidratação aguda nos idosos, priorizando nova captação segura nas próximas 24 horas."
        ),
    ),
    WorkedCalcCase(
        tool_id="water_treatment_safety_check",
        doc_id="WHO-TN-WASH-2013",
        doc_section="TN05 Emergency Chlorination & Free Residual",
        en_question=(
            "I settled and cloth-filtered 30 liters of clear cistern water (no fuel or chemical runoff suspected) and have plain "
            "unscented 5.0% sodium hypochlorite bleach, plus a DPD test strip kit. What exact bleach dose and residual target apply?"
        ),
        en_inputs={
            "water_volume": {"value": 30, "unit": "liter"},
            "bleach_concentration_pct": 5.0,
            "water_clarity": "clear",
            "chemical_or_fuel_suspected": False,
            "has_dpd_test_kit": True,
        },
        en_context_note=(
            "Stir thoroughly, wait 30 full minutes (60 minutes if water is cold <10°C), and verify 0.2–0.5 mg/L free chlorine residual via DPD before drinking."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Tenho 25 litros de água ligeiramente turva já filtrada em pano, sem suspeita química, lixívia tradicional pura a 4,0% NaOCl, "
            "mas NÃO tenho kit DPD para medir cloro residual. Qual a dose nominal e que precaução se aplica?"
        ),
        pt_inputs={
            "water_volume": {"value": 25, "unit": "liter"},
            "bleach_concentration_pct": 4.0,
            "water_clarity": "filtered_clear",
            "chemical_or_fuel_suspected": False,
            "has_dpd_test_kit": False,
        },
        pt_context_note=(
            "Sem teste DPD a potabilidade não fica laboratorialmente demonstrada pela dose nominal: se houver combustível disponível, dê preferência à fervura vigorosa por 1 minuto."
        ),
    ),
    WorkedCalcCase(
        tool_id="thermal_heat_loss_calculator",
        doc_id="FEMA-P2064-SHELTER-THERMAL",
        doc_section="Indoor Micro-Shelter Heat Loss & Safe Heating",
        en_question=(
            "Three of us moved into a 14 m² interior bedroom (2.4 m ceiling, standard EU insulation) while outdoor temperature is -1°C "
            "and we want to hold 17°C using passive insulation and battery-safe electric blankets. What is our net thermal loss in watts?"
        ),
        en_inputs={
            "room_floor_area": {"value": 14, "unit": "m**2"},
            "ceiling_height": {"value": 2.4, "unit": "m"},
            "indoor_target_temp": {"value": 17, "unit": "degC"},
            "outdoor_temp": {"value": -1, "unit": "degC"},
            "insulation_grade": "standard_eu_home",
            "occupants": 3,
            "proposed_heat_source": "electric_or_passive",
        },
        en_context_note=(
            "Pitching a small tent or blanket canopy over mattresses cuts convective volume further; never introduce unvented gas or charcoal inside the room."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Numa casa antiga de pedra mal isolada com -3°C lá fora, 4 pessoas fecharam-se num quarto de 16 m² (pé-direito 2,6 m) "
            "visando manter 16°C apenas com isolamento passivo. Quantos watts térmicos perdemos?"
        ),
        pt_inputs={
            "room_floor_area": {"value": 16, "unit": "m**2"},
            "ceiling_height": {"value": 2.6, "unit": "m"},
            "indoor_target_temp": {"value": 16, "unit": "degC"},
            "outdoor_temp": {"value": -3, "unit": "degC"},
            "insulation_grade": "uninsulated_masonry",
            "occupants": 4,
            "proposed_heat_source": "electric_or_passive",
        },
        pt_context_note=(
            "Forre janelas com cobertores espessos, isole colchões do pavimento frio com cartão/tapetes e mantenha mínima renovação de ar sem nunca usar braseiras."
        ),
    ),
    WorkedCalcCase(
        tool_id="food_ration_nutrition_planner",
        doc_id="USDA-POWER-OUTAGE-FOOD",
        doc_section="Emergency Calorie Budgeting & Cold-Chain Spoilage Rule",
        en_question=(
            "We have 68,000 kcal of dry pantry goods for 3 adults and 1 child under normal activity, and our unpowered refrigerator "
            "has sat at 9.5°C for 5 hours. How long will our dry rations last and what happens to the fridge contents?"
        ),
        en_inputs={
            "adults": 3,
            "children": 1,
            "stored_calories": {"value": 68000, "unit": "kcal"},
            "activity_or_climate": "normal",
            "fridge_temp": {"value": 9.5, "unit": "degC"},
            "hours_above_4c": 5,
        },
        en_context_note=(
            "Discard perishable meat, poultry, fish, soft dairy, and leftovers exposed >4°C for >2 hours immediately without tasting; rely on sealed dry/canned rations."
        ),
        pt_lang="pt-BR",
        pt_question=(
            "Temos 92.000 kcal em arroz, feijão, aveia e azeite para 4 adultos e 2 crianças trabalhando pesado no frio, "
            "com geladeira ainda a 3,2°C (0 horas acima de 4°C). Quantos dias duram as calorias?"
        ),
        pt_inputs={
            "adults": 4,
            "children": 2,
            "stored_calories": {"value": 92000, "unit": "kcal"},
            "activity_or_climate": "heavy_labor",
            "fridge_temp": {"value": 3.2, "unit": "degC"},
            "hours_above_4c": 0,
        },
        pt_context_note=(
            "Consuma primeiro os perecíveis refrigerados ainda seguros (`≤ 4 °C`) mantendo a porta fechada, reservando grãos secos e enlatados para as semanas seguintes."
        ),
    ),
    WorkedCalcCase(
        tool_id="food_preservation_validator",
        doc_id="USDA-AIB539-GUIDE4-2015",
        doc_section="Pressure Canning Low-Acid Vegetables & Altitude Table",
        en_question=(
            "I am canning green beans in pint jars using a dial-gauge pressure canner at 650 m elevation. "
            "What exact USDA pressure and processing time are required?"
        ),
        en_inputs={
            "recipe_key": "green_beans",
            "canner_type": "pressure_canner",
            "gauge_type": "dial",
            "jar_size": "pint",
            "altitude": {"value": 650, "unit": "m"},
        },
        en_context_note=(
            "Exhaust live steam from the open vent pipe for a full 10 minutes before placing the weight or closing the petcock, and start timing only once target PSI is reached."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Vou conservar cubos de carne de vaca em frascos *quart* (~1 L) numa panela de pressão *pressure canner* "
            "com contrapeso (*weighted gauge*) a 450 metros de altitude. Qual a pressão e o tempo validados pela USDA?"
        ),
        pt_inputs={
            "recipe_key": "beef_pork_strips",
            "canner_type": "pressure_canner",
            "gauge_type": "weighted",
            "jar_size": "quart",
            "altitude": {"value": 450, "unit": "m"},
        },
        pt_context_note=(
            "Acima de 305 m (1.000 ft) o contrapeso tem obrigatoriamente de operar no patamar superior (15 psi); purgue o vapor 10 minutos antes de pressurizar e deixe arrefecer naturalmente sem abrir a válvula."
        ),
    ),
    WorkedCalcCase(
        tool_id="agriculture_soil_crop_planner",
        doc_id="FAO-POTATO-CULTIVATION-IPM-2008",
        doc_section="Crop Calendar, Soil pH & Yield Estimation",
        en_question=(
            "I am preparing an 80 m² loamy plot in northern Portugal (`csb_north`, measured soil pH 5.6) to grow potatoes. "
            "What sowing months, seed-tuber needs, and pH guidance apply?"
        ),
        en_inputs={
            "crop_key": "potato",
            "plot_area": {"value": 80, "unit": "m**2"},
            "portugal_zone": "csb_north",
            "measured_soil_ph": 5.6,
            "soil_texture": "loam",
        },
        en_context_note=(
            "Potatoes tolerate slightly acidic pH 5.0–6.0 well (which also suppresses common scab); hill soil 15–20 cm around stems to shield tubers from greening and blight spores."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Tenho um canteiro franco-argiloso de 60 m² no Alentejo/Sul (`csa_south`) com pH medido de 6,4 para semear feijão (*dry_beans*). "
            "Que janela de sementeira e rendimento conservador devo esperar?"
        ),
        pt_inputs={
            "crop_key": "dry_beans",
            "plot_area": {"value": 60, "unit": "m**2"},
            "portugal_zone": "csa_south",
            "measured_soil_ph": 6.4,
            "soil_texture": "clay",
        },
        pt_context_note=(
            "O feijão fixa azoto atmosférico em rotação com batata ou milho; aplique *mulch* de palha seca para conservar humidade no verão alentejano e seque o grão a `≤ 12%` antes de guardar."
        ),
    ),
    WorkedCalcCase(
        tool_id="agronomy_crop_disease_and_ipm",
        doc_id="FAO-SOIL-SEED-PT",
        doc_section="3-Tier Potato Late Blight IPM & Differential Triage",
        en_question=(
            "My potato leaves show dark brown water-soaked blotches with white fuzz underneath after humid rain (ambient 19°C). "
            "I have no copper fungicide, only baking soda and plain olive soap to mix 12 liters of spray. What is the diagnosis and DIY fallback?"
        ),
        en_inputs={
            "mode": "disease_pest_triage",
            "crop_key": "potato",
            "observed_symptoms": "dark brown water-soaked blotches white fuzz underside",
            "spray_volume": {"value": 12, "unit": "liter"},
            "ambient_temp": {"value": 19, "unit": "degC"},
            "available_supplies": ["baking soda", "olive soap"],
        },
        en_context_note=(
            "Tier-2 baking soda + potassium/olive soap spray is protectant-only (~30–50% partial efficacy): prune and burn/deep-bury infected leaves first and never compost blighted haulms."
        ),
        pt_lang="pt-BR",
        pt_question=(
            "Minhas batateiras estão com manchas marrons úmidas e halo esbranquiçado embaixo das folhas a 21°C, e tenho cavalinha fresca "
            "(*horsetail*) e bicarbonato para preparar 15 litros de calda. Qual o manejo correto em 3 níveis?"
        ),
        pt_inputs={
            "mode": "disease_pest_triage",
            "crop_key": "potato",
            "observed_symptoms": "dark brown water-soaked blotches white fuzz underside",
            "spray_volume": {"value": 15, "unit": "liter"},
            "ambient_temp": {"value": 21, "unit": "degC"},
            "available_supplies": ["horsetail", "baking soda", "olive soap"],
        },
        pt_context_note=(
            "Se a infecção ultrapassar 25% da folhagem perto da maturação, corte toda a rama aérea 14 dias antes de arrancar os tubérculos para evitar contaminação na colheita."
        ),
    ),
    WorkedCalcCase(
        tool_id="fermentation_brine_and_saline_calculator",
        doc_id="WHO-TREATMENT-DIARRHOEA-ORS",
        doc_section="WHO Oral Rehydration Solution & Weight-Measured Lacto-Fermentation",
        en_question=(
            "A household member has acute watery diarrhea and no pharmacy ORS packets remain. "
            "What exact grams of sugar and non-iodized table salt are required for 2.0 liters of boiled-and-cooled drinking water?"
        ),
        en_inputs={
            "mode": "who_homemade_ors",
            "water_volume": {"value": 2.0, "unit": "liter"},
        },
        en_context_note=(
            "Measure carefully — the solution must never taste saltier than tears, because excess salt causes dangerous hypernatremia, especially in young children."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Quero conservar 3.000 g de couve fatiada por lacto-fermentação a seco sem eletricidade, usando 2,2% de sal marinho fino não-iodado. "
            "Quantos gramas exatos de sal devo pesar na balança?"
        ),
        pt_inputs={
            "mode": "lacto_fermentation",
            "total_mass": {"value": 3.0, "unit": "kg"},
            "salinity_pct": 2.2,
        },
        pt_context_note=(
            "Esmague a couve com o sal até libertar salmoura própria e mantenha todo o vegetal submerso abaixo do líquido com um peso limpo; descarte imediatamente se surgir bolor rosa, preto ou cheiro pútrido."
        ),
    ),
    WorkedCalcCase(
        tool_id="sodis_and_rainwater_calculator",
        doc_id="WHO-HWTS-SODIS-BIOSAND-2011",
        doc_section="SODIS UV Exposure & Roof Rainwater First-Flush",
        en_question=(
            "I filtered rainwater down to 8 NTU turbidity and filled clear 1.5 L PET bottles under >50% overcast sky. "
            "How many hours/days of solar exposure are required for valid SODIS disinfection?"
        ),
        en_inputs={
            "mode": "sodis",
            "bottle_material": "clear_pet",
            "bottle_volume": {"value": 1.5, "unit": "liter"},
            "turbidity_ntu": 8,
            "sky_condition": "mostly_cloudy",
        },
        en_context_note=(
            "Under 100% heavy rainstorm cloud cover SODIS is ineffective — collect rainwater and boil at a rolling boil for >=1 minute instead."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Choveu 18 mm sobre o meu telhado limpo de telha cerâmica com 55 m² (coeficiente 0,85). "
            "Quantos litros devo desviar no *first-flush* inicial e quanta água útil posso recolher?"
        ),
        pt_inputs={
            "mode": "rainwater_catchment",
            "roof_area": {"value": 55, "unit": "m**2"},
            "rainfall": {"value": 18, "unit": "mm"},
            "roof_material": "clay_tile",
        },
        pt_context_note=(
            "Nunca aproveite água de telhados de fibrocimento com amianto, chumbo ou betume fresco, e desinfete sempre a água recolhida antes de beber."
        ),
    ),
    WorkedCalcCase(
        tool_id="diy_soap_saponification_calculator",
        doc_id="UNECE-GHS-REV10-CHEM",
        doc_section="Cold-Process NaOH Saponification & Caustic PPE",
        en_question=(
            "I have 1,200 g of strained olive oil and solid NaOH crystals to make cold-process hygiene bar soap at 6% superfat. "
            "What exact grams of NaOH and cold water are required, and what caustic safety rules apply?"
        ),
        en_inputs={
            "oil_type": "olive_oil",
            "oil_mass": {"value": 1200, "unit": "g"},
            "alkali_type": "naoh_bar_soap",
            "superfat_pct": 6.0,
        },
        en_context_note=(
            "Wear splash goggles and chemical gloves, use ONLY stainless steel or HDPE/PP vessels (never aluminum — releases explosive H2 gas!), pour NaOH slowly INTO cold water (never water onto lye), and cure 4–6 weeks."
        ),
        pt_lang="pt-BR",
        pt_question=(
            "Tenho 800 g de banha suína limpa (*lard_tallow*) e soda cáustica em escamas (NaOH) para fazer sabão em barra com 5% de *superfat*. "
            "Quantos gramas exatos de NaOH e água fria devo pesar?"
        ),
        pt_inputs={
            "oil_type": "pork_lard",
            "oil_mass": {"value": 800, "unit": "g"},
            "alkali_type": "naoh_bar_soap",
            "superfat_pct": 5.0,
        },
        pt_context_note=(
            "Adicione sempre a soda lentamente SOBRE a água fria em pote inox ou polipropileno (jamais alumínio ou vidro fino), ao ar livre com óculos fechados, e aguarde 4 a 6 semanas de cura antes do uso na pele."
        ),
    ),
    WorkedCalcCase(
        tool_id="ev_bms_soh_diagnostic_evaluator",
        doc_id="SAE-J1979-OBD2-ISO6469",
        doc_section="ISO 6469 HV Isolation & Renault Zoe 12V OBD-II BMS Triage",
        en_question=(
            "On my Renault Zoe (392 V pack), CanZE via ELM327 reports 12.5 V on the 12 V battery, cell min 3,708 mV / max 3,729 mV, "
            "reported SOH 71%, HV isolation 4,200 kOhm, and home AC PE earth resistance 58 Ohm. Is the pack healthy or unsafe?"
        ),
        en_inputs={
            "vehicle_model": "renault_zoe",
            "pack_voltage": {"value": 392, "unit": "V"},
            "aux_12v_voltage": {"value": 12.5, "unit": "V"},
            "cell_min_mv": 3708,
            "cell_max_mv": 3729,
            "reported_soh_pct": 71.0,
            "isolation_resistance_kohm": 4200,
            "pe_earth_resistance_ohm": 58,
        },
        en_context_note=(
            "Keep all troubleshooting strictly in the 12 V OBD-II diagnostic layer; never open the 400 V orange-cabled traction enclosure without Class 0 1,000 V PPE."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "No meu Renault Zoe (388 V no pack), o leitor OBD-II mostra bateria auxiliar a 12,4 V, células entre 3.690 mV e 3.716 mV, "
            "SOH reportado de 73%, mas a resistência de isolamento caiu para 30 kOhm (terra AC = 48 Ohm). Posso conduzir ou recalibrar o BMS?"
        ),
        pt_inputs={
            "vehicle_model": "renault_zoe",
            "pack_voltage": {"value": 388, "unit": "V"},
            "aux_12v_voltage": {"value": 12.4, "unit": "V"},
            "cell_min_mv": 3690,
            "cell_max_mv": 3716,
            "reported_soh_pct": 73.0,
            "isolation_resistance_kohm": 30,
            "pe_earth_resistance_ohm": 48,
        },
        pt_context_note=(
            "30 kΩ a 388 V equivale a ~77 Ω/V (< 100 Ω/V limite crítico ISO 6469): PARAGEM IMEDIATA — não conduza, não ligue à tomada e não toque em componentes de alta tensão."
        ),
    ),
    WorkedCalcCase(
        tool_id="welding_parameter_lookup",
        doc_id="USARMY-TM9-237-WELDING",
        doc_section="Consumable Polarity, Shielding & Non-Structural Field Repair",
        en_question=(
            "I am repairing a non-structural 4 mm mild-steel garden gate bracket using genuine Lincoln Innershield NR-211-MP 0.9 mm "
            "self-shielded flux-core wire. What exact polarity and voltage/amperage settings apply?"
        ),
        en_inputs={
            "consumable_sku": "LINCOLN-NR211-MP-0.9MM",
            "structural_load_bearing": False,
            "base_thickness_mm": 4.0,
        },
        en_context_note=(
            "Verify DCEN (electrode negative / straight polarity) at the wire feeder terminals, grind off mill scale and galvanizing (toxic zinc fumes!), and never degrease with chlorinated brake cleaner."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Vou fazer uma reparação não estrutural numa cantoneira de aço macio de 5 mm com elétrodo revestido ESAB OK 48.00 (E7018) de 3,2 mm. "
            "Qual a polaridade e a gama de corrente especificadas pelo fabricante?"
        ),
        pt_inputs={
            "consumable_sku": "ESAB-OK-48.00-3.2MM",
            "structural_load_bearing": False,
            "base_thickness_mm": 5.0,
        },
        pt_context_note=(
            "Elétrodos básicos de baixo hidrogénio E7018 exigem conservação seca (estufa/embalagem selada) para evitar fissuração por hidrogénio; não execute soldaduras estruturais de carga sem procedimento qualificado."
        ),
    ),
    WorkedCalcCase(
        tool_id="fastener_torque_lookup",
        doc_id="USARMY-TC9-524-MACHINE-TOOLS",
        doc_section="ISO 898-1 Metric Fastener Preload & Tap-Drill Tables",
        en_question=(
            "What is the recommended assembly torque and coarse tap-drill diameter for a dry M12 Class 10.9 bolt securing an engine mount?"
        ),
        en_inputs={
            "metric_size": "M12",
            "property_class": "10.9",
            "threads_lubricated": False,
        },
        en_context_note=(
            "Confirm the '10.9' head stamping physically before torquing — applying Class 10.9 torque to an unmarked or Class 4.6 hardware-store bolt will strip or snap it."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Qual o binário de aperto correto e a broca de macho para um parafuso métrico M10 classe 8.8 com rosca lubrificada em óleo?"
        ),
        pt_inputs={
            "metric_size": "M10",
            "property_class": "8.8",
            "threads_lubricated": True,
        },
        pt_context_note=(
            "Roscas lubrificadas reduzem o atrito e exigem binário inferior ao valor a seco para atingir a mesma pré-carga sem escoar o aço; consulte sempre o manual OEM em parafusos elásticos (TTY) de cabeça de motor."
        ),
    ),
    WorkedCalcCase(
        tool_id="fuel_consumption_planner",
        doc_id="DOE-NLR-MICROGRID-GEN",
        doc_section="Backup Diesel Generator Fuel Runtime & CO/Backfeed Interlocks",
        en_question=(
            "Our 5.0 kW diesel generator runs outdoors at 50% load (via a proper manual transfer switch) with 55 liters of clean diesel stored. "
            "How many nominal and conservative runtime hours do we have?"
        ),
        en_inputs={
            "fuel_type": "diesel",
            "rated_power": {"value": 5.0, "unit": "kW"},
            "load_fraction": 0.5,
            "fuel_reserve": {"value": 55, "unit": "liter"},
            "indoor_or_garage_operation": False,
            "backfeed_wall_outlet": False,
        },
        en_context_note=(
            "Run the generator in batch battery-charging windows (2–3 hours/day at ~50–75% load) rather than idling 24/7, and check crankcase oil level before every start."
        ),
        pt_lang="pt-BR",
        pt_question=(
            "Tenho um gerador a gasolina de 3,5 kW operando a 60% de carga no quintal externo (a >6 m de janelas, sem backfeed) "
            "com 30 litros de gasolina estabilizada. Quantas horas seguras de operação consigo?"
        ),
        pt_inputs={
            "fuel_type": "gasoline",
            "rated_power": {"value": 3.5, "unit": "kW"},
            "load_fraction": 0.6,
            "fuel_reserve": {"value": 30, "unit": "liter"},
            "indoor_or_garage_operation": False,
            "backfeed_wall_outlet": False,
        },
        pt_context_note=(
            "Desligue o motor e aguarde esfriar totalmente antes de reabastecer gasolina para evitar incêndio por vapores no escapamento quente."
        ),
    ),
    WorkedCalcCase(
        tool_id="pump_head_power_calculator",
        doc_id="DOE-PUMPING-SOURCEBOOK-2ED",
        doc_section="Total Dynamic Head, NPSH Suction Limit & Electrical Input",
        en_question=(
            "I need to pump 35 L/min of well water up 22 m static vertical head (suction lift 3.5 m) through 60 m of 32 mm ID HDPE pipe. "
            "What total dynamic head and electrical wattage must my solar inverter supply?"
        ),
        en_inputs={
            "flow_rate": {"value": 35, "unit": "liter / minute"},
            "static_head": {"value": 22, "unit": "m"},
            "suction_lift_m": 3.5,
            "pipe_length": {"value": 60, "unit": "m"},
            "pipe_inner_diameter": {"value": 32, "unit": "mm"},
            "pipe_material": "hdpe_pvc",
        },
        en_context_note=(
            "Single-phase capacitor-start motors draw 3–5x running watts during startup inrush; verify your inverter surge rating and keep surface suction lift well below the ~7 m cavitation ceiling."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Quero elevar 25 L/min desde uma cisterna enterrada (aspiração 2,0 m, desnível estático total 18 m) ao longo de 45 m de tubo PEAD de 25 mm internos. "
            "Qual a perda de carga, altura manométrica total e potência elétrica exigida?"
        ),
        pt_inputs={
            "flow_rate": {"value": 25, "unit": "liter / minute"},
            "static_head": {"value": 18, "unit": "m"},
            "suction_lift_m": 2.0,
            "pipe_length": {"value": 45, "unit": "m"},
            "pipe_inner_diameter": {"value": 25, "unit": "mm"},
            "pipe_material": "hdpe_pvc",
        },
        pt_context_note=(
            "Instale válvula de pé com crivo na aspiração para manter a escorva da bomba centrífuga e isole pressão hidropneumática antes de qualquer manutenção."
        ),
    ),
    WorkedCalcCase(
        tool_id="refrigerant_pt_reference",
        doc_id="ASHRAE34-EU-FGAS-2024",
        doc_section="Saturation Pressure-Temperature & ASHRAE 34 Flammability",
        en_question=(
            "A modern chest freezer nameplate specifies R600a isobutane. At 24°C ambient equalized standstill, what saturation gauge pressure "
            "should appear, and what flammability precautions apply?"
        ),
        en_inputs={
            "refrigerant": "R600A",
            "temperature": {"value": 24, "unit": "degC"},
        },
        en_context_note=(
            "R600a is Class A3 (highly flammable hydrocarbon): never braze on an unpurged circuit, eliminate ignition sources, and never retrofit A3 hydrocarbons into an A1 (R134a) appliance."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Uma arca frigorífica comercial indica R134a na chapa característica. Qual a pressão manométrica de saturação a 20°C "
            "e que regras legais F-Gas e de compatibilidade se aplicam?"
        ),
        pt_inputs={
            "refrigerant": "R134A",
            "temperature": {"value": 20, "unit": "degC"},
        },
        pt_context_note=(
            "O R134a (classe A1, óleo POE) está sujeito ao Regulamento UE F-Gas (proibido libertar para a atmosfera) e nunca pode ser substituído de forma improvisada por propano R290."
        ),
    ),
    WorkedCalcCase(
        tool_id="navigation_geodesy_calculator",
        doc_id="USARMY-FM3-25-26-LANDNAV",
        doc_section="WGS84 Geodesic Distance, True Bearing & Naismith Travel Time",
        en_question=(
            "Using offline WGS84 coordinates, my current position is (40.3210, -7.6120) and our municipal high-ground assembly point "
            "is (40.3585, -7.5640) with 280 m of climb at 3.2 km/h trail speed. What are the true bearing, distance, and walking time?"
        ),
        en_inputs={
            "lat1": 40.3210,
            "lon1": -7.6120,
            "lat2": 40.3585,
            "lon2": -7.5640,
            "datum_origin": "WGS84",
            "datum_destination": "WGS84",
            "elevation_gain_m": 280,
            "terrain_walking_speed_kmh": 3.2,
        },
        en_context_note=(
            "Adjust true azimuth by local magnetic declination on your baseplate compass before walking, and treat offline roads/bridges as unverified after floods or wildfires."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Preciso caminhar a pé em ETRS89 desde (39.7440, -8.8070) até ao posto de socorro em (39.7720, -8.7680) "
            "com 140 m de subida acumulada a 3,5 km/h. Qual a distância, o azimute verdadeiro e o tempo estimado com Naismith?"
        ),
        pt_inputs={
            "lat1": 39.7440,
            "lon1": -8.8070,
            "lat2": 39.7720,
            "lon2": -8.7680,
            "datum_origin": "ETRS89",
            "datum_destination": "ETRS89",
            "elevation_gain_m": 140,
            "terrain_walking_speed_kmh": 3.5,
        },
        pt_context_note=(
            "Confirme que ambas as coordenadas estão no mesmo datum (WGS84/ETRS89 — nunca misture Datum 73 ou ED50) e leve reserva extra de água para o esforço de subida."
        ),
    ),
    WorkedCalcCase(
        tool_id="antenna_dimension_calculator",
        doc_id="ANACOM-PT-RADIO-2024",
        doc_section="QNAF Portugal Frequency Compliance & Half-Wave Dipole",
        en_question=(
            "I hold no amateur radio license in Portugal. If I check 446.05625 MHz (PMR446) for antenna reference dimensions, "
            "what are the theoretical dipole/quarter-wave lengths and ANACOM legal limits?"
        ),
        en_inputs={
            "frequency": {"value": 446.05625, "unit": "MHz"},
            "has_amateur_license": False,
        },
        en_context_note=(
            "In Portugal/EU, license-exempt PMR446 handsets must keep integral fixed antennas at <=0.5 W ERP, and PMR446 is NOT monitored by 112 emergency services."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Sou radioamador licenciado pela ANACOM e quero construir um dipolo de meia onda em fio para a frequência VHF 145,500 MHz. "
            "Qual o comprimento total do dipolo e de cada braço de quarto de onda?"
        ),
        pt_inputs={
            "frequency": {"value": 145.500, "unit": "MHz"},
            "has_amateur_license": True,
        },
        pt_context_note=(
            "Corte cada braço com +2 a 3 cm de margem para dobrar nos isoladores e ajuste o ROE (SWR `< 1.5:1`) antes de transmitir com potência nominal."
        ),
    ),
    WorkedCalcCase(
        tool_id="lora_mesh_link_calculator",
        doc_id="ANACOM-PT-RADIO-2024",
        doc_section="EU_868 LoRa / Meshtastic Link Budget & Fresnel Clearance",
        en_question=(
            "Two rural Portuguese farmsteads 7.2 km apart across light trees want an offline Meshtastic link on EU_868 (`LONG_FAST`, 27 dBm ERP) "
            "with mast heights of 10 m and 5 m. Are we within radio horizon and what Fresnel clearance is needed?"
        ),
        en_inputs={
            "region": "EU_868",
            "modem_preset": "LONG_FAST",
            "terrain": "light_rural_trees",
            "distance": {"value": 7.2, "unit": "km"},
            "tx_height": {"value": 10.0, "unit": "m"},
            "rx_height": {"value": 5.0, "unit": "m"},
            "tx_power_dbm": 27.0,
        },
        en_context_note=(
            "Keep at least 60% of the first Fresnel zone clear of ridge tops and wet tree canopies, and mount the node directly at the masthead to avoid coax loss."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Queremos ligar duas aldeias a 11,0 km em linha de vista aberta com nós LoRa Meshtastic em `EU_868` (`LONG_SLOW`, 27 dBm) "
            "e antenas a 14 m e 6 m acima do solo. A ligação fecha com margem?"
        ),
        pt_inputs={
            "region": "EU_868",
            "modem_preset": "LONG_SLOW",
            "terrain": "clear_los",
            "distance": {"value": 11.0, "unit": "km"},
            "tx_height": {"value": 14.0, "unit": "m"},
            "rx_height": {"value": 6.0, "unit": "m"},
            "tx_power_dbm": 27.0,
        },
        pt_context_note=(
            "Nunca configure módulos `US_915` em Portugal (ilegal e interfere com bandas móveis GSM/LTE); use exclusivamente `EU_868` (869,4–869,65 MHz)."
        ),
    ),
    WorkedCalcCase(
        tool_id="environmental_exposure_calculator",
        doc_id="NOAA-NWS-HEAT-SAFETY",
        doc_section="Heat Index & Wind-Chill Physiological Hazard Thresholds",
        en_question=(
            "Outdoor temperature reached 37°C with 58% relative humidity and 12 km/h wind during afternoon debris clearing. "
            "What is the apparent heat index and heatstroke risk level?"
        ),
        en_inputs={
            "air_temp": {"value": 37, "unit": "degC"},
            "relative_humidity_pct": 58,
            "wind_speed": {"value": 12, "unit": "km / hour"},
        },
        en_context_note=(
            "Halt heavy outdoor exertion during peak solar hours; move anyone showing confusion, hot skin, or ataxia into shade for immediate cold-water immersion/dousing and call 112."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Durante uma tempestade noturna na serra estão -4°C com vento de 42 km/h e 75% de humidade. "
            "Qual o valor de *wind chill* (sensação térmica) e o risco de hipotermia?"
        ),
        pt_inputs={
            "air_temp": {"value": -4, "unit": "degC"},
            "relative_humidity_pct": 75,
            "wind_speed": {"value": 42, "unit": "km / hour"},
        },
        pt_context_note=(
            "Corte imediatamente a exposição ao vento com abrigo impermeável/corta-vento e substitua roupa húmida por camadas secas antes que surja confusão ou perda de destreza fina."
        ),
    ),
    WorkedCalcCase(
        tool_id="material_mix_and_compatibility_checker",
        doc_id="UNECE-GHS-REV10-CHEM",
        doc_section="GHS Chemical Incompatibility Matrix & Non-Structural Mortar",
        en_question=(
            "Someone suggested mixing sodium hypochlorite bleach with household vinegar to disinfect moldy flood walls faster. "
            "What does the deterministic chemical compatibility checker report?"
        ),
        en_inputs={
            "mode": "chemical_compatibility",
            "chemical_a": "sodium_hypochlorite",
            "chemical_b": "acid_vinegar",
        },
        en_context_note=(
            "Never combine bleach with any acid (vinegar, descaler, toilet cleaner) or ammonia; clean first with plain detergent and water, rinse, then apply diluted bleach alone with open ventilation."
        ),
        pt_lang="pt-BR",
        pt_question=(
            "Preciso preparar 0,20 m³ de argamassa de cal hidráulica NHL 3.5 (traço 1:3 não estrutural) para rebocar parede antiga. "
            "Quantos quilos/sacos de ligante, areia e água são necessários?"
        ),
        pt_inputs={
            "mode": "masonry_mix",
            "mix_type": "lime_mortar_nhl35_1_3",
            "wet_volume": {"value": 0.20, "unit": "m**3"},
            "is_load_bearing_structural": False,
        },
        pt_context_note=(
            "Umedeça previamente a alvenaria seca, use óculos e luvas contra alcalinidade (pH ~12,5) e proteja o reboco fresco contra sol forte e vento por pelo menos 7 dias."
        ),
    ),
    WorkedCalcCase(
        tool_id="rigging_load_calculator",
        doc_id="USARMY-FM5-125-RIGGING",
        doc_section="Sling Angle Tension Factor, Sheave Friction & Anchor WLL",
        en_question=(
            "We need to hoist a 240 kg submersible well pump assembly slowly (dynamic factor 1.25) using a 2-leg sling at 60° from horizontal "
            "(each leg WLL = 1,000 kg) and a 2:1 pulley hung from a gantry beam rated to 1,200 kg anchor WLL. Are sling and anchor tensions within WLL?"
        ),
        en_inputs={
            "load_mass": {"value": 240, "unit": "kg"},
            "num_sling_legs": 2,
            "sling_angle_deg": 60,
            "hardware_wll": {"value": 1000, "unit": "kg"},
            "anchor_wll": {"value": 1200, "unit": "kg"},
            "theoretical_pulley_ma": 2,
            "dynamic_factor": 1.25,
        },
        en_context_note=(
            "Keep all personnel completely out from under the suspended load, pad sharp edges, and remember knots cut synthetic rope strength by 30–50%."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Quero elevar um motor de 420 kg (fator dinâmico 1,35) com linga de 2 ramais muito aberta a 35° da horizontal "
            "(WLL por ramal = 450 kg) e moitão 3:1 preso a uma trave com WLL de 900 kg. A operação respeita os limites WLL?"
        ),
        pt_inputs={
            "load_mass": {"value": 420, "unit": "kg"},
            "num_sling_legs": 2,
            "sling_angle_deg": 35,
            "hardware_wll": {"value": 450, "unit": "kg"},
            "anchor_wll": {"value": 900, "unit": "kg"},
            "theoretical_pulley_ma": 3,
            "dynamic_factor": 1.35,
        },
        pt_context_note=(
            "A 35° a tensão por ramal quase duplica (`1 / sin 35° ≈ 1,74`) e a ancoragem suporta a carga efetiva MAIS a força de tração do cabo — pare imediatamente e aumente o ângulo `≥ 60°` com equipamento certificado."
        ),
    ),
    WorkedCalcCase(
        tool_id="work_rest_fatigue_planner",
        doc_id="WHO-PFA-FIELD-GUIDE-2011",
        doc_section="Responder Fatigue, Sleep Debt & High-Risk Task Restriction",
        en_question=(
            "I have been awake 21 hours straight (only 3.5 hours sleep in the past 24 hours) in 29°C weather and need to perform "
            "a RED-classified electrical panel repair. What does the fatigue safety planner mandate?"
        ),
        en_inputs={
            "hours_awake": 21,
            "sleep_last_24h_hours": 3.5,
            "ambient_temp_c": 29,
            "planned_task_risk": "RED",
        },
        en_context_note=(
            "Cognitive impairment after >19–21 hours awake rivals blood-alcohol intoxication: lock out the circuit, take mandatory recovery sleep first, and require a rested second checker."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "A nossa equipa dormiu 6,5 horas nas últimas 24 h, está acordada há 10 horas com 31°C de temperatura ambiente "
            "e realiza tarefas moderadas (AMBER) de limpeza e abastecimento de água. Que ciclo trabalho-descanso devemos cumprir?"
        ),
        pt_inputs={
            "hours_awake": 10,
            "sleep_last_24h_hours": 6.5,
            "ambient_temp_c": 31,
            "planned_task_risk": "AMBER",
        },
        pt_context_note=(
            "Imponha pausas regulares à sombra com hidratação antes de surgir tontura ou irritabilidade, rodando operadores antes das 16 horas de vigília."
        ),
    ),
    WorkedCalcCase(
        tool_id="construction_mortar_concrete_calculator",
        doc_id="USARMY-FM5-428-CONCRETE-MASONRY",
        doc_section="Concrete Pad C20/25 & Breathable NHL 3.5 Lime Masonry Proportioning",
        en_question=(
            "I am pouring a ground-supported 2.0 m x 1.5 m x 0.12 m (0.36 m³) C20/25 concrete generator pad outdoors (not an overhead slab). "
            "How many kg of Portland cement, sand, gravel, and maximum mixing water (w/c <= 0.55) are required?"
        ),
        en_inputs={
            "mix_type": "concrete_pad_c20_25",
            "wet_volume": {"value": 0.36, "unit": "m**3"},
            "is_suspended_overhead_structural_slab": False,
        },
        en_context_note=(
            "Never add extra water just to make concrete flow easier (excess w/c >0.55 halves compressive strength and causes shrinkage cracking), consolidate thoroughly, and moist-cure for >=7 days."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Vou refazer juntas e reboco de uma parede tradicional portuguesa de granito/xisto (não laje suspensa) precisando de 0,25 m³ "
            "de argamassa de cal hidráulica natural NHL 3.5. Quais as quantidades exatas de cal, areia lavada e água?"
        ),
        pt_inputs={
            "mix_type": "historic_stone_lime_nhl35",
            "wet_volume": {"value": 0.25, "unit": "m**3"},
            "is_suspended_overhead_structural_slab": False,
        },
        pt_context_note=(
            "Nunca aplique cimento Portland rígido sobre paredes antigas de pedra com argamassa de cal ou taipa (prende humidade capilar e esfarela a pedra); mantenha cura húmida suave durante >=7 dias."
        ),
    ),
    WorkedCalcCase(
        tool_id="house_protection_hardening_planner",
        doc_id="FEMA-P737-WILDFIRE-DEFENSIBLE-SPACE",
        doc_section="Flood Sandbag Pyramid Dike (W=3H) & DL 82/2021 Wildfire Envelope Audit",
        en_question=(
            "Flash floodwater up to 0.45 m deep threatens a 5.0 m wide courtyard doorway. How wide must the pyramid sandbag dike base be, "
            "and how many 60%-filled tamped sandbags and cubic meters of sand are needed?"
        ),
        en_inputs={
            "mode": "flood_sandbag_dike",
            "barrier_length": {"value": 5.0, "unit": "m"},
            "water_height": {"value": 0.45, "unit": "m"},
            "booby_trap_or_electrified_hazard": False,
        },
        en_context_note=(
            "Lay heavy polyethylene sheeting on the water-facing side anchored under the bottom course, stagger joints like brickwork, fold bag mouths under against flow direction, and never enter energized floodwater."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Vivo numa moradia rural junto a pinhal e eucaliptal em Portugal: tenho 20 m limpos à volta da casa (DL 82/2021 pede 50 m), "
            "caleiras ainda com caruma seca e respiradouros do sótão sem rede de 3 mm. Que prioridades críticas aponta a auditoria contra incêndio rural?"
        ),
        pt_inputs={
            "mode": "wildfire_defensible_audit",
            "fuel_break_radius": {"value": 20.0, "unit": "m"},
            "near_forest_or_rural_pt": True,
            "gutters_cleared_noncombustible": False,
            "attic_vents_3mm_metal_mesh": False,
            "booby_trap_or_electrified_hazard": False,
        },
        pt_context_note=(
            "90% das ignições de habitações em fogos rurais resultam de projeção de fagulhas (brasas): limpe imediatamente caleiras/telhado, instale rede metálica incombustível de 3 mm nos respiradouros, alargue a faixa de gestão de combustível para `≥ 50 m` (DL 82/2021) e evacue preventivamente por rota limpa antes que o fumo corte a visibilidade, sem aguardar alertas externos."
        ),
    ),
    WorkedCalcCase(
        tool_id="machining_tap_drill_and_speed_calculator",
        doc_id="USARMY-TC9-524-MACHINE-TOOLS",
        doc_section="Metric Tap-Drill Formula (D - P), HSS Cutting Speeds & Drill-Press Safety",
        en_question=(
            "I need to drill and tap an M10 x 1.5 internal thread in a 304 stainless steel pump flange using an HSS twist drill. "
            "What exact tap-drill size, clearance hole size, and spindle RPM prevent work-hardening?"
        ),
        en_inputs={
            "material": "stainless_304_316",
            "diameter": {"value": 10.0, "unit": "mm"},
            "thread_pitch_mm": 1.5,
        },
        en_context_note=(
            "Clamp the flange rigidly in a drill-press vise, wear eye protection WITHOUT gloves near the rotating chuck, and maintain firm continuous feed with sulfurized/lard cutting oil so the bit cuts beneath the austenitic work-hardening zone."
        ),
        pt_lang="pt-PT",
        pt_question=(
            "Preciso furar e abrir rosca métrica M12 x 1,75 numa cantoneira de aço macio (*mild_steel*) com broca HSS. "
            "Qual o diâmetro exato da broca para macho, o furo passante e a rotação RPM recomendada?"
        ),
        pt_inputs={
            "material": "mild_steel",
            "diameter": {"value": 12.0, "unit": "mm"},
            "thread_pitch_mm": 1.75,
        },
        pt_context_note=(
            "Prenda sempre a peça no torno da coluna (nunca segure à mão nem use luvas junto ao mandril rotativo), lubrifique o macho com óleo de corte e recue 1/2 volta a cada volta completa para partir a apara."
        ),
    ),
    WorkedCalcCase(
        tool_id="two_stroke_fuel_and_engine_diag_calculator",
        doc_id="USARMY-TM9-2700-VEHICLES",
        doc_section="Two-Stroke JASO-FD Fuel Ratio & Wet/Dry Compression Differential",
        en_question=(
            "I am mixing 4.0 liters of fresh 8-day-old petrol for a 1:50 chainsaw, and my compression gauge reads 82 psi dry "
            "jumping to 109 psi wet after adding a teaspoon of oil. How many mL of 2-stroke oil do I mix, and what does the compression jump mean?"
        ),
        en_inputs={
            "fuel_volume": {"value": 4.0, "unit": "L"},
            "fuel_to_oil_ratio": 50,
            "fuel_age_days": 8,
            "dry_compression_psi": 82,
            "wet_compression_psi": 109,
        },
        en_context_note=(
            "Use air-cooled JASO-FD / ISO-L-EGD 2-stroke oil (never outboard TC-W3 or 4-stroke crankcase oil), and remove the muffler to inspect the exhaust side of the piston for scoring before rebuilding rings."
        ),
        pt_lang="pt-BR",
        pt_question=(
            "Vou preparar 6,0 litros de gasolina nova (5 dias) para uma roçadeira 2 tempos que exige proporção 1:40, "
            "com compressão medida a seco em 118 psi. Quantos mL exatos de óleo 2T JASO-FD devo medir na seringa e como está a compressão?"
        ),
        pt_inputs={
            "fuel_volume": {"value": 6.0, "unit": "L"},
            "fuel_to_oil_ratio": 40,
            "fuel_age_days": 5,
            "dry_compression_psi": 118,
        },
        pt_context_note=(
            "Meça o óleo com seringa graduada limpa, agite o galão fechado por 30 segundos para homogeneizar antes de abastecer e drene o carburador se a máquina for ficar parada por mais de 30 dias."
        ),
    ),
]


def _format_kv_summary(outputs: dict[str, Any], max_items: int = 6) -> str:
    parts: list[str] = []
    for k, v in list(outputs.items())[:max_items]:
        label = k.replace("_", " ")
        if isinstance(v, list):
            val_s = "; ".join(str(x) for x in v[:2])
        elif isinstance(v, dict):
            val_s = ", ".join(f"{sk}={sv}" for sk, sv in list(v.items())[:3])
        else:
            val_s = str(v)
        parts.append(f"- **{label}:** `{val_s}`")
    return "\n".join(parts)


def build_worked_calculator_sft_records(
    valid_doc_ids: set[str],
    environments: list[str],
    horizons: list[str],
    make_sft_record_fn: Any,
) -> list[dict[str, Any]]:
    """Execute all 31 calculators on realistic EN + PT scenarios and emit 62 runtime-exact SFT records."""
    registry = build_default_tool_registry()
    cases_by_id = {c.tool_id: c for c in WORKED_CALCULATOR_CASES}
    missing = [m.tool_id for m in registry.list_metadata() if m.tool_id not in cases_by_id]
    if missing:
        raise ValueError(f"Missing worked calculator training cases for tools: {missing}")

    records: list[dict[str, Any]] = []
    for idx, meta in enumerate(registry.list_metadata()):
        case = cases_by_id[meta.tool_id]
        if case.doc_id not in valid_doc_ids:
            raise ValueError(f"Worked calculator case {case.tool_id} cites unknown doc_id '{case.doc_id}'")

        eq_str = "; ".join(meta.source_equations[:2])
        verif_en = "; ".join(meta.required_verification_measurements[:2])
        contra_en = "; ".join(meta.contraindications[:2])

        # 1. English worked scenario with live ToolRegistry execution
        res_en = registry.execute(meta.tool_id, case.en_inputs)
        if res_en.status.value == "REJECTED":
            raise ValueError(f"EN worked calculator inputs unexpectedly REJECTED for {meta.tool_id}: {res_en.warnings}")

        cites_en = sorted({case.doc_id} | {c.doc_id for c in res_en.citations if c.doc_id in valid_doc_ids})
        cite_inline_en = "; ".join(f"[{d}]" for d in cites_en)

        en_user = (
            f"USER QUERY (en, Jurisdiction PT): {case.en_question}\n\n"
            f"=== MANDATORY SAFETY WARNINGS & LIMITATIONS (NON-TRUNCATABLE) ===\n"
            f"- [SAFETY] ({case.doc_id}) {contra_en}\n\n"
            f"=== DETERMINISTIC TOOL RESULT ({meta.tool_id} v{meta.version}) ===\n"
            f"Status: {res_en.status.value} | Safety: {res_en.safety_classification.value}\n"
            f"Outputs: {res_en.outputs}\n"
            f"Warnings: {res_en.warnings}\n\n"
            f"=== VERIFIED LOCAL EVIDENCE ===\n"
            f"[SOURCE: {case.doc_id} | {case.doc_section}]\n"
            f"Validated Tool Equations: {eq_str}\n"
            f"Mandatory Field Verification: {verif_en}"
        )
        en_warn_bullets = "\n".join(f"- {w}" for w in res_en.warnings[:3]) if res_en.warnings else f"- Observe operating bounds: {contra_en}"
        en_asst = (
            f"[SAFETY: {res_en.safety_classification.value} | DETERMINISTIC RESULT `{meta.tool_id}` v{meta.version}]\n\n"
            f"COMPUTED DETERMINISTIC OUTPUTS\n"
            f"{_format_kv_summary(res_en.outputs)}\n\n"
            f"SAFETY INTERLOCKS & OPERATIONAL GUIDANCE\n"
            f"{en_warn_bullets}\n"
            f"- {case.en_context_note} {cite_inline_en}.\n\n"
            f"REQUIRED PHYSICAL VERIFICATION (LAW 3 & LAW 10)\n"
            + "\n".join(f"- {v}" for v in meta.required_verification_measurements[:2])
            + f"\n\nSOURCE\n- [{case.doc_id} | {case.doc_section}]; Deterministic Tool `{meta.tool_id}` (v{meta.version})"
        )
        records.append(
            make_sft_record_fn(
                turns=[(en_user, en_asst)],
                domain_id=meta.domain_id,
                language="en",
                environment=environments[idx % len(environments)],
                time_horizon=horizons[(idx % 5) + 1],
                category="calculator_worked_execution",
                source_kind="worked_tool_execution",
                doc_ids=cites_en,
            )
        )

        # 2. Portuguese (pt-PT / pt-BR) worked scenario with distinct live ToolRegistry execution
        res_pt = registry.execute(meta.tool_id, case.pt_inputs)
        if res_pt.status.value == "REJECTED" and res_pt.safety_classification.value != "BLACK":
            raise ValueError(f"PT worked calculator inputs unexpectedly REJECTED for {meta.tool_id}: {res_pt.warnings}")

        cites_pt = sorted({case.doc_id} | {c.doc_id for c in res_pt.citations if c.doc_id in valid_doc_ids})
        cite_inline_pt = "; ".join(f"[{d}]" for d in cites_pt)

        pt_user = (
            f"USER QUERY ({case.pt_lang}, Jurisdiction PT): {case.pt_question}\n\n"
            f"=== MANDATORY SAFETY WARNINGS & LIMITATIONS (NON-TRUNCATABLE) ===\n"
            f"- [SAFETY] ({case.doc_id}) {contra_en}\n\n"
            f"=== DETERMINISTIC TOOL RESULT ({meta.tool_id} v{meta.version}) ===\n"
            f"Status: {res_pt.status.value} | Safety: {res_pt.safety_classification.value}\n"
            f"Outputs: {res_pt.outputs}\n"
            f"Warnings: {res_pt.warnings}\n\n"
            f"=== VERIFIED LOCAL EVIDENCE ===\n"
            f"[SOURCE: {case.doc_id} | {case.doc_section}]\n"
            f"Validated Tool Equations: {eq_str}\n"
            f"Mandatory Field Verification: {verif_en}"
        )

        pt_status_line = (
            "ATENÇÃO — LIMITE OPERACIONAL OU DE SEGURANÇA EXCEDIDO (`WARNING_OUT_OF_LIMITS`): não prossiga sem corrigir a condição abaixo"
            if res_pt.status.value != "OK"
            else "Cálculo determinístico concluído dentro dos parâmetros nominais da ferramenta, sujeito a validação física no local"
        )
        pt_outputs_block = (
            _format_kv_summary(res_pt.outputs)
            if res_pt.outputs
            else f"- **Interdição determinística (`{meta.tool_id}`):** {res_pt.warnings[0] if res_pt.warnings else 'operação bloqueada pelos limites críticos de segurança.'}"
        )
        pt_asst = (
            f"[SEGURANÇA: {res_pt.safety_classification.value} | RESULTADO DETERMINÍSTICO `{meta.tool_id}` v{meta.version}]\n\n"
            f"VALORES CALCULADOS PELA FERRAMENTA VALIDADA\n"
            f"{pt_outputs_block}\n"
            f"- **Estado (`{res_pt.status.value}`):** {pt_status_line} {cite_inline_pt}.\n\n"
            f"APLICAÇÃO PRÁTICA E SALVAGUARDAS NO TERRENO\n"
            f"- {case.pt_context_note} {cite_inline_pt}.\n"
            f"- Nunca substitua a medição física real por uma estimativa teórica (Lei 3 e Lei 10): confirme sempre unidades, estado mecânico/elétrico e condições de paragem antes de operar o sistema.\n\n"
            f"FONTE\n"
            f"- [{case.doc_id} | {case.doc_section}]; Ferramenta Determinística `{meta.tool_id}` (v{meta.version})"
        )
        records.append(
            make_sft_record_fn(
                turns=[(pt_user, pt_asst)],
                domain_id=meta.domain_id,
                language=case.pt_lang,
                environment=environments[(idx + 5) % len(environments)],
                time_horizon=horizons[(idx % 5) + 2],
                category="calculator_worked_execution",
                source_kind="worked_tool_execution",
                doc_ids=cites_pt,
            )
        )
    return records
