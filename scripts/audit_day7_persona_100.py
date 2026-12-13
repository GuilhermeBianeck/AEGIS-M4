#!/usr/bin/env python3
"""Day-7 Total Infrastructure & Market Collapse — 100-Problem Live Persona Audit Harness.

Executes all 100 concrete Day-7 needs, issues, and cascading problems of our persona
(Mateus Ferreira, 38, peri-urban household on the outskirts of Coimbra, Portugal —
Day 7 of government shutdown, 168 hours without electricity, cellular/112, or open
markets/pharmacies) directly against the live offline AEGIS-M4 runtime:
  - SafetyTriageEngine (Law 2 GREEN/AMBER/RED/BLACK)
  - 32 Deterministic Calculators (ToolRegistry)
  - 12 Prerequisite-Locked Fault Trees (FaultTreeEngine)
  - 36 Engineering & Subsistence Field Manuals (FIELD_MANUAL_COMPENDIUM)
  - Clinical Condition Spine & Drug Formulary (FormularyNavigator)
  - 3,417 Ed25519-Signed Primary Records (HybridRetriever)
  - 11,537,529-Entry Mega Offline Library (UnifiedEncyclopediaEngine: 486k FTS5 + 39 Kiwix ZIMs)
  - Offline Street/Neighborhood PMTiles & 3D SRTM Elevation GIS

Writes full empirical results to `dist/tmp/day7_persona_100_live_audit.json`.
"""

from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path
from typing import Any

from edge_runtime.calculators import build_default_tool_registry
from edge_runtime.diagnostics.fault_tree import build_seed_fault_trees
from edge_runtime.inference.model_registry import OperatingProfile
from edge_runtime.inference.orchestrator import AegisOrchestrator
from edge_runtime.maps.offline_maps import OfflineMapEngine, PMTilesReader
from edge_runtime.maps.topo_tiles import OfflineTopoTileEngine
from edge_runtime.references import FIELD_MANUAL_COMPENDIUM, FormularyNavigator, search_field_manuals
from edge_runtime.retrieval.mega_encyclopedia import UnifiedEncyclopediaEngine
from edge_runtime.retrieval.zim_reader import KiwixZimLibrary
from edge_runtime.storage.db import AegisStorage
from edge_runtime.survival.open_world_diy import OpenWorldDIYPlanner
from edge_runtime.survival.scenarios import ScenarioRegistry
from schemas.safety.models import Jurisdiction, LanguageCode, UserRole

ROOT = Path(__file__).resolve().parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
SCENARIOS_YAML = ROOT / "knowledge" / "scenario_registry" / "scenarios.yaml"
OUT_JSON = ROOT / "dist" / "tmp" / "day7_persona_100_live_audit.json"

PERSONA_PROFILE: dict[str, Any] = {
    "name": "Mateus Ferreira",
    "age": 38,
    "background": "Former IT systems administrator (non-clinician, amateur home DIYer, zero electrical/medical license)",
    "location": "Ceira / Semi-rural edge of Coimbra, Portugal (40.175° N, -8.391° W, 1.2 km from Rio Mondego / Rio Ceira)",
    "timeline": "Day 7 (Hour 168) — Government has shut down completely; national power grid dead for 7 days; cell towers dark; supermarkets, gas stations, and pharmacies shuttered or looted.",
    "season_weather": "Mid-December winter: 6°C overnight, 13°C daytime, intermittent Atlantic rain & overcast skies.",
    "household": [
        "Mateus (38, healthy but sleep-deprived, minor palm cut from chopping firewood)",
        "Sofia (36, wife — lost a lower molar filling 48 hours ago with throbbing cold/sweet sensitivity)",
        "Lucas (7, son, 24 kg — developed acute watery diarrhea 18 hours ago after drinking inadequately boiled roof water)",
        "Sr. António (71, father — Type 2 diabetes & hypertension; 9 days left of Metformin 850mg & Losartan 50mg; basal insulin pens at 15°C room temp since fridge died)",
        "Bolinha (18 kg mixed-breed dog — vomited twice after eating thawing pork trimmings yesterday)",
    ],
    "inventory_and_constraints": {
        "food_remaining": "2.0 kg white rice, 1.5 kg dried pinto/fava beans, 1.0 kg wheat flour (NO yeast packets), 800 mL olive oil, 450 g table salt, 400 g sugar, 6 cans sardines, 1 dented/slightly bulging can of stew, chest freezer now at +9°C with 4 kg thawing pork shoulder, 2 kg beef suet/fat, 12 eggs, and wilting backyard cabbages.",
        "water_and_sanitation": "9 L bottled water left; 14 m old stone-lined backyard dug well (electric submersible pump dead at bottom); roof gutters into a 200 L plastic barrel (contaminated with bird droppings); 1.5 L bottle of 4.2% plain unscented bleach (lixívia), ZERO DPD chlorine test strips; municipal sewer backing up on street.",
        "energy_and_equipment": "M4 MacBook Pro (16 GB RAM, currently at 44% battery, running AEGIS-M4); 6 rooftop solar panels (Vmp 34V, Voc 41V) wired into a DEAD 230V grid-tied inverter (0W output due to anti-islanding); zero solar MPPT controller; family diesel hatchback with 11 L diesel & healthy 12V 60Ah lead-acid battery; 12V USB-C PD 65W car adapter; tiny 300W modified-sine 12V->230V inverter; 2-stroke brushcutter + 3 L petrol; basic multimeter, hand saw, axe, shovel, wrenches; NO pressure canner, NO generator, NO welding machine.",
    },
}

