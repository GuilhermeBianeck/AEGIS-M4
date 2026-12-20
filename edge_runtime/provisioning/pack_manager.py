"""Unified Regional Street-Map, Regional Survival Experience & General Pack Provisioning Engine.

Powers:
1. Custom Skippable Onboarding (`#setup-wizard-modal`) where recommended regional & general
   packs are pre-selected by default ("o padrão deve sempre ser baixado por natureza").
2. Dedicated "Regional & Offline Packs Hub" (`#sec-packs`) + inline Map Downloader (`#sec-maps`),
   enabling users to download complete OpenStreetMap/Protomaps vector street, neighborhood,
   building-footprint & POI `.pmtiles` packs for Portugal, United States (National + Regional
   State Clusters + Major Metros), Brazil, Europe, Americas, Asia-Pacific, or any custom
   city / coordinate radius (`Zoom 0..15`).
3. General Tools, Apple Silicon 4-bit MLX Models (`AEGIS-E4B`, `AEGIS-12B`), 3D SRTM GIS Base,
   486k-article Practical Encyclopedia, and Domain Kiwix `.zim` Suites.

Law 7 Air-Gap Note:
Zero network calls ever occur automatically on server startup or map browsing. Outbound
HTTPS downloads execute ONLY when explicitly triggered by user action in Onboarding or the
Packs Hub (or via `./install_full_aegis.sh`).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import gzip
import json
import math
import os
import platform
import re
import shutil
import subprocess
import tarfile
import threading
import time
import urllib.request
import uuid
from pathlib import Path
from typing import Any

from edge_runtime.inference.hardware_profiler import detect_host_hardware, recommend_models_for_hardware
from edge_runtime.inference.model_registry import _resolve_local_dist_gguf, _resolve_local_hf_snapshot
from edge_runtime.localization.country_profiles import COUNTRY_PROFILES, get_country_profile

PMTILES_CLI_VERSION = "1.31.2"
PROTOMAPS_BUILDS_METADATA_URL = "https://build-metadata.protomaps.dev/builds.json"
PROTOMAPS_FALLBACK_KEY = "20261213.pmtiles"
PROTOMAPS_CDN_BASE = "https://build.protomaps.com"

GITHUB_RELEASE_BASE = "https://github.com/GuilhermeBianeck/AEGIS-M4/releases/download/v8.0.0"
HF_DATASET_RESOLVE = "https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library/resolve/main"

# Regional Survival Intelligence Dossiers (climate/crop zone, top hazards, radio emergency watch, water/grid notes)
REGIONAL_HAZARD_AND_AGRONOMY_NOTES: dict[str, dict[str, Any]] = {
    "PT": {
        "climate_zone_en": "Mediterranean Csa/Csb (Atlantic influence North/Coast, dry hot summers South/Interior)",
        "climate_zone_pt": "Mediterrânico Csa/Csb (influência Atlântica no Norte/Litoral, verão seco e quente no Sul/Interior)",
        "priority_hazards_en": [
            "Rural & interface wildfires (June–October) + smoke particulate exposure",
            "Seismic & tsunami risk (Lisbon / Algarve / Tagus & Atlantic faults — Eurocode 8)",
            "Flash floods in urban basins & winter river floods (Mondego, Tejo, Douro)",
            "Extended Iberian grid blackouts & summer interior drought",
        ],
        "priority_hazards_pt": [
            "Incêndios rurais e de interface urbano-florestal (junho–outubro) + fumo denso",
            "Risco sísmico e de tsunami (Lisboa / Algarve / Vale do Tejo — Eurocódigo 8)",
            "Cheias rápidas urbanas e cheias fluviais de inverno (Mondego, Tejo, Douro)",
            "Apagões prolongados na rede ibérica e seca severa estival no interior",
        ],
        "radio_watch_en": "PMR446 Ch 1 (446.00625 MHz general) & Ch 7/8 (mountain/community emergency watch, CTCSS 7/8); LoRa Meshtastic EU_868 (869.525 MHz, 500 mW).",
        "radio_watch_pt": "PMR446 Canal 1 (446.00625 MHz geral) e Canal 7/8 (escuta comunitária/montanha); LoRa Meshtastic EU_868 (869.525 MHz, 500 mW ERP, isento ANACOM).",
        "crop_staples_en": "Potato (seed Feb–Apr & Aug–Sep), cabbage/couve-galega (year-round), fava/peas (autumn), maize/beans/squash (spring), olive & citrus.",
        "crop_staples_pt": "Batata (fevereiro–abril e agosto–setembro), couve-galega (todo o ano), fava/ervilha (outono), milho/feijão/abóbora (primavera), olival e citrinos.",
        "bleach_standard_en": "Standard plain domestic lixívia in Portugal: verify label (typically 3.5%–5.0% active sodium hypochlorite; avoid scented/detergent blends).",
        "bleach_standard_pt": "Lixívia doméstica tradicional simples em Portugal: confirmar rótulo (tipicamente 3,5%–5,0% hipoclorito de sódio ativo; nunca usar perfumada/com detergente).",
    },
    "US": {
        "climate_zone_en": "Multi-zone (USDA Hardiness Zones 3–11: Humid Continental, Subtropical, Semi-Arid, Pacific Marine)",
        "climate_zone_pt": "Multizona (Zonas USDA 3–11: Continental Húmido, Subtropical, Semiárido, Marítimo do Pacífico)",
        "priority_hazards_en": [
            "Hurricanes & storm surge (Gulf & Atlantic coasts) + tornado outbreaks (Midwest/South)",
            "Winter ice storms / polar vortex grid failures (Northeast, Midwest, ERCOT Texas)",
            "Wildfires & smoke events (California, Pacific NW, Mountain West) + Cascadia/San Andreas seismic risk",
            "Extended municipal water boil-water advisories & supply-chain fuel disruptions",
        ],
        "priority_hazards_pt": [
            "Furacões e maré de tempestade (Golfo e Atlântico) + tornados (Midwest/Sul)",
            "Tempestades de gelo e falhas de rede elétrica no inverno (Nordeste, Midwest, Texas)",
            "Incêndios florestais no Oeste (Califórnia, Pacífico Noroeste, Rochosas) e risco sísmico",
            "Interrupções prolongadas de água potável e ruturas de abastecimento de combustível",
        ],
        "radio_watch_en": "FRS/GMRS Ch 1 (462.5625 MHz calling) & Ch 3/20 (wilderness/community emergency); MURS 151.820 MHz; NOAA Weather Radio 162.400–162.550 MHz; LoRa US915.",
        "radio_watch_pt": "FRS/GMRS Canal 1 (462.5625 MHz chamada) e Canal 3/20 (emergência comunitária); MURS 151.820 MHz; Rádio Meteorológico NOAA 162.400–162.550 MHz; LoRa US915.",
        "crop_staples_en": "Potato, sweet potato (South), dent/sweet corn, bush & pole beans, winter squash, kale/collards, winter wheat.",
        "crop_staples_pt": "Batata, batata-doce (Sul), milho, feijão, abóbora de inverno, couve/kale e trigo de inverno.",
        "bleach_standard_en": "US regular unscented household bleach is typically 6.0% or 7.5%–8.25% sodium hypochlorite (always verify % label; reject splash-less/scented).",
        "bleach_standard_pt": "Água sanitária/bleach comum nos EUA tem tipicamente 6,0% ou 7,5%–8,25% de hipoclorito de sódio (verificar rótulo; rejeitar 'splash-less' ou perfumada).",
    },
    "BR": {
        "climate_zone_en": "Tropical Aw/Am/Af & Subtropical Cfa/Cfb (South & Southeast highlands)",
        "climate_zone_pt": "Tropical Aw/Am/Af e Subtropical Húmido Cfa/Cfb (Sul e serras do Sudeste)",
        "priority_hazards_en": [
            "Severe flash floods, urban inundation & hillside landslides (Sudeste, Sul, Nordeste)",
            "Waterborne disease & cistern/well contamination post-flood (leptospirosis, acute diarrhea, dengue)",
            "Regional distribution blackouts during severe convective storms & heatwaves",
            "Seasonal drought & wildfire smoke in Cerrado, Pantanal, and interior basins",
        ],
        "priority_hazards_pt": [
            "Enchentes severas, alagamentos urbanos e deslizamentos de encosta (Sudeste, Sul, Nordeste)",
            "Contaminação hídrica pós-enchente (leptospirose, diarreia aguda, dengue) em poços e cisternas",
            "Quedas prolongadas de energia após temporais severos e ondas de calor",
            "Estiagem prolongada e fumaça de queimadas no Cerrado, Pantanal e interior",
        ],
        "radio_watch_en": "ANATEL FRS Ch 1 (462.5625 MHz) & community VHF/UHF; LoRa Meshtastic ANZ/AU915-LA915 (915–928 MHz per ANATEL Ato 14448).",
        "radio_watch_pt": "Rádio FRS ANATEL Canal 1 (462.5625 MHz) e escuta comunitária; LoRa Meshtastic 915 MHz (conforme Ato 14448 ANATEL).",
        "crop_staples_en": "Cassava/mandioca (drought-hardy calorie staple), beans (feijão), maize, sweet potato, potato, pumpkin, collards/couve.",
        "crop_staples_pt": "Mandioca/macaxeira (base calórica resiliente), feijão, milho, batata-doce, batata, abóbora e couve-manteiga.",
        "bleach_standard_en": "Brazilian 'água sanitária' (ANVISA standard) is strictly 2.0%–2.5% active chlorine — requires ~2x the volume of 5% EU bleach!",
        "bleach_standard_pt": "Água sanitária padrão no Brasil (ANVISA) possui 2,0% a 2,5% de cloro ativo — exige cerca do dobro do volume face a lixívias de 5%!",
    },
}


# Comprehensive Catalog of Regional Street-Map Packs, Regional Dossiers, and General Tools/AI/Encyclopedias
PACK_CATALOG: list[dict[str, Any]] = [
    # =========================================================================
    # SECTION A: REGIONAL EXPERIENCES & COMPLETE STREET/NEIGHBORHOOD MAPS
    # =========================================================================
    {
        "pack_id": "map-pt-complete",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Portugal & Europe",
        "flag": "🇵🇹",
        "countries": ["PT", "EU"],
        "default_for_countries": ["PT", "EU"],
        "recommended_default": True,
        "title_en": "Portugal Continental — Complete Streets, Neighborhoods & Buildings",
        "title_pt": "Portugal Continental — Mapa Completo de Ruas, Bairros e Edifícios",
        "description_en": "Every street, avenue, neighborhood (bairro), building footprint, hospital, pharmacy, water source, trail & railway across Continental Portugal (Zoom 0–14, overzoomed to 19).",
        "description_pt": "Todas as ruas, avenidas, bairros, edifícios, hospitais, farmácias, fontes de água, trilhos e ferrovias de Portugal Continental (Zoom 0–14, renderizado até Zoom 19).",
        "target_filename": "map_pt_complete.pmtiles",
        "bbox": [-9.58, 36.93, -6.17, 42.18],
        "max_zoom": 14,
        "est_size_mb": 344,
        "center": [38.7223, -9.1393, 14.2],
    },
    {
        "pack_id": "map-pt-islands",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Portugal & Europe",
        "flag": "🇵🇹",
        "countries": ["PT"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Portugal Islands — Madeira & Azores Complete Streets (Zoom 0–15)",
        "title_pt": "Portugal Insular — Açores e Madeira Ruas e Bairros (Zoom 0–15)",
        "description_en": "High-resolution street, neighborhood, harbour, hospital, and levada trail vectors for Madeira, Porto Santo, and all 9 Azores islands.",
        "description_pt": "Mapa vetorial detalhado de ruas, bairros, portos, hospitais e trilhos/levadas para a Madeira, Porto Santo e as 9 ilhas dos Açores.",
        "target_filename": "map_pt_islands.pmtiles",
        "bbox": [-31.35, 32.35, -16.20, 39.78],
        "max_zoom": 15,
        "est_size_mb": 78,
        "center": [32.6500, -16.9080, 14.0],
    },
    # --- UNITED STATES (National + Metro + Full Regional Clusters) ---
    {
        "pack_id": "map-us-national-overview",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "United States",
        "flag": "🇺🇸",
        "countries": ["US", "INTL"],
        "default_for_countries": ["US", "INTL"],
        "recommended_default": True,
        "title_en": "United States — Complete National Highways, Cities & Counties Base",
        "title_pt": "Estados Unidos — Base Nacional Completa (Estradas, Cidades e Condados)",
        "description_en": "Coast-to-coast US road network (Interstates, US Routes, State Highways), rivers, lakes, county borders, and every city & town across the contiguous USA.",
        "description_pt": "Rede rodoviária nacional completa dos EUA (Interstates, rotas federais e estaduais), rios, condados e todas as cidades dos 48 estados contíguos.",
        "target_filename": "map_us_national_overview.pmtiles",
        "bbox": [-125.0, 24.4, -66.8, 49.5],
        "max_zoom": 8,
        "est_size_mb": 34,
        "center": [39.8283, -98.5795, 4.6],
    },
    {
        "pack_id": "map-us-nyc-metro",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "United States",
        "flag": "🇺🇸",
        "countries": ["US"],
        "default_for_countries": ["US"],
        "recommended_default": True,
        "title_en": "USA — New York City & Tri-State Metro Ultra-Detail (Zoom 0–15)",
        "title_pt": "EUA — Nova Iorque (5 Boroughs & Metro) Ruas, Bairros e Edifícios (Zoom 0–15)",
        "description_en": "Ultra-detailed street, neighborhood (Manhattan, Brooklyn, Queens, Bronx, Staten Island, Jersey City, Newark), subway, hospital, and 3D building map.",
        "description_pt": "Mapa ultra-detalhado de ruas, bairros (Manhattan, Brooklyn, Queens, Bronx, Staten Island, Newark), hospitais e edifícios.",
        "target_filename": "map_us_nyc_metro.pmtiles",
        "bbox": [-74.30, 40.50, -73.70, 40.95],
        "max_zoom": 15,
        "est_size_mb": 26,
        "center": [40.7306, -73.9866, 14.3],
    },
    {
        "pack_id": "map-us-northeast",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "United States",
        "flag": "🇺🇸",
        "countries": ["US"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "USA Northeast & Mid-Atlantic — NY, NJ, PA, New England, DC, MD, VA (Full Streets)",
        "title_pt": "EUA Nordeste e Mid-Atlantic — NY, Bos, Filadélfia, Washington DC, VA (Ruas Completas)",
        "description_en": "Complete street, neighborhood, and building coverage from Virginia & Washington DC through Philadelphia, New York, Boston, and Maine (Zoom 0–14).",
        "description_pt": "Cobertura completa de ruas, bairros e edifícios desde Washington DC e Virgínia até Filadélfia, Nova Iorque, Boston e Nova Inglaterra (Zoom 0–14).",
        "target_filename": "map_us_northeast.pmtiles",
        "bbox": [-80.6, 37.8, -69.8, 45.2],
        "max_zoom": 14,
        "est_size_mb": 590,
        "center": [40.7128, -74.0060, 12.5],
    },
    {
        "pack_id": "map-us-california-west",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "United States",
        "flag": "🇺🇸",
        "countries": ["US"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "USA California & Southwest — LA, SF Bay, San Diego, Las Vegas, Phoenix (Full Streets)",
        "title_pt": "EUA Califórnia e Sudoeste — Los Angeles, São Francisco, San Diego, Vegas, Phoenix",
        "description_en": "Every street, neighborhood, canyon road, hospital, water reservoir, and building across California, Nevada, and Western/Central Arizona (Zoom 0–14).",
        "description_pt": "Todas as ruas, bairros, hospitais, reservatórios e edifícios da Califórnia, Nevada e Arizona (Zoom 0–14).",
        "target_filename": "map_us_california_west.pmtiles",
        "bbox": [-124.5, 32.5, -111.5, 42.0],
        "max_zoom": 14,
        "est_size_mb": 520,
        "center": [34.0522, -118.2437, 13.0],
    },
    {
        "pack_id": "map-us-southeast-florida",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "United States",
        "flag": "🇺🇸",
        "countries": ["US"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "USA Southeast & Florida — Miami, Orlando, Tampa, Atlanta, Carolinas (Full Streets)",
        "title_pt": "EUA Sudeste e Flórida — Miami, Orlando, Tampa, Atlanta e Carolinas (Ruas Completas)",
        "description_en": "Complete hurricane-evacuation street networks, neighborhoods, shelters, hospitals, and buildings for FL, GA, SC, and NC (Zoom 0–14).",
        "description_pt": "Rede completa de ruas, bairros, rotas de evacuação, hospitais e edifícios para Flórida, Geórgia e Carolinas (Zoom 0–14).",
        "target_filename": "map_us_southeast_florida.pmtiles",
        "bbox": [-85.6, 24.4, -75.4, 36.6],
        "max_zoom": 14,
        "est_size_mb": 540,
        "center": [25.7617, -80.1918, 13.0],
    },
    {
        "pack_id": "map-us-texas-south",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "United States",
        "flag": "🇺🇸",
        "countries": ["US"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "USA Texas & Gulf South — Houston, Dallas, Austin, San Antonio, New Orleans",
        "title_pt": "EUA Texas e Costa do Golfo — Houston, Dallas, Austin, San Antonio, Nova Orleães",
        "description_en": "Full street, neighborhood, county road, hospital, and building-footprint coverage across Texas, Oklahoma, and Louisiana (Zoom 0–14).",
        "description_pt": "Mapa completo de ruas, bairros, estradas rurais, hospitais e edifícios do Texas, Oklahoma e Louisiana (Zoom 0–14).",
        "target_filename": "map_us_texas_south.pmtiles",
        "bbox": [-106.7, 25.8, -88.8, 36.6],
        "max_zoom": 14,
        "est_size_mb": 495,
        "center": [29.7604, -95.3698, 13.0],
    },
    {
        "pack_id": "map-us-midwest",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "United States",
        "flag": "🇺🇸",
        "countries": ["US"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "USA Midwest & Great Lakes — Chicago, Detroit, Minneapolis, St. Louis, Ohio",
        "title_pt": "EUA Midwest e Grandes Lagos — Chicago, Detroit, Minneapolis, St. Louis, Ohio",
        "description_en": "Complete street, neighborhood, river, and building map covering IL, MI, OH, IN, WI, MN, IA, and MO (Zoom 0–14).",
        "description_pt": "Mapa completo de ruas, bairros, rios e edifícios cobrindo IL, MI, OH, IN, WI, MN, IA e MO (Zoom 0–14).",
        "target_filename": "map_us_midwest.pmtiles",
        "bbox": [-96.8, 36.9, -80.5, 47.5],
        "max_zoom": 14,
        "est_size_mb": 595,
        "center": [41.8781, -87.6298, 13.0],
    },
    {
        "pack_id": "map-us-pacific-nw",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "United States",
        "flag": "🇺🇸",
        "countries": ["US"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "USA Pacific Northwest — Seattle, Portland, Washington, Oregon & Idaho",
        "title_pt": "EUA Pacífico Noroeste — Seattle, Portland, Washington, Oregon e Idaho",
        "description_en": "Complete urban streets, neighborhoods, forest service roads, mountain passes, hospitals, and trails across WA, OR, and ID (Zoom 0–14).",
        "description_pt": "Ruas urbanas, bairros, estradas florestais, passos de montanha, hospitais e trilhos em WA, OR e ID (Zoom 0–14).",
        "target_filename": "map_us_pacific_nw.pmtiles",
        "bbox": [-124.8, 41.9, -111.0, 49.0],
        "max_zoom": 14,
        "est_size_mb": 295,
        "center": [47.6062, -122.3321, 13.0],
    },
    # --- BRAZIL ---
    {
        "pack_id": "map-br-southeast",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Brasil & Latin America",
        "flag": "🇧🇷",
        "countries": ["BR"],
        "default_for_countries": ["BR"],
        "recommended_default": False,
        "title_en": "Brazil Southeast — São Paulo, Rio de Janeiro, Belo Horizonte & ES (Full Streets)",
        "title_pt": "Brasil Sudeste Completo — São Paulo, Rio de Janeiro, BH, MG e ES (Ruas e Bairros)",
        "description_en": "Complete street, neighborhood (bairro), hospital, UBS/UPA, waterway, and building map across SP, RJ, MG, and ES (Zoom 0–14).",
        "description_pt": "Todas as ruas, avenidas, bairros, hospitais/UPAs, represas e edificações de São Paulo, Rio de Janeiro, Minas Gerais e Espírito Santo (Zoom 0–14).",
        "target_filename": "map_br_southeast.pmtiles",
        "bbox": [-53.2, -25.4, -39.6, -14.2],
        "max_zoom": 14,
        "est_size_mb": 430,
        "center": [-23.5505, -46.6333, 13.5],
    },
    {
        "pack_id": "map-br-south",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Brasil & Latin America",
        "flag": "🇧🇷",
        "countries": ["BR"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Brazil South — Paraná, Santa Catarina & Rio Grande do Sul (Full Streets)",
        "title_pt": "Brasil Sul Completo — Curitiba, Florianópolis, Porto Alegre, PR, SC e RS",
        "description_en": "Full streets, neighborhoods, river basins (Guaíba, Taquari, Itajaí), high-ground routes, hospitals, and buildings across PR, SC, and RS (Zoom 0–14).",
        "description_pt": "Ruas, bairros, bacias hidrográficas (Guaíba, Taquari, Itajaí), rotas seguras, hospitais e edifícios do Paraná, Santa Catarina e Rio Grande do Sul (Zoom 0–14).",
        "target_filename": "map_br_south.pmtiles",
        "bbox": [-57.7, -33.8, -48.0, -22.5],
        "max_zoom": 14,
        "est_size_mb": 275,
        "center": [-30.0346, -51.2177, 13.5],
    },
    {
        "pack_id": "map-br-df-central",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Brasil & Latin America",
        "flag": "🇧🇷",
        "countries": ["BR"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Brazil Central Plateau — Brasília DF & Goiânia Corridor (Zoom 0–14)",
        "title_pt": "Brasil Planalto Central — Brasília (DF), Entorno e Goiânia (Ruas e Quadras)",
        "description_en": "Complete quadras, sectors, neighborhoods, hospitals, and highways for Brasília DF and the Goiânia–Anápolis corridor.",
        "description_pt": "Mapa completo de quadras, setores, bairros, hospitais e rodovias do Distrito Federal, Entorno e Goiânia.",
        "target_filename": "map_br_df_central.pmtiles",
        "bbox": [-49.7, -17.1, -47.1, -15.3],
        "max_zoom": 14,
        "est_size_mb": 85,
        "center": [-15.7939, -47.8828, 13.5],
    },
    {
        "pack_id": "map-br-northeast",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Brasil & Latin America",
        "flag": "🇧🇷",
        "countries": ["BR"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Brazil Northeast Coastal Metros — Salvador, Recife, Fortaleza, Natal, Maceió",
        "title_pt": "Brasil Nordeste — Salvador, Recife, Fortaleza, Natal, João Pessoa e Maceió",
        "description_en": "Complete streets, neighborhoods, reservoirs, and hospitals across the major Northeastern Brazilian corridor (Zoom 0–14).",
        "description_pt": "Ruas, bairros, açudes e hospitais de toda a faixa metropolitana do Nordeste brasileiro (Zoom 0–14).",
        "target_filename": "map_br_northeast.pmtiles",
        "bbox": [-41.5, -13.5, -34.7, -3.5],
        "max_zoom": 14,
        "est_size_mb": 290,
        "center": [-8.0476, -34.8770, 13.5],
    },
    # --- EUROPE, CANADA, AUSTRALIA, JAPAN ---
    {
        "pack_id": "map-es-complete",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Portugal & Europe",
        "flag": "🇪🇸",
        "countries": ["ES", "EU"],
        "default_for_countries": ["ES"],
        "recommended_default": False,
        "title_en": "Spain Complete — Madrid, Barcelona, Valencia, Andalusia & North (Zoom 0–14)",
        "title_pt": "Espanha Completa — Madrid, Barcelona, Valência, Andaluzia e Galiza (Ruas e Bairros)",
        "description_en": "Every city, town, neighborhood, street, hospital, and building footprint across Peninsular Spain and the Balearic Islands.",
        "description_pt": "Todas as cidades, bairros, ruas, hospitais e edifícios de Espanha Peninsular e Ilhas Baleares.",
        "target_filename": "map_es_complete.pmtiles",
        "bbox": [-9.35, 35.95, 4.35, 43.82],
        "max_zoom": 14,
        "est_size_mb": 585,
        "center": [40.4168, -3.7038, 13.5],
    },
    {
        "pack_id": "map-uk-complete",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Portugal & Europe",
        "flag": "🇬🇧",
        "countries": ["UK"],
        "default_for_countries": ["UK"],
        "recommended_default": False,
        "title_en": "United Kingdom & Ireland Complete — London, Manchester, Scotland, Wales, NI",
        "title_pt": "Reino Unido e Irlanda Completos — Londres, Manchester, Escócia, Gales (Ruas e Bairros)",
        "description_en": "Full street, neighbourhood, NHS hospital, railway, footpath, and building coverage across Great Britain and Ireland (Zoom 0–14).",
        "description_pt": "Cobertura completa de ruas, bairros, hospitais NHS, ferrovias e edifícios da Grã-Bretanha e Irlanda (Zoom 0–14).",
        "target_filename": "map_uk_complete.pmtiles",
        "bbox": [-10.6, 49.9, 1.85, 58.75],
        "max_zoom": 14,
        "est_size_mb": 560,
        "center": [51.5074, -0.1278, 13.5],
    },
    {
        "pack_id": "map-fr-complete",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Portugal & Europe",
        "flag": "🇫🇷",
        "countries": ["FR", "EU"],
        "default_for_countries": ["FR"],
        "recommended_default": False,
        "title_en": "France Complete — Paris, Lyon, Marseille & All Departments (Zoom 0–14)",
        "title_pt": "França Completa — Paris, Lyon, Marselha e Todos os Departamentos (Ruas e Bairros)",
        "description_en": "Complete streets, quartiers, communes, hospitals, waterways, and building footprints across Metropolitan France.",
        "description_pt": "Ruas, bairros (quartiers), comunas, hospitais, rios e edifícios de toda a França Metropolitana.",
        "target_filename": "map_fr_complete.pmtiles",
        "bbox": [-5.15, 42.3, 8.25, 51.1],
        "max_zoom": 14,
        "est_size_mb": 760,
        "center": [48.8566, 2.3522, 13.5],
    },
    {
        "pack_id": "map-de-complete",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Portugal & Europe",
        "flag": "🇩🇪",
        "countries": ["DE", "EU"],
        "default_for_countries": ["DE"],
        "recommended_default": False,
        "title_en": "Germany Complete — Berlin, Munich, Hamburg, Frankfurt, NRW (Zoom 0–14)",
        "title_pt": "Alemanha Completa — Berlim, Munique, Hamburgo, Frankfurt e Ruhr (Ruas e Bairros)",
        "description_en": "High-density OpenStreetMap street, Stadtteil, hospital, shelter, rail, and building footprints across all 16 German Bundesländer.",
        "description_pt": "Mapa vetorial completo de ruas, bairros (Stadtteile), hospitais, abrigos e edifícios dos 16 estados alemães.",
        "target_filename": "map_de_complete.pmtiles",
        "bbox": [5.85, 47.25, 15.05, 55.08],
        "max_zoom": 14,
        "est_size_mb": 790,
        "center": [52.5200, 13.4050, 13.5],
    },
    {
        "pack_id": "map-it-complete",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Portugal & Europe",
        "flag": "🇮🇹",
        "countries": ["IT", "EU"],
        "default_for_countries": ["IT"],
        "recommended_default": False,
        "title_en": "Italy Complete — Rome, Milan, Naples, Sicily & Sardinia (Zoom 0–14)",
        "title_pt": "Itália Completa — Roma, Milão, Nápoles, Sicília e Sardenha (Ruas e Bairros)",
        "description_en": "Complete streets, quartieri, civil-protection assembly zones, hospitals, and buildings across Peninsular and Insular Italy.",
        "description_pt": "Todas as ruas, bairros (quartieri), hospitais e edifícios da Itália Peninsular, Sicília e Sardenha.",
        "target_filename": "map_it_complete.pmtiles",
        "bbox": [6.6, 36.6, 18.55, 47.1],
        "max_zoom": 14,
        "est_size_mb": 610,
        "center": [41.9028, 12.4964, 13.5],
    },
    {
        "pack_id": "map-ca-corridor",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Americas & Asia-Pacific",
        "flag": "🇨🇦",
        "countries": ["CA"],
        "default_for_countries": ["CA"],
        "recommended_default": False,
        "title_en": "Canada Populated Corridor — Toronto, Montreal, Ottawa, Vancouver, Calgary",
        "title_pt": "Canadá Corredor Sul — Toronto, Montreal, Ottawa (Ruas e Bairros)",
        "description_en": "Complete street, neighbourhood, hospital, and building map across the Ontario–Quebec St. Lawrence corridor (Zoom 0–14).",
        "description_pt": "Mapa completo de ruas, bairros, hospitais e edifícios do corredor Ontário–Quebeque (Toronto, Ottawa, Montreal, Zoom 0–14).",
        "target_filename": "map_ca_corridor.pmtiles",
        "bbox": [-83.2, 42.0, -70.8, 47.1],
        "max_zoom": 14,
        "est_size_mb": 340,
        "center": [43.6532, -79.3832, 13.5],
    },
    {
        "pack_id": "map-au-east",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Americas & Asia-Pacific",
        "flag": "🇦🇺",
        "countries": ["AU"],
        "default_for_countries": ["AU"],
        "recommended_default": False,
        "title_en": "Australia Southeast — Sydney, Melbourne, Canberra & Brisbane Corridor",
        "title_pt": "Austrália Sudeste — Sydney, Melbourne, Camberra e Brisbane (Ruas e Bairros)",
        "description_en": "Complete street, suburb, bushfire road, hospital, and building map for NSW, Victoria, ACT, and SE Queensland (Zoom 0–14).",
        "description_pt": "Mapa completo de ruas, subúrbios, estradas rurais, hospitais e edifícios de Sydney, Melbourne, Camberra e Brisbane (Zoom 0–14).",
        "target_filename": "map_au_east.pmtiles",
        "bbox": [144.3, -38.5, 153.6, -27.0],
        "max_zoom": 14,
        "est_size_mb": 310,
        "center": [-33.8688, 151.2093, 13.5],
    },
    {
        "pack_id": "map-jp-complete",
        "section": "regional",
        "kind": "pmtiles_map",
        "region_group": "Americas & Asia-Pacific",
        "flag": "🇯🇵",
        "countries": ["JP"],
        "default_for_countries": ["JP"],
        "recommended_default": False,
        "title_en": "Japan Complete — Tokyo, Osaka, Kyoto, Nagoya, Fukuoka (Zoom 0–14)",
        "title_pt": "Japão Completo — Tóquio, Osaka, Quioto, Nagoia e Kyushu (Ruas e Bairros)",
        "description_en": "High-density seismic evacuation streets, wards/chōme, hospitals, rail lines, shelters, and buildings across Honshu, Shikoku, and Kyushu.",
        "description_pt": "Mapa completo de ruas, distritos, abrigos sísmicos, hospitais, comboios e edifícios de Honshu, Shikoku e Kyushu.",
        "target_filename": "map_jp_complete.pmtiles",
        "bbox": [129.4, 31.0, 142.1, 41.6],
        "max_zoom": 14,
        "est_size_mb": 640,
        "center": [35.6762, 139.6503, 13.5],
    },

    # =========================================================================
    # SECTION B: GENERAL TOOLS, AI MODELS, MANUALS & OFFLINE ENCYCLOPEDIAS
    # ("O padrão deve sempre ser baixado por natureza" -> recommended_default=True)
    # =========================================================================
    {
        "pack_id": "core-safety-calculators-manuals",
        "section": "general",
        "kind": "core_builtin",
        "region_group": "Core Engineering & Safety",
        "flag": "🛡️",
        "countries": ["ALL"],
        "default_for_countries": ["ALL"],
        "recommended_default": True,
        "title_en": "Core Survival Suite — 32 Deterministic Calculators, 36 Field Manuals & 12 Fault Trees",
        "title_pt": "Núcleo Determinístico — 32 Calculadoras, 36 Manuais de Campo e 12 Árvores de Diagnóstico",
        "description_en": "Always pre-installed: PV cold-Voc, WHO water chlorination, USDA canning, electrical wiring, Micromort risk, 36 trade/DIY manuals, and 3,417 Ed25519-signed records.",
        "description_pt": "Sempre pré-instalado: tensão fria solar, cloração OMS, conservas USDA, dimensionamento elétrico, Micromorts, 36 manuais práticos e 3.417 registos assinados Ed25519.",
        "est_size_mb": 115,
    },
    {
        "pack_id": "core-3d-srtm-world-gis",
        "section": "general",
        "kind": "gis_base",
        "region_group": "Core Engineering & Safety",
        "flag": "🏔️",
        "countries": ["ALL"],
        "default_for_countries": ["ALL"],
        "recommended_default": True,
        "title_en": "Global 3D SRTM/ETOPO Shaded-Relief Terrain, Contours & 6,125 Cities Base",
        "title_pt": "Relevo Topográfico 3D Global SRTM/ETOPO, Curvas de Nível e 6.125 Cidades",
        "description_en": "Global digital elevation model for offline terrain shading, contour generation, march elevation cross-sections, and Natural Earth 1:10m rivers/highways.",
        "description_pt": "Modelo digital de elevação global para relevo sombreado 3D, curvas de nível, perfil altimétrico de rotas e hidrografia Natural Earth 1:10m.",
        "est_size_mb": 64,
        "download_url": f"{GITHUB_RELEASE_BASE}/aegis_offline_gis_pack_v8.tar.gz",
    },
    {
        "pack_id": "enc-practical-486k",
        "section": "general",
        "kind": "fts5_encyclopedia",
        "region_group": "Offline Encyclopedias & Manuals",
        "flag": "📚",
        "countries": ["ALL"],
        "default_for_countries": ["ALL"],
        "recommended_default": True,
        "title_en": "486k-Article Practical Encyclopedia (wikiHow, iFixit EN+PT, MedlinePlus, Military/ORNL/ERG)",
        "title_pt": "Enciclopédia Prática 486.000 Artigos (wikiHow, iFixit PT+EN, MedlinePlus, Manuais Militares/ORNL)",
        "description_en": "Sub-second SQLite FTS5 practical library: 197k wikiHow guides, 168k iFixit device/vehicle tear-downs (EN+PT), MedlinePlus, Ready.gov, 16 US Military/Nuclear/Hazmat manuals.",
        "description_pt": "Pesquisa FTS5 instantânea: 197k guias wikiHow, 168k reparações iFixit (PT+EN), MedlinePlus, 16 manuais militares/SERE/proteção nuclear ORNL/ERG 2024.",
        "est_size_mb": 1440,
        "download_url": f"{GITHUB_RELEASE_BASE}/aegis_mega_encyclopedia_v8.db.gz",
    },
    {
        "pack_id": "ai-model-aegis-e4b-mlx",
        "section": "general",
        "kind": "mlx_model",
        "backend": "mlx",
        "model_id": "aegis-e4b-mlx-4bit",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "⚡",
        "countries": ["ALL"],
        "default_for_countries": ["ALL"],
        "recommended_default": True,
        "title_en": "AEGIS-E4B Local Survival AI Model (4-Bit Apple Silicon MLX · ~35 tok/s)",
        "title_pt": "Modelo IA Local AEGIS-E4B (4-Bit Apple Silicon MLX · Rápido ~35 tok/s)",
        "description_en": "Survival-tuned Gemma-4 E4B model in 4-bit MLX format. Runs 100% air-gapped in ~4.0 GB unified RAM (8 GB+ Apple Silicon).",
        "description_pt": "Modelo Gemma-4 E4B ajustado para sobrevivência em MLX 4-bit. Corre 100% offline em ~4,0 GB de RAM unificada (Mac Apple Silicon 8 GB+).",
        "est_size_mb": 3940,
        "hf_repo_id": "Ggabc/AEGIS-E4B-MLX-4bit",
        "model_dir_name": "aegis-e4b-mlx-4bit",
    },
    {
        "pack_id": "ai-model-aegis-12b-mlx",
        "section": "general",
        "kind": "mlx_model",
        "backend": "mlx",
        "model_id": "aegis-12b-mlx-4bit",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "🧠",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "AEGIS-12B Deep Reasoning Survival AI Model (4-Bit Apple Silicon MLX · 6.3 GB)",
        "title_pt": "Modelo IA Local AEGIS-12B Raciocínio Profundo (4-Bit Apple Silicon MLX · 6,3 GB)",
        "description_en": "Fine-tuned 12B survival & engineering model in 4-bit MLX format for 16 GB+ Apple Silicon Macs.",
        "description_pt": "Modelo de 12B ajustado em MLX 4-bit para diagnóstico técnico complexo e medicina austera em Macs Apple Silicon 16 GB+.",
        "est_size_mb": 6270,
        "hf_repo_id": "Ggabc/AEGIS-12B-MLX-4bit",
        "model_dir_name": "aegis-12b-mlx-4bit",
    },
    {
        "pack_id": "ai-model-medgemma-2-e4b-mlx",
        "section": "general",
        "kind": "mlx_model",
        "backend": "mlx",
        "model_id": "medgemma-2-e4b-mlx-4bit",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "⚕️",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "MedGemma 2 E4B Clinical & Medical Vision Specialist (4-Bit Apple Silicon MLX · 4.8 GB)",
        "title_pt": "Modelo Clínico & Visão Médica MedGemma 2 E4B (4-Bit Apple Silicon MLX · 4,8 GB)",
        "description_en": "Google MedGemma 2 E4B (gemma4 architecture) 4-bit MLX clinical & multimodal vision specialist for D07/D08 trauma, pharmacology, and medication label/chart photo inspection (HAI-DEF Terms).",
        "description_pt": "Especialista clínico e multimodal Google MedGemma 2 E4B (gemma4 MLX 4-bit) para trauma/primeiros socorros (D07), farmacologia (D08) e inspeção visual offline de rótulos/tabelas médicas (Termos HAI-DEF).",
        "est_size_mb": 5155,
        "hf_repo_id": "nativ-community/medgemma-2-E4B-it-4bit",
        "model_dir_name": "medgemma-2-e4b-mlx-4bit",
    },
    {
        "pack_id": "ai-model-gemma3-27b-mlx",
        "section": "general",
        "kind": "mlx_model",
        "backend": "mlx",
        "model_id": "gemma-3-27b-mlx-4bit",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "🚀",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Gemma 3 27B IT Multimodal Workstation Model (4-Bit Apple Silicon MLX · 15.5 GB · 24 GB+ RAM)",
        "title_pt": "Gemma 3 27B IT Multimodal Workstation (4-Bit Apple Silicon MLX · 15,5 GB · RAM 24 GB+)",
        "description_en": "High-capacity 27B multimodal text+vision reasoning model automatically recommended for 24 GB–36 GB Apple Silicon Macs.",
        "description_pt": "Modelo multimodal 27B texto+visão recomendado automaticamente para Macs Apple Silicon com 24 GB–36 GB de RAM unificada.",
        "est_size_mb": 15500,
        "hf_repo_id": "mlx-community/gemma-3-27b-it-4bit",
        "model_dir_name": "gemma-3-27b-mlx-4bit",
    },
    {
        "pack_id": "ai-model-qwen25-32b-mlx",
        "section": "general",
        "kind": "mlx_model",
        "backend": "mlx",
        "model_id": "qwen2.5-32b-mlx-4bit",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "🚀",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Qwen 2.5 32B Instruct Workstation Flagship (4-Bit Apple Silicon MLX · 18.5 GB · 32 GB+ RAM)",
        "title_pt": "Qwen 2.5 32B Instruct Workstation (4-Bit Apple Silicon MLX · 18,5 GB · RAM 32 GB+)",
        "description_en": "Apache-2.0 32B engineering & deep-reasoning flagship automatically unlocked for 32 GB–48 GB Apple Silicon Macs.",
        "description_pt": "Modelo Apache-2.0 de 32B desbloqueado automaticamente para Macs Apple Silicon de 32 GB–48 GB de memória unificada.",
        "est_size_mb": 18500,
        "hf_repo_id": "mlx-community/Qwen2.5-32B-Instruct-4bit",
        "model_dir_name": "qwen2.5-32b-mlx-4bit",
    },
    {
        "pack_id": "ai-model-qwen25-72b-mlx",
        "section": "general",
        "kind": "mlx_model",
        "backend": "mlx",
        "model_id": "qwen2.5-72b-mlx-4bit",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "🏆",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Qwen 2.5 72B Instruct Superstation Flagship (4-Bit Apple Silicon MLX · 41.0 GB · 64 GB+ RAM)",
        "title_pt": "Qwen 2.5 72B Instruct Superstation (4-Bit Apple Silicon MLX · 41,0 GB · RAM 64 GB+)",
        "description_en": "Frontier 72B local reasoning powerhouse automatically unlocked for 64 GB–192 GB Apple Silicon Max/Ultra workstations.",
        "description_pt": "Modelo local de 72B desbloqueado automaticamente para workstations Apple Silicon Max/Ultra com 64 GB–192 GB de RAM.",
        "est_size_mb": 41000,
        "hf_repo_id": "mlx-community/Qwen2.5-72B-Instruct-4bit",
        "model_dir_name": "qwen2.5-72b-mlx-4bit",
    },
    {
        "pack_id": "ai-model-qwen25-3b-gguf",
        "section": "general",
        "kind": "gguf_model",
        "backend": "gguf",
        "model_id": "qwen2.5-3b-gguf-q4",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "💻",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Qwen 2.5 3B Instruct GGUF (Windows / Linux / RPi 5 · 2.0 GB · 8 GB RAM)",
        "title_pt": "Qwen 2.5 3B Instruct GGUF (Windows / Linux / RPi 5 · 2,0 GB · 8 GB RAM)",
        "description_en": "Cross-platform Apache-2.0 GGUF Q4_K_M model for 8 GB Windows/Linux laptops and Raspberry Pi 5 (runs via llama.cpp or Ollama).",
        "description_pt": "Modelo multiplataforma Apache-2.0 GGUF Q4_K_M para portáteis Windows/Linux de 8 GB e Raspberry Pi 5.",
        "est_size_mb": 2000,
        "hf_repo_id": "Qwen/Qwen2.5-3B-Instruct-GGUF",
        "gguf_filename": "qwen2.5-3b-instruct-q4_k_m.gguf",
        "model_dir_name": "qwen2.5-3b-gguf-q4",
    },
    {
        "pack_id": "ai-model-gemma3-4b-gguf",
        "section": "general",
        "kind": "gguf_model",
        "backend": "gguf",
        "model_id": "gemma-3-4b-gguf-q4",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "💻",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Gemma 3 4B IT GGUF (Windows / Linux / Intel Mac · 2.6 GB · 6 GB VRAM / 8-16 GB RAM)",
        "title_pt": "Gemma 3 4B IT GGUF (Windows / Linux / Mac Intel · 2,6 GB · 6 GB VRAM / 8-16 GB RAM)",
        "description_en": "Fast cross-platform Gemma 3 4B GGUF Q4_K_M checkpoint for 6–8 GB GPUs and 8–16 GB Windows/Linux/Intel systems.",
        "description_pt": "Modelo multiplataforma Gemma 3 4B GGUF Q4_K_M rápido para GPUs de 6–8 GB e PCs Windows/Linux de 8–16 GB.",
        "est_size_mb": 2600,
        "hf_repo_id": "bartowski/google_gemma-3-4b-it-GGUF",
        "gguf_filename": "google_gemma-3-4b-it-Q4_K_M.gguf",
        "model_dir_name": "gemma-3-4b-gguf-q4",
    },
    {
        "pack_id": "ai-model-qwen25-7b-gguf",
        "section": "general",
        "kind": "gguf_model",
        "backend": "gguf",
        "model_id": "qwen2.5-7b-gguf-q4",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "💻",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Qwen 2.5 7B Instruct GGUF (Windows / Linux · 4.7 GB · 8 GB VRAM / 16 GB RAM)",
        "title_pt": "Qwen 2.5 7B Instruct GGUF (Windows / Linux · 4,7 GB · 8 GB VRAM / 16 GB RAM)",
        "description_en": "Cross-platform Apache-2.0 7B GGUF Q4_K_M fitting 100% inside 8 GB NVIDIA/AMD GPUs (RTX 4060/3070) or 16 GB PCs.",
        "description_pt": "Modelo Apache-2.0 7B GGUF Q4_K_M que corre a 100% em GPUs de 8 GB (RTX 4060/3070) ou PCs de 16 GB.",
        "est_size_mb": 4700,
        "hf_repo_id": "bartowski/Qwen2.5-7B-Instruct-GGUF",
        "gguf_filename": "Qwen2.5-7B-Instruct-Q4_K_M.gguf",
        "model_dir_name": "qwen2.5-7b-gguf-q4",
    },
    {
        "pack_id": "ai-model-gemma3-12b-gguf",
        "section": "general",
        "kind": "gguf_model",
        "backend": "gguf",
        "model_id": "gemma-3-12b-gguf-q4",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "🧠",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Gemma 3 12B IT GGUF (Windows / Linux · 7.3 GB · 10-16 GB VRAM / 32 GB CPU)",
        "title_pt": "Gemma 3 12B IT GGUF (Windows / Linux · 7,3 GB · 10-16 GB VRAM / 32 GB CPU)",
        "description_en": "Cross-platform 12B Gemma 3 GGUF Q4_K_M for 10–16 GB NVIDIA/AMD GPUs or 32 GB CPU-only workstations.",
        "description_pt": "Modelo 12B Gemma 3 GGUF Q4_K_M para GPUs NVIDIA/AMD de 10–16 GB ou computadores CPU de 32 GB.",
        "est_size_mb": 7300,
        "hf_repo_id": "bartowski/google_gemma-3-12b-it-GGUF",
        "gguf_filename": "google_gemma-3-12b-it-Q4_K_M.gguf",
        "model_dir_name": "gemma-3-12b-gguf-q4",
    },
    {
        "pack_id": "ai-model-qwen25-14b-gguf",
        "section": "general",
        "kind": "gguf_model",
        "backend": "gguf",
        "model_id": "qwen2.5-14b-gguf-q4",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "🧠",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Qwen 2.5 14B Instruct GGUF (Windows / Linux · 9.0 GB · 12-16 GB VRAM)",
        "title_pt": "Qwen 2.5 14B Instruct GGUF (Windows / Linux · 9,0 GB · 12-16 GB VRAM)",
        "description_en": "Cross-platform Apache-2.0 14B GGUF Q4_K_M recommended for RTX 3060 12GB, RTX 4070/4080, and RX 7800 XT.",
        "description_pt": "Modelo Apache-2.0 14B GGUF Q4_K_M recomendado para GPUs de 12–16 GB (RTX 3060 12GB, RTX 4070/4080, RX 7800 XT).",
        "est_size_mb": 9000,
        "hf_repo_id": "bartowski/Qwen2.5-14B-Instruct-GGUF",
        "gguf_filename": "Qwen2.5-14B-Instruct-Q4_K_M.gguf",
        "model_dir_name": "qwen2.5-14b-gguf-q4",
    },
    {
        "pack_id": "ai-model-qwen25-32b-gguf",
        "section": "general",
        "kind": "gguf_model",
        "backend": "gguf",
        "model_id": "qwen2.5-32b-gguf-q4",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "🚀",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Qwen 2.5 32B Instruct GGUF (Windows / Linux · 19.9 GB · 24 GB+ VRAM)",
        "title_pt": "Qwen 2.5 32B Instruct GGUF (Windows / Linux · 19,9 GB · 24 GB+ VRAM)",
        "description_en": "Apache-2.0 32B workstation GGUF Q4_K_M fitting 100% in 24 GB–32 GB GPUs (RTX 3090/4090/5090, RX 7900 XTX).",
        "description_pt": "Modelo Apache-2.0 32B GGUF Q4_K_M que corre a 100% em GPUs de 24–32 GB (RTX 3090/4090/5090, RX 7900 XTX).",
        "est_size_mb": 19900,
        "hf_repo_id": "bartowski/Qwen2.5-32B-Instruct-GGUF",
        "gguf_filename": "Qwen2.5-32B-Instruct-Q4_K_M.gguf",
        "model_dir_name": "qwen2.5-32b-gguf-q4",
    },
    {
        "pack_id": "ai-model-llama33-70b-gguf",
        "section": "general",
        "kind": "gguf_model",
        "backend": "gguf",
        "model_id": "llama-3.3-70b-gguf-q4",
        "region_group": "Offline Local AI Models (Hardware-Adaptive)",
        "flag": "🏆",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "Llama 3.3 70B Instruct GGUF (Windows / Linux · 42.5 GB · 48 GB+ Multi-GPU VRAM)",
        "title_pt": "Llama 3.3 70B Instruct GGUF (Windows / Linux · 42,5 GB · 48 GB+ Multi-GPU VRAM)",
        "description_en": "Flagship 70B GGUF Q4_K_M automatically unlocked for 48 GB+ GPU servers (Dual RTX 3090/4090, RTX 6000 Ada, A6000).",
        "description_pt": "Modelo flagship 70B GGUF Q4_K_M desbloqueado para workstations com 48 GB+ VRAM (Dual RTX 3090/4090, RTX 6000 Ada).",
        "est_size_mb": 42500,
        "hf_repo_id": "bartowski/Llama-3.3-70B-Instruct-GGUF",
        "gguf_filename": "Llama-3.3-70B-Instruct-Q4_K_M.gguf",
        "model_dir_name": "llama-3.3-70b-gguf-q4",
    },
    {
        "pack_id": "zim-medical-suite",
        "section": "general",
        "kind": "zim_bundle",
        "region_group": "Offline Encyclopedias & Manuals",
        "flag": "⚕️",
        "countries": ["ALL"],
        "default_for_countries": ["ALL"],
        "recommended_default": True,
        "title_en": "Clinical & Austere Medicine ZIM Suite (WikiMed EN+PT, WikEM, UK NHS Medicines, CDC)",
        "title_pt": "Suite Médica Offline ZIM (WikiMed PT+EN, Medicina de Urgência WikEM, Medicamentos NHS, CDC)",
        "description_en": "Complete offline emergency-medicine encyclopedias, drug formularies, infectious-disease manuals, and sanitation guides.",
        "description_pt": "Enciclopédias completas de medicina de urgência, prontuário de medicamentos, doenças infeciosas e água/saneamento.",
        "est_size_mb": 2650,
        "zim_prefixes": [
            "wikipedia_en_medicine",
            "wikipedia_pt_medicine",
            "mdwiki_en_all",
            "nhs-medicines",
            "cdc",
            "zimgit-medicine",
            "zimgit-water",
            "fas-military-medicine",
        ],
    },
    {
        "pack_id": "zim-offgrid-engineering",
        "section": "general",
        "kind": "zim_bundle",
        "region_group": "Offline Encyclopedias & Manuals",
        "flag": "🔧",
        "countries": ["ALL"],
        "default_for_countries": ["ALL"],
        "recommended_default": True,
        "title_en": "Off-Grid Engineering, Agriculture & Food Preservation ZIM Suite (Appropedia, Energypedia)",
        "title_pt": "Suite Engenharia Off-Grid, Agricultura e Conservação Alimentar (Appropedia, Energypedia, USDA)",
        "description_en": "Appropedia appropriate-technology wiki, Energypedia renewable power, WikiCiv, Gardenology, USDA Complete Home Canning, knots & post-disaster guides.",
        "description_pt": "Appropedia (tecnologias apropriadas), Energypedia (energia solar/micro-hídrica), agricultura, conservas seguras USDA, nós e reconstrução.",
        "est_size_mb": 1950,
        "zim_prefixes": [
            "appropedia",
            "energypedia",
            "wikiciv",
            "gardenology",
            "cooking_for_engineers",
            "usda-complete-guide",
            "zimgit-food-preparation",
            "zimgit-knots",
            "zimgit-post-disaster",
        ],
    },
    {
        "pack_id": "zim-stackexchange-15",
        "section": "general",
        "kind": "zim_bundle",
        "region_group": "Offline Encyclopedias & Manuals",
        "flag": "🛠️",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "15 Practical Stack Exchange Q&A Archives (DIY, Mechanics, Electronics, Ham Radio, Farming)",
        "title_pt": "15 Arquivos Técnicos Stack Exchange (Obras DIY, Mecânica Auto, Eletrónica, Rádio, Horta)",
        "description_en": "Millions of solved real-world troubleshooting threads across Home Improvement, Motor Vehicle Repair, Electrical Engineering, Amateur Radio, Outdoors, Gardening, Woodworking & Linux.",
        "description_pt": "Milhões de problemas reais resolvidos de construção/obras, mecânica automóvel, eletrónica, radioamadorismo, sobrevivência, agricultura e carpintaria.",
        "est_size_mb": 4200,
        "zim_prefixes": [
            "diy.stackexchange",
            "mechanics.stackexchange",
            "electronics.stackexchange",
            "ham.stackexchange",
            "outdoors.stackexchange",
            "gardening.stackexchange",
            "cooking.stackexchange",
            "woodworking.stackexchange",
            "engineering.stackexchange",
            "sustainability.stackexchange",
            "chemistry.stackexchange",
            "biology.stackexchange",
            "health.stackexchange",
            "lifehacks.stackexchange",
        ],
    },
    {
        "pack_id": "zim-wikipedia-multilingual",
        "section": "general",
        "kind": "zim_bundle",
        "region_group": "Offline Encyclopedias & Manuals",
        "flag": "🌐",
        "countries": ["ALL"],
        "default_for_countries": [],
        "recommended_default": False,
        "title_en": "General Multilingual Wikipedia Archives (English Top 1M+ & Complete Portuguese)",
        "title_pt": "Wikipédia Geral Multilíngue Completa (100% Português + Top 1M+ Inglês)",
        "description_en": "Broad encyclopedic chemistry, physics, geography, history, species identification, and general humanity archive.",
        "description_pt": "Arquivo enciclopédico completo em Português e Inglês (química, física, geografia, botânica, história e ciência geral).",
        "est_size_mb": 7800,
        "zim_prefixes": [
            "wikipedia_en_top",
            "wikipedia_en_all_nopic",
            "wikipedia_pt_all",
        ],
    },
]


@dataclass
class ProvisioningJob:
    job_id: str
    pack_id: str
    title: str
    kind: str
    status: str = "queued"  # queued | downloading | completed | failed | cancelled
    progress_pct: float = 0.0
    detail_msg: str = "Queued for download..."
    bytes_downloaded: int = 0
    target_path: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    finished_at: str | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "pack_id": self.pack_id,
            "title": self.title,
            "kind": self.kind,
            "status": self.status,
            "progress_pct": round(self.progress_pct, 1),
            "detail_msg": self.detail_msg,
            "bytes_downloaded": self.bytes_downloaded,
            "target_path": self.target_path,
            "created_at": self.created_at,
            "finished_at": self.finished_at,
            "error": self.error,
        }


def get_regional_experience_dossier(country_code: str, lang: str = "pt-PT") -> dict[str, Any]:
    """Return the complete Regional Survival Experience Dossier tailored to the selected country."""
    prof = get_country_profile(country_code)
    is_pt = lang.lower().startswith("pt")
    extra = REGIONAL_HAZARD_AND_AGRONOMY_NOTES.get(prof.code) or {
        "climate_zone_en": "Temperate / Regional Operational Profile",
        "climate_zone_pt": "Perfil Climático e Operacional Regional",
        "priority_hazards_en": [
            "Regional power-grid outage & telecommunications loss",
            "Municipal potable-water interruption or post-storm contamination",
            "Severe seasonal weather (heatwave, winter freeze, or flooding)",
            "Supply-chain interruption for food, fuel, and essential medications",
        ],
        "priority_hazards_pt": [
            "Falha prolongada da rede elétrica e perda de telecomunicações",
            "Interrupção de água potável ou contaminação pós-tempestade",
            "Eventos meteorológicos extremos (ondas de calor, frio severo ou inundações)",
            "Rutura da cadeia de abastecimento de alimentos, combustível e medicamentos",
        ],
        "radio_watch_en": f"{prof.radio_short} — {prof.radio_detail}",
        "radio_watch_pt": f"{prof.radio_short} — {prof.radio_detail}",
        "crop_staples_en": "Potatoes, beans/legumes, cabbages/brassicas, squash, root vegetables, and regionally adapted grains.",
        "crop_staples_pt": "Batata, leguminosas (feijão/ervilha/fava), couves, abóbora, raízes e cereais adaptados à estação local.",
        "bleach_standard_en": "Always check the active sodium hypochlorite % printed on local plain unscented bleach (2.0%–8.25% varies by country) before dosing water.",
        "bleach_standard_pt": "Confirmar sempre a % de hipoclorito de sódio ativo impressa no rótulo local (varia de 2,0% a 8,25% consoante o país) na calculadora de água.",
    }
    return {
        "country": prof.code,
        "flag": prof.flag,
        "country_name": prof.name_pt if is_pt else prof.name_en,
        "default_language": prof.default_language,
        "unit_system": prof.unit_system,
        "emergency_primary": prof.emergency_primary,
        "power_grid_short": prof.power_grid_short,
        "power_grid_detail": prof.power_grid_detail,
        "radio_short": prof.radio_short,
        "radio_detail": prof.radio_detail,
        "contacts": [
            {
                "service": c["service_pt"] if is_pt else c["service_en"],
                "number": c["number"],
                "scope": c["scope"],
            }
            for c in prof.contacts
        ],
        "agencies": prof.agencies,
        "climate_zone": extra["climate_zone_pt"] if is_pt else extra["climate_zone_en"],
        "priority_hazards": extra["priority_hazards_pt"] if is_pt else extra["priority_hazards_en"],
        "radio_watch": extra["radio_watch_pt"] if is_pt else extra["radio_watch_en"],
        "crop_staples": extra["crop_staples_pt"] if is_pt else extra["crop_staples_en"],
        "bleach_standard": extra["bleach_standard_pt"] if is_pt else extra["bleach_standard_en"],
        "waypoints": list(prof.default_waypoints),
        "sample_prompts": list(prof.sample_prompts_pt if is_pt else prof.sample_prompts_en),
        "map_view": prof.map_view,
    }


class PackProvisioningManager:
    """Thread-safe catalog inspector & on-demand background downloader for maps, models & encyclopedias."""

    def __init__(
        self,
        root_dir: Path,
        maps_dir: Path | None = None,
        gis_dir: Path | None = None,
        models_dir: Path | None = None,
        encyclopedia_db_path: Path | None = None,
        zims_dir: Path | None = None,
    ) -> None:
        self.root_dir = root_dir
        self.maps_dir = maps_dir or (root_dir / "dist" / "maps")
        self.gis_dir = gis_dir or (root_dir / "dist" / "gis")
        self.models_dir = models_dir or (root_dir / "dist" / "models")
        self.encyclopedia_db_path = encyclopedia_db_path or (
            root_dir / "dist" / "encyclopedia" / "aegis_mega_encyclopedia.db"
        )
        self.zims_dir = zims_dir or (root_dir / "dist" / "kiwix_zims")
        self.tmp_dir = root_dir / "dist" / "tmp"
        self.pmtiles_bin_path = self.tmp_dir / "pmtiles_bin" / "pmtiles"

        self._lock = threading.Lock()
        self._jobs: dict[str, ProvisioningJob] = {}
        self._custom_packs_path = self.maps_dir / "custom_packs_manifest.json"
        self._cached_planet_url: str | None = None

    def _load_custom_packs(self) -> list[dict[str, Any]]:
        if not self._custom_packs_path.exists():
            return []
        try:
            data = json.loads(self._custom_packs_path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _save_custom_pack(self, entry: dict[str, Any]) -> None:
        self.maps_dir.mkdir(parents=True, exist_ok=True)
        existing = [p for p in self._load_custom_packs() if p.get("pack_id") != entry.get("pack_id")]
        existing.append(entry)
        self._custom_packs_path.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")

    def inspect_pack_status(self, pack: dict[str, Any]) -> tuple[bool, float, str]:
        """Return (installed, actual_size_mb, local_detail)."""
        kind = pack["kind"]
        if kind == "core_builtin":
            seed_db = self.root_dir / "dist" / "seed_pack" / "aegis_seed_corpus.db"
            sz = round(seed_db.stat().st_size / 1e6, 1) if seed_db.exists() else float(pack.get("est_size_mb", 115))
            return True, sz, "Built-in verified core"

        if kind == "gis_base":
            dem_sql = self.maps_dir / "aegis_dem_tiles.sqlite"
            vec_sql = self.maps_dir / "aegis_world_gis_10m.json.gz"
            dem_alt = self.gis_dir / "aegis_world_dem.bin"
            if dem_sql.exists() and vec_sql.exists():
                sz = round((dem_sql.stat().st_size + vec_sql.stat().st_size) / 1e6, 1)
                return True, sz, dem_sql.name
            if dem_alt.exists():
                sz = round(dem_alt.stat().st_size / 1e6, 1)
                return True, sz, dem_alt.name
            return False, 0.0, "Not installed"

        if kind == "fts5_encyclopedia":
            if self.encyclopedia_db_path.exists() and self.encyclopedia_db_path.stat().st_size > 1_000_000:
                sz = round(self.encyclopedia_db_path.stat().st_size / 1e6, 1)
                return True, sz, self.encyclopedia_db_path.name
            return False, 0.0, "Not installed"

        if kind == "mlx_model":
            mdir_name = str(pack["model_dir_name"])
            aliases = [mdir_name]
            if mdir_name == "aegis-e4b-mlx-4bit":
                aliases.append("aegis-gemma-4-e4b-mlx-4bit")
            elif mdir_name == "aegis-12b-mlx-4bit":
                aliases.append("aegis-gemma-3-12b-mlx-4bit")
            for cand_root in (self.models_dir, self.root_dir / "models" / "mlx"):
                for alias in aliases:
                    mdir = cand_root / alias
                    if mdir.exists():
                        resolved_dir = mdir.resolve()
                        if any(resolved_dir.glob("*.safetensors")):
                            total_b = sum(f.stat().st_size for f in resolved_dir.rglob("*") if f.is_file())
                            return True, round(total_b / 1e6, 1), mdir.name
            hf_repo = str(pack.get("hf_repo_id", "")).strip()
            if hf_repo and self.models_dir == (self.root_dir / "dist" / "models"):
                hf_snap = _resolve_local_hf_snapshot(hf_repo)
                if hf_snap is not None and any(hf_snap.glob("*.safetensors")):
                    total_b = sum(f.stat().st_size for f in hf_snap.rglob("*") if f.is_file())
                    return True, round(total_b / 1e6, 1), f"hf-cache:{hf_repo}"
            return False, 0.0, "Not installed"

        if kind == "gguf_model":
            gpath = _resolve_local_dist_gguf(
                str(pack.get("gguf_filename", "")),
                str(pack.get("model_dir_name", "")),
                str(pack.get("hf_repo_id", "")),
                models_dir=self.models_dir,
            )
            if gpath is not None and gpath.is_file():
                return True, round(gpath.stat().st_size / 1e6, 1), gpath.name
            return False, 0.0, "Not installed"

        if kind == "zim_bundle":
            prefixes: list[str] = list(pack.get("zim_prefixes", []))
            if not self.zims_dir.exists() or not prefixes:
                return False, 0.0, "0 archives installed"
            zfiles = list(self.zims_dir.glob("*.zim"))
            matched = [
                zf
                for zf in zfiles
                if any(zf.name.lower().startswith(pref.lower()) for pref in prefixes)
            ]
            if matched:
                total_b = sum(zf.stat().st_size for zf in matched)
                return True, round(total_b / 1e6, 1), f"{len(matched)} ZIM archives ready"
            return False, 0.0, "Not installed"

        if kind == "pmtiles_map":
            fname = str(pack.get("target_filename", ""))
            target = self.maps_dir / fname
            if target.exists() and target.stat().st_size > 4096:
                return True, round(target.stat().st_size / 1e6, 2), fname
            return False, 0.0, "Available for download"

        return False, 0.0, "Unknown"

    def get_catalog(self, country: str = "PT", lang: str = "pt-PT") -> dict[str, Any]:
        """Return full catalog enriched with live disk installation status and region-aware default selection."""
        prof = get_country_profile(country)
        is_pt = lang.lower().startswith("pt")
        all_defs = list(PACK_CATALOG) + self._load_custom_packs()

        # Also surface any user-dropped `.pmtiles` or `.mbtiles` files in `dist/maps/` not already in catalog
        known_fnames = {str(p.get("target_filename")) for p in all_defs if p.get("target_filename")}
        if self.maps_dir.exists():
            for extra_f in sorted(self.maps_dir.glob("*.pmtiles")) + sorted(self.maps_dir.glob("*.mbtiles")):
                if extra_f.name in known_fnames or extra_f.name == "aegis_portugal_preview.pmtiles":
                    continue
                all_defs.append(
                    {
                        "pack_id": f"local-{extra_f.stem}",
                        "section": "regional",
                        "kind": "pmtiles_map",
                        "region_group": "Custom & Imported Maps",
                        "flag": "🗺️",
                        "countries": [prof.code],
                        "default_for_countries": [],
                        "recommended_default": False,
                        "title_en": f"Local Map Pack — {extra_f.name}",
                        "title_pt": f"Mapa Local Importado — {extra_f.name}",
                        "description_en": "Locally provisioned offline street/vector map archive in dist/maps/.",
                        "description_pt": "Arquivo de mapa offline provisionado localmente em dist/maps/.",
                        "target_filename": extra_f.name,
                        "est_size_mb": round(extra_f.stat().st_size / 1e6, 2),
                    }
                )

        items: list[dict[str, Any]] = []
        active_jobs_by_pack: dict[str, dict[str, Any]] = {}
        with self._lock:
            for jb in self._jobs.values():
                active_jobs_by_pack[jb.pack_id] = jb.to_dict()

        hw_profile = detect_host_hardware(self.root_dir)
        hw_plan = recommend_models_for_hardware(hw_profile)
        recommended_model_ids = {m.model_id for m in hw_plan.install_queue}
        default_checked_model_ids = {
            m.model_id
            for m in hw_plan.install_queue
            if m.role != "clinical_vision" and "HAI-DEF" not in m.license_id
        }
        fitting_model_ids = {m.model_id for m in hw_plan.all_fitting_models}

        for raw in all_defs:
            installed, actual_mb, detail = self.inspect_pack_status(raw)
            def_countries = raw.get("default_for_countries", [])
            is_region_default = (prof.code in def_countries) or ("ALL" in def_countries)
            if raw["kind"] in ("mlx_model", "gguf_model"):
                mid = str(raw.get("model_id") or "")
                is_hw_rec = mid in recommended_model_ids
                is_compat = (raw["kind"] == "mlx_model" and hw_profile.is_apple_silicon) or (raw["kind"] == "gguf_model")
                is_default_checked = bool(mid in default_checked_model_ids)
            else:
                is_hw_rec = False
                is_compat = True
                is_default_checked = bool(is_region_default or (raw["section"] == "general" and raw.get("recommended_default")))

            items.append(
                {
                    "pack_id": raw["pack_id"],
                    "section": raw["section"],
                    "kind": raw["kind"],
                    "backend": raw.get("backend"),
                    "model_id": raw.get("model_id"),
                    "region_group": raw.get("region_group", "General"),
                    "flag": raw.get("flag", "📦"),
                    "countries": raw.get("countries", []),
                    "title": raw["title_pt"] if is_pt else raw["title_en"],
                    "title_en": raw["title_en"],
                    "title_pt": raw["title_pt"],
                    "description": raw["description_pt"] if is_pt else raw["description_en"],
                    "est_size_mb": raw.get("est_size_mb", 0),
                    "actual_size_mb": actual_mb if installed else 0.0,
                    "installed": installed,
                    "status_detail": detail,
                    "default_for_active_country": is_region_default,
                    "default_checked": is_default_checked,
                    "recommended_for_this_computer": is_hw_rec,
                    "compatible_with_host": is_compat,
                    "fits_host_memory": (str(raw.get("model_id") or "") in fitting_model_ids) if raw["kind"] in ("mlx_model", "gguf_model") else True,
                    "target_filename": raw.get("target_filename"),
                    "bbox": raw.get("bbox"),
                    "max_zoom": raw.get("max_zoom"),
                    "center": raw.get("center"),
                    "deletable": bool(installed and raw["kind"] == "pmtiles_map"),
                    "job": active_jobs_by_pack.get(raw["pack_id"]),
                }
            )

        disk_free_gb = 0.0
        try:
            du = shutil.disk_usage(self.root_dir)
            disk_free_gb = round(du.free / (1024**3), 2)
        except Exception:
            pass

        return {
            "active_country": prof.code,
            "language": lang,
            "disk_free_gb": disk_free_gb,
            "hardware_plan": hw_plan.to_dict(),
            "regional_dossier": get_regional_experience_dossier(prof.code, lang=lang),
            "regional_packs": [i for i in items if i["section"] == "regional"],
            "general_packs": [i for i in items if i["section"] == "general"],
            "summary": {
                "installed_regional_maps": sum(1 for i in items if i["section"] == "regional" and i["installed"]),
                "total_regional_maps": sum(1 for i in items if i["section"] == "regional"),
                "installed_general_packs": sum(1 for i in items if i["section"] == "general" and i["installed"]),
                "total_general_packs": sum(1 for i in items if i["section"] == "general"),
            },
        }

    def get_recommended_model_pack_ids(self, *, commercial_only: bool = False) -> list[str]:
        """Return catalog pack_ids matching the best model stack for this exact host computer."""
        hw_profile = detect_host_hardware(self.root_dir)
        hw_plan = recommend_models_for_hardware(hw_profile, commercial_only=commercial_only)
        wanted_model_ids = [m.model_id for m in hw_plan.install_queue]
        pack_by_model = {str(p.get("model_id")): p["pack_id"] for p in PACK_CATALOG if p.get("model_id")}
        return [pack_by_model[mid] for mid in wanted_model_ids if mid in pack_by_model]

    def list_jobs(self) -> list[dict[str, Any]]:
        with self._lock:
            return [j.to_dict() for j in sorted(self._jobs.values(), key=lambda x: x.created_at, reverse=True)]

    def delete_map_pack(self, pack_id: str) -> dict[str, Any]:
        all_defs = {p["pack_id"]: p for p in (list(PACK_CATALOG) + self._load_custom_packs())}
        spec = all_defs.get(pack_id)
        if spec and spec.get("kind") == "pmtiles_map" and spec.get("target_filename"):
            target = self.maps_dir / str(spec["target_filename"])
        elif pack_id.startswith("local-"):
            stem = pack_id[len("local-") :]
            cand_pm = self.maps_dir / f"{stem}.pmtiles"
            cand_mb = self.maps_dir / f"{stem}.mbtiles"
            target = cand_pm if cand_pm.exists() else cand_mb
        else:
            raise ValueError(f"Pack '{pack_id}' is not a removable map archive.")

        removed = False
        if target.exists():
            target.unlink()
            removed = True
        if self._custom_packs_path.exists():
            rem = [p for p in self._load_custom_packs() if p.get("pack_id") != pack_id]
            self._custom_packs_path.write_text(json.dumps(rem, indent=2, ensure_ascii=False), encoding="utf-8")
        return {"deleted": removed, "pack_id": pack_id, "filename": target.name}

    def start_downloads(self, pack_ids: list[str], skip_installed: bool = True) -> list[dict[str, Any]]:
        """Enqueue and start background provisioning threads for requested pack IDs."""
        all_defs = {p["pack_id"]: p for p in (list(PACK_CATALOG) + self._load_custom_packs())}
        started: list[dict[str, Any]] = []

        for pid in pack_ids:
            spec = all_defs.get(pid)
            if not spec:
                continue
            installed, _, _ = self.inspect_pack_status(spec)
            if skip_installed and installed:
                continue

            with self._lock:
                existing_running = next(
                    (
                        j
                        for j in self._jobs.values()
                        if j.pack_id == pid and j.status in ("queued", "downloading")
                    ),
                    None,
                )
                if existing_running is not None:
                    started.append(existing_running.to_dict())
                    continue

                job = ProvisioningJob(
                    job_id=f"job-{uuid.uuid4().hex[:10]}",
                    pack_id=pid,
                    title=spec["title_en"],
                    kind=spec["kind"],
                )
                self._jobs[job.job_id] = job
                started.append(job.to_dict())

            t = threading.Thread(target=self._execute_job, args=(job, spec), daemon=True)
            t.start()

        return started

    def start_custom_city_map_download(
        self,
        name: str,
        lat: float,
        lon: float,
        radius_km: float = 30.0,
        max_zoom: int = 15,
        country: str = "INTL",
    ) -> dict[str, Any]:
        """Create and immediately start downloading a custom street/neighborhood/building map around (lat, lon)."""
        clean_name = name.strip() or f"{lat:.2f},{lon:.2f}"
        slug = re.sub(r"[^a-z0-9]+", "_", clean_name.lower()).strip("_")[:36] or "area"
        r_km = max(5.0, min(float(radius_km), 250.0))
        mz = max(10, min(int(max_zoom), 15))

        d_lat = r_km / 111.0
        cos_lat = max(0.15, math.cos(math.radians(lat)))
        d_lon = r_km / (111.32 * cos_lat)
        bbox = [
            round(max(-179.9, lon - d_lon), 4),
            round(max(-84.9, lat - d_lat), 4),
            round(min(179.9, lon + d_lon), 4),
            round(min(84.9, lat + d_lat), 4),
        ]
        # Rough size heuristic: ~0.015 MB/km^2 at z=15 in urban/mixed regions
        area_km2 = (2 * r_km) ** 2
        est_mb = max(8, int(round(area_km2 * (0.018 if mz >= 15 else 0.008))))
        pack_id = f"custom-map-{slug}"
        fname = f"custom_{slug}_z{mz}.pmtiles"

        custom_spec: dict[str, Any] = {
            "pack_id": pack_id,
            "section": "regional",
            "kind": "pmtiles_map",
            "region_group": "Custom & Imported Maps",
            "flag": "📍",
            "countries": [country.upper()],
            "default_for_countries": [],
            "recommended_default": False,
            "title_en": f"{clean_name} ({int(r_km)} km Radius · Complete Streets Zoom 0–{mz})",
            "title_pt": f"{clean_name} (Raio {int(r_km)} km · Ruas, Bairros e Edifícios Zoom 0–{mz})",
            "description_en": f"Custom extracted OpenStreetMap street, neighborhood, building & POI pack centered at ({lat:.4f}, {lon:.4f}).",
            "description_pt": f"Mapa completo personalizado de ruas, bairros, edifícios e POIs centrado em ({lat:.4f}, {lon:.4f}).",
            "target_filename": fname,
            "bbox": bbox,
            "max_zoom": mz,
            "est_size_mb": est_mb,
            "center": [round(lat, 5), round(lon, 5), 14.0],
        }
        self._save_custom_pack(custom_spec)
        jobs = self.start_downloads([pack_id], skip_installed=False)
        return {"pack": custom_spec, "job": jobs[0] if jobs else None}

    # -------------------------------------------------------------------------
    # Internal Download Workers
    # -------------------------------------------------------------------------
    def _ensure_pmtiles_cli(self, job: ProvisioningJob) -> Path:
        if self.pmtiles_bin_path.exists() and os.access(self.pmtiles_bin_path, os.X_OK):
            return self.pmtiles_bin_path

        sys_name = platform.system()
        mach = platform.machine().lower()
        if sys_name == "Darwin":
            os_tag = "Darwin"
            arch_tag = "arm64" if ("arm" in mach or "aarch64" in mach) else "x86_64"
        elif sys_name == "Linux":
            os_tag = "Linux"
            arch_tag = "arm64" if ("arm" in mach or "aarch64" in mach) else "x86_64"
        else:
            raise RuntimeError(f"Automatic go-pmtiles bootstrap unsupported on OS: {sys_name}/{mach}")

        url = (
            f"https://github.com/protomaps/go-pmtiles/releases/download/"
            f"v{PMTILES_CLI_VERSION}/go-pmtiles_{PMTILES_CLI_VERSION}_{os_tag}_{arch_tag}.tar.gz"
        )
        job.detail_msg = f"Bootstrapping go-pmtiles v{PMTILES_CLI_VERSION} ({os_tag}_{arch_tag})..."
        self.pmtiles_bin_path.parent.mkdir(parents=True, exist_ok=True)
        tgz_tmp = self.pmtiles_bin_path.parent / "go-pmtiles.tar.gz"
        req = urllib.request.Request(url, headers={"User-Agent": "AEGIS-M4-PackManager/8.1"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            tgz_tmp.write_bytes(resp.read())
        with tarfile.open(tgz_tmp, mode="r:gz") as tf:
            member = next((m for m in tf.getmembers() if Path(m.name).name == "pmtiles"), None)
            if member is None:
                raise RuntimeError("pmtiles binary missing in archive")
            fobj = tf.extractfile(member)
            if fobj is None:
                raise RuntimeError("Unable to extract pmtiles binary")
            self.pmtiles_bin_path.write_bytes(fobj.read())
        self.pmtiles_bin_path.chmod(0o755)
        tgz_tmp.unlink(missing_ok=True)
        return self.pmtiles_bin_path

    def _resolve_latest_protomaps_planet_url(self) -> str:
        if self._cached_planet_url:
            return self._cached_planet_url
        key = PROTOMAPS_FALLBACK_KEY
        try:
            req = urllib.request.Request(
                PROTOMAPS_BUILDS_METADATA_URL,
                headers={"User-Agent": "AEGIS-M4-PackManager/8.1"},
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                builds = json.loads(resp.read().decode("utf-8"))
                if isinstance(builds, list) and builds:
                    latest_key = builds[-1].get("key")
                    if latest_key and str(latest_key).endswith(".pmtiles"):
                        key = str(latest_key)
        except Exception:
            pass
        self._cached_planet_url = f"{PROTOMAPS_CDN_BASE}/{key}"
        return self._cached_planet_url

    def _download_stream_with_progress(self, url: str, dest: Path, job: ProvisioningJob, label: str) -> None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "AEGIS-M4-PackManager/8.1"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            total = int(resp.headers.get("Content-Length") or 0)
            done = 0
            with dest.open("wb") as out:
                while True:
                    chunk = resp.read(1024 * 256)
                    if not chunk:
                        break
                    out.write(chunk)
                    done += len(chunk)
                    job.bytes_downloaded = done
                    if total > 0:
                        job.progress_pct = min(98.0, 5.0 + 90.0 * (done / total))
                        job.detail_msg = f"{label}: {done / 1e6:.1f} / {total / 1e6:.1f} MB"
                    else:
                        job.detail_msg = f"{label}: {done / 1e6:.1f} MB"

    def _execute_pmtiles_extract(self, job: ProvisioningJob, spec: dict[str, Any]) -> None:
        pm_bin = self._ensure_pmtiles_cli(job)
        planet_url = self._resolve_latest_protomaps_planet_url()
        self.maps_dir.mkdir(parents=True, exist_ok=True)
        self.tmp_dir.mkdir(parents=True, exist_ok=True)

        fname = str(spec["target_filename"])
        final_path = self.maps_dir / fname
        tmp_out = self.tmp_dir / f".extracting_{job.job_id}_{fname}"
        bbox_str = ",".join(str(v) for v in spec["bbox"])
        max_z = int(spec.get("max_zoom", 14))

        job.progress_pct = 8.0
        job.detail_msg = f"Extracting OSM vector streets & buildings (z=0..{max_z}) from {Path(planet_url).name}..."

        cmd = [
            str(pm_bin),
            "extract",
            planet_url,
            str(tmp_out),
            f"--bbox={bbox_str}",
            f"--maxzoom={max_z}",
            "--download-threads=4",
        ]
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        pct_re = re.compile(r"(\d{1,3})\s*%")
        last_lines: list[str] = []
        assert proc.stdout is not None
        for raw_line in proc.stdout:
            line = raw_line.strip()
            if not line:
                continue
            last_lines.append(line)
            if len(last_lines) > 12:
                last_lines.pop(0)
            m = pct_re.search(line)
            if m:
                pct_val = min(99.0, max(job.progress_pct, float(m.group(1))))
                job.progress_pct = pct_val
            if tmp_out.exists():
                job.bytes_downloaded = tmp_out.stat().st_size
            job.detail_msg = line[:140]

        rc = proc.wait()
        if rc != 0 or not tmp_out.exists():
            tmp_out.unlink(missing_ok=True)
            tail = " | ".join(last_lines[-3:])
            raise RuntimeError(f"pmtiles extract exited with code {rc}: {tail}")

        with tmp_out.open("rb") as vf:
            magic = vf.read(7)
        if magic != b"PMTiles":
            tmp_out.unlink(missing_ok=True)
            raise RuntimeError("Extracted file failed PMTiles v3 magic header verification.")

        final_sz = tmp_out.stat().st_size
        shutil.move(str(tmp_out), str(final_path))
        job.bytes_downloaded = final_sz
        job.target_path = str(final_path)
        job.detail_msg = f"Installed {fname} ({final_sz / 1e6:.1f} MB) — Ready offline!"

    def _execute_job(self, job: ProvisioningJob, spec: dict[str, Any]) -> None:
        job.status = "downloading"
        job.progress_pct = 2.0
        try:
            kind = spec["kind"]
            if kind == "pmtiles_map":
                self._execute_pmtiles_extract(job, spec)

            elif kind == "gis_base":
                self.tmp_dir.mkdir(parents=True, exist_ok=True)
                tgz = self.tmp_dir / f"gis_base_{job.job_id}.tar.gz"
                self._download_stream_with_progress(str(spec["download_url"]), tgz, job, "Downloading 3D SRTM GIS")
                job.detail_msg = "Extracting 3D SRTM DEM & Natural Earth vectors..."
                self.gis_dir.mkdir(parents=True, exist_ok=True)
                with tarfile.open(tgz, mode="r:gz") as tf:
                    tf.extractall(path=self.root_dir)
                tgz.unlink(missing_ok=True)
                job.target_path = str(self.gis_dir)

            elif kind == "fts5_encyclopedia":
                self.tmp_dir.mkdir(parents=True, exist_ok=True)
                gz_tmp = self.tmp_dir / f"enc_{job.job_id}.db.gz"
                self._download_stream_with_progress(
                    str(spec["download_url"]), gz_tmp, job, "Downloading 486k Practical Encyclopedia"
                )
                job.detail_msg = "Decompressing SQLite FTS5 encyclopedia..."
                self.encyclopedia_db_path.parent.mkdir(parents=True, exist_ok=True)
                db_tmp = self.encyclopedia_db_path.with_suffix(".db.tmp")
                with gzip.open(gz_tmp, "rb") as src, db_tmp.open("wb") as dst:
                    shutil.copyfileobj(src, dst, length=1024 * 1024)
                gz_tmp.unlink(missing_ok=True)
                shutil.move(str(db_tmp), str(self.encyclopedia_db_path))
                job.target_path = str(self.encyclopedia_db_path)

            elif kind == "mlx_model":
                from huggingface_hub import snapshot_download

                os.environ["HF_HUB_OFFLINE"] = "0"
                os.environ["TRANSFORMERS_OFFLINE"] = "0"
                repo_id = str(spec["hf_repo_id"])
                out_dir = self.models_dir / str(spec["model_dir_name"])
                out_dir.mkdir(parents=True, exist_ok=True)
                job.detail_msg = f"Downloading {repo_id} from Hugging Face into {out_dir.name}..."
                job.progress_pct = 15.0
                snapshot_download(repo_id=repo_id, local_dir=str(out_dir))
                total_b = sum(f.stat().st_size for f in out_dir.rglob("*") if f.is_file())
                job.bytes_downloaded = total_b
                job.target_path = str(out_dir)
                job.detail_msg = f"Installed {out_dir.name} ({total_b / 1e9:.2f} GB) — Ready offline!"

            elif kind == "gguf_model":
                from huggingface_hub import hf_hub_download

                os.environ["HF_HUB_OFFLINE"] = "0"
                os.environ["TRANSFORMERS_OFFLINE"] = "0"
                repo_id = str(spec["hf_repo_id"])
                fname = str(spec["gguf_filename"])
                out_dir = self.models_dir / str(spec["model_dir_name"])
                out_dir.mkdir(parents=True, exist_ok=True)
                job.detail_msg = f"Downloading {repo_id}/{fname} into {out_dir.name}..."
                job.progress_pct = 15.0
                dl_path = Path(hf_hub_download(repo_id=repo_id, filename=fname, local_dir=str(out_dir)))
                total_b = dl_path.stat().st_size if dl_path.exists() else 0
                job.bytes_downloaded = total_b
                job.target_path = str(dl_path)
                job.detail_msg = f"Installed {fname} ({total_b / 1e9:.2f} GB) — Ready offline for llama.cpp / Ollama!"

            elif kind == "zim_bundle":
                from huggingface_hub import HfApi, hf_hub_download

                api = HfApi()
                prefixes = [p.lower() for p in spec.get("zim_prefixes", [])]
                job.detail_msg = "Listing mirrored ZIM archives on Ggabc/AEGIS-M4-Offline-Library..."
                repo_files = api.list_repo_files(repo_id="Ggabc/AEGIS-M4-Offline-Library", repo_type="dataset")
                matching_zims = [
                    rf
                    for rf in repo_files
                    if rf.startswith("zims/")
                    and rf.endswith(".zim")
                    and any(Path(rf).name.lower().startswith(pref) for pref in prefixes)
                ]
                if not matching_zims:
                    raise RuntimeError("No matching ZIM files found in remote mirror.")
                self.zims_dir.mkdir(parents=True, exist_ok=True)
                total_b = 0
                for idx, rf in enumerate(matching_zims, start=1):
                    zname = Path(rf).name
                    dest_z = self.zims_dir / zname
                    job.progress_pct = round((idx - 1) / len(matching_zims) * 95.0, 1)
                    job.detail_msg = f"[{idx}/{len(matching_zims)}] Downloading {zname}..."
                    if not dest_z.exists():
                        dl_p = hf_hub_download(
                            repo_id="Ggabc/AEGIS-M4-Offline-Library",
                            repo_type="dataset",
                            filename=rf,
                            local_dir=str(self.tmp_dir / "hf_zim_cache"),
                        )
                        shutil.move(str(dl_p), str(dest_z))
                    total_b += dest_z.stat().st_size
                job.bytes_downloaded = total_b
                job.target_path = str(self.zims_dir)
                job.detail_msg = f"Installed {len(matching_zims)} ZIM archives ({total_b / 1e6:.0f} MB)."

            job.progress_pct = 100.0
            job.status = "completed"
            job.finished_at = datetime.now(timezone.utc).isoformat()
        except Exception as exc:
            job.status = "failed"
            job.error = str(exc)
            job.detail_msg = f"Failed: {exc}"
            job.finished_at = datetime.now(timezone.utc).isoformat()
