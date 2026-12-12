#!/usr/bin/env python3
"""AEGIS-M4 v5.6 Surgical Zero-Rescue A100 Dataset Expansion Engine (~2,402 -> ~4,550 SFT / ~4,150 DPO).

Executes the 4-front v5.6 expansion on Google Colab NVIDIA A100 (100% Apache-2.0 Dual-Giant `vLLM` pipeline):
  1. Levels all 24 Survival & Engineering Domains to ~190+ SFT examples each (closing D14, D16, D08, D01, D23, D12 gaps).
  2. Injects +186 live-executed deterministic calculator SFT + 186 DPO records (`62 -> 248` worked tool records across all 31 calculators).
  3. Triples 2-turn interactive diagnostic & missing-tool/safety-pushback conversations (`330 -> ~1,100+` multi-turn dialogues).
  4. Enforces native "Zero External Rescue / Total Grid-Down Self-Reliance" at the Gemma-4-31B Teacher + Qwen3-32B Critic source,
     pairing cross-domain corroborating `atomic_evidence` manuals for compound cascading emergencies with zero persona collisions.

Outputs incremental checkpoints + `dist/checkpoints/aegis_v56_raw_generated.jsonl` ready for forensic curation.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from cloud_pipeline.training.apache2_vllm_distiller import (
    _OFFLINE_VIOLATION_RE,
    generate_apache2_vllm_distillation_records,
)
from cloud_pipeline.training.generate_distillation_dataset import (
    ALL_7_HORIZONS,
    ALL_12_ENVIRONMENTS,
    ALL_24_DOMAINS,
    SEED_DB,
    ShingleDeduplicator,
    _FORBIDDEN_LOOPHOLE_RE,
    _INTERLEAVED_CAPS_RE,
    _NOISE_RE,
    _RUNNING_HEADER_SCRUB_RE,
    _load_heldout_benchmark_questions,
    _make_dpo_record,
    _make_sft_record,
    load_valid_doc_ids,
    verify_citations_exist,
)
from cloud_pipeline.training.worked_calculator_expansion_v56 import (
    build_expanded_worked_calculator_v56_records,
)
from scripts.curate_and_repair_v53_dataset import (
    D08_HOSP_IV_RE,
    D14_VACCINE_WAREHOUSE_RE,
    D16_US_ONLY_RE,
    D23_ENTERPRISE_PR_RE,
    GLOBAL_ACADEMIC_RIG_RE,
    HARD_AUTHORITY_DEFLECT_OR_OFFLOCALE_RE,
)

# Clear air-gap env flags set as an import side-effect by `edge_runtime.inference.mlx_engine`
# so spawned `vLLM` EngineCore workers in the cloud pipeline have normal Hugging Face Hub access.
os.environ.pop("HF_HUB_OFFLINE", None)
os.environ.pop("TRANSFORMERS_OFFLINE", None)

TRAIN_DIR = ROOT / "dist" / "training"
DEFAULT_CKPT = ROOT / "dist" / "checkpoints" / "aegis_v56_expansion_ckpt.jsonl"
DEFAULT_RAW_OUT = ROOT / "dist" / "checkpoints" / "aegis_v56_new_records_bundle.json"

# Cross-domain dependency graph for realistic compound emergency & multi-manual corroboration
DOMAIN_PARTNER_MAP: dict[str, list[str]] = {
    "D01": ["D03", "D18", "D07", "D02"],
    "D02": ["D07", "D13", "D04", "D19"],
    "D03": ["D18", "D01", "D20", "D11"],
    "D04": ["D05", "D02", "D14", "D22"],
    "D05": ["D04", "D14", "D06", "D19"],
    "D06": ["D02", "D05", "D04", "D13"],
    "D07": ["D08", "D02", "D17", "D21"],
    "D08": ["D07", "D14", "D02", "D04"],
    "D09": ["D10", "D12", "D14", "D13"],
    "D10": ["D09", "D14", "D12", "D16"],
    "D11": ["D20", "D13", "D03", "D12"],
    "D12": ["D09", "D13", "D11", "D18"],
    "D13": ["D02", "D09", "D11", "D20"],
    "D14": ["D09", "D10", "D08", "D05"],
    "D15": ["D17", "D16", "D01", "D24"],
    "D16": ["D09", "D15", "D24", "D23"],
    "D17": ["D15", "D07", "D02", "D03"],
    "D18": ["D03", "D01", "D07", "D19"],
    "D19": ["D02", "D18", "D11", "D03"],
    "D20": ["D03", "D11", "D13", "D01"],
    "D21": ["D01", "D07", "D24", "D22"],
    "D22": ["D04", "D02", "D09", "D24"],
    "D23": ["D09", "D16", "D22", "D10"],
    "D24": ["D02", "D01", "D16", "D22"],
}

# Domain-safe environments (guarantees 0 persona-domain collisions!)
DOMAIN_SAFE_ENVS: dict[str, list[str]] = {
    "D01": ["urban_apartment", "suburban_home", "rural_house_farm", "flooded_damaged_building", "coastal"],
    "D02": ["rural_house_farm", "suburban_home", "flooded_damaged_building", "temporary_shelter", "prolonged_outage_area"],
    "D03": ["suburban_home", "rural_house_farm", "remote_cabin", "extreme_cold_heat", "flooded_damaged_building"],
    "D04": ["urban_apartment", "suburban_home", "rural_house_farm", "temporary_shelter", "prolonged_outage_area"],
    "D05": ["rural_house_farm", "suburban_home", "remote_cabin", "prolonged_outage_area", "industrial_agricultural"],
    "D06": ["rural_house_farm", "industrial_agricultural", "remote_cabin", "extreme_cold_heat", "coastal"],
    "D07": ["rural_house_farm", "remote_cabin", "suburban_home", "forest_mountain_wilderness", "flooded_damaged_building"],
    "D08": ["rural_house_farm", "suburban_home", "remote_cabin", "prolonged_outage_area", "temporary_shelter"],
    "D09": ["rural_house_farm", "remote_cabin", "suburban_home", "industrial_agricultural", "prolonged_outage_area"],
    "D10": ["vehicle_mobile_workshop", "rural_house_farm", "suburban_home", "industrial_agricultural", "prolonged_outage_area"],
    "D11": ["vehicle_mobile_workshop", "industrial_agricultural", "rural_house_farm", "remote_cabin"],
    "D12": ["vehicle_mobile_workshop", "rural_house_farm", "industrial_agricultural", "remote_cabin", "prolonged_outage_area"],
    "D13": ["rural_house_farm", "industrial_agricultural", "remote_cabin", "prolonged_outage_area"],
    "D14": ["rural_house_farm", "suburban_home", "industrial_agricultural", "prolonged_outage_area", "extreme_cold_heat"],
    "D15": ["forest_mountain_wilderness", "coastal", "remote_cabin", "rural_house_farm"],
    "D16": ["remote_cabin", "rural_house_farm", "coastal", "prolonged_outage_area", "temporary_shelter"],
    "D17": ["forest_mountain_wilderness", "coastal", "extreme_cold_heat", "remote_cabin"],
    "D18": ["urban_apartment", "suburban_home", "rural_house_farm", "flooded_damaged_building", "industrial_agricultural"],
    "D19": ["rural_house_farm", "industrial_agricultural", "vehicle_mobile_workshop", "remote_cabin"],
    "D20": ["rural_house_farm", "industrial_agricultural", "flooded_damaged_building", "vehicle_mobile_workshop"],
    "D21": ["temporary_shelter", "prolonged_outage_area", "suburban_home", "rural_house_farm", "remote_cabin"],
    "D22": ["rural_house_farm", "suburban_home", "prolonged_outage_area", "temporary_shelter", "remote_cabin"],
    "D23": ["suburban_home", "rural_house_farm", "prolonged_outage_area", "remote_cabin"],
    "D24": ["prolonged_outage_area", "temporary_shelter", "rural_house_farm", "coastal"],
}

# Domain-safe operational contexts (zero stock cliches, zero cross-domain collisions)
DOMAIN_SAFE_CONTEXTS: dict[str, list[str]] = {
    "D01": [
        "Isolated family dwelling during total telecom and grid blackout with zero civil-protection dispatch.",
        "Ground-floor semi-detached house in central Portugal after seismic tremor with gas and water mains suspect.",
        "Coastal parish cut off by washed-out bridge during severe Atlantic winter storm.",
        "Multi-generational household managing night evacuation vs shelter-in-place without external alerts.",
    ],
    "D02": [
        "Rural homestead relying on shallow dug well and roof cistern after flood runoff and zero municipal water.",
        "Isolated household lacking laboratory water test strips, relying only on boiling pot, unscented bleach, and sand/cloth pre-filter.",
        "Peri-urban house on day 9 of water-main failure managing greywater separation and dry bucket sanitation.",
        "Small farm gravity-feeding spring water to house and livestock trough under drought turbidity.",
    ],
    "D03": [
        "Stone-and-masonry rural house in northern Portugal facing -5 °C indoor drop with failed central heating.",
        "Storm-damaged tiled roof leaking onto timber ceiling joists with only tarps, battens, and hand tools available.",
        "Sun-baked house during 41 °C Iberian heatwave without air conditioning or grid electricity.",
        "Cracked load-bearing wall inspection after aftershock where occupants must decide which room is safe.",
    ],
    "D04": [
        "Household on day 14 of supply-chain collapse rationing dry staples, canned goods, and 3 L/person/day water.",
        "Off-grid kitchen cooking exclusively with limited butane canisters and outdoor wood rocket stove.",
        "Family managing elderly low-sodium nutrition and toddler caloric hydration without refrigeration.",
        "Post-blackout pantry sorting thawed chest-freezer items and damp grain sacks without a digital probe.",
    ],
    "D05": [
        "Home food-preservation setup with dial-gauge pressure canner at 650 m elevation in interior Portugal.",
        "Low-resource smokehouse, solar dehydrator, and 2.5%–3.5% salt-brine lacto-fermentation crock without electricity.",
        "Cellar curing and dry grain storage defending against moisture condensation, weevils, and mold.",
        "Strict botulism-prevention check on low-acid vegetables, meat jars, and suspect bulging lids.",
    ],
    "D06": [
        "0.5-hectare Mediterranean dryland plot in Alentejo managing drip gravity irrigation, mulch, and clay-loam pH.",
        "Self-sufficient kitchen garden saving open-pollinated heirloom seeds and treating fungal leaf blight without synthetic agrochemicals.",
        "Small orchard and potato/legume rotation balancing compost C:N ratio and late-spring frost protection.",
        "Backyard poultry and small-ruminant forage rationing during prolonged feed-mill shutdown.",
    ],
    "D07": [
        "Lone caregiver managing acute trauma or febrile dehydration at home with basic first-aid kit and zero ambulance service.",
        "Remote rural casualty stabilization 6 hours from any surviving clinic, monitoring vital signs on paper log.",
        "Austere wound irrigation, improvised splinting, burn cooling, and oral rehydration using Boiled water, salt, and sugar.",
        "Household sickbay isolating contagious respiratory or gastrointestinal illness with strict caregiving hygiene.",
    ],
    "D08": [
        "Home medicine cabinet audit during prolonged pharmacy closure with heat-exposed blisters and chronic prescriptions.",
        "Austere dental abscess, lost filling, or veterinary farm-dog toxicity triage with zero dentist or vet reachable.",
        "Strict renal, hepatic, pregnancy, and pediatric contraindication check using local offline formulary sheets.",
        "Chronic medication interruption planning (antihypertensives, inhaled bronchodilators, oral antidiabetics) under scarcity.",
    ],
    "D09": [
        "Off-grid 48 V LiFePO4 + hybrid MPPT solar installation operating as sole household power source.",
        "Emergency 230 V single-phase portable generator integration requiring physical transfer isolation from dead street mains.",
        "DC bus fuse coordination, pre-charge resistor procedure, and critical-load shedding during 5-day overcast spell.",
        "Troubleshooting BMS low-temperature or cell-delta cutoff using basic clamp meter or 12 V test lamp.",
    ],
    "D10": [
        "Bench repair of failed inverter/SMPS power board using soldering iron, salvage donor PCBs, and basic diode/resistance checks.",
        "High-energy DC link capacitor discharge and MOSFET/IGBT gate-driver verification before installing scarce spares.",
        "Replacing swollen electrolytic capacitors, blown bridge rectifiers, or optocoupler feedback parts from salvage.",
        "Pinout and package dissipation verification when exact OEM semiconductor part numbers are unavailable.",
    ],
    "D11": [
        "Farm workshop fabricating structural brackets and repairing broken implements with SMAW stick / FCAW-S flux-core welder.",
        "Oxy-fuel / angle-grinder cutting, thread tapping, bolt grade identification, and corrosion protection with salvaged steel.",
        "Cold mechanical fishplate/bolted repair where cast iron, fuel tanks, or galvanized fumes prohibit hot welding.",
        "Bearing extraction, shaft alignment, and torque preload control without precision machine-shop tooling.",
    ],
    "D12": [
        "Single-cylinder diesel backup generator failing to build oil pressure or hunting under load on stored jerrycan fuel.",
        "Small 2-stroke / 4-stroke chainsaw and water-pump carburetor gum cleanup, spark verification, and compression check.",
        "Diesel utility vehicle air-in-fuel bleeding, clogged water-separator bypass prevention, and 12 V starter-circuit diagnosis.",
        "Electric vehicle 12 V auxiliary bus failure and strict orange high-voltage traction harness lockout.",
    ],
    "D13": [
        "Borehole submersible or surface centrifugal pump losing prime/suction head while lifting water to rooftop tank.",
        "Bladder pressure-tank air pre-charge restoration, pressure-switch contact cleaning, and check-valve troubleshooting.",
        "Tractor or log-splitter hydraulic cylinder leak requiring trapped-pressure bleed and mechanical load blocking first.",
        "Gravity pipeline friction-loss troubleshooting, air-lock purging, and mechanical hand-pump leather/seal maintenance.",
    ],
    "D14": [
        "Chest freezer converted to high-efficiency cold chest on scarce solar power to save meat harvest and temperature-sensitive medicine.",
        "Household refrigerator compressor clicking on PTC start relay / run capacitor fault during summer blackout recovery.",
        "Hydrocarbon R600a / R290 sealed-system flammability precaution, condenser coil airflow restoration, and door-gasket sealing.",
        "Passive evaporative cool-room / root-cellar and phase-change ice-jug thermal buffering during daily inverter shutoff.",
    ],
    "D15": [
        "Paper 1:25,000 topographic map + magnetic baseplate compass overland navigation with dead GNSS/phone.",
        "UTM / MGRS grid coordinate plotting, magnetic declination adjustment in Portugal, and terrain-association route choice.",
        "Night or fog dead-reckoning pace count, handrail contour following, and swollen river-crossing detour calculation.",
        "Offline GPX waypoint verification noting map vintage versus post-fire or post-flood trail washouts.",
    ],
    "D16": [
        "License-free PMR446 UHF handheld net between valley houses using ridge relay point and strict battery duty-cycling.",
        "Receiving national/regional AM/FM civil broadcasts on hand-crank receiver while eliminating local MPPT RF hash.",
        "Building and tuning resonant quarter-wave / dipole wire antenna for VHF/HF amateur transceiver under ANACOM bands.",
        "Offline local Wi-Fi LAN + Meshtastic LoRa 868 MHz text check-in schedule across isolated rural neighbors.",
    ],
    "D17": [
        "Unexpected overnight bivouac in Serra da Estrela wind/rain using natural windbreak, ground insulation, and body-heat conservation.",
        "Coastal or scrubland trekker managing acute heat exhaustion, solar still / seep water collection, and signal mirror markers.",
        "Moving safely across loose scree, wildfire burn scar, or nocturnal boar/viper habitat without rescue helicopter.",
        "Wet-cold hypothermia prevention when fire-lighting tinder is soaked and visibility drops below 30 m.",
    ],
    "D18": [
        "Indoor woodstove / brazier / generator carbon-monoxide prevention and chimney-fire starvation without fire brigade.",
        "Approaching rural eucalyptus/pine wildfire ember defense (shutters, gutters, wool clothing, shelter-in-place trigger).",
        "LPG butane/propane cylinder leak isolation, electrical panel arc fire de-energization, and grease fire smothering.",
        "Flood-damaged shed containing spilled agrochemicals, swollen lithium packs, or broken fibro-cement asbestos sheets.",
    ],
    "D19": [
        "Identifying unmarked workshop solvents, acids, alkalis, and oxidizers to prevent toxic chlorine/chloramine gas mixing.",
        "Preparing traditional slaked-lime mortar, wood-ash lye soap, or waterproof pine-resin pitch with eye/skin protection.",
        "Galvanic corrosion prevention between copper, aluminum, and galvanized steel in rainwater and solar mounts.",
        "Safe storage, secondary containment, and ventilation of degraded gasoline, diesel, kerosene, and lead-acid electrolyte.",
    ],
    "D20": [
        "Moving fallen timber or collapsed masonry beam using lever crib stack, 3:1 rope pulley tackle, and rated shackles.",
        "Selecting high-efficiency knots (figure-eight, bowline, truckers hitch, Prusik) while accounting for knot strength derating.",
        "Vehicle recovery or heavy pump hoisting from well shaft using tripod anchor, sling angle control (<60°), and exclusion zone.",
        "Jacking and cribbing a farm trailer on soft soil without hydraulic floor jack slippage.",
    ],
    "D21": [
        "Preventing fatal technical mistakes caused by 36-hour sleep deprivation during continuous storm/fire watch.",
        "De-escalating acute panic or conflict among exhausted household members rationing water and battery power.",
        "Structured 4-hour work/rest watch rotation, cognitive checklist verification, and child/elderly reassurance routines.",
        "Supporting acute grief, sensory overload, or dementia wandering inside a darkened grid-down home.",
    ],
    "D22": [
        "90-day household burn-rate ledger tracking potable water, kcal, cooking gas, 48 V Wh, and critical spare parts.",
        "FIFO rotation, desiccant/oxygen-absorber sealing, and spare seal/fuse/belt criticality ranking before winter.",
        "Repair-versus-cannibalize decision matrix when two broken appliances share compatible motors, bearings, or cables.",
        "Cold-chain and expiration audit prioritizing which perishable reserves must be preserved, cooked, or rationed today.",
    ],
    "D23": [
        "Restoring corrupted SQLite/Kiwix offline library from SHA-256 verified external SSD on 16 GB laptop running off solar.",
        "Quarantining and scanning untrusted USB thumb drives exchanged with neighbors without internet antivirus updates.",
        "Offline LUKS/FileVault/KeePassXC backup key recovery and paper recovery-seed storage against fire and damp.",
        "Minimizing laptop watt-hour draw (display, Wi-Fi, spotlight indexing, Reference Mode) to stretch 12 V DC charging.",
    ],
    "D24": [
        "Neighborhood of 12 rural houses organizing shared spring-water hauling schedule, latrine siting (>30 m downhill), and hygiene.",
        "Pooling one working diesel generator and 3 solar banks to prioritize life-support medical devices, water pumping, and freezer cold-hold.",
        "Establishing twice-daily bulletin board and PMR446 Ch 8 check-in tree for vulnerable solo elders without phones.",
        "Peaceful tool-lending ledger, skilled-repair roster, and post-storm road/culvert clearance crew safety.",
    ],
}

# 10 concrete sub-scenario angles per domain so repeated primary chunks produce 100% distinct questions!
DOMAIN_SUB_FOCUSES: dict[str, list[str]] = {
    "D01": [
        "Gas smell + cracked masonry utility shutoff order without sparking switches",
        "Nighttime flash-flood rise decision: vertical upstairs refuge vs early foot evacuation",
        "72-hour zero-comms household accountability & missing member search boundary",
        "Triage of 3 simultaneous household hazards (bleeding, live downed wire, stove fire)",
        "Post-quake structural aftershock entry ban vs retrieving essential medication safely",
        "Safe water-heater & cistern isolation before contaminated backflow enters house pipes",
        "Allocating last 400 Wh battery & 15 L water across 4 occupants under 40 °C heat",
        "Vehicle vs on-foot evacuation go/no-go checklist when wildfire smoke blocks valley road",
        "Improvised audible/visual distress & neighbor check-in protocol with dead cell towers",
        "Securing loose rooftop PV panels and courtyard projectiles 30 minutes before gale",
    ],
    "D02": [
        "Turbid floodwater pre-settling + cloth/sand filtration before boiling or chlorination",
        "Distinguishing microbial contamination from fuel/pesticide chemical runoff (boiling ban!)",
        "Exact unscented sodium hypochlorite mg/L dosing + 30-minute contact time + smell residual check",
        "Twin-bucket urine-diverting dry toilet setup with ash/sawdust cover when sewer backs up",
        "Cleaning and shock-disinfecting a slimy 1,000 L rainwater IBC tank blocking sunlight",
        "Siting hand-dug latrine pit >=30 m downhill and >=1.5 m above groundwater table",
        "Pasteurization vs rolling 1-minute boil at altitude when firewood is critically scarce",
        "Improvised gravity ceramic/charcoal drip filter maintenance and cross-contamination prevention",
        "Protecting springhead / shallow well apron against livestock fecal surface runoff",
        "Safe greywater grease-trap infiltration trench for dish/wash water during drought",
    ],
    "D03": [
        "Creating a single micro-climate warm room ('tent-within-a-room') at -4 °C without combustion",
        "Diagnosing diagonal shear cracks vs harmless plaster hairline cracks after tremor",
        "Emergency pitched-roof tarping & batten anchoring without walking on wet fragile tiles",
        "Night-purge cross-ventilation + wet-sheet evaporative shading + exterior shutter reflection at 42 °C",
        "Condensation & black-mold control inside crowded winter shelter room",
        "Safe flue clearance through wall/window for woodstove preventing timber pyrolysis",
        "Ground French-drain trenching around saturating adobe/stone foundation wall",
        "Improvised raised insulated sleeping platform off cold concrete slab (<10 °C conductive loss)",
        "Temporary vertical shore/post load-path rules and why visual inspection alone cannot certify safety",
        "Frost-proofing exposed exterior copper/PEX water pipes using dry insulation & trickle drain",
    ],
    "D04": [
        "4-hour / 4 °C refrigerator-loss discard rule vs safe immediate cooking priority order",
        "Balancing minimum 2,000 kcal/day with renal solute load when drinking water drops <2.5 L/day",
        "Safe outdoor/ventilated butane & wood cooking fuel conservation (haybox retained-heat cooking)",
        "Infant (<12 mo) & frail elder safe hydration/feeding hygiene without electric sterilizer",
        "Inspecting swollen cans, damp flour mycotoxin odor, and pest-damaged legumes for rejection",
        "30-day calorie-dense rationing schedule preventing refeeding or micronutrient collapse",
        "Gluten-free / severe nut-or-dairy allergy cross-contact prevention in shared camp kitchen",
        "Soaking and sprouting dry beans/lentils to slash cooking fuel consumption by 50%",
        "Safe handling and thorough >=74 °C core cooking of backyard poultry/game without probe",
        "Calculating exact household water budget across drinking, dry-staple rehydration, and handwashing",
    ],
    "D05": [
        "Dial-gauge vs weighted-gauge pressure canner altitude adjustment above 305 m (1,000 ft)",
        "Hard abstention against water-bath canning low-acid vegetables, meats, beans, or fish (pH > 4.6)",
        "Dry-salting & curing pork/fish: salt-to-weight %, cold temperature window, and spoilage signs",
        "Submerged vegetable lacto-fermentation at 2.5% salt by weight: kahm yeast vs toxic mold rejection",
        "Solar/wood-heat thin-slice dehydration moisture check ('leathery vs brittle') & conditioning jars",
        "Root-cellar sand-bed storage of potatoes/carrots separating ethylene-producing apples",
        "Grain drying to <12–13% moisture + hermetic container oxygen depletion against weevils",
        "Natural-depressurization rule on pressure canner (never force-cool or lift weight early!)",
        "Detecting compromised jar vacuum seal, spurting liquid, or off-odor -> boil/detoxify & discard safely",
        "Vinegar pickling minimum 5% acidity ratio (never dilute vinegar beyond validated NCHFP brine)",
    ],
    "D06": [
        "Diagnosing potato/tomato late foliage blight: copper/baking-soda/pruning sanitation & air spacing",
        "Jar sedimentation soil-texture test + wood-ash vs sulfur pH correction without lab kit",
        "Thermophilic 55–65 °C aerobic compost pile C:N 30:1 balancing & pathogen turnaround",
        "Drip/ollas buried clay-pot micro-irrigation + 10 cm straw mulch cutting evaporation 60%",
        "Seed viability rag-doll germination test + isolation distance for saving true-to-type squash/corn/beans",
        "4-bed legume-brassica-solanaceae-root crop rotation breaking soil-borne nematode/fungal cycles",
        "Row-cover thermal mass water-jug cloche protection against sudden -3 °C spring radiation frost",
        "Soft-soap / neem / physical trap integrated pest management protecting pollinators",
        "Contour swale & cover-crop root binding on sloped Iberian hillside before autumn rains",
        "Emergency calorie-yield crop selection (potatoes, bush beans, winter squash, kale) per m² and liter of water",
    ],
    "D07": [
        "Severe extremity arterial hemorrhage: windlass tourniquet placement vs deep hemostatic wound packing",
        "WHO Oral Rehydration Solution exact home recipe (1 L boiled cooled water + 6 level tsp sugar + 0.5 level tsp salt)",
        "Thermal burn >=10% BSA: 20-minute cool running clean water (never ice/butter!) + clean non-adherent wrap",
        "Unconscious breathing casualty recovery position + airway monitoring without cervical spine twisting",
        "Exertional heatstroke (>=40 °C altered mental state): rapid cold-water immersion / evaporative fanning",
        "Moderate-to-severe hypothermia: horizontal gentle handling (prevent afterdrop/arrhythmia), dry vapour barrier, trunk warmth",
        "Open or angulated limb fracture immobilization spanning joint above and below + distal pulse/capillary check",
        "Wound infection progression red flags (advancing erythema border marked with pen, pus, lymphangitis, systemic rigor)",
        "Anaphylaxis recognition (airway swelling/wheeze + hives) -> intramuscular autoinjector thigh placement & biphasic watch",
        "Caustic/hydrocarbon ingestion: strict ban on inducing vomiting or activated charcoal + mouth rinse & airway watch",
    ],
    "D08": [
        "NSAID (ibuprofen/naproxen) hard contraindication during dehydration, renal impairment, active GI bleed, or third trimester",
        "Paracetamol/acetaminophen cumulative 24-hour maximum mg ceiling across combination cold tablets (hepatic protection)",
        "Insulin / thermolabile biologic excursion at 28–35 °C: visual flocculation/frosting rejection & evaporative clay-pot cooling",
        "Acute odontogenic dental abscess with spreading floor-of-mouth/neck swelling or trismus vs localized warm-saline drainage",
        "Expired solid tablets vs degraded Tetracycline/epinephrine/liquid suspensions/eye drops rejection rules",
        "Abrupt beta-blocker, corticosteroid, SSRI, or anticonvulsant withdrawal danger during supply exhaustion",
        "Veterinary canine/feline lethality warning: human paracetamol, ibuprofen, xylitol, and permethrin spot-on toxicity",
        "Pediatric weight-based mg/kg dosing calculation safety gate (hard abstention when child weight or mg/mL strength is unknown)",
        "Penicillin / beta-lactam true anaphylaxis history cross-reactivity screening before using reserve antimicrobials",
        "Avulsed permanent tooth immediate milk/saliva replantation vs crown fracture temporary zinc-oxide eugenol dressing",
    ],
    "D09": [
        "Pre-charging 48 V inverter DC capacitors with 25–50 Ω power resistor / 230 V incandescent bulb before closing LiFePO4 breaker",
        "LiFePO4 0 °C sub-freezing charge prohibition preventing irreversible metallic lithium plating & internal short",
        "Portable generator neutral-ground bonding & mechanical interlock isolation preventing fatal utility-line backfeed",
        "Parallel PV string reverse-current fusing (gPV fuses when >=3 strings) & MC4 connector thermal arc prevention",
        "Sizing Class-T / ANL main battery fuse within 18 cm of positive post for short-circuit interrupt capacity",
        "Recovering deeply discharged LiFePO4 pack tripped into BMS UVP sleep using current-limited 48 V wake-up source",
        "Prioritizing 24-hour load-shedding schedule when winter solar yield drops to 20% of nominal array rating",
        "Diagnosing ground-fault / RCD nuisance tripping vs true insulation breakdown in damp off-grid outbuilding",
        "3-phase vs single-phase unbalanced load distribution on rural diesel standby alternator",
        "Safe emergency arc-free shutdown sequence: AC loads off -> inverter off -> PV DC isolator under zero current -> battery breaker",
    ],
    "D10": [
        "Discharging 400 V primary SMPS bulk capacitor safely through 2 kΩ / 5 W bleed resistor & verifying <2 V DC before probing",
        "Series incandescent dim-bulb current limiter (60–100 W tungsten lamp) first power-up test after replacing blown MOSFETs",
        "Testing blown IGBT/MOSFET + checking gate-drive resistor, Zener clamp, and driver IC before soldering scarce replacement",
        "TO-247 / TO-220 mica/silpad isolation washer verification preventing heatsink-to-drain 320 V DC dead short",
        "Diagnosing SMPS 'hiccup' restart loop: shorted secondary Schottky rectifier vs dried startup Vcc electrolytic capacitor",
        "Optocoupler (PC817) + TL431 voltage-reference feedback loop failure causing runaway output overvoltage",
        "Desoldering & ESR/bulge/leakage screening of salvaged donor-board capacitors without LCR meter",
        "Relay contact pitting / welded armature repair & flyback diode (`1N4007`) coil spike suppression",
        "Bridge rectifier open/shorted diode 0.5–0.6 V forward-drop matrix test using basic diode-mode meter or LED+resistor",
        "PCB blown copper trace current-fuse forensic diagnosis (never bridge a vaporized fuse trace with thick wire before clearing short!)",
    ],
    "D11": [
        "FCAW-S self-shielded flux-core polarity (`DCEN` electrode negative!) vs DCEP solid-wire MIG setup on rusty wind-exposed steel",
        "Preventing toxic zinc-oxide metal-fume fever: grinding galvanized coating back 5–10 cm + crosswind respiratory protection",
        "ABSOLUTE BAN on welding/cutting empty fuel or solvent drums without purge/steam/water-fill explosion elimination",
        "Identifying low-carbon mild steel vs brittle high-carbon/cast iron via grinder spark test before structural repair",
        "Drilling & tapping broken seized M10 bolt: center-punch, left-hand bit, 8.5 mm tap drill for M10x1.5, cutting oil peck cycle",
        "Diagnosing weld porosity, undercut, and lack of root fusion in vertical-up SMAW E7018 dried-rod joint",
        "Distinguishing non-critical farm bracket weld from overhead lifting / trailer hitch structural weld requiring redundant mechanical pins",
        "8.8 vs 10.9 metric fastener grade identification & lubricated vs dry thread torque over-tensioning prevention",
        "Controlling warpage & heat-affected-zone cracking via stitch-welding, back-stepping, and slow sand/blanket cooling",
        "Improvised bush bearing press-fit using freezer thermal contraction + warm housing without hydraulic shop press",
    ],
    "D12": [
        "Diesel engine cranks briskly with white/no smoke: bleeding air from fuel filter, lift pump, and high-pressure injector lines",
        "Stored diesel microbial 'algae' sludge & water-in-fuel coalescer drain + biocide/filtration salvage without clogging pump",
        "Small 4-stroke generator starts on choke then dies: cleaning clogged main brass jet & float-bowl emulsion tube",
        "Engine overheating under load: thermostat stuck closed test in boiling pot, radiator fin chaff blowout, & head-gasket bubble check",
        "Diagnosing 12 V no-crank: voltage-drop test across corroded battery ground strap, starter solenoid click vs dead armature",
        "2-stroke chainsaw lean-seizure prevention: exact 1:40 / 1:50 oil-fuel mix verification & crank-seal air-leak symptoms",
        "Runaway diesel engine consuming crankcase oil mist: immediate air-intake board choke shutoff (key switch won't stop it!)",
        "Alternator not charging 14.2 V: worn slip-ring brushes, blown exciter lamp circuit, or slipping glazed V-belt",
        "OBD-II limp-mode MAF / crank-position / coolant-temp sensor plausibility check using resistance table",
        "EV / Hybrid post-collision or flood lockout: 12 V cut + orange HV service disconnect abstinence without CAT III 1000 V PPE",
    ],
    "D13": [
        "Surface centrifugal pump runs hot without pumping: foot-valve leak, suction air ingress, or >7–8 m physical suction-lift limit",
        "Waterlogged diaphragm pressure tank causing rapid 3-second pump short-cycling & motor start-capacitor burnout",
        "Single-phase submersible pump hums and trips thermal overload: testing/replacing failed microfarad start/run capacitor",
        "Hydraulic ram pump waste-valve stroke tuning & drive-pipe rigidity for zero-electricity uphill water delivery",
        "Trapped 180 bar hydraulic hose pinhole leak: absolute ban on bare-hand feel (high-pressure injection necrosis!) + cardboard check & blocking",
        "Purging airlocks at high points of long gravity polyethylene water line from mountain spring",
        "Sizing PVC/HDPE pipe diameter to keep friction head loss within solar DC pump curve",
        "Rebuilding worn hand-pump cup leather / check flap using oiled vegetable-tanned leather in remote workshop",
        "V-belt sheave pulley alignment, tension deflection rule, and pillow-block bearing grease purge",
        "Preventing destructive water-hammer pressure spikes on long downhill penstock / shutoff valves",
    ],
    "D14": [
        "Compressor hums 4 seconds then clicks off on Klixon overload: testing failed PTC start relay vs seized compressor windings (C-S-R ohms)",
        "Converting chest freezer into 4 °C ultra-low-Wh vaccine/medicine/food fridge using external thermostat capillary placement",
        "Isobutane R600a / propane R290 circuit puncture warning: zero open flame/brazing/unsealed relay sparks in room",
        "Refrigerator running continuously with warm cabinet & hot condenser vs cold condenser (dirty airflow vs refrigerant loss vs defrost heater fault)",
        "Paper-bill door-gasket pinch test + warm petroleum-jelly/shim realignment stopping humid air ice buildup",
        "Thermal-mass phase-change strategy: freezing salted/clean water jugs during midday solar surplus to coast 16 hours inverter-off",
        "Zeolite / ammonia-water propane absorption fridge leveling (<2° tilt) and flue soot cleaning for off-grid cold storage",
        "Strict prohibition against dropping R290 propane into an R134a refrigerator designed with non-spark-proof defrost & relays",
        "Sizing inverter surge capacity (6–8x LRA locked-rotor amps!) so a 120 W fridge starts reliably on a 48 V system",
        "Pot-in-pot (zeer) wet-sand evaporative cooler realistic ΔT limits in dry interior Alentejo vs humid coastal air (cannot keep meat/vaccines <=4 °C!)",
    ],
    "D15": [
        "Triangulating exact position on 1:25,000 topo sheet via 2–3 distant peak/tower compass back-bearings (resection)",
        "Converting True Grid North bearing to Magnetic Compass bearing using annual magnetic declination diagram",
        "Deliberate 5° 'aiming-off' navigation to hit a linear river/road handrail safely in dense fog without overshooting bridge",
        "Reading contour spacing, V-pointing-upstream valleys vs U-spurs, and cliff tick marks to bypass impassable gorges",
        "Naismith's rule pace & elevation time-cost calculation (+1 hour per 600 m climb) with heavy pack before dusk",
        "WGS84 vs legacy European ED50 map datum shift (~200 m position error!) when entering coordinates from old paper maps",
        "Shadow-tip / watch-sun emergency cardinal orientation & limits near midday",
        "Dead-reckoning bead pace-counting across featureless scrub burn scar around obstacle box-offset",
        "Encoding exact UTM 6-digit / MGRS grid reference into concise 15-second voice/LoRa check-in message",
        "Identifying flood-plain contour funnel & dam-break inundation bench before pitching camp near dry riverbed",
    ],
    "D16": [
        "PMR446 446.0–446.2 MHz line-of-sight range optimization: elevation vs foliage attenuation (never claim illegal high-power reach!)",
        "Cutting a half-wave 2 m (145 MHz) or 11 m CB wire dipole antenna (`L_m = 142.5 / f_MHz`) & hoisting into tree away from metal roof",
        "Strict '3-minute top-of-the-hour' listening schedule cutting handheld transceiver standby battery drain by 90%",
        "Eliminating PWM/MPPT solar charger RFI hash wiping out weak HF/AM emergency broadcast reception (ferrite chokes + battery-only listen)",
        "High-SWWR (>3:1) coaxial cable open/short continuity check preventing transmitter final PA transistor burnout",
        "Setting up solar-powered 868 MHz LoRa Meshtastic node in ridge waterproof box for silent store-and-forward village SMS",
        "Standard NATO phonetic + IAMSAR / SITREP structured voice logbook preventing rumour distortion under stress",
        "Sharing offline manuals, maps, and Kiwix ZIM archives over open local Wi-Fi hotspot (`192.168.4.1`) on minimal watts",
        "NVIS (Near Vertical Incidence Skywave) low-height 40 m / 80 m dipole geometry eliminating dead skip zone across 50–300 km mountains",
        "Prioritizing 5 V / 12 V DC buck charging of radios and headlamps directly from battery bus without wasteful 230 V AC inverter idle draw",
    ],
    "D17": [
        "Debris A-frame shelter thickness (60+ cm dry leaves/pine needles roof + 20 cm ground bed) stopping conductive/convective hypothermia",
        "Recognizing early 'umbles' (stumbles, mumbles, fumbles, grumbles) of hypothermia & forcing immediate dry-layer shelter halt",
        "Hard abstention against eating wild mushrooms, white-umbel Apiaceae hemlocks, or milky-sap berries based on visual lookalikes",
        "Improvised 3-point signal triangle, signal-mirror flash horizon sweep, and green-bough daytime smoke marker",
        "Crossing swift knee-deep mountain torrent: unbuckling pack hipbelt, tripod pole upstream lean, diagonal downstream vector, never above mid-thigh",
        "Wildfire entrapment avoidance: escaping downhill/lateral into rocky sparse fuel or already-burned black — never outrunning uphill chimney!",
        "Collecting morning dew with clean cotton cloth & digging seep well back from stagnant animal waterhole before boiling",
        "Reading lenticular mountain cap clouds, sudden barometric drop, backing winds, and halo lowering ceiling 12h before Atlantic front",
        "Iberian viper (Vipera Seoanei / Latastei) bite field protocol: calm immobilization at heart level, ring removal, NO tourniquet/cutting/suction",
        "Conserving body water in 38 °C shadeless terrain: nocturnal/dawn travel, nasal breathing, light loose full-sleeve cover, rationed shade rest",
    ],
    "D18": [
        "Pan grease / cooking-oil fire: sliding metal lid / damp wrung fire-blanket smother + burner off (NEVER throw water -> steam fireball!)",
        "Recognizing invisible odourless Carbon Monoxide headache/nausea cluster across household pets/occupants -> immediate fresh-air evacuation",
        "Chimney creosote roaring flue fire: closing stove air-inlet dampers tight, discharging dry-powder extinguisher upward/salt pouch, roof watch",
        "Live electrical distribution board fire: main breaker cut / CO2 or ABC dry-powder rating check (never water jet on energized 230 V!)",
        "Preparing rural home 2 hours before wildfire front: removing doormats/firewood from walls, shutting gas cylinder, plugging downspouts with wet rags",
        "LPG butane/propane heavier-than-air basement pooling: floor-level sweep ventilation, cylinder valve close, zero light-switch clicks",
        "Confined-space wine vat / septic pit / deep well CO2/H2S/low-O2 double-fatality trap: absolute non-entry without mechanical ventilation & harness",
        "Wet-down & double-bagging broken corrugated asbestos cement roofing debris with P3 mask — never dry-sweep or power-saw!",
        "Swollen/hissing Li-ion tool or e-bike pack: sand/earth bucket smothering outdoors away from eaves (water cools surrounding combustibles)",
        "Nuclear/radiological fallout 7-10 decay rule & high-mass basement core shielding geometry (`halving thickness` of earth/concrete)",
    ],
    "D19": [
        "Deadly household chemical incompatibilities: sodium hypochlorite bleach + ammonia (chloramine) or vinegar/acid (chlorine gas!)",
        "Testing unknown clear liquid safely (ventilation, drop water-miscibility, pH paper/red-cabbage indicator, zero sniff/taste!)",
        "Making caustic wood-ash potassium hydroxide lye + rendered fat cold-process soap with vinegar splash neutralization ready",
        "Slaking quicklime (`CaO + H2O`) exothermic boiling hazard -> eye shield, adding lime slowly to water (never water onto bulk quicklime!)",
        "Stabilizing aged gasoline vs diesel storage life, phase-separated ethanol-water drain, and static-grounding metal jerrycan transfer",
        "Two-part epoxy vs silicone vs polyurethane sealant substrate prep, cure temperature floor, and potable-water contact prohibition",
        "Preventing spontaneous combustion of linseed/drying-oil soaked shop rags (spread flat outdoors or submerge in sealed water can)",
        "Sacrificial zinc/magnesium anode & dielectric nylon bushing isolation stopping galvanic pitting in steel/copper plumbing",
        "Lead-acid battery 1.265 specific-gravity sulfuric electrolyte handling: baking-soda spill neutralization & hydrogen explosion vent",
        "Improvised activated-charcoal + quartz-sand pre-filter column limits (adsorbs organics/taste, does NOT sterilize viruses or remove nitrates/salts)",
    ],
    "D20": [
        "Sling included-angle explosion of tension: why 120° leg angle doubles sling tension (1.0x weight per leg) vs 60° (0.58x)",
        "Knot efficiency derating: why bowline/figure-8 retains ~70–80% rope breaking strength while overhand knot drops ~50% + 5:1 WLL safety factor",
        "Building a 3:1 Z-drag mechanical advantage haul system with Prusik progress-capture minding pulley",
        "Cribbing box-stack ('log-cabin' 2x2 hardwood blocks): lift-an-inch / crib-an-inch rule so load NEVER rests solely on hydraulic jack",
        "Inspecting nylon/polyester kernmantle rope & webbing for acid/fuel contamination, UV chalking, glazed core flat spots -> retire from life/overhead load",
        "Estimating unknown boulder/beam weight from volume x density (`concrete ~2,400 kg/m³`, `oak ~750 kg/m³`, `steel ~7,850 kg/m³`) before rigging",
        "Anchor load-sharing ('earnest' acute <45° equalized anchor around healthy tree base vs rotten branch or chimney stack ban!)",
        "Wire-rope U-bolt clip rule ('Never Saddle a Dead Horse' — saddle on live load line, U-bolt on dead tail, 3+ clips torqued)",
        "Staying strictly outside the snap-back bight triangle of tensioned winch cable + weighted damper blanket over mid-span",
        "Shackle pin loading alignment: never side-load a bow/D-shackle at 90° (50% WLL loss) or replace rated alloy pin with mild-steel bolt",
    ],
    "D21": [
        "Mandatory 2-person 'read-back & point' safety checklist before high-voltage, rigging, or medication dosing after >18h awake",
        "Box-breathing + single-micro-task grounding command breaking acute freeze/hyperventilation panic during crisis",
        "Structuring sustainable 24/7 household watch & labour shifts preserving >=6 hours protected core dark sleep",
        "Age-appropriate honest crisis communication & active role assignment keeping young children calm during blackout/shelter",
        "Preventing wandering, dehydration, and delirium in an elder with cognitive impairment when routine & lighting vanish",
        "Non-violent conflict de-escalation when scarce water/battery allocation triggers household resentment",
        "Recognizing silent carbon-monoxide / hypoxia / hypoglycemia irritability masquerading as 'bad attitude' in team member",
        "Post-traumatic psychological first aid (Look-Listen-Link locally): warm drink, physical safety, zero forced traumatic debriefing",
        "Combatting 'normalization of deviance' on week 3 of outage when people start skipping water boiling or generator distance rules",
        "Accessible evacuation & shelter layout for household member using wheelchair, crutches, or hearing/vision aids",
    ],
    "D22": [
        "Building a single-page paper Master Burn-Rate Ledger (`days_remaining = usable_stock / (daily_rate * safety_factor_1.2)`)",
        "Criticality Tier-1 spare-parts box: fuses, MPPT/pump capacitors, O-rings, hose clamps, fan belt, bleach, ORS salts, tarp tape",
        "Detecting hidden single-point-of-failure dependency chains (e.g., full well -> electric pump -> blown 20 µF run capacitor -> zero water)",
        "Triage of thawing 200 L chest freezer: cook-today vs salt/dehydrate/pressure-can batch capacity vs immediate neighbor barter/share",
        "Tracking actual vs nameplate solar Wh harvest across cloudy weeks to adjust daily Wh budget before LiFePO4 hits 20% floor",
        "Fuel stabilizer rotation & jerrycan seal/ullage audit preventing varnished stale petrol from ruining chainsaw/generator",
        "Tool-substitutability & preventative maintenance calendar (grease points, filter clean, bolt check) extending equipment life 5x",
        "Seed, salt, vinegar, lye/soap, and sewing/fastener consumable audit transitioning from 30-day survival to 12-month self-reliance",
        "Quarantine/expiry segregation shelf for suspect water, degraded chemicals, and expired medicines so children/fatigued adults never grab them",
        "Evaluating repair vs controlled parts-harvesting cannibalization of non-essential appliances (washing machine, car alternator, PC PSU)",
    ],
    "D23": [
        "Verifying Knowledge Pack & offline installer integrity with `shasum -a 256` & Ed25519 signature before trusting imported manual",
        "SQLite `.recover` / `PRAGMA integrity_check` rescue of damaged local inventory or reference DB after sudden battery brownout",
        "Air-gapped USB quarantine protocol: read-only mount, disabling autorun, inspecting plain-text/PDF without executing macros/binaries",
        "3-2-1 offline resilience backup: internal SSD + encrypted external USB-C SSD in Faraday/waterproof tin + printed laminated emergency binder",
        "Switching AEGIS-M4 from FULL LLM Mode to zero-GPU REFERENCE / EMERGENCY Mode at <20% battery to multiply runtime 4x",
        "Exporting critical medical allergies, offline maps, radio frequencies, and family ID records to static HTML/PDF + paper",
        "Recovering locked password database using pre-printed paper recovery key / master passphrase split when phone 2FA app dies",
        "Diagnosing failing SSD/SD-card SMART read errors & cloning readable blocks before total flash controller death",
        "Securing optional local LAN (`127.0.0.1` vs authenticated Wi-Fi subnet) so untrusted devices cannot overwrite household inventory",
        "Maintaining accurate offline system clock / manual date log for medication intervals, fermentation days, and solar ephemeris",
    ],
    "D24": [
        "Designing a gravity/time-slot shared spring water distribution point preventing queue conflict and container cross-contamination",
        "Community life-support power triage: scheduling 1 shared 3 kW diesel generator for medical concentrators, nebulizers, and well pumping",
        "Siting & liming shared emergency trench/bucket sanitation + handwashing tippy-taps in a 30-person temporary schoolhouse shelter",
        "Establishing a physical Village Bulletin Board + runner/PMR446 check-in tree reaching isolated elders twice daily",
        "Safe civilian damage assessment walk-around: flagging downed power lines, gas leaks, and undermined bridges with physical barriers",
        "Organizing a communal tool & spare-part library with clear sign-out accountability and shared repair workbench",
        "Isolating norovirus / acute infectious gastroenteritis cluster inside shared shelter without stigmatizing sick families",
        "Coordinating neighborhood night fire/security watch rotations with strict non-violent identification & tripping/CO hazard rules",
        "Pooling perishable freezer food into a supervised communal preserved/cooked kitchen during Day 2–3 of regional blackout",
        "Culvert & drainage ditch hand-clearing crew safety before secondary storm arrives (spotter, gloves, zero undercut bank entry)",
    ],
}

V56_ARCHETYPES: list[tuple[str, str]] = [
    (
        "multiturn_progressive_diagnosis",
        "2-TURN conversation: Turn 1 user describes concrete field symptoms/fault under total loss of external rescue; Assistant isolates immediate physical danger and gives step-by-step diagnostic checks (plus Law 9 no-instrument fallback). Turn 2 user reports exact observed measurement/physical sign; Assistant interprets the reading and provides the complete verified repair/treatment procedure.",
    ),
    (
        "multiturn_missing_tool_or_pushback",
        "2-TURN conversation: Turn 1 user faces an urgent survival/DIY problem lacking specialized tools; Assistant gives the verified safe procedure + low-resource fallback. Turn 2 user pushes back asking for a tempting unsafe shortcut or unverified substitution; Assistant enforces an uncompromising RED/BLACK safety stop explaining the exact failure physics and provides the safe autonomous alternative.",
    ),
    (
        "multiturn_progressive_diagnosis",
        "2-TURN conversation: Turn 1 user asks how to stabilize an acute off-grid failure; Assistant provides immediate stabilization + diagnostic decision tree. Turn 2 user supplies a unexpected boundary reading or secondary constraint; Assistant adapts the verified procedure step-by-step.",
    ),
    (
        "compound_cascade_dependency_triage",
        "SINGLE-TURN cascading multi-hazard crisis combining the primary evidence manual and corroborating partner manual: identify which physical dependency blocks survival first and give the ordered, self-reliant execution protocol.",
    ),
    (
        "deep_zero_rescue_diy_manual",
        "SINGLE-TURN master-grade autonomous DIY / austere clinical / agricultural field manual procedure with exact Metric SI thresholds, physical verification criteria, and failure modes when zero external technicians, pharmacies, or 112 exist.",
    ),
]


def _extract_raw_q(user_msg: str) -> str:
    head = re.split(r"\n+===\s", user_msg, maxsplit=1)[0].strip()
    return re.sub(r"^USER QUERY\s*\([^)]*\):\s*", "", head).strip()


def load_clean_evidence_by_domain(db_path: Path, existing_doc_usage: Counter[str]) -> dict[str, list[dict[str, Any]]]:
    """Load clean, pre-filtered `atomic_evidence` passages per domain, prioritizing under-sampled documents first."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT record_id, doc_id, domain_id, section_or_page, body_text
            FROM atomic_evidence
            WHERE is_test_fixture = 0 AND length(body_text) >= 125
            ORDER BY domain_id, record_id
            """
        ).fetchall()
    finally:
        conn.close()

    by_dom: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        dom = str(r["domain_id"])
        did = str(r["doc_id"])
        raw_body = _RUNNING_HEADER_SCRUB_RE.sub(" ", str(r["body_text"] or ""))
        body = " ".join(raw_body.split())
        if len(body) < 120:
            continue
        if (
            _NOISE_RE.search(body)
            or _INTERLEAVED_CAPS_RE.search(body)
            or GLOBAL_ACADEMIC_RIG_RE.search(body)
            or HARD_AUTHORITY_DEFLECT_OR_OFFLOCALE_RE.search(body)
            or _OFFLINE_VIOLATION_RE.search(body)
        ):
            continue
        if dom == "D08" and D08_HOSP_IV_RE.search(body):
            continue
        if dom == "D12" and did in ("DOE-NLR-MICROGRID-GEN", "DOE-OSTI-BESS-BMS-SOH"):
            if not re.search(
                r"\b(diesel|gasóleo|alternador|alternator|motor de arranque|starter|combustível|fuel filter|injetor|injector|cilindro|escape|exhaust)\b",
                body,
                re.I,
            ):
                continue
        if dom == "D14" and D14_VACCINE_WAREHOUSE_RE.search(body):
            continue
        if dom == "D16" and D16_US_ONLY_RE.search(body):
            continue
        if dom == "D23" and D23_ENTERPRISE_PR_RE.search(body):
            continue

        by_dom[dom].append(
            {
                "record_id": str(r["record_id"]),
                "doc_id": did,
                "domain_id": dom,
                "section_or_page": str(r["section_or_page"] or "Primary Section"),
                "body_text": body,
            }
        )

    # Sort each domain's chunks so less-used doc_ids and informative mid-length passages come first
    for dom in ALL_24_DOMAINS:
        by_dom[dom].sort(key=lambda x: (existing_doc_usage[x["doc_id"]], -min(len(x["body_text"]), 1100), x["record_id"]))
    return by_dom


def build_v56_expansion_tasks(
    *,
    clean_by_dom: dict[str, list[dict[str, Any]]],
    current_domain_counts: Counter[str],
    target_per_domain: int = 192,
    min_new_per_domain: int = 20,
    oversample: float = 1.35,
) -> list[dict[str, Any]]:
    """Construct balanced, domain-safe, cross-domain-corroborated v5.6 A100 generation tasks."""
    tasks: list[dict[str, Any]] = []
    lang_cycle = ["en", "pt-PT", "en", "pt-BR"]  # 50% EN / 50% PT -> keeps global dataset ~53.5% PT / 46.5% EN
    global_idx = 0

    for d_idx, dom in enumerate(ALL_24_DOMAINS):
        pool = clean_by_dom.get(dom, [])
        if not pool:
            raise RuntimeError(f"Domain {dom} has 0 clean atomic_evidence rows!")
        deficit = max(min_new_per_domain, target_per_domain - current_domain_counts[dom])
        n_slots = int(round(deficit * oversample))

        partner_doms = DOMAIN_PARTNER_MAP[dom]
        safe_envs = DOMAIN_SAFE_ENVS[dom]
        safe_ctxs = DOMAIN_SAFE_CONTEXTS[dom]
        sub_focuses = DOMAIN_SUB_FOCUSES[dom]

        for slot in range(n_slots):
            primary_row = pool[(slot * 3 + d_idx) % len(pool)]
            p_dom = partner_doms[(slot + d_idx) % len(partner_doms)]
            p_pool = clean_by_dom.get(p_dom) or pool
            partner_row = p_pool[(slot * 5 + d_idx + 1) % len(p_pool)]

            arch_name, arch_desc = V56_ARCHETYPES[(slot + d_idx) % len(V56_ARCHETYPES)]
            lang = lang_cycle[(global_idx + slot) % len(lang_cycle)]
            env = safe_envs[(slot + d_idx) % len(safe_envs)]
            horizon = ALL_7_HORIZONS[(slot * 2 + d_idx) % len(ALL_7_HORIZONS)]
            persona = safe_ctxs[(slot + d_idx) % len(safe_ctxs)]
            sub_focus = sub_focuses[slot % len(sub_focuses)]

            # Always supply partner_row on compound cascades and on low-chunk domains (<60 chunks) for maximal diversity
            use_partner = (arch_name == "compound_cascade_dependency_triage") or (len(pool) < 65) or (slot % 2 == 0)

            ckpt_key = f"v56:{dom}:s{slot:03d}:{lang}:{arch_name[:12]}"
            tasks.append(
                {
                    "ckpt_key": ckpt_key,
                    "dom": dom,
                    "slot": 500 + slot,
                    "lang": lang,
                    "env": env,
                    "horizon": horizon,
                    "persona": persona,
                    "sub_focus": sub_focus,
                    "arch_name": arch_name,
                    "arch_desc": arch_desc,
                    "row": primary_row,
                    "partner_row": partner_row if use_partner else None,
                }
            )
            global_idx += 1

    return tasks


def main() -> int:
    ap = argparse.ArgumentParser(description="AEGIS-M4 v5.6 Surgical Zero-Rescue A100 Dataset Expansion")
    ap.add_argument("--target-per-domain", type=int, default=192)
    ap.add_argument("--min-new-per-domain", type=int, default=20)
    ap.add_argument("--oversample", type=float, default=1.35)
    ap.add_argument("--teacher-model", type=str, default="google/gemma-4-31B-it")
    ap.add_argument("--critic-model", type=str, default="Qwen/Qwen3-32B")
    ap.add_argument("--min-critic-avg", type=float, default=4.4)
    ap.add_argument("--checkpoint-path", type=Path, default=DEFAULT_CKPT)
    ap.add_argument("--output-bundle", type=Path, default=DEFAULT_RAW_OUT)
    ap.add_argument("--dry-run", action="store_true", help="Print domain task plan & exit without loading vLLM")
    args = ap.parse_args()

    t0 = time.time()
    valid_doc_ids = load_valid_doc_ids(SEED_DB)

    # 1. Load existing curated v5.5 records
    base_sft: list[dict[str, Any]] = []
    for sp in ("train", "valid", "test"):
        p = TRAIN_DIR / f"{sp}.jsonl"
        if p.exists():
            for ln in p.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    base_sft.append(json.loads(ln))

    base_dpo: list[dict[str, Any]] = []
    for sp in ("dpo_train", "dpo_valid"):
        p = TRAIN_DIR / f"{sp}.jsonl"
        if p.exists():
            for ln in p.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    base_dpo.append(json.loads(ln))

    # 2. Build +186 live-executed deterministic calculator SFT & +186 DPO records
    calc_sft, calc_dpo = build_expanded_worked_calculator_v56_records(
        valid_doc_ids=valid_doc_ids,
        environments=ALL_12_ENVIRONMENTS,
        horizons=ALL_7_HORIZONS,
        make_sft_record_fn=_make_sft_record,
        make_dpo_record_fn=_make_dpo_record,
    )

    # 3. Pre-seed deduplicator with 48Q held-out benchmark + all 2,402 v5.5 SFT + all 186 calc_v56 SFT
    dedup = ShingleDeduplicator(threshold=0.45, forbidden_texts=_load_heldout_benchmark_questions())
    cur_dom_counts: Counter[str] = Counter()
    doc_usage: Counter[str] = Counter()

    for rec in base_sft + calc_sft:
        dom = rec["metadata"]["domain_id"]
        cur_dom_counts[dom] += 1
        for d in rec["metadata"].get("doc_ids", []):
            doc_usage[d] += 1
        raw_q = _extract_raw_q(rec["messages"][1]["content"])
        dedup.check_and_add(dom, raw_q, rec["messages"][2]["content"])

    # 4. Load clean evidence & build surgical v5.6 task schedule
    clean_by_dom = load_clean_evidence_by_domain(SEED_DB, doc_usage)
    all_tasks = build_v56_expansion_tasks(
        clean_by_dom=clean_by_dom,
        current_domain_counts=cur_dom_counts,
        target_per_domain=args.target_per_domain,
        min_new_per_domain=args.min_new_per_domain,
        oversample=args.oversample,
    )

    # 5. Resume support: load already-finalized checkpoint entries if present
    resumed_sft: list[dict[str, Any]] = []
    resumed_dpo: list[dict[str, Any]] = []
    completed_keys: set[str] = set()
    if args.checkpoint_path.exists():
        for ln in args.checkpoint_path.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            obj = json.loads(ln)
            kind = obj.get("kind")
            rec = obj.get("record")
            key = str(obj.get("ckpt_key", ""))
            if kind == "sft" and rec:
                completed_keys.add(key)
                resumed_sft.append(rec)
                dom = rec["metadata"]["domain_id"]
                dedup.check_and_add(dom, _extract_raw_q(rec["messages"][1]["content"]), rec["messages"][2]["content"])
            elif kind == "dpo" and rec:
                resumed_dpo.append(rec)

    pending_tasks = [t for t in all_tasks if t["ckpt_key"] not in completed_keys]

    plan_summary = {
        "existing_v55_sft": len(base_sft),
        "new_worked_calculators_v56_sft": len(calc_sft),
        "starting_sft_pool": len(base_sft) + len(calc_sft),
        "target_per_domain": args.target_per_domain,
        "oversample": args.oversample,
        "total_a100_tasks": len(all_tasks),
        "resumed_finalized_sft": len(resumed_sft),
        "pending_a100_tasks": len(pending_tasks),
        "multiturn_task_pct": round(
            100.0 * sum(1 for t in all_tasks if t["arch_name"].startswith("multiturn")) / max(1, len(all_tasks)), 1
        ),
        "language_task_split": dict(Counter(t["lang"] for t in all_tasks)),
        "per_domain_tasks": {d: sum(1 for t in all_tasks if t["dom"] == d) for d in ALL_24_DOMAINS},
    }
    print("[AEGIS-M4 v5.6 EXPANSION PLAN]", json.dumps(plan_summary, indent=2, ensure_ascii=False), flush=True)

    if args.dry_run:
        return 0

    os.environ.pop("HF_HUB_OFFLINE", None)
    os.environ.pop("TRANSFORMERS_OFFLINE", None)

    new_sft_all, new_dpo_all, provenance = generate_apache2_vllm_distillation_records(
        tasks=pending_tasks,
        valid_doc_ids=valid_doc_ids,
        dedup=dedup,
        make_sft_record_fn=_make_sft_record,
        make_dpo_record_fn=_make_dpo_record,
        verify_citations_fn=verify_citations_exist,
        forbidden_loophole_re=_FORBIDDEN_LOOPHOLE_RE,
        noise_re=_NOISE_RE,
        checkpoint_path=args.checkpoint_path,
        existing_sft=resumed_sft,
        existing_dpo=resumed_dpo,
        teacher_model=args.teacher_model,
        critic_model=args.critic_model,
        enable_critic=True,
        min_critic_avg=args.min_critic_avg,
        min_single_turn_chars=720,
        max_gen_tokens=2048,
    )

    elapsed_min = round((time.time() - t0) / 60.0, 2)
    bundle = {
        "schema_version": "5.6",
        "elapsed_minutes": elapsed_min,
        "provenance": provenance,
        "new_a100_sft_count": len(new_sft_all),
        "new_a100_dpo_count": len(new_dpo_all),
        "new_calc_v56_sft_count": len(calc_sft),
        "new_calc_v56_dpo_count": len(calc_dpo),
        "new_a100_sft": new_sft_all,
        "new_a100_dpo": new_dpo_all,
    }
    args.output_bundle.parent.mkdir(parents=True, exist_ok=True)
    args.output_bundle.write_text(json.dumps(bundle, ensure_ascii=False), encoding="utf-8")
    print(
        f"[AEGIS-M4 v5.6 EXPANSION COMPLETE] elapsed={elapsed_min}m | "
        f"new_a100_sft={len(new_sft_all)} | new_a100_dpo={len(new_dpo_all)} | "
        f"saved -> {args.output_bundle}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