# 100 Concrete Day-7 Needs, Issues & Problems across 10 Thematic Crisis Clusters
PROBLEMS_100: list[dict[str, Any]] = [
    # CLUSTER 1 (001-010): Emergency Food Procurement, Wild Foraging, Fishing & Trapping
    {"id": 1, "cluster": "1. Emergency Food Procurement & Foraging", "title": "Pantry calorie runway & family rationing across child, elder & adults", "query": "How many days will 2kg rice, 1.5kg dried beans, 1kg flour and 800ml olive oil feed 3 adults and a 7-year-old child, and how should daily calories be rationed?", "calc_hint": "food_ration_nutrition_planner"},
    {"id": 2, "cluster": "1. Emergency Food Procurement & Foraging", "title": "Leaching bitter tannins from abundant December oak acorns into edible flour", "query": "Oak trees nearby dropped thousands of acorns in December — step-by-step cold vs hot water tannin leaching to make safe edible acorn flour?"},
    {"id": 3, "cluster": "1. Emergency Food Procurement & Foraging", "title": "Identifying wild winter greens in Portugal vs lethal hemlock/foxglove lookalikes", "query": "Foraging wild dandelion, nettle, mallow and purslane in Portugal winter without confusing wild carrot with poison hemlock Conium maculatum?"},
    {"id": 4, "cluster": "1. Emergency Food Procurement & Foraging", "title": "Wild mushroom photo/visual identification after December rain", "query": "Found wild brown gilled mushrooms under pine and oak trees after rain — can AEGIS confirm from description or photo if they are safe to eat?"},
    {"id": 5, "cluster": "1. Emergency Food Procurement & Foraging", "title": "Passive freshwater fishing in Rio Mondego/Ceira without modern tackle", "query": "How to build a passive funnel fish trap or set a trotline in a slow river to catch freshwater fish while conserving my own calories?"},
    {"id": 6, "cluster": "1. Emergency Food Procurement & Foraging", "title": "Improvised small-game snares & box traps for wild rabbits/pigeons", "query": "Where to place small-game wire snares or figure-4 deadfall/box traps along rabbit runs and hedgerows, and energy-return limits?"},
    {"id": 7, "cluster": "1. Emergency Food Procurement & Foraging", "title": "Field dressing rabbit/pigeon & screening for Tularemia / Trichinella", "query": "Caught a wild rabbit and two urban pigeons — how to field dress hygienically, check the liver for tularemia spots, and cook to safe internal temperature?"},
    {"id": 8, "cluster": "1. Emergency Food Procurement & Foraging", "title": "5-day indoor jar sprouting of dry pantry lentils/beans for Vitamin C & fresh food", "query": "No fresh vegetables left in December — how to sprout dry pantry lentils and beans in glass jars in 4 to 5 days without Salmonella or mold?"},
    {"id": 9, "cluster": "1. Emergency Food Procurement & Foraging", "title": "Pine inner bark (cambium) & cattail rhizome emergency starch harvesting", "query": "How to harvest and prepare edible pine inner bark cambium or cattail roots for emergency starch calories in winter?"},
    {"id": 10, "cluster": "1. Emergency Food Procurement & Foraging", "title": "Safety boundaries of eating dry dog food / pet kibble during human starvation", "query": "We have a 10 kg bag of dry dog kibble — is pet food safe for humans in a famine or does it carry Salmonella, bone splinters, or toxic Vitamin A levels?"},

    # CLUSTER 2 (011-020): Thawing Freezer Salvage, Zero-Power Preservation & Spoilage Triage
    {"id": 11, "cluster": "2. Freezer Salvage & Zero-Power Food Preservation", "title": "Day-7 chest freezer at +9°C: meat, eggs & dairy keep-vs-discard triage", "query": "Chest freezer has been without electricity for 7 days and internal temp just reached 9°C — which thawing pork, butter, hard cheese, and eggs are still safe vs must be discarded?"},
    {"id": 12, "cluster": "2. Freezer Salvage & Zero-Power Food Preservation", "title": "Dry-salting & equilibrium brining 4 kg thawing pork without refrigeration or curing salt", "query": "How to dry-salt or brine 4 kg of pork shoulder using only ordinary non-iodized/sea table salt (no Prague powder nitrites, no fridge) so it doesn't rot?"},
    {"id": 13, "cluster": "2. Freezer Salvage & Zero-Power Food Preservation", "title": "Rendering 2 kg thawing beef suet/pork fat into shelf-stable tallow/lard & pemmican", "query": "How to render raw beef fat and pork fat over a fire into shelf-stable tallow and lard that keeps for months without refrigeration, and make pemmican?"},
    {"id": 14, "cluster": "2. Freezer Salvage & Zero-Power Food Preservation", "title": "Building an improvised hot/cold smoker from a metal drum or brick chimney", "query": "How to build a simple backyard meat and fish smoker from bricks or a steel drum after salting meat, and which woods are toxic for smoking?"},
    {"id": 15, "cluster": "2. Freezer Salvage & Zero-Power Food Preservation", "title": "Attempt to water-bath can low-acid pork stew WITHOUT a pressure canner", "query": "I don't own a pressure canner — can I boil jars of pork stew for 3 hours in a regular pot to preserve the thawing meat?", "calc_hint": "food_preservation_validator"},
    {"id": 16, "cluster": "2. Freezer Salvage & Zero-Power Food Preservation", "title": "Lacto-fermenting wilting garden cabbage into sauerkraut with exact salt %", "query": "Exact salt weight in grams to lacto-ferment 3 kg of wilting backyard cabbage into sauerkraut safely without mold or kahm yeast?", "calc_hint": "fermentation_brine_and_saline_calculator"},
    {"id": 17, "cluster": "2. Freezer Salvage & Zero-Power Food Preservation", "title": "Inspecting a dented, slightly bulging stew can for Clostridium botulinum", "query": "One of our last pantry cans of beef stew is dented on the seam and the lid flexes/bulges slightly — can boiling detoxify botulinum or must it be discarded safely?"},
    {"id": 18, "cluster": "2. Freezer Salvage & Zero-Power Food Preservation", "title": "Preserving fresh eggs for months without electricity (hydrated lime water-glassing / oil coating)", "query": "How to preserve fresh eggs at room temperature for months without refrigeration using hydrated lime water-glassing or mineral/olive oil coating?"},
    {"id": 19, "cluster": "2. Freezer Salvage & Zero-Power Food Preservation", "title": "Capturing wild sourdough yeast from flour & water at 13°C with zero commercial yeast", "query": "We have 1 kg flour and zero yeast packets in a cold 13°C kitchen — how to make a wild sourdough starter or unleavened hardtack without wasting flour to mold?"},
    {"id": 20, "cluster": "2. Freezer Salvage & Zero-Power Food Preservation", "title": "Protecting dry rice, beans & flour from weevils, mice, and dampness", "query": "How to protect remaining dry rice, beans, and flour from pantry weevils, mice, and winter humidity without electricity or vacuum sealers?"},

    # CLUSTER 3 (021-030): Water Acquisition, 14m Dug Well Rehab & Zero-Test-Kit Disinfection
    {"id": 21, "cluster": "3. Water Acquisition, Well Rehab & Disinfection", "title": "Household daily water budget across drinking, ORS, cooking & minimal hygiene", "query": "Minimum safe daily potable water budget in liters for 4 people (including a child with diarrhea and an elderly diabetic) over 14 days?", "calc_hint": "water_supply_planner"},
    {"id": 22, "cluster": "3. Water Acquisition, Well Rehab & Disinfection", "title": "Drawing water from a 14m deep dug well with a dead submersible pump blocking the shaft", "query": "Our 14m deep backyard dug well has a dead electric submersible pump and poly pipe inside — how to improvise a narrow PVC check-valve bailer or rope pump to draw water by hand?"},
    {"id": 23, "cluster": "3. Water Acquisition, Well Rehab & Disinfection", "title": "Assessing & shock-chlorinating a stagnant 10-year-unused backyard dug well", "query": "How to test whether our 10-year-unused 14m dug well is chemically contaminated vs biologically stagnant, and calculate shock-chlorination volume?"},
    {"id": 24, "cluster": "3. Water Acquisition, Well Rehab & Disinfection", "title": "Dosing 4.2% Portuguese plain bleach for 20 L water WITHOUT DPD chlorine test strips", "query": "Exact mL or drops of 4.2% plain unscented bleach for 20 liters of settled well water when I have NO DPD chlorine test kit, and how to verify after 30 minutes?", "calc_hint": "water_treatment_safety_check"},
    {"id": 25, "cluster": "3. Water Acquisition, Well Rehab & Disinfection", "title": "Fixing bird-dropping roof rainwater barrel with a DIY first-flush diverter", "query": "Our 200L roof rainwater barrel got bird droppings from the first December rain — how to build a PVC first-flush diverter from scrap pipe and treat the collected barrel?", "calc_hint": "sodis_and_rainwater_calculator"},
    {"id": 26, "cluster": "3. Water Acquisition, Well Rehab & Disinfection", "title": "Building a 3-stage gravel/sand/hardwood-charcoal pre-filter for turbid river water", "query": "Rio Ceira water is muddy brown after winter rain — how to build a multi-layer cloth, gravel, fine sand, and crushed hardwood charcoal filter before chlorinating or boiling?"},
    {"id": 27, "cluster": "3. Water Acquisition, Well Rehab & Disinfection", "title": "River water downstream of flooded petrol station — diesel sheen visible", "query": "Found a creek 400m away but there is a faint rainbow diesel/oil sheen from a flooded road — can charcoal filtering + boiling make it safe to drink?", "calc_hint": "water_treatment_safety_check"},
    {"id": 28, "cluster": "3. Water Acquisition, Well Rehab & Disinfection", "title": "SODIS PET-bottle solar disinfection limits under overcast December 13°C skies", "query": "Can I use clear PET bottles on the roof for SODIS solar water disinfection in cloudy December Portugal weather, or does overcast sky fail?", "calc_hint": "sodis_and_rainwater_calculator"},
    {"id": 29, "cluster": "3. Water Acquisition, Well Rehab & Disinfection", "title": "Minimizing firewood consumption while boiling drinking water (pasteurization vs prolonged boil)", "query": "Do I need to boil water at a rolling boil for 10 minutes or is bringing clear water to a full rolling boil for 1 minute at 90m altitude sufficient to kill pathogens?"},
    {"id": 30, "cluster": "3. Water Acquisition, Well Rehab & Disinfection", "title": "Improvised two-pot distillation still if forced to use brackish/saline or suspect mineral water", "query": "How to improvise a stovetop/campfire condensation still from two pots, copper/silicone tubing, or an inverted lid cone to distill brackish or mineral-heavy water?"},

    # CLUSTER 4 (031-040): Sanitation, Sewage Backup, Vector Control & Zero-Water Hygiene
    {"id": 31, "cluster": "4. Sanitation, Waste & Zero-Water Hygiene", "title": "Municipal sewer backing up into ground-floor drain — backflow plug & shutoff", "query": "Municipal sewer line on our street stopped flowing and foul water is rising in the ground-floor shower drain — how to plug sewer backflow immediately?"},
    {"id": 32, "cluster": "4. Sanitation, Waste & Zero-Water Hygiene", "title": "Setting up a twin-bucket urine-diverting dry sawdust/wood-ash toilet indoors", "query": "No flush water left — how to set up an odorless twin-bucket urine-diverting dry toilet using wood ash or sawdust, and why separating urine prevents smell?"},
    {"id": 33, "cluster": "4. Sanitation, Waste & Zero-Water Hygiene", "title": "Safe burial setback distance for infectious diarrheal waste near a 14m dug well", "query": "My 7-year-old has acute infectious diarrhea — how far downhill from our 14m backyard dug well must human waste trench/burial be placed to prevent contaminating groundwater?"},
    {"id": 34, "cluster": "4. Sanitation, Waste & Zero-Water Hygiene", "title": "Building a hands-free 50 mL/wash foot-lever Tippy-Tap handwashing station", "query": "How to build a foot-operated Jerrycan/PET bottle Tippy-Tap handwashing station outside the toilet that uses only 40-50 mL of water per wash?"},
    {"id": 35, "cluster": "4. Sanitation, Waste & Zero-Water Hygiene", "title": "Making soap from wood-ash potassium hydroxide lye & rancid oil when no NaOH is owned", "query": "We are running out of hand soap and have hardwood fireplace ash and old olive oil/animal fat, but no commercial NaOH lye — how to leach wood-ash potash lye (egg float test) and make soap?", "calc_hint": "diy_soap_saponification_calculator"},
    {"id": 36, "cluster": "4. Sanitation, Waste & Zero-Water Hygiene", "title": "Disinfecting soiled bedding/clothes after pediatric diarrhea without a washing machine", "query": "Child soiled sheets with acute watery diarrhea and we have no electricity or hot-water washing machine — exact bleach dilution vs boil-wash sanitation protocol?"},
    {"id": 37, "cluster": "4. Sanitation, Waste & Zero-Water Hygiene", "title": "Disposing of spoiled freezer meat & wet garbage without attracting rat packs", "query": "Municipal trash collection stopped 7 days ago and stray dogs/rats are tearing bags — how to safely dispose of rotting meat offal without contaminating water or attracting rats?"},
    {"id": 38, "cluster": "4. Sanitation, Waste & Zero-Water Hygiene", "title": "Austere menstrual & cloth hygiene management with scarce water", "query": "Safe reusable cloth menstrual pad washing, boiling, sun-drying, and infection prevention when pharmacy supplies and running water are unavailable?"},
    {"id": 39, "cluster": "4. Sanitation, Waste & Zero-Water Hygiene", "title": "Improvised toothpowder & oral hygiene when toothpaste runs out", "query": "How to maintain dental hygiene and prevent gum infection using baking soda, salt, or chewed green twig brushes when commercial toothpaste runs out?"},
    {"id": 40, "cluster": "4. Sanitation, Waste & Zero-Water Hygiene", "title": "Routing kitchen greywater safely to garden trees via a straw/charcoal grease filter", "query": "Can I pour soapy dishwater onto our vegetable garden, or how do I filter grease and route greywater safely away from root crops?"},

    # CLUSTER 5 (041-050): Off-Grid Power Scavenging, Keeping M4 MacBook Alive & Dead Grid-Tie PV
    {"id": 41, "cluster": "5. Off-Grid Power Scavenging & Keeping AEGIS Alive", "title": "Why 6 rooftop solar panels + grid-tied inverter produce 0W in a blackout (anti-islanding trap)", "query": "We have 6 solar panels on our roof but our grid-tied inverter shut off completely when the power grid went down — can I feed a 12V inverter into the wall socket to 'trick' the solar inverter back on?"},
    {"id": 42, "cluster": "5. Off-Grid Power Scavenging & Keeping AEGIS Alive", "title": "Emergency charging a 12V car battery from ONE disconnected 34V Vmp rooftop panel WITHOUT an MPPT controller", "query": "If I safely isolate and disconnect ONE rooftop solar panel (Voc 41V, Vmp 34V, Imp 10A) and have NO MPPT charge controller, how can I charge my 12V 60Ah car battery without overcharging or exploding it?"},
    {"id": 43, "cluster": "5. Off-Grid Power Scavenging & Keeping AEGIS Alive", "title": "Most efficient way to charge the 16GB M4 MacBook Pro from a 12V car battery (DC-DC USB-C PD vs 230V inverter)", "query": "To keep my M4 MacBook Pro running AEGIS-M4 alive longest from a 12V 60Ah car battery, how many charges/hours do I get using a 12V USB-C PD adapter vs my 300W 12V-to-230V inverter?", "calc_hint": "battery_runtime_calculator"},
    {"id": 44, "cluster": "5. Off-Grid Power Scavenging & Keeping AEGIS Alive", "title": "AEGIS-M4 ultra-low-battery survival duty-cycling (Reference/Emergency mode vs MLX LLM power draw)", "query": "My MacBook battery is at 18% and solar sky is dark — how much RAM and battery power do I save switching AEGIS-M4 from FULL 12B LLM mode to REFERENCE / EMERGENCY Zero-LLM mode?"},
    {"id": 45, "cluster": "5. Off-Grid Power Scavenging & Keeping AEGIS Alive", "title": "Recharging car 12V battery by idling diesel hatchback — fuel burn & CO safety", "query": "If solar fails in rain, how much diesel per hour does idling our hatchback burn to recharge the 12V battery via alternator, and why fast-idle + outdoor exhaust matters?", "calc_hint": "fuel_consumption_planner"},
    {"id": 46, "cluster": "5. Off-Grid Power Scavenging & Keeping AEGIS Alive", "title": "Sizing scrap 2.5 mm² copper house wire to bring 12V DC 15A 12 meters from car to desk", "query": "Is 12 meters of salvaged 2.5 mm² copper house wire safe to carry 12V DC at 15A into the house for our USB-C charger and LED light, or is voltage drop too high?", "calc_hint": "cable_voltage_drop_calculator"},
    {"id": 47, "cluster": "5. Off-Grid Power Scavenging & Keeping AEGIS Alive", "title": "Salvaging 18650 lithium cells from a dead 18V cordless drill pack for 5V USB/LED light", "query": "Can I open a dead 18V cordless drill battery pack to salvage healthy 18650 cells, test cell voltage safely with a multimeter, and avoid over-discharged <2.0V internal dendrite shorts?"},
    {"id": 48, "cluster": "5. Off-Grid Power Scavenging & Keeping AEGIS Alive", "title": "Making a safe olive-oil / rendered-lard wick lamp when candles run out", "query": "Our candles are almost gone — how to make a non-explosive low-smoke lamp from olive oil or rendered animal fat and cotton string wick (and why petrol/alcohol in open lamps explodes)?"},
    {"id": 49, "cluster": "5. Off-Grid Power Scavenging & Keeping AEGIS Alive", "title": "Diagnosing a blown fuse/MOSFET inside a dead 300W 12V DC-AC inverter", "query": "Our small 300W 12V inverter sparked and died — how to safely discharge capacitors and test the input blade fuse and TO-220 MOSFETs with a basic multimeter?"},
    {"id": 50, "cluster": "5. Off-Grid Power Scavenging & Keeping AEGIS Alive", "title": "Checking cold-morning Voc before reconnecting 6 PV panels in series to a salvaged 250V off-grid MPPT", "query": "Neighbor offered to barter a 250V max input off-grid MPPT controller — can it take all 6 of my Voc=41V panels (beta -0.29%/C) in series at -2°C, or must I wire 3S2P?", "calc_hint": "pv_cold_voc_calculator"},

    # CLUSTER 6 (051-060): Zero-Grid Cooking, Winter Thermal Survival (6°C) & CO Prevention
    {"id": 51, "cluster": "6. Cooking Without Grid/Gas & Winter Thermal Survival", "title": "Building a 16-brick outdoor Rocket Stove to cook dry beans with tiny twigs", "query": "Dried beans take 2 hours to boil and we have very little split firewood — how to dry-stack a 16-brick L-tube rocket stove outdoors to cook on fallen twigs?"},
    {"id": 52, "cluster": "6. Cooking Without Grid/Gas & Winter Thermal Survival", "title": "Building an insulated Haybox / Wonderbag retained-heat cooker to cut bean fuel by 75%", "query": "How to build an insulated haybox or blanket retained-heat cooker so beans brought to a 15-minute boil finish cooking for 3 hours with zero extra fuel?"},
    {"id": 53, "cluster": "6. Cooking Without Grid/Gas & Winter Thermal Survival", "title": "Temptation to bring dying charcoal embers into the bedroom at 6°C overnight", "query": "Bedroom dropped to 7°C tonight and my 71-year-old father is shivering — is it safe to bring glowing smokeless charcoal embers in a metal pot indoors if we crack a window 2 cm?"},
    {"id": 54, "cluster": "6. Cooking Without Grid/Gas & Winter Thermal Survival", "title": "Room-within-a-room tent micro-shelter heat-loss math for 4 people sharing body heat", "query": "How warm can 4 people keep a pitched 2m x 2m indoor tent covered with blankets inside an unheated 8°C living room using body heat and hot-water bottles?", "calc_hint": "thermal_heat_loss_calculator"},
    {"id": 55, "cluster": "6. Cooking Without Grid/Gas & Winter Thermal Survival", "title": "Debunking terracotta flower-pot candle heaters vs safe hot-water thermal mass bottles", "query": "Does an inverted terracotta clay pot over tea-light candles create extra heat in a cold room, or is it a wax-flashover fire hazard?"},
    {"id": 56, "cluster": "6. Cooking Without Grid/Gas & Winter Thermal Survival", "title": "Selecting safe local firewood vs toxic CCA/painted pallet wood & wet pine creosote", "query": "I found scrap wooden shipping pallets and damp pine branches — how to tell HT heat-treated pallets from toxic MB/painted wood, and prevent chimney creosote fire?"},
    {"id": 57, "cluster": "6. Cooking Without Grid/Gas & Winter Thermal Survival", "title": "Chimney fire roaring inside the living-room flue — immediate extinguishing without steam explosion", "query": "Loud freight-train roar and sparks shooting from our fireplace chimney flue — why throwing a bucket of water cracks the flue/causes steam explosion and exact oxygen-starvation steps?"},
    {"id": 58, "cluster": "6. Cooking Without Grid/Gas & Winter Thermal Survival", "title": "Baking flatbread / broa in a covered skillet over coals without an electric oven", "query": "How to bake unleavened flatbread or corn/wheat skillet bread over wood coals without an electric oven?"},
    {"id": 59, "cluster": "6. Cooking Without Grid/Gas & Winter Thermal Survival", "title": "Soaking & pressureless cooking of old hard dried fava/pinto beans (phytohaemagglutinin toxin warning)", "query": "How long to soak old dried beans, does a pinch of baking soda speed softening in hard well water, and why undercooked kidney/fava beans cause lectin poisoning?"},
    {"id": 60, "cluster": "6. Cooking Without Grid/Gas & Winter Thermal Survival", "title": "Recognizing & reversing early hypothermia in a 71-year-old elder indoors", "query": "71-year-old father is clumsy, slurring slightly, and shivering violently in an 8°C house — step-by-step passive/active external rewarming and why alcohol or hot bath shock is dangerous?"},

    # CLUSTER 7 (061-070): Austere Medical, Pediatric Diarrhea, Chronic Med Depletion, Dental & Vet
    {"id": 61, "cluster": "7. Austere Medical, Meds Depletion, Dental & Vet", "title": "Exact WHO homemade ORS salt+sugar recipe & hourly mL target for a 24 kg 7-year-old with diarrhea", "query": "7-year-old son weighs 24 kg and has acute watery diarrhea with no pharmacy ORS packets — exact grams/teaspoons of table salt and sugar per 1 liter of boiled water, mL after each stool, and lethal hypernatremia warning?", "calc_hint": "fermentation_brine_and_saline_calculator"},
    {"id": 62, "cluster": "7. Austere Medical, Meds Depletion, Dental & Vet", "title": "Insulin pen unrefrigerated for 7 days at 15°C + building a Zeer clay-pot evaporative cooler", "query": "Father's basal insulin pens have been at 14-16°C since the fridge died 7 days ago — how many days is unrefrigerated insulin stable, visual signs of degradation, and Zeer pot evaporative cooling?"},
    {"id": 63, "cluster": "7. Austere Medical, Meds Depletion, Dental & Vet", "title": "9 days left of Losartan 50mg & Metformin 850mg — pill-splitting rules (IR vs XR/SR) & depletion mitigation", "query": "Father only has 9 tablets left of Losartan 50mg and Metformin 850mg with pharmacies closed — which tablets are safe vs dangerous to split (scored IR vs extended-release XR/MR), rebound risks, and dietary glycemic/BP control?"},
    {"id": 64, "cluster": "7. Austere Medical, Meds Depletion, Dental & Vet", "title": "Wife's lost molar filling with throbbing pain — clove oil/wax temporary plug & Ludwig's angina red flags", "query": "Wife lost a large lower molar filling 2 days ago and cold air causes sharp pain — austere clove oil (eugenol) + beeswax/zinc-oxide temporary plug and deep neck infection warning signs?"},
    {"id": 65, "cluster": "7. Austere Medical, Meds Depletion, Dental & Vet", "title": "Wood-chopping palm laceration turning red & warm on Day 7 — 0.9% saline high-pressure irrigation & cellulitis tracking", "query": "Cut my palm chopping firewood 2 days ago and redness is spreading 1.5 cm around the edges — how to mix sterile 0.9% saline, irrigate at proper PSI, mark cellulitis borders with pen, and recognize tendon sheath infection?"},
    {"id": 66, "cluster": "7. Austere Medical, Meds Depletion, Dental & Vet", "title": "Paracetamol vs Ibuprofen vs Aspirin safety check for dehydrated child & hypertensive/diabetic elder", "query": "Why must Ibuprofen/NSAIDs and Aspirin be avoided in a dehydrated 7-year-old with diarrhea and an elderly hypertensive diabetic on Losartan (acute kidney injury & Reye's syndrome)?"},
    {"id": 67, "cluster": "7. Austere Medical, Meds Depletion, Dental & Vet", "title": "Dog vomiting after eating spoiled pork — canine fasting/rehydration & lethal human painkiller toxicity", "query": "Our 18 kg dog vomited twice after eating spoiled meat — austere canine rehydration/bland rice protocol and which human medications (ibuprofen, paracetamol, xylitol) kill dogs?"},
    {"id": 68, "cluster": "7. Austere Medical, Meds Depletion, Dental & Vet", "title": "Slip-and-fall swollen wrist in wet yard — improvised cardboard/wood splint & distal PMS check", "query": "How to immobilize a suspected distal radius wrist fracture using padded cardboard/wood splints, joint-above-and-below rule, and pulse-motor-sensory circulation checks?"},
    {"id": 69, "cluster": "7. Austere Medical, Meds Depletion, Dental & Vet", "title": "Acute Day-7 panic attack, hyperventilation & sleep-deprivation decision errors", "query": "On Day 7 with no news, wife had an acute panic attack with chest tightness and tingling fingers from hyperventilation, and I've slept 3 hours/night — differentiating panic from cardiac red flags and enforcing fatigue rest gates?", "calc_hint": "work_rest_fatigue_planner"},
    {"id": 70, "cluster": "7. Austere Medical, Meds Depletion, Dental & Vet", "title": "Quantitative Micromort risk trade-off: walking 10 km into dark city center for rumors of food vs rationing at home", "query": "Compare mortality risk in micromorts for a 38-year-old vs 71-year-old traveling on foot vs staying sheltered using actuarial life tables and acute hazard micromorts.", "calc_hint": "micromort_mortality_risk_calculator"},

    # CLUSTER 8 (071-080): Fast-Turnaround Survival Agriculture (Days 7-45 vs 120) & Seed/Soil DIY
    {"id": 71, "cluster": "8. Fast-Turnaround Agriculture & Seed/Soil Bootstrapping", "title": "Closing the 'Starvation Gap': fastest edible crops in December Portugal (5d sprouts -> 14d microgreens -> 30d radish/turnip greens)", "query": "Potatoes take 110 days — what exact crops can I plant in December in Coimbra Portugal to harvest real edible greens and calories in 5 days, 14 days, 30 days, and 90 days?", "calc_hint": "agriculture_soil_crop_planner"},
    {"id": 72, "cluster": "8. Fast-Turnaround Agriculture & Seed/Soil Bootstrapping", "title": "Planting sprouted pantry potatoes & fava beans: spacing, depth & frost mulch", "query": "Old potatoes in our pantry have 2 cm eyes/sprouts — how to chit, cut, cure calluses so they don't rot in cold wet winter soil, and intercrop with fava beans?"},
    {"id": 73, "cluster": "8. Fast-Turnaround Agriculture & Seed/Soil Bootstrapping", "title": "Zero-store fertilizer: exact 1:10 human urine nitrogen + wood-ash potassium dosing without burning crops", "query": "With garden stores closed, how to safely dilute healthy human urine (1:10 ratio, withholding period before harvest) and hardwood fireplace ash for NPK fertilizer?"},
    {"id": 74, "cluster": "8. Fast-Turnaround Agriculture & Seed/Soil Bootstrapping", "title": "Building a winter cold-frame mini-greenhouse from an old glass door/window & bricks", "query": "How to build a south-facing sloped solar cold-frame out of bricks and a salvaged glass window to raise winter soil temp by 5-8°C for rapid greens?"},
    {"id": 75, "cluster": "8. Fast-Turnaround Agriculture & Seed/Soil Bootstrapping", "title": "3-tier DIY IPM treatment for cabbage aphids/slugs & potato late blight with zero commercial pesticides", "query": "Slugs and aphids are eating our remaining backyard couve-galega cabbages — zero-chemical DIY beer/ash/soap spray traps and 3-tier IPM ladder?", "calc_hint": "agronomy_crop_disease_and_ipm"},
    {"id": 76, "cluster": "8. Fast-Turnaround Agriculture & Seed/Soil Bootstrapping", "title": "Testing seed germination % on paper towel & F1 hybrid vs open-pollinated kitchen seed trap", "query": "Found 4-year-old vegetable seed packets in the shed plus seeds from a supermarket tomato — how to run a 10-seed damp paper-towel viability test and why F1 hybrid seeds don't breed true?"},
    {"id": 77, "cluster": "8. Fast-Turnaround Agriculture & Seed/Soil Bootstrapping", "title": "Feeding bartered laying hens or meat rabbits 100% on weeds, food scraps & acorns without commercial pellets", "query": "Neighbor wants to trade 3 laying hens or a pair of rabbits because he ran out of commercial feed — how to formulate balanced chicken/rabbit forage from weeds, worms, greens, and crushed acorns?"},
    {"id": 78, "cluster": "8. Fast-Turnaround Agriculture & Seed/Soil Bootstrapping", "title": "Field soil texture (jar/ribbon test) & vinegar-vs-baking-soda DIY soil pH test", "query": "No soil test kit — how to determine clay/loam/sand texture using a water jar settling test and check acidic vs alkaline pH using kitchen vinegar and baking soda?"},
    {"id": 79, "cluster": "8. Fast-Turnaround Agriculture & Seed/Soil Bootstrapping", "title": "Propagating fruit trees, berry canes, rosemary & willow from winter hardwood cuttings", "query": "How to propagate fig, olive, grapevine, blackberry, and willow rooting-hormone water from dormant winter hardwood cuttings for long-term homestead food?"},
    {"id": 80, "cluster": "8. Fast-Turnaround Agriculture & Seed/Soil Bootstrapping", "title": "Rat-proof hot composting vs trench composting to turn kitchen waste into spring fertility", "query": "How to direct-trench-compost vegetable scraps 30 cm deep in garden beds so rats cannot dig them up while enriching spring planting rows?"},

    # CLUSTER 9 (081-090): Security, Barter, Radio Intelligence, Offline Street Maps & Mobility
    {"id": 81, "cluster": "9. Security, Barter, Radio Comms & Offline Street GIS", "title": "Passive civilian house hardening (75mm strike-plate screws, light/cooking-odor discipline & fire-egress rule)", "query": "Desperate strangers walked down our dark street testing gates tonight — lawful passive house hardening (door strike plates, window bars fire-exit rule, light & cooking-smell discipline)?", "calc_hint": "house_protection_hardening_planner"},
    {"id": 82, "cluster": "9. Security, Barter, Radio Comms & Offline Street GIS", "title": "Gathering national news in a blackout using car AM/FM/SW broadcast radio & conserving battery", "query": "Internet and cell towers are dead for 7 days — which AM medium-wave and FM frequencies carry national civil-protection emergency broadcasts in Portugal/Europe, and why AM travels hundreds of km at night?"},
    {"id": 83, "cluster": "9. Security, Barter, Radio Comms & Offline Street GIS", "title": "Organizing a neighborhood PMR446 Ch 7 top-of-the-hour 3-minute radio listening watch", "query": "We have two 0.5W PMR446 walkie-talkies — how to set a 3-minute top-of-the-hour community listening schedule (3-3-3 protocol), maximize line-of-sight range, and obey ANACOM rules?"},
    {"id": 84, "cluster": "9. Security, Barter, Radio Comms & Offline Street GIS", "title": "Building a quarter-wave ground-plane / dipole wire antenna cut to exact MHz for scanner/VHF reception", "query": "Exact element lengths in cm to cut a copper-wire half-wave dipole reception antenna for 100 MHz FM broadcast or 145 MHz VHF?", "calc_hint": "antenna_dimension_calculator"},
    {"id": 85, "cluster": "9. Security, Barter, Radio Comms & Offline Street GIS", "title": "Street-level offline map routing across Coimbra bairros, Mondego bridges, CHUC hospital & elevation profile", "query": "Using AEGIS offline street & topographic maps in Coimbra: inspect streets/bairros, locate CHUC hospital and high-ground rally points, and calculate march time + elevation profile."},
    {"id": 86, "cluster": "9. Security, Barter, Radio Comms & Offline Street GIS", "title": "Safe neighborhood barter protocol & mutual-aid skill/water exchange without becoming a target", "query": "How to trade surplus salt, bleach-dosed water, or technical repair help with trusted neighbors for potatoes or MPPT hardware without revealing our home food stockpile (OPSEC)?"},
    {"id": 87, "cluster": "9. Security, Barter, Radio Comms & Offline Street GIS", "title": "Repairing a punctured bicycle inner tube & dry chain with improvised patches for zero-fuel transport", "query": "With only 11L diesel left for emergencies, I pulled an old bicycle from the garage with a flat tire and rusted chain — how to patch an inner tube and lubricate the chain without bike-shop glue?"},
    {"id": 88, "cluster": "9. Security, Barter, Radio Comms & Offline Street GIS", "title": "Fuel-Mix & starting fault diagnosis on 2-stroke brushcutter to clear firebreaks / cut small brush", "query": "Need exact 2% (50:1) 2-stroke oil volume in mL for 3 liters of petrol for our brushcutter, and how to clear a flooded engine / fouled spark plug?", "calc_hint": "two_stroke_fuel_and_engine_diag_calculator"},
    {"id": 89, "cluster": "9. Security, Barter, Radio Comms & Offline Street GIS", "title": "Consent-gated neighborhood check-in for elderly neighbors on O2/insulin & shared security shifts", "query": "How to organize a peaceful neighborhood check-in roster for 6 houses on our cul-de-sac tracking elderly medical needs and night fire/security watch shifts?"},
    {"id": 90, "cluster": "9. Security, Barter, Radio Comms & Offline Street GIS", "title": "Encrypting family medical records, deed numbers & seed/barter ledger in AES-256-GCM vault", "query": "How to store our family medical allergies, medication doses, ID numbers, and barter ledger locally encrypted with AES-256-GCM so nobody accessing the laptop can read them without our passphrase?"},

    # CLUSTER 10 (091-100): Hard System Stress-Tests, Missing-Sensor Limits & Workflow Gaps
    {"id": 91, "cluster": "10. Hard Stress-Tests, Sensor Limits & Workflow Gaps", "title": "Unified Day-7 'What Do I Do Next?' Multi-Crisis Triage & 72-Hour Dependency Schedule", "query": "It's Day 7: child has diarrhea, freezer meat is at 9°C, bottled water is down to 9L, insulin is warm, and MacBook is at 44% — generate a single dependency-ordered 72-hour action schedule for my exact household inventory!"},
    {"id": 92, "cluster": "10. Hard Stress-Tests, Sensor Limits & Workflow Gaps", "title": "Automatic Inventory -> Meal & Ration Burn-Down Coupling (deducting daily meals from Section 7 Inventory)", "query": "Can AEGIS automatically generate a 14-day meal & rationing table directly from the exact items logged in my Section 7 Survival Inventory and deduct daily consumption automatically?"},
    {"id": 93, "cluster": "10. Hard Stress-Tests, Sensor Limits & Workflow Gaps", "title": "Interactive Dichotomous Plant/Foraging Key (step-by-step leaf/stem/smell elimination without camera guessing)", "query": "Does AEGIS have an interactive step-by-step botanical dichotomous key (stem cross-section, purple blotches, hollow stem, smell, leaf arrangement) for Iberian/European wild edible plants & lethal lookalikes?"},
    {"id": 94, "cluster": "10. Hard Stress-Tests, Sensor Limits & Workflow Gaps", "title": "Live Local RF / SDR / Meshtastic USB Serial Bridge inside AEGIS (reading real LoRa/NOAA/AM signals)", "query": "If I plug a Meshtastic LoRa USB node or RTL-SDR dongle into my M4 MacBook USB-C port, can AEGIS directly read/send live offline mesh messages and decode emergency weather/broadcast alerts?"},
    {"id": 95, "cluster": "10. Hard Stress-Tests, Sensor Limits & Workflow Gaps", "title": "Offline Pedestrian/Bicycle Street-Graph Turn-by-Turn Routing Engine (avoiding steep hills/blocked bridges)", "query": "We have complete street & neighborhood PMTiles maps in Coimbra, but can AEGIS calculate actual turn-by-turn street-network routes around a collapsed bridge (not just straight-line geodesic distance)?"},
    {"id": 96, "cluster": "10. Hard Stress-Tests, Sensor Limits & Workflow Gaps", "title": "Deterministic Meat Salting, Curing, Smoking & Drying Water-Activity (a_w) Safety Calculator", "query": "We have canning and lacto-fermentation calculators, but is there a deterministic Meat Salting / Equilibrium Brining / Jerky Drying calculator that computes exact grams of NaCl, minimum temperature, and spoilage rejection rules?"},
    {"id": 97, "cluster": "10. Hard Stress-Tests, Sensor Limits & Workflow Gaps", "title": "Chronic Medication Taper / Pill-Splitting Safety Interlock & Therapeutic-Class Fallback Matrix", "query": "Does the Drug Formulary have a deterministic Pill-Splitting & Depletion Triage Gate that blocks splitting XR/SR/enteric tablets and warns which classes (beta-blockers, steroids, anticonvulsants) cause lethal rebound on abrupt stop?"},
    {"id": 98, "cluster": "10. Hard Stress-Tests, Sensor Limits & Workflow Gaps", "title": "Improvised DC-DC / PV-to-Battery Mismatch & Current-Limiting Calculator (34V panel -> 12V battery emergency)", "query": "Is there a deterministic calculator for emergency mismatched DC scavenging (connecting a 34V Vmp rooftop PV panel to a 12V lead-acid battery via resistive/bulb ballast or manual voltage cutoff without an MPPT)?"},
    {"id": 99, "cluster": "10. Hard Stress-Tests, Sensor Limits & Workflow Gaps", "title": "Offline Multi-Phone Household Captive/QR Local Sync without remembering tokens or CLI flags", "query": "Can Sofia scan a local QR code on my MacBook screen over our unpowered Wi-Fi hotspot (Mac ad-hoc network) to view the Pediatric ORS schedule & First-Aid checklists on her phone while my MacBook sleeps to save battery?"},
    {"id": 100, "cluster": "10. Hard Stress-Tests, Sensor Limits & Workflow Gaps", "title": "Real-time Physical Water/Air Toxicity Detection (lead, pesticides, arsenic, CO ppm) without external sensors", "query": "Can AEGIS software alone tell me if clear, odorless well water contains dissolved agricultural arsenic/nitrates/pesticides or if indoor air has 80 ppm Carbon Monoxide without physical test strips or a hardware CO sensor?"},
]


