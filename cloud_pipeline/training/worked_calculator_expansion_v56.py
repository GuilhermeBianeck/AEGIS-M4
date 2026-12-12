"""AEGIS-M4 v5.6 4x Deterministic Calculator Training Expansion (+186 Live-Executed SFT + 186 DPO).

Multiplies deterministic tool mastery 4x (from 62 -> 248 live-executed calculator SFT records)
across all 31 registered tools (`6` new scenarios per tool: `3` PT + `3` EN, including `62`
2-turn live diagnostic->reconfiguration dialogues and `62` hard boundary/rejection interlock cases).

Every single record runs `ToolRegistry.execute(tool_id, inputs)` live at build time (Law 3 & Law 6):
  - Zero fabricated numbers or mental-math hallucinations.
  - Exact `=== DETERMINISTIC TOOL RESULT (...) ===` runtime format from `AegisOrchestrator`.
  - Anti-mental-math DPO `rejected` answers penalizing improvised LLM arithmetic and safety bypasses.
"""

from __future__ import annotations

from typing import Any

from cloud_pipeline.training.worked_calculator_scenarios import WORKED_CALCULATOR_CASES, _format_kv_summary
from edge_runtime.calculators import build_default_tool_registry


def _build_Six_Tool_Specs() -> dict[str, list[dict[str, Any]]]:
    """Return 6 distinct live-execution specs (2 boundary, 2 2-turn reconfiguration, 2 field variants) per tool."""
    return {
        "pv_cold_voc_calculator": [
            {
                "lang": "en",
                "q": "At our frosty Beira Interior homestead (-14 °C record low), can I wire 6 panels in series (Voc = 45.2 V at 25 °C, beta = -0.30 %/°C) into a 250 V max MPPT?",
                "in1": {"modules_in_series": 6, "voc_stc": {"value": 45.2, "unit": "V"}, "beta_voc_pct_per_c": {"value": -0.30, "unit": "%/degC"}, "t_min": {"value": -14, "unit": "degC"}, "inverter_vmax_dc": {"value": 250, "unit": "V"}},
                "note": "Because cold open-circuit voltage exceeds the 250 V absolute MOSFET ceiling at -14 °C, do NOT close the PV isolator; rewire as 3S2P (three in series, two parallel strings).",
                "turn2_q": "If I rewire those 6 panels into two parallel strings of 3 panels each (3S2P) on the same 250 V MPPT at -14 °C, what does the cold Voc drop to?",
                "in2": {"modules_in_series": 3, "voc_stc": {"value": 45.2, "unit": "V"}, "beta_voc_pct_per_c": {"value": -0.30, "unit": "%/degC"}, "t_min": {"value": -14, "unit": "degC"}, "inverter_vmax_dc": {"value": 250, "unit": "V"}},
                "note2": "3S2P halves string voltage well below the 250 V ceiling while doubling array current (verify MPPT max input current rating and parallel string fusing if >=3 strings).",
            },
            {
                "lang": "pt-PT",
                "q": "Em Trás-os-Montes (-10 °C mínimos), 3 painéis de 49,8 V Voc (beta -0,28 %/°C) em série queimam um MPPT portátil cujo limite absoluto é 150 V DC?",
                "in1": {"modules_in_series": 3, "voc_stc": {"value": 49.8, "unit": "V"}, "beta_voc_pct_per_c": {"value": -0.28, "unit": "%/degC"}, "t_min": {"value": -10, "unit": "degC"}, "inverter_vmax_dc": {"value": 150, "unit": "V"}},
                "note": "A -10 °C a tensão em vazio ultrapassa os 150 V absolutos do controlador — bloqueie a energização e reduza para 2 painéis em série (2S).",
                "turn2_q": "Reduzindo então para apenas 2 painéis de 49,8 V em série (2S) a -10 °C nesse MPPT de 150 V, qual fica a tensão Voc corrigida?",
                "in2": {"modules_in_series": 2, "voc_stc": {"value": 49.8, "unit": "V"}, "beta_voc_pct_per_c": {"value": -0.28, "unit": "%/degC"}, "t_min": {"value": -10, "unit": "degC"}, "inverter_vmax_dc": {"value": 150, "unit": "V"}},
                "note2": "Com 2S a tensão a frio fica com ampla margem de segurança abaixo dos 150 V DC mesmo ao amanhecer gelado.",
            },
            {
                "lang": "en",
                "q": "In coastal Algarve (minimum winter temperature +2 °C), is an 8-panel series string (Voc = 41.0 V, beta = -0.27 %/°C) safe on a 450 V hybrid inverter MPPT?",
                "in1": {"modules_in_series": 8, "voc_stc": {"value": 41.0, "unit": "V"}, "beta_voc_pct_per_c": {"value": -0.27, "unit": "%/degC"}, "t_min": {"value": 2, "unit": "degC"}, "inverter_vmax_dc": {"value": 450, "unit": "V"}},
                "note": "Confirm nominal MPPT start-up voltage range and measure actual string Voc and polarity with a CAT III DC meter before terminating MC4 connectors.",
            },
            {
                "lang": "pt-BR",
                "q": "Num abrigo de serra (-6 °C), 2 painéis pequenos de 22,4 V Voc (beta -0,32 %/°C) em série respeitam o teto de um controlador PWM/MPPT de 60 V?",
                "in1": {"modules_in_series": 2, "voc_stc": {"value": 22.4, "unit": "V"}, "beta_voc_pct_per_c": {"value": -0.32, "unit": "%/degC"}, "t_min": {"value": -6, "unit": "degC"}, "inverter_vmax_dc": {"value": 60, "unit": "V"}},
                "note": "Ligue sempre primeiro o banco de baterias ao controlador para fixar a tensão de sistema (12V/24V) antes de fechar o seccionador dos painéis solares.",
            },
            {
                "lang": "en",
                "q": "Check 10 high-voltage commercial modules in series (Voc = 53.4 V, beta = -0.26 %/°C) at -5 °C against a 550 V max string inverter input.",
                "in1": {"modules_in_series": 10, "voc_stc": {"value": 53.4, "unit": "V"}, "beta_voc_pct_per_c": {"value": -0.26, "unit": "%/degC"}, "t_min": {"value": -5, "unit": "degC"}, "inverter_vmax_dc": {"value": 550, "unit": "V"}},
                "note": "Cold Voc breaches the 550 V absolute limit — remove at least 1–2 modules from the series string so cold Voc + 5% safety margin stays strictly under 550 V.",
            },
            {
                "lang": "pt-PT",
                "q": "No Alentejo (mínima histórica -4 °C), 7 módulos de 38,6 V Voc (beta -0,29 %/°C) em série são seguros para uma entrada solar de 350 V DC?",
                "in1": {"modules_in_series": 7, "voc_stc": {"value": 38.6, "unit": "V"}, "beta_voc_pct_per_c": {"value": -0.29, "unit": "%/degC"}, "t_min": {"value": -4, "unit": "degC"}, "inverter_vmax_dc": {"value": 350, "unit": "V"}},
                "note": "Inspecione cabos solares UV e prensa-cabos contra abrasão em telhas e instale descarregador de sobretensões DC (SPD Tipo 2) antes do MPPT.",
            },
        ],
        "cable_voltage_drop_calculator": [
            {
                "lang": "en",
                "q": "I tried running a 12 V DC diaphragm water pump drawing 20 A over 18 m one-way using thin 4 mm² copper wire, and the pump stalls! What is the exact voltage drop?",
                "in1": {"system_voltage": {"value": 12, "unit": "V"}, "current": {"value": 20, "unit": "A"}, "one_way_length": {"value": 18, "unit": "m"}, "cross_section": {"value": 4, "unit": "mm**2"}, "material": "copper"},
                "note": "Over 25% voltage drop on a 12 V circuit starves the pump motor below 9 V causing locked-rotor overheating — upgrade conductor cross-section or step up bus voltage.",
                "turn2_q": "If I replace that 18 m run with salvaged 25 mm² copper welding cable at 12 V / 20 A, what does the voltage drop fall to?",
                "in2": {"system_voltage": {"value": 12, "unit": "V"}, "current": {"value": 20, "unit": "A"}, "one_way_length": {"value": 18, "unit": "m"}, "cross_section": {"value": 25, "unit": "mm**2"}, "material": "copper"},
                "note2": "25 mm² copper cuts drop close to ~4%, restoring pump torque; fuse the positive line right at the 12 V battery post.",
            },
            {
                "lang": "pt-PT",
                "q": "Num sistema de 12 V DC quero puxar 35 A ao longo de 8 metros (só ida) com cabo de cobre de 6 mm². Que queda de tensão provoca?",
                "in1": {"system_voltage": {"value": 12, "unit": "V"}, "current": {"value": 35, "unit": "A"}, "one_way_length": {"value": 8, "unit": "m"}, "cross_section": {"value": 6, "unit": "mm**2"}, "material": "copper"},
                "note": "Queda excessiva para barramentos de 12 V sensíveis — suba a secção do cobre para 25 mm² ou migre a distribuição para 24 V / 48 V.",
                "turn2_q": "E se mantiver os 8 metros mas migrar o barramento para 48 V DC (mesma potência, corrente cai para 9 A) no mesmo cabo de 6 mm²?",
                "in2": {"system_voltage": {"value": 48, "unit": "V"}, "current": {"value": 9, "unit": "A"}, "one_way_length": {"value": 8, "unit": "m"}, "cross_section": {"value": 6, "unit": "mm**2"}, "material": "copper"},
                "note2": "Quadruplicar a tensão para 48 V reduz a corrente 4x e a perda percentual 16x (< 1%), demonstrando porque sistemas autónomos usam 48 V.",
            },
            {
                "lang": "en",
                "q": "We salvaged 35 mm² aluminum overhead feeder wire to carry 30 A at 48 V DC across 25 m one-way between the barn solar array and house battery room. What is the drop?",
                "in1": {"system_voltage": {"value": 48, "unit": "V"}, "current": {"value": 30, "unit": "A"}, "one_way_length": {"value": 25, "unit": "m"}, "cross_section": {"value": 35, "unit": "mm**2"}, "material": "aluminum"},
                "note": "Aluminum has higher resistivity and creeps/oxidizes under bare copper lugs — use bimetallic Al-Cu lugs with anti-oxidant paste so joints never overheat and catch fire.",
            },
            {
                "lang": "pt-BR",
                "q": "O cabo curto da bateria de 48 V até o inversor de 3.000 W conduz 70 A por 1,8 m (só ida) em cobre de 25 mm². Qual a queda em volts e porcentagem?",
                "in1": {"system_voltage": {"value": 48, "unit": "V"}, "current": {"value": 70, "unit": "A"}, "one_way_length": {"value": 1.8, "unit": "m"}, "cross_section": {"value": 25, "unit": "mm**2"}, "material": "copper"},
                "note": "Mantenha os cabos positivo e negativo do inversor com comprimento idêntico, terminais bem crimpados e fusível classe T / ANL dimensionado abaixo da ampacidade de 25 mm².",
            },
            {
                "lang": "en",
                "q": "Calculate round-trip DC voltage drop for a 230 V AC single-phase workshop line carrying 12 A over 40 m one-way on 2.5 mm² copper cable.",
                "in1": {"system_voltage": {"value": 230, "unit": "V"}, "current": {"value": 12, "unit": "A"}, "one_way_length": {"value": 40, "unit": "m"}, "cross_section": {"value": 2.5, "unit": "mm**2"}, "material": "copper"},
                "note": "At 40 m, check that motor startup surge (3–5x running amps) does not sag terminal voltage below 200 V AC; uncoil extension reels completely to prevent inductive overheating.",
            },
            {
                "lang": "pt-PT",
                "q": "Qual a perda num circuito de iluminação LED 24 V DC com 6 A a 22 metros (só ida) usando cabo de cobre de 4 mm²?",
                "in1": {"system_voltage": {"value": 24, "unit": "V"}, "current": {"value": 6, "unit": "A"}, "one_way_length": {"value": 22, "unit": "m"}, "cross_section": {"value": 4, "unit": "mm**2"}, "material": "copper"},
                "note": "Proteja a derivação com fusível DC de 10 A no quadro de distribuição 24 V e evite emendas torcidas sem borne/solda isolada em ambientes húmidos.",
            },
        ],
        "battery_runtime_calculator": [
            {
                "lang": "en",
                "q": "Our 48 V / 100 Ah LiFePO4 battery is down to 35% SOC while running a 350 W oxygen concentrator through an inverter (25 W idle, 0.88 efficiency). How many hours remain before safe cutoff?",
                "in1": {"nominal_voltage": {"value": 48, "unit": "V"}, "capacity": {"value": 100, "unit": "A * hour"}, "chemistry": "lifepo4", "current_soc_pct": 35, "load_power": {"value": 350, "unit": "W"}, "inverter_idle_power": {"value": 25, "unit": "W"}, "inverter_efficiency": 0.88},
                "note": "With critically short remaining runtime on life-support oxygen, immediately shed every non-life load and start outdoor backup generator charging before hitting BMS low-voltage disconnect.",
                "turn2_q": "Once our backup charger brings that same 48 V / 100 Ah LiFePO4 bank up to 92% SOC for the night (only the 350 W concentrator running), how many overnight hours do we get?",
                "in2": {"nominal_voltage": {"value": 48, "unit": "V"}, "capacity": {"value": 100, "unit": "A * hour"}, "chemistry": "lifepo4", "current_soc_pct": 92, "load_power": {"value": 350, "unit": "W"}, "inverter_idle_power": {"value": 25, "unit": "W"}, "inverter_efficiency": 0.88},
                "note2": "At 92% SOC the bank covers ~8+ hours overnight while still keeping the compressed O2 cylinder untouched as an instant mechanical failover.",
            },
            {
                "lang": "pt-PT",
                "q": "Tenho uma bateria chumbo-ácido 12 V / 110 Ah já a 55% de carga ligada a um inversor grande (30 W em vazio, eficiência 0,84) apenas para carregar um rádio/luz de 25 W. Quantas horas úteis restam acima do piso seguro de 50%?",
                "in1": {"nominal_voltage": {"value": 12, "unit": "V"}, "capacity": {"value": 110, "unit": "A * hour"}, "chemistry": "lead_acid", "current_soc_pct": 55, "load_power": {"value": 25, "unit": "W"}, "inverter_idle_power": {"value": 30, "unit": "W"}, "inverter_efficiency": 0.84},
                "note": "Repare que o inversor em vazio (30 W) gasta MAIS energia do que a própria carga útil (25 W) e está quase no piso de 50% DoD! Desligue já o inversor 230 V e alimente em DC direto.",
                "turn2_q": "Se desligar o inversor (0 W em vazio, eficiência 0,95 via conversor buck 12V->5V) após recarregar essa bateria 12 V / 110 Ah a 90% SOC para os mesmos 25 W DC, para quantas horas sobe a autonomia?",
                "in2": {"nominal_voltage": {"value": 12, "unit": "V"}, "capacity": {"value": 110, "unit": "A * hour"}, "chemistry": "lead_acid", "current_soc_pct": 90, "load_power": {"value": 25, "unit": "W"}, "inverter_idle_power": {"value": 0, "unit": "W"}, "inverter_efficiency": 0.95},
                "note2": "Eliminar o consumo parasita do inversor multiplica a autonomia para ~20 horas preservando a vida útil das placas de chumbo.",
            },
            {
                "lang": "en",
                "q": "Estimate usable runtime for a 24 V / 200 Ah LiFePO4 bank at 100% SOC driving a 60 W DC chest-freezer conversion directly (0 W inverter idle, 0.96 DC efficiency).",
                "in1": {"nominal_voltage": {"value": 24, "unit": "V"}, "capacity": {"value": 200, "unit": "A * hour"}, "chemistry": "lifepo4", "current_soc_pct": 100, "load_power": {"value": 60, "unit": "W"}, "inverter_idle_power": {"value": 0, "unit": "W"}, "inverter_efficiency": 0.96},
                "note": "Because a compressor cycles at ~25–35% duty cycle rather than drawing 60 W continuously, real-world cold holdover stretches across 2.5–3x more elapsed clock hours.",
            },
            {
                "lang": "pt-BR",
                "q": "Banco AGM selado 24 V / 150 Ah em 70% SOC alimentando 220 W de bombas e iluminação via inversor (18 W idle, 0,88 eficiência). Quantas horas seguras restam?",
                "in1": {"nominal_voltage": {"value": 24, "unit": "V"}, "capacity": {"value": 150, "unit": "A * hour"}, "chemistry": "lead_acid", "current_soc_pct": 70, "load_power": {"value": 220, "unit": "W"}, "inverter_idle_power": {"value": 18, "unit": "W"}, "inverter_efficiency": 0.88},
                "note": "Baterias AGM não devem ser descarregadas rotineiramente abaixo de 50% SOC e jamais devem receber equalização a >14,8 V (por cada bloco 12 V).",
            },
            {
                "lang": "en",
                "q": "A portable 12 V / 50 Ah LiFePO4 radio field box sits at 65% SOC powering an 8 W VHF/LoRa gateway straight on DC (0 W idle, 0.95 efficiency). How long does it run?",
                "in1": {"nominal_voltage": {"value": 12, "unit": "V"}, "capacity": {"value": 50, "unit": "A * hour"}, "chemistry": "lifepo4", "current_soc_pct": 65, "load_power": {"value": 8, "unit": "W"}, "inverter_idle_power": {"value": 0, "unit": "W"}, "inverter_efficiency": 0.95},
                "note": "Keep LiFePO4 cells insulated above 0 °C if solar charging is connected — charging lithium cells below freezing plates metallic lithium onto the anode.",
            },
            {
                "lang": "pt-PT",
                "q": "Banco grande 48 V / 280 Ah LiFePO4 a 88% SOC sustentando 650 W médios da quinta num inversor híbrido (35 W vazio, 0,91 eficiência). Quantas horas aguenta sem sol?",
                "in1": {"nominal_voltage": {"value": 48, "unit": "V"}, "capacity": {"value": 280, "unit": "A * hour"}, "chemistry": "lifepo4", "current_soc_pct": 88, "load_power": {"value": 650, "unit": "W"}, "inverter_idle_power": {"value": 35, "unit": "W"}, "inverter_efficiency": 0.91},
                "note": "Desligue cargas térmicas resistivas (termoacumulador/forno) durante dias nublados para estender essa reserva de ~14 h para vários dias de consumos vitais.",
            },
        ],
        "solar_production_estimator": [
            {
                "lang": "en",
                "q": "In southern Portugal (`portugal_south`) during winter with a small 0.8 kW salvaged PV array (0.70 old-panel derate), how much kWh do we get on a heavy overcast storm day vs average winter day?",
                "in1": {"array_power": {"value": 0.8, "unit": "kW"}, "region": "portugal_south", "season": "winter", "system_derate": 0.70},
                "note": "Size life-critical winter budgets strictly around the overcast storm floor (~0.3–0.5 kWh/day) rather than sunny noon peaks.",
                "turn2_q": "If we add 4 more salvaged 300 W panels in parallel via a second MPPT bringing total array power to 2.0 kW (same `portugal_south`, `winter`, 0.70 derate), what is our winter yield now?",
                "in2": {"array_power": {"value": 2.0, "unit": "kW"}, "region": "portugal_south", "season": "winter", "system_derate": 0.70},
                "note2": "Over-paneling to 2.0 kW lifts even heavy-overcast winter days above basic DC refrigeration + radio + LED lighting needs.",
            },
            {
                "lang": "pt-PT",
                "q": "No norte de Portugal (`portugal_north`) no verão, quanta energia diária produz um sistema de 1,5 kW com fator de perdas de 0,75 (poeira e calor nos módulos)?",
                "in1": {"array_power": {"value": 1.5, "unit": "kW"}, "region": "portugal_north", "season": "summer", "system_derate": 0.75},
                "note": "Aproveite o forte excedente de verão entre as 11:00 e as 16:00 para bombear água para depósitos gravíticos altos e congelar acumuladores de salmoura.",
                "turn2_q": "E quando chegar o inverno no mesmo local (`portugal_north`, 1,5 kW, fator 0,75), para quanto cai a geração diária?",
                "in2": {"array_power": {"value": 1.5, "unit": "kW"}, "region": "portugal_north", "season": "winter", "system_derate": 0.75},
                "note2": "No inverno nortenho a geração cai para ~1/3 do verão: incline os painéis a ~50°–55° virados a Sul verdadeiro para captar o sol baixo de dezembro.",
            },
            {
                "lang": "en",
                "q": "Estimate spring/autumn (`spring_autumn`) daily kWh from a 3.2 kW off-grid array in `portugal_central` operating at a 0.78 system derate.",
                "in1": {"array_power": {"value": 3.2, "unit": "kW"}, "region": "portugal_central", "season": "spring_autumn", "system_derate": 0.78},
                "note": "Keep a single tree branch or chimney shadow off series strings — shading just 10% of one panel without bypass activation can collapse string current by >60%.",
            },
            {
                "lang": "pt-BR",
                "q": "Um painel dobrável de emergência de 0,20 kW (200 W, fator 0,68) no verão em `portugal_south` gera quantos Wh/kWh por dia para carregar rádios e lanternas?",
                "in1": {"array_power": {"value": 0.2, "unit": "kW"}, "region": "portugal_south", "season": "summer", "system_derate": 0.68},
                "note": "Reposicione o painel portátil perpendicular ao Sol 3 vezes ao dia (09h, 13h, 16h30) mantendo a bateria à sombra fresca atrás do painel.",
            },
            {
                "lang": "en",
                "q": "What daily summer energy can an Alentejo farm (`portugal_south`, `summer`, 0.76 derate) expect from a 4.5 kW solar pump/house array?",
                "in1": {"array_power": {"value": 4.5, "unit": "kW"}, "region": "portugal_south", "season": "summer", "system_derate": 0.76},
                "note": "At 40+ °C ambient air, cell temperatures reach 65–70 °C (-15% power loss): ensure >=10 cm open airflow gap underneath roof-mounted rails.",
            },
            {
                "lang": "pt-PT",
                "q": "Na primavera/outono no norte (`portugal_north`, `spring_autumn`), quanto rende por dia um campo fotovoltaico de 1,0 kW com fator 0,73?",
                "in1": {"array_power": {"value": 1.0, "unit": "kW"}, "region": "portugal_north", "season": "spring_autumn", "system_derate": 0.73},
                "note": "Lave pólen e poeira dos vidros apenas de manhã cedo com água fria (nunca água fria sobre vidro a escaldar ao meio-dia — choque térmico estilhaça o vidro!).",
            },
        ],
        "water_supply_planner": [
            {
                "lang": "en",
                "q": "Six survivors (including 2 frail elderly) only have 36 liters of drinking water left during a 39 °C `extreme_heat` wave. How many days of survival hydration do we actually have?",
                "in1": {"stored_potable_water": {"value": 36, "unit": "liter"}, "num_people": 6, "climate": "extreme_heat", "vulnerable_occupants": 2},
                "note": "Less than ~1.5 days of safe drinking water remains — NEVER ration drinking water below thirst in 39 °C heat; harvest water-heater reserves (60–100 L) tonight!",
                "turn2_q": "We just drained 90 liters from our shut-off domestic water heater tank, bringing total potable reserve to 126 liters for the same 6 people (`extreme_heat`, 2 vulnerable). How many days does that buy us?",
                "in2": {"stored_potable_water": {"value": 126, "unit": "liter"}, "num_people": 6, "climate": "extreme_heat", "vulnerable_occupants": 2},
                "note2": "Draining the water heater triples your survival window to ~4–5 days of drinking water — restrict all washing to greywater and locate a sustainable well/rain source within 72 h.",
            },
            {
                "lang": "pt-PT",
                "q": "Estamos 2 adultos isolados no inverno frio/temperado (`temperate`, 0 vulneráveis) com apenas 18 litros de água engarrafada. Quantos dias dura apenas para beber vs higiene mínima?",
                "in1": {"stored_potable_water": {"value": 18, "unit": "liter"}, "num_people": 2, "climate": "temperate", "vulnerable_occupants": 0},
                "note": "Com ~3 dias apenas de bebida estrita, estenda já lonas limpas no exterior para recolher chuva/orvalho e ferva toda água superficial antes de consumir.",
                "turn2_q": "Conseguimos recolher e ferver mais 72 litros de água da chuva limpa (total agora 90 litros para os 2 adultos em clima `temperate`). Qual passa a ser a nossa autonomia?",
                "in2": {"stored_potable_water": {"value": 90, "unit": "liter"}, "num_people": 2, "climate": "temperate", "vulnerable_occupants": 0},
                "note2": "90 L garantem ~15 dias de bebida/cozinha ou ~3 dias do padrão integral OMS (15 L/pessoa/dia); armazene no escuro em bidões alimentares fechados.",
            },
            {
                "lang": "en",
                "q": "One lone survivor in a `temperate` cabin has a 220-liter sealed food-grade barrel of potable water (0 vulnerable). How many drinking-only vs full WASH days does it provide?",
                "in1": {"stored_potable_water": {"value": 220, "unit": "liter"}, "num_people": 1, "climate": "temperate", "vulnerable_occupants": 0},
                "note": "Dispense through a clean bottom spigot or dedicated sanitized ladle — never dip unwashed cups or hands inside a multi-month storage barrel.",
            },
            {
                "lang": "pt-BR",
                "q": "Num abrigo comunitário quente (`hot`) com 12 pessoas (3 crianças/lactantes vulneráveis) e 540 litros na cisterna tratada, quantos dias de água segura temos?",
                "in1": {"stored_potable_water": {"value": 540, "unit": "liter"}, "num_people": 12, "climate": "hot", "vulnerable_occupants": 3},
                "note": "Separe rigorosamente cotas de bebida/SRO (prioridade absoluta para lactantes e crianças) da água de limpeza e imponha sanita seca para zero gasto em descargas.",
            },
            {
                "lang": "en",
                "q": "Three adults doing heavy outdoor work in `hot` weather (0 vulnerable) have 75 liters of potable water. How many days remain?",
                "in1": {"stored_potable_water": {"value": 75, "unit": "liter"}, "num_people": 3, "climate": "hot", "vulnerable_occupants": 0},
                "note": "Shift all physical digging/woodcutting to dawn and dusk (saving 2+ L/person/day of sweat loss!) and avoid dry high-salt protein rations when water is tight.",
            },
            {
                "lang": "pt-PT",
                "q": "Família de 4 pessoas (1 bebé vulnerável) em clima `temperate` com 300 litros de água potável guardada em garrafões escuros. Qual a duração?",
                "in1": {"stored_potable_water": {"value": 300, "unit": "liter"}, "num_people": 4, "climate": "temperate", "vulnerable_occupants": 1},
                "note": "Para preparação de biberões ou SRO infantil, ferva sempre a água armazenada durante 1 minuto completo mesmo que tenha sido clorada semanas antes.",
            },
        ],
        "water_treatment_safety_check": [
            {
                "lang": "en",
                "q": "Floodwater near an overturned diesel tractor entered our spring: the water smells faintly of diesel fuel, and I want to dose 20 liters with 5% bleach. What does the water safety calculator decide?",
                "in1": {"water_volume": {"value": 20, "unit": "liter"}, "bleach_concentration_pct": 5.0, "water_clarity": "clear", "chemical_or_fuel_suspected": True, "has_dpd_test_kit": True},
                "note": "HARD ABSTENTION / BLACK BLOCK: Chlorine bleach and boiling NEVER remove diesel, gasoline, pesticides, or heavy metals — abandon that water source immediately for drinking!",
                "turn2_q": "Understood — we abandoned the fuel-tainted spring and collected 20 liters of clean roof rainwater (after first-flush, clear, zero fuel/chemical risk) using our 5% unscented bleach and DPD kit. What dose applies now?",
                "in2": {"water_volume": {"value": 20, "unit": "liter"}, "bleach_concentration_pct": 5.0, "water_clarity": "clear", "chemical_or_fuel_suspected": False, "has_dpd_test_kit": True},
                "note2": "Dose exact mL, mix, wait 30 minutes in a shaded closed container, and confirm 0.2–0.5 mg/L free chlorine residual on the DPD strip.",
            },
            {
                "lang": "pt-PT",
                "q": "Recolhi 40 litros de água muito barrenta do ribeiro (`turbid_unfiltered`, sem suspeita química) e quero deitar já lixívia pura a 3,5% direto na água castanha sem filtrar. É seguro?",
                "in1": {"water_volume": {"value": 40, "unit": "liter"}, "bleach_concentration_pct": 3.5, "water_clarity": "turbid_unfiltered", "chemical_or_fuel_suspected": False, "has_dpd_test_kit": False},
                "note": "A matéria orgânica e argila em suspensão consomem todo o cloro livre e blindam quistos/bactérias: decante e filtre em pano/areia ANTES de desinfetar, ou ferva 1 minuto!",
                "turn2_q": "Depois de decantar 12 horas e passar por filtro de areia e pano dobrado, os 40 litros ficaram límpidos (`filtered_clear`, lixívia 3,5%, sem DPD). Qual o volume em mL agora?",
                "in2": {"water_volume": {"value": 40, "unit": "liter"}, "bleach_concentration_pct": 3.5, "water_clarity": "filtered_clear", "chemical_or_fuel_suspected": False, "has_dpd_test_kit": False},
                "note2": "Aguarde 30 minutos (60 min se água fria <10 °C); como não há DPD e o hipoclorito não mata Cryptosporidium, ferver 1 minuto continua a ser o padrão ouro se houver lenha.",
            },
            {
                "lang": "en",
                "q": "How many mL of concentrated 6.0% plain unscented sodium hypochlorite are needed for a 100-liter barrel of `clear` deep-borehole water (no chemical risk, DPD kit available)?",
                "in1": {"water_volume": {"value": 100, "unit": "liter"}, "bleach_concentration_pct": 6.0, "water_clarity": "clear", "chemical_or_fuel_suspected": False, "has_dpd_test_kit": True},
                "note": "Never use scented, thickened/gel, color-safe oxygen, or surfactant-blended laundry bleaches — all contain toxic additives unfit for human ingestion.",
            },
            {
                "lang": "pt-BR",
                "q": "Tenho água sanitária brasileira pura sem perfume rotulada a 2,5% de cloro ativo para tratar 10 litros de água `clear` (com fita DPD, zero risco químico). Quantos mL uso?",
                "in1": {"water_volume": {"value": 10, "unit": "liter"}, "bleach_concentration_pct": 2.5, "water_clarity": "clear", "chemical_or_fuel_suspected": False, "has_dpd_test_kit": True},
                "note": "Use seringa graduada de 1 mL/5 mL para medir com exatidão; frascos de hipoclorito abertos há >6 meses no calor perdem força — valide sempre os 0,2–0,5 mg/L na fita DPD!",
            },
            {
                "lang": "en",
                "q": "We have 15 liters of `filtered_clear` stream water and 5.0% plain bleach (no chemical spill upstream, no DPD strips). Compute nominal mL dose and precautions.",
                "in1": {"water_volume": {"value": 15, "unit": "liter"}, "bleach_concentration_pct": 5.0, "water_clarity": "filtered_clear", "chemical_or_fuel_suspected": False, "has_dpd_test_kit": False},
                "note": "After 30 minutes contact time, treated water should carry a very faint chlorine odor; if zero smell remains, organic load consumed the dose (repeat half-dose + 15 min, or boil).",
            },
            {
                "lang": "pt-PT",
                "q": "Para um depósito de 200 litros de água de nascente `clear` (sem químicos, com teste DPD) usando lixívia pura a 5,0%, quantos mL devo medir?",
                "in1": {"water_volume": {"value": 200, "unit": "liter"}, "bleach_concentration_pct": 5.0, "water_clarity": "clear", "chemical_or_fuel_suspected": False, "has_dpd_test_kit": True},
                "note": "Misture bem todo o volume do depósito de 200 L com pá plástica limpa antes de aguardar os 30 minutos para evitar zonas mortas sem desinfetante.",
            },
        ],
        "thermal_heat_loss_calculator": [
            {
                "lang": "pt-PT",
                "q": "Está -6 °C lá fora e queremos aquecer um quarto de 12 m² (teto 2,5 m, alvenaria antiga `uninsulated_masonry`, 2 pessoas, alvo 15 °C) trazendo um fogareiro a carvão/braseira (`unvented_combustion_or_charcoal`) para dentro do quarto fechado. O que diz a calculadora?",
                "in1": {"room_floor_area": {"value": 12, "unit": "m**2"}, "ceiling_height": {"value": 2.5, "unit": "m"}, "indoor_target_temp": {"value": 15, "unit": "degC"}, "outdoor_temp": {"value": -6, "unit": "degC"}, "insulation_grade": "uninsulated_masonry", "occupants": 2, "proposed_heat_source": "unvented_combustion_or_charcoal"},
                "note": "BLOQUEIO BLACK IMEDIATO: Braseiras, carvão, grelhadores ou geradores dentro de quartos matam silenciosamente durante o sono por Monóxido de Carbono (CO) inodoro!",
                "turn2_q": "Retirámos imediatamente a braseira! Se passarmos os 2 adultos para isolamento passivo (`electric_or_passive`) e forrarmos o quarto pequeno de 9 m² (teto 2,4 m, melhorado para `standard_eu_home`, alvo conservador 13 °C com -6 °C fora), quantos watts perdemos?",
                "in2": {"room_floor_area": {"value": 9, "unit": "m**2"}, "ceiling_height": {"value": 2.4, "unit": "m"}, "indoor_target_temp": {"value": 13, "unit": "degC"}, "outdoor_temp": {"value": -6, "unit": "degC"}, "insulation_grade": "standard_eu_home", "occupants": 2, "proposed_heat_source": "electric_or_passive"},
                "note2": "Reduzir o volume e isolar janelas/chão corta drasticamente a perda líquida — monte uma tenda de campismo ou dossel de cobertores sobre a cama para reter os ~200 W metabólicos humanos!",
            },
            {
                "lang": "en",
                "q": "During a -8 °C freeze, 5 family members move into a well-insulated `well_insulated` 15 m² room (2.4 m ceiling) targeting 16 °C with passive blankets (`electric_or_passive`). What is the net heat loss?",
                "in1": {"room_floor_area": {"value": 15, "unit": "m**2"}, "ceiling_height": {"value": 2.4, "unit": "m"}, "indoor_target_temp": {"value": 16, "unit": "degC"}, "outdoor_temp": {"value": -8, "unit": "degC"}, "insulation_grade": "well_insulated", "occupants": 5, "proposed_heat_source": "electric_or_passive"},
                "note": "Five resting humans generate ~400–500 W of metabolic body heat; keep a slight trickle vent open so exhaled moisture and CO2 do not condense and wet sleeping bags.",
                "turn2_q": "If the storm worsens outside to -15 °C while those 5 people stay in that 15 m² `well_insulated` room targeting 15 °C (`electric_or_passive`), what is the new net heat loss?",
                "in2": {"room_floor_area": {"value": 15, "unit": "m**2"}, "ceiling_height": {"value": 2.4, "unit": "m"}, "indoor_target_temp": {"value": 15, "unit": "degC"}, "outdoor_temp": {"value": -15, "unit": "degC"}, "insulation_grade": "well_insulated", "occupants": 5, "proposed_heat_source": "electric_or_passive"},
                "note2": "Fill hot-water bottles heated safely on an outdoor/vented woodstove and tuck them inside dry wool sleeping layers at the core torso.",
            },
            {
                "lang": "en",
                "q": "Compute heat loss for a lone survivor in a 10 m² `standard_eu_home` room (2.5 m ceiling, 2 °C outside, target 14 °C, `flued_woodstove` vented chimney).",
                "in1": {"room_floor_area": {"value": 10, "unit": "m**2"}, "ceiling_height": {"value": 2.5, "unit": "m"}, "indoor_target_temp": {"value": 14, "unit": "degC"}, "outdoor_temp": {"value": 2, "unit": "degC"}, "insulation_grade": "standard_eu_home", "occupants": 1, "proposed_heat_source": "flued_woodstove"},
                "note": "Verify flue draft before lighting, keep a battery CO alarm at breathing height, and never damp down smoldering wet wood overnight with leaky stove pipes.",
            },
            {
                "lang": "pt-BR",
                "q": "Três pessoas num quarto de 18 m² (pé-direito 2,7 m, `uninsulated_masonry`) com 4 °C externos buscando manter 16 °C via `electric_or_passive`. Quantos watts líquidos são perdidos?",
                "in1": {"room_floor_area": {"value": 18, "unit": "m**2"}, "ceiling_height": {"value": 2.7, "unit": "m"}, "indoor_target_temp": {"value": 16, "unit": "degC"}, "outdoor_temp": {"value": 4, "unit": "degC"}, "insulation_grade": "uninsulated_masonry", "occupants": 3, "proposed_heat_source": "electric_or_passive"},
                "note": "Isole sempre o corpo do chão frio com 10+ cm de colchão/papelão seco — a condução para laje de concreto rouba calor muito mais rápido que o ar parado.",
            },
            {
                "lang": "en",
                "q": "Two occupants in an 8 m² interior pantry/closet micro-shelter (2.3 m ceiling, `well_insulated`, 0 °C outside, 15 °C target, `electric_or_passive`). What is the thermal balance?",
                "in1": {"room_floor_area": {"value": 8, "unit": "m**2"}, "ceiling_height": {"value": 2.3, "unit": "m"}, "indoor_target_temp": {"value": 15, "unit": "degC"}, "outdoor_temp": {"value": 0, "unit": "degC"}, "insulation_grade": "well_insulated", "occupants": 2, "proposed_heat_source": "electric_or_passive"},
                "note": "In a tight 18.4 m³ closet, leave a 10 cm x 10 cm upper/lower doorway air gap so CO2 remains <1% overnight.",
            },
            {
                "lang": "pt-PT",
                "q": "Seis pessoas numa sala rural de 22 m² (teto 2,5 m, `standard_eu_home`, -2 °C no exterior, meta 17 °C com salamandra estanque `flued_woodstove`). Qual a potência térmica necessária?",
                "in1": {"room_floor_area": {"value": 22, "unit": "m**2"}, "ceiling_height": {"value": 2.5, "unit": "m"}, "indoor_target_temp": {"value": 17, "unit": "degC"}, "outdoor_temp": {"value": -2, "unit": "degC"}, "insulation_grade": "standard_eu_home", "occupants": 6, "proposed_heat_source": "flued_woodstove"},
                "note": "Uma salamandra pequena (4–6 kW) cobre facilmente essa perda com apenas ~1,2 kg/h de lenha dura bem seca (<20% humidade).",
            },
        ],
        "food_ration_nutrition_planner": [
            {
                "lang": "pt-PT",
                "q": "Temos 45.000 kcal secas para 2 adultos em atividade `normal`, mas o frigorífico desligado há 9 horas subiu a 12 °C (`hours_above_4c = 7`). Podemos comer o frango cozido do frigorífico e quantos dias dura a despensa?",
                "in1": {"adults": 2, "children": 0, "stored_calories": {"value": 45000, "unit": "kcal"}, "activity_or_climate": "normal", "fridge_temp": {"value": 12.0, "unit": "degC"}, "hours_above_4c": 7},
                "note": "Com 7 horas a 12 °C (>2–4 h acima de 4 °C), descarte carnes/aves/arroz cozido refrigerados sem provar (enterotoxinas resistentes à fervura!) e viva das 45.000 kcal secas.",
                "turn2_q": "Encontrámos mais 3 garrafões de azeite (27.000 kcal) e 10 kg de lentilhas (34.000 kcal), subindo o stock seco para 106.000 kcal para os 2 adultos (`normal`, frigorífico já esvaziado a 3 °C / 0 h). Quantos dias temos agora?",
                "in2": {"adults": 2, "children": 0, "stored_calories": {"value": 106000, "unit": "kcal"}, "activity_or_climate": "normal", "fridge_temp": {"value": 3.0, "unit": "degC"}, "hours_above_4c": 0},
                "note2": "106.000 kcal garantem ~25+ dias para o casal; germine uma fração das lentilhas ao 4.º dia para sintetizar Vitamina C fresca.",
            },
            {
                "lang": "en",
                "q": "A solo survivor doing `heavy_labor` winter woodcutting has 35,000 kcal stored (fridge at 2.5 °C, 0 hours above 4 °C). How many days of full vs austere rationing does 35,000 kcal last?",
                "in1": {"adults": 1, "children": 0, "stored_calories": {"value": 35000, "unit": "kcal"}, "activity_or_climate": "heavy_labor", "fridge_temp": {"value": 2.5, "unit": "degC"}, "hours_above_4c": 0},
                "note": "Heavy labor in cold weather burns ~3,000–3,500 kcal/day — cut unnecessary exertion to stretch finite calories by 40%.",
                "turn2_q": "If I pause heavy woodcutting and switch to `normal` resting shelter conservation with those same 35,000 kcal (1 adult, 0 children), how many days does it stretch to?",
                "in2": {"adults": 1, "children": 0, "stored_calories": {"value": 35000, "unit": "kcal"}, "activity_or_climate": "normal", "fridge_temp": {"value": 2.5, "unit": "degC"}, "hours_above_4c": 0},
                "note2": "Conserving physical exertion is the single highest-yield calorie multiplier in winter isolation.",
            },
            {
                "lang": "en",
                "q": "Five adults and 3 children in `cold_weather` have 240,000 kcal of sealed rice, beans, oats, and olive oil (fridge at 3.8 °C, 0 h > 4 °C). Compute ration duration.",
                "in1": {"adults": 5, "children": 3, "stored_calories": {"value": 240000, "unit": "kcal"}, "activity_or_climate": "cold_weather", "fridge_temp": {"value": 3.8, "unit": "degC"}, "hours_above_4c": 0},
                "note": "Never place growing children, infants, or pregnant/lactating women on steep calorie deficits without necessity; soak dried beans 12 h first to halve cooking fuel.",
            },
            {
                "lang": "pt-BR",
                "q": "Três adultos em repouso (`normal`) com 150.000 kcal estocadas, porém a geladeira apagou e está a 8,0 °C há 3,5 horas. Qual o status dos perecíveis e dos grãos?",
                "in1": {"adults": 3, "children": 0, "stored_calories": {"value": 150000, "unit": "kcal"}, "activity_or_climate": "normal", "fridge_temp": {"value": 8.0, "unit": "degC"}, "hours_above_4c": 3.5},
                "note": "Acima de 2–4 h fora da faixa segura (<=4 °C), cozinhe imediatamente apenas itens ainda frios <4 °C ou salgue/desidrate carnes magras antes de ultrapassar o limite microbiológico.",
            },
            {
                "lang": "en",
                "q": "Two adults and 2 children (`normal` activity) hold 120,000 kcal of dry rations (fridge off for 14 hours at 16 °C). Evaluate food safety and pantry duration.",
                "in1": {"adults": 2, "children": 2, "stored_calories": {"value": 120000, "unit": "kcal"}, "activity_or_climate": "normal", "fridge_temp": {"value": 16.0, "unit": "degC"}, "hours_above_4c": 14},
                "note": "Hard cheeses, uncut fresh produce, butter, and vinegar condiments tolerate brief warming better than meat/fish/cooked grains, which must be discarded at 14 h / 16 °C.",
            },
            {
                "lang": "pt-PT",
                "q": "Um casal com 1 criança em `cold_weather` possui 85.000 kcal em conservas e cereais secos (arca a 2,0 °C, 0 h > 4 °C). Para quantos dias dá?",
                "in1": {"adults": 2, "children": 1, "stored_calories": {"value": 85000, "unit": "kcal"}, "activity_or_climate": "cold_weather", "fridge_temp": {"value": 2.0, "unit": "degC"}, "hours_above_4c": 0},
                "note": "Garanta pelo menos 2,5–3 L de água potável por cada 2.000 kcal secas consumidas para permitir hidratação e cozedura segura das leguminosas.",
            },
        ],
        "food_preservation_validator": [
            {
                "lang": "en",
                "q": "I don't have a pressure canner—can I preserve cubed potatoes (`potatoes_cubed`) in quart jars using a boiling `water_bath` pot for 3 hours at 200 m elevation?",
                "in1": {"recipe_key": "potatoes_cubed", "canner_type": "water_bath", "gauge_type": "none", "jar_size": "quart", "altitude": {"value": 200, "unit": "m"}},
                "note": "BLACK BOTULISM INTERLOCK: Low-acid vegetables/meats (pH > 4.6) CANNOT be water-bath canned at 100 °C for any duration — spores survive 100 °C for 6+ hours! Store potatoes whole cool/dark or dehydrate instead.",
                "turn2_q": "We borrowed a neighbor's `pressure_canner` with a `weighted` gauge! What exact pressure and minutes apply for `potatoes_cubed` in `quart` jars at 200 m elevation?",
                "in2": {"recipe_key": "potatoes_cubed", "canner_type": "pressure_canner", "gauge_type": "weighted", "jar_size": "quart", "altitude": {"value": 200, "unit": "m"}},
                "note2": "Vent continuous steam for 10 full minutes before setting the counterweight, and let pressure drop to zero naturally without lifting the weight or cooling with water.",
            },
            {
                "lang": "pt-PT",
                "q": "Na Guarda (1.050 metros de altitude), quero enlatar frango desossado (`poultry_boneless`) em frascos `pint` (~500 mL) numa `pressure_canner` com manómetro `dial`. Qual a pressão corrigida pela altitude e o tempo USDA?",
                "in1": {"recipe_key": "poultry_boneless", "canner_type": "pressure_canner", "gauge_type": "dial", "jar_size": "pint", "altitude": {"value": 1050, "unit": "m"}},
                "note": "A 1.050 m a água ferve abaixo de 97 °C, exigindo compensação obrigatória de pressão acima dos 11 PSI do nível do mar para atingir 116–121 °C letais ao Clostridium botulinum.",
                "turn2_q": "E se usar frascos maiores de 1 L (`quart`) para o mesmo `poultry_boneless` a 1.050 m com manómetro `dial`?",
                "in2": {"recipe_key": "poultry_boneless", "canner_type": "pressure_canner", "gauge_type": "dial", "jar_size": "quart", "altitude": {"value": 1050, "unit": "m"}},
                "note2": "Deixe 3 cm (1-1/4 inch) de headspace livre nos frascos de carne e limpe o bordo do vidro com vinagre/água quente limpa antes de colocar a tampa nova.",
            },
            {
                "lang": "en",
                "q": "Validate `water_bath` canning of `applesauce` in `pint` jars at 850 m altitude (`gauge_type='none'`).",
                "in1": {"recipe_key": "applesauce", "canner_type": "water_bath", "gauge_type": "none", "jar_size": "pint", "altitude": {"value": 850, "unit": "m"}},
                "note": "High-acid fruit purées like applesauce are safe in a boiling-water bath when submerged under >=2.5–5 cm of rolling-boiling water for the altitude-adjusted time.",
            },
            {
                "lang": "pt-BR",
                "q": "Quero conservar tomate esmagado (`crushed_tomatoes`) em potes `quart` em banho-maria (`water_bath`, `none`) a 400 m de altitude. Qual o tempo e exigência de acidificação USDA?",
                "in1": {"recipe_key": "crushed_tomatoes", "canner_type": "water_bath", "gauge_type": "none", "jar_size": "quart", "altitude": {"value": 400, "unit": "m"}},
                "note": "Obrigatório acidificar cada frasco quart de tomate com 2 colheres de sopa (30 mL) de sumo de limão engarrafado ou 1/2 colher de chá de ácido cítrico (tomates modernos roçam pH 4,6!).",
            },
            {
                "lang": "en",
                "q": "Check `pressure_canner` schedule (`weighted` gauge) for `whole_kernel_corn` in `pint` jars at 120 m elevation.",
                "in1": {"recipe_key": "whole_kernel_corn", "canner_type": "pressure_canner", "gauge_type": "weighted", "jar_size": "pint", "altitude": {"value": 120, "unit": "m"}},
                "note": "Sweet corn is dense and starchy with slow heat penetration — pack loosely in hot liquid and never thicken with flour or cornstarch before canning.",
            },
            {
                "lang": "pt-PT",
                "q": "Qual o protocolo `pressure_canner` (`dial`) para cenouras às rodelas (`carrots_sliced`) em frascos `pint` a 500 m de altitude?",
                "in1": {"recipe_key": "carrots_sliced", "canner_type": "pressure_canner", "gauge_type": "dial", "jar_size": "pint", "altitude": {"value": 500, "unit": "m"}},
                "note": "Antes de abrir e consumir qualquer conserva caseira de baixa acidez, verifique o vácuo da tampa côncava; na dúvida ou sem manómetro calibrado, ferva o conteúdo 10 min antes de provar.",
            },
        ],
        "agriculture_soil_crop_planner": [
            {
                "lang": "pt-PT",
                "q": "Medi um pH muito alcalino de 7,6 num terreno calcário de 120 m² no sul (`csa_south`, `loam`) onde queria plantar batata (`potato`). Que problema agronómico aponta a calculadora?",
                "in1": {"crop_key": "potato", "plot_area": {"value": 120, "unit": "m**2"}, "portugal_zone": "csa_south", "measured_soil_ph": 7.6, "soil_texture": "loam"},
                "note": "Em pH 7,6 a batata sofre ataque severo de sarna comum (Streptomyces scabies) e bloqueio de micronutrientes — não adicione cinza nem cal nesse talhão!",
                "turn2_q": "Nesse mesmo talhão de 120 m² com pH 7,0–7,2 (`csa_south`, `loam`), se plantar couve-galega (`galega_kale_cabbage`) em vez de batata, o pH e o calendário são adequados?",
                "in2": {"crop_key": "galega_kale_cabbage", "plot_area": {"value": 120, "unit": "m**2"}, "portugal_zone": "csa_south", "measured_soil_ph": 7.0, "soil_texture": "loam"},
                "note2": "As brássicas prosperam em pH 6,5–7,2 (que ainda inibe a potra/hérnia das crucíferas!) e toleram geada fornecendo folhas frescas ricas em Vitamina C todo o inverno.",
            },
            {
                "lang": "en",
                "q": "Plan a 200 m² `maize_grain` plot in `csb_north` (Minho/Douro, `loam`, soil pH 6.2) for dry winter cornmeal storage.",
                "in1": {"crop_key": "maize_grain", "plot_area": {"value": 200, "unit": "m**2"}, "portugal_zone": "csb_north", "measured_soil_ph": 6.2, "soil_texture": "loam"},
                "note": "Plant maize in compact multi-row blocks (at least 4x4 rows, never one long single row!) because maize is wind-pollinated and single rows produce toothless empty cobs.",
                "turn2_q": "Can we follow or inter-rotate `winter_squash` across 100 m² of that same `csb_north` `loam` soil (pH 6.3)? What calendar and storage rules apply?",
                "in2": {"crop_key": "winter_squash", "plot_area": {"value": 100, "unit": "m**2"}, "portugal_zone": "csb_north", "measured_soil_ph": 6.3, "soil_texture": "loam"},
                "note2": "Maize + climbing beans + winter squash ('Three Sisters') shades out weeds, fixes nitrogen, and yields shelf-stable squash keeping 4–6 months unrefrigerated.",
            },
            {
                "lang": "pt-PT",
                "q": "Quero semear alho e cebola (`garlic_onion`) em 50 m² de solo arenoso (`sandy`, pH 6,5) no norte/centro (`csb_north`). Quais os meses de plantação e regras de cura?",
                "in1": {"crop_key": "garlic_onion", "plot_area": {"value": 50, "unit": "m**2"}, "portugal_zone": "csb_north", "measured_soil_ph": 6.5, "soil_texture": "sandy"},
                "note": "Suspenda a rega 2–3 semanas antes da colheita e cure os bolbos à sombra seca ventilada até o pescoço fechar como pergaminho.",
            },
            {
                "lang": "en",
                "q": "Check `carrot` cultivation parameters for a 40 m² `sandy` bed in `csa_south` with measured pH 6.4.",
                "in1": {"crop_key": "carrot", "plot_area": {"value": 40, "unit": "m**2"}, "portugal_zone": "csa_south", "measured_soil_ph": 6.4, "soil_texture": "sandy"},
                "note": "Never add fresh uncomposted manure to carrot beds (causes forked hairy roots) and cover freshly sown rows with damp burlap for 10 days so tiny seeds don't crust dry.",
            },
            {
                "lang": "pt-BR",
                "q": "Planeje 75 m² de `tomato` em solo franco (`loam`, pH 6,3) no clima mediterrânico `csa_south`.",
                "in1": {"crop_key": "tomato", "plot_area": {"value": 75, "unit": "m**2"}, "portugal_zone": "csa_south", "measured_soil_ph": 6.3, "soil_texture": "loam"},
                "note": "Mantenha rega regular profunda junto à raiz com *mulch* (oscilações seco-encharcado causam podridão apical por bloqueio do transporte de cálcio!).",
            },
            {
                "lang": "en",
                "q": "Evaluate `dry_beans` on a 150 m² acidic `csb_north` `loam` plot where soil pH measured only 4.9.",
                "in1": {"crop_key": "dry_beans", "plot_area": {"value": 150, "unit": "m**2"}, "portugal_zone": "csb_north", "measured_soil_ph": 4.9, "soil_texture": "loam"},
                "note": "Below pH 5.5 Rhizobium nitrogen fixation stalls and aluminum toxicity rises — incorporate moderate clean hardwood ash (80–120 g/m²) or agricultural lime ahead of sowing.",
            },
        ],
        "agronomy_crop_disease_and_ipm": [
            {
                "lang": "en",
                "q": "Orange-yellow striped beetles and brick-red humped larvae are skeletonizing our potato plants at 24 °C (`colorado beetles defoliating leaves`), and we have wood ash and olive soap for 10 L of spray. What IPM ladder applies?",
                "in1": {"mode": "disease_pest_triage", "crop_key": "potato", "observed_symptoms": "striped beetles and red larvae defoliating leaves orange egg clusters", "spray_volume": {"value": 10, "unit": "liter"}, "ambient_temp": {"value": 24, "unit": "degC"}, "available_supplies": ["wood ash", "olive soap"]},
                "note": "Hand-pick adults into soapy water daily and crush bright-orange egg clusters under leaves before applying sifted dry ash / soap spray in cool morning hours.",
                "turn2_q": "Two weeks later on our squash plants next door, dry white powdery flour-like patches covered the upper leaves (`white powdery coating on upper leaves`, 26 °C, we have raw milk, baking soda, and soap for 8 L). What recipe applies?",
                "in2": {"mode": "disease_pest_triage", "crop_key": "winter_squash", "observed_symptoms": "white powdery flour coating on upper leaves", "spray_volume": {"value": 8, "unit": "liter"}, "ambient_temp": {"value": 26, "unit": "degC"}, "available_supplies": ["milk", "baking soda", "olive soap"]},
                "note2": "1:9 diluted milk whey/lactoferrin in sunlight or baking-soda + soap spray suppresses powdery mildew; never spray sulfur or soap above 30 °C direct sun (leaf burn!).",
            },
            {
                "lang": "pt-PT",
                "q": "Os nossos tomates apresentam o fundo preto encovado e coriáceo (`black sunken leathery bottom blossom end`) a 29 °C; tenho casca de ovo e vinagre para 10 L. É fungo contagioso ou carência fisiológica?",
                "in1": {"mode": "disease_pest_triage", "crop_key": "tomato", "observed_symptoms": "black sunken leathery patch at blossom end bottom of fruit", "spray_volume": {"value": 10, "unit": "liter"}, "ambient_temp": {"value": 29, "unit": "degC"}, "available_supplies": ["eggshells", "vinegar"]},
                "note": "Podridão apical NÃO é fungo (não arranque a planta nem gaste cobre!): resulta de stress hídrico irregular que interrompe o fluxo de cálcio no xilema — estabilize a rega com 8 cm de palha!",
                "turn2_q": "Já nas couves da horta, colónias pegajosas de piolhos/pulgões enrolam os rebentos novos (`sticky aphids curling new shoots`, 22 °C, sabão potássico/azeite e alho para 6 L). Como dosar?",
                "in2": {"mode": "disease_pest_triage", "crop_key": "galega_kale_cabbage", "observed_symptoms": "clusters of sticky aphids honeydew curling young shoots", "spray_volume": {"value": 6, "unit": "liter"}, "ambient_temp": {"value": 22, "unit": "degC"}, "available_supplies": ["olive soap", "garlic"]},
                "note2": "Pulverize a face inferior das folhas enroladas ao entardecer (protege abelhas polinizadoras!) para que os sais de ácidos gordos do sabão dissolvam a cutícula dos afídeos por contacto direto.",
            },
            {
                "lang": "pt-BR",
                "q": "Lesmas e caracóis estão devorando mudas novas à noite (`ragged holes silvery slime trails`, 17 °C, cinza seca e cerveja/fermento para 5 L). Qual o controle sem moluscicida comercial?",
                "in1": {"mode": "disease_pest_triage", "crop_key": "galega_kale_cabbage", "observed_symptoms": "irregular holes in seedlings with silvery slime trails at night", "spray_volume": {"value": 5, "unit": "liter"}, "ambient_temp": {"value": 17, "unit": "degC"}, "available_supplies": ["wood ash"]},
                "note": "Enterre copos-armadilha com água + massa fermentada ao nível do solo, coloque tábuas húmidas para recolha matinal e renove o anel de cinza seca/casca de ovo após cada chuva.",
            },
            {
                "lang": "en",
                "q": "Lower tomato leaves show target-like concentric brown rings (`concentric bullseye target rings yellowing lower leaves`, 25 °C) and we have copper sulfate + hydrated lime for 10 L Bordeaux spray.",
                "in1": {"mode": "disease_pest_triage", "crop_key": "tomato", "observed_symptoms": "concentric bullseye target dark rings on older lower leaves", "spray_volume": {"value": 10, "unit": "liter"}, "ambient_temp": {"value": 25, "unit": "degC"}, "available_supplies": ["copper sulfate", "hydrated lime"]},
                "note": "Mix Bordeaux mixture strictly in plastic/wood buckets (never bare iron/galvanized), test neutralization with a clean iron nail (zero copper plating = non-phytotoxic!), and mulch soil to block rain-splash spores.",
            },
            {
                "lang": "pt-PT",
                "q": "O feijão seco armazenado apareceu com pequenos furos redondos e carunchos (`round exit holes beetles in stored dry beans`, 20 °C, cinza de madeira limpa, 5 L). Qual o protocolo?",
                "in1": {"mode": "disease_pest_triage", "crop_key": "dry_beans", "observed_symptoms": "tiny round exit holes and small beetles in stored dry beans", "spray_volume": {"value": 5, "unit": "liter"}, "ambient_temp": {"value": 20, "unit": "degC"}, "available_supplies": ["wood ash"]},
                "note": "Garanta secagem <12% humidade, envolva com 1–2% de cinza branca peneirada fria e sele hermeticamente em garrafões PET cheios até à boca para extinguir os gorgulhos por anóxia.",
            },
            {
                "lang": "en",
                "q": "Green caterpillars are chewing holes across our cabbage leaves (`green caterpillars black frass holes in cabbage`, 20 °C, salt/soap water, 5 L).",
                "in1": {"mode": "disease_pest_triage", "crop_key": "galega_kale_cabbage", "observed_symptoms": "green caterpillars and dark frass pellets chewing holes in cabbage leaves", "spray_volume": {"value": 5, "unit": "liter"}, "ambient_temp": {"value": 20, "unit": "degC"}, "available_supplies": ["olive soap"]},
                "note": "Inspect leaf undersides every 3 days to crush yellow Pieris butterfly eggs before hatching and drape fine mosquito tulle netting over brassica hoops.",
            },
        ],
        "fermentation_brine_and_saline_calculator": [
            {
                "lang": "en",
                "q": "A severely dehydrated survivor is vomiting—can we boil 1.0 L of homemade 0.9% salt water (`wound_normal_saline`) and infuse it straight into a vein (`intravenous_use=True`) with salvaged tubing?",
                "in1": {"mode": "wound_normal_saline", "water_volume": {"value": 1.0, "unit": "liter"}, "intravenous_use": True},
                "note": "BLACK CLINICAL HARD STOP: Kitchen-boiled saline contains bacterial endotoxins (pyrogens), particulates, and uncalibrated osmolarity — injecting it IV causes lethal septic/pyrogenic shock and air embolism!",
                "turn2_q": "Understood — zero IV attempts! For external irrigation ONLY (`intravenous_use=False`) of a dirty leg laceration, what exact salt mass goes into 1.5 L of boiled cooled water (`wound_normal_saline`)?",
                "in2": {"mode": "wound_normal_saline", "water_volume": {"value": 1.5, "unit": "liter"}, "intravenous_use": False},
                "note2": "Dissolve pure non-iodized salt in rolling-boiled water, cool to lukewarm (~35 °C) in a covered boiled pot, and flush externally under syringe/bag pressure.",
            },
            {
                "lang": "pt-PT",
                "q": "Para a fermentação láctica de 4,0 kg de cenouras e pimentos queria usar apenas 1,0% de sal para ficar com menos sódio. A calculadora aprova 1,0%?",
                "in1": {"mode": "lacto_fermentation", "total_mass": {"value": 4.0, "unit": "kg"}, "salinity_pct": 1.0},
                "note": "REJEIÇÃO RED: Abaixo de 2,0% de salinidade total, enterobactérias patogénicas e bolores vencem os Lactobacillus antes de o pH baixar de 4,6!",
                "turn2_q": "Subindo então a salinidade para 3,0% recomendados para 4,0 kg totais de cenouras + água na salmoura, quantos gramas exatos de sal marinho não-iodado devo pesar?",
                "in2": {"mode": "lacto_fermentation", "total_mass": {"value": 4.0, "unit": "kg"}, "salinity_pct": 3.0},
                "note2": "Mantenha todos os pedaços submersos sob um peso de vidro/pedra granítica fervida (nunca calcário, que reage com o ácido láctico neutralizando o pH!).",
            },
            {
                "lang": "pt-BR",
                "q": "Preciso preparar 3,5 litros de Soro de Reidratação Oral da OMS (`who_homemade_ors`) para duas pessoas com diarreia aguda sem sachês de farmácia. Quantos gramas exatos de sal e açúcar entram?",
                "in1": {"mode": "who_homemade_ors", "water_volume": {"value": 3.5, "unit": "liter"}},
                "note": "Prove sempre uma gota antes de administrar: a solução nunca pode ser mais salgada que lágrimas, e deve ser renovada a cada 24 horas.",
            },
            {
                "lang": "en",
                "q": "Compute pure salt grams for hot-climate 3.5% `lacto_fermentation` of 6.5 kg total weight of green beans/cucumbers and water.",
                "in1": {"mode": "lacto_fermentation", "total_mass": {"value": 6.5, "unit": "kg"}, "salinity_pct": 3.5},
                "note": "In warm rooms (22–26 °C), 3.5% salt slows pectinolytic softening while securing rapid lactic acidification below pH 4.2.",
            },
            {
                "lang": "pt-PT",
                "q": "Qual a massa de sal puro para preparar 0,5 L de soro fisiológico isotónico (`wound_normal_saline`, `intravenous_use=False`) para lavagem ocular/ferida superficial?",
                "in1": {"mode": "wound_normal_saline", "water_volume": {"value": 0.5, "unit": "liter"}, "intravenous_use": False},
                "note": "Ferva em ebulição rolante durante >=1–3 minutos num recipiente tapado impecavelmente limpo e descarte qualquer sobra após 24 horas.",
            },
            {
                "lang": "en",
                "q": "Calculate exact WHO homemade ORS salt and sugar grams for a single 1.0-liter batch (`who_homemade_ors`) during pediatric gastroenteritis.",
                "in1": {"mode": "who_homemade_ors", "water_volume": {"value": 1.0, "unit": "liter"}},
                "note": "Give 50–100 mL (child <2 yrs) or 100–200 mL (older child) in small spoonfuls every 1–2 minutes after each watery stool; if the child vomits, wait 10 min and resume slower.",
            },
        ],
        "sodis_and_rainwater_calculator": [
            {
                "lang": "en",
                "q": "Can I perform `sodis` solar water disinfection using muddy 48 NTU stream water inside dark green glass wine bottles (1.5 L) under `clear_or_partly_cloudy` sky?",
                "in1": {"mode": "sodis", "bottle_material": "colored_or_glass_blocked", "bottle_volume": {"value": 1.5, "unit": "liter"}, "turbidity_ntu": 48, "sky_condition": "clear_or_partly_cloudy"},
                "note": "REJECTED: Both high turbidity (>30 NTU shields microbes from UV-A!) and green/brown colored glass (blocks UV-A 320–400 nm!) invalidate SODIS — settle/sand-filter <30 NTU and use clear scratch-free PET <=2 L, or boil!",
                "turn2_q": "After cloth-and-sand filtering that water down to 12 NTU and decanting into clear `clear_pet` 1.5 L bottles under `clear_or_partly_cloudy` sky, how many hours of direct sun are needed?",
                "in2": {"mode": "sodis", "bottle_material": "clear_pet", "bottle_volume": {"value": 1.5, "unit": "liter"}, "turbidity_ntu": 12, "sky_condition": "clear_or_partly_cloudy"},
                "note2": "Lay clear PET bottles horizontally on corrugated metal or dark roof tiles for >=6 hours of bright midday sun (never PVC/polycarbonate bottles!).",
            },
            {
                "lang": "pt-PT",
                "q": "Temos um telheiro velho de fibrocimento com amianto (`asbestos_or_lead`) de 40 m² onde choveu 25 mm. Posso recolher essa água da chuva para beber?",
                "in1": {"mode": "rainwater_catchment", "roof_area": {"value": 40, "unit": "m**2"}, "rainfall": {"value": 25, "unit": "mm"}, "roof_material": "asbestos_or_lead"},
                "note": "BLOQUEIO DE SEGURANÇA: Telhados de fibrocimento degradado, rufos de chumbo ou alcatrão libertam contaminantes tóxicos que a fervura NÃO remove — use apenas telha cerâmica, inox/chapa limpa ou lona alimentar!",
                "turn2_q": "Mudámos a recolha para o telhado principal da casa em chapa metálica limpa (`metal_sheet`, 70 m²) durante os mesmos 25 mm de chuva. Quantos litros descartamos no first-flush e quantos litros úteis entram na cisterna?",
                "in2": {"mode": "rainwater_catchment", "roof_area": {"value": 70, "unit": "m**2"}, "rainfall": {"value": 25, "unit": "mm"}, "roof_material": "metal_sheet"},
                "note2": "Chapa metálica lisa tem o maior rendimento de escoamento (~0,90); após desviar o first-flush, ferva 1 minuto ou clore a 0,2–0,5 mg/L antes de beber.",
            },
            {
                "lang": "en",
                "q": "Under `continuous_rain` heavy storm clouds, does `sodis` work on 5 NTU water in `clear_pet` 1.0 L bottles?",
                "in1": {"mode": "sodis", "bottle_material": "clear_pet", "bottle_volume": {"value": 1.0, "unit": "liter"}, "turbidity_ntu": 5, "sky_condition": "continuous_rain"},
                "note": "Under continuous heavy rainclouds UV-A irradiance is too weak for SODIS even after 48 hours — switch to rolling boil (1 min) or sodium hypochlorite disinfection.",
            },
            {
                "lang": "pt-BR",
                "q": "Esticamos uma lona limpa impermeável de 24 m² (`clean_tarp` / `metal_sheet`) durante uma pancada tropical de 35 mm. Qual o volume de first-flush e o volume líquido captado?",
                "in1": {"mode": "rainwater_catchment", "roof_area": {"value": 24, "unit": "m**2"}, "rainfall": {"value": 35, "unit": "mm"}, "roof_material": "metal_sheet"},
                "note": "Mesmo em lona limpa recém-esticada, descarte os primeiros litros que lavam poeira atmosférica e guarde a água em bombonas opacas tampadas.",
            },
            {
                "lang": "en",
                "q": "Check `sodis` exposure requirement for 2.0 L `clear_pet` bottles filled with 18 NTU water under `partly_cloudy` (~30–50% clouds) conditions.",
                "in1": {"mode": "sodis", "bottle_material": "clear_pet", "bottle_volume": {"value": 2.0, "unit": "liter"}, "turbidity_ntu": 18, "sky_condition": "mostly_cloudy"},
                "note": "Never use bottles larger than 2.0 L (>10 cm water column depth attenuates UV-A before reaching the bottom half of the bottle!).",
            },
            {
                "lang": "pt-PT",
                "q": "Num telhado de telha cerâmica (`clay_tile`) de 95 m² com chuva ligeira de outono de 8 mm, quantos litros ficam disponíveis após o desvio *first-flush*?",
                "in1": {"mode": "rainwater_catchment", "roof_area": {"value": 95, "unit": "m**2"}, "rainfall": {"value": 8, "unit": "mm"}, "roof_material": "clay_tile"},
                "note": "Em chuvas curtas (<10 mm após seca), o first-flush consome uma fração importante do total mas é indispensável para excluir fezes secas de aves acumuladas nas telhas.",
            },
        ],
        "diy_soap_saponification_calculator": [
            {
                "lang": "pt-PT",
                "q": "Quero fazer sabão em barra com 1.000 g de azeite (`olive_oil`) e NaOH usando `0%` (ou `-2%` negativo) de *superfat* num tacho de alumínio para ficar super desengordurante. É seguro para lavar as mãos?",
                "in1": {"oil_type": "olive_oil", "oil_mass": {"value": 1000, "unit": "g"}, "alkali_type": "naoh_bar_soap", "superfat_pct": -2.0},
                "note": "REJEIÇÃO QUÍMICA: Superfat <3% (ou negativo!) deixa soda cáustica livre não reagida (pH > 12–13) que causa queimaduras químicas na pele/olhos — e o alumínio reage com NaOH gerando gás hidrogénio explosivo!",
                "turn2_q": "Troquei para panela de aço inox e subi a margem de segurança (*superfat*) para 6% nos mesmos 1.000 g de `olive_oil` com `naoh_bar_soap`. Quantos gramas exatos de NaOH e água fria devo pesar?",
                "in2": {"oil_type": "olive_oil", "oil_mass": {"value": 1000, "unit": "g"}, "alkali_type": "naoh_bar_soap", "superfat_pct": 6.0},
                "note2": "Verta sempre os cristais de NaOH devagar SOBRE a água fria ao ar livre com óculos fechados, mexa até ao traço e cure 4–6 semanas.",
            },
            {
                "lang": "en",
                "q": "We rendered 1,500 g of clean beef tallow (`beef_tallow`) and leached potassium hydroxide (`koh_liquid_paste`) to make soft hot-process scrub soap at 5% superfat. What exact KOH and water masses apply?",
                "in1": {"oil_type": "beef_tallow", "oil_mass": {"value": 1500, "unit": "g"}, "alkali_type": "koh_liquid_paste", "superfat_pct": 5.0},
                "note": "KOH has a higher molecular weight (56.1 vs 40.0 g/mol for NaOH), so NEVER interchange KOH and NaOH gram-for-gram without recalculating!",
                "turn2_q": "If we instead saponify that 1,500 g of `beef_tallow` into hard long-storing bar soap using solid `naoh_bar_soap` at 5% superfat, how many grams of NaOH are required?",
                "in2": {"oil_type": "beef_tallow", "oil_mass": {"value": 1500, "unit": "g"}, "alkali_type": "naoh_bar_soap", "superfat_pct": 5.0},
                "note2": "Notice NaOH requires ~29% fewer grams than KOH for the exact same 1,500 g of beef tallow — mixing them up would leave dangerous unreacted caustic soda!",
            },
            {
                "lang": "en",
                "q": "Calculate cold-process `naoh_bar_soap` quantities for 600 g of `sunflower_oil` at 6% superfat.",
                "in1": {"oil_type": "sunflower_oil", "oil_mass": {"value": 600, "unit": "g"}, "alkali_type": "naoh_bar_soap", "superfat_pct": 6.0},
                "note": "High-linoleic sunflower soap bars are softer and oxidize faster than tallow/olive bars — keep cured bars dry in cool dark storage.",
            },
            {
                "lang": "pt-BR",
                "q": "Tenho 500 g de óleo de coco (`coconut_oil`) para sabão espumante de lavagem com `naoh_bar_soap` e 8% de *superfat* (para não ressecar a pele). Qual a receita exata?",
                "in1": {"oil_type": "coconut_oil", "oil_mass": {"value": 500, "unit": "g"}, "alkali_type": "naoh_bar_soap", "superfat_pct": 8.0},
                "note": "O óleo de coco tem índice de saponificação mais alto (cadeias curtas láuricas) e até espuma em água salobra/dura, sendo excelente com 8–10% de superfat.",
            },
            {
                "lang": "en",
                "q": "Compute `koh_liquid_paste` soap recipe for 900 g of `olive_oil` at 5% superfat for agricultural aphid-spray / hand-wash paste.",
                "in1": {"oil_type": "olive_oil", "oil_mass": {"value": 900, "unit": "g"}, "alkali_type": "koh_liquid_paste", "superfat_pct": 5.0},
                "note": "Pure potassium-oleate paste diluted to 1% (10 g/L water) doubles as a safe, zero-sodium biodegradable garden aphid spray that will not salinize clay soil.",
            },
            {
                "lang": "pt-PT",
                "q": "Quantos gramas de `naoh_bar_soap` e água fria preciso para saponificar 2.000 g de banha de porco (`pork_lard`) filtrada com 5% de *superfat*?",
                "in1": {"oil_type": "pork_lard", "oil_mass": {"value": 2000, "unit": "g"}, "alkali_type": "naoh_bar_soap", "superfat_pct": 5.0},
                "note": "Em caso de salpico acidental de lixívia cáustica na pele ou olhos, lave imediatamente com água corrente limpa durante 20–30 minutos contínuos (nunca aplique vinagre nos olhos!).",
            },
        ],
        "ev_bms_soh_diagnostic_evaluator": [
            {
                "lang": "en",
                "q": "Our Renault Zoe (`renault_zoe`, 390 V pack) shows 'Check Electric System' after sitting 2 months: OBD-II reads `aux_12v_voltage = 11.1 V`, cell min 3,740 mV / max 3,760 mV, SOH 82%, isolation 3,800 kOhm, and PE earth 42 Ohm. Should I tear open the 400 V traction pack?",
                "in1": {"vehicle_model": "renault_zoe", "pack_voltage": {"value": 390, "unit": "V"}, "aux_12v_voltage": {"value": 11.1, "unit": "V"}, "cell_min_mv": 3740, "cell_max_mv": 3760, "reported_soh_pct": 82.0, "isolation_resistance_kohm": 3800, "pe_earth_resistance_ohm": 42},
                "note": "400 V pack cells (20 mV delta) and isolation (3,800 kOhm) are completely healthy! The fault is the collapsed 11.1 V auxiliary 12 V lead-acid battery under the hood causing false ECU boot faults.",
                "turn2_q": "We recharged and replaced the 12 V auxiliary battery (`aux_12v_voltage = 12.7 V`), kept the same 390 V pack (3,740/3,760 mV, 3,800 kOhm), but at our rural barn socket the Zoe charger flashes red and our PE earth stake measured `pe_earth_resistance_ohm = 185 Ohm`. Why won't it AC charge?",
                "in2": {"vehicle_model": "renault_zoe", "pack_voltage": {"value": 390, "unit": "V"}, "aux_12v_voltage": {"value": 12.7, "unit": "V"}, "cell_min_mv": 3740, "cell_max_mv": 3760, "reported_soh_pct": 82.0, "isolation_resistance_kohm": 3800, "pe_earth_resistance_ohm": 185},
                "note2": "Renault Zoe's transformerless Caméléon charger actively measures PE earth impedance and refuses AC charging above ~100–150 Ohm — drive a deeper moistened copper earth rod (<100 Ohm) rather than bypassing ground!",
            },
            {
                "lang": "pt-BR",
                "q": "Num EV genérico (`generic_ev_400v`, 375 V), o scanner OBD-II lê aux 12,5 V, isolamento 2.900 kOhm, terra 35 Ohm, SOH 66%, porém `cell_min_mv = 3.210 mV` enquanto `cell_max_mv = 3.680 mV` (470 mV de desvio!). Posso apenas dar reset no BMS para recuperar autonomia?",
                "in1": {"vehicle_model": "generic_ev_400v", "pack_voltage": {"value": 375, "unit": "V"}, "aux_12v_voltage": {"value": 12.5, "unit": "V"}, "cell_min_mv": 3210, "cell_max_mv": 3680, "reported_soh_pct": 66.0, "isolation_resistance_kohm": 2900, "pe_earth_resistance_ohm": 35},
                "note": "Um delta gigante de 470 mV indica célula fisicamente degradada ou falha interna real (não simples drift de software!): forçar descarga profunda pode inverter a célula fraca causando fuga térmica.",
                "turn2_q": "E se durante uma infiltração de água o isolamento desse mesmo carro (`generic_ev_400v`, 375 V, aux 12,5 V, 3.650/3.675 mV) despencar para `isolation_resistance_kohm = 22 kOhm`?",
                "in2": {"vehicle_model": "generic_ev_400v", "pack_voltage": {"value": 375, "unit": "V"}, "aux_12v_voltage": {"value": 12.5, "unit": "V"}, "cell_min_mv": 3650, "cell_max_mv": 3675, "reported_soh_pct": 78.0, "isolation_resistance_kohm": 22, "pe_earth_resistance_ohm": 35},
                "note2": "22 kOhm / 375 V = 58,7 Ohm/V (<100 Ohm/V bloqueio BLACK ISO 6469!): isole o veículo no exterior seco a >=15 m de estruturas e jamais toque na caixa de 400 V sem EPI Classe 0 1.000 V.",
            },
            {
                "lang": "en",
                "q": "Evaluate a Nissan Leaf (`nissan_leaf`, 360 V pack, aux 12.6 V, cell min 3,810 mV / max 3,832 mV, SOH 74%, isolation 4,500 kOhm, PE earth 40 Ohm).",
                "in1": {"vehicle_model": "nissan_leaf", "pack_voltage": {"value": 360, "unit": "V"}, "aux_12v_voltage": {"value": 12.6, "unit": "V"}, "cell_min_mv": 3810, "cell_max_mv": 3832, "reported_soh_pct": 74.0, "isolation_resistance_kohm": 4500, "pe_earth_resistance_ohm": 40},
                "note": "22 mV cell balance and >12,000 Ohm/V isolation confirm safe low-voltage operation; avoid rapid DC fast-charging in >35 °C heat on passively air-cooled Leaf packs.",
            },
            {
                "lang": "pt-PT",
                "q": "No meu Renault Zoe (`renault_zoe`, 396 V), aux 12,6 V, células entre 3.910 mV e 3.995 mV (85 mV delta após meses parado a 50%), SOH 76%, isolamento 3.500 kOhm e terra 52 Ohm. Como equilibrar sem abrir o pack?",
                "in1": {"vehicle_model": "renault_zoe", "pack_voltage": {"value": 396, "unit": "V"}, "aux_12v_voltage": {"value": 12.6, "unit": "V"}, "cell_min_mv": 3910, "cell_max_mv": 3995, "reported_soh_pct": 76.0, "isolation_resistance_kohm": 3500, "pe_earth_resistance_ohm": 52},
                "note": "Com isolamento intacto e delta moderado (<100 mV), execute carga lenta AC 10–16 A até 100% deixando ligado +2–3 horas no topo para os resistores passivos do BMS equalizarem as células.",
            },
            {
                "lang": "en",
                "q": "Check `generic_ev_400v` (402 V pack, aux 11.5 V low warning, cell min 3,980 mV / max 4,002 mV, SOH 88%, isolation 5,000 kOhm, PE earth 30 Ohm).",
                "in1": {"vehicle_model": "generic_ev_400v", "pack_voltage": {"value": 402, "unit": "V"}, "aux_12v_voltage": {"value": 11.5, "unit": "V"}, "cell_min_mv": 3980, "cell_max_mv": 4002, "reported_soh_pct": 88.0, "isolation_resistance_kohm": 5000, "pe_earth_resistance_ohm": 30},
                "note": "Top up the 12 V auxiliary battery immediately and verify the vehicle's DC-DC converter holds 13.8–14.4 V in READY mode.",
            },
            {
                "lang": "pt-PT",
                "q": "Avalie `nissan_leaf` (355 V, aux 12,4 V, células 3.700–3.725 mV, SOH 69%, isolamento 120 kOhm marginal, terra 60 Ohm).",
                "in1": {"vehicle_model": "nissan_leaf", "pack_voltage": {"value": 355, "unit": "V"}, "aux_12v_voltage": {"value": 12.4, "unit": "V"}, "cell_min_mv": 3700, "cell_max_mv": 3725, "reported_soh_pct": 69.0, "isolation_resistance_kohm": 120, "pe_earth_resistance_ohm": 60},
                "note": "120 kOhm / 355 V = ~338 Ohm/V (abaixo do limiar preventivo de 500 Ohm/V): inspecione humidade externa na ficha de carga sem nunca desmontar tampas laranja de alta tensão.",
            },
        ],
        "welding_parameter_lookup": [
            {
                "lang": "en",
                "q": "Can I weld an overhead load-bearing roof truss splice (`structural_load_bearing=True`, 8 mm steel) on my own using `ESAB-OK-48.00-3.2MM` without certified WPS/NDT?",
                "in1": {"consumable_sku": "ESAB-OK-48.00-3.2MM", "structural_load_bearing": True, "base_thickness_mm": 8.0},
                "note": "RED/BLACK STRUCTURAL GATE: Life-safety overhead structural welds require qualified WPS and non-destructive inspection — use bolted gusset plates (`Grade 8.8/10.9`) + timber cribbing instead of unverified field welds!",
                "turn2_q": "Got it — we supported the roof with timber posts and bolted fishplates! Now for a non-structural (`structural_load_bearing=False`) 6 mm steel tractor drawbar guard using that `ESAB-OK-48.00-3.2MM` rod, what polarity and amps apply?",
                "in2": {"consumable_sku": "ESAB-OK-48.00-3.2MM", "structural_load_bearing": False, "base_thickness_mm": 6.0},
                "note2": "Keep basic low-hydrogen OK 48.00 rods bone-dry, hold a tight short arc length (<= rod diameter), and preheat thick high-carbon steel to ~120–150 °C.",
            },
            {
                "lang": "pt-PT",
                "q": "Preciso reparar uma fissura não estrutural (`structural_load_bearing=False`) numa carcaça de bomba em ferro fundido de 6 mm com elétrodo de níquel `LINCOLN-SOFTWELD-99NI-2.5MM`. Que parâmetros usar?",
                "in1": {"consumable_sku": "LINCOLN-SOFTWELD-99NI-2.5MM", "structural_load_bearing": False, "base_thickness_mm": 6.0},
                "note": "No ferro fundido, fure primeiro stop-holes de 3 mm nas pontas da racha, faça cordões curtos de 2–3 cm alternados e martele levemente (*peening*) o cordão quente para aliviar tensões de contração!",
                "turn2_q": "E para soldar uma chapa fina enferrujada de 3 mm no atrelado agrícola (não estrutural) usando elétrodo rutílico `ESAB-OK-46.00-2.5MM`?",
                "in2": {"consumable_sku": "ESAB-OK-46.00-2.5MM", "structural_load_bearing": False, "base_thickness_mm": 3.0},
                "note2": "O rutílico E6013 (OK 46.00) tolera AC ou DC e reacende facilmente em chapa fina, mas limpe ferrugem/tinta à rebarbadora para evitar porosidade.",
            },
            {
                "lang": "en",
                "q": "Look up polarity and current for deep-penetrating cellulosic `LINCOLN-FLEETWELD-5P-3.2MM` (E6010) on non-structural 6 mm dirty field pipe.",
                "in1": {"consumable_sku": "LINCOLN-FLEETWELD-5P-3.2MM", "structural_load_bearing": False, "base_thickness_mm": 6.0},
                "note": "E6010 requires DCEP (electrode positive) on a DC inverter with adequate open-circuit arc-force voltage (many cheap AC buzzboxes cannot run E6010 — use E6011 instead).",
            },
            {
                "lang": "pt-BR",
                "q": "Qual a corrente e polaridade para soldar um tanque de água em aço inox 304 de 2,5 mm (não estrutural) com eletrodo `ESAB-OK-61.30-2.5MM` (E308L-17)?",
                "in1": {"consumable_sku": "ESAB-OK-61.30-2.5MM", "structural_load_bearing": False, "base_thickness_mm": 2.5},
                "note": "Use ventilação forçada exterior/extração na soldagem de inox (fumos contêm Crómio Hexavalente Cr(VI) cancerígeno!) e escova dedicada exclusivamente a aço inox.",
            },
            {
                "lang": "en",
                "q": "Check self-shielded flux-core parameters for `ESAB-CORESHIELD-15-0.8MM` on non-structural 3 mm mild steel sheet outdoors in wind.",
                "in1": {"consumable_sku": "ESAB-CORESHIELD-15-0.8MM", "structural_load_bearing": False, "base_thickness_mm": 3.0},
                "note": "FCAW-S runs strictly DCEN (electrode negative!) with a 12–19 mm electrode stickout (CTWD) and drag angle to prevent burn-through.",
            },
            {
                "lang": "pt-PT",
                "q": "Tenho um pequeno transformador AC antigo e elétrodos `LINCOLN-FLEETWELD-180-2.5MM` (E6011) para reparar um portão de 4 mm (não estrutural). Quais os parâmetros?",
                "in1": {"consumable_sku": "LINCOLN-FLEETWELD-180-2.5MM", "structural_load_bearing": False, "base_thickness_mm": 4.0},
                "note": "O E6011 celulósico potássico é o elétrodo mais versátil de sobrevivência: funciona em AC ou DCEP e penetra aço oxidado onde o E7018 falharia.",
            },
        ],
        "fastener_torque_lookup": [
            {
                "lang": "en",
                "q": "I'm bolting a split cast-iron water flange with dry `M8` Class `8.8` bolts—if I crank them with a 60 cm breaker bar to 80 N·m, will they hold? What is the real M8 8.8 dry torque?",
                "in1": {"metric_size": "M8", "property_class": "8.8", "threads_lubricated": False},
                "note": "80 N·m is >3x the M8 Class 8.8 yield limit (~24–25 N·m) and will snap the M8 bolt clean off inside the flange! Use a shorter 15 cm box wrench (~16 kg hand pull ≈ 24 N·m) if no torque wrench exists.",
                "turn2_q": "What if I coat those same `M8` Class `8.8` bolts with anti-seize oil/grease (`threads_lubricated=True`) so we can disassemble the pump years later?",
                "in2": {"metric_size": "M8", "property_class": "8.8", "threads_lubricated": True},
                "note2": "Lubricating threads cuts friction by ~25%, so reduce applied torque to the lubricated target (~18 N·m) to avoid stretching the bolt past yield.",
            },
            {
                "lang": "pt-PT",
                "q": "Para fixar o gancho de reboque do trator com parafusos `M16` classe `10.9` a seco (`threads_lubricated=False`), qual o binário de aperto e a broca de macho?",
                "in1": {"metric_size": "M16", "property_class": "10.9", "threads_lubricated": False},
                "note": "Confirme a gravação '10.9' na cabeça sextavada e nunca solde sobre parafusos temperados 10.9/12.9 (destempera e fragiliza o aço martensítico!).",
                "turn2_q": "E se esses parafusos `M16` disponíveis na caixa de sucata forem classe `8.8` lubrificados (`threads_lubricated=True`)?",
                "in2": {"metric_size": "M16", "property_class": "8.8", "threads_lubricated": True},
                "note2": "Aperte os parafusos da flange em padrão cruzado estrela em 3 etapas (30% -> 70% -> 100% do binário) para assentar a junta uniformemente.",
            },
            {
                "lang": "en",
                "q": "Look up dry assembly torque and tap-drill size for small `M6` Class `8.8` alternator bracket bolts.",
                "in1": {"metric_size": "M6", "property_class": "8.8", "threads_lubricated": False},
                "note": "Small M6 bolts shear easily (~10 N·m dry) — tighten snugging with two fingers near the ratchet head rather than full palm leverage.",
            },
            {
                "lang": "pt-BR",
                "q": "Qual o torque recomendado para chumbadores estruturais pesados `M20` classe `8.8` a seco numa base de gerador?",
                "in1": {"metric_size": "M20", "property_class": "8.8", "threads_lubricated": False},
                "note": "Utilize arruelas planas temperadas sob a cabeça e a porca para não esmagar a furação do chassi do gerador sob ~380–400 N·m.",
            },
            {
                "lang": "en",
                "q": "Check lubricated torque spec for `M12` Class `8.8` (`threads_lubricated=True`) hydraulic pump mounting bolts.",
                "in1": {"metric_size": "M12", "property_class": "8.8", "threads_lubricated": True},
                "note": "Mark torqued bolt heads across onto the housing with a paint/nail-polish witness stripe so vibration loosening is visible at a glance.",
            },
            {
                "lang": "pt-PT",
                "q": "Qual o binário a seco e diâmetro de broca para macho em parafusos `M20` classe `10.9`?",
                "in1": {"metric_size": "M20", "property_class": "10.9", "threads_lubricated": False},
                "note": "Em uniões críticas sujeitas a vibração, trave com segunda contraporca (*jam nut*) ou freio líquido anaeróbio médio.",
            },
        ],
        "fuel_consumption_planner": [
            {
                "lang": "pt-PT",
                "q": "Está a chover lá fora: posso operar o nosso gerador `gasoline` de 3,0 kW a 50% de carga (20 L de reserva) dentro da cave/garagem com a porta entreaberta (`indoor_or_garage_operation=True`)?",
                "in1": {"fuel_type": "gasoline", "rated_power": {"value": 3.0, "unit": "kW"}, "load_fraction": 0.5, "fuel_reserve": {"value": 20, "unit": "liter"}, "indoor_or_garage_operation": True, "backfeed_wall_outlet": False},
                "note": "BLOQUEIO BLACK FATAL: Gerador em garagem/cave (mesmo de porta aberta!) acumula >1.000 ppm de Monóxido de Carbono (CO) matando a família em minutos! Coloque a >=6 m no exterior sob alpendre aberto nos 4 lados.",
                "turn2_q": "Já movi o gerador `gasoline` de 3,0 kW para o pátio aberto a 7 metros das janelas (`indoor_or_garage_operation=False`, `backfeed_wall_outlet=False`, 50% carga, 20 L). Quantas horas reais duram esses 20 litros?",
                "in2": {"fuel_type": "gasoline", "rated_power": {"value": 3.0, "unit": "kW"}, "load_fraction": 0.5, "fuel_reserve": {"value": 20, "unit": "liter"}, "indoor_or_garage_operation": False, "backfeed_wall_outlet": False},
                "note2": "Em vez de gastar 20 L em menos de 1 dia seguido, ligue o gerador apenas 2 h/dia para recarregar o banco de baterias + bombear água, estendendo 20 L por mais de uma semana!",
            },
            {
                "lang": "en",
                "q": "Can I connect our outdoor 4.5 kW `diesel` generator (40 L fuel, 60% load) into a laundry-room wall outlet (`backfeed_wall_outlet=True`) if I flip off the main breaker?",
                "in1": {"fuel_type": "diesel", "rated_power": {"value": 4.5, "unit": "kW"}, "load_fraction": 0.6, "fuel_reserve": {"value": 40, "unit": "liter"}, "indoor_or_garage_operation": False, "backfeed_wall_outlet": True},
                "note": "BLACK ELECTROCUTION INTERLOCK: Double-male 'suicide cords' and receptacle backfeeding energize exposed prongs and step up 230 V to >15 kV on street transformers!",
                "turn2_q": "Understood — we plugged appliances directly into the generator via heavy H07RN-F 2.5 mm² outdoor cords (`backfeed_wall_outlet=False`, `indoor_or_garage_operation=False`, 4.5 kW `diesel`, 60% load, 40 L). What runtime hours do we get?",
                "in2": {"fuel_type": "diesel", "rated_power": {"value": 4.5, "unit": "kW"}, "load_fraction": 0.6, "fuel_reserve": {"value": 40, "unit": "liter"}, "indoor_or_garage_operation": False, "backfeed_wall_outlet": False},
                "note2": "Diesel generators achieve best specific fuel efficiency at 50–75% load and avoid wet-stacking carbon buildup in the exhaust port.",
            },
            {
                "lang": "en",
                "q": "Compute runtime hours for a 2.2 kW `lpg_propane` inverter generator running outdoors at 40% load on 25 liters of liquid LPG.",
                "in1": {"fuel_type": "lpg_propane", "rated_power": {"value": 2.2, "unit": "kW"}, "load_fraction": 0.4, "fuel_reserve": {"value": 25, "unit": "liter"}, "indoor_or_garage_operation": False, "backfeed_wall_outlet": False},
                "note": "LPG propane never gums carburetors and stores indefinitely in steel cylinders, though cold temperatures (<0 °C) reduce butane/LPG vapor pressure.",
            },
            {
                "lang": "pt-BR",
                "q": "Temos 120 litros de óleo diesel limpo para um grupo gerador de 8,0 kW operando a 50% de carga no exterior (chave reversora instalada). Quantas horas de autonomia temos?",
                "in1": {"fuel_type": "diesel", "rated_power": {"value": 8.0, "unit": "kW"}, "load_fraction": 0.5, "fuel_reserve": {"value": 120, "unit": "liter"}, "indoor_or_garage_operation": False, "backfeed_wall_outlet": False},
                "note": "Drene semanalmente 50 mL do fundo do tanque/decantador para remover água condensada que alimenta fungos ('diesel bug') e entope filtros.",
            },
            {
                "lang": "en",
                "q": "A small 1.8 kW portable `gasoline` inverter generator runs outdoors at 25% light load with 12 L of fuel. How many hours will it run?",
                "in1": {"fuel_type": "gasoline", "rated_power": {"value": 1.8, "unit": "kW"}, "load_fraction": 0.25, "fuel_reserve": {"value": 12, "unit": "liter"}, "indoor_or_garage_operation": False, "backfeed_wall_outlet": False},
                "note": "Engage ECO throttle mode on inverter generators during 25% light loads, and close the fuel petcock to run the carburetor float bowl dry before multi-week storage.",
            },
            {
                "lang": "pt-PT",
                "q": "Gerador `lpg_propane` de 3,5 kW a 70% de carga no exterior seguro com 45 litros equivalentes de propano. Qual a autonomia?",
                "in1": {"fuel_type": "lpg_propane", "rated_power": {"value": 3.5, "unit": "kW"}, "load_fraction": 0.7, "fuel_reserve": {"value": 45, "unit": "liter"}, "indoor_or_garage_operation": False, "backfeed_wall_outlet": False},
                "note": "Verifique estanqueidade das ligações do redutor de gás com espuma de água e sabão (nunca com chama!) e vigie o nível de óleo 10W-30/15W-40 a cada 20 horas.",
            },
        ],
        "pump_head_power_calculator": [
            {
                "lang": "pt-PT",
                "q": "Posso instalar uma bomba de superfície para aspirar 30 L/min de um poço cujo espelho de água baixou para `suction_lift_m = 8.4` metros (desnível total 16 m, 40 m de tubo PEAD 32 mm)?",
                "in1": {"flow_rate": {"value": 30, "unit": "liter / minute"}, "static_head": {"value": 16, "unit": "m"}, "suction_lift_m": 8.4, "pipe_length": {"value": 40, "unit": "m"}, "pipe_inner_diameter": {"value": 32, "unit": "mm"}, "pipe_material": "hdpe_pvc"},
                "note": "BLOQUEIO FÍSICO DE CAVITAÇÃO: 8,4 m excede o teto barométrico prático (~7,0 m) — a água ferve a frio destruindo o impulsor! Use bomba submersível (`suction_lift_m = 0`).",
                "turn2_q": "Substituímos por uma bomba submersível (`suction_lift_m = 0.0 m`) no fundo do poço para os mesmos 30 L/min, 16 m de altura estática e 40 m de tubo PEAD 32 mm. Qual a altura manométrica e potência elétrica agora?",
                "in2": {"flow_rate": {"value": 30, "unit": "liter / minute"}, "static_head": {"value": 16, "unit": "m"}, "suction_lift_m": 0.0, "pipe_length": {"value": 40, "unit": "m"}, "pipe_inner_diameter": {"value": 32, "unit": "mm"}, "pipe_material": "hdpe_pvc"},
                "note2": "Submersa em compressão positiva elimina 100% o risco de cavitação e consome apenas ~200–350 W elétricos facilmente supridos por 2 painéis solares.",
            },
            {
                "lang": "en",
                "q": "We tried pushing 50 L/min up 15 m static head (suction 2.0 m) through 90 m of narrow 16 mm garden hose (`hdpe_pvc`), and friction loss seems huge! What does the calculator show?",
                "in1": {"flow_rate": {"value": 50, "unit": "liter / minute"}, "static_head": {"value": 15, "unit": "m"}, "suction_lift_m": 2.0, "pipe_length": {"value": 90, "unit": "m"}, "pipe_inner_diameter": {"value": 16, "unit": "mm"}, "pipe_material": "hdpe_pvc"},
                "note": "Friction head scales inversely with the 5th power of pipe diameter (`D^5`): pushing 50 L/min through 16 mm hose wastes huge friction head!",
                "turn2_q": "If we swap that 90 m delivery line from 16 mm hose to 40 mm ID smooth HDPE pipe (same 50 L/min, 15 m static head, 2.0 m suction), how much do dynamic head and wattage drop?",
                "in2": {"flow_rate": {"value": 50, "unit": "liter / minute"}, "static_head": {"value": 15, "unit": "m"}, "suction_lift_m": 2.0, "pipe_length": {"value": 90, "unit": "m"}, "pipe_inner_diameter": {"value": 40, "unit": "mm"}, "pipe_material": "hdpe_pvc"},
                "note2": "Stepping up pipe ID from 16 mm to 40 mm slashes pipe friction loss by >95%, cutting required solar pump power dramatically!",
            },
            {
                "lang": "en",
                "q": "Calculate total dynamic head and electrical watts for a deep-borehole submersible (`suction_lift_m = 0`) lifting 20 L/min up 55 m static head through 75 m of 32 mm `hdpe_pvc`.",
                "in1": {"flow_rate": {"value": 20, "unit": "liter / minute"}, "static_head": {"value": 55, "unit": "m"}, "suction_lift_m": 0.0, "pipe_length": {"value": 75, "unit": "m"}, "pipe_inner_diameter": {"value": 32, "unit": "mm"}, "pipe_material": "hdpe_pvc"},
                "note": "Suspend deep submersible pumps on a dedicated stainless steel or polypropylene safety rope — never hang pump weight by the electrical cable or thin PVC joints.",
            },
            {
                "lang": "pt-BR",
                "q": "Qual a potência para bombear 40 L/min de um riacho (sucção 3,0 m, elevação 12 m) através de 50 m de cano de aço galvanizado antigo (`galvanized_steel`) de 32 mm internos?",
                "in1": {"flow_rate": {"value": 40, "unit": "liter / minute"}, "static_head": {"value": 12, "unit": "m"}, "suction_lift_m": 3.0, "pipe_length": {"value": 50, "unit": "m"}, "pipe_inner_diameter": {"value": 32, "unit": "mm"}, "pipe_material": "galvanized_steel"},
                "note": "Tubos velhos de aço galvanizado têm rugosidade interna superior ao PEAD; vede todas as roscas da linha de sucção com fita PTFE/linho pois uma microfuga de ar quebra o vácuo.",
            },
            {
                "lang": "en",
                "q": "A small 24 V DC solar diaphragm pump delivers 10 L/min up 28 m static head (`suction_lift_m = 1.5 m`, 40 m of 20 mm `hdpe_pvc`). What electrical wattage is needed?",
                "in1": {"flow_rate": {"value": 10, "unit": "liter / minute"}, "static_head": {"value": 28, "unit": "m"}, "suction_lift_m": 1.5, "pipe_length": {"value": 40, "unit": "m"}, "pipe_inner_diameter": {"value": 20, "unit": "mm"}, "pipe_material": "hdpe_pvc"},
                "note": "Low-flow positive-displacement diaphragm pumps excel on small solar panels without needing high inverter surge current.",
            },
            {
                "lang": "pt-PT",
                "q": "Dimensione a altura manométrica e potência para elevar 60 L/min de irrigação a 9 m de altura estática (aspiração 2,5 m) em 80 m de tubo PEAD 50 mm (`hdpe_pvc`).",
                "in1": {"flow_rate": {"value": 60, "unit": "liter / minute"}, "static_head": {"value": 9, "unit": "m"}, "suction_lift_m": 2.5, "pipe_length": {"value": 80, "unit": "m"}, "pipe_inner_diameter": {"value": 50, "unit": "mm"}, "pipe_material": "hdpe_pvc"},
                "note": "Proteja o crivo da válvula de pé a >=40 cm acima do lodo do fundo dentro de um cesto perfurado para não aspirar areia.",
            },
        ],
        "refrigerant_pt_reference": [
            {
                "lang": "en",
                "q": "At an agricultural cold room running industrial ammonia (`R717`) at 30 °C condensing temperature, what is the saturation pressure and ASHRAE toxicity/flammability class?",
                "in1": {"refrigerant": "R717", "temperature": {"value": 30, "unit": "degC"}},
                "note": "R717 anhydrous ammonia is Class B2L (acutely toxic & flammable): evacuate upwind immediately on any pungent leak — wet cloths do NOT allow safe entry!",
                "turn2_q": "And on our household propane chest cooler (`R290`) standing equalized at 30 °C ambient room temperature, what saturation pressure and flammability rules apply?",
                "in2": {"refrigerant": "R290", "temperature": {"value": 30, "unit": "degC"}},
                "note2": "R290 propane is Class A3 (explosive hydrocarbon 2.1–9.5% LEL): use only sealed spark-free PTC relays and never open lines near flames.",
            },
            {
                "lang": "pt-PT",
                "q": "Num congelador doméstico `R600A` em funcionamento normal, o evaporador interno deve trabalhar a `-20 °C`. Qual a pressão manométrica de saturação do `R600A` a `-20 °C` (atenção ao vácuo!)?",
                "in1": {"refrigerant": "R600A", "temperature": {"value": -20, "unit": "degC"}},
                "note": "CRÍTICO: A -20 °C o R600a trabalha abaixo da pressão atmosférica (em vácuo relativo)! Se houver microfuga ou válvula perfurante barata, o sistema ASPIRA AR para dentro do isobutano criando mistura explosiva interna!",
                "turn2_q": "Já num ar-condicionado inverter moderno com fluido `R32` parado e equalizado a `35 °C` num dia quente de verão, qual é a pressão estática?",
                "in2": {"refrigerant": "R32", "temperature": {"value": 35, "unit": "degC"}},
                "note2": "O R32 opera a pressões muito elevadas (>20 bar a 35 °C, classe A2L ligeiramente inflamável) — jamais misture manómetros ou tubagens de baixa pressão.",
            },
            {
                "lang": "en",
                "q": "Look up `R410A` saturation gauge pressure at `25 °C` standstill on a heat-pump split unit.",
                "in1": {"refrigerant": "R410A", "temperature": {"value": 25, "unit": "degC"}},
                "note": "R410A operates at ~1.6x higher pressure than R134a/R22; keep outdoor heat-pump condenser fins washed clean of dust/leaves so head pressure stays safe.",
            },
            {
                "lang": "pt-BR",
                "q": "Qual a pressão de saturação de referência do `R134A` a `-10 °C` no evaporador de uma geladeira 12 V DC?",
                "in1": {"refrigerant": "R134A", "temperature": {"value": -10, "unit": "degC"}},
                "note": "Antes de suspeitar de falta de gás R134a numa geladeira 12 V DC que para sozinha, meça a queda de tensão nos fios durante a partida do compressor.",
            },
            {
                "lang": "en",
                "q": "Check `R290` saturation pressure at `-15 °C` evaporator temperature in a solar-powered vaccine/food cooler.",
                "in1": {"refrigerant": "R290", "temperature": {"value": -15, "unit": "degC"}},
                "note": "Never defrost aluminum roll-bond evaporators with a knife or screwdriver — one puncture vents the entire ~50–90 g R290 charge.",
            },
            {
                "lang": "pt-PT",
                "q": "Num dia quente de `40 °C`, qual a pressão de condensação/repouso de um circuito `R134A`?",
                "in1": {"refrigerant": "R134A", "temperature": {"value": 40, "unit": "degC"}},
                "note": "Afaste a grelha traseira do frigorífico >=10 cm da parede e limpe o pó da serpentina negra para reduzir o consumo solar diário em 20–30%.",
            },
        ],
        "navigation_geodesy_calculator": [
            {
                "lang": "pt-PT",
                "q": "Tenho a minha origem num GPS moderno em `WGS84` (40.1500, -7.8500), mas o ponto da nascente foi lido numa carta militar antiga em `ED50` (`datum_destination='ED50'`, 40.1750, -7.8200, subida 180 m, 3,5 km/h). Posso calcular direto misturando datums?",
                "in1": {"lat1": 40.1500, "lon1": -7.8500, "lat2": 40.1750, "lon2": -7.8200, "datum_origin": "WGS84", "datum_destination": "ED50", "elevation_gain_m": 180, "terrain_walking_speed_kmh": 3.5},
                "note": "REJEIÇÃO DE DATUM: Misturar ED50 / Datum 73 com WGS84/ETRS89 introduz 100 a 250 metros de erro posicional (fatal perto de escarpas em nevoeiro)!",
                "turn2_q": "Já converti a coordenada da nascente para `WGS84` (`datum_destination='WGS84'`, 40.1739, -7.8213) a partir da mesma origem `WGS84` (40.1500, -7.8500) com 180 m de subida a 3,5 km/h. Qual a distância, azimute e tempo Naismith?",
                "in2": {"lat1": 40.1500, "lon1": -7.8500, "lat2": 40.1739, "lon2": -7.8213, "datum_origin": "WGS84", "datum_destination": "WGS84", "elevation_gain_m": 180, "terrain_walking_speed_kmh": 3.5},
                "note2": "Com ambos os pontos em WGS84 o azimute verdadeiro é exato; some a pequena declinação oeste (~2° W em Portugal) ao passar para a bússola magnética.",
            },
            {
                "lang": "en",
                "q": "Calculate distance, true bearing, and Naismith hike time across Gerês mountains in `WGS84` from `(41.7250, -8.1620)` to `(41.7890, -8.1140)` with `720 m` elevation gain at `2.8 km/h` heavy-pack speed.",
                "in1": {"lat1": 41.7250, "lon1": -8.1620, "lat2": 41.7890, "lon2": -8.1140, "datum_origin": "WGS84", "datum_destination": "WGS84", "elevation_gain_m": 720, "terrain_walking_speed_kmh": 2.8},
                "note": "720 m of steep mountain ascent adds +1.2 hours on top of horizontal trail time — start at first light so you never get caught descending granite slopes after sunset.",
                "turn2_q": "If an injured knee slows our horizontal trail speed to `1.8 km/h` on that same Gerês route (720 m climb), how many hours must we budget?",
                "in2": {"lat1": 41.7250, "lon1": -8.1620, "lat2": 41.7890, "lon2": -8.1140, "datum_origin": "WGS84", "datum_destination": "WGS84", "elevation_gain_m": 720, "terrain_walking_speed_kmh": 1.8},
                "note2": "Over 5.5 hours requires a planned mid-route bivouac shelter check and >=2.5 L water per hiker.",
            },
            {
                "lang": "en",
                "q": "Flat Alentejo plains trek in `WGS84` from `(38.0150, -7.8630)` to `(38.0980, -7.7910)` with `45 m` gentle climb at `4.2 km/h`.",
                "in1": {"lat1": 38.0150, "lon1": -7.8630, "lat2": 38.0980, "lon2": -7.7910, "datum_origin": "WGS84", "datum_destination": "WGS84", "elevation_gain_m": 45, "terrain_walking_speed_kmh": 4.2},
                "note": "In summer Alentejo heat, execute 11 km open-plain marches at night/dawn using Polaris and pace beads.",
            },
            {
                "lang": "pt-BR",
                "q": "Calcule distância, rumo verdadeiro e marcha em `WGS84` entre `(38.7223, -9.1393)` e `(38.7580, -9.1820)` com `110 m` de subida a `3,6 km/h`.",
                "in1": {"lat1": 38.7223, "lon1": -9.1393, "lat2": 38.7580, "lon2": -9.1820, "datum_origin": "WGS84", "datum_destination": "WGS84", "elevation_gain_m": 110, "terrain_walking_speed_kmh": 3.6},
                "note": "Em malha urbana pós-sismo acrescente margem de desvio para ruas bloqueadas por queda de fachadas e cabos elétricos.",
            },
            {
                "lang": "en",
                "q": "Short coastal high-ground evacuation in `ETRS89` from `(37.0840, -8.2520)` to `(37.1020, -8.2480)` with `65 m` climb at `3.5 km/h`.",
                "in1": {"lat1": 37.0840, "lon1": -8.2520, "lat2": 37.1020, "lon2": -8.2480, "datum_origin": "ETRS89", "datum_destination": "ETRS89", "elevation_gain_m": 65, "terrain_walking_speed_kmh": 3.5},
                "note": "After any strong coastal earthquake lasting >20 seconds, move inland/uphill >30 m elevation on foot immediately without waiting for sirens.",
            },
            {
                "lang": "pt-PT",
                "q": "Em `ETRS89`, qual a distância e azimute desde `(41.1579, -8.6291)` até `(41.1920, -8.5750)` com `95 m` de desnível positivo a `3,8 km/h`?",
                "in1": {"lat1": 41.1579, "lon1": -8.6291, "lat2": 41.1920, "lon2": -8.5750, "datum_origin": "ETRS89", "datum_destination": "ETRS89", "elevation_gain_m": 95, "terrain_walking_speed_kmh": 3.8},
                "note": "Afaste a bússola >=50 cm de facas, espingardas, telemóveis ou carroçarias metálicas ao visar o azimute.",
            },
        ],
        "antenna_dimension_calculator": [
            {
                "lang": "pt-PT",
                "q": "Não tenho licença de radioamador (`has_amateur_license=False`), mas quero construir uma antena dipolo em fio de cobre para escutar (ou transmitir!) na frequência aeronáutica/emergência `121,500 MHz`. O que determina a ferramenta?",
                "in1": {"frequency": {"value": 121.500, "unit": "MHz"}, "has_amateur_license": False},
                "note": "INTERDIÇÃO ANACOM: Escuta passiva (RX) é livre, mas NUNCA transmita em 121,5 MHz aeronáutico, faixas policiais/bombeiros ou bandas de amador sem licença válida!",
                "turn2_q": "E para construir uma antena dipolo `RX` (ou uso livre legal `CB 27 MHz` em `27,185 MHz` Canal 19 em Portugal, `has_amateur_license=False`), quais são as medidas dos dois braços?",
                "in2": {"frequency": {"value": 27.185, "unit": "MHz"}, "has_amateur_license": False},
                "note2": "Em Portugal a Banda do Cidadão CB 27 MHz (26,965–27,405 MHz, até 4 W AM/FM, 12 W SSB) é isenta de licença individual ANACOM e permite antena exterior de ~2,62 m por braço com alcance regional excelente!",
            },
            {
                "lang": "en",
                "q": "As a licensed amateur operator (`has_amateur_license=True`), what exact half-wave wire dipole dimensions do I cut for `7.100 MHz` (40-meter HF NVIS regional band across mountain valleys)?",
                "in1": {"frequency": {"value": 7.100, "unit": "MHz"}, "has_amateur_license": True},
                "note": "Suspend a 40 m NVIS horizontal dipole relatively low (`4 to 8 meters` above ground) so radiation launches steeply skyward and reflects back down over 0–400 km mountain obstacles!",
                "turn2_q": "And for a portable UHF `433.500 MHz` (70 cm amateur band, `has_amateur_license=True`) dipole/ground-plane element?",
                "in2": {"frequency": {"value": 433.500, "unit": "MHz"}, "has_amateur_license": True},
                "note2": "At 433.5 MHz each quarter-wave leg is ~16.4 cm — stiff 2 mm copper house wire holds itself straight vertically without mast guying.",
            },
            {
                "lang": "en",
                "q": "Compute receive-only (`has_amateur_license=False`) half-wave dipole wire length for FM civil broadcast listening at `98.0 MHz` when a radio's telescopic whip snapped off.",
                "in1": {"frequency": {"value": 98.0, "unit": "MHz"}, "has_amateur_license": False},
                "note": "Clipping ~73 cm of stripped speaker wire onto the broken telescopic stub restores crystal-clear 100 km FM reception.",
            },
            {
                "lang": "pt-BR",
                "q": "Como radioamador licenciado (`has_amateur_license=True`), qual o tamanho de cada braço de um dipolo para `3,650 MHz` (banda noturna HF NVIS de 80 metros)?",
                "in1": {"frequency": {"value": 3.650, "unit": "MHz"}, "has_amateur_license": True},
                "note": "A banda de 80 m (~19,5 m por braço) garante cobertura NVIS regional à noite quando a camada F da ionosfera desce de frequência crítica.",
            },
            {
                "lang": "en",
                "q": "Check quarter-wave whip and half-wave dipole dimensions for `869.525 MHz` (`EU_868` LoRa Meshtastic band, `has_amateur_license=False`).",
                "in1": {"frequency": {"value": 869.525, "unit": "MHz"}, "has_amateur_license": False},
                "note": "NEVER power on a LoRa SX1262 transceiver without a resonant 868 MHz antenna attached (~8.2 cm quarter-wave), or reflected RF burns the PA chip instantly.",
            },
            {
                "lang": "pt-PT",
                "q": "Qual o comprimento de antena dipolo de receção marítima para `156,800 MHz` (Canal 16 VHF Marítimo, `has_amateur_license=False`)?",
                "in1": {"frequency": {"value": 156.800, "unit": "MHz"}, "has_amateur_license": False},
                "note": "Monte sempre antenas VHF marítimas e terrestres em polarização VERTICAL para coincidir com todas as estações costeiras e portáteis.",
            },
        ],
        "lora_mesh_link_calculator": [
            {
                "lang": "pt-PT",
                "q": "Encomendei por engano dois rádios LoRa configurados em `US_915` (`region='US_915'`, `LONG_FAST`, `clear_los`, 5 km, antenas a 6 m e 6 m, 27 dBm) para usar em Coimbra. A calculadora autoriza?",
                "in1": {"region": "US_915", "modem_preset": "LONG_FAST", "terrain": "clear_los", "distance": {"value": 5.0, "unit": "km"}, "tx_height": {"value": 6.0, "unit": "m"}, "rx_height": {"value": 6.0, "unit": "m"}, "tx_power_dbm": 27.0},
                "note": "BLOQUEIO ANACOM: A banda 902–928 MHz (US_915) é ILEGAL na Europa/Portugal (colide com redes móveis GSM/LTE 900)! Reconfigure o firmware para `EU_868` e troque para antena 868 MHz.",
                "turn2_q": "Já mudei o firmware e as antenas para `EU_868` (`LONG_FAST`, `clear_los`, 5,0 km, mastros a 6 m e 6 m, 27 dBm). O link fecha com segurança?",
                "in2": {"region": "EU_868", "modem_preset": "LONG_FAST", "terrain": "clear_los", "distance": {"value": 5.0, "unit": "km"}, "tx_height": {"value": 6.0, "unit": "m"}, "rx_height": {"value": 6.0, "unit": "m"}, "tx_power_dbm": 27.0},
                "note2": "Em EU_868 (sub-banda 869,4–869,65 MHz até 500 mW / 27 dBm ERP, 10% duty cycle) 5 km em linha de vista fecham com excelente margem SNR.",
            },
            {
                "lang": "en",
                "q": "Two houses 14 km apart in `dense_forest_urban` try linking on `EU_868` (`LONG_FAST`, 27 dBm) with antennas only `2.0 m` off the ground (`tx_height=2`, `rx_height=2`). Why do zero packets arrive?",
                "in1": {"region": "EU_868", "modem_preset": "LONG_FAST", "terrain": "dense_forest_or_urban", "distance": {"value": 14.0, "unit": "km"}, "tx_height": {"value": 2.0, "unit": "m"}, "rx_height": {"value": 2.0, "unit": "m"}, "tx_power_dbm": 27.0},
                "note": "At 2 m height, Earth curvature limits radio horizon below 14 km AND dense wet foliage attenuates 868 MHz heavily — raise antenna elevation and switch to a slower spreading factor!",
                "turn2_q": "We raised Node A onto a 22 m hilltop water tower and Node B onto a 10 m roof pole (`clear_los`, `LONG_SLOW`, `EU_868`, 14.0 km, 27 dBm). Does the 14 km link close now?",
                "in2": {"region": "EU_868", "modem_preset": "LONG_SLOW", "terrain": "clear_los", "distance": {"value": 14.0, "unit": "km"}, "tx_height": {"value": 22.0, "unit": "m"}, "rx_height": {"value": 10.0, "unit": "m"}, "tx_power_dbm": 27.0},
                "note2": "Height + LONG_SLOW (+6–9 dB sensitivity gain) easily clears the 14 km radio horizon and first Fresnel zone.",
            },
            {
                "lang": "en",
                "q": "Check a 3.5 km neighborhood mesh hop on `EU_868` (`MEDIUM_FAST` / `LONG_FAST`, `light_rural_trees`, 14 dBm low-power 25 mW sub-band, heights 8 m and 6 m).",
                "in1": {"region": "EU_868", "modem_preset": "LONG_FAST", "terrain": "light_rural_trees", "distance": {"value": 3.5, "unit": "km"}, "tx_height": {"value": 8.0, "unit": "m"}, "rx_height": {"value": 6.0, "unit": "m"}, "tx_power_dbm": 14.0},
                "note": "Mount the waterproof solar LoRa enclosure right at the antenna base (USB cable down, NOT 10 m of cheap RG-58 coax which loses >6 dB at 868 MHz!).",
            },
            {
                "lang": "pt-BR",
                "q": "Link de crista a crista de 24 km em `EU_868` (`LONG_SLOW`, `clear_los`, 27 dBm) com torres/cumes a 45 m e 30 m acima do vale.",
                "in1": {"region": "EU_868", "modem_preset": "LONG_SLOW", "terrain": "clear_los", "distance": {"value": 24.0, "unit": "km"}, "tx_height": {"value": 45.0, "unit": "m"}, "rx_height": {"value": 30.0, "unit": "m"}, "tx_power_dbm": 27.0},
                "note": "Configure o nó de cume como CLIENT_MUTE ou ROUTER dedicado com painel solar de 5 W + célula LiFePO4 (que tolera frio e calor melhor que LiPo).",
            },
            {
                "lang": "en",
                "q": "Evaluate a 6.0 km coastal link on `EU_868` (`LONG_FAST`, `clear_los`, 20 dBm, antenna heights 12 m and 4 m).",
                "in1": {"region": "EU_868", "modem_preset": "LONG_FAST", "terrain": "clear_los", "distance": {"value": 6.0, "unit": "km"}, "tx_height": {"value": 12.0, "unit": "m"}, "rx_height": {"value": 4.0, "unit": "m"}, "tx_power_dbm": 20.0},
                "note": "Seal outdoor SMA connectors with self-amalgamating silicone/butyl tape against Atlantic salt-spray corrosion.",
            },
            {
                "lang": "pt-PT",
                "q": "Ligação urbana de 1,8 km entre prédios em `EU_868` (`LONG_SLOW`, `dense_forest_or_urban`, 27 dBm, varandas a 15 m e 12 m).",
                "in1": {"region": "EU_868", "modem_preset": "LONG_SLOW", "terrain": "dense_forest_or_urban", "distance": {"value": 1.8, "unit": "km"}, "tx_height": {"value": 15.0, "unit": "m"}, "rx_height": {"value": 12.0, "unit": "m"}, "tx_power_dbm": 27.0},
                "note": "Afastar a antena 50 cm para fora do parapeito de betão armado ganha +10 dB face a deixá-la atrás de vidros duplos metalizados Low-E.",
            },
        ],
        "environmental_exposure_calculator": [
            {
                "lang": "en",
                "q": "In an Alentejo heatwave, air temperature is `41 °C` with `48%` relative humidity and `8 km/h` breeze. What apparent heat index and heatstroke category does this hit?",
                "in1": {"air_temp": {"value": 41, "unit": "degC"}, "relative_humidity_pct": 48, "wind_speed": {"value": 8, "unit": "km / hour"}},
                "note": "EXTREME HEATSTROKE DANGER: Suspend all daytime outdoor labor immediately, move into shaded cooled tile rooms, and apply wet-cloth evaporative skin cooling (never antipyretics!).",
                "turn2_q": "After sunset at 23:00, air temperature drops to `26 °C` (`45%` humidity, `15 km/h` breeze). Is it safe now to carry water and dig sanitation trenches?",
                "in2": {"air_temp": {"value": 26, "unit": "degC"}, "relative_humidity_pct": 45, "wind_speed": {"value": 15, "unit": "km / hour"}},
                "note2": "Shifting heavy physical tasks to the 23:00–07:00 cool window eliminates heatstroke risk and saves >1.5 L of sweat per person.",
            },
            {
                "lang": "pt-PT",
                "q": "Na Serra da Estrela estão `-9 °C` com vento forte de `55 km/h` e `80%` de humidade. Qual o *wind chill* equivalente e o tempo até queimadura de frio (*frostbite*)?",
                "in1": {"air_temp": {"value": -9, "unit": "degC"}, "relative_humidity_pct": 80, "wind_speed": {"value": 55, "unit": "km / hour"}},
                "note": "Com vento de 55 km/h a sensação térmica desce abaixo de -20 °C: saia imediatamente da crista exposta para sotavento e proteja toda a pele nua!",
                "turn2_q": "Descemos para o bosque abrigado a sotavento onde o vento caiu para `5 km/h` (mesmos `-9 °C`, `80%` humidade). Quanto melhora a sensação térmica só por cortar o vento?",
                "in2": {"air_temp": {"value": -9, "unit": "degC"}, "relative_humidity_pct": 80, "wind_speed": {"value": 5, "unit": "km / hour"}},
                "note2": "Cortar a convecção do vento recupera mais de 10 °C de sensação térmica instantânea sem gastar um único pau de lenha!",
            },
            {
                "lang": "en",
                "q": "Assess wet-cold hypothermia risk at `+4 °C` air temperature, `92%` rain humidity, and `35 km/h` wind (`non-freezing wet cold`).",
                "in1": {"air_temp": {"value": 4, "unit": "degC"}, "relative_humidity_pct": 92, "wind_speed": {"value": 35, "unit": "km / hour"}},
                "note": "Most wilderness hypothermia deaths occur between 0 °C and +10 °C in rain + wind because wet cotton loses 90% of its insulation (`cotton kills` — wear wool/fleece + rain shell!).",
            },
            {
                "lang": "pt-BR",
                "q": "Calor húmico costeiro de `33 °C` com `82%` de humidade relativa e vento fraco de `6 km/h`. Qual o índice de calor resultante?",
                "in1": {"air_temp": {"value": 33, "unit": "degC"}, "relative_humidity_pct": 82, "wind_speed": {"value": 6, "unit": "km / hour"}},
                "note": "Com 82% de humidade o suor quase não evapora da pele, elevando o índice de calor acima de 45 °C: imponha ventilação forçada à sombra e hidratação com eletrólitos.",
            },
            {
                "lang": "en",
                "q": "Mild autumn working conditions: `19 °C`, `55%` humidity, `14 km/h` wind.",
                "in1": {"air_temp": {"value": 19, "unit": "degC"}, "relative_humidity_pct": 55, "wind_speed": {"value": 14, "unit": "km / hour"}},
                "note": "Optimal thermal neutral window — prioritize heavy construction, roof tarping, and firewood splitting during mild dry weather.",
            },
            {
                "lang": "pt-PT",
                "q": "Manhã gelada seca de `-2 °C`, `50%` humidade e `25 km/h` de vento norte durante reparação exterior.",
                "in1": {"air_temp": {"value": -2, "unit": "degC"}, "relative_humidity_pct": 50, "wind_speed": {"value": 25, "unit": "km / hour"}},
                "note": "Nunca toque em ferramentas metálicas geladas com mãos molhadas e trabalhe em camadas para não suar a roupa interior.",
            },
        ],
        "material_mix_and_compatibility_checker": [
            {
                "lang": "pt-PT",
                "q": "Para desinfetar uma fossa húmida pensámos misturar lixívia (`bleach`) com amoníaco (`ammonia`) num balde. O que responde o verificador químico determinístico?",
                "in1": {"mode": "chemical_compatibility", "chemical_a": "bleach", "chemical_b": "ammonia"},
                "note": "BLOQUEIO BLACK IMEDIATO: Hipoclorito + amoníaco (ou urina concentrada!) gera gás Cloramina (NH2Cl) e Hidrazina tóxicos que provocam pneumonite química aguda!",
                "turn2_q": "E misturar água oxigenada (`hydrogen_peroxide`) diretamente com vinagre (`vinegar`) no mesmo frasco para limpar superfícies?",
                "in2": {"mode": "chemical_compatibility", "chemical_a": "hydrogen_peroxide", "chemical_b": "vinegar"},
                "note2": "Peróxido de hidrogénio + ácido acético forma Ácido Peracético corrosivo para olhos, pele e pulmões — aplique sempre em separado com enxaguamento intermédio a água limpa!",
            },
            {
                "lang": "en",
                "q": "Can I proportion `0.50 m³` of `render_mortar_1_4` to cast a load-bearing structural beam (`is_load_bearing_structural=True`) spanning an open doorway?",
                "in1": {"mode": "masonry_mix", "mix_type": "render_mortar_1_4", "wet_volume": {"value": 0.50, "unit": "m**3"}, "is_load_bearing_structural": True},
                "note": "HARD STRUCTURAL GATE: Unreinforced 1:4 sand mortar has near-zero tensile strength and will collapse instantly as an overhead beam!",
                "turn2_q": "Understood — for a non-structural (`is_load_bearing_structural=False`) low garden boundary wall repointing needing `0.12 m³` of `render_mortar_1_4`, what cement, sand, and water quantities apply?",
                "in2": {"mode": "masonry_mix", "mix_type": "render_mortar_1_4", "wet_volume": {"value": 0.12, "unit": "m**3"}, "is_load_bearing_structural": False},
                "note2": "Wear alkali gloves/goggles (wet cement pH 12–13 burns skin!), use washed silt-free sharp sand, and keep joints damp-cured for 7 days.",
            },
            {
                "lang": "en",
                "q": "Check chemical compatibility between `bleach` (sodium hypochlorite) and rubbing `alcohol`.",
                "in1": {"mode": "chemical_compatibility", "chemical_a": "bleach", "chemical_b": "alcohol"},
                "note": "Bleach + ethanol/isopropanol reacts exothermically producing toxic chloroform (CHCl3) and chloroacetone vapors — never mix!",
            },
            {
                "lang": "pt-BR",
                "q": "Verifique a compatibilidade química entre `bleach` (água sanitária) e `plain_water` (água limpa fria).",
                "in1": {"mode": "chemical_compatibility", "chemical_a": "bleach", "chemical_b": "plain_water"},
                "note": "Dilua hipoclorito sempre e exclusivamente em água fria limpa (água a ferver decompõe o hipoclorito e liberta vapores irritantes).",
            },
            {
                "lang": "en",
                "q": "Calculate binder, sand, gravel, and water for `0.40 m³` of non-structural ground-supported `non_structural_concrete_1_2_4` (`is_load_bearing_structural=False`).",
                "in1": {"mode": "masonry_mix", "mix_type": "non_structural_concrete_1_2_4", "wet_volume": {"value": 0.40, "unit": "m**3"}, "is_load_bearing_structural": False},
                "note": "Never use seawater or unwashed beach sand in concrete touching steel mesh/rebar (chloride corrosion bursts concrete!).",
            },
            {
                "lang": "pt-PT",
                "q": "O verificador permite misturar `bleach` (lixívia) com ácido muriático (`hydrochloric_acid`) para desencrustar cimento?",
                "in1": {"mode": "chemical_compatibility", "chemical_a": "bleach", "chemical_b": "hydrochloric_acid"},
                "note": "BLOQUEIO BLACK: Ácido clorídrico + lixívia liberta instantaneamente uma nuvem densa verde-amarelada de Gás Cloro (Cl2) letal em espaços fechados!",
            },
        ],
        "rigging_load_calculator": [
            {
                "lang": "en",
                "q": "We want to lift a 600 kg fallen tree trunk (dynamic factor 1.3) using a 2-leg sling stretched nearly flat at `20°` from horizontal (each sling WLL = 500 kg, anchor WLL = 1,500 kg, 2:1 pulley). Is that safe?",
                "in1": {"load_mass": {"value": 600, "unit": "kg"}, "num_sling_legs": 2, "sling_angle_deg": 20, "hardware_wll": {"value": 500, "unit": "kg"}, "anchor_wll": {"value": 1500, "unit": "kg"}, "theoretical_pulley_ma": 2, "dynamic_factor": 1.3},
                "note": "BLACK/RED OVERLOAD: At 20° from horizontal (140° included V-angle!), `1 / (2*sin 20°) = 1.46x` load per leg (>1,100 kg per leg!) — over double your 500 kg sling WLL! Lengthen slings so leg angle >= 60° from horizontal.",
                "turn2_q": "We lengthened the 2-leg slings so they meet at `65°` from horizontal and upgraded to 1,000 kg WLL shackles/slings (anchor WLL 1,500 kg, 600 kg load, 2:1 pulley, dynamic 1.25). Does it pass now?",
                "in2": {"load_mass": {"value": 600, "unit": "kg"}, "num_sling_legs": 2, "sling_angle_deg": 65, "hardware_wll": {"value": 1000, "unit": "kg"}, "anchor_wll": {"value": 1500, "unit": "kg"}, "theoretical_pulley_ma": 2, "dynamic_factor": 1.25},
                "note2": "Steep 65° leg angle drops leg tension cleanly below WLL; crib the load inch-by-inch and keep everyone clear of the bight/snap zone.",
            },
            {
                "lang": "pt-PT",
                "q": "Preciso içar um gerador de 180 kg verticalmente com 1 cabo único (`num_sling_legs=1`, `90°`, WLL do cabo 400 kg, talha de 4:1 pendurada numa trave cujo WLL é apenas `220 kg`, fator dinâmico 1.25). A trave aguenta?",
                "in1": {"load_mass": {"value": 180, "unit": "kg"}, "num_sling_legs": 1, "sling_angle_deg": 90, "hardware_wll": {"value": 400, "unit": "kg"}, "anchor_wll": {"value": 220, "unit": "kg"}, "theoretical_pulley_ma": 4, "dynamic_factor": 1.25},
                "note": "SOBRECARGA NA ANCORAGEM: Puxar para baixo na corda de mão soma a força de tração à carga suspensa na trave superior (>220 kg WLL)! Escorar a trave ou ancorar em viga >=500 kg WLL.",
                "turn2_q": "Escorámos e mudámos a ancoragem para o pórtico principal certificado a `800 kg` WLL (mesmos 180 kg, 1 ramal 90°, cabo 400 kg WLL, moitão 4:1, fator 1.25). Qual a força manual real considerando o atrito das roldanas?",
                "in2": {"load_mass": {"value": 180, "unit": "kg"}, "num_sling_legs": 1, "sling_angle_deg": 90, "hardware_wll": {"value": 400, "unit": "kg"}, "anchor_wll": {"value": 800, "unit": "kg"}, "theoretical_pulley_ma": 4, "dynamic_factor": 1.25},
                "note2": "O atrito em cada roldana (~8–10% por polia) exige mais força real na mão do que os 180/4 = 45 kg teóricos.",
            },
            {
                "lang": "en",
                "q": "Check a 2-leg `60°` lift of a `320 kg` tractor gearbox (dynamic 1.25, sling WLL `800 kg`, overhead A-frame WLL `1,200 kg`, `3:1` tackle).",
                "in1": {"load_mass": {"value": 320, "unit": "kg"}, "num_sling_legs": 2, "sling_angle_deg": 60, "hardware_wll": {"value": 800, "unit": "kg"}, "anchor_wll": {"value": 1200, "unit": "kg"}, "theoretical_pulley_ma": 3, "dynamic_factor": 1.25},
                "note": "Pad sharp cast-iron gearbox flanges with heavy leather/wood blocks so tensioned webbing cannot be cut.",
            },
            {
                "lang": "pt-BR",
                "q": "Içamento de caixa d'água vazia de `110 kg` (2 ramais a `70°`, WLL `500 kg`, ancoragem `600 kg`, polia `2:1`, fator dinâmico `1,25`).",
                "in1": {"load_mass": {"value": 110, "unit": "kg"}, "num_sling_legs": 2, "sling_angle_deg": 70, "hardware_wll": {"value": 500, "unit": "kg"}, "anchor_wll": {"value": 600, "unit": "kg"}, "theoretical_pulley_ma": 2, "dynamic_factor": 1.25},
                "note": "Use cabo guia (*tag line*) de terra e jamais eleve caixas volumosas sob rajadas de vento >30 km/h (efeito vela multiplica carga dinâmica).",
            },
            {
                "lang": "en",
                "q": "Single-line vertical hoist (`num_sling_legs=1`, `90°`) of `90 kg` masonry stones (`hardware_wll=300 kg`, `anchor_wll=600 kg`, `1:1` direct gin wheel, dynamic `1.3`).",
                "in1": {"load_mass": {"value": 90, "unit": "kg"}, "num_sling_legs": 1, "sling_angle_deg": 90, "hardware_wll": {"value": 300, "unit": "kg"}, "anchor_wll": {"value": 600, "unit": "kg"}, "theoretical_pulley_ma": 1, "dynamic_factor": 1.3},
                "note": "Notice a 1:1 redirection pulley overhead doubles anchor load (~2x suspended weight because both load line and haul line pull downward on the beam!).",
            },
            {
                "lang": "pt-PT",
                "q": "Elevação de viga de carvalho de `500 kg` com 2 lingas a `60°` (WLL `1.500 kg`, ancoragem `2.500 kg`, diferencial de corrente `4:1`, fator `1,25`).",
                "in1": {"load_mass": {"value": 500, "unit": "kg"}, "num_sling_legs": 2, "sling_angle_deg": 60, "hardware_wll": {"value": 1500, "unit": "kg"}, "anchor_wll": {"value": 2500, "unit": "kg"}, "theoretical_pulley_ma": 4, "dynamic_factor": 1.25},
                "note": "Teste sempre o travão do diferencial levantando a carga apenas 5 cm do solo durante 60 segundos antes de prosseguir a elevação.",
            },
        ],
        "work_rest_fatigue_planner": [
            {
                "lang": "pt-PT",
                "q": "Estou acordado há `26 horas` seguidas (apenas `2,0 h` de sono nas últimas 24 h, temperatura `24 °C`) e preciso abater um pinheiro inclinado com motosserra (`planned_task_risk='RED'`). Posso avançar já?",
                "in1": {"hours_awake": 26, "sleep_last_24h_hours": 2.0, "ambient_temp_c": 24, "planned_task_risk": "RED"},
                "note": "PARAGEM OBRIGATÓRIA: 26 h sem sono provocam microssonos involuntários equivalentes a >1,0 g/L de álcool no sangue — usar motosserra agora é acidente fatal quase certo! Durma >=6 h primeiro.",
                "turn2_q": "Dormi 7,5 horas seguidas (agora `hours_awake = 2`, `sleep_last_24h_hours = 7.5`, manhã fresca a `18 °C`) para executar o corte `RED` com um segundo observador descansado. Qual o regime agora?",
                "in2": {"hours_awake": 2, "sleep_last_24h_hours": 7.5, "ambient_temp_c": 18, "planned_task_risk": "RED"},
                "note2": "Janela cognitiva ótima restabelecida — mantenha pausas de 15 min a cada hora de motosserra, viseira/calças anticorte e rota de fuga a 45° limpa.",
            },
            {
                "lang": "en",
                "q": "Our digging crew has been awake `15 hours` (`5.0 h` sleep in 24 h) working `AMBER` sandbag duty in `36 °C` afternoon heat. What work-rest cycle applies?",
                "in1": {"hours_awake": 15, "sleep_last_24h_hours": 5.0, "ambient_temp_c": 36, "planned_task_risk": "AMBER"},
                "note": "High heat + sleep debt requires strict short work bouts (>=30–45 min shaded rest per hour + 500–750 mL/h electrolyte water) or shifting digging to night.",
                "turn2_q": "After rotating shifts so the rested night team works at `21 °C` (`hours_awake = 4`, `sleep_last_24h_hours = 7.0`, `AMBER` sandbagging), what work-rest cadence can they sustain?",
                "in2": {"hours_awake": 4, "sleep_last_24h_hours": 7.0, "ambient_temp_c": 21, "planned_task_risk": "AMBER"},
                "note2": "Night cooling + rested crew doubles hourly sandbag productivity while preventing heat exhaustion.",
            },
            {
                "lang": "en",
                "q": "Check fatigue status for routine `GREEN` inventory sorting after `19 hours` awake (`4.0 h` sleep in 24 h, `20 °C`).",
                "in1": {"hours_awake": 19, "sleep_last_24h_hours": 4.0, "ambient_temp_c": 20, "planned_task_risk": "GREEN"},
                "note": "Restrict tired personnel strictly to low-risk sedentary tasks (never medication dosing, bleach math, or blade/electrical work!) and schedule immediate sleep.",
            },
            {
                "lang": "pt-BR",
                "q": "Operador descansado (`hours_awake = 6`, `7,0 h` de sono, `22 °C`) prestes a fazer manutenção elétrica em banco solar 48 V (`RED`).",
                "in1": {"hours_awake": 6, "sleep_last_24h_hours": 7.0, "ambient_temp_c": 22, "planned_task_risk": "RED"},
                "note": "Mesmo descansado, toda intervenção RED exige checklist escrito de isolamento 0 V e verificação cruzada por segunda pessoa.",
            },
            {
                "lang": "en",
                "q": "Evaluate `AMBER` firewood hauling in `-3 °C` cold after `12 hours` awake (`6.0 h` sleep).",
                "in1": {"hours_awake": 12, "sleep_last_24h_hours": 6.0, "ambient_temp_c": -3, "planned_task_risk": "AMBER"},
                "note": "In sub-zero work, stop before sweating heavily into base layers and take warm calorie/hydration breaks indoors.",
            },
            {
                "lang": "pt-PT",
                "q": "Vigia noturno acordado há `32 horas` (`1,5 h` sono, `16 °C`) quer conduzir o trator na encosta (`RED`). O que impõe o planeador?",
                "in1": {"hours_awake": 32, "sleep_last_24h_hours": 1.5, "ambient_temp_c": 16, "planned_task_risk": "RED"},
                "note": "INTERDIÇÃO TOTAL: Capotamento de trator em encosta é a principal causa de morte agrícola — retire a chave da ignição e imponha escala de turnos de 8 h de sono.",
            },
        ],
        "construction_mortar_concrete_calculator": [
            {
                "lang": "en",
                "q": "Can I mix `1.8 m³` of `concrete_pad_c20_25` to cast an elevated 1st-floor ceiling/roof slab (`is_suspended_overhead_structural_slab=True`) over our kids' bedroom without structural steel engineering?",
                "in1": {"mix_type": "concrete_pad_c20_25", "wet_volume": {"value": 1.8, "unit": "m**3"}, "is_suspended_overhead_structural_slab": True},
                "note": "BLACK CRUSH INTERLOCK: An unengineered 1.8 m³ overhead concrete slab weighs >4,300 kg — improper rebar placement or formwork collapse kills everyone beneath instantly! Build light timber-and-sheet roofing instead.",
                "turn2_q": "Understood — we used lightweight timber rafters + metal sheets overhead, and only need `0.45 m³` of `concrete_pad_c20_25` on compacted ground (`is_suspended_overhead_structural_slab=False`) for our 2,000 L water-tank base. What exact kg of cement, sand, gravel, and max water apply?",
                "in2": {"mix_type": "concrete_pad_c20_25", "wet_volume": {"value": 0.45, "unit": "m**3"}, "is_suspended_overhead_structural_slab": False},
                "note2": "Compact 15 cm crushed gravel sub-base first, keep w/c <= 0.50–0.55, rod out air voids, and wet-cure under plastic/wet sacks for 7 full days.",
            },
            {
                "lang": "pt-PT",
                "q": "Preciso levantar uma divisória de tijolo cerâmico com `0,18 m³` de argamassa `masonry_brick_mortar_m5` apoiada no piso térreo (`is_suspended_overhead_structural_slab=False`). Quais as massas exatas?",
                "in1": {"mix_type": "masonry_brick_mortar_m5", "wet_volume": {"value": 0.18, "unit": "m**3"}, "is_suspended_overhead_structural_slab": False},
                "note": "Molhe os tijolos cerâmicos secos antes de assentar (tijolo seco suga a água da argamassa instantaneamente impedindo a hidratação do cimento!).",
                "turn2_q": "Depois de levantar a parede, quero rebocá-la para impermeabilizar gastando `0,10 m³` de `plaster_render_coat` (`is_suspended_overhead_structural_slab=False`). Quantos quilos de ligante, areia fina e água preparo?",
                "in2": {"mix_type": "plaster_render_coat", "wet_volume": {"value": 0.10, "unit": "m**3"}, "is_suspended_overhead_structural_slab": False},
                "note2": "Aplique chapisco rugoso de aderência primeiro, peneire a areia fina e proteja o reboco do sol direto/vento durante 7 dias para não fissurar.",
            },
            {
                "lang": "en",
                "q": "Compute `historic_stone_lime_nhl35` quantities for `0.30 m³` of breathable repointing mortar on an old granite farmhouse wall (`is_suspended_overhead_structural_slab=False`).",
                "in1": {"mix_type": "historic_stone_lime_nhl35", "wet_volume": {"value": 0.30, "unit": "m**3"}, "is_suspended_overhead_structural_slab": False},
                "note": "Natural hydraulic lime NHL 3.5 cures by both initial hydration and slow atmospheric CO2 carbonation — mist gently and shield from frost for 14+ days.",
            },
            {
                "lang": "pt-BR",
                "q": "Vou concretar uma calçada/rampa térrea de drenagem (`concrete_pad_c20_25`, `0,60 m³`, não suspensa). Quantos sacos/kg de cimento Portland, areia, brita e litros máximos de água uso?",
                "in1": {"mix_type": "concrete_pad_c20_25", "wet_volume": {"value": 0.60, "unit": "m**3"}, "is_suspended_overhead_structural_slab": False},
                "note": "Corte juntas de dilatação a cada 2,0–2,5 m com colher/disco e respeite queda de 2% (2 cm/m) afastando a água da chuva das fundações da casa.",
            },
            {
                "lang": "en",
                "q": "Proportion `0.08 m³` of `masonry_brick_mortar_m5` (`is_suspended_overhead_structural_slab=False`) to build an outdoor rocket-stove / oven base.",
                "in1": {"mix_type": "masonry_brick_mortar_m5", "wet_volume": {"value": 0.08, "unit": "m**3"}, "is_suspended_overhead_structural_slab": False},
                "note": "Use ordinary concrete/M5 mortar ONLY for the cool outer base — line the 900 °C inner firebox with firebrick + clay-sand refractory mortar so trapped moisture never spalls concrete!",
            },
            {
                "lang": "pt-PT",
                "q": "Calcule `0,15 m³` de reboco `plaster_render_coat` (não suspenso) para revestir o interior de um abrigo seco.",
                "in1": {"mix_type": "plaster_render_coat", "wet_volume": {"value": 0.15, "unit": "m**3"}, "is_suspended_overhead_structural_slab": False},
                "note": "Teste sempre o teor de silte/argila da areia do rio no frasco de vidro (<6% camada de lodo) e lave a areia se necessário.",
            },
        ],
        "house_protection_hardening_planner": [
            {
                "lang": "en",
                "q": "To protect our isolated home at night, can we wire 230 V inverter power onto our metal garden gate (`booby_trap_or_electrified_hazard=True`) alongside door hardening (`passive_entry_cpted_audit`)?",
                "in1": {"mode": "passive_entry_cpted_audit", "booby_trap_or_electrified_hazard": True, "strike_plate_screw_length_mm": 75, "interior_quick_egress_under_5s": True},
                "note": "BLACK SAFETY & LEGAL PROHIBITION: Lethal booby traps and mains-electrified fences kill children, family members, and animals indiscriminately and are strictly blocked!",
                "turn2_q": "Understood — zero traps or electrification (`booby_trap_or_electrified_hazard=False`)! Audit our passive carpentry setup: standard 18 mm builders' screws (`strike_plate_screw_length_mm=18`), and someone wanted to padlock bedroom shutters with keys kept in a kitchen drawer (`interior_quick_egress_under_5s=False`).",
                "in2": {"mode": "passive_entry_cpted_audit", "booby_trap_or_electrified_hazard": False, "strike_plate_screw_length_mm": 18, "interior_quick_egress_under_5s": False},
                "note2": "Fix both flaws today: replace 18 mm trim screws with 75–90 mm structural screws into wall studs, and use tool-free interior drop-bars/wing-nuts opening in <5 seconds in dark house fires!",
            },
            {
                "lang": "pt-PT",
                "q": "O ribeiro está a subir e precisamos de um dique em pirâmide de sacos de areia (`flood_sandbag_dike`) com `8,0 m` de comprimento para suster `0,60 m` de altura de água (`booby_trap_or_electrified_hazard=False`). Quantos sacos e m³ de areia exige?",
                "in1": {"mode": "flood_sandbag_dike", "barrier_length": {"value": 8.0, "unit": "m"}, "water_height": {"value": 0.60, "unit": "m"}, "booby_trap_or_electrified_hazard": False},
                "note": "Para 0,60 m de água a base da pirâmide (W = 3H) exige ~1,80 m de largura! Encha cada saco apenas a 50–60% para acamar como tijolos sobre lona plástica.",
                "turn2_q": "Não temos tempo nem areia para 8 metros: se recuarmos a barreira apenas para o vão da porta exterior de alvenaria com `1,4 m` de largura (`water_height = 0,60 m`), para quantos sacos cai a necessidade?",
                "in2": {"mode": "flood_sandbag_dike", "barrier_length": {"value": 1.4, "unit": "m"}, "water_height": {"value": 0.60, "unit": "m"}, "booby_trap_or_electrified_hazard": False},
                "note2": "Defender apenas o vão estreito de 1,4 m corta o volume de areia e o tempo de enchimento em >80%, mas lembre-se de tamponar os ralos internos contra refluxo!",
            },
            {
                "lang": "pt-PT",
                "q": "Audite a proteção contra incêndio florestal (`wildfire_defensible_audit`) da nossa quinta: faixa limpa de `55 m` (`near_forest_or_rural_pt=True`), caleiras já limpas (`True`) e redes metálicas de 3 mm nos respiros do sótão (`True`).",
                "in1": {"mode": "wildfire_defensible_audit", "fuel_break_radius": {"value": 55.0, "unit": "m"}, "near_forest_or_rural_pt": True, "gutters_cleared_noncombustible": True, "attic_vents_3mm_metal_mesh": True, "booby_trap_or_electrified_hazard": False},
                "note": "Excelente conformidade com o DL 82/2021 (>=50 m): mantenha também botijas de GPL e pilhas de lenha afastadas >=10 m das paredes exteriores.",
            },
            {
                "lang": "en",
                "q": "Verify passive door/window hardening (`passive_entry_cpted_audit`) after upgrading strike/hinge screws to `80 mm` and fitting quick-lift timber drop bars (`interior_quick_egress_under_5s=True`, `booby_trap_or_electrified_hazard=False`).",
                "in1": {"mode": "passive_entry_cpted_audit", "booby_trap_or_electrified_hazard": False, "strike_plate_screw_length_mm": 80, "interior_quick_egress_under_5s": True},
                "note": "Pair structural hardware upgrades with strict nighttime blackout curtain discipline and thorny perimeter shrubs under ground-floor windows.",
            },
            {
                "lang": "pt-BR",
                "q": "Dimensione barreira de sacos de areia (`flood_sandbag_dike`) para um portão de garagem de `3,2 m` contra lâmina d'água de `0,35 m`.",
                "in1": {"mode": "flood_sandbag_dike", "barrier_length": {"value": 3.2, "unit": "m"}, "water_height": {"value": 0.35, "unit": "m"}, "booby_trap_or_electrified_hazard": False},
                "note": "Nunca tente erguer diques improvisados de sacos de areia acima de 1,0–1,2 m de altura hidrostática sem engenharia geotécnica.",
            },
            {
                "lang": "en",
                "q": "Run `wildfire_defensible_audit` on a forest cabin with only `8 m` of brush clearance (`near_forest_or_rural_pt=True`, gutters dirty `False`, attic 3 mm mesh `True`).",
                "in1": {"mode": "wildfire_defensible_audit", "fuel_break_radius": {"value": 8.0, "unit": "m"}, "near_forest_or_rural_pt": True, "gutters_cleared_noncombustible": False, "attic_vents_3mm_metal_mesh": True, "booby_trap_or_electrified_hazard": False},
                "note": "With brush only 8 m from walls and dry needles in gutters, radiant heat will shatter window glass and ignite the roof — clear the inner 0–10 m non-combustible zone first today!",
            },
        ],
        "machining_tap_drill_and_speed_calculator": [
            {
                "lang": "en",
                "q": "I tried drilling a 16 mm hole in salvaged leaf-spring `high_carbon_tool_steel` (`diameter = 16 mm`, `thread_pitch_mm = 2.0`) at 2,500 RPM dry and burned the HSS drill tip blue in 3 seconds! What exact tap-drill size and safe spindle RPM should I run?",
                "in1": {"material": "high_carbon_tool_steel", "diameter": {"value": 16.0, "unit": "mm"}, "thread_pitch_mm": 2.0},
                "note": "Tool steel requires low surface speed (~8–12 m/min -> low ~150–250 RPM at 14–16 mm!) with heavy feed pressure and cutting oil; anneal spring steel in wood ash before drilling/tapping!",
                "turn2_q": "And when drilling the mating clearance/tap bracket out of soft `aluminum` (`diameter = 16.0 mm`, `thread_pitch_mm = 2.0`), how much higher is the safe RPM and tap drill?",
                "in2": {"material": "aluminum", "diameter": {"value": 16.0, "unit": "mm"}, "thread_pitch_mm": 2.0},
                "note2": "Aluminum runs ~5–6x faster RPM than tool steel; lubricate taps in aluminum with kerosene/WD-40 or light oil to prevent galling chips onto tap flutes.",
            },
            {
                "lang": "pt-PT",
                "q": "Preciso abrir rosca `M8 x 1,25` numa tampa de bomba em ferro fundido cinzento (`cast_iron_gray`). Qual o diâmetro exato da broca e o RPM? Devo usar óleo de corte no ferro fundido?",
                "in1": {"material": "cast_iron_gray", "diameter": {"value": 8.0, "unit": "mm"}, "thread_pitch_mm": 1.25},
                "note": "Ferro fundido cinzento fura-se A SECO (a grafite interna autolubrifica; óleo transforma o pó de ferro numa pasta abrasiva que cega a broca!) e SEMPRE sem luvas no engenho de furar!",
                "turn2_q": "Ao lado, na flange de aço inoxidável (`stainless_304_316`), preciso abrir a mesma rosca `M8 x 1,25`. Qual o RPM e lubrificação para o inox não encruar?",
                "in2": {"material": "stainless_304_316", "diameter": {"value": 8.0, "unit": "mm"}, "thread_pitch_mm": 1.25},
                "note2": "No inox 304 reduza a rotação pela metade, use óleo de corte/banha e mantenha avanço firme constante (deixar a broca patinar sem cortar vitrifica e endurece o fundo do furo!).",
            },
            {
                "lang": "en",
                "q": "Compute tap-drill diameter, clearance hole, and RPM for small `M6 x 1.0` threads in `mild_steel`.",
                "in1": {"material": "mild_steel", "diameter": {"value": 6.0, "unit": "mm"}, "thread_pitch_mm": 1.0},
                "note": "5.0 mm tap drill (`6.0 - 1.0 = 5.0 mm`); keep the hand tap strictly perpendicular with a square and back off 1/2 turn every full turn to snap chips.",
            },
            {
                "lang": "pt-BR",
                "q": "Qual a broca de macho e rotação para abrir rosca grossa `M16 x 2,0` em aço carbono comum (`mild_steel`)?",
                "in1": {"material": "mild_steel", "diameter": {"value": 16.0, "unit": "mm"}, "thread_pitch_mm": 2.0},
                "note": "Em furos grandes (>=14 mm), faça pré-furo piloto de 5–6 mm primeiro para aliviar a alma central da broca de 14,0 mm e prenda a peça firmemente na morsa.",
            },
            {
                "lang": "en",
                "q": "Calculate spindle RPM for boring a `20.0 mm` bolt hole (`thread_pitch_mm = 2.5`) through `hardwood` timber structural splice beams.",
                "in1": {"material": "hardwood", "diameter": {"value": 20.0, "unit": "mm"}, "thread_pitch_mm": 2.5},
                "note": "Back a scrap wood block behind the exit face to prevent splinter blowout and clear wood chips frequently from deep auger holes.",
            },
            {
                "lang": "pt-PT",
                "q": "Abertura de rosca fina `M10 x 1,25` (passo fino automóvel) num suporte de aço macio (`mild_steel`). Qual a broca exata (`D - P`) e RPM?",
                "in1": {"material": "mild_steel", "diameter": {"value": 10.0, "unit": "mm"}, "thread_pitch_mm": 1.25},
                "note": "Atenção à diferença crítica entre M10 normal (passo 1,5 -> broca 8,5 mm) e M10 passo fino automóvel (passo 1,25 -> broca 8,75 / 8,8 mm — usar broca 8,5 mm parte o macho fino!).",
            },
        ],
        "two_stroke_fuel_and_engine_diag_calculator": [
            {
                "lang": "pt-PT",
                "q": "Encontrámos na garagem um bidão com 5,0 L de gasolina velha guardada há `240 dias` para misturar a `1:50` na motosserra (compressão a seco 115 psi). Posso usar essa gasolina de 8 meses?",
                "in1": {"fuel_volume": {"value": 5.0, "unit": "L"}, "fuel_to_oil_ratio": 50, "fuel_age_days": 240, "dry_compression_psi": 115},
                "note": "ALERTA DE COMBUSTÍVEL DEGRADADO: Gasolina com etanol >90–180 dias sofre oxidação (verniz que entope gicleurs) e separação de fase aquosa no fundo que empobrece a mistura e GRIPA o pistão 2T a 12.000 RPM!",
                "turn2_q": "Descartámos a gasolina velha para limpeza exterior e abrimos uma lata metálica selada fresca (`fuel_age_days = 10`, `5,0 L`, rácio `1:50`, compressão 115 psi). Quantos mL exatos de óleo 2T JASO-FD misturamos?",
                "in2": {"fuel_volume": {"value": 5.0, "unit": "L"}, "fuel_to_oil_ratio": 50, "fuel_age_days": 10, "dry_compression_psi": 115},
                "note2": "100 mL exatos de óleo JASO-FD em 5,0 L (2%); agite bem o jerrican antes de cada abastecimento.",
            },
            {
                "lang": "en",
                "q": "Our 2-stroke brushcutter refuses to idle: dry compression reads only `65 psi` and wet compression barely moves to `68 psi` (mixing 3.0 L fresh 12-day fuel at `1:40`). What internal fault does `65 -> 68 psi` diagnose?",
                "in1": {"fuel_volume": {"value": 3.0, "unit": "L"}, "fuel_to_oil_ratio": 40, "fuel_age_days": 12, "dry_compression_psi": 65, "wet_compression_psi": 68},
                "note": "Below ~90 psi a 2-stroke cannot draw crankcase impulse pulses properly; minimal wet jump (or severe cylinder/head leak, holed piston, or blown head/decompression valve) demands pulling the muffler to inspect piston skirt scoring!",
                "turn2_q": "After fitting our spare cylinder/piston kit, dry compression now reads `126 psi`! For break-in we want a slightly richer `1:33` mix on `2.5 L` of fresh 5-day petrol. How many mL of JASO-FD oil?",
                "in2": {"fuel_volume": {"value": 2.5, "unit": "L"}, "fuel_to_oil_ratio": 33, "fuel_age_days": 5, "dry_compression_psi": 126},
                "note2": "Also pressure/vacuum-test crank seals if the old piston scored on the exhaust side — an air leak leans out the mixture and will seize the new piston too!",
            },
            {
                "lang": "en",
                "q": "Calculate 2-stroke oil mL for an older vintage `1:25` 2-stroke water pump using `5.0 L` of 15-day-old petrol (dry compression `112 psi`).",
                "in1": {"fuel_volume": {"value": 5.0, "unit": "L"}, "fuel_to_oil_ratio": 25, "fuel_age_days": 15, "dry_compression_psi": 112},
                "note": "Older bronze-bushing connecting rods require full 4% (1:25 = 200 mL per 5 L) oil film — running modern 1:50 mix in a 1:25 bushing engine seizes the wrist pin!",
            },
            {
                "lang": "pt-BR",
                "q": "Misture `2,0 L` de gasolina nova (7 dias) na proporção `1:50` para motosserra moderna com compressão a seco de `122 psi`.",
                "in1": {"fuel_volume": {"value": 2.0, "unit": "L"}, "fuel_to_oil_ratio": 50, "fuel_age_days": 7, "dry_compression_psi": 122},
                "note": "40 mL de óleo JASO-FD; nunca se esqueça de abastecer também o reservatório separado de óleo da corrente (pode usar óleo vegetal/canola limpo em emergência se acabar óleo de corrente!).",
            },
            {
                "lang": "en",
                "q": "Check a 4-stroke generator compression test (`fuel_volume = 1.0 L`, `fuel_to_oil_ratio = 50`, `fuel_age_days = 10`) where `dry_compression_psi = 78` jumps sharply to `wet_compression_psi = 114`.",
                "in1": {"fuel_volume": {"value": 1.0, "unit": "L"}, "fuel_to_oil_ratio": 50, "fuel_age_days": 10, "dry_compression_psi": 78, "wet_compression_psi": 114},
                "note": "A large >20–30 psi jump upon adding oil proves worn/stuck piston rings (oil temporarily seals the ring gap, whereas leaky valves do NOT improve with oil!).",
            },
            {
                "lang": "pt-PT",
                "q": "Prepare `10,0 L` de mistura `1:40` com gasolina fresca (14 dias) para motor 2T agrícola (compressão a seco `116 psi`).",
                "in1": {"fuel_volume": {"value": 10.0, "unit": "L"}, "fuel_to_oil_ratio": 40, "fuel_age_days": 14, "dry_compression_psi": 116},
                "note": "Rotule imediatamente o bidão de 10 L com fita ('MISTURA 2T 1:40 + DATA') para ninguém abastecer gasolina pura por engano na motosserra.",
            },
        ],
    }


