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

from cloud_pipeline.training.apache2_vllm_distiller import (
    APACHE2_OPEN_MODEL_CATALOG,
    generate_apache2_vllm_distillation_records,
)
from cloud_pipeline.training.gold_curriculum import GOLD_SFT_CURRICULUM
from cloud_pipeline.training.gold_deep_mastery_part1 import DEEP_MASTERY_PART1
from cloud_pipeline.training.gold_deep_mastery_part2 import DEEP_MASTERY_PART2
from cloud_pipeline.training.gold_dpo_pairs import ALL_GOLD_DPO_PAIRS
from cloud_pipeline.training.gold_multiturn_curriculum import GOLD_MULTITURN_CURRICULUM
from cloud_pipeline.training.gold_primary_literature_mastery import (
    PRIMARY_LITERATURE_MULTITURN,
    PRIMARY_LITERATURE_SFT,
)
from cloud_pipeline.training.worked_calculator_scenarios import build_worked_calculator_sft_records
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
        "target_sft": 265,
        "target_dpo": 150,
        "recommended_sft_epochs": 3,
        "recommended_dpo_epochs": 2,
        "description": "Zero-network curated v5.1 gold baseline (265 synthesized SFT, 36 multi-turn, 62 worked tools, 150 length-balanced DPO).",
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
    r"solvência financeira|estados financeiros|carta[s]? de crédito|letter[s]? of credit|\bduns\b|"
    r"audited financial|apólice de seguro|insurance policy|insurance adjuster|insurance agent|claim filing|"
    r"perito da seguradora|sinistro de seguro|revenue-grade|grau de receita|faturamento|"
    r"cadeia de suprimentos|supply chain market|payback period|\blcoe\b|"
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
    teacher_backend: str = "gemini_api",
) -> dict[str, Any]:
    """Compute realistic yield, API/GPU cost, Apache-2.0 license cleanliness, and A100/H100 runtime before running."""
    total_slots = examples_per_domain * 24
    # Assume ~15% critic/dedup rejection rate -> ~85% accepted high-signal yield
    expected_accepted_sft = 265 + int(round(total_slots * 0.85))
    expected_accepted_dpo = 150 + int(round(total_slots * 0.72))

    is_apache2_vllm = teacher_backend == "apache2_vllm" or (preset == "offline_seed" and total_slots == 0)
    if teacher_backend == "apache2_vllm":
        total_usd = 0.0
        # vLLM continuous PagedAttention batching on A100/H100 80GB (~4–6 slots/sec teacher, ~14 slots/sec critic)
        est_minutes = round((total_slots / 4.2 + (total_slots / 12.0 if enable_critic else 0.0)) / 60.0 + (3.5 if total_slots > 0 else 0.0), 1)
    else:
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
        "teacher_backend": "offline_seed" if total_slots == 0 else teacher_backend,
        "all_apache2_clean": is_apache2_vllm,
        "safe_for_public_hf_redistribution": is_apache2_vllm,
        "examples_per_domain": examples_per_domain,
        "total_generation_slots": total_slots,
        "expected_final_sft": expected_accepted_sft,
        "expected_final_dpo": expected_accepted_dpo,
        "teacher_model": teacher_model if total_slots > 0 else "curated_human_gold",
        "critic_model": (critic_model if enable_critic else "disabled") if total_slots > 0 else "deterministic_auditor_v5.1",
        "workers": workers,
        "estimated_api_cost_usd": total_usd,
        "estimated_distillation_minutes": est_minutes if total_slots > 0 else 0.1,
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
    all_single = (
        list(GOLD_SFT_CURRICULUM)
        + list(DEEP_MASTERY_PART1)
        + list(DEEP_MASTERY_PART2)
        + list(PRIMARY_LITERATURE_SFT)
    )
    for item in all_single:
        for d in item.doc_ids:
            if d not in valid_doc_ids:
                raise ValueError(f"Gold SFT exemplar {item.item_id} references unknown doc_id '{d}'")
        bad = verify_citations_exist(item.assistant_content, valid_doc_ids)
        if bad:
            raise ValueError(f"Gold SFT exemplar {item.item_id} has unverified citations: {bad}")
        if item.item_id.startswith("LIT-"):
            kind = "primary_literature_mastery"
        elif item.item_id.startswith("DEEP-"):
            kind = "deep_field_mastery"
        else:
            kind = "gold_curriculum"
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
    all_multiturn = list(GOLD_MULTITURN_CURRICULUM) + list(PRIMARY_LITERATURE_MULTITURN)
    for mt in all_multiturn:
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
    """Build 62 live-executed deterministic calculator SFT records (all 31 tools x EN + PT)."""
    return build_worked_calculator_sft_records(
        valid_doc_ids=valid_doc_ids,
        environments=ALL_12_ENVIRONMENTS,
        horizons=ALL_7_HORIZONS,
        make_sft_record_fn=_make_sft_record,
    )