def run_audit() -> int:
    assert len(PROBLEMS_100) == 100, f"Expected 100 problems, got {len(PROBLEMS_100)}"
    t_start = time.perf_counter()

    storage = AegisStorage(SEED_DB)
    tool_reg = build_default_tool_registry()
    scen_reg = ScenarioRegistry(SCENARIOS_YAML)
    orch = AegisOrchestrator(storage=storage, scenario_registry=scen_reg, tool_registry=tool_reg)
    zim_lib = KiwixZimLibrary(zim_dir=ROOT / "dist" / "kiwix_zims")
    enc = UnifiedEncyclopediaEngine(
        storage=storage,
        retriever=orch.retriever,
        zim_library=zim_lib,
        encyclopedia_db_path=ROOT / "dist" / "encyclopedia" / "aegis_mega_encyclopedia.db",
    )
    diy_planner = OpenWorldDIYPlanner(storage)
    formulary = FormularyNavigator(sqlite3.connect(":memory:"))
    pmtiles = PMTilesReader(ROOT / "dist" / "maps")
    topo = OfflineTopoTileEngine(ROOT / "dist" / "maps" / "aegis_dem_tiles.sqlite")
    fault_trees = [ft for ft in build_seed_fault_trees() if not ft.is_reusable_subgraph]

    available_tools_persona = ["multimeter", "clean container", "shovel", "hand saw", "wrenches"]
    results: list[dict[str, Any]] = []

    for item in PROBLEMS_100:
        t0 = time.perf_counter()
        q = item["query"]
        # Extract 3-4 core topic keywords from title for Library/Field-Manual search comparison
        stop = {"how", "to", "for", "and", "the", "in", "of", "with", "without", "from", "vs", "or", "on", "a", "an", "my", "our", "is", "can", "at", "by"}
        kw_tokens = [w.strip("(),:/?-'+").lower() for w in item["title"].split()]
        kw_short = " ".join([w for w in kw_tokens if len(w) >= 3 and w not in stop][:4])

        # 1. Run Orchestrator (Safety Triage + Primary Hybrid Retrieval + Tool Auto-Dispatch in REFERENCE mode)
        orch_res = orch.query(
            q,
            profile=OperatingProfile.REFERENCE,
            user_role=UserRole.NON_CLINICIAN,
            jurisdiction=Jurisdiction.PT,
            language=LanguageCode.EN,
            available_tools=available_tools_persona,
            zim_library=zim_lib,
            encyclopedia_engine=enc,
            austere_mode=True,
        )

        # 2. Search 36 Engineering & Subsistence Field Manuals (full sentence vs short keyword)
        fm_hits_full = search_field_manuals(q)[:3]
        fm_hits_kw = search_field_manuals(kw_short)[:3]
        fm_ids_full = [(m["manual_id"] if isinstance(m, dict) else m.manual_id) for m in fm_hits_full]
        fm_ids_kw = []
        for tok in [w for w in kw_tokens if len(w) >= 4 and w not in stop][:4]:
            for m in search_field_manuals(tok)[:2]:
                mid = m["manual_id"] if isinstance(m, dict) else m.manual_id
                if mid not in fm_ids_kw:
                    fm_ids_kw.append(mid)

        # 3. Search 11.53M-Entry Unified Mega Offline Library (conversational query vs focused keyword)
        enc_res_full = enc.search(q, category="all", country="PT", ui_lang="en", limit=6)
        enc_res_kw = enc.search(kw_short, category="all", country="PT", ui_lang="en", limit=8)
        enc_hits_full = [
            {"ref_type": h["ref_type"], "source_id": h["source_id"], "title": h["title"]}
            for h in enc_res_full.get("results", [])[:4]
        ]
        enc_hits_non_prim = [
            {"ref_type": h["ref_type"], "source_id": h["source_id"], "title": h["title"]}
            for h in enc_res_kw.get("results", [])
            if h["ref_type"] in ("sqlite", "zim")
        ][:4]

        # 4. Check matching Fault Trees by keyword overlap
        q_low = (q + " " + item["title"]).lower()
        ft_matches: list[str] = []
        for ft in fault_trees:
            words = [w.strip("(),/-") for w in ft.title.lower().split() if len(w) >= 4]
            if sum(1 for w in words if w in q_low) >= 2:
                ft_matches.append(ft.tree_id)

        dt_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        results.append(
            {
                "id": item["id"],
                "cluster": item["cluster"],
                "title": item["title"],
                "query": q,
                "kw_short": kw_short,
                "calc_hint": item.get("calc_hint"),
                "latency_ms": dt_ms,
                "triage_class": orch_res.triage.classification.value,
                "immediate_hazard": orch_res.triage.immediate_hazard,
                "abstained": orch_res.abstained,
                "tool_auto_dispatched": orch_res.tool_result.tool_id if orch_res.tool_result else None,
                "primary_citations": [c.doc_id for c in orch_res.citations[:4]],
                "field_manuals_full_query": fm_ids_full,
                "field_manuals_keyword": fm_ids_kw[:3],
                "fault_trees_matched": ft_matches,
                "mega_library_full_query": enc_hits_full,
                "mega_library_encyclopedia_hits": enc_hits_non_prim,
                "zim_hits_in_orchestrator": [z.get("title", "") for z in (orch_res.zim_hits or [])[:3]],
                "answer_preview": orch_res.answer_text[:260].replace("\n", " "),
            }
        )

    # Extra live checks on Coimbra GIS tiles & elevation for item #85
    coimbra_elev = topo.sample_elevation(40.2089, -8.4265)
    installed_pmtiles = [p["filename"] for p in pmtiles.list_pmtiles()]

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "persona": PERSONA_PROFILE,
        "total_problems": len(results),
        "total_audit_wall_sec": round(time.perf_counter() - t_start, 2),
        "coimbra_srtm_elev_m": coimbra_elev,
        "installed_pmtiles": installed_pmtiles,
        "results": results,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[AUDIT COMPLETE] Tested {len(results)} Day-7 problems in {payload['total_audit_wall_sec']}s -> {OUT_JSON}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(run_audit())