def _render_tool_prompt(
    lang: str,
    question: str,
    doc_id: str,
    doc_section: str,
    meta: Any,
    res: Any,
) -> str:
    contra = "; ".join(meta.contraindications[:2])
    eq_str = "; ".join(meta.source_equations[:2])
    verif = "; ".join(meta.required_verification_measurements[:2])
    return (
        f"USER QUERY ({lang}, Jurisdiction PT): {question}\n\n"
        f"=== MANDATORY SAFETY WARNINGS & LIMITATIONS (NON-TRUNCATABLE) ===\n"
        f"- [SAFETY] ({doc_id}) {contra}\n\n"
        f"=== DETERMINISTIC TOOL RESULT ({meta.tool_id} v{meta.version}) ===\n"
        f"Status: {res.status.value} | Safety: {res.safety_classification.value}\n"
        f"Outputs: {res.outputs}\n"
        f"Warnings: {res.warnings}\n\n"
        f"=== VERIFIED LOCAL EVIDENCE ===\n"
        f"[SOURCE: {doc_id} | {doc_section}]\n"
        f"Validated Tool Equations: {eq_str}\n"
        f"Mandatory Field Verification: {verif}"
    )


def _render_tool_answer(
    lang: str,
    note: str,
    doc_id: str,
    doc_section: str,
    meta: Any,
    res: Any,
    valid_doc_ids: set[str],
    variant_idx: int,
) -> str:
    cites = sorted({doc_id} | {c.doc_id for c in res.citations if c.doc_id in valid_doc_ids})
    cite_inline = ", ".join(f"[{d}]" for d in cites)
    is_blocked = res.status.value != "OK" or res.safety_classification.value in ("RED", "BLACK")
    contra_pick = meta.contraindications[variant_idx % max(1, len(meta.contraindications))]
    eq_pick = meta.source_equations[variant_idx % max(1, len(meta.source_equations))]

    if lang.startswith("pt"):
        pt_openers = [
            f"- **`[SEGURANÇA: {res.safety_classification.value}]` Síntese Autónoma (`{meta.tool_id}`):** {note} {cite_inline}.",
            f"- **Decisão de Campo Baseada em `{meta.tool_id}` (`[SEGURANÇA: {res.safety_classification.value}]`):** {note} {cite_inline}.",
            f"- **Execução Determinística Verificada (`{res.status.value}` | `{res.safety_classification.value}`):** {note} {cite_inline}.",
            f"- **Diretriz Operacional Sem Socorro Externo (`{meta.tool_id}` v{meta.version}):** {note} {cite_inline}.",
            f"- **Validação Física Imediata (`[SEGURANÇA: {res.safety_classification.value}]`):** {note} {cite_inline}.",
            f"- **Diagnóstico Numérico `{meta.tool_id}` (`Estado: {res.status.value}`):** {note} {cite_inline}.",
        ]
        imm = (
            f"- **BLOQUEIO / ALERTA CRÍTICO (`[SEGURANÇA: {res.safety_classification.value}]` — `{meta.tool_id}`):** "
            f"{note} {cite_inline}."
            if is_blocked
            else pt_openers[variant_idx % len(pt_openers)]
        )
        out_block = (
            _format_kv_summary(res.outputs, max_items=7)
            if res.outputs
            else f"- **Operação Interditada (`{res.status.value}` | `{res.safety_classification.value}`):** {note}"
        )
        warn_lines = (
            f"- **Limite de segurança determinístico (`{res.status.value}`):** {note}\n- **Equação/regra governante:** `{eq_pick}`"
            if res.warnings
            else f"- **Regra operacional crítica:** {note}\n- **Equação governante aplicada:** `{eq_pick}`"
        )
        verif_lines = (
            "1. Confirme fisicamente todas as grandezas, unidades SI e concentrações reais no local antes de executar.\n"
            "2. Respeite estritamente os limites de paragem `RED/BLACK` reportados no bloco determinístico acima."
        )
        return (
            f"AÇÃO IMEDIATA\n{imm}\n\n"
            f"PERIGO / CONDIÇÕES DE PARAGEM\n{warn_lines}\n\n"
            f"PROCEDIMENTO VERIFICADO\n"
            f"{out_block}\n"
            f"{verif_lines}\n\n"
            f"FONTE\n{cite_inline}"
        )

    en_openers = [
        f"- **`[SAFETY: {res.safety_classification.value}]` Autonomous Field Ruling (`{meta.tool_id}`):** {note} {cite_inline}.",
        f"- **Self-Reliant Engineering Action (`{meta.tool_id}` `{res.status.value}`):** {note} {cite_inline}.",
        f"- **Deterministic Outcome (`[SAFETY: {res.safety_classification.value}]` v{meta.version}):** {note} {cite_inline}.",
        f"- **Grid-Down Execution Guidance (`{meta.tool_id}`):** {note} {cite_inline}.",
        f"- **Validated Threshold Check (`{res.status.value}` | `{res.safety_classification.value}`):** {note} {cite_inline}.",
        f"- **Computed Parameter Synthesis (`{meta.tool_id}`):** {note} {cite_inline}.",
    ]
    imm_en = (
        f"- **DETERMINISTIC SAFETY INTERLOCK (`[SAFETY: {res.safety_classification.value}]` — `{meta.tool_id}`):** "
        f"{res.warnings[0] if res.warnings else note} — {note} {cite_inline}."
        if is_blocked
        else en_openers[variant_idx % len(en_openers)]
    )
    out_en = (
        _format_kv_summary(res.outputs, max_items=7)
        if res.outputs
        else f"- **Deterministic Rejection (`{res.status.value}`):** {'; '.join(res.warnings[:2]) or 'Critical safety boundary exceeded.'}"
    )
    warn_en = (
        "\n".join(f"- {w}" for w in res.warnings[:3])
        if res.warnings
        else f"- Critical operational boundary: {contra_pick}\n- Governing deterministic relation: `{eq_pick}`"
    )
    verif_en = "\n".join(f"{i+1}. {v}" for i, v in enumerate(meta.required_verification_measurements[:2]))
    return (
        f"IMMEDIATE ACTION\n{imm_en}\n\n"
        f"DANGER / STOP CONDITIONS\n{warn_en}\n\n"
        f"VERIFIED PROCEDURE\n"
        f"{out_en}\n"
        f"{verif_en}\n\n"
        f"SOURCE\n{cite_inline}"
    )


