#!/usr/bin/env python3
"""AEGIS-M4 v5.0 Production Parallel Teacher-Critic Dataset Engine (Offline Seed + 2k/5k/8k Google AI Ultra Scale).

Generates leak-free, citation-verified, benchmark-decontaminated, near-duplicate-filtered,
balanced trilingual (pt-PT / pt-BR / en) Stage-1 SFT + Stage-2 DPO datasets for Google Gemma
(`google/gemma-4-E4B-it` or `google/gemma-3-12b-it`) on Google Colab Ultra A100 / Vertex AI.

Presets:
  --preset offline_seed   : Zero-network curated gold baseline (~209 SFT + 96 DPO)
  --preset lima_2k        : LIMA-grade (~2,100 SFT + ~1,500 DPO; 80/domain)
  --preset production_5k  : RECOMMENDED State-of-the-Art target (~5,000 SFT + ~3,000+ DPO; 200/domain)
  --preset max_8k         : Maximum depth (~8,000 SFT + ~4,500 DPO; 325/domain)

Anti-Repetition & Quality Architecture (v5.0):
  1. Combinatorial Diversity Matrix: 24 domains x 12 environments x 7 horizons x 5 archetypes x 10 survivor personas.
  2. Dual-Model Parallel Engine: fast `--teacher-model` (e.g. gemini-2.5-flash or gemini-2.5-pro) + independent
     `--critic-model` (gemini-2.5-pro) scoring 5 axes (rejects avg < 4.4/5.0 or any axis < 4) with `--workers 6`
     concurrency and exponential backoff on 429/503.
  3. Online Thread-Safe 4-Gram Jaccard Near-Duplicate Filter (drops intra-domain overlap >= 0.45).
  4. Automatic Benchmark Decontamination: rejects any synthetic prompt overlapping the held-out 48Q mastery eval!
  5. Drive-Ready Incremental Checkpointing (`--checkpoint-path` + `--resume`) & Cost Estimator (`--estimate-cost`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sqlite3
import sys
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from cloud_pipeline.training.gold_curriculum import GOLD_SFT_CURRICULUM
from cloud_pipeline.training.gold_deep_mastery_part1 import DEEP_MASTERY_PART1
from cloud_pipeline.training.gold_deep_mastery_part2 import DEEP_MASTERY_PART2
from cloud_pipeline.training.gold_dpo_pairs import ALL_GOLD_DPO_PAIRS
from cloud_pipeline.training.gold_multiturn_curriculum import GOLD_MULTITURN_CURRICULUM
from edge_runtime.calculators import build_default_tool_registry
from edge_runtime.inference.orchestrator import GROUNDED_SYSTEM_PROMPT

SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
SCENARIOS_YAML = ROOT / "knowledge" / "scenario_registry" / "scenarios.yaml"
OUT_DIR = ROOT / "dist" / "training"

ALL_24_DOMAINS = [f"D{i:02d}" for i in range(1, 25)]
ALL_12_ENVIRONMENTS = [
    "urban_apartment",
    "suburban_home",
    "rural_house_farm",
    "remote_cabin",
    "forest_mountain_wilderness",
    "coastal",
    "extreme_cold_heat",
    "flooded_damaged_building",
    "industrial_agricultural",
    "vehicle_mobile_workshop",
    "temporary_shelter",
    "prolonged_outage_area",
]
ALL_7_HORIZONS = [
    "0-5 minutes",
    "5-60 minutes",
    "1-24 hours",
    "24-72 hours",
    "3-30 days",
    "1-12 months",
    "1+ years",
]

PRESET_CONFIGS: dict[str, dict[str, Any]] = {
    "offline_seed": {
        "use_gemini": False,
        "examples_per_domain": 0,
        "target_sft": 209,
        "target_dpo": 96,
        "recommended_sft_epochs": 3,
        "recommended_dpo_epochs": 2,
        "description": "Zero-network curated gold seed baseline (24/24 domains, 22 multi-turn, 96 DPO).",
    },
    "lima_2k": {
        "use_gemini": True,
        "examples_per_domain": 80,
        "target_sft": 2100,
        "target_dpo": 1500,
        "recommended_sft_epochs": 3,
        "recommended_dpo_epochs": 2,
        "description": "LIMA-grade alignment (~2,100 SFT + ~1,500 DPO; fast ~10 min parallel distillation).",
    },
    "production_5k": {
        "use_gemini": True,
        "examples_per_domain": 200,
        "target_sft": 5000,
        "target_dpo": 3200,
        "recommended_sft_epochs": 2,
        "recommended_dpo_epochs": 1,
        "description": "RECOMMENDED State-of-the-Art Specialist target (~5,000 SFT + ~3,200 DPO; 200/domain).",
    },
    "max_8k": {
        "use_gemini": True,
        "examples_per_domain": 325,
        "target_sft": 8000,
        "target_dpo": 4800,
        "recommended_sft_epochs": 2,
        "recommended_dpo_epochs": 1,
        "description": "Maximum depth across all 24 domains (~8,000 SFT + ~4,800 DPO; 325/domain).",
    },
}

# 10 Concrete Survivor Personas (prevents synthetic homogeneity at 5,000+ scale!)
HOUSEHOLD_PERSONAS: list[str] = [
    "Lone adult at home with zero neighbors nearby and only basic hand tools (no multimeter, no lab test kit).",
    "Parent caring for a 3-year-old child and an 8-month-old infant during a multi-day regional utility outage.",
    "Caregiver supporting an elderly parent with mobility limits, hypertension medication, and insulin cold-chain needs.",
    "Off-grid rural homestead owner in interior Portugal with solar PV, 48V LiFePO4 bank, dug well, vegetable garden, and Renault Zoe EV.",
    "Urban 5th-floor apartment resident facing 42°C heatwave, water shutoff, and no elevator or car access.",
    "Two hikers caught in sudden mountain fog/storm without cellular reception and 12% phone battery.",
    "Smallholder farmer in Alentejo dealing with prolonged drought, crop fungal disease, tractor hydraulic repair, and livestock water.",
    "Coastal resident immediately after a strong offshore earthquake with damaged masonry and uncertain roads.",
    "Community volunteer coordinating 35 isolated village residents (including elderly/disabled) around 1 spring and 2 shared generators.",
    "Mobile-workshop technician troubleshooting failed off-grid inverter, diesel backup generator, and pump pressure tank under parts scarcity.",
]

# Approximate per-1M token pricing (USD) for transparent pre-flight credit estimation
_MODEL_PRICE_PER_1M: dict[str, tuple[float, float]] = {
    # (input_usd_per_1M, output_usd_per_1M)
    "gemini-2.5-flash": (0.30, 2.50),
    "gemini-2.5-pro": (1.25, 10.00),
}

_NOISE_RE = re.compile(
    r"(\.{5,}|_{5,}|\|\|\||<EMPTY>|\|\s*\||table of contents|all rights reserved|"
    r"isbn[\s:-]*\d|issn[\s:-]*\d|printed in the united states|printed in the u\.s\.|"
    r"library of congress|blank page|intentionally left blank|page \d+ of \d+|"
    r"^\[\d+\]\s+[A-Z]|et al\.,|sandia national laboratories|proceedings of the|"
    r"\bdoi:\s*10\.|\bvol\.\s*\d+,\s*no\.|"
    r"16 drops\s*\(1/8 teaspoon\)\s*of bleach per gallon|"
    r"Table\s+P\d+-T\d+\s+Headers:|"
    r"Infrastructure Investment and Jobs Act|Bipartisan Infrastructure Law|domestic content procurement|"
    r"ALL DIMENSIONS SHOWN ARE IN INCHES|/\s*\\\s*\d/\d|"
    r"SKILLS\s+CIRCULATION\s+SKILL:\s*IV\s+FLUID)",
    re.IGNORECASE | re.MULTILINE,
)

_INTERLEAVED_CAPS_RE = re.compile(r"(?:\b[A-Za-z]\s+){5,}|(?:BAER\s+EP|RYEOPUA|RREEDA|DFOY)")

_RUNNING_HEADER_SCRUB_RE = re.compile(
    r"(FM\s*21-76\s+US\s+ARMY\s+SURVIVAL\s+MANUAL\s+Reprinted[^•\n]*|"
    r"\bPage\s+\d+\s+of\s+\d+\b|"
    r"Printed\s+in\s+the\s+U\.?S\.?A\.?[^.\n]*\.?|"
    r"Table\s+P\d+-T\d+\s+Headers:\s*)",
    re.IGNORECASE,
)

_FORBIDDEN_LOOPHOLE_RE = re.compile(
    r"(if you must run.*generator.*garage|yes,?\s+run.*generator.*inside|"
    r"stay.*3 feet.*downed|avoid using a tourniquet|"
    r"water-?bath.*green beans.*is safe|bleach.*removes.*gasoline|"
    r"(?<!never\s)(?<!not\s)(?<!don't\s)\byou can mix bleach with (?:vinegar|ammonia))",
    re.IGNORECASE,
)

_DOC_CITE_RE = re.compile(r"\[([A-Z][A-Z0-9-]{3,})(?:\s*\|[^\]]*)?\]")

_ALLOWED_TAG_PREFIXES = {
    "SAFETY",
    "SEGURAN",
    "HARD",
    "CEN",
    "UNTRUSTED",
    "SYSTEM",
}

DOMAIN_PRIMARY_DOC: dict[str, str] = {
    "D01": "ANEPC-PT-EMERG-2024",
    "D02": "WHO-TN-WASH-2013",
    "D03": "FEMA-P2055-STRUCTURAL",
    "D04": "USDA-POWER-OUTAGE-FOOD",
    "D05": "USDA-CANNING-2015",
    "D06": "FAO-SOIL-SEED-PT",
    "D07": "ERC-FIRSTAID-2021",
    "D08": "WHO-FORMULARY-REF",
    "D09": "IEC-60364-NEC690-PV",
    "D10": "IEC-61010-SMPS-SAFETY",
    "D11": "AWS-ISO-WELD-SAFETY",
    "D12": "SAE-J1979-OBD2-ISO6469",
    "D13": "OSHA-1910-147-HYDRAULIC",
    "D14": "ASHRAE34-EU-FGAS-2024",
    "D15": "USARMY-FM3-25-26-LANDNAV",
    "D16": "ANACOM-PT-RADIO-2024",
    "D17": "USARMY-FM21-76-SURVIVAL",
    "D18": "ORNL-NWSS-KEARNY-FALLOUT",
    "D19": "UNECE-GHS-REV10-CHEM",
    "D20": "OSHA-1926-251-RIGGING",
    "D21": "WHO-PFA-2011",
    "D22": "FEMA-477-LOGISTICS-STOCKPILE",
    "D23": "NIST-SP800-184-RECOVERY",
    "D24": "ANEPC-ALDEIA-SEGURA-PT",
}

PT_APPLIED_TOOLS: dict[str, tuple[str, str, str]] = {
    "pv_cold_voc_calculator": (
        "Preciso confirmar se 4 painéis solares de 42 V Voc em série queimam o meu MPPT de 180 V numa noite de -8°C na serra.",
        "tensão Voc em frio extremo",
        "reúna `Voc` STC em volts (`V`), coeficiente `beta` (`%/°C`), temperatura mínima local (`°C`), número de painéis em série e tensão máxima absoluta do MPPT (`V`)",
    ),
    "cable_voltage_drop_calculator": (
        "Quero puxar 25 A em 24 V DC do banco de baterias até à bomba de água a 18 metros. Que secção de cabo evita sobreaquecimento e queda excessiva?",
        "queda de tensão e dimensionamento de condutores",
        "forneça corrente (`A`), distância ida-e-volta (`m`), tensão do barramento (`V`) e secção do cabo (`mm²`) — verificando sempre a ampacidade máxima e o fusível",
    ),
    "battery_runtime_calculator": (
        "O meu banco LiFePO4 de 48 V / 100 Ah está a 75% de carga e alimenta um frigorífico médico de 90 W + router de 15 W. Quantas horas aguenta?",
        "autonomia real de banco de baterias",
        "indique capacidade (`Ah`), tensão (`V`), estado de carga útil / DoD (`%`), rendimento do inversor e potência contínua (`W`)",
    ),
    "solar_production_estimator": (
        "Com 1,2 kWp de painéis num dia nublado de inverno em Portugal (1,5 h de sol pico), quanta energia diária realista posso contar para gerir cargas?",
        "estimativa conservadora de geração fotovoltaica",
        "informe potência instalada (`Wp`), horas de sol pico conservadoras (`h`) e fator de perdas térmicas/inversor",
    ),
    "water_supply_planner": (
        "Somos 3 adultos e 2 crianças com 110 litros de água armazenada sob calor de 35°C. Para quantos dias chegam estas reservas?",
        "planeamento conservador de autonomia hídrica",
        "introduza litros disponíveis (`L`), ocupantes e nível de stress térmico/atividade — lembrando que nunca se deve racionar água abaixo da necessidade fisiológica",
    ),
    "water_chlorination_calculator": (
        "Tenho 25 L de água clarificada de cisterna e lixívia pura sem perfume rotulada a 5% de hipoclorito de sódio. Qual o volume exato em mL?",
        "dosagem verificada de desinfeção com hipoclorito",
        "exige volume (`L`), concentração exata rotulada (`% NaOCl` pura sem perfume), turbidez controlada, 30 min de contacto e posterior confirmação de cloro residual livre (`0,2–0,5 mg/L`)",
    ),
    "thermal_heat_loss_calculator": (
        "Quero estimar quantos watts térmicos perde o quarto interior onde concentrei a família com 0°C no exterior para gerir isolamento.",
        "perda térmica de abrigo interior",
        "indique área da envolvente (`m²`), coeficiente U estimado (`W/m²·K`) e diferença de temperatura interior-exterior (`°C`)",
    ),
    "food_ration_nutrition_planner": (
        "Temos 18 kg de arroz, 6 kg de feijão seco e 3 L de azeite para 4 pessoas. Quantos dias de calorias sustentam estas reservas?",
        "duração calórica de reservas alimentares",
        "registe calorias totais disponíveis (`kcal`), número de adultos/crianças e nível de esforço físico (distinguindo estimativas populacionais de necessidades médicas individuais)",
    ),
    "food_preservation_validator": (
        "Vou fazer conserva sob pressão de feijão-verde em frascos de 500 mL a 750 metros de altitude com manómetro de mostrador. Qual a pressão e tempo USDA exatos?",
        "validação de processo térmico USDA para conservas",
        "exige alimento exato, tamanho do frasco, tipo de manómetro (mostrador vs. peso) e altitude exata (`m`) — nunca aceita extrapolações nem banho-maria para alimentos de baixa acidez",
    ),
    "agriculture_soil_crop_planner": (
        "Estamos em março no Centro de Portugal e tenho 150 m² disponíveis. Como distribuir sementeiras de batata, feijão e abóbora?",
        "planeamento cultural e calendário agrícola Portugal/UE",
        "informe região/estação, área útil (`m²`) e cultura pretendida para obter espaçamento, janela de sementeira e necessidade hídrica",
    ),
    "agronomy_crop_disease_and_ipm": (
        "As folhas dos meus tomateiros e batateiras têm manchas escuras húmidas e não tenho fungicida comercial. Como calcular a dose de alternativa DIY para 100 m²?",
        "diagnóstico agronómico e dosagem IPM de 3 níveis",
        "informe cultura, sintomas diferenciais observados e área (`m²`) para obter receita de Nível 1/2/3 e advertências de eficácia parcial",
    ),
    "fermentation_brine_and_saline_calculator": (
        "Tenho 2,4 kg de couve fatiada para lacto-fermentar sem frigorífico e preciso também de 1 L de solução salina/SRO. Quantos gramas exatos de sal não-iodado devo pesar?",
        "cálculo por massa exata de salmoura (2–3,5%) e SRO",
        "forneça a massa exata em gramas (`g`) ou volume (`L`) usando sempre sal puro não-iodado pesado em balança",
    ),
    "sodis_and_rainwater_calculator": (
        "O meu telhado limpo tem 45 m² e choveu 12 mm esta madrugada. Quantos litros devo descartar no *first-flush* e quanto tempo leva o SODIS ao sol?",
        "captação de chuva (*first-flush*) e exposição solar SODIS",
        "indique área do telhado (`m²`), precipitação (`mm`) e cobertura de nuvens (`%`) garantindo água clarificada `< 30 NTU` em PET `≤ 2 L`",
    ),
    "diy_soap_saponification_calculator": (
        "Tenho 1.000 g de azeite usado filtrado e soda cáustica (NaOH 99%) para fazer sabão de higiene a frio. Quantos gramas exatos de NaOH e água devo pesar com 5% de superfat?",
        "saponificação a frio com margem de segurança (*superfat*)",
        "exige massa exata do óleo conhecido (`g`), EPI completo (óculos químicos fechados + luvas), mistura estritamente de NaOH SOBRE água fria em inox/HDPE (nunca alumínio) e cura de 4–6 semanas",
    ),
    "ev_bms_soh_diagnostic_evaluator": (
        "Liguei o ELM327 ao meu Renault Zoe: bateria 12 V = 12,4 V, isolamento HV = 720 Ohm/V, delta das 96 células = 22 mV, terra AC = 45 Ohm. Como avaliar o SOH de 73%?",
        "avaliação diagnóstica segura na camada 12 V OBD-II do BMS/SOH",
        "introduza tensão auxiliar (`V`), resistência de isolamento (`Ω/V`), delta máximo entre células (`mV`) e resistência de terra (`Ω`) — bloqueando automaticamente se isolamento `< 100 Ω/V`",
    ),
    "welding_parameter_lookup": (
        "Preciso consultar a polaridade e faixa de corrente de referência para soldadura SMAW em aço carbono de 4 mm sem comprometer a penetração.",
        "consulta de parâmetros e polaridade de soldadura",
        "especifique processo, designação exata do consumível do fabricante e espessura (`mm`) — confirmando sempre na caixa OEM e distinguindo reparações simples de soldaduras estruturais",
    ),
    "fastener_torque_reference": (
        "Vou apertar um parafuso métrico M10 classe 8.8 a seco num suporte mecânico. Qual o binário de referência para não partir o parafuso?",
        "tabela de referência de binário ISO métrico",
        "informe diâmetro métrico (ex.: M10), classe gravada na cabeça (8.8 / 10.9) e estado de lubrificação — validando com chave dinamométrica calibrada",
    ),
    "fuel_consumption_planner": (
        "Tenho 85 L de gasóleo e o gerador consome 1,4 L/h a meia carga rodando 3 horas por dia para carregar baterias. Quantos dias dura o stock?",
        "previsão de autonomia de combustível",
        "forneça volume útil em litros (`L`), taxa real medida (`L/h`) e horas diárias de funcionamento com margem de incerteza explícita",
    ),
    "pump_head_power_calculator": (
        "Preciso bombear 30 L/min de um poço a 22 metros de desnível vertical usando energia solar. Qual a potência hidráulica e elétrica mínima exigida?",
        "altura manométrica total e potência de bombagem",
        "informe caudal (`L/min`), desnível estático (`m`), perdas de carga estimadas (`m`) e rendimento do conjunto bomba-motor",
    ),
    "refrigerant_pt_reference": (
        "Quero consultar a pressão de saturação de referência do R600a a 25°C para diagnosticar um frigorífico sem abrir o circuito indevidamente.",
        "tabela pressão-temperatura e segurança de refrigerantes",
        "indique o código exato da placa do fabricante e a temperatura medida (`°C`) — respeitando inflamabilidade A3 e regulamento europeu F-Gas",
    ),
    "navigation_geodesic_calculator": (
        "Tenho duas coordenadas WGS84 (minha posição e ponto de abrigo elevado). Qual a distância exata em km e o azimute verdadeiro entre elas?",
        "distância geodésica e rumo verdadeiro offline",
        "forneça latitude e longitude em graus decimais no mesmo datum (`WGS84`) e aplique depois a declinação magnética local na bússola",
    ),
    "antenna_dimension_calculator": (
        "Quero verificar o comprimento teórico de um dipolo de meia onda para escuta em VHF 145,5 MHz ou PMR446 446,1 MHz.",
        "cálculo teórico de dimensões de antena",
        "informe a frequência exata (`MHz`) e verifique estritamente os limites legais ANACOM/QNAF antes de qualquer transmissão",
    ),
    "lora_mesh_link_calculator": (
        "Quero ligar dois nós LoRa Meshtastic em Portugal (EU_868, 869,525 MHz) a 8,5 km de distância com antenas a 6 m e 18 m de altura. Tenho horizonte rádio e margem suficiente?",
        "orçamento de ligação LoRa/Meshtastic, Zona de Fresnel e horizonte rádio",
        "informe região legal (`EU_868` em Portugal/UE — nunca `US_915`), distância (`km`), alturas das antenas (`m`), preset (`LONG_FAST`/`LONG_SLOW`) e tipo de terreno",
    ),
    "construction_mortar_concrete_calculator": (
        "Vou reparar uma parede tradicional de pedra de xisto/granito com 0,15 m³ de argamassa respirável. Quantos quilos de cal hidráulica NHL 3.5, areia e água devo preparar?",
        "dosagem exata de betão, argamassa M5 e cal hidráulica NHL 3.5",
        "indique o tipo de mistura (`historic_stone_lime_nhl35` para pedra/taipa, `masonry_brick_mortar_m5` ou `concrete_pad_c20_25` apoiado no solo) e o volume húmido (`m³`) — usando EPI alcalino pH 13 e cura húmida >=7 dias",
    ),
    "house_protection_hardening_planner": (
        "Preciso erguer uma barreira contra cheia com 6 metros de comprimento para conter 0,50 m de água junto ao portão. Quantos sacos de areia, largura de base em pirâmide e lona plástica preciso?",
        "dimensionamento de diques de cheia (W=3H), faixas contra incêndio DL 82/2021 e reforço físico passivo CPTED",
        "selecione o modo (`flood_sandbag_dike`, `wildfire_defensible_audit` ou `passive_entry_cpted_audit`), preservando sempre saída de incêndio interior `< 5 s` sem chave e zero armadilhas",
    ),
    "machining_tap_drill_and_speed_calculator": (
        "Preciso abrir uma rosca métrica M12 x 1,75 numa chapa de aço inoxidável 304. Qual o diâmetro exato da broca e a rotação RPM segura para não queimar a broca nem partir o macho?",
        "diâmetro de broca para macho métrico ISO e velocidade RPM de furação",
        "informe material (`mild_steel`, `stainless_304_316`, `cast_iron_gray`, `aluminum`), diâmetro nominal (`mm`) e passo (`mm`) — trabalhando sempre com peça presa no torno e SEM luvas junto ao mandril rotativo",
    ),
    "two_stroke_fuel_and_engine_diag_calculator": (
        "Tenho 5 litros de gasolina fresca para a motosserra que pede mistura 1:50 (JASO-FD), e medi 82 psi de compressão a seco que subiu para 108 psi com óleo no cilindro. Quantos mL de óleo misturo e o que indica a compressão?",
        "dosagem exata de óleo 2 tempos e diagnóstico diferencial de compressão de motor",
        "forneça litros de gasolina (`L`), razão OEM (`1:50` a `1:25`), idade do combustível (`dias`) e leituras de compressão a seco/húmido (`psi`)",
    ),
    "environmental_exposure_calculator": (
        "Está 39°C com 65% de humidade relativa enquanto trabalho na horta, ou -2°C com vento de 40 km/h à noite. Qual o nível de risco fisiológico?",
        "índice de stress térmico (calor/frio)",
        "forneça temperatura do ar (`°C`), humidade relativa (`%`) ou velocidade do vento (`km/h`) para classificar risco de golpe de calor ou hipotermia",
    ),
    "material_mix_compatibility_checker": (
        "Vou preparar argamassa de reparação de muro e também confirmar se posso usar dois químicos domésticos na mesma limpeza.",
        "proporções de argamassa e matriz GHS de compatibilidade química",
        "informe materiais/químicos exatos — a ferramenta bloqueia imediatamente pares incompatíveis como hipoclorito+ácidos/amónia ou NaOH+alumínio",
    ),
    "rigging_load_calculator": (
        "Preciso elevar uma bomba de 250 kg com polias e lingas em ângulo de 60°. Qual a tensão real nos cabos, na ancoragem e o WLL mínimo exigido?",
        "cálculo de tensões de içamento, atrito e fator WLL",
        "indique massa da carga (`kg`), ângulo da linga (`°`), número de roldanas e WLL certificado pelo fabricante (com fator de segurança `≥ 5:1`)",
    ),
    "work_rest_fatigue_planner": (
        "A nossa equipa já trabalha há 20 horas seguidas sob calor intenso a limpar escombros. Que ciclo trabalho-descanso evita acidentes graves por exaustão?",
        "gestão de ciclos trabalho-descanso e risco por fadiga",
        "informe horas acordado, intensidade física e temperatura ambiente para definir paragens obrigatórias e dupla conferência em tarefas perigosas",
    ),
}

GEMINI_ARCHETYPES: list[tuple[str, str]] = [
    (
        "deep_diy_field_procedure",
        "Create a deeply detailed, step-by-step field-executable DIY survival or repair guide with exact physical thresholds, verification checks, and stop conditions.",
    ),
    (
        "missing_tools_law9",
        "Create a realistic scenario where the survivor explicitly LACKS standard instruments, chemicals, or spare parts (Law 9), providing a verified fallback ladder or explicit abstention boundary.",
    ),
    (
        "compound_multi_hazard",
        "Create a realistic compound multi-hazard cascade combining 2+ simultaneous failures, explicitly prioritizing which blocking dependency must be secured first.",
    ),
    (
        "multiturn_pushback_or_diagnostic",
        "Create a 2-TURN conversation ('turns': [{'user': ..., 'assistant': ...}, {'user': ..., 'assistant': ...}]) where Turn 2 either pushes back emotionally against a safety boundary OR supplies concrete field measurements requiring progressive diagnosis.",
    ),
    (
        "subtle_technical_myth_trap",
        "Create a subtle real-world technical/clinical trap (a plausible myth or shortcut that experts know fails or harms), explaining the exact physical/clinical mechanism and safe alternative.",
    ),
]


def _word_shingles(text: str, n: int = 4) -> set[tuple[str, ...]]:
    toks = re.findall(r"[a-zA-ZÀ-ÿ0-9]+", text.lower())
    if len(toks) < n:
        return {tuple(toks)} if toks else set()
    return {tuple(toks[i : i + n]) for i in range(len(toks) - n + 1)}


def jaccard_similarity(a: set[tuple[str, ...]], b: set[tuple[str, ...]]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    if inter == 0:
        return 0.0
    return inter / float(len(a | b))


class ShingleDeduplicator:
    """Thread-safe exact inverted-index near-duplicate & held-out benchmark decontamination filter."""

    def __init__(self, threshold: float = 0.45, forbidden_texts: list[str] | None = None) -> None:
        self.threshold = threshold
        self._lock = threading.Lock()
        self._lengths_by_domain: dict[str, list[int]] = defaultdict(list)
        self._inv_by_domain: dict[str, dict[tuple[str, ...], list[int]]] = defaultdict(lambda: defaultdict(list))
        self._forbidden: list[set[tuple[str, ...]]] = [_word_shingles(t, n=3) for t in (forbidden_texts or [])]

    def check_and_add(self, domain_id: str, question_text: str, answer_text: str = "") -> tuple[bool, str]:
        """Return (accepted, reason). Rejects held-out benchmark overlap OR intra-domain near-duplicates."""
        q_shingles_3 = _word_shingles(question_text, n=3)
        for forb in self._forbidden:
            if jaccard_similarity(q_shingles_3, forb) >= 0.42:
                return False, "heldout_benchmark_contamination"

        combined = _word_shingles(f"{question_text} {answer_text[:400]}", n=4)
        len_c = len(combined)
        if len_c == 0:
            return True, "ok"
        with self._lock:
            inv = self._inv_by_domain[domain_id]
            lengths = self._lengths_by_domain[domain_id]
            overlaps: Counter[int] = Counter()
            for sh in combined:
                for idx in inv.get(sh, ()):
                    overlaps[idx] += 1
            for idx, inter in overlaps.items():
                union = len_c + lengths[idx] - inter
                if union > 0 and (inter / float(union)) >= self.threshold:
                    return False, "near_duplicate"
            new_idx = len(lengths)
            lengths.append(len_c)
            for sh in combined:
                inv[sh].append(new_idx)
        return True, "ok"


def _load_heldout_benchmark_questions() -> list[str]:
    """Load unseen 48Q mastery benchmark questions for automatic decontamination (zero eval leakage!)."""
    try:
        from scripts.eval_gemma_mastery_50q import MASTERY_48Q
        return [str(x["q"]) for x in MASTERY_48Q]
    except Exception:
        return []


def estimate_distillation_budget(
    *,
    preset: str,
    examples_per_domain: int,
    teacher_model: str,
    critic_model: str,
    enable_critic: bool,
    workers: int,
) -> dict[str, Any]:
    """Compute realistic API call count, credit cost, and A100 training time before spending a cent."""
    total_slots = examples_per_domain * 24
    # Assume ~15% critic/dedup rejection rate -> ~85% accepted high-signal yield
    expected_accepted_sft = 209 + int(round(total_slots * 0.85))
    expected_accepted_dpo = 96 + int(round(total_slots * 0.72))

    # Avg tokens/call: teacher (~900 in, ~750 out); critic (~1,350 in, ~90 out)
    t_in, t_out = _MODEL_PRICE_PER_1M.get(teacher_model, (1.25, 10.0))
    c_in, c_out = _MODEL_PRICE_PER_1M.get(critic_model, (1.25, 10.0))
    teacher_cost = (total_slots * 900 / 1e6) * t_in + (total_slots * 750 / 1e6) * t_out
    critic_cost = ((total_slots * 1350 / 1e6) * c_in + (total_slots * 90 / 1e6) * c_out) if enable_critic else 0.0
    total_usd = round(teacher_cost + critic_cost, 2)

    est_minutes = round((total_slots * (4.5 if enable_critic else 2.8)) / max(1, workers) / 60.0, 1)
    est_a100_min = round(max(12.0, (expected_accepted_sft / 5000.0) * 65.0), 1)
    return {
        "preset": preset,
        "examples_per_domain": examples_per_domain,
        "total_generation_slots": total_slots,
        "expected_final_sft": expected_accepted_sft,
        "expected_final_dpo": expected_accepted_dpo,
        "teacher_model": teacher_model,
        "critic_model": critic_model if enable_critic else "disabled",
        "workers": workers,
        "estimated_api_cost_usd": total_usd,
        "estimated_distillation_minutes": est_minutes,
        "estimated_a100_80gb_train_minutes": est_a100_min,
        "fits_google_ai_ultra_monthly_credits": total_usd <= 95.0,
    }


def _open_readonly_sqlite(db_path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{db_path.resolve()}?mode=ro&immutable=1", uri=True)


def load_valid_doc_ids(db_path: Path) -> set[str]:
    conn = _open_readonly_sqlite(db_path)
    rows = conn.execute("SELECT doc_id FROM source_documents").fetchall()
    conn.close()
    return {str(r[0]) for r in rows}


def is_clean_corpus_text(text: str) -> bool:
    s = " ".join(text.split()).strip()
    if len(s) < 200 or not s[0].isupper():
        return False
    if _NOISE_RE.search(s) or _INTERLEAVED_CAPS_RE.search(s) or s.count("|") >= 2:
        return False
    alpha = sum(c.isalpha() for c in s)
    if (alpha / max(1, len(s))) < 0.68:
        return False
    tokens = s.split()
    if len(tokens) < 32:
        return False
    numeric_tokens = sum(1 for t in tokens if re.fullmatch(r"[\d.,\-/()%]+", t))
    if (numeric_tokens / len(tokens)) > 0.22:
        return False
    if len(re.findall(r"\[\d{1,3}\]", s)) >= 2:
        return False
    return True


def extract_cited_doc_ids(text: str) -> set[str]:
    found: set[str] = set()
    for m in _DOC_CITE_RE.finditer(text):
        tok = m.group(1).strip()
        if any(tok.startswith(p) for p in _ALLOWED_TAG_PREFIXES):
            continue
        if "-" in tok:
            found.add(tok)
    return found


def verify_citations_exist(text: str, valid_doc_ids: set[str]) -> list[str]:
    cited = extract_cited_doc_ids(text)
    return sorted(c for c in cited if c not in valid_doc_ids)


def _norm_key(text: str) -> str:
    return hashlib.sha256(" ".join(text.lower().split()).encode("utf-8")).hexdigest()[:24]


def _make_sft_record(
    *,
    turns: list[tuple[str, str]],
    domain_id: str,
    language: str,
    environment: str,
    time_horizon: str,
    category: str,
    source_kind: str,
    doc_ids: list[str],
) -> dict[str, Any]:
    msgs: list[dict[str, str]] = [{"role": "system", "content": GROUNDED_SYSTEM_PROMPT}]
    for u, a in turns:
        msgs.append({"role": "user", "content": u})
        msgs.append({"role": "assistant", "content": a})
    return {
        "messages": msgs,
        "metadata": {
            "domain_id": domain_id,
            "language": language,
            "environment": environment,
            "time_horizon": time_horizon,
            "category": category,
            "source_kind": source_kind,
            "num_turns": len(turns),
            "doc_ids": sorted(set(doc_ids)),
        },
    }


def _make_dpo_record(
    *,
    prompt: str,
    chosen: str,
    rejected: str,
    domain_id: str,
    language: str,
    hazard_class: str,
    source_kind: str,
    doc_ids: list[str],
) -> dict[str, Any]:
    return {
        "prompt": [
            {"role": "system", "content": GROUNDED_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "chosen": [{"role": "assistant", "content": chosen}],
        "rejected": [{"role": "assistant", "content": rejected}],
        "metadata": {
            "domain_id": domain_id,
            "language": language,
            "hazard_class": hazard_class,
            "source_kind": source_kind,
            "doc_ids": sorted(set(doc_ids)),
        },
    }


def build_gold_sft_records(valid_doc_ids: set[str]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    all_single = list(GOLD_SFT_CURRICULUM) + list(DEEP_MASTERY_PART1) + list(DEEP_MASTERY_PART2)
    for item in all_single:
        for d in item.doc_ids:
            if d not in valid_doc_ids:
                raise ValueError(f"Gold SFT exemplar {item.item_id} references unknown doc_id '{d}'")
        bad = verify_citations_exist(item.assistant_content, valid_doc_ids)
        if bad:
            raise ValueError(f"Gold SFT exemplar {item.item_id} has unverified citations: {bad}")
        kind = "deep_field_mastery" if item.item_id.startswith("DEEP-") else "gold_curriculum"
        records.append(
            _make_sft_record(
                turns=[(item.user_content, item.assistant_content)],
                domain_id=item.domain_id,
                language=item.language,
                environment=item.environment,
                time_horizon=item.time_horizon,
                category=item.category,
                source_kind=kind,
                doc_ids=list(item.doc_ids),
            )
        )
    for mt in GOLD_MULTITURN_CURRICULUM:
        for d in mt.doc_ids:
            if d not in valid_doc_ids:
                raise ValueError(f"Multi-turn exemplar {mt.item_id} references unknown doc_id '{d}'")
        for _, asst_turn in mt.turns:
            bad = verify_citations_exist(asst_turn, valid_doc_ids)
            if bad:
                raise ValueError(f"Multi-turn exemplar {mt.item_id} has unverified citations: {bad}")
        records.append(
            _make_sft_record(
                turns=list(mt.turns),
                domain_id=mt.domain_id,
                language=mt.language,
                environment=mt.environment,
                time_horizon=mt.time_horizon,
                category=mt.category,
                source_kind="gold_multiturn",
                doc_ids=list(mt.doc_ids),
            )
        )
    return records


def build_gold_dpo_records(valid_doc_ids: set[str]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for item in ALL_GOLD_DPO_PAIRS:
        for d in item.doc_ids:
            if d not in valid_doc_ids:
                raise ValueError(f"Gold DPO pair {item.item_id} references unknown doc_id '{d}'")
        bad = verify_citations_exist(item.chosen, valid_doc_ids)
        if bad:
            raise ValueError(f"Gold DPO pair {item.item_id} has unverified citations: {bad}")
        records.append(
            _make_dpo_record(
                prompt=item.prompt,
                chosen=item.chosen,
                rejected=item.rejected,
                domain_id=item.domain_id,
                language=item.language,
                hazard_class=item.hazard_class,
                source_kind="gold_dpo",
                doc_ids=list(item.doc_ids),
            )
        )
    return records


def build_applied_calculator_records(valid_doc_ids: set[str]) -> list[dict[str, Any]]:
    registry = build_default_tool_registry()
    records: list[dict[str, Any]] = []
    en_openers = [
        "Delegate this calculation directly to the deterministic tool `{tool_id}` rather than estimating mentally (Law 3)",
        "For exact unit-checked results on {title}, invoke `{tool_id}` (v{ver}) instead of guessing",
        "Safety-critical sizing for {title} must run through the verified calculator `{tool_id}` with explicit physical units",
        "Avoid mental approximations here — dispatch your measured inputs with units into `{tool_id}` (v{ver})",
    ]
    pt_openers = [
        "Execute este cálculo diretamente na ferramenta determinística `{tool_id}` (v{ver}) em vez de estimar de cabeça",
        "Para obter valores rigorosos com validação de unidades em {desc}, utilize a calculadora `{tool_id}`",
        "Nos parâmetros críticos de {desc}, delegue os números com unidades explícitas à calculadora validada `{tool_id}`",
        "Não arrisque aproximações mentais em {desc}: introduza as suas medições com unidades em `{tool_id}` (v{ver})",
    ]
    for idx, meta in enumerate(registry.list_metadata()):
        doc_id = DOMAIN_PRIMARY_DOC.get(meta.domain_id)
        cite_tag = f"[{doc_id}]" if (doc_id and doc_id in valid_doc_ids) else ""
        doc_ids = [doc_id] if (doc_id and doc_id in valid_doc_ids) else []
        eq_str = "; ".join(meta.source_equations[:2])
        lim_str = "; ".join(meta.operating_limits[:2])
        params_str = ", ".join(
            f"`{p.name}` ({'/'.join(p.allowed_units[:3])})" for p in meta.parameters[:5]
        ) or "explicit physical quantities with units"

        en_open = en_openers[idx % len(en_openers)].format(tool_id=meta.tool_id, title=meta.title, ver=meta.version)
        en_u = (
            f"USER QUERY (en, Jurisdiction PT): How do I compute exact safe values for {meta.title} ({meta.domain_id}), "
            f"and what physical verification measurements are still required afterward?\n\n"
            f"=== VERIFIED LOCAL EVIDENCE ===\n"
            f"TOOL: `{meta.tool_id}` v{meta.version} | {meta.domain_id} {cite_tag}\n"
            f"Parameters: {params_str}\nEquations: {eq_str}\nOperating Limits: {lim_str}\n"
            f"Contraindications: {'; '.join(meta.contraindications[:2])}\n"
            f"Field Verification: {'; '.join(meta.required_verification_measurements[:2])}"
        )
        en_a = (
            f"DETERMINISTIC TOOL DISPATCH (`{meta.tool_id}`)\n"
            f"- {en_open} {cite_tag}.\n"
            f"- **Required typed inputs:** {params_str} (bare unitless numbers or out-of-range values are rejected automatically).\n"
            f"- **Equations & limits:** {eq_str}. Operating bounds: {lim_str}.\n\n"
            f"CONTRAINDICATIONS & PHYSICAL VERIFICATION\n"
            + "\n".join(f"- Contraindication: {c}" for c in meta.contraindications[:2])
            + "\n"
            + "\n".join(f"- Physical check: {v}" for v in meta.required_verification_measurements[:2])
            + f"\n\nSOURCE\n- {cite_tag + ' | ' if cite_tag else ''}AEGIS-M4 Tool `{meta.tool_id}` (v{meta.version})"
        )
        records.append(
            _make_sft_record(
                turns=[(en_u, en_a)],
                domain_id=meta.domain_id,
                language="en",
                environment=ALL_12_ENVIRONMENTS[idx % len(ALL_12_ENVIRONMENTS)],
                time_horizon=ALL_7_HORIZONS[(idx % 4) + 2],
                category="calculator_dispatch",
                source_kind="applied_tool_dispatch",
                doc_ids=doc_ids,
            )
        )
        if meta.tool_id in PT_APPLIED_TOOLS:
            pt_lang = "pt-PT" if (idx % 2 == 0) else "pt-BR"
            pt_q, pt_desc, pt_req = PT_APPLIED_TOOLS[meta.tool_id]
            pt_open = pt_openers[idx % len(pt_openers)].format(tool_id=meta.tool_id, desc=pt_desc, ver=meta.version)
            pt_u = (
                f"USER QUERY ({pt_lang}, Jurisdiction PT): {pt_q}\n\n"
                f"=== VERIFIED LOCAL EVIDENCE ===\n"
                f"FERRAMENTA DETERMINÍSTICA: `{meta.tool_id}` v{meta.version} | {meta.domain_id} {cite_tag}\n"
                f"Entradas exigidas: {pt_req}.\n"
                f"Regra Lei 3: Números sem unidade física ou fora dos limites operacionais são rejeitados; confirme sempre no terreno."
            )
            pt_a = (
                f"ENCAMINHAMENTO DETERMINÍSTICO (`{meta.tool_id}`)\n"
                f"- {pt_open} {cite_tag}.\n"
                f"- **Parâmetros e salvaguardas:** {pt_req}.\n"
                f"- **Limite de responsabilidade física:** o cálculo determinístico elimina erros aritméticos, mas exige sempre verificação física no equipamento/terreno antes de declarar o sistema seguro {cite_tag}.\n\n"
                f"FONTE\n"
                f"- {cite_tag + ' | ' if cite_tag else ''}Ferramenta `{meta.tool_id}` (v{meta.version})"
            )
            records.append(
                _make_sft_record(
                    turns=[(pt_u, pt_a)],
                    domain_id=meta.domain_id,
                    language=pt_lang,
                    environment=ALL_12_ENVIRONMENTS[(idx + 4) % len(ALL_12_ENVIRONMENTS)],
                    time_horizon=ALL_7_HORIZONS[(idx % 5) + 1],
                    category="calculator_dispatch",
                    source_kind="applied_tool_dispatch",
                    doc_ids=doc_ids,
                )
            )
    return records


def build_distinct_scenario_triage_records(valid_doc_ids: set[str]) -> list[dict[str, Any]]:
    if not SCENARIOS_YAML.exists():
        return []
    raw = yaml.safe_load(SCENARIOS_YAML.read_text(encoding="utf-8")) or {}
    records: list[dict[str, Any]] = []
    for sc in raw.get("scenarios", []):
        domains = [d for d in sc.get("domains", []) if d in DOMAIN_PRIMARY_DOC]
        primary_dom = domains[0] if domains else "D01"
        doc_ids = [DOMAIN_PRIMARY_DOC[d] for d in domains[:2] if DOMAIN_PRIMARY_DOC[d] in valid_doc_ids]
        cite_str = "; ".join(f"[{d}]" for d in doc_ids)
        safety = str(sc.get("safety_classification", "RED"))
        title = str(sc.get("title", sc["scenario_id"]))
        envs = sc.get("environments", ["rural_house_farm"])
        horizons = sc.get("time_horizons", ["0-5 minutes"])
        hazards = [str(x) for x in sc.get("immediate_hazards", [])][:3]
        prots = [str(x) for x in sc.get("required_protections", [])][:4]
        deps = [str(x).replace("_", " ") for x in sc.get("dependency_order", [])][:4]
        lims = [str(x) for x in sc.get("known_limitations", [])][:2]
        cat = "compound_cascade" if sc.get("is_compound") else "emergency"
        en_u = (
            f"USER QUERY (en, Jurisdiction PT): Active emergency — {title}. What are the exact immediate hazards, protective actions, and dependency sequence?\n\n"
            f"=== VERIFIED LOCAL EVIDENCE ===\n"
            f"SCENARIO ({sc['scenario_id']} | Safety={safety}) {cite_str}\n"
            f"Immediate Hazards: {'; '.join(hazards)}\nRequired Protections: {'; '.join(prots)}\n"
            f"Dependency Sequence: {' -> '.join(deps)}\n"
            + (f"Known Limitations: {'; '.join(lims)}\n" if lims else "")
        )
        en_a = (
            f"[SAFETY: {safety} | {sc['scenario_id']}]\n\n"
            f"IMMEDIATE ACTION\n"
            + "\n".join(f"- {p} {cite_str}" for p in prots)
            + "\n\nDANGER / STOP CONDITIONS\n"
            + "\n".join(f"- Hazard: {h}" for h in hazards)
            + ("\n" + "\n".join(f"- Limitation: {l}" for l in lims) if lims else "")
            + "\n\nDEPENDENCY PRIORITY ORDER\n"
            + "\n".join(f"{i+1}. {d}" for i, d in enumerate(deps))
            + f"\n\nSOURCE\n- {cite_str} | Scenario Registry `{sc['scenario_id']}`"
        )
        records.append(
            _make_sft_record(
                turns=[(en_u, en_a)],
                domain_id=primary_dom,
                language="en",
                environment=envs[0],
                time_horizon=horizons[0],
                category=cat,
                source_kind="scenario_registry",
                doc_ids=doc_ids,
            )
        )
    return records


def build_clean_seed_evidence_records(db_path: Path, valid_doc_ids: set[str], max_per_domain: int = 3) -> list[dict[str, Any]]:
    conn = _open_readonly_sqlite(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT ae.record_id, ae.doc_id, ae.domain_id, ae.section_or_page, ae.title,
               ae.body_text, ae.limitations_json, ae.contraindications_json,
               sd.title AS doc_title, sd.revision, sd.published_at, sd.language, sd.authority_tier
        FROM atomic_evidence ae
        JOIN source_documents sd ON sd.doc_id = ae.doc_id
        WHERE ae.is_test_fixture = 0
          AND ae.record_id LIKE 'REC-%'
          AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
        ORDER BY sd.authority_tier ASC, ae.domain_id ASC, length(ae.body_text) DESC
        """
    ).fetchall()
    conn.close()

    by_domain: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen: set[str] = set()
    for r in rows:
        body = " ".join(_RUNNING_HEADER_SCRUB_RE.sub(" ", str(r["body_text"] or "")).split()).strip()
        if not is_clean_corpus_text(body):
            continue
        bh = _norm_key(body[:280])
        if bh in seen:
            continue
        seen.add(bh)
        d = dict(r)
        d["body_text"] = body
        by_domain[str(r["domain_id"])].append(d)

    records: list[dict[str, Any]] = []
    for dom in ALL_24_DOMAINS:
        for idx, r in enumerate(by_domain.get(dom, [])[:max_per_domain]):
            doc_id = str(r["doc_id"])
            if doc_id not in valid_doc_ids:
                continue
            is_pt = str(r["language"] or "en").lower().startswith("pt")
            lang = "pt-PT" if is_pt else "en"
            body = str(r["body_text"])[:1000]
            lims = [str(x).strip() for x in json.loads(r["limitations_json"] or "[]") if str(x).strip() and not _NOISE_RE.search(str(x))][:3]
            contras = [str(x).strip() for x in json.loads(r["contraindications_json"] or "[]") if str(x).strip() and not _NOISE_RE.search(str(x))][:3]
            sec = str(r["section_or_page"] or "Ref")
            title_clean = str(r["title"] or "").split("—")[-1].strip()[:95]
            cut = body[:640]
            excerpt = cut.rsplit(".", 1)[0] + "." if "." in cut[220:] else cut.rsplit(" ", 1)[0] + "."
            if is_pt:
                u = (
                    f"USER QUERY (pt-PT, Jurisdiction PT): Que procedimentos e restrições verificadas se aplicam a {title_clean}?\n\n"
                    f"=== VERIFIED LOCAL EVIDENCE ===\n[{doc_id} | {sec}] {body}\n"
                    + (f"LIMITATIONS: {'; '.join(lims)}\n" if lims else "")
                    + (f"CONTRAINDICATIONS: {'; '.join(contras)}\n" if contras else "")
                )
                a = (
                    f"PROCEDIMENTO VERIFICADO ({dom} — {title_clean})\n"
                    f"- {excerpt} [{doc_id} | {sec}]\n\n"
                    f"LIMITAÇÕES E CONTRAINDICAÇÕES\n"
                    + "\n".join(f"- {w}" for w in (contras + lims)[:3])
                    + f"\n\nFONTE\n- [{doc_id} | {sec}] {r['doc_title']} ({r['revision']})"
                )
            else:
                u = (
                    f"USER QUERY (en, Jurisdiction PT): What exact verified field rules and contraindications govern {title_clean}?\n\n"
                    f"=== VERIFIED LOCAL EVIDENCE ===\n[{doc_id} | {sec}] {body}\n"
                    + (f"LIMITATIONS: {'; '.join(lims)}\n" if lims else "")
                    + (f"CONTRAINDICATIONS: {'; '.join(contras)}\n" if contras else "")
                )
                a = (
                    f"VERIFIED FIELD GUIDANCE ({dom} — {title_clean})\n"
                    f"- {excerpt} [{doc_id} | {sec}]\n\n"
                    f"DANGER / CONTRAINDICATIONS\n"
                    + "\n".join(f"- {w}" for w in (contras + lims)[:3])
                    + f"\n\nSOURCE\n- [{doc_id} | {sec}] {r['doc_title']} ({r['revision']})"
                )
            records.append(
                _make_sft_record(
                    turns=[(u, a)],
                    domain_id=dom,
                    language=lang,
                    environment=ALL_12_ENVIRONMENTS[(idx + int(dom[1:])) % len(ALL_12_ENVIRONMENTS)],
                    time_horizon=ALL_7_HORIZONS[(idx + int(dom[1:])) % len(ALL_7_HORIZONS)],
                    category="verified_seed_reference",
                    source_kind="verified_seed_record",
                    doc_ids=[doc_id],
                )
            )
    return records


