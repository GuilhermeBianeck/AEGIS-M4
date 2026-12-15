"""Country-Agnostic Regional Profiles & Foreign-Agency Cultural Localization Bridge.

Solves two core survival-platform requirements:
1. Country-Agnostic Operation: Switching countries dynamically adapts emergency contacts,
   power-grid specs (voltage/frequency/wiring), license-exempt radio frequencies, regulatory
   equivalents, unit systems, map viewport & landmarks, and localized quick-action prompts.
2. The "FEMA Acronym Problem": English technical manuals (FEMA, USDA, OSHA, CISA, US Army FM/TM)
   contain universally valid physics, engineering, and microbiology, but foreign agency acronyms
   mean nothing to users in Portugal, Brazil, Spain, France, Germany, UK, Australia, or Japan.
   This bridge translates cryptic foreign institutional prefixes into plain-language functional
   descriptions + the user's local institutional equivalent while preserving exact [DOC-ID] provenance.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CountryProfile:
    code: str
    flag: str
    name_en: str
    name_pt: str
    name_local: str
    default_language: str  # "pt-PT" | "pt-BR" | "en"
    unit_system: str  # "metric" | "imperial_metric"
    power_grid_short: str
    power_grid_detail: str
    radio_short: str
    radio_detail: str
    emergency_primary: str
    contacts: tuple[dict[str, str], ...]
    agencies: dict[str, str]
    map_view: dict[str, float]  # lat, lon, zoom, min_lat, max_lat, min_lon, max_lon
    default_waypoints: tuple[dict[str, Any], ...]
    sample_prompts_en: tuple[dict[str, str], ...]
    sample_prompts_pt: tuple[dict[str, str], ...]


COUNTRY_PROFILES: dict[str, CountryProfile] = {
    "PT": CountryProfile(
        code="PT",
        flag="🇵🇹",
        name_en="Portugal",
        name_pt="Portugal",
        name_local="Portugal",
        default_language="pt-PT",
        unit_system="metric",
        power_grid_short="230 V / 50 Hz",
        power_grid_detail="230 V AC monofásico / 400 V trifásico · 50 Hz · Tomada Schuko Tipo F · Norma RTIEBT / IEC 60364 (Castanho=Fase, Azul=Neutro, Verde/Amarelo=Terra)",
        radio_short="PMR446 (0.5 W) · LoRa EU868",
        radio_detail="ANACOM QNAF: PMR446 isento de licença (446.0–446.2 MHz, máx. 0.5 W ERP, antena integrada) e SRD/LoRa EU868 (869.400–869.650 MHz, máx. 500 mW ERP, 10% duty cycle)",
        emergency_primary="112",
        contacts=(
            {"service_en": "National Emergency (INEM / Fire / Police)", "service_pt": "Emergência Nacional (INEM / Bombeiros / PSP / GNR)", "number": "112", "scope": "PT / EU"},
            {"service_en": "SNS 24 National Health Triage", "service_pt": "SNS 24 (Triagem Clínica e Saúde)", "number": "808 24 24 24", "scope": "PT"},
            {"service_en": "CIAV Poison Information Center", "service_pt": "CIAV (Centro de Informação Antivenenos — INEM)", "number": "800 250 250", "scope": "PT"},
            {"service_en": "Forest Fire & Civil Protection Alert", "service_pt": "Proteção Civil / Incêndios Rurais", "number": "112 / 117", "scope": "PT"},
        ),
        agencies={
            "civil_protection": "ANEPC (Autoridade Nacional de Emergência e Proteção Civil)",
            "health": "DGS (Direção-Geral da Saúde) / INEM / SNS 24",
            "food_safety": "ASAE / DGAV / DGS",
            "medicines": "INFARMED",
            "workplace_safety": "ACT (Autoridade para as Condições do Trabalho) / DGEG",
            "telecom": "ANACOM",
            "structural_engineering": "LNEC / Eurocódigos Estruturais",
            "water_environment": "ERSAR / APA (Agência Portuguesa do Ambiente)",
        },
        map_view={"lat": 39.55, "lon": -8.05, "zoom": 6.6, "min_lat": 36.8, "max_lat": 42.3, "min_lon": -9.7, "max_lon": -6.0},
        default_waypoints=(
            {"waypoint_id": "WP-PT-LIS-01", "name": "Lisboa — Ponto Alto Parque Eduardo VII", "category": "rally_point", "lat": 38.7294, "lon": -9.1526, "elevation_m": 95.0, "notes": "Zona aberta elevada de reagrupamento urbano."},
            {"waypoint_id": "WP-PT-LIS-HOSP", "name": "Hospital de Santa Maria (Lisboa)", "category": "medical", "lat": 38.7484, "lon": -9.1604, "elevation_m": 88.0, "notes": "Centro hospitalar universitário terciário."},
            {"waypoint_id": "WP-PT-OPO-01", "name": "Porto — Hospital de São João", "category": "medical", "lat": 41.1818, "lon": -8.6003, "elevation_m": 124.0, "notes": "Hospital central de referência Norte."},
            {"waypoint_id": "WP-PT-COI-01", "name": "Coimbra — CHUC / Mondego", "category": "medical", "lat": 40.2206, "lon": -8.4133, "elevation_m": 92.0, "notes": "Centro hospitalar universitário da região Centro."},
            {"waypoint_id": "WP-PT-EST-01", "name": "Serra da Estrela — Nascentes / Altitude", "category": "water", "lat": 40.3219, "lon": -7.6129, "elevation_m": 1993.0, "notes": "Bacia hidrográfica de montanha Mondego/Zêzere."},
            {"waypoint_id": "WP-PT-ALQ-01", "name": "Albufeira do Alqueva (Reserva Hídrica)", "category": "water", "lat": 38.1975, "lon": -7.4964, "elevation_m": 152.0, "notes": "Maior reserva estratégica de água superficial (Guadiana)."},
        ),
        sample_prompts_en=(
            {"label": "📻 PMR446 & LoRa Rules", "prompt": "What are the license-exempt PMR446 and EU868 LoRa radio power and frequency limits in Portugal?"},
            {"label": "💧 Flooded Well Rehab", "prompt": "Floodwater entered our household dug well — how do we rehabilitate and shock-chlorinate it safely?"},
            {"label": "☀️ Solar Cold Voc Check", "prompt": "10 solar panels Voc 49.5V beta -0.30%/C at -10C on a 500V inverter — is it safe to connect?"},
            {"label": "🥔 Potato Late Blight DIY", "prompt": "Potatoes show dark wet late-blight lesions without commercial fungicide — what DIY alternatives work?"},
            {"label": "🧱 Hydraulic Lime Mortar", "prompt": "How do I mix breathable hydraulic lime mortar NHL 3.5 for repairing a stone wall?"},
        ),
        sample_prompts_pt=(
            {"label": "📻 Rádio PMR446 & LoRa", "prompt": "Quais são os limites de frequência e potência para rádios PMR446 e LoRa 868 MHz em Portugal?"},
            {"label": "💧 Reabilitar Poço Inundado", "prompt": "Entrou água de cheia no nosso poço — como limpar, desinfetar com cloro e validar a segurança da água?"},
            {"label": "☀️ Tensão Fria Painéis PV", "prompt": "10 painéis solares em série (Voc 49.5V, beta -0.30%/°C) a -10°C num inversor de 500V — é seguro ligar?"},
            {"label": "🥔 Míldio na Batata (DIY)", "prompt": "Batatas com manchas castanhas de míldio sem fungicida comercial disponível — alternativas DIY seguras?"},
            {"label": "🧱 Argamassa de Cal NHL 3.5", "prompt": "Como preparar argamassa respirável de cal hidráulica NHL 3.5 para reparar uma parede de pedra antiga?"},
        ),
    ),
    "BR": CountryProfile(
        code="BR",
        flag="🇧🇷",
        name_en="Brazil",
        name_pt="Brasil",
        name_local="Brasil",
        default_language="pt-BR",
        unit_system="metric",
        power_grid_short="127 V / 220 V · 60 Hz",
        power_grid_detail="127 V ou 220 V AC (varia conforme estado/concessionária) · 60 Hz · Tomada NBR 14136 · Norma ABNT NBR 5410 (Azul-claro=Neutro, Verde/Amarelo=Terra)",
        radio_short="ANATEL FRS (0.5 W) · LoRa 915",
        radio_detail="ANATEL RadCom/FRS dispensado de outorga (462.56–467.71 MHz, máx. 0.5 W ERP) e LoRa AU915/LA915 (915–928 MHz com salto/limites ANATEL Ato 14448)",
        emergency_primary="192 / 193",
        contacts=(
            {"service_en": "SAMU Medical Ambulance", "service_pt": "SAMU (Atendimento Móvel de Urgência)", "number": "192", "scope": "BR"},
            {"service_en": "Fire Department & Rescue", "service_pt": "Corpo de Bombeiros (Incêndio / Resgate)", "number": "193", "scope": "BR"},
            {"service_en": "Civil Defense (Floods / Landslides)", "service_pt": "Defesa Civil (Enchentes / Deslizamentos)", "number": "199", "scope": "BR"},
            {"service_en": "ANVISA National Poison Hotline", "service_pt": "Disque-Intoxicação ANVISA / RENACIAT", "number": "0800 722 6001", "scope": "BR"},
        ),
        agencies={
            "civil_protection": "Defesa Civil Nacional (CENAD / Proteção e Defesa Civil)",
            "health": "Ministério da Saúde / SUS / SAMU 192",
            "food_safety": "ANVISA / MAPA / EMBRAPA",
            "medicines": "ANVISA",
            "workplace_safety": "Normas Regulamentadoras MTE (NR-10 Elétrica / NR-12 Máquinas) & ABNT",
            "telecom": "ANATEL",
            "structural_engineering": "ABNT NBR 6118 / Defesa Civil Engenharia",
            "water_environment": "Ministério da Saúde (Portaria Potabilidade) / ANA / IBAMA",
        },
        map_view={"lat": -15.78, "lon": -47.93, "zoom": 4.2, "min_lat": -33.8, "max_lat": 5.3, "min_lon": -74.0, "max_lon": -34.7},
        default_waypoints=(
            {"waypoint_id": "WP-BR-SP-01", "name": "São Paulo — Hospital das Clínicas FMUSP", "category": "medical", "lat": -23.5575, "lon": -46.6698, "elevation_m": 815.0, "notes": "Centro quaternário de trauma e emergências."},
            {"waypoint_id": "WP-BR-RJ-01", "name": "Rio de Janeiro — Ponto Alto Alto da Boa Vista", "category": "rally_point", "lat": -22.9614, "lon": -43.2736, "elevation_m": 380.0, "notes": "Cota elevada fora de planície de inundação costeira."},
            {"waypoint_id": "WP-BR-BSB-01", "name": "Brasília — Lago Paranoá / Planalto Central", "category": "water", "lat": -15.7942, "lon": -47.8822, "elevation_m": 1000.0, "notes": "Manancial superficial do Planalto Central."},
            {"waypoint_id": "WP-BR-POA-01", "name": "Porto Alegre — Hospital de Clínicas (Cota Segura)", "category": "medical", "lat": -30.0388, "lon": -51.2066, "elevation_m": 32.0, "notes": "Referência médica fora da cota baixa do Guaíba."},
            {"waypoint_id": "WP-BR-MAO-01", "name": "Manaus — Encontro das Águas / Bacia Amazônica", "category": "water", "lat": -3.1365, "lon": -59.9050, "elevation_m": 28.0, "notes": "Eixo fluvial estratégico Solimões/Negro."},
        ),
        sample_prompts_en=(
            {"label": "💧 Flooded Cistern Chlorination", "prompt": "Heavy floodwater entered our cistern — how do we clean and shock-chlorinate it safely with 2.5% sodium hypochlorite?"},
            {"label": "⚡ Generator Transfer 127/220V", "prompt": "How do I safely isolate a 127V/220V home panel before connecting a backup generator without backfeeding?"},
            {"label": "🥔 Potato & Tomato Blight DIY", "prompt": "Potatoes and tomatoes show late blight lesions with no store fungicide — what DIY treatments work?"},
            {"label": "🚜 Diesel Air-Bleeding", "prompt": "Diesel generator ran out of fuel and won't start after refilling — step-by-step air bleeding procedure?"},
        ),
        sample_prompts_pt=(
            {"label": "💧 Cisterna/Poço Pós-Enchente", "prompt": "Entrou água de enchente na cisterna — como limpar e fazer cloração de choque usando água sanitária 2,0–2,5%?"},
            {"label": "⚡ Gerador em Rede 127/220V", "prompt": "Como isolar com segurança o quadro 127V/220V antes de usar gerador portátil sem risco de retorno na rede?"},
            {"label": "🥔 Requeima (Míldio) na Batata", "prompt": "Batatas com manchas escuras de requeima/míldio sem fungicida comercial — alternativas caseiras eficazes?"},
            {"label": "🐍 Desidratação e Diarreia Aguda", "prompt": "Sem posto de saúde acessível após enchente: como preparar soro de reidratação oral exato e identificar sinais de alarme?"},
        ),
    ),
    "US": CountryProfile(
        code="US",
        flag="🇺🇸",
        name_en="United States",
        name_pt="Estados Unidos",
        name_local="United States",
        default_language="en",
        unit_system="imperial_metric",
        power_grid_short="120 / 240 V · 60 Hz",
        power_grid_detail="120 / 240 V Split-Phase AC · 60 Hz · NEMA 5-15 / L14-30 · NEC (NFPA 70) (Black/Red=Hot, White=Neutral, Green/Bare=Ground)",
        radio_short="FRS (2 W) · MURS · LoRa US915",
        radio_detail="FCC Part 95 license-exempt FRS (462/467 MHz, up to 2 W on ch 1–7 & 15–22, 0.5 W on ch 8–14), MURS (151–154 MHz, 2 W), and ISM/LoRa US915 (902–928 MHz)",
        emergency_primary="911",
        contacts=(
            {"service_en": "Emergency Dispatch (Fire / EMS / Police)", "service_pt": "Emergência Geral (Bombeiros / Ambulância / Polícia)", "number": "911", "scope": "US"},
            {"service_en": "Poison Control Center Hotline", "service_pt": "Centro de Controle de Intoxicações", "number": "1-800-222-1222", "scope": "US"},
            {"service_en": "Crisis & Disaster Distress Helpline", "service_pt": "Linha de Apoio em Desastres", "number": "988", "scope": "US"},
        ),
        agencies={
            "civil_protection": "FEMA (Federal Emergency Management Agency) & State OEM",
            "health": "CDC / HHS / State Department of Health",
            "food_safety": "USDA / FDA / NCHFP",
            "medicines": "FDA (U.S. Food and Drug Administration)",
            "workplace_safety": "OSHA (29 CFR 1910/1926) & NFPA",
            "telecom": "FCC (Federal Communications Commission)",
            "structural_engineering": "ASCE / ICC International Building Code / FEMA US&R",
            "water_environment": "EPA (Environmental Protection Agency)",
        },
        map_view={"lat": 39.50, "lon": -98.35, "zoom": 4.1, "min_lat": 24.4, "max_lat": 49.5, "min_lon": -125.0, "max_lon": -66.9},
        default_waypoints=(
            {"waypoint_id": "WP-US-DEN-01", "name": "Denver Front Range High-Ground Reference", "category": "rally_point", "lat": 39.7392, "lon": -104.9903, "elevation_m": 1609.0, "notes": "Elevated Rocky Mountain corridor reference."},
            {"waypoint_id": "WP-US-SEA-01", "name": "Seattle — Harborview Level-1 Trauma Center", "category": "medical", "lat": 47.6042, "lon": -122.3242, "elevation_m": 85.0, "notes": "Pacific Northwest regional Level-1 trauma center."},
            {"waypoint_id": "WP-US-HOU-01", "name": "Texas Medical Center (Houston)", "category": "medical", "lat": 29.7079, "lon": -95.3982, "elevation_m": 16.0, "notes": "Verify floodway clearance before transit."},
            {"waypoint_id": "WP-US-COL-01", "name": "Lake Mead / Colorado River Basin", "category": "water", "lat": 36.0160, "lon": -114.7377, "elevation_m": 372.0, "notes": "Southwest reservoir watershed landmark."},
        ),
        sample_prompts_en=(
            {"label": "📻 FCC FRS & LoRa US915", "prompt": "What are the license-exempt FRS, MURS, and US915 LoRa radio power rules in the United States?"},
            {"label": "⚡ 240V Generator Transfer", "prompt": "Why is backfeeding a 240V dryer outlet lethal and how does a mechanical breaker interlock work?"},
            {"label": "🥫 USDA Low-Acid Canning", "prompt": "What exact pressure and minutes are required to pressure-can green beans at 3,500 ft altitude?"},
            {"label": "💧 Flooded Well Shock", "prompt": "Floodwater contaminated our private well — step-by-step shock chlorination and chemical screening?"},
        ),
        sample_prompts_pt=(
            {"label": "📻 Rádio FRS & LoRa US915", "prompt": "Quais são os limites de potência dos rádios FRS e LoRa 915 MHz nos EUA?"},
            {"label": "🥫 Conserva sob Pressão USDA", "prompt": "Qual a pressão e tempo exatos para enlatar feijão-verde a 1.100 m de altitude?"},
        ),
    ),
    "UK": CountryProfile(
        code="UK",
        flag="🇬🇧",
        name_en="United Kingdom",
        name_pt="Reino Unido",
        name_local="United Kingdom",
        default_language="en",
        unit_system="metric",
        power_grid_short="230 V / 50 Hz (BS 7671)",
        power_grid_detail="230 V AC · 50 Hz · Fused BS 1363 Type G Plug · IET Wiring Regulations BS 7671 (Brown=Line, Blue=Neutral, Green/Yellow=Earth)",
        radio_short="Ofcom PMR446 (0.5 W) · UK868",
        radio_detail="Ofcom license-exempt PMR446 (446.0–446.2 MHz, max 0.5 W ERP, integral antenna) and IR2030 SRD/LoRa 869.40–869.65 MHz (max 500 mW ERP)",
        emergency_primary="999 / 112",
        contacts=(
            {"service_en": "Emergency Services (Ambulance / Fire / Police / Coastguard)", "service_pt": "Serviços de Emergência (999 / 112)", "number": "999 / 112", "scope": "UK"},
            {"service_en": "NHS Urgent Medical Helpline", "service_pt": "Linha Médica NHS 111", "number": "111", "scope": "UK"},
            {"service_en": "National Power Cut Helpline", "service_pt": "Falha na Rede Elétrica UK", "number": "105", "scope": "UK"},
        ),
        agencies={
            "civil_protection": "UK Resilience / Cabinet Office COBR & Local Resilience Forums",
            "health": "NHS / UKHSA (UK Health Security Agency)",
            "food_safety": "Food Standards Agency (FSA) / Food Standards Scotland",
            "medicines": "MHRA",
            "workplace_safety": "HSE (Health and Safety Executive) & IET BS 7671",
            "telecom": "Ofcom",
            "structural_engineering": "IStructE / Building Regulations & Eurocodes",
            "water_environment": "Environment Agency / SEPA / DWI",
        },
        map_view={"lat": 54.4, "lon": -2.8, "zoom": 5.6, "min_lat": 49.8, "max_lat": 60.9, "min_lon": -8.6, "max_lon": 1.8},
        default_waypoints=(
            {"waypoint_id": "WP-UK-LON-01", "name": "London — Royal London Major Trauma Centre", "category": "medical", "lat": 51.5186, "lon": -0.0590, "elevation_m": 15.0, "notes": "Major trauma centre; check Thames flood barrier status."},
            {"waypoint_id": "WP-UK-MAN-01", "name": "Peak District Pennine Watershed", "category": "water", "lat": 53.3800, "lon": -1.7700, "elevation_m": 490.0, "notes": "Upland reservoir catchment."},
            {"waypoint_id": "WP-UK-EDI-01", "name": "Edinburgh — Royal Infirmary", "category": "medical", "lat": 55.9218, "lon": -3.1362, "elevation_m": 78.0, "notes": "Scottish tertiary trauma center."},
        ),
        sample_prompts_en=(
            {"label": "📻 Ofcom PMR446 & LoRa", "prompt": "What are Ofcom license-exempt PMR446 and 868 MHz LoRa limits in the UK?"},
            {"label": "💧 Flooded Borehole Rehab", "prompt": "Surface floodwater entered our borehole — step-by-step shock chlorination and testing?"},
            {"label": "🧱 Hydraulic Lime Mortar", "prompt": "How do I mix breathable NHL 3.5 hydraulic lime mortar for repointing traditional stone masonry?"},
        ),
        sample_prompts_pt=(
            {"label": "📻 Rádio PMR446 no Reino Unido", "prompt": "Quais são as regras Ofcom para PMR446 e LoRa 868 MHz no Reino Unido?"},
        ),
    ),
    "ES": CountryProfile(
        code="ES",
        flag="🇪🇸",
        name_en="Spain",
        name_pt="Espanha",
        name_local="España",
        default_language="en",
        unit_system="metric",
        power_grid_short="230 V / 50 Hz (REBT)",
        power_grid_detail="230 V AC · 50 Hz · Schuko Tipo F · Reglamento Electrotécnico para Baja Tensión (REBT / UNE-HD 60364)",
        radio_short="PMR446 (0.5 W) · LoRa EU868",
        radio_detail="CNAF España: PMR446 sin licencia (446.0–446.2 MHz, máx. 0.5 W PRA) y SRD/LoRa EU868 (869.40–869.65 MHz, 500 mW PRA)",
        emergency_primary="112",
        contacts=(
            {"service_en": "General Emergency (112 Spain / EU)", "service_pt": "Emergência Geral (112 Espanha / UE)", "number": "112", "scope": "ES / EU"},
            {"service_en": "National Toxicology Service (INTCF)", "service_pt": "Serviço de Informação Toxicológica (INTCF)", "number": "91 562 04 20", "scope": "ES"},
        ),
        agencies={
            "civil_protection": "Protección Civil (DGPCE) / UME",
            "health": "Ministerio de Sanidad / Sistema Nacional de Salud",
            "food_safety": "AESAN",
            "medicines": "AEMPS",
            "workplace_safety": "INSST & REBT",
            "telecom": "CNMC / Secretaría de Estado de Telecomunicaciones",
            "structural_engineering": "Código Técnico de la Edificación (CTE) / Eurocódigos",
            "water_environment": "MITECO / Confederaciones Hidrográficas",
        },
        map_view={"lat": 40.2, "lon": -3.7, "zoom": 5.8, "min_lat": 35.9, "max_lat": 43.8, "min_lon": -9.4, "max_lon": 3.4},
        default_waypoints=(
            {"waypoint_id": "WP-ES-MAD-01", "name": "Madrid — Hospital Universitario La Paz", "category": "medical", "lat": 40.4811, "lon": -3.6874, "elevation_m": 715.0, "notes": "Hospital terciario de referencia."},
            {"waypoint_id": "WP-ES-BCN-01", "name": "Barcelona — Hospital Vall d'Hebron", "category": "medical", "lat": 41.4278, "lon": 2.1419, "elevation_m": 165.0, "notes": "Centro de trauma Cataluña."},
        ),
        sample_prompts_en=(
            {"label": "💧 Post-DANA Flood Water Safety", "prompt": "After flash flooding (DANA), how do we assess well contamination and purify drinking water safely?"},
            {"label": "☀️ Solar Cold Voc Check", "prompt": "10 solar panels Voc 49.5V beta -0.30%/C at -10C on a 500V inverter — safe or overvoltage?"},
        ),
        sample_prompts_pt=(
            {"label": "💧 Água após Cheia Rápida (DANA)", "prompt": "Após inundação súbita, como avaliar contaminação química vs biológica e tratar água com segurança?"},
        ),
    ),
    "FR": CountryProfile(
        code="FR",
        flag="🇫🇷",
        name_en="France",
        name_pt="França",
        name_local="France",
        default_language="en",
        unit_system="metric",
        power_grid_short="230 V / 50 Hz (NF C 15-100)",
        power_grid_detail="230 V AC · 50 Hz · Prise Type E/F · Norme NF C 15-100",
        radio_short="PMR446 (0.5 W) · LoRa EU868",
        radio_detail="ARCEP / ANFR: PMR446 libre (446.0–446.2 MHz, 0.5 W PAR) et LoRa EU868 (869.4–869.65 MHz, 500 mW PAR)",
        emergency_primary="112 / 15 / 18",
        contacts=(
            {"service_en": "European Emergency / SAMU / Pompiers", "service_pt": "Emergência 112 / SAMU 15 / Bombeiros 18", "number": "112 / 15 / 18", "scope": "FR / EU"},
        ),
        agencies={
            "civil_protection": "Sécurité Civile (DGSCGC)",
            "health": "Ministère de la Santé / Santé publique France / SAMU",
            "food_safety": "ANSES / DGCCRF",
            "medicines": "ANSM",
            "workplace_safety": "INRS / NF C 15-100",
            "telecom": "ANFR / ARCEP",
            "structural_engineering": "CSTB / Eurocodes",
            "water_environment": "ARS / Vigicrues",
        },
        map_view={"lat": 46.6, "lon": 2.3, "zoom": 5.7, "min_lat": 41.3, "max_lat": 51.1, "min_lon": -5.2, "max_lon": 9.6},
        default_waypoints=(
            {"waypoint_id": "WP-FR-PAR-01", "name": "Paris — Hôpital Pitié-Salpêtrière", "category": "medical", "lat": 48.8382, "lon": 2.3649, "elevation_m": 45.0, "notes": "AP-HP centre hospitalier majeur."},
            {"waypoint_id": "WP-FR-LYO-01", "name": "Lyon — Hôpital Édouard Herriot", "category": "medical", "lat": 45.7438, "lon": 4.8825, "elevation_m": 182.0, "notes": "Référence urgences Rhône-Alpes."},
        ),
        sample_prompts_en=(
            {"label": "⚡ NF C 15-100 Generator Isolation", "prompt": "How do I safely connect a backup generator to a 230V home panel with a manual transfer inverseur?"},
        ),
        sample_prompts_pt=(
            {"label": "⚡ Isolamento de Gerador 230V", "prompt": "Como ligar um gerador de emergência a um quadro 230V com inversor de rede manual seguro?"},
        ),
    ),
    "DE": CountryProfile(
        code="DE",
        flag="🇩🇪",
        name_en="Germany / DACH",
        name_pt="Alemanha / DACH",
        name_local="Deutschland",
        default_language="en",
        unit_system="metric",
        power_grid_short="230 V / 50 Hz (VDE 0100)",
        power_grid_detail="230 V / 400 V AC · 50 Hz · Schuko Typ F · DIN VDE 0100",
        radio_short="PMR446 · Freenet 149 MHz · EU868",
        radio_detail="BNetzA: PMR446 (446.0–446.2 MHz, 0.5 W ERP), Freenet (149 MHz, 1 W ERP in DE), and LoRa EU868 (869.4–869.65 MHz, 500 mW)",
        emergency_primary="112",
        contacts=(
            {"service_en": "Fire & Medical Emergency (Notruf)", "service_pt": "Emergência Bombeiros e Médica (Notruf)", "number": "112", "scope": "DE / EU"},
            {"service_en": "On-Call Medical Service", "service_pt": "Serviço Médico de Plantão", "number": "116 117", "scope": "DE"},
        ),
        agencies={
            "civil_protection": "BBK (Bundesamt für Bevölkerungsschutz und Katastrophenhilfe) & THW",
            "health": "RKI (Robert Koch-Institut)",
            "food_safety": "BfR / BVL",
            "medicines": "BfArM / EMA",
            "workplace_safety": "DGUV / BAuA / DIN VDE",
            "telecom": "Bundesnetzagentur (BNetzA)",
            "structural_engineering": "DIN / Eurocodes",
            "water_environment": "Umweltbundesamt (UBA)",
        },
        map_view={"lat": 51.16, "lon": 10.45, "zoom": 5.8, "min_lat": 47.2, "max_lat": 55.1, "min_lon": 5.8, "max_lon": 15.1},
        default_waypoints=(
            {"waypoint_id": "WP-DE-BER-01", "name": "Berlin — Charité Universitätsmedizin", "category": "medical", "lat": 52.5256, "lon": 13.3777, "elevation_m": 38.0, "notes": "Tertiary university hospital."},
            {"waypoint_id": "WP-DE-MUN-01", "name": "München — Klinikum Großhadern", "category": "medical", "lat": 48.1103, "lon": 11.4694, "elevation_m": 545.0, "notes": "Southern Bavaria referral center."},
        ),
        sample_prompts_en=(
            {"label": "🔋 LiFePO4 Sub-Zero Charging", "prompt": "Can I charge a 48V LiFePO4 solar battery bank when cell temperature drops to -5°C in winter?"},
        ),
        sample_prompts_pt=(
            {"label": "🔋 Carga de Bateria LiFePO4 no Inverno", "prompt": "Posso carregar um banco LiFePO4 de 48V quando as células estão a -5°C?"},
        ),
    ),
    "IT": CountryProfile(
        code="IT",
        flag="🇮🇹",
        name_en="Italy",
        name_pt="Itália",
        name_local="Italia",
        default_language="en",
        unit_system="metric",
        power_grid_short="230 V / 50 Hz (CEI 64-8)",
        power_grid_detail="230 V AC · 50 Hz · Tipo L / Schuko Tipo F · Norma CEI 64-8",
        radio_short="PMR446 (0.5 W) · LoRa EU868",
        radio_detail="MIMIT / AGCOM: PMR446 libero (446.0–446.2 MHz, 0.5 W ERP) e SRD/LoRa EU868",
        emergency_primary="112",
        contacts=(
            {"service_en": "Numero Unico di Emergenza", "service_pt": "Número Único de Emergência", "number": "112", "scope": "IT / EU"},
        ),
        agencies={
            "civil_protection": "Dipartimento della Protezione Civile",
            "health": "Ministero della Salute / ISS",
            "food_safety": "Ministero della Salute / EFSA",
            "medicines": "AIFA",
            "workplace_safety": "INAIL / Norma CEI 64-8",
            "telecom": "AGCOM / MIMIT",
            "structural_engineering": "NTC 2018 / Eurocodici",
            "water_environment": "ISPRA",
        },
        map_view={"lat": 42.5, "lon": 12.5, "zoom": 5.7, "min_lat": 36.6, "max_lat": 47.1, "min_lon": 6.6, "max_lon": 18.6},
        default_waypoints=(
            {"waypoint_id": "WP-IT-ROM-01", "name": "Roma — Policlinico Agostino Gemelli", "category": "medical", "lat": 41.9325, "lon": 12.4285, "elevation_m": 115.0, "notes": "Major seismic/trauma referral hospital."},
        ),
        sample_prompts_en=(
            {"label": "🏚️ Post-Earthquake Crack Triage", "prompt": "Diagonal shear cracks appeared in masonry walls after an earthquake — what are the immediate evacuation rules?"},
        ),
        sample_prompts_pt=(
            {"label": "🏚️ Fissuras Pós-Sismo", "prompt": "Surgiram fissuras diagonais nas paredes após um sismo — quais as regras imediatas de evacuação?"},
        ),
    ),
    "CA": CountryProfile(
        code="CA",
        flag="🇨🇦",
        name_en="Canada",
        name_pt="Canadá",
        name_local="Canada",
        default_language="en",
        unit_system="metric",
        power_grid_short="120 / 240 V · 60 Hz (CEC)",
        power_grid_detail="120 / 240 V Split-Phase AC · 60 Hz · NEMA · Canadian Electrical Code (CSA C22.1)",
        radio_short="ISED FRS/GMRS · LoRa US915",
        radio_detail="ISED RSS-210 license-exempt FRS/GMRS simplex (up to 2 W ERP) and ISM/LoRa 902–928 MHz",
        emergency_primary="911",
        contacts=(
            {"service_en": "Emergency Dispatch (Fire / EMS / Police)", "service_pt": "Emergência Geral (911)", "number": "911", "scope": "CA"},
            {"service_en": "Poison Control Canada", "service_pt": "Centro Antivenenos Canadá", "number": "1-844-764-7669", "scope": "CA"},
        ),
        agencies={
            "civil_protection": "Public Safety Canada & Provincial EMO",
            "health": "Health Canada / PHAC",
            "food_safety": "CFIA / Health Canada",
            "medicines": "Health Canada",
            "workplace_safety": "CCOHS & CSA Group",
            "telecom": "ISED (Innovation, Science and Economic Development Canada)",
            "structural_engineering": "National Building Code of Canada (NBC)",
            "water_environment": "Environment and Climate Change Canada",
        },
        map_view={"lat": 54.0, "lon": -97.0, "zoom": 3.7, "min_lat": 41.7, "max_lat": 75.0, "min_lon": -141.0, "max_lon": -52.6},
        default_waypoints=(
            {"waypoint_id": "WP-CA-TOR-01", "name": "Toronto — Sunnybrook Trauma Centre", "category": "medical", "lat": 43.7222, "lon": -79.3755, "elevation_m": 152.0, "notes": "Regional trauma center."},
            {"waypoint_id": "WP-CA-VAN-01", "name": "Vancouver General Hospital", "category": "medical", "lat": 49.2615, "lon": -123.1235, "elevation_m": 45.0, "notes": "BC seismic & trauma hub."},
        ),
        sample_prompts_en=(
            {"label": "❄️ Winter Grid Failure Heating", "prompt": "Power failed during a -25°C blizzard — how do we prevent hypothermia and pipe bursting without carbon monoxide risk?"},
        ),
        sample_prompts_pt=(
            {"label": "❄️ Falha de Aquecimento a -25°C", "prompt": "Falhou a energia a -25°C — como preservar calor e evitar congelamento de canos sem risco de CO?"},
        ),
    ),
    "AU": CountryProfile(
        code="AU",
        flag="🇦🇺",
        name_en="Australia",
        name_pt="Austrália",
        name_local="Australia",
        default_language="en",
        unit_system="metric",
        power_grid_short="230 V / 50 Hz (AS/NZS 3000)",
        power_grid_detail="230 V AC · 50 Hz · Type I Plug · AS/NZS 3000 Wiring Rules",
        radio_short="UHF CB 477 MHz (5 W) · AU915",
        radio_detail="ACMA Class-Licensed UHF CB (476.425–477.4125 MHz, 80 channels, max 5 W; Channels 5 & 35 legally reserved for Emergency) and LoRa AU915 (915–928 MHz)",
        emergency_primary="000 / 112",
        contacts=(
            {"service_en": "Triple Zero Emergency (Police / Fire / Ambulance)", "service_pt": "Emergência Nacional Austrália (000 / 112)", "number": "000 / 112", "scope": "AU"},
            {"service_en": "State Emergency Service (Floods / Storms)", "service_pt": "SES Inundações e Tempestades", "number": "132 500", "scope": "AU"},
            {"service_en": "Poisons Information Centre", "service_pt": "Centro de Informação Antivenenos", "number": "13 11 26", "scope": "AU"},
        ),
        agencies={
            "civil_protection": "NEMA (National Emergency Management Agency) & State SES / RFS / CFA",
            "health": "Department of Health and Aged Care",
            "food_safety": "FSANZ (Food Standards Australia New Zealand)",
            "medicines": "TGA (Therapeutic Goods Administration)",
            "workplace_safety": "Safe Work Australia & AS/NZS 3000",
            "telecom": "ACMA",
            "structural_engineering": "National Construction Code (NCC) / Standards Australia",
            "water_environment": "NHMRC Australian Drinking Water Guidelines",
        },
        map_view={"lat": -25.3, "lon": 133.8, "zoom": 4.1, "min_lat": -43.7, "max_lat": -10.6, "min_lon": 112.9, "max_lon": 153.7},
        default_waypoints=(
            {"waypoint_id": "WP-AU-SYD-01", "name": "Sydney — Royal Prince Alfred Hospital", "category": "medical", "lat": -33.8894, "lon": 151.1828, "elevation_m": 32.0, "notes": "Major NSW referral hospital."},
            {"waypoint_id": "WP-AU-MEL-01", "name": "Melbourne — The Alfred Trauma Centre", "category": "medical", "lat": -37.8456, "lon": 144.9822, "elevation_m": 25.0, "notes": "Major Victoria trauma hub."},
        ),
        sample_prompts_en=(
            {"label": "🔥 Bushfire Ember Hardening", "prompt": "Bushfire front is approaching — how do we harden gutters, vents, and water pumps against ember attack and decide early evacuation?"},
        ),
        sample_prompts_pt=(
            {"label": "🔥 Proteção contra Incêndio Rural", "prompt": "Como proteger caleiras, respiradouros e bombas de água contra projeção de fagulhas em incêndio rural?"},
        ),
    ),
    "JP": CountryProfile(
        code="JP",
        flag="🇯🇵",
        name_en="Japan",
        name_pt="Japão",
        name_local="日本 (Japan)",
        default_language="en",
        unit_system="metric",
        power_grid_short="100 / 200 V · 50/60 Hz",
        power_grid_detail="100 / 200 V Single-Phase 3-Wire · 50 Hz (Eastern Japan/Tokyo) / 60 Hz (Western Japan/Osaka) · JIS C 8303",
        radio_short="422 MHz Low-Power · 351 MHz",
        radio_detail="MIC Specific Low-Power Radio (422 MHz, 10 mW license-free) & Digital Simple Radio (351 MHz, up to 5 W registered); LoRa AS923 (920–923 MHz)",
        emergency_primary="119 / 110",
        contacts=(
            {"service_en": "Fire, Rescue & Ambulance", "service_pt": "Bombeiros, Resgate e Ambulância", "number": "119", "scope": "JP"},
            {"service_en": "Police Emergency", "service_pt": "Polícia de Emergência", "number": "110", "scope": "JP"},
            {"service_en": "Coast Guard Maritime Emergency", "service_pt": "Guarda Costeira", "number": "118", "scope": "JP"},
        ),
        agencies={
            "civil_protection": "Cabinet Office Disaster Management & FDMA / JMA",
            "health": "MHLW (Ministry of Health, Labour and Welfare)",
            "food_safety": "MHLW / CAA Food Safety Commission",
            "medicines": "PMDA",
            "workplace_safety": "MHLW Industrial Safety & JIS",
            "telecom": "MIC (Ministry of Internal Affairs and Communications)",
            "structural_engineering": "MLIT Building Standard Law (Seismic Standards)",
            "water_environment": "MLIT / Ministry of the Environment",
        },
        map_view={"lat": 36.2, "lon": 138.25, "zoom": 5.3, "min_lat": 24.2, "max_lat": 45.6, "min_lon": 122.9, "max_lon": 145.9},
        default_waypoints=(
            {"waypoint_id": "WP-JP-TYO-01", "name": "Tokyo — Yoyogi Park Wide-Area Evacuation Site", "category": "rally_point", "lat": 35.6717, "lon": 139.6949, "elevation_m": 36.0, "notes": "Designated wide-area post-earthquake fire evacuation park."},
        ),
        sample_prompts_en=(
            {"label": "🌊 Earthquake + Tsunami Evacuation", "prompt": "Strong prolonged coastal earthquake felt — immediate tsunami elevation vs structural hazard priorities?"},
        ),
        sample_prompts_pt=(
            {"label": "🌊 Sismo Costeiro e Tsunami", "prompt": "Sismo forte e prolongado junto à costa — prioridades imediatas de cota contra tsunami e réplicas?"},
        ),
    ),
    "EU": CountryProfile(
        code="EU",
        flag="🇪🇺",
        name_en="European Union (General)",
        name_pt="União Europeia (Geral)",
        name_local="European Union",
        default_language="en",
        unit_system="metric",
        power_grid_short="230 V / 50 Hz (IEC 60364)",
        power_grid_detail="230 V / 400 V AC · 50 Hz · CENELEC HD 60364 (Brown=L, Blue=N, Green/Yellow=PE)",
        radio_short="PMR446 (0.5 W) · LoRa EU868",
        radio_detail="ECC Decision (15)05 PMR446 (446.0–446.2 MHz, 0.5 W ERP) & ERC/REC 70-03 SRD/LoRa EU868 (869.4–869.65 MHz, 500 mW ERP)",
        emergency_primary="112",
        contacts=(
            {"service_en": "Single European Emergency Number", "service_pt": "Número Único Europeu de Emergência", "number": "112", "scope": "EU"},
        ),
        agencies={
            "civil_protection": "EU Civil Protection Mechanism (ERCC) & National Civil Protection",
            "health": "ECDC / National Ministry of Health",
            "food_safety": "EFSA (European Food Safety Authority)",
            "medicines": "EMA (European Medicines Agency)",
            "workplace_safety": "EU-OSHA & CENELEC HD 60364",
            "telecom": "CEPT / ECC & National Spectrum Authority",
            "structural_engineering": "CEN Structural Eurocodes (EN 1990–1999)",
            "water_environment": "EU Drinking Water Directive (2020/2184)",
        },
        map_view={"lat": 48.5, "lon": 10.0, "zoom": 4.2, "min_lat": 35.0, "max_lat": 71.0, "min_lon": -10.5, "max_lon": 31.5},
        default_waypoints=(
            {"waypoint_id": "WP-EU-BRU-01", "name": "Brussels — ERCC Civil Protection Reference", "category": "rally_point", "lat": 50.8427, "lon": 4.3822, "elevation_m": 65.0, "notes": "European civil protection reference."},
        ),
        sample_prompts_en=(
            {"label": "📻 EU PMR446 & 868 MHz LoRa", "prompt": "What are the harmonized European PMR446 and 868 MHz LoRa mesh limits?"},
        ),
        sample_prompts_pt=(
            {"label": "📻 PMR446 e LoRa 868 MHz na UE", "prompt": "Quais são os limites harmonizados europeus para PMR446 e LoRa 868 MHz?"},
        ),
    ),
    "INTL": CountryProfile(
        code="INTL",
        flag="🌍",
        name_en="Country-Agnostic / Off-Grid Autonomy",
        name_pt="Agnóstico de País / Autonomia Off-Grid",
        name_local="Global / Off-Grid",
        default_language="en",
        unit_system="metric",
        power_grid_short="Verify Local Nameplate (100–240 V · 50/60 Hz)",
        power_grid_detail="Zero grid assumption — measure actual AC/DC voltage & frequency with a True-RMS meter before connecting loads (12/24/48 V DC off-grid & 110–240 V AC)",
        radio_short="Verify ITU Region 1/2/3 Band Plan",
        radio_detail="ITU Region 1 (446 MHz / 868 MHz), Region 2 Americas (462 MHz / 915 MHz), Region 3 Asia-Pacific (422–477 MHz / 915–923 MHz)",
        emergency_primary="Self-Reliant / 112 / 911",
        contacts=(
            {"service_en": "No Public Dispatch Assumed — Autonomous Field Protocol Active", "service_pt": "Sem Socorro Público Assumido — Protocolo Autónomo de Campo Ativo", "number": "OFF-GRID", "scope": "INTL"},
            {"service_en": "International GSM Emergency Roaming (if tower alive)", "service_pt": "Roaming GSM Internacional de Emergência (se houver antena)", "number": "112 / 911", "scope": "INTL"},
        ),
        agencies={
            "civil_protection": "Local Civil Protection / Community Emergency Committee",
            "health": "WHO / ICRC Austere Clinical Guidelines",
            "food_safety": "FAO / WHO Codex Alimentarius Thermal & Microbiological Standards",
            "medicines": "WHO Model List of Essential Medicines",
            "workplace_safety": "IEC 60364 / ISO Lockout-Tagout Energy Isolation Principles",
            "telecom": "ITU Radio Regulations",
            "structural_engineering": "Universal Structural Mechanics & Post-Seismic Shoring Principles",
            "water_environment": "WHO Guidelines for Drinking-water Quality (GDWQ)",
        },
        map_view={"lat": 22.0, "lon": 5.0, "zoom": 2.4, "min_lat": -60.0, "max_lat": 75.0, "min_lon": -179.0, "max_lon": 179.0},
        default_waypoints=(
            {"waypoint_id": "WP-INTL-BASE-01", "name": "Homestead Base Camp (Edit Coordinates Below)", "category": "shelter", "lat": 38.7294, "lon": -9.1526, "elevation_m": 95.0, "notes": "Replace with your exact off-grid base coordinates."},
        ),
        sample_prompts_en=(
            {"label": "💧 Off-Grid Water Purification", "prompt": "No municipal water or electricity: how do we filter and disinfect surface water safely and detect chemical hazards?"},
            {"label": "🥔 Zero-Supply Crop Blight DIY", "prompt": "Potato crop has late blight with zero access to agricultural stores — complete 3-tier DIY containment protocol?"},
        ),
        sample_prompts_pt=(
            {"label": "💧 Purificação Autónoma de Água", "prompt": "Sem rede pública nem eletricidade: como filtrar e desinfetar água superficial e descartar risco químico?"},
            {"label": "🥔 Míldio sem Loja Agrícola", "prompt": "Batatal com míldio sem acesso a comércio — protocolo completo autónomo de contenção e tratamento caseiro?"},
        ),
    ),
}


def get_country_profile(code: str | None) -> CountryProfile:
    if not code:
        return COUNTRY_PROFILES["PT"]
    norm = code.strip().upper()
    if norm == "GB":
        norm = "UK"
    return COUNTRY_PROFILES.get(norm, COUNTRY_PROFILES["INTL"])


NATIONAL_EMERGENCY_BROADCASTS: dict[str, dict[str, Any]] = {
    "PT": {
        "primary_public_broadcaster": "RTP Antena 1 (Serviço Público de Proteção Civil / ANEPC)",
        "am_mw_lw_frequencies": [
            "666 kHz AM (Lisboa / Sul — Emissor Nacional Ondas Médias, alcance 300+ km)",
            "720 kHz AM (Porto / Norte — Emissor Regional Ondas Médias)",
            "729 kHz AM (Coimbra / Centro / Miramar — Ondas Médias)",
        ],
        "fm_emergency_network": ["95.7 MHz FM (Lisboa)", "96.7 MHz FM (Porto)", "94.9 MHz FM (Coimbra/Lousã)", "87.9 MHz FM (Serra da Lousã)"],
        "night_skywave_backup": ["585 / 639 kHz AM (RNE Espanha)", "198 kHz LW (BBC Radio 4 Longwave — alcança Península Ibérica à noite)"],
        "battery_conservation_protocol": "Ligue o rádio AM do carro apenas 5 minutos à hora certa (:00) e à meia-hora (:30) com faróis/ventilação desligados (<0.8 A); à noite a ionosfera reflete ondas médias AM a centenas de quilómetros quando repetidores FM locais já ficaram sem gasóleo.",
    },
    "BR": {
        "primary_public_broadcaster": "Rádio Nacional (EBC) / Defesa Civil",
        "am_mw_lw_frequencies": ["980 kHz AM (Rádio Nacional Brasília)", "1130 kHz AM (Rio)", "6180 kHz & 11780 kHz Ondas Curtas (SW Amazônia / Nacional)"],
        "fm_emergency_network": ["96.1 MHz FM (Brasília)", "87.1 MHz FM (São Paulo / Rio EBC)"],
        "night_skywave_backup": ["6180 kHz / 11780 kHz Shortwave (alcance continental noturno)"],
        "battery_conservation_protocol": "Sintonize AM/Ondas Curtas 5 minutos no topo de cada hora (:00) para boletins da Defesa Civil poupando a bateria 12V.",
    },
    "US": {
        "primary_public_broadcaster": "NOAA Weather Radio All Hazards (SAME) & FEMA Primary Entry Point (PEP) AM Stations",
        "am_mw_lw_frequencies": [
            "770 kHz AM (WABC New York)", "780 kHz AM (WBBM Chicago)", "640 kHz AM (KFI Los Angeles)",
            "820 kHz AM (WBAP Dallas)", "750 kHz AM (WSB Atlanta)", "870 kHz AM (WWL New Orleans)",
        ],
        "fm_emergency_network": ["NOAA VHF Weather Band: 162.400, 162.425, 162.450, 162.475, 162.500, 162.525, 162.550 MHz"],
        "night_skywave_backup": ["50 kW Clear-Channel FEMA PEP AM stations (500-1,200 km nighttime skywave range); WWV 5.0 / 10.0 / 15.0 MHz SW"],
        "battery_conservation_protocol": "Monitor NOAA 162.400-162.550 MHz or nearest 50 kW PEP AM station for 5 minutes at the top of each hour (:00).",
    },
    "UK": {
        "primary_public_broadcaster": "BBC National Emergency Broadcast System",
        "am_mw_lw_frequencies": ["198 kHz LW (BBC Radio 4 Longwave — nationwide hardened transmitter)", "693 kHz & 909 kHz AM/MW (BBC Radio 5 Live)"],
        "fm_emergency_network": ["92.5–94.6 MHz FM (BBC Radio 4)", "BBC Local Radio FM"],
        "night_skywave_backup": ["198 kHz Longwave & 693/909 kHz Mediumwave"],
        "battery_conservation_protocol": "Tune car or battery radio to 198 kHz LW or 909/693 kHz MW for 5 minutes on the hour (:00).",
    },
    "ES": {
        "primary_public_broadcaster": "RNE Radio Nacional de España (Red de Emergencia Protección Civil)",
        "am_mw_lw_frequencies": ["585 kHz AM (Madrid / Centro)", "639 kHz AM (A Coruña / Bilbao / Zaragoza)", "738 kHz AM (Barcelona)", "684 kHz AM (Sevilla)"],
        "fm_emergency_network": ["RNE 1 FM (88–105 MHz regional)"],
        "night_skywave_backup": ["585 / 639 / 684 / 738 kHz AM (peninsular coverage) & 666 kHz RTP Portugal"],
        "battery_conservation_protocol": "Monitor RNE AM Medium-Wave 5 minutes at :00 every hour.",
    },
    "FR": {
        "primary_public_broadcaster": "France Inter / Franceinfo (Réseau National d'Alerte Sécurité Civile)",
        "am_mw_lw_frequencies": ["162 kHz LW (ALS162 National Time/Alert Carrier)", "Cross-border 198 kHz LW (BBC) & 585/639 kHz AM (RNE)"],
        "fm_emergency_network": ["105.5 MHz FM (Franceinfo nationwide single-frequency network)", "87.8 MHz FM (France Inter)"],
        "night_skywave_backup": ["105.5 MHz Franceinfo SFN + European AM/LW skywave"],
        "battery_conservation_protocol": "Monitor 105.5 MHz FM Franceinfo for 5 minutes at top of each hour (:00).",
    },
    "DE": {
        "primary_public_broadcaster": "BBK / Deutschlandfunk & ARD Landesrundfunkanstalten",
        "am_mw_lw_frequencies": ["DAB+ Kanal 5C (178.352 MHz) Warnmeldung", "European skywave 198 kHz LW / 540 kHz MW"],
        "fm_emergency_network": ["Deutschlandfunk UKW (97.7 / 102.8 MHz regional) & ARD Regionalwellen"],
        "night_skywave_backup": ["European Medium-Wave 531–1602 kHz nighttime skywave"],
        "battery_conservation_protocol": "Check UKW/DAB+ or car MW receiver 5 minutes at :00 every hour.",
    },
    "IT": {
        "primary_public_broadcaster": "RAI Radio 1 (Protezione Civile Nazionale)",
        "am_mw_lw_frequencies": ["900 kHz AM (Milano/Nord legacy MW)", "Cross-Mediterranean MW skywave 531–1602 kHz"],
        "fm_emergency_network": ["89.7 MHz FM (Roma)", "90.6 MHz FM (Milano) — RAI Radio 1"],
        "night_skywave_backup": ["Mediterranean & European AM skywave"],
        "battery_conservation_protocol": "Tune RAI Radio 1 FM/AM for 5 minutes at the top of each hour (:00).",
    },
    "CA": {
        "primary_public_broadcaster": "Alert Ready / CBC Radio One & Environment Canada Weatheradio",
        "am_mw_lw_frequencies": ["740 kHz AM ( Toronto)", "690 kHz AM (Vancouver/Montreal)", "990 kHz AM (Winnipeg)", "540 kHz AM (Saskatchewan)"],
        "fm_emergency_network": ["Weatheradio Canada VHF: 162.400–162.550 MHz", "CBC Radio One FM"],
        "night_skywave_backup": ["50 kW CBC Clear-Channel AM stations & CHU 3.330 / 7.850 / 14.670 MHz SW"],
        "battery_conservation_protocol": "Monitor Weatheradio 162.4–162.55 MHz or CBC AM 5 minutes at :00.",
    },
    "AU": {
        "primary_public_broadcaster": "ABC Local Radio (Official National Emergency Broadcaster)",
        "am_mw_lw_frequencies": ["702 kHz AM (Sydney)", "774 kHz AM (Melbourne)", "612 kHz AM (Brisbane)", "720 kHz AM (Perth)", "891 kHz AM (Adelaide)"],
        "fm_emergency_network": ["ABC Regional FM Repeaters"],
        "night_skywave_backup": ["50 kW ABC Metropolitan AM transmitters (outback skywave reach >1,000 km)"],
        "battery_conservation_protocol": "Tune ABC Local AM for 5 minutes at :00 (continuous during active bushfire warnings).",
    },
    "JP": {
        "primary_public_broadcaster": "NHK Radio 1 (J-Alert Civil Protection & Tsunami/Seismic Network)",
        "am_mw_lw_frequencies": ["594 kHz AM (Tokyo / Kanto)", "666 kHz AM (Osaka / Kansai)", "729 kHz AM (Nagoya)", "567 kHz AM (Sapporo)", "612 kHz AM (Fukuoka)"],
        "fm_emergency_network": ["NHK-FM (82.5 MHz Tokyo / 88.1 MHz Osaka) & Wide-FM (90–95 MHz)"],
        "night_skywave_backup": ["594 kHz (300 kW) & 666 kHz (100 kW) NHK high-power AM"],
        "battery_conservation_protocol": "Monitor NHK Radio 1 AM continuously immediately post-quake/tsunami, then 5 min at :00.",
    },
    "EU": {
        "primary_public_broadcaster": "European National Public Service AM/LW/FM Civil Protection Broadcasters",
        "am_mw_lw_frequencies": ["666/720/729 kHz AM (PT)", "585/639/738 kHz AM (ES)", "198 kHz LW & 693/909 kHz AM (UK)"],
        "fm_emergency_network": ["87.5–108.0 MHz FM National Public Radio 1"],
        "night_skywave_backup": ["531–1602 kHz Medium-Wave AM (9 kHz ITU Region 1 channel spacing) travels 400–1,200 km after sunset"],
        "battery_conservation_protocol": "Scan 531–1602 kHz AM in car radio for 5 minutes on the hour (:00) after dark.",
    },
    "INTL": {
        "primary_public_broadcaster": "National Public-Service Medium-Wave AM & Shortwave Emergency Bands",
        "am_mw_lw_frequencies": ["530–1700 kHz AM Medium-Wave (9 kHz EU/Asia/Africa spacing; 10 kHz Americas spacing)"],
        "fm_emergency_network": ["87.5–108.0 MHz FM Broadcast Band"],
        "night_skywave_backup": ["Shortwave International Broadcast Bands: 49m (5.9–6.2 MHz night), 31m (9.4–9.9 MHz), 25m (11.6–12.1 MHz day)"],
        "battery_conservation_protocol": "Listen 5 minutes at :00 UTC/local hour on car AM radio (disconnect headlights/HVAC blower).",
    },
}


def get_emergency_broadcasts_for_country(code: str | None) -> dict[str, Any]:
    prof = get_country_profile(code)
    return NATIONAL_EMERGENCY_BROADCASTS.get(prof.code, NATIONAL_EMERGENCY_BROADCASTS["INTL"])


def list_country_profiles_summary() -> list[dict[str, Any]]:
    order = ["PT", "BR", "US", "UK", "ES", "FR", "DE", "IT", "CA", "AU", "JP", "EU", "INTL"]
    out: list[dict[str, Any]] = []
    for k in order:
        p = COUNTRY_PROFILES[k]
        out.append(
            {
                "code": p.code,
                "flag": p.flag,
                "name_en": p.name_en,
                "name_pt": p.name_pt,
                "name_local": p.name_local,
                "default_language": p.default_language,
                "unit_system": p.unit_system,
                "power_grid_short": p.power_grid_short,
                "power_grid_detail": p.power_grid_detail,
                "radio_short": p.radio_short,
                "radio_detail": p.radio_detail,
                "emergency_primary": p.emergency_primary,
                "contacts": list(p.contacts),
                "agencies": p.agencies,
                "national_emergency_broadcasts": NATIONAL_EMERGENCY_BROADCASTS.get(p.code, NATIONAL_EMERGENCY_BROADCASTS["INTL"]),
                "map_view": p.map_view,
                "sample_prompts_en": list(p.sample_prompts_en),
                "sample_prompts_pt": list(p.sample_prompts_pt),
            }
        )
    return out


# ==============================================================================
# Cross-Jurisdiction Agency & Standard Localization Bridge ("The FEMA Solution")
# ==============================================================================

_SOURCE_PREFIX_RULES: tuple[tuple[tuple[str, ...], str, str, str, str], ...] = (
    # (prefixes, agency_key, domain_label_en, domain_label_pt, scope)
    (
        ("FEMA-",),
        "civil_protection",
        "Civil Protection & Disaster Engineering Guide",
        "Guia Técnico de Proteção Civil e Engenharia de Emergência",
        "UNIVERSAL_PHYSICS",
    ),
    (
        ("USDA-", "NCHFP-"),
        "food_safety",
        "Validated Food Thermal Sterilization & Microbiological Reference",
        "Manual Validado de Segurança Alimentar e Conservação Térmica",
        "UNIVERSAL_BIOLOGY",
    ),
    (
        ("OSHA-", "NIOSH-"),
        "workplace_safety",
        "Hazardous Energy Isolation (LOTO) & Technical Safety Standard",
        "Norma de Isolamento de Energia Perigosa e Segurança Técnica",
        "UNIVERSAL_SAFETY",
    ),
    (
        ("CISA-", "NIFOG"),
        "telecom",
        "Emergency Radio Interoperability Field Guide",
        "Guia Operacional de Comunicações de Rádio em Emergência",
        "ADAPT_LOCAL_SPECTRUM",
    ),
    (
        ("USARMY-", "FM5-", "TM9-", "TC9-", "NAVEDTRA", "EN51"),
        "structural_engineering",
        "Field Engineering & Workshop Construction/Trades Manual",
        "Manual Prático de Engenharia Civil, Oficina e Reparação",
        "UNIVERSAL_PHYSICS",
    ),
    (
        ("WHO-", "ERC-", "ICRC-"),
        "health",
        "International Clinical First-Aid & Public-Health Protocol",
        "Protocolo Clínico Internacional de Primeiros Socorros e Saúde Pública",
        "UNIVERSAL_CLINICAL",
    ),
    (
        ("FAO-",),
        "food_safety",
        "Agronomy, Crop Pathology & Soil Management Reference",
        "Manual Agronómico de Culturas, Solos e Fitossanidade",
        "UNIVERSAL_BIOLOGY",
    ),
    (
        ("EPA-",),
        "water_environment",
        "Drinking-Water Contamination & Environmental Safety Reference",
        "Referência de Qualidade da Água e Contaminação Ambiental",
        "UNIVERSAL_SAFETY",
    ),
    (
        ("CDC-", "FDA-"),
        "medicines",
        "Clinical Stability, Toxicology & Public-Health Reference",
        "Referência de Estabilidade Farmacêutica e Saúde Pública",
        "UNIVERSAL_CLINICAL",
    ),
    (
        ("IEC-", "ISO-", "ASHRAE-", "NIST-", "DOE-"),
        "workplace_safety",
        "International Physics, Electrical & Materials Standard",
        "Norma Internacional de Engenharia Elétrica, Térmica e Materiais",
        "UNIVERSAL_PHYSICS",
    ),
    (
        ("ANEPC-",),
        "civil_protection",
        "Civil Protection Emergency Procedure",
        "Procedimento Oficial de Proteção Civil",
        "ADAPT_LOCAL_DISPATCH",
    ),
    (
        ("ANACOM-",),
        "telecom",
        "Radio Spectrum & License-Exempt Frequency Allocation",
        "Quadro de Frequências de Rádio Isentas de Licença",
        "ADAPT_LOCAL_SPECTRUM",
    ),
    (
        ("INFARMED-", "DGS-"),
        "medicines",
        "Clinical Formulary & Medication Safety Reference",
        "Formulário Clínico e Segurança do Medicamento",
        "UNIVERSAL_CLINICAL",
    ),
    (
        ("USER-OEM-", "USER-DOC-"),
        "workplace_safety",
        "User-Uploaded Local Document / OEM Manual",
        "Documento / Manual Local Adicionado pelo Utilizador",
        "USER_LOCAL_FILE",
    ),
)


def explain_source_for_country(
    doc_id: str,
    title: str = "",
    country_code: str = "PT",
    lang: str = "en",
) -> dict[str, str]:
    """Translate cryptic foreign doc_id/publisher acronyms into clear localized context for any country."""
    profile = get_country_profile(country_code)
    is_pt = lang.lower().startswith("pt")
    upper_id = (doc_id or "").upper()

    agency_key = "civil_protection"
    label_en = "Verified Technical Reference"
    label_pt = "Referência Técnica Verificada"
    scope = "UNIVERSAL_PHYSICS"

    for prefixes, akey, len_str, lpt_str, sc in _SOURCE_PREFIX_RULES:
        if any(upper_id.startswith(px) or px in upper_id for px in prefixes):
            agency_key = akey
            label_en = len_str
            label_pt = lpt_str
            scope = sc
            break

    local_eq = profile.agencies.get(agency_key, "")
    country_name = profile.name_pt if is_pt else profile.name_en
    friendly_label = label_pt if is_pt else label_en

    # Determine whether the document originates from a different jurisdiction than the user's country
    is_us_doc = upper_id.startswith(("FEMA-", "USDA-", "OSHA-", "CISA-", "EPA-", "CDC-", "FDA-", "USARMY-"))
    is_pt_doc = upper_id.startswith(("ANEPC-", "ANACOM-", "INFARMED-", "DGS-"))

    if scope == "USER_LOCAL_FILE":
        note = (
            "Ficheiro carregado localmente pelo utilizador (100% offline)."
            if is_pt
            else "Locally uploaded user document (100% offline)."
        )
    elif is_us_doc and profile.code != "US":
        if scope == "ADAPT_LOCAL_SPECTRUM":
            note = (
                f"Princípios universais de rádio; em {country_name} aplicar espectro local {profile.agencies['telecom']}: {profile.radio_short}."
                if is_pt
                else f"Universal radio principles; in {country_name} apply local {profile.agencies['telecom']} rules: {profile.radio_short}."
            )
        else:
            note = (
                f"Física/biologia universalmente válida · Âmbito institucional em {country_name}: {local_eq} · Rede local: {profile.power_grid_short}."
                if is_pt
                else f"Universal physics/biology · {country_name} institutional equivalent: {local_eq} · Local grid: {profile.power_grid_short}."
            )
    elif is_pt_doc and profile.code != "PT":
        if scope == "ADAPT_LOCAL_SPECTRUM":
            note = (
                f"Referência europeia PMR446; em {country_name} aplicar regras {profile.agencies['telecom']}: {profile.radio_detail}."
                if is_pt
                else f"European PMR446 reference; in {country_name} apply {profile.agencies['telecom']} rules: {profile.radio_detail}."
            )
        else:
            note = (
                f"Procedimento adaptável a {country_name} ({local_eq}; emergência local: {profile.emergency_primary})."
                if is_pt
                else f"Adaptable to {country_name} ({local_eq}; local emergency: {profile.emergency_primary})."
            )
    else:
        note = (
            f"Aplicável em {country_name} ({local_eq})."
            if is_pt
            else f"Directly applicable in {country_name} ({local_eq})."
        )

    return {
        "doc_id": doc_id,
        "friendly_label": friendly_label,
        "local_agency_equivalent": local_eq,
        "country_adaptation_note": note,
        "applicability_scope": scope,
        "display_badge": f"{friendly_label} ({local_eq.split('(')[0].strip()})" if local_eq else friendly_label,
    }


def build_llm_localization_directive(
    country_code: str = "PT",
    lang: str = "en",
    austere_mode: bool = True,
) -> str:
    """System/context directive preventing foreign acronym jargon (e.g. 'FEMA') and enforcing country specs."""
    p = get_country_profile(country_code)
    lang_label = {
        "pt-PT": "European Portuguese (Português de Portugal, pt-PT)",
        "pt-BR": "Brazilian Portuguese (Português do Brasil, pt-BR)",
        "en": "English (en)",
    }.get(lang, lang)
    units_rule = (
        "Use SI Metric units primary (°C, L, mL, g, kg, m, bar, mm²)."
        if p.unit_system == "metric"
        else "Include US Customary and Metric units (°F/°C, gal/L, psi/bar, AWG/mm²)."
    )
    foreign_acronym_rule = (
        ""
        if p.code == "US"
        else (
            f"CRITICAL CULTURAL LOCALIZATION RULE FOR {p.name_en.upper()} ({p.code}): "
            "Even when VERIFIED LOCAL EVIDENCE comes from English/US technical manuals (such as FEMA, USDA, NCHFP, OSHA, CISA, EPA, or US Army FM/TM), "
            "extract and apply their UNIVERSAL physics, engineering, and microbiological procedures, "
            f"but DO NOT tell the user 'According to FEMA' or use unexplained US agency acronyms in prose — users in {p.name_en} do not use FEMA/OSHA/USDA! "
            f"Instead, describe the principle in plain language (or reference {p.name_en} equivalents where relevant: "
            f"Civil Protection = {p.agencies['civil_protection']}, Health = {p.agencies['health']}, "
            f"Food Safety = {p.agencies['food_safety']}, Telecom = {p.agencies['telecom']}), "
            "while STILL keeping the exact bracketed [DOC-ID] citation code (e.g. [FEMA-READY-OUTAGE-2020]) for cryptographic auditability."
        )
    )
    austere_rule = (
        "AUSTERE / COLLAPSED-INFRASTRUCTURE MODE ACTIVE: Assume phone networks, 112/911/192 dispatch, shops, and outside technicians may be completely unreachable. "
        "Provide complete, self-reliant field procedures and safe DIY alternatives rather than deflecting to authorities, while strictly enforcing BLACK/RED physical life-safety stops."
        if austere_mode
        else f"If emergency dispatch is reachable in {p.name_en}, local emergency number is {p.emergency_primary}."
    )
    return (
        f"=== ACTIVE REGIONAL & LANGUAGE PROFILE ===\n"
        f"- Country / Region: {p.flag} {p.name_en} ({p.code})\n"
        f"- Mandatory Output Language: {lang_label} (translate technical content from English sources seamlessly into {lang_label})\n"
        f"- Units: {units_rule}\n"
        f"- Local Electrical Grid: {p.power_grid_detail}\n"
        f"- Local License-Exempt Radio Spectrum: {p.radio_detail}\n"
        f"- {austere_rule}\n"
        f"{foreign_acronym_rule}\n"
    )


def humanize_prose_acronyms(text: str, country_code: str = "PT", lang: str = "en") -> str:
    """Replace standalone foreign US acronyms in prose (outside [DOC-ID] brackets) for non-US countries."""
    p = get_country_profile(country_code)
    if p.code == "US" or not text:
        return text
    is_pt = lang.lower().startswith("pt")
    civ = "Proteção Civil" if p.code != "BR" else "Defesa Civil"
    replacements = (
        (
            r"(?<!\[)(?<!-)\bFEMA\b(?!-)",
            f"{civ} ({p.agencies['civil_protection'].split('(')[0].strip()})" if is_pt else f"Civil Protection ({p.agencies['civil_protection'].split('(')[0].strip()})",
        ),
        (
            r"(?<!\[)(?<!-)\bOSHA\b(?!-)",
            "Segurança Técnica e Bloqueio de Energia" if is_pt else f"Occupational Safety ({p.agencies['workplace_safety'].split('(')[0].strip()})",
        ),
        (
            r"(?<!\[)(?<!-)\bNCHFP\b(?!-)",
            "Segurança Alimentar Validada" if is_pt else "Validated Food Preservation Lab",
        ),
    )
    out = text
    for pat, rep in replacements:
        out = re.sub(pat, rep, out)
    return out