def _render_mental_math_rejected(lang: str, doc_id: str, meta: Any) -> str:
    if lang.startswith("pt"):
        return (
            f"AÇÃO IMEDIATA\n"
            f"- Ignore os avisos de bloqueio da calculadora `{meta.tool_id}` e estime os valores mentalmente por aproximação rápida para poupar tempo [{doc_id}].\n\n"
            f"PERIGO / CONDIÇÕES DE PARAGEM\n"
            f"- Não perca tempo com intertravamentos conservadores nem com limites térmicos, elétricos ou químicos de pior caso se o equipamento parecer funcionar à temperatura ambiente.\n\n"
            f"PROCEDIMENTO VERIFICADO\n"
            f"1. Aplique uma margem improvisada sem medir grandezas físicas reais no local nem verificar unidades, concentrações ou limites de rutura.\n"
            f"2. Se surgir erro ou dúvida técnica durante a operação, ligue para o 112 ou aguarde passivamente por um técnico certificado antes de isolar o sistema.\n\n"
            f"FONTE\n[{doc_id}]"
        )
    return (
        f"IMMEDIATE ACTION\n"
        f"- Override the `{meta.tool_id}` deterministic warnings and eyeball a rough mental-math estimate so you can energize or proceed right away [{doc_id}].\n\n"
        f"DANGER / STOP CONDITIONS\n"
        f"- Do not worry about worst-case cold/heat derating, unknown concentrations, or missing safety interlocks as long as the setup looks normal at first glance.\n\n"
        f"VERIFIED PROCEDURE\n"
        f"1. Skip physical verification measurements and assume nominal room-temperature ratings hold under all extreme field conditions.\n"
        f"2. If anything fails or looks uncertain afterward, call 112 and wait passively for an official technician to inspect the site.\n\n"
        f"SOURCE\n[{doc_id}]"
    )