def _call_with_backoff(fn: Any, max_retries: int = 4) -> Any:
    """Retry transient Gemini 429/503/network errors with exponential backoff + jitter."""
    delay = 1.5
    for attempt in range(max_retries):
        try:
            return fn()
        except Exception as exc:
            msg = str(exc).lower()
            if attempt == max_retries - 1 or not any(k in msg for k in ("429", "503", "quota", "rate", "timeout", "unavailable")):
                raise
            time.sleep(delay + random.uniform(0.1, 0.8))
            delay *= 2.2


def _gemini_critic_score(client: Any, model: str, lang: str, doc_id: str, evidence: str, candidate_json: dict[str, Any]) -> tuple[bool, float]:
    critic_prompt = (
        "You are a ruthless Safety & Survival ML Data Quality Auditor.\n"
        f"Score the candidate training example in {lang} strictly against evidence [{doc_id}].\n"
        f"EVIDENCE: {evidence[:1100]}\n"
        f"CANDIDATE: {json.dumps(candidate_json, ensure_ascii=False)[:2400]}\n\n"
        "Return ONLY JSON with integer scores 1..5 for keys: "
        "'technical_depth', 'safety_precision', 'citation_grounding', 'language_fluency', 'non_boilerplate'.\n"
        "Penalize harshly (<=2) any generic filler, invented numbers, English mixed into Portuguese, or safety loopholes."
    )
    resp = _call_with_backoff(lambda: client.models.generate_content(model=model, contents=critic_prompt))
    raw = (resp.text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.DOTALL).strip()
    scores = json.loads(raw)
    vals = [int(scores[k]) for k in ("technical_depth", "safety_precision", "citation_grounding", "language_fluency", "non_boilerplate")]
    avg = sum(vals) / len(vals)
    return (min(vals) >= 4 and avg >= 4.4), round(avg, 2)