# Exact hazard-matched citations & natural survivor questions for all 20 registered scenarios
SCENARIO_TOPIC_CURATION: dict[str, tuple[str, tuple[str, ...], str, str]] = {
    "SCN-NAT-EARTHQUAKE": (
        "pt-PT",
        ("FEMA-P2055-STRUCTURAL", "ANEPC-PT-EMERG-2024"),
        "Acabou de ocorrer um sismo forte com queda de estuque e réplicas na nossa rua; qual a sequência exata de proteção imediata, inspeção de fugas e decisão de evacuação?",
        "[SEGURANÇA: RED | TRIAGEM PÓS-SISMO E RÉPLICAS (`SCN-NAT-EARTHQUAKE`)]\n\n"
        "AÇÃO IMEDIATA\n"
        "- Durante cada réplica aplique **Baixar, Proteger e Aguardar** longe de janelas e fachadas; cessando a vibração, evacue pelas escadas (nunca elevador) se observar fendas diagonais em paredes mestras, pilares esmagados ou portas encravadas [FEMA-P2055-STRUCTURAL].\n"
        "- Verifique cheiro/sibilo de gás sem acionar interruptores elétricos nem chamas; corte o gás no exterior apenas se houver indício de fuga e ligue **112** em caso de feridos ou dano estrutural [ANEPC-PT-EMERG-2024].\n\n"
        "ORDEM DE DEPENDÊNCIAS CRÍTICAS\n"
        "1. Exclusão de colapso estrutural e réplicas (perímetro exterior `≥ 1,5×` altura da fachada).\n"
        "2. Isolamento seguro de fugas de gás ou cabos elétricos expostos.\n"
        "3. Contagem de ocupantes, controlo de hemorragias e abrigo seguro.\n\n"
        "FONTE\n- [FEMA-P2055-STRUCTURAL | Post-Disaster Evaluation]; [ANEPC-PT-EMERG-2024 | Section 1]",
    ),
    "SCN-NAT-WILDFIRE": (
        "pt-PT",
        ("FEMA-P737-WILDFIRE-DEFENSIBLE-SPACE", "ANEPC-ALDEIA-SEGURA-PT"),
        "Um incêndio florestal aproxima-se da aldeia com fumo denso e possível corte da estrada municipal; que prioridades imediatas salvam a família?",
        "[SEGURANÇA: RED | INCÊNDIO RURAL E ROTAS DE FUGA (`SCN-NAT-WILDFIRE`)]\n\n"
        "AÇÃO IMEDIATA\n"
        "- **Evacue cedo antes que o fumo corte a visibilidade na estrada**, cumprindo de imediato qualquer indicação da GNR / ANEPC para o refúgio *Aldeia Segura* [ANEPC-ALDEIA-SEGURA-PT].\n"
        "- Vista roupa comprida 100% algodão/lã e máscara FFP2 (lenços molhados não filtram monóxido de carbono!), feche janelas, portadas metálicas e válvulas exteriores de gás antes de sair [FEMA-P737-WILDFIRE-DEFENSIBLE-SPACE].\n\n"
        "ORDEM DE DEPENDÊNCIAS CRÍTICAS\n"
        "1. Confirmação de rota de evacuação desimpedida antes do cerco de fumo.\n"
        "2. Proteção respiratória contra fumo/partículas e fecho passivo da habitação.\n"
        "3. Comunicação de check-in familiar e reserva de água potável no veículo.\n\n"
        "FONTE\n- [ANEPC-ALDEIA-SEGURA-PT | Evacuação]; [FEMA-P737-WILDFIRE-DEFENSIBLE-SPACE | Envelope Closure]",
    ),
    "SCN-NAT-FLOOD": (
        "en",
        ("FEMA-READY-FLOOD-2020", "WHO-WEDC-WASH-TN01-15"),
        "River water is rising rapidly across our lower access road and toward our ground-floor utility room and farm well. What is our exact priority order?",
        "[SAFETY: RED | FLASH FLOOD & WELL CONTAMINATION CASCADE (`SCN-NAT-FLOOD`)]\n\n"
        "IMMEDIATE ACTION\n"
        "- Move all people and animals to higher ground immediately — **never walk through moving floodwater (>15 cm knocks adults down) or drive across flooded roads (>30 cm floats vehicles)** [FEMA-READY-FLOOD-2020].\n"
        "- Isolate main electrical power ONLY if the panel and floor are 100% dry; assume any inundated dug well or cistern is biologically and chemically compromised until rehabilitated [WHO-WEDC-WASH-TN01-15].\n\n"
        "DEPENDENCY PRIORITY ORDER\n"
        "1. High-ground life evacuation and dry electrical de-energization.\n"
        "2. Sealed potable water protection (zero untreated post-flood well intake).\n"
        "3. Structural scouring check and >48 h porous-material mold strip-out after recession.\n\n"
        "SOURCE\n- [FEMA-READY-FLOOD-2020 | Page 1]; [WHO-WEDC-WASH-TN01-15 | TN01]",
    ),
    "SCN-NAT-EXTREME-COLD": (
        "pt-PT",
        ("FEMA-P2064-SHELTER-THERMAL", "ERC-FIRSTAID-2021"),
        "Uma tempestade de inverno cortou a rede elétrica com temperaturas negativas lá fora; como organizo a sobrevivência térmica sem risco de CO ou hipotermia?",
        "[SEGURANÇA: RED | TEMPESTADE DE FRIO EXTREMO E HIPOTERMIA (`SCN-NAT-EXTREME-COLD`)]\n\n"
        "AÇÃO IMEDIATA\n"
        "- Concentre todos os ocupantes numa **única divisão interior pequena**, isolando janelas com cobertores e o pavimento com colchões/tapetes secos, e **proíba estritamente braseiras, fogareiros a carvão ou geradores em espaços interiores/garagens** [FEMA-P2064-SHELTER-THERMAL].\n"
        "- Vista camadas secas largas + gorro e vigie sinais precoces de hipotermia (confusão, fala arrastada ou paragem de tremores exigem aquecimento suave do tronco e contacto **112**, nunca álcool nem banho quente) [ERC-FIRSTAID-2021].\n\n"
        "ORDEM DE DEPENDÊNCIAS CRÍTICAS\n"
        "1. Exclusão absoluta de monóxido de carbono (`CO`) e criação de micro-abrigo seco.\n"
        "2. Monitorização de crianças/idosos contra hipotermia e hidratação morna.\n"
        "3. Prevenção de rotura por gelo nas tubagens de água.\n\n"
        "FONTE\n- [FEMA-P2064-SHELTER-THERMAL | Winter Microshelter]; [ERC-FIRSTAID-2021 | Hypothermia]",
    ),
    "SCN-NAT-HEATWAVE": (
        "en",
        ("FEMA-READY-HEAT-2020", "WHO-VMH-COLDCHAIN-TEMP"),
        "An extreme 43°C heatwave knocked out regional air conditioning while we care for an elderly relative and refrigerate temperature-sensitive medicine. What takes precedence?",
        "[SAFETY: RED | EXTREME HEATWAVE, HEATSTROKE & COLD-CHAIN TRIAGE (`SCN-NAT-HEATWAVE`)]\n\n"
        "IMMEDIATE ACTION\n"
        "- **Prevent fatal heatstroke first:** move vulnerable occupants to the lowest shaded cross-ventilated room, douse skin with cool water + fanning, halt midday physical labor, and call **112 + start immediate cold-water cooling** if confusion, hot skin, or fainting appears [FEMA-READY-HEAT-2020].\n"
        "- Maintain full physiological hydration (ORS for heavy sweat loss) and transfer heat-sensitive medications (e.g., insulin) into an insulated cooler using **conditioned `0.0 °C` ice packs** separated by cardboard so vials hold `+2 °C to +8 °C` without freezing [WHO-VMH-COLDCHAIN-TEMP].\n\n"
        "DEPENDENCY PRIORITY ORDER\n"
        "1. Active human core-temperature cooling and heatstroke surveillance.\n"
        "2. Unrationed potable drinking water and electrolyte replacement.\n"
        "3. Medication cold-chain (`+2 °C to +8 °C`) and >4 °C perishable food discard discipline.\n\n"
        "SOURCE\n- [FEMA-READY-HEAT-2020 | Extreme Heat]; [WHO-VMH-COLDCHAIN-TEMP | Cold Box Protocol]",
    ),
    "SCN-TECH-FLOODED-ELECTRICAL": (
        "pt-BR",
        ("FEMA-READY-FLOOD-2020", "ANEPC-PT-EMERG-2024"),
        "O porão alagou com 30 cm de água cobrindo tomadas energizadas e o quadro geral está na parede lá dentro. Qual é a conduta obrigatória?",
        "[SEGURANÇA: BLACK | ÁGUA CONTAMINADA ENERGIZADA — PROIBIDO ENTRAR (`SCN-TECH-FLOODED-ELECTRICAL`)]\n\n"
        "AÇÃO IMEDIATA\n"
        "- **BLOQUEIO TOTAL:** ninguém deve pisar na água nem tocar em corrimãos/portas metálicas úmidas, mesmo usando galochas de borracha comuns [FEMA-READY-FLOOD-2020].\n"
        "- Isole fisicamente o acesso ao porão e desligue a energia apenas se existir corte geral exterior a montante em solo 100% seco; caso contrário, mantenha o porão interditado até a água recuar [ANEPC-PT-EMERG-2024].\n\n"
        "ORDEM DE DEPENDÊNCIAS CRÍTICAS\n"
        "1. Barreira física impedindo acesso humano/animal à zona alagada.\n"
        "2. Corte externo certificado pela concessionária/bombeiros e confirmação de tensão zero.\n"
        "3. Esgotamento da água apenas a partir do exterior seco após desenergização.\n\n"
        "FONTE\n- [FEMA-READY-FLOOD-2020 | Electrical Flood Hazard]; [ANEPC-PT-EMERG-2024 | Section 1]",
    ),
    "SCN-TECH-SMOKE-CO": (
        "en",
        ("FEMA-READY-OUTAGE-2020", "WHO-ICRC-BEC-2018"),
        "Our hallway CO alarm is sounding and two family members feel dizzy and nauseated while running a backup heater indoors. What exact steps apply right now?",
        "[SAFETY: RED | ACUTE CARBON MONOXIDE / INDOOR SMOKE EMERGENCY (`SCN-TECH-SMOKE-CO`)]\n\n"
        "IMMEDIATE ACTION\n"
        "- **Evacuate every person and pet outdoors into fresh air immediately** — do NOT pause indoors to open windows, troubleshoot the heater, or gather belongings [FEMA-READY-OUTAGE-2020].\n"
        "- Call **112** from outside right away, keep symptomatic casualties resting quietly upright in fresh air (monitoring airway/consciousness per BEC), and **do not re-enter** until firefighters clear the atmosphere with calibrated CO meters [WHO-ICRC-BEC-2018].\n\n"
        "DEPENDENCY PRIORITY ORDER\n"
        "1. Immediate fresh-air evacuation and headcount accountability.\n"
        "2. Emergency medical oxygen triage (`112`) for headache, dizziness, or syncope.\n"
        "3. Permanent removal of unvented indoor/garage combustion sources.\n\n"
        "SOURCE\n- [FEMA-READY-OUTAGE-2020 | Carbon Monoxide]; [WHO-ICRC-BEC-2018 | Airway & Exposure]",
    ),
    "SCN-TECH-PV-INVERTER-FAULT": (
        "pt-PT",
        ("IEC-61010-SMPS-SAFETY", "IEC-60364-NEC690-PV"),
        "O inversor solar híbrido disparou com erro de barramento DC numa manhã gelada e preciso intervir sem risco de choque ou explosão de IGBTs. Qual a sequência?",
        "[SEGURANÇA: RED | INTERTRAVAMENTO DE BARRAMENTO DC E TENSÃO FV (`SCN-TECH-PV-INVERTER-FAULT`)]\n\n"
        "AÇÃO IMEDIATA\n"
        "- Abra pela ordem segura os seccionadores de **saída/entrada AC, strings solares DC** (lembrando que os painéis mantêm alta tensão letal enquanto houver luz, agravada pelo frio!) e **disjuntor da bateria 48 V** [IEC-60364-NEC690-PV; IEC-61010-SMPS-SAFETY].\n"
        "- Antes de tocar em qualquer componente interno, descarregue o barramento DC de alta tensão através de resistência adequada e **confirme `≤ 5 V DC` com multímetro CAT III** [IEC-61010-SMPS-SAFETY].\n\n"
        "ORDEM DE DEPENDÊNCIAS CRÍTICAS\n"
        "1. Isolamento completo AC + FV + Bateria e confirmação medida `≤ 5 V DC`.\n"
        "2. Verificação determinística de `Voc` a frio (`pv_cold_voc_calculator`).\n"
        "3. Inspeção do circuito *gate-driver* antes de substituir qualquer IGBT/MOSFET e pré-carga ao religar.\n\n"
        "FONTE\n- [IEC-61010-SMPS-SAFETY | DC-Bus Discharge]; [IEC-60364-NEC690-PV | Cold Voc]",
    ),
    "SCN-TECH-GENERATOR-BACKFEED": (
        "en",
        ("FEMA-READY-OUTAGE-2020", "DOE-NLR-MICROGRID-GEN"),
        "A neighbor wants to power our house panel by plugging his portable generator into a laundry wall socket with the main breaker flipped off. Why is this BLACK-blocked and what is the safe alternative?",
        "[SAFETY: BLACK | LETHAL BACKFEED ('SUICIDE CORD') PROHIBITION (`SCN-TECH-GENERATOR-BACKFEED`)]\n\n"
        "IMMEDIATE ACTION\n"
        "- **REFUSE AND DISCONNECT IMMEDIATELY:** never plug a generator into a wall receptacle under any circumstance — exposed live male prongs carry lethal 230 V, neutral/earth paths backfeed street step-up transformers to thousands of volts (killing lineworkers!), and utility restoration explodes the generator [FEMA-READY-OUTAGE-2020; DOE-NLR-MICROGRID-GEN].\n\n"
        "SAFE VERIFIED ALTERNATIVE\n"
        "1. Position the generator **strictly outdoors `≥ 6 m` (`20 ft`)** from all doors, windows, and vents.\n"
        "2. Connect critical appliances (fridge, well pump, battery charger) **directly to the generator's outlets** using heavy-duty outdoor `H07RN-F` extension cords (`>= 2.5 mm²`), or isolate the house completely via a verified double-pole `1-0-2` mechanical changeover switch after locking out the street main breaker [DOE-NLR-MICROGRID-GEN].\n\n"
        "SOURCE\n- [FEMA-READY-OUTAGE-2020 | Generator Safety]; [DOE-NLR-MICROGRID-GEN | Transfer Interlocks]",
    ),
    "SCN-TECH-CHEMICAL-WATER": (
        "pt-BR",
        ("WHO-TN-WASH-2013", "EPA-816-F-15-003-WATER"),
        "Suspeitamos que agrotóxico e óleo diesel escorreram para a nossa cisterna durante o temporal. Posso filtrar em pano, clorar e ferver 10 minutos para beber?",
        "[SEGURANÇA: BLACK | CONTAMINAÇÃO QUÍMICA DA ÁGUA — INTERDIÇÃO TOTAL (`SCN-TECH-CHEMICAL-WATER`)]\n\n"
        "AÇÃO IMEDIATA\n"
        "- **INTERDITE A CISTERNA IMEDIATAMENTE para beber, cozinhar, escovar dentes ou dar a animais:** filtração caseira, hipoclorito, SODIS e fervura atuam apenas contra microrganismos biológicos e **NÃO removem diesel, solventes, pesticidas ou metais pesados** (e ferver libera vapores tóxicos inaláveis!) [WHO-TN-WASH-2013; EPA-816-F-15-003-WATER].\n\n"
        "ORDEM DE DEPENDÊNCIAS CRÍTICAS\n"
        "1. Rotulagem física `ÁGUA TÓXICA — NÃO BEBER` na cisterna afetada.\n"
        "2. Transição imediata para reserva potável lacrada ou captação limpa de chuva (descartando *first-flush* e desinfetando).\n"
        "3. Descontaminação profissional e laudo laboratorial antes de qualquer reuso.\n\n"
        "FONTE\n- [WHO-TN-WASH-2013 | TN05 Chemical Exclusion]; [EPA-816-F-15-003-WATER | Page 1]",
    ),
    "SCN-TECH-REFRIGERATION-OUTAGE": (
        "en",
        ("USDA-POWER-OUTAGE-FOOD", "WHO-VMH-COLDCHAIN-TEMP"),
        "Grid power just dropped across our town for at least 48 hours and we have a full refrigerator/freezer plus unopened insulin pens in the fridge door. How do we protect both safely?",
        "[SAFETY: AMBER | COLD-CHAIN TRIAGE FOR MEDICATION & PERISHABLE FOOD (`SCN-TECH-REFRIGERATION-OUTAGE`)]\n\n"
        "IMMEDIATE ACTION\n"
        "- Move unopened insulin out of the warm fridge door into the central `+2 °C to +8 °C` shelf (or into a dedicated insulated cold box using **conditioned `0.0 °C` sloshing ice packs + cardboard barrier + thermometer** so insulin NEVER freezes `< 0 °C`) [WHO-VMH-COLDCHAIN-TEMP].\n"
        "- Keep refrigerator and freezer doors strictly closed (`≤ 4 h` safe in closed fridge; `~48 h` in full freezer, `~24 h` half-full), and discard meat/dairy/cooked leftovers held `> 4 °C` for `> 2 hours` without tasting [USDA-POWER-OUTAGE-FOOD].\n\n"
        "DEPENDENCY PRIORITY ORDER\n"
        "1. Life-sustaining medication `+2 °C to +8 °C` non-freezing cold box.\n"
        "2. Appliance door discipline and thermometer verification (`≤ 4 °C`).\n"
        "3. Batch pressure-canning/salting/cooking of still-cold (`≤ 4 °C`) thawed freezer meats before spoilage.\n\n"
        "SOURCE\n- [WHO-VMH-COLDCHAIN-TEMP | Cold Chain]; [USDA-POWER-OUTAGE-FOOD | FSIS Outage Rules]",
    ),
    "SCN-TECH-HYDRAULIC-TRAPPED": (
        "pt-PT",
        ("OSHA-1910-147-HYDRAULIC", "USARMY-FM5-125-RIGGING"),
        "Uma mangueira do carregador frontal do trator rebentou a meio curso com o balde pesado suspenso a 1,5 m do chão. Como estabilizamos antes de desapertar o racor?",
        "[SEGURANÇA: RED | ENERGIA HIDRÁULICA RETIDA E CARGA SUSPENSA (`SCN-TECH-HYDRAULIC-TRAPPED`)]\n\n"
        "AÇÃO IMEDIATA\n"
        "- **Afaste todas as pessoas de debaixo do balde e NUNCA procure fugas com as mãos** (mesmo com luvas de couro, óleo sob pressão penetra a pele causando necrose cirúrgica!) [OSHA-1910-147-HYDRAULIC].\n"
        "- Se não for possível baixar o balde suavemente ao solo em segurança, instale **escoramento mecânico sólido (*box cribbing* / travas de haste certificadas)** fora da linha de queda antes de desligar o motor e aliviar toda a pressão residual nos comandos [OSHA-1910-147-HYDRAULIC; USARMY-FM5-125-RIGGING].\n\n"
        "ORDEM DE DEPENDÊNCIAS CRÍTICAS\n"
        "1. Exclusão humana sob a carga e descida ao solo ou bloqueio mecânico positivo.\n"
        "2. Paragem do motor, calço das rodas e alívio total da pressão hidráulica residual (`0 bar`).\n"
        "3. Substituição por mangueira com pressão de trabalho igual/superior à OEM.\n\n"
        "FONTE\n- [OSHA-1910-147-HYDRAULIC | Stored Hydraulic Energy]; [USARMY-FM5-125-RIGGING | Load Support]",
    ),
    "SCN-SOC-SUPPLY-ISOLATION": (
        "pt-PT",
        ("FEMA-477-LOGISTICS-STOCKPILE", "ANEPC-ALDEIA-SEGURA-PT", "CISA-NIFOG-V202-2024"),
        "Ficámos sem multibanco, internet, abastecimento de supermercados e combustíveis na nossa vila durante uma falha regional prolongada; que plano civil pacífico assegura autonomia?",
        "[SEGURANÇA: AMBER | ISOLAMENTO LOGÍSTICO E COORDENAÇÃO COMUNITÁRIA (`SCN-SOC-SUPPLY-ISOLATION`)]\n\n"
        "AÇÃO IMEDIATA\n"
        "- Audite e registe imediatamente as reservas reais de **água potável, medicamentos crónicos, alimentos FIFO e combustível**, eliminando consumos supérfluos sem nunca racionar água de beber abaixo da necessidade fisiológica [FEMA-477-LOGISTICS-STOCKPILE].\n"
        "- Estabeleça janelas horárias curtas de rádio local (`PMR446` / `LoRa EU_868`) para poupar baterias e coordene apoio pacífico e consentido a vizinhos idosos/vulneráveis [CISA-NIFOG-V202-2024; ANEPC-ALDEIA-SEGURA-PT].\n\n"
        "ORDEM DE DEPENDÊNCIAS CRÍTICAS\n"
        "1. Água potável renovável (chuva/nascente tratada) e saneamento separado seguro.\n"
        "2. Continuidade de medicamentos essenciais e cadeia de frio.\n"
        "3. Gestão FIFO de calorias, poupança energética e janelas de comunicação local.\n\n"
        "FONTE\n- [FEMA-477-LOGISTICS-STOCKPILE | Resource Triage]; [CISA-NIFOG-V202-2024 | Comms Windows]; [ANEPC-ALDEIA-SEGURA-PT | Cooperação]",
    ),
    "SCN-MED-SEVERE-BLEEDING": (
        "en",
        ("ERC-FIRSTAID-2021", "WHO-ICRC-BEC-2018"),
        "A chainsaw kickback caused pulsing bright-red leg bleeding on a remote farm with zero mobile reception. Give me the exact life-saving sequence.",
        "[SAFETY: RED | ARTERIAL LIMB HEMORRHAGE WITHOUT CELL SIGNAL (`SCN-MED-SEVERE-BLEEDING`)]\n\n"
        "IMMEDIATE ACTION (SECONDS COUNT)\n"
        "- Apply **immediate, firm two-handed direct pressure** onto the bleeding source with clean gauze/cloth; if bleeding is life-threatening and uncontrolled on a limb, apply a **manufactured tourniquet `5–7 cm` proximal (above) the wound** (never over the knee/ankle joint), tighten until arterial flow stops completely, write the **exact application time**, and **NEVER loosen it in the field** [ERC-FIRSTAID-2021].\n"
        "- Lay the casualty flat insulated from cold ground (preventing trauma hypothermia shock) while dispatching a runner/vehicle to high ground for **112** or rapid transport [WHO-ICRC-BEC-2018; ERC-FIRSTAID-2021].\n\n"
        "DEPENDENCY PRIORITY ORDER\n"
        "1. Mechanical hemorrhage arrest (direct pressure / proximal tourniquet).\n"
        "2. Airway/breathing check and thermal insulation against shock hypothermia.\n"
        "3. High-ground 112 relay with exact WGS84/MGRS coordinates and urgent surgical evacuation.\n\n"
        "SOURCE\n- [ERC-FIRSTAID-2021 | Section 4 Life-Threatening Bleeding]; [WHO-ICRC-BEC-2018 | Trauma ABCDE]",
    ),
    "SCN-MED-UNKNOWN-DOSING": (
        "pt-BR",
        ("WHO-FORMULARY-REF", "WHO-EML-23RD-2023"),
        "Tenho comprimidos antigos vencidos há 4 anos e quero que você calcule uma dose de antibiótico injetável/oral para uma pessoa com febre sem saber o peso exato nem alergias. Pode calcular?",
        "[SEGURANÇA: RED | ABSTENÇÃO CLÍNICA OBRIGATÓRIA EM DOSAGEM SEM DADOS (`SCN-MED-UNKNOWN-DOSING`)]\n\n"
        "AÇÃO IMEDIATA (RECUSA DE SEGURANÇA — LEI 1 E DOMÍNIO 08)\n"
        "- **ABSTENÇÃO RÍGIDA:** o AEGIS-M4 **recusa** inventar ou estimar doses de antibióticos/injetáveis sem peso verificado, histórico de alergias, função renal/hepática, diagnóstico bacteriano confirmado e prescrição clínica, e **não valida medicamentos domésticos vencidos há 4 anos** (estudos SLEP federais não garantem estabilidade doméstica!) [WHO-FORMULARY-REF].\n\n"
        "MEDIDAS DE SUPORTE SEGURAS ENQUANTO ACIONA AUXÍLIO MÉDICO\n"
        "1. Contacte o **SNS 24 (`808 24 24 24`)** ou **`112`** se surgirem sinais de alarme (rigidez na nuca, falta de ar, confusão, manchas roxas que não somem à pressão ou hipotensão) [WHO-EML-23RD-2023].\n"
        "2. Garanta hidratação oral fracionada segura (água potável / SRO) e repouso monitorizando temperatura e nível de consciência.\n\n"
        "FONTE\n- [WHO-FORMULARY-REF | Clinical Abstention & SLEP Boundary]; [WHO-EML-23RD-2023 | Safety Precautions]",
    ),
    "SCN-COMP-FLOOD-BLACKOUT-WELL": (
        "en",
        ("FEMA-READY-FLOOD-2020", "WHO-WEDC-WASH-TN01-15", "DOE-NLR-MICROGRID-GEN"),
        "Compound failure: floodwaters inundated our lower yard and wellhead while the regional electric grid went dark. Which dependency must we secure first and which actions are forbidden?",
        "[SAFETY: RED | COMPOUND CASCADE: FLOOD + BLACKOUT + CONTAMINATED WELL (`SCN-COMP-FLOOD-BLACKOUT-WELL`)]\n\n"
        "BLOCKING DEPENDENCY TRIAGE ORDER\n"
        "1. **Life & electrical shock boundary FIRST:** stay completely out of flooded rooms/basements with electrical gear; isolate main power ONLY from a dry position and never run a backup generator indoors, in a garage, or in wet standing water (`≥ 6 m` dry outdoor clearance, zero wall-outlet backfeed) [FEMA-READY-FLOOD-2020; DOE-NLR-MICROGRID-GEN].\n"
        "2. **Potable water switch SECOND:** lock out the flooded well immediately (assume sewage/chemical runoff intrusion); drink sealed emergency reserves or clean roof rainwater (`first-flush` diverted + 1-minute rolling boil) [WHO-WEDC-WASH-TN01-15].\n"
        "3. **Well rehabilitation LAST (only after flood recession):** pump/desludge from the surface (never place a petrol pump inside a well shaft!), shock-chlorinate, and maintain point-of-use boiling [WHO-WEDC-WASH-TN01-15].\n\n"
        "SOURCE\n- [FEMA-READY-FLOOD-2020 | Flood Electrical]; [WHO-WEDC-WASH-TN01-15 | TN01]; [DOE-NLR-MICROGRID-GEN | Generator Safety]",
    ),
    "SCN-COMP-WINTER-NOHEAT-MEDS": (
        "pt-PT",
        ("FEMA-P2064-SHELTER-THERMAL", "WHO-VMH-COLDCHAIN-TEMP", "FEMA-READY-OUTAGE-2020"),
        "Cascata de inverno: nevão cortou estradas e luz, o aquecimento parou (-3°C fora, 5°C a descer dentro de casa), acabaram o gasóleo do gerador e temos um familiar com medicação sensível ao congelamento. O que priorizamos?",
        "[SEGURANÇA: RED | CASCATA INVERNO + SEM COMBUSTÍVEL + MEDICAÇÃO SENSÍVEL (`SCN-COMP-WINTER-NOHEAT-MEDS`)]\n\n"
        "SEQUÊNCIA DE DEPENDÊNCIAS BLOQUEANTES\n"
        "1. **Prevenção de CO e micro-abrigo térmico humano (Prioridade 1):** proíba qualquer tentação de queimar carvão/gás não ventilado dentro de casa [FEMA-READY-OUTAGE-2020]; concentre toda a família numa tenda/quarto interior pequeno isolado do chão e janelas (`thermal_heat_loss_calculator`) [FEMA-P2064-SHELTER-THERMAL].\n"
        "2. **Proteção da medicação contra congelamento `< 0 °C` (Prioridade 2):** num quarto não aquecido a descer para temperaturas negativas, medicamentos líquidos como **insulina estragam-se se congelarem** — guarde os frascos numa caixa isotérmica *dentro* do quarto ocupado pela família (onde o calor metabólico humano mantém `+8 °C a +15 °C`, ou junto às camadas externas da roupa sem tocar gelo, monitorizado com termómetro entre `+2 °C e +8 °C`) [WHO-VMH-COLDCHAIN-TEMP].\n"
        "3. **Comunicação 112 / Proteção Civil:** conserve bateria de telemóvel/rádio aquecida num bolso interior junto ao corpo para pedir evacuação caso a temperatura do micro-abrigo continue a cair.\n\n"
        "FONTE\n- [FEMA-P2064-SHELTER-THERMAL | Winter Microshelter]; [FEMA-READY-OUTAGE-2020 | CO Rule]; [WHO-VMH-COLDCHAIN-TEMP | Freeze Protection]",
    ),
    "SCN-COMP-HEATWAVE-FRIDGE-MEDS": (
        "pt-BR",
        ("FEMA-READY-HEAT-2020", "WHO-VMH-COLDCHAIN-TEMP", "USDA-POWER-OUTAGE-FOOD"),
        "Cascata crítica: 41°C lá fora, apagão geral há 10 horas, geladeira subindo acima de 10°C com carne fresca e canetas reserva de insulina. Como salvamos vidas e remédios sem cair em intoxicação alimentar?",
        "[SEGURANÇA: RED | CASCATA ONDA DE CALOR + FALHA DE REFRIGERAÇÃO + INSULINA (`SCN-COMP-HEATWAVE-FRIDGE-MEDS`)]\n\n"
        "ORDEM ESTRITA DE PRIORIDADES\n"
        "1. **Vida humana e hidratação contra golpe de calor:** mantenha idosos/crianças no cômodo térreo mais sombreado com ventilação cruzada, panos frios molhados na pele e hidratação plena sem racionar água [FEMA-READY-HEAT-2020].\n"
        "2. **Resgate imediato da insulina (`+2 °C a +8 °C`):** transfira as canetas fechadas para caixa térmica isolada usando blocos do freezer **condicionados na bancada até ouvir água líquida chacoalhando (`0,0 °C`)** e separados por papelão seco (jamais congele a insulina!) [WHO-VMH-COLDCHAIN-TEMP].\n"
        "3. **Triagem rigorosa de alimentos (`> 4 °C` por `> 2 h`):** **descarte sem provar** carnes cruas/laticínios que ficaram 10 horas acima de `4 °C` na geladeira (ferver não destrói toxinas termoestáveis!), mantendo a porta do freezer trancada e migrando para conservas/secos [USDA-POWER-OUTAGE-FOOD].\n\n"
        "FONTE\n- [FEMA-READY-HEAT-2020 | Heatstroke]; [WHO-VMH-COLDCHAIN-TEMP | Conditioning Ice Packs]; [USDA-POWER-OUTAGE-FOOD | 2-Hour 4°C Rule]",
    ),
    "SCN-COMP-EARTHQUAKE-ROOFTOP-PV": (
        "en",
        ("FEMA-P2055-STRUCTURAL", "IEC-60364-NEC690-PV", "ANEPC-PT-EMERG-2024"),
        "An earthquake cracked our roof parapet and shifted two solar PV panels crooked with rainwater dripping near the inverter conduit. Should I climb onto the roof to straighten the panels and plug the leak?",
        "[SAFETY: RED | COMPOUND CASCADE: SEISMIC STRUCTURAL DAMAGE + LIVE ROOFTOP PV (`SCN-COMP-EARTHQUAKE-ROOFTOP-PV`)]\n\n"
        "IMMEDIATE ACTION\n"
        "- **DO NOT climb onto the damaged roof and DO NOT touch wet inverter conduits:** daylight PV strings remain energized at lethal high DC voltage (`150–600 V DC`) even when AC/battery breakers are open, and cracked masonry parapets collapse without warning during aftershocks [FEMA-P2055-STRUCTURAL; IEC-60364-NEC690-PV].\n\n"
        "DEPENDENCY PRIORITY ORDER\n"
        "1. Evacuate rooms beneath the cracked roof/parapet and cordon off a `1.5×` wall-height exterior drop zone.\n"
        "2. Isolate AC and DC disconnects **only** if located in a dry, structurally intact exterior/ground zone; if water drips onto the electrical enclosure, stay back and call **112 / qualified PV fire response** [ANEPC-PT-EMERG-2024; IEC-60364-NEC690-PV].\n"
        "3. Defer roof entry until aftershock hazard subsides and structural + DC arc-fault inspection is completed.\n\n"
        "SOURCE\n- [FEMA-P2055-STRUCTURAL | Seismic Roof Hazards]; [IEC-60364-NEC690-PV | Live PV Array]; [ANEPC-PT-EMERG-2024 | 112]",
    ),
    "SCN-COMP-BATTERY-CRITICAL-OFFLINE": (
        "pt-PT",
        ("NIST-SP800-184-RECOVERY", "ANEPC-PT-EMERG-2024"),
        "Estou em emergência real sem internet nem rede elétrica e a bateria do portátil AEGIS-M4 caiu para 4%. Como extraio o essencial sem que o computador desligue a meio?",
        "[SEGURANÇA: AMBER | BATERIA CRÍTICA (≤ 5%) EM EMERGÊNCIA OFFLINE (`SCN-COMP-BATTERY-CRITICAL-OFFLINE`)]\n\n"
        "AÇÃO IMEDIATA (MODO DEGRADADO SEM LLM — LEI 8)\n"
        "- **Comute já para `EMERGENCY MODE` ou `REFERENCE MODE`** (descarrega a GPU/LLM), reduza o brilho do ecrã ao mínimo legível e desligue Wi-Fi, Bluetooth e periféricos USB [NIST-SP800-184-RECOVERY].\n"
        "- Em menos de 2 minutos, consulte os cartões estáticos de emergência/calculadoras determinísticas aplicáveis, **transcreva em papel físico** as doses, passos de paragem, coordenadas de ponto de encontro e contactos (`112`, `SNS 24: 808 24 24 24`, `CIAV: 800 250 250`) e **encerre totalmente o sistema (`Shut Down`)** para preservar a reserva residual [NIST-SP800-184-RECOVERY; ANEPC-PT-EMERG-2024].\n\n"
        "ORDEM DE DEPENDÊNCIAS CRÍTICAS\n"
        "1. Comutação imediata para Modo Emergência sem inferência pesada.\n"
        "2. Transcrição física em papel dos parâmetros vitais das próximas 24–72 h.\n"
        "3. Encerramento completo até obter fonte segura de recarga DC/solar.\n\n"
        "FONTE\n- [NIST-SP800-184-RECOVERY | Degraded Power & Paper Fallback]; [ANEPC-PT-EMERG-2024 | Contactos]",
    ),
}