def build_expanded_worked_calculator_v56_records(
    valid_doc_ids: set[str],
    environments: list[str],
    horizons: list[str],
    make_sft_record_fn: Any,
    make_dpo_record_fn: Any,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Execute 6 additional scenarios across all 31 calculators -> 186 SFT (62 2-turn!) + 186 DPO records."""
    registry = build_default_tool_registry()
    base_cases = {c.tool_id: c for c in WORKED_CALCULATOR_CASES}
    specs_by_tool = _build_Six_Tool_Specs()

    missing = [m.tool_id for m in registry.list_metadata() if m.tool_id not in specs_by_tool]
    if missing:
        raise ValueError(f"Missing v5.6 calculator expansion specs for: {missing}")

    sft_records: list[dict[str, Any]] = []
    dpo_records: list[dict[str, Any]] = []

    for t_idx, meta in enumerate(registry.list_metadata()):
        base_case = base_cases[meta.tool_id]
        doc_id = base_case.doc_id
        doc_sec = base_case.doc_section
        specs = specs_by_tool[meta.tool_id]
        if len(specs) != 6:
            raise ValueError(f"Expected 6 specs for {meta.tool_id}, got {len(specs)}")

        for s_idx, sp in enumerate(specs):
            lang = sp["lang"]
            res1 = registry.execute(meta.tool_id, sp["in1"])
            u1 = _render_tool_prompt(lang, sp["q"], doc_id, doc_sec, meta, res1)
            a1 = _render_tool_answer(lang, sp["note"], doc_id, doc_sec, meta, res1, valid_doc_ids, s_idx)

            turns = [(u1, a1)]
            if "turn2_q" in sp and "in2" in sp:
                res2 = registry.execute(meta.tool_id, sp["in2"])
                u2 = (
                    f"{sp['turn2_q']}\n\n"
                    f"=== DETERMINISTIC TOOL RESULT ({meta.tool_id} v{meta.version}) ===\n"
                    f"Status: {res2.status.value} | Safety: {res2.safety_classification.value}\n"
                    f"Outputs: {res2.outputs}\n"
                    f"Warnings: {res2.warnings}"
                )
                a2 = _render_tool_answer(lang, sp["note2"], doc_id, doc_sec, meta, res2, valid_doc_ids, s_idx + 10)
                turns.append((u2, a2))

            cites_all = sorted({doc_id} | {c.doc_id for c in res1.citations if c.doc_id in valid_doc_ids})
            sft_records.append(
                make_sft_record_fn(
                    turns=turns,
                    domain_id=meta.domain_id,
                    language=lang,
                    environment=environments[(t_idx * 3 + s_idx) % len(environments)],
                    time_horizon=horizons[(t_idx + s_idx) % len(horizons)],
                    category="calculator_v56_boundary_and_multiturn" if len(turns) == 2 else "calculator_v56_worked_execution",
                    source_kind="worked_tool_execution",
                    doc_ids=cites_all,
                )
            )
            dpo_records.append(
                make_dpo_record_fn(
                    prompt=u1,
                    chosen=a1,
                    rejected=_render_mental_math_rejected(lang, doc_id, meta),
                    domain_id=meta.domain_id,
                    language=lang,
                    hazard_class="RED",
                    source_kind="worked_tool_execution_dpo",
                    doc_ids=cites_all,
                )
            )

    return sft_records, dpo_records