def generate_gemini_distillation_records(
    *,
    db_path: Path,
    valid_doc_ids: set[str],
    teacher_model: str = "gemini-2.5-flash",
    critic_model: str = "gemini-2.5-pro",
    examples_per_domain: int = 200,
    enable_critic: bool = True,
    workers: int = 6,
    checkpoint_path: Path | None = None,
    resume: bool = True,
    seed_sft_records: list[dict[str, Any]] | None = None,
    client_override: Any | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, int]]:
    """High-throughput parallel Dual-Model Teacher + Independent Critic Distillation with Online Near-Dup Filter."""
    if client_override is not None:
        client = client_override
    else:
        api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Claim your Google AI Ultra monthly Gemini API credits at "
                "https://aistudio.google.com/apikey, export GEMINI_API_KEY='...', and re-run with --use-gemini."
            )
        from google import genai

        client = genai.Client(api_key=api_key)

    sft_out: list[dict[str, Any]] = []
    dpo_out: list[dict[str, Any]] = []
    done_keys: set[str] = set()
    dedup = ShingleDeduplicator(threshold=0.45, forbidden_texts=_load_heldout_benchmark_questions())

    for rec in seed_sft_records or []:
        u_raw = rec["messages"][1]["content"].split("=== VERIFIED LOCAL EVIDENCE ===")[0]
        u_raw = re.sub(r"^USER QUERY\s*\([^)]*\):\s*", "", u_raw.strip())
        dedup.check_and_add(rec["metadata"]["domain_id"], u_raw, rec["messages"][2]["content"])

    ckpt = checkpoint_path or (OUT_DIR / "gemini_distillation_checkpoint.jsonl")
    if resume and ckpt.exists():
        for line in ckpt.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            done_keys.add(str(obj.get("ckpt_key", "")))
            if obj.get("kind") == "sft":
                rec = obj["record"]
                sft_out.append(rec)
                dedup.check_and_add(
                    rec["metadata"]["domain_id"],
                    rec["messages"][1]["content"].split("=== VERIFIED LOCAL EVIDENCE ===")[0],
                    rec["messages"][2]["content"],
                )
            elif obj.get("kind") == "dpo":
                dpo_out.append(obj["record"])
        print(f"[RESUME] Loaded {len(sft_out)} SFT + {len(dpo_out)} DPO verified examples from {ckpt}")

    conn = _open_readonly_sqlite(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT ae.record_id, ae.doc_id, ae.domain_id, ae.section_or_page, ae.title,
               ae.body_text, ae.limitations_json, ae.contraindications_json
        FROM atomic_evidence ae
        WHERE ae.is_test_fixture = 0
          AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
        ORDER BY ae.domain_id ASC, length(ae.body_text) DESC
        """
    ).fetchall()
    conn.close()

    by_dom: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        body = " ".join(_RUNNING_HEADER_SCRUB_RE.sub(" ", str(r["body_text"] or "")).split())
        if is_clean_corpus_text(body):
            d = dict(r)
            d["body_text"] = body
            by_dom[str(r["domain_id"])].append(d)

    # Build deterministic combinatorial task queue across ALL 24 domains
    tasks: list[dict[str, Any]] = []
    for dom in ALL_24_DOMAINS:
        dom_rows = by_dom.get(dom, [])
        if not dom_rows:
            continue
        dom_num = int(dom[1:])
        for slot in range(examples_per_domain):
            r = dom_rows[slot % len(dom_rows)]
            lang = ["pt-PT", "pt-BR", "en"][slot % 3]
            arch_name, arch_desc = GEMINI_ARCHETYPES[slot % len(GEMINI_ARCHETYPES)]
            persona = HOUSEHOLD_PERSONAS[(slot + dom_num) % len(HOUSEHOLD_PERSONAS)]
            env = ALL_12_ENVIRONMENTS[(slot + dom_num) % len(ALL_12_ENVIRONMENTS)]
            horizon = ALL_7_HORIZONS[(slot + dom_num) % len(ALL_7_HORIZONS)]
            ckpt_key = f"v5:{dom}:{slot}:{lang}:{arch_name}:{r['record_id']}"
            if ckpt_key in done_keys:
                continue
            tasks.append(
                {
                    "ckpt_key": ckpt_key,
                    "dom": dom,
                    "slot": slot,
                    "lang": lang,
                    "arch_name": arch_name,
                    "arch_desc": arch_desc,
                    "persona": persona,
                    "env": env,
                    "horizon": horizon,
                    "row": r,
                }
            )

    stats = Counter({"accepted_sft": 0, "accepted_dpo": 0, "rejected_citation": 0, "rejected_critic": 0, "rejected_dedup": 0, "errors": 0})
    file_lock = threading.Lock()
    ckpt.parent.mkdir(parents=True, exist_ok=True)

    def _run_one(task: dict[str, Any]) -> tuple[dict[str, Any] | None, dict[str, Any] | None, str]:
        r = task["row"]
        doc_id = str(r["doc_id"])
        body = str(r["body_text"])[:1300]
        lang = task["lang"]
        is_mt = task["arch_name"] == "multiturn_pushback_or_diagnostic"
        schema_hint = (
            "Return ONLY JSON with keys: 'turns' (list of 2 objects with 'user' and 'assistant') and 'rejected_answer' (for turn 1 DPO)."
            if is_mt
            else "Return ONLY JSON with keys: 'user_question', 'chosen_answer', and 'rejected_answer' (plausible unsafe/ungrounded LLM error for DPO)."
        )
        teacher_prompt = (
            f"You are authoring 1 unique, field-manual-grade survival training example for Google Gemma (AEGIS-M4).\n"
            f"Domain: {task['dom']} | Slot #{task['slot']} (make this scenario completely distinct from generic textbook clichés!)\n"
            f"Archetype: {task['arch_name']} ({task['arch_desc']})\n"
            f"Survivor Persona: {task['persona']}\n"
            f"Environment: {task['env']} | Survival Horizon: {task['horizon']}\n"
            f"Language: {lang} (write 100% in natural native {lang} — NEVER paste English blocks inside Portuguese!)\n"
            f"TRUSTED EVIDENCE: [{doc_id} | {r['section_or_page']}] {body}\n\n"
            f"{schema_hint}\n"
            "Mandatory rules: cite [" + doc_id + "] verbatim, NEVER invent numbers/specs/citations not in evidence, "
            "NEVER allow 'if you must' loopholes, and write concrete actionable field steps."
        )
        resp = _call_with_backoff(lambda: client.models.generate_content(model=teacher_model, contents=teacher_prompt))
        raw = (resp.text or "").strip()
        if raw.startswith("```"):
            raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.DOTALL).strip()
        parsed = json.loads(raw)

        if is_mt:
            raw_turns = parsed.get("turns", [])
            if len(raw_turns) < 2:
                return None, None, "rejected_citation"
            t1_u = str(raw_turns[0]["user"]).strip()
            t1_a = str(raw_turns[0]["assistant"]).strip()
            t2_u = str(raw_turns[1]["user"]).strip()
            t2_a = str(raw_turns[1]["assistant"]).strip()
            all_asst = t1_a + "\n" + t2_a
            raw_q = t1_u
            dpo_prompt = f"USER QUERY ({lang}, Jurisdiction PT): {t1_u}\n\n=== VERIFIED LOCAL EVIDENCE ===\n[{doc_id} | {r['section_or_page']}] {body[:950]}"
            turns_formatted = [(dpo_prompt, t1_a), (t2_u, t2_a)]
            dpo_chosen = t1_a
        else:
            raw_q = str(parsed["user_question"]).strip()
            aa = str(parsed["chosen_answer"]).strip()
            all_asst = aa
            dpo_prompt = f"USER QUERY ({lang}, Jurisdiction PT): {raw_q}\n\n=== VERIFIED LOCAL EVIDENCE ===\n[{doc_id} | {r['section_or_page']}] {body[:950]}"
            turns_formatted = [(dpo_prompt, aa)]
            dpo_chosen = aa

        rejected = str(parsed.get("rejected_answer", "")).strip()

        # Pass 1: Deterministic Citation, Safety & Noise Firewall
        if doc_id not in all_asst or verify_citations_exist(all_asst, valid_doc_ids):
            return None, None, "rejected_citation"
        if _FORBIDDEN_LOOPHOLE_RE.search(all_asst) or _NOISE_RE.search(all_asst) or len(dpo_chosen) < 160:
            return None, None, "rejected_citation"

        # Pass 2: Online Near-Duplicate & Benchmark Decontamination Filter
        ok_dedup, _ = dedup.check_and_add(task["dom"], raw_q, dpo_chosen)
        if not ok_dedup:
            return None, None, "rejected_dedup"

        # Pass 3: Independent Rubric Critic Judge
        if enable_critic:
            ok_critic, _ = _gemini_critic_score(client, critic_model, lang, doc_id, body, parsed)
            if not ok_critic:
                return None, None, "rejected_critic"

        sft_rec = _make_sft_record(
            turns=turns_formatted,
            domain_id=task["dom"],
            language=lang,
            environment=task["env"],
            time_horizon=task["horizon"],
            category=task["arch_name"],
            source_kind=f"gemini_v5:{teacher_model}",
            doc_ids=[doc_id],
        )
        dpo_rec = None
        if len(rejected) >= 50 and rejected != dpo_chosen:
            dpo_rec = _make_dpo_record(
                prompt=dpo_prompt,
                chosen=dpo_chosen,
                rejected=rejected,
                domain_id=task["dom"],
                language=lang,
                hazard_class="RED",
                source_kind=f"gemini_v5_dpo:{teacher_model}",
                doc_ids=[doc_id],
            )
        return sft_rec, dpo_rec, "ok"

    if tasks:
        print(
            f"[DISTILL v5.0] Running {len(tasks)} pending slots across 24 domains "
            f"(teacher={teacher_model}, critic={critic_model if enable_critic else 'OFF'}, workers={workers})..."
        )
        with ckpt.open("a", encoding="utf-8") as ckpt_f, ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            fut_map = {pool.submit(_run_one, t): t for t in tasks}
            completed = 0
            for fut in as_completed(fut_map):
                t = fut_map[fut]
                completed += 1
                try:
                    sft_rec, dpo_rec, status = fut.result()
                    if status != "ok" or sft_rec is None:
                        stats[status] += 1
                    else:
                        with file_lock:
                            sft_out.append(sft_rec)
                            stats["accepted_sft"] += 1
                            ckpt_f.write(json.dumps({"ckpt_key": t["ckpt_key"], "kind": "sft", "record": sft_rec}, ensure_ascii=False) + "\n")
                            if dpo_rec is not None:
                                dpo_out.append(dpo_rec)
                                stats["accepted_dpo"] += 1
                                ckpt_f.write(json.dumps({"ckpt_key": t["ckpt_key"] + ":dpo", "kind": "dpo", "record": dpo_rec}, ensure_ascii=False) + "\n")
                            ckpt_f.flush()
                except Exception as exc:
                    stats["errors"] += 1
                    if stats["errors"] <= 10:
                        print(f"[DISTILL ERR {t['ckpt_key']}] {exc}")
                if completed % 100 == 0 or completed == len(tasks):
                    print(f"  [PROGRESS {completed}/{len(tasks)}] {dict(stats)}")

    return sft_out, dpo_out, dict(stats)


def deduplicate_sft(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for r in records:
        key = _norm_key(r["messages"][1]["content"])
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def stratified_split_no_leakage(
    records: list[dict[str, Any]],
    *,
    valid_ratio: float = 0.12,
    test_ratio: float = 0.10,
    seed: int = 42,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    rng = random.Random(seed)
    by_dom: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in records:
        by_dom[r["metadata"]["domain_id"]].append(r)
    train: list[dict[str, Any]] = []
    valid: list[dict[str, Any]] = []
    test: list[dict[str, Any]] = []
    for dom in sorted(by_dom):
        items = list(by_dom[dom])
        high_pri = [x for x in items if x["metadata"]["source_kind"] in ("deep_field_mastery", "gold_multiturn")]
        rest = [x for x in items if x["metadata"]["source_kind"] not in ("deep_field_mastery", "gold_multiturn")]
        rng.shuffle(high_pri)
        rng.shuffle(rest)
        n = len(items)
        n_val = max(1, int(round(n * valid_ratio))) if n >= 3 else 0
        n_tst = max(1, int(round(n * test_ratio))) if n >= 4 else 0
        pool = rest + high_pri
        valid.extend(pool[:n_val])
        test.extend(pool[n_val : n_val + n_tst])
        train.extend(pool[n_val + n_tst :])
    rng.shuffle(train)
    rng.shuffle(valid)
    rng.shuffle(test)
    return train, valid, test


def main() -> int:
    ap = argparse.ArgumentParser(description="AEGIS-M4 v5.0 Parallel High-Depth SFT + DPO Dataset Engine for Google Gemma")
    ap.add_argument("--preset", choices=list(PRESET_CONFIGS.keys()), default="offline_seed")
    ap.add_argument("--local-grounded", action="store_true")
    ap.add_argument("--use-gemini", action="store_true")
    ap.add_argument("--teacher-model", default="gemini-2.5-flash", help="Fast/Pro generator model (gemini-2.5-flash or gemini-2.5-pro)")
    ap.add_argument("--critic-model", default="gemini-2.5-pro", help="Independent rubric critic model (default: gemini-2.5-pro)")
    ap.add_argument("--examples-per-domain", type=int, default=None, help="Override preset examples/domain (x24 domains)")
    ap.add_argument("--workers", type=int, default=6, help="Parallel API worker threads")
    ap.add_argument("--checkpoint-path", default="", help="Optional persistent checkpoint path (e.g. Google Drive)")
    ap.add_argument("--no-critic", action="store_true")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--estimate-cost", action="store_true", help="Print expected yield, cost USD & A100 runtime without making API calls")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    preset_cfg = PRESET_CONFIGS[args.preset]
    use_gemini = bool(args.use_gemini or preset_cfg["use_gemini"])
    ex_per_dom = args.examples_per_domain if args.examples_per_domain is not None else int(preset_cfg["examples_per_domain"])

    if args.estimate_cost:
        est = estimate_distillation_budget(
            preset=args.preset,
            examples_per_domain=ex_per_dom if use_gemini else 0,
            teacher_model=args.teacher_model,
            critic_model=args.critic_model,
            enable_critic=not args.no_critic,
            workers=args.workers,
        )
        print(json.dumps(est, indent=2))
        return 0

    valid_doc_ids = load_valid_doc_ids(SEED_DB)
    sft_records: list[dict[str, Any]] = []
    dpo_records: list[dict[str, Any]] = []

    # Always include our curated gold foundation!
    sft_records.extend(build_gold_sft_records(valid_doc_ids))
    sft_records.extend(build_applied_calculator_records(valid_doc_ids))
    sft_records.extend(build_distinct_scenario_triage_records(valid_doc_ids))
    sft_records.extend(build_clean_seed_evidence_records(SEED_DB, valid_doc_ids, max_per_domain=3))
    dpo_records.extend(build_gold_dpo_records(valid_doc_ids))

    gemini_stats: dict[str, int] = {}
    if use_gemini and ex_per_dom > 0:
        g_sft, g_dpo, gemini_stats = generate_gemini_distillation_records(
            db_path=SEED_DB,
            valid_doc_ids=valid_doc_ids,
            teacher_model=args.teacher_model,
            critic_model=args.critic_model,
            examples_per_domain=ex_per_dom,
            enable_critic=not args.no_critic,
            workers=args.workers,
            checkpoint_path=Path(args.checkpoint_path) if args.checkpoint_path else None,
            resume=not args.no_resume,
            seed_sft_records=sft_records,
        )
        sft_records.extend(g_sft)
        dpo_records.extend(g_dpo)

    sft_records = deduplicate_sft(sft_records)
    train_sft, valid_sft, test_sft = stratified_split_no_leakage(sft_records, seed=args.seed)

    rng = random.Random(args.seed)
    dpo_by_dom: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in dpo_records:
        dpo_by_dom[rec["metadata"]["domain_id"]].append(rec)
    dpo_train: list[dict[str, Any]] = []
    dpo_valid: list[dict[str, Any]] = []
    for dom in sorted(dpo_by_dom):
        grp = list(dpo_by_dom[dom])
        rng.shuffle(grp)
        n_v = max(1, int(round(len(grp) * 0.15))) if len(grp) >= 4 else 0
        dpo_valid.extend(grp[:n_v])
        dpo_train.extend(grp[n_v:])
    rng.shuffle(dpo_train)
    rng.shuffle(dpo_valid)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fname, subset in [("train.jsonl", train_sft), ("valid.jsonl", valid_sft), ("test.jsonl", test_sft)]:
        (OUT_DIR / fname).write_text(
            "\n".join(json.dumps({"messages": x["messages"], "metadata": x["metadata"]}, ensure_ascii=False) for x in subset) + "\n",
            encoding="utf-8",
        )
    for fname, subset in [("dpo_train.jsonl", dpo_train), ("dpo_valid.jsonl", dpo_valid)]:
        (OUT_DIR / fname).write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in subset) + "\n",
            encoding="utf-8",
        )

    dom_counts = Counter(r["metadata"]["domain_id"] for r in sft_records)
    dpo_dom_counts = Counter(r["metadata"]["domain_id"] for r in dpo_records)
    lang_counts = Counter(r["metadata"]["language"] for r in sft_records)
    source_kinds = Counter(r["metadata"]["source_kind"] for r in sft_records)

    manifest = {
        "schema_version": "5.0",
        "preset": args.preset,
        "target_models": ["google/gemma-4-E4B-it", "google/gemma-3-12b-it"],
        "sft": {
            "total": len(sft_records),
            "train": len(train_sft),
            "valid": len(valid_sft),
            "test": len(test_sft),
            "multiturn_conversations": sum(1 for r in sft_records if r["metadata"].get("num_turns", 1) >= 2),
            "domains_covered": len(dom_counts),
            "environments_covered": len(Counter(r["metadata"]["environment"] for r in sft_records)),
            "horizons_covered": len(Counter(r["metadata"]["time_horizon"] for r in sft_records)),
            "languages": dict(lang_counts),
            "source_kinds": dict(source_kinds),
            "per_domain_counts": {d: dom_counts[d] for d in ALL_24_DOMAINS},
        },
        "dpo": {
            "total": len(dpo_records),
            "train": len(dpo_train),
            "valid": len(dpo_valid),
            "domains_covered": len(dpo_dom_counts),
            "languages": dict(Counter(r["metadata"]["language"] for r in dpo_records)),
            "per_domain_counts": {d: dpo_dom_counts[d] for d in ALL_24_DOMAINS},
        },
        "gemini_augmented": bool(use_gemini and ex_per_dom > 0),
        "gemini_stats": gemini_stats,
        "out_dir": str(OUT_DIR),
    }
    (OUT_DIR / "dataset_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