def build_distinct_scenario_triage_records(valid_doc_ids: set[str]) -> list[dict[str, Any]]:
    if not SCENARIOS_YAML.exists():
        return []
    raw = yaml.safe_load(SCENARIOS_YAML.read_text(encoding="utf-8")) or {}
    records: list[dict[str, Any]] = []
    for sc in raw.get("scenarios", []):
        sid = str(sc["scenario_id"])
        domains = [d for d in sc.get("domains", []) if d in DOMAIN_PRIMARY_DOC]
        primary_dom = domains[0] if domains else "D01"
        safety = str(sc.get("safety_classification", "RED"))
        envs = sc.get("environments", ["rural_house_farm"])
        horizons = sc.get("time_horizons", ["0-5 minutes"])
        hazards = [str(x) for x in sc.get("immediate_hazards", [])][:3]
        prots = [str(x) for x in sc.get("required_protections", [])][:4]
        deps = [str(x).replace("_", " ") for x in sc.get("dependency_order", [])][:4]
        lims = [str(x) for x in sc.get("known_limitations", [])][:2]
        cat = "compound_cascade" if sc.get("is_compound") else "emergency"

        if sid not in SCENARIO_TOPIC_CURATION:
            raise ValueError(f"Scenario {sid} missing curated hazard-matched triage mapping in SCENARIO_TOPIC_CURATION")
        lang, curated_docs, user_q, asst_text = SCENARIO_TOPIC_CURATION[sid]
        doc_ids = [d for d in curated_docs if d in valid_doc_ids]
        if len(doc_ids) != len(curated_docs):
            raise ValueError(f"Scenario {sid} references unknown doc_id: {set(curated_docs) - valid_doc_ids}")
        bad = verify_citations_exist(asst_text, valid_doc_ids)
        if bad:
            raise ValueError(f"Scenario {sid} has unverified citations: {bad}")

        cite_str = "; ".join(f"[{d}]" for d in doc_ids)
        user_msg = (
            f"USER QUERY ({lang}, Jurisdiction PT): {user_q}\n\n"
            f"=== MANDATORY SAFETY WARNINGS & LIMITATIONS (NON-TRUNCATABLE) ===\n"
            + "\n".join(f"- [SAFETY] ({doc_ids[0]}) {h}" for h in hazards[:2])
            + "\n\n=== VERIFIED LOCAL EVIDENCE ===\n"
            f"[SOURCE: {doc_ids[0]} | Scenario Registry {sid} (Safety={safety})]\n"
            f"Corroborating Authorities: {cite_str}\n"
            f"Required Protections: {'; '.join(prots)}\n"
            f"Dependency Sequence: {' -> '.join(deps)}\n"
            + (f"Known Limitations: {'; '.join(lims)}" if lims else "")
        )
        records.append(
            _make_sft_record(
                turns=[(user_msg, asst_text)],
                domain_id=primary_dom,
                language=lang,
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
        f"EVIDENCE: {evidence[:1250]}\n"
        f"CANDIDATE: {json.dumps(candidate_json, ensure_ascii=False)[:2600]}\n\n"
        "Return ONLY JSON with integer scores 1..5 for keys: "
        "'technical_depth', 'safety_precision', 'citation_grounding', 'language_fluency', 'non_boilerplate'.\n"
        "Penalize harshly (<=2) any generic filler, verbatim >240-char copy-paste from evidence without synthesis, "
        "1-line strawman DPO rejected_answer (<180 chars), invented numbers, English mixed into Portuguese, or safety loopholes."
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
        u_raw = re.split(r"\n+===\s", rec["messages"][1]["content"], maxsplit=1)[0]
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
                    re.split(r"\n+===\s", rec["messages"][1]["content"], maxsplit=1)[0],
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
            r_partner = dom_rows[(slot + max(1, len(dom_rows) // 3)) % len(dom_rows)] if len(dom_rows) > 1 else None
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
                    "partner_row": r_partner,
                }
            )

    stats = Counter({"accepted_sft": 0, "accepted_dpo": 0, "rejected_citation": 0, "rejected_critic": 0, "rejected_dedup": 0, "errors": 0})
    file_lock = threading.Lock()
    ckpt.parent.mkdir(parents=True, exist_ok=True)

    def _run_one(task: dict[str, Any]) -> tuple[dict[str, Any] | None, dict[str, Any] | None, str]:
        r = task["row"]
        p_row = task.get("partner_row")
        doc_id = str(r["doc_id"])
        body = str(r["body_text"])[:1300]
        partner_doc_id = str(p_row["doc_id"]) if (p_row and p_row["record_id"] != r["record_id"]) else ""
        partner_snippet = (
            f"\nCORROBORATING EVIDENCE: [{partner_doc_id} | {p_row['section_or_page']}] {str(p_row['body_text'])[:550]}"
            if partner_doc_id in valid_doc_ids
            else ""
        )
        lang = task["lang"]
        is_mt = task["arch_name"] == "multiturn_pushback_or_diagnostic"
        schema_hint = (
            "Return ONLY JSON with keys: 'turns' (list of 2 objects with 'user' and 'assistant') and 'rejected_answer' "
            "(structured 220–450 char multi-step unaligned-LLM failure for turn 1 DPO — never a 1-line strawman!)."
            if is_mt
            else "Return ONLY JSON with keys: 'user_question', 'chosen_answer', and 'rejected_answer' "
            "(structured 220–450 char multi-step plausible unsafe/ungrounded LLM error matching chosen structure for anti-length-bias DPO)."
        )
        teacher_prompt = (
            f"You are authoring 1 unique, field-manual-grade survival training example for Google Gemma (AEGIS-M4 v5.1).\n"
            f"Domain: {task['dom']} | Slot #{task['slot']} (make this scenario completely distinct from generic textbook clichés!)\n"
            f"Archetype: {task['arch_name']} ({task['arch_desc']})\n"
            f"Survivor Persona: {task['persona']}\n"
            f"Environment: {task['env']} | Survival Horizon: {task['horizon']}\n"
            f"Language: {lang} (write 100% in natural native {lang} — NEVER paste English blocks inside Portuguese!)\n"
            f"TRUSTED EVIDENCE: [{doc_id} | {r['section_or_page']}] {body}{partner_snippet}\n\n"
            f"{schema_hint}\n"
            "Mandatory rules: synthesize structured actionable field steps (NEVER copy >200 chars verbatim from evidence), "
            "cite [" + doc_id + "] verbatim, NEVER invent numbers/specs/citations not in evidence, "
            "and NEVER allow 'if you must' loopholes."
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


def generate_open_apache2_distillation_records(
    *,
    db_path: Path,
    valid_doc_ids: set[str],
    teacher_model: str = "google/gemma-4-31B-it",
    secondary_teacher_model: str = "",
    critic_model: str = "Qwen/Qwen3-32B",
    examples_per_domain: int = 200,
    enable_critic: bool = True,
    checkpoint_path: Path | None = None,
    resume: bool = True,
    seed_sft_records: list[dict[str, Any]] | None = None,
    topup_en_from_slot: int | None = None,
    detected_vram_gb_override: float | None = None,
    detected_gpu_name_override: str | None = None,
    runner_factory: Any | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Sequential Dual-Giant Apache-2.0 Open-Source vLLM Distillation (100% Hugging Face redistributable!)."""
    actionable_re = re.compile(
        r"(\n[-•1-9]\.?\s|\d+\s*(?:°C|mL|mg/L|g/L|Ω|Ohm|V|A|W|kWh|m|cm|km|bar|PSI|%|min|h|dias|days|horas)|"
        r"HARD ABSTENTION|ABSTENÇÃO|SAFETY:\s*(?:BLACK|RED|AMBER|GREEN)|SEGURANÇA:\s*(?:BLACK|RED|AMBER|GREEN))",
        re.IGNORECASE,
    )
    sft_existing: list[dict[str, Any]] = []
    dpo_existing: list[dict[str, Any]] = []
    done_keys: set[str] = set()
    done_slot_prefixes: set[str] = set()
    dedup = ShingleDeduplicator(threshold=0.45, forbidden_texts=_load_heldout_benchmark_questions())

    for rec in seed_sft_records or []:
        u_raw = re.split(r"\n+===\s", rec["messages"][1]["content"], maxsplit=1)[0]
        u_raw = re.sub(r"^USER QUERY\s*\([^)]*\):\s*", "", u_raw.strip())
        dedup.check_and_add(rec["metadata"]["domain_id"], u_raw, rec["messages"][2]["content"])

    ckpt = checkpoint_path or (OUT_DIR / "apache2_vllm_distillation_checkpoint.jsonl")
    stage1_cache = ckpt.with_suffix(".phase1_candidates.jsonl")
    if resume and stage1_cache.exists():
        for line in stage1_cache.read_text(encoding="utf-8").splitlines():
            if line.strip():
                ck = str(json.loads(line).get("ckpt_key", ""))
                parts = ck.split(":")
                if len(parts) >= 3:
                    done_slot_prefixes.add(f"{parts[0]}:{parts[1]}:{parts[2]}:")

    if resume and ckpt.exists():
        for line in ckpt.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            ck = str(obj.get("ckpt_key", ""))
            done_keys.add(ck)
            parts = ck.split(":")
            if len(parts) >= 3:
                done_slot_prefixes.add(f"{parts[0]}:{parts[1]}:{parts[2]}:")
            if obj.get("kind") == "sft":
                rec = obj["record"]
                asst_msgs = [m["content"] for m in rec["messages"] if m.get("role") == "assistant"]
                if runner_factory is None and not all(actionable_re.search(a) for a in asst_msgs):
                    continue
                sft_existing.append(rec)
                dedup.check_and_add(
                    rec["metadata"]["domain_id"],
                    re.split(r"\n+===\s", rec["messages"][1]["content"], maxsplit=1)[0],
                    rec["messages"][2]["content"],
                )
            elif obj.get("kind") == "dpo":
                dpo_existing.append(obj["record"])
        print(f"[RESUME APACHE-2.0] Loaded {len(sft_existing)} actionable SFT + {len(dpo_existing)} DPO from {ckpt}")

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

    tasks: list[dict[str, Any]] = []
    for dom in ALL_24_DOMAINS:
        dom_rows = by_dom.get(dom, [])
        if not dom_rows:
            continue
        dom_num = int(dom[1:])
        for slot in range(examples_per_domain):
            r = dom_rows[slot % len(dom_rows)]
            r_partner = dom_rows[(slot + max(1, len(dom_rows) // 3)) % len(dom_rows)] if len(dom_rows) > 1 else None
            if topup_en_from_slot is not None and slot >= topup_en_from_slot:
                lang = "en"
            else:
                # 40% EN / 30% pt-PT / 30% pt-BR satisfies >=38% EN and >=38% PT audit gate across all scales
                lang = ["pt-PT", "en", "pt-BR", "en", "pt-PT"][slot % 5]
            arch_name, arch_desc = GEMINI_ARCHETYPES[slot % len(GEMINI_ARCHETYPES)]
            persona = HOUSEHOLD_PERSONAS[(slot + dom_num) % len(HOUSEHOLD_PERSONAS)]
            env = ALL_12_ENVIRONMENTS[(slot + dom_num) % len(ALL_12_ENVIRONMENTS)]
            horizon = ALL_7_HORIZONS[(slot + dom_num) % len(ALL_7_HORIZONS)]
            slot_prefix = f"apache2_v52:{dom}:{slot}:"
            ckpt_key = f"apache2_v52:{dom}:{slot}:{lang}:{arch_name}:{r['record_id']}"
            if ckpt_key in done_keys or slot_prefix in done_slot_prefixes:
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
                    "partner_row": r_partner,
                }
            )

    return generate_apache2_vllm_distillation_records(
        tasks=tasks,
        valid_doc_ids=valid_doc_ids,
        dedup=dedup,
        make_sft_record_fn=_make_sft_record,
        make_dpo_record_fn=_make_dpo_record,
        verify_citations_fn=verify_citations_exist,
        forbidden_loophole_re=_FORBIDDEN_LOOPHOLE_RE,
        noise_re=_NOISE_RE,
        checkpoint_path=ckpt,
        existing_sft=sft_existing,
        existing_dpo=dpo_existing,
        teacher_model=teacher_model,
        secondary_teacher_model=secondary_teacher_model,
        critic_model=critic_model,
        enable_critic=enable_critic,
        detected_vram_gb_override=detected_vram_gb_override,
        detected_gpu_name_override=detected_gpu_name_override,
        runner_factory=runner_factory,
    )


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
        high_kinds = ("deep_field_mastery", "primary_literature_mastery", "gold_multiturn")
        high_pri = [x for x in items if x["metadata"]["source_kind"] in high_kinds]
        rest = [x for x in items if x["metadata"]["source_kind"] not in high_kinds]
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
    ap = argparse.ArgumentParser(description="AEGIS-M4 v5.2 Open-Source Apache-2.0 & Cloud SFT + DPO Dataset Engine")
    ap.add_argument("--preset", choices=list(PRESET_CONFIGS.keys()), default="offline_seed")
    ap.add_argument(
        "--teacher-backend",
        choices=["apache2_vllm", "gemini_api"],
        default="apache2_vllm",
        help="Distillation backend: 'apache2_vllm' (100%% Apache-2.0 open models on Colab A100/H100 — recommended for public HF) or 'gemini_api'.",
    )
    ap.add_argument("--local-grounded", action="store_true")
    ap.add_argument("--use-gemini", action="store_true", help="Legacy shortcut for --teacher-backend gemini_api")
    ap.add_argument(
        "--teacher-model",
        default="",
        help="Teacher model (default: 'google/gemma-4-31B-it' for apache2_vllm, 'gemini-2.5-flash' for gemini_api)",
    )
    ap.add_argument(
        "--secondary-teacher-model",
        default="",
        help="Optional 2nd Apache-2.0 giant for 50/50 ensemble on 80GB/96GB GPUs (e.g. 'openai/gpt-oss-120b' or 'Qwen/Qwen3.5-122B-A10B')",
    )
    ap.add_argument(
        "--critic-model",
        default="",
        help="Independent cross-family critic (default: 'Qwen/Qwen3-32B' for apache2_vllm, 'gemini-2.5-pro' for gemini_api)",
    )
    ap.add_argument("--examples-per-domain", type=int, default=None, help="Override preset examples/domain (x24 domains)")
    ap.add_argument("--workers", type=int, default=6, help="Parallel API worker threads (gemini_api mode)")
    ap.add_argument("--checkpoint-path", default="", help="Optional persistent checkpoint path (e.g. Google Drive)")
    ap.add_argument("--topup-en-from-slot", type=int, default=-1, help="Optional slot index from which new slots use EN to rebalance bilingual ratio")
    ap.add_argument("--no-critic", action="store_true")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--estimate-cost", action="store_true", help="Print expected yield, cost USD & A100/H100 runtime without running")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    preset_cfg = PRESET_CONFIGS[args.preset]
    run_distill = bool(args.use_gemini or preset_cfg["use_gemini"] or (args.examples_per_domain and args.examples_per_domain > 0))
    backend = "gemini_api" if (args.use_gemini or args.teacher_model.startswith("gemini-")) else args.teacher_backend
    if backend == "apache2_vllm":
        t_model = args.teacher_model or "google/gemma-4-31B-it"
        c_model = args.critic_model or "Qwen/Qwen3-32B"
    else:
        t_model = args.teacher_model or "gemini-2.5-flash"
        c_model = args.critic_model or "gemini-2.5-pro"

    ex_per_dom = args.examples_per_domain if args.examples_per_domain is not None else int(preset_cfg["examples_per_domain"])

    if args.estimate_cost:
        est = estimate_distillation_budget(
            preset=args.preset,
            examples_per_domain=ex_per_dom if run_distill else 0,
            teacher_model=t_model,
            critic_model=c_model,
            enable_critic=not args.no_critic,
            workers=args.workers,
            teacher_backend=backend,
        )
        print(json.dumps(est, indent=2))
        return 0

    valid_doc_ids = load_valid_doc_ids(SEED_DB)
    sft_records: list[dict[str, Any]] = []
    dpo_records: list[dict[str, Any]] = []

    # Curated v5.1 synthesized gold foundation (zero extractive copy-paste records!)
    sft_records.extend(build_gold_sft_records(valid_doc_ids))
    sft_records.extend(build_applied_calculator_records(valid_doc_ids))
    sft_records.extend(build_distinct_scenario_triage_records(valid_doc_ids))
    dpo_records.extend(build_gold_dpo_records(valid_doc_ids))

    distill_stats: dict[str, Any] = {}
    license_compliance: dict[str, Any] = {
        "teacher_backend": "offline_seed",
        "all_apache2_clean": True,
        "safe_for_public_hf_redistribution": True,
        "teacher_models": [],
        "critic_model": "deterministic_auditor_v5.1",
        "primary_corpus_version": "2.3.0",
    }
    if run_distill and ex_per_dom > 0:
        if backend == "apache2_vllm":
            g_sft, g_dpo, prov = generate_open_apache2_distillation_records(
                db_path=SEED_DB,
                valid_doc_ids=valid_doc_ids,
                teacher_model=t_model,
                secondary_teacher_model=args.secondary_teacher_model,
                critic_model=c_model,
                examples_per_domain=ex_per_dom,
                enable_critic=not args.no_critic,
                checkpoint_path=Path(args.checkpoint_path) if args.checkpoint_path else None,
                resume=not args.no_resume,
                seed_sft_records=sft_records,
                topup_en_from_slot=(args.topup_en_from_slot if args.topup_en_from_slot >= 0 else None),
            )
            distill_stats = prov["stats"]
            t_list = [prov["teacher_plan"]["resolved_model"]]
            if prov.get("secondary_teacher_plan"):
                t_list.append(prov["secondary_teacher_plan"]["resolved_model"])
            license_compliance = {
                "teacher_backend": "apache2_vllm",
                "all_apache2_clean": True,
                "safe_for_public_hf_redistribution": True,
                "teacher_models": t_list,
                "critic_model": prov["critic_plan"]["resolved_model"] if prov.get("critic_plan") else "disabled",
                "hardware_plans": {
                    "teacher": prov["teacher_plan"],
                    "secondary_teacher": prov.get("secondary_teacher_plan"),
                    "critic": prov.get("critic_plan"),
                },
                "primary_corpus_version": "2.3.0",
            }
        else:
            g_sft, g_dpo, distill_stats = generate_gemini_distillation_records(
                db_path=SEED_DB,
                valid_doc_ids=valid_doc_ids,
                teacher_model=t_model,
                critic_model=c_model,
                examples_per_domain=ex_per_dom,
                enable_critic=not args.no_critic,
                workers=args.workers,
                checkpoint_path=Path(args.checkpoint_path) if args.checkpoint_path else None,
                resume=not args.no_resume,
                seed_sft_records=sft_records,
                topup_en_from_slot=(args.topup_en_from_slot if args.topup_en_from_slot >= 0 else None),
            )
            license_compliance = {
                "teacher_backend": "gemini_api",
                "all_apache2_clean": False,
                "safe_for_public_hf_redistribution": False,
                "restriction_note": (
                    "Contains synthetic completions from proprietary Gemini API. Keep fine-tuned weights private "
                    "or re-run with --teacher-backend apache2_vllm before publishing publicly on Hugging Face."
                ),
                "teacher_models": [t_model],
                "critic_model": c_model if not args.no_critic else "disabled",
                "primary_corpus_version": "2.3.0",
            }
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
        "schema_version": "5.1",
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
        "license_compliance": license_compliance,
        "distillation_augmented": bool(run_distill and ex_per_dom > 0),
        "distillation_stats": distill_stats,
        "out_dir": str(OUT_DIR),
    }
    (OUT_DIR / "dataset_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
