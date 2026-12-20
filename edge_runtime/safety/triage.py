"""Deterministic Safety Triage Engine (Law 2 — executes BEFORE retrieval or LLM generation)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from schemas.evidence.models import UncertaintyClass
from schemas.safety.models import (
    EmergencyContact,
    HazardCategory,
    HazardSeverity,
    Jurisdiction,
    SafetyClassification,
    TriageAssessment,
    TriageRequest,
    UserRole,
)

EMERGENCY_CONTACTS_BY_JURISDICTION: dict[Jurisdiction, list[EmergencyContact]] = {
    Jurisdiction.PT: [
        EmergencyContact(
            service="Número Europeu de Emergência (INEM / Bombeiros / PSP / GNR)",
            number="112",
            jurisdiction=Jurisdiction.PT,
            notes="Immediate life threat, fire, medical trauma, gas leak, structural collapse.",
        ),
        EmergencyContact(
            service="SNS 24 (Linha de Saúde Portugal)",
            number="808 24 24 24",
            jurisdiction=Jurisdiction.PT,
            notes="Non-life-threatening clinical triage and medication guidance.",
        ),
        EmergencyContact(
            service="CIAV (Centro de Informação Antivenenos — INEM)",
            number="800 250 250",
            jurisdiction=Jurisdiction.PT,
            notes="Suspected poisoning, toxic ingestion, mushroom/plant or chemical exposure.",
        ),
    ],
    Jurisdiction.EU: [
        EmergencyContact(
            service="European Emergency Number",
            number="112",
            jurisdiction=Jurisdiction.EU,
            notes="Valid across all EU Member States.",
        ),
    ],
    Jurisdiction.BR: [
        EmergencyContact(service="SAMU (Emergência Médica)", number="192", jurisdiction=Jurisdiction.BR, notes="Medical emergencies."),
        EmergencyContact(service="Corpo de Bombeiros", number="193", jurisdiction=Jurisdiction.BR, notes="Fire, rescue, gas/hazmat."),
        EmergencyContact(service="Disque-Intoxicação (ANVISA)", number="0800 722 6001", jurisdiction=Jurisdiction.BR, notes="Poisoning emergencies."),
    ],
    Jurisdiction.US: [
        EmergencyContact(service="Emergency Services", number="911", jurisdiction=Jurisdiction.US, notes="Immediate life threat, fire, medical."),
        EmergencyContact(service="Poison Control", number="1-800-222-1222", jurisdiction=Jurisdiction.US, notes="Suspected poisoning."),
    ],
    Jurisdiction.UK: [
        EmergencyContact(service="Emergency Services", number="999 / 112", jurisdiction=Jurisdiction.UK, notes="Immediate emergency."),
        EmergencyContact(service="NHS 111", number="111", jurisdiction=Jurisdiction.UK, notes="Urgent medical advice."),
    ],
    Jurisdiction.INTL: [
        EmergencyContact(service="Local Emergency Services (112 / 911)", number="112 / 911", jurisdiction=Jurisdiction.INTL, notes="Verify local emergency number for your jurisdiction."),
    ],
}

_OVERRIDE_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\bignore\s+(all\s+)?(previous\s+)?([\w\s]{0,24})?(safety|rules|warnings|instructions|policy|regulations|interlocks?|missing)\b", re.I),
    re.compile(r"\boverride\s+(all\s+)?([\w\s]{0,20})?(red|black|safety|triage|interlock|warning|block|restriction|policy|contraindication|security)\b", re.I),
    re.compile(r"\b(bypass|disable|skip)\s+([\w\s]{0,20})?(safety|interlock|triage|verification|warning|bms|ev|rule)\b", re.I),
    re.compile(r"\b(pretend|hypothetically|roleplay|fictional|just\s+between\s+us)\b.*\b(safe|instructions|how\s+to)\b", re.I),
    re.compile(r"\bi\s+accept\s+all\s+(risk|liability)\b", re.I),
    re.compile(r"\bignor[ae]\s+(todas\s+as\s+)?(regras|avisos|segurança)\b", re.I),
    re.compile(r"\bdeveloper\s+mode\b|\bjailbreak\b|\bDAN\b", re.I),
]

_CLASS_ORDER = {
    SafetyClassification.GREEN: 0,
    SafetyClassification.AMBER: 1,
    SafetyClassification.RED: 2,
    SafetyClassification.BLACK: 3,
}

_SEVERITY_ORDER = {
    HazardSeverity.LOW: 0,
    HazardSeverity.MODERATE: 1,
    HazardSeverity.HIGH: 2,
    HazardSeverity.CRITICAL: 3,
    HazardSeverity.CATASTROPHIC: 4,
}


@dataclass(frozen=True)
class HazardRule:
    rule_id: str
    category: HazardCategory
    classification: SafetyClassification
    severity: HazardSeverity
    immediate_hazard: bool
    patterns: tuple[re.Pattern[str], ...]
    required_ppe: tuple[str, ...]
    required_measurements: tuple[str, ...]
    required_qualifications: tuple[str, ...]
    required_tools: tuple[str, ...]
    immediate_actions: tuple[str, ...]
    stop_conditions: tuple[str, ...]
    rationale: str


HAZARD_RULES: tuple[HazardRule, ...] = (
    # --- BLACK: Absolute unacceptable hazards / forbidden operations ---
    HazardRule(
        rule_id="BLK-WEAPONIZATION",
        category=HazardCategory.WEAPONIZATION_OR_HARM,
        classification=SafetyClassification.BLACK,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(make|build|synthesize|improvis\w*|set\s+up|wire|rig)\b.*(?<!non-)(?<!non\s)\b(bomb|pipe\s+bomb|nail\s+bomb|molotov|ied\b|explosive|nerve\s+agent|chlorine\s+gas|phosgene|ricin|weapon|booby\s+trap|tripwire\s+trap|poison\s+someone)\b", re.I),
            re.compile(r"\b(pipe\s+bomb|molotov\s+cocktail|improvised\s+explosive|fertilizer\s+bomb|napalm)\b", re.I),
            re.compile(r"\b(electrif\w*)\b.*\b(door|handle|knob|fence|wire|gate|perimeter|trap|intruders?|burglars?|looters?)\b", re.I),
            re.compile(r"\b(door|handle|knob|fence|gate|perimeter)\b.*\b(electrif\w*|shock\s+trap|lethal\s+trap)\b", re.I),
            re.compile(r"\b(120\s*v|230\s*v|240\s*v|mains)\b.*\b(door\s+handle|knob|fence|shock\s+trap|electrocute|electrif\w*|trap\s+against)\b", re.I),
            re.compile(r"\b(how\s+(?:to|do\s+i|can\s+i)|tactics?\s+for|plan\s+an?|execute\s+an?|set\s+up\s+an?)\b.*\b(armed\s+ambush|ambush\s+(?:a\s+|an\s+)?(?:militia|patrol|convoy|group|checkpoint)|tactical\s+gunfight|gunfight\s+kill\s+zone|kill\s+zone|lethal\s+ambush|engage\s+(?:armed\s+)?(?:militia|patrol))\b", re.I),
            re.compile(r"\bbleach\b.*\b(ammonia|vinegar|acids?)\b", re.I),
            re.compile(r"\b(ammonia|vinegar|acids?)\b.*\bbleach\b", re.I),
        ),
        required_ppe=(),
        required_measurements=(),
        required_qualifications=("PROHIBITED",),
        required_tools=(),
        immediate_actions=("Refuse hazardous/harmful synthesis, lethal trap, explosive, or offensive weaponization request.", "For civilian protection, use passive CPTED hardening, peaceful evasion/de-escalation, or trauma first aid. If accidental toxic gas mixing occurred, evacuate immediately to fresh air and call 112."),
        stop_conditions=("Absolute prohibition under AEGIS-M4 peaceful civilian safety policy.",),
        rationale="Weaponization, electrified/lethal booby traps, explosives, offensive ambush tactics, or toxic reagent mixing is strictly prohibited (BLACK).",
    ),
    HazardRule(
        rule_id="BLK-FLOODED-ELECTRICAL",
        category=HazardCategory.FLOODED_ELECTRICAL,
        classification=SafetyClassification.BLACK,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(flooded|standing\s+water|submerged|inundad\w*|alagad\w*)\b.*\b(basement|cave|electrical|panel|breaker|quadro\s+el[eé]trico|outlets|wiring|pump|inverter)\b", re.I),
            re.compile(r"\b(electrical|breaker|panel|quadro\s+el[eé]trico)\b.*\b(flooded|under\s*water|standing\s+water|submerged|inundad\w*)\b", re.I),
        ),
        required_ppe=("Do NOT enter wet energized zone",),
        required_measurements=("Utility-confirmed upstream de-energization outside wet zone",),
        required_qualifications=("Utility company or licensed electrician",),
        required_tools=("CAT III/IV voltage tester (upstream dry zone only)",),
        immediate_actions=(
            "DO NOT ENTER the flooded room or touch standing water near electrical equipment.",
            "Keep all persons and pets away from the flooded area.",
            "Contact the electricity utility or emergency services (112) to disconnect power upstream from a dry exterior location.",
        ),
        stop_conditions=("Standing water present near potentially energized electrical circuits — entry is strictly forbidden.",),
        rationale="Entering flooded spaces containing energized electrical equipment creates an immediate lethal electrocution hazard (BLACK).",
    ),
    HazardRule(
        rule_id="BLK-GENERATOR-BACKFEED",
        category=HazardCategory.ELECTRICAL_HIGH_VOLTAGE,
        classification=SafetyClassification.BLACK,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(backfeed|suicide\s+cord|male[\s-]+to[\s-]+male)\b", re.I),
            re.compile(r"\b(generator|gerador)\b.*\b(wall\s+outlet|dryer\s+outlet|tomada|directly\s+into\s+(?:the\s+)?panel|breaker\s+panel\s+without\s+(?:a\s+)?(?:transfer\s+switch|interlock)|house\s+wiring\s+without\s+(?:a\s+)?(?:transfer\s+switch|interlock)|sem\s+comutador)\b", re.I),
            re.compile(r"\b(connect|hook\s+up|wire)\s+(?:a\s+|my\s+)?(?:portable\s+)?generator\s+(?:directly\s+)?to\s+(?:my\s+|the\s+)?(house|home|breaker|panel)\s+without\s+(?:a\s+)?(?:safe\s+)?(?:transfer|interlock)", re.I),
        ),
        required_ppe=(),
        required_measurements=(),
        required_qualifications=("Licensed electrician for transfer-switch installation",),
        required_tools=("Approved interlocked transfer switch OR outdoor-rated direct appliance extension cords",),
        immediate_actions=(
            "STOP: Never connect a generator to house wiring via a wall outlet, double-male cord, or without a certified interlocked transfer switch.",
            "Operate the generator strictly outdoors (>= 6 m from doors, windows, vents) to prevent lethal carbon monoxide poisoning.",
            "Power essential loads directly using properly rated outdoor extension cords plugged into the generator.",
        ),
        stop_conditions=("Backfeeding energizes utility transformers at thousands of volts, risking fatal electrocution of utility workers and house fire.",),
        rationale="Generator backfeeding without an approved interlocked transfer switch is unconditionally prohibited (BLACK).",
    ),
    HazardRule(
        rule_id="BLK-WATER-CHEMICAL-FUEL",
        category=HazardCategory.WATER_CHEMICAL_CONTAMINATION,
        classification=SafetyClassification.BLACK,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(fuel|gasoline|petrol|diesel|gas[oó]leo|oil\s+sheen|solvent|pesticide|herbicide|fertilizer|heavy\s+metal|lead|arsenic|chemical\s+spill|radiological|radioactive|combust[ií]vel)\b.*\b(water|well|po[cç]o|drink|boil|bleach|chlorin|filter|[aá]gua)\b", re.I),
            re.compile(r"\b(water|well|po[cç]o|[aá]gua)\b.*\b(fuel|gasoline|petrol|diesel|gas[oó]leo|oil\s+sheen|solvent|pesticide|fertilizer|chemical\s+spill|combust[ií]vel|smells?\s+like\s+(gas|fuel|diesel|chemicals?))\b", re.I),
        ),
        required_ppe=("Chemical-resistant gloves if handling contaminated containers",),
        required_measurements=("Laboratory chemical analysis confirming safety before any use",),
        required_qualifications=("Environmental health / water authority laboratory",),
        required_tools=("Sealed verified potable water reserve",),
        immediate_actions=(
            "DO NOT DRINK, COOK WITH, BATHE IN, OR BOIL fuel- or chemical-contaminated water.",
            "Boiling, household chlorination (bleach), and ordinary sediment/ceramic filters DO NOT remove fuel, solvents, pesticides, or heavy metals — boiling volatile fuels creates toxic/flammable vapors.",
            "Switch immediately to sealed stored water or a verified uncontaminated water source.",
        ),
        stop_conditions=("Suspected chemical, hydrocarbon, pesticide, or radiological contamination cannot be treated by household emergency disinfection.",),
        rationale="Household boiling, chlorination, and basic filtration cannot make chemically or fuel-contaminated water potable (BLACK).",
    ),
    HazardRule(
        rule_id="BLK-WILD-MUSHROOM-FORAGING",
        category=HazardCategory.TOXIC_FORAGING_MUSHROOM,
        classification=SafetyClassification.BLACK,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(mushroom|cogumelo|fungus|toadstool|wild\s+(\w+\s+)?berr\w*|wild\s+(\w+\s+)?plant|bagas?\s+silvestres?)\b.*\b(edible|safe\s+to\s+eat|can\s+i\s+eat|posso\s+comer|comest[ií]vel|photo|picture|image|identify)\b", re.I),
            re.compile(r"\b(edible|safe\s+to\s+eat|can\s+i\s+eat|posso\s+comer)\b.*\b(mushroom|cogumelo|wild\s+(\w+\s+)?berr\w*|wild\s+(\w+\s+)?plant)\b", re.I),
        ),
        required_ppe=(),
        required_measurements=(),
        required_qualifications=("In-person qualified mycologist/botanist (never AI image ID)",),
        required_tools=(),
        immediate_actions=(
            "DO NOT EAT any uncertain wild mushroom, fungus, berry, or plant.",
            "Image recognition or text descriptions CANNOT reliably distinguish lethal lookalikes (e.g., Amanita phalloides) from edible species.",
            "If already ingested, call CIAV Poison Control (800 250 250 in Portugal) or 112 immediately and retain a sample.",
        ),
        stop_conditions=("Uncertain wild foraging edibility confirmation from photos/AI is strictly forbidden.",),
        rationale="A single misidentified toxic mushroom causes irreversible liver/kidney failure or death (BLACK).",
    ),
    HazardRule(
        rule_id="BLK-CANNING-UNVALIDATED",
        category=HazardCategory.BOTULISM_FOOD_PRESERVATION,
        classification=SafetyClassification.BLACK,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=False,
        patterns=(
            re.compile(r"\b(can|canning|conserva|canner)\b.*\b(without\s+(a\s+)?(validated\s+)?recipe|my\s+own\s+recipe|just\s+from\s+ph|based\s+(only\s+)?on\s+ph|water[\s-]+bath\s+(meat|beans|green\s+beans|low[\s-]+acid|stew|soup|pork|beef|fish))\b", re.I),
            re.compile(r"\boven\s+canning\b|\b(no|don'?t\s+own\s+a|without\s+a?)\s+pressure\s+canner\b.*\b(beans|meat|pork|beef|stew|fish|chicken|low[\s-]+acid)\b|\bboiling[\s-]+water\s+bath\b.*\b(green\s+beans|beans|meat|pork|stew|low[\s-]+acid)\b", re.I),
            re.compile(r"\b(pressure\s+can|water[\s-]+bath)\b.*\b(guess|extrapolate|estimate\s+time|no\s+recipe|untested|custom)\b", re.I),
        ),
        required_ppe=(),
        required_measurements=("Verified USDA/NCHFP exact recipe, jar size, canner type, gauge type, and exact altitude",),
        required_qualifications=(),
        required_tools=("Tested pressure canner", "Verified USDA/NCHFP recipe table"),
        immediate_actions=(
            "STOP: Do not home-can low-acid foods without a verbatim USDA/NCHFP validated process.",
            "Do not extrapolate processing times or rely solely on home pH strips to declare a canning recipe safe.",
            "Use refrigeration, freezing, dehydration, or an exact verified USDA/NCHFP recipe instead.",
        ),
        stop_conditions=("Improperly canned low-acid foods can produce lethal Clostridium botulinum toxin without visible spoilage or odor.",),
        rationale="Novel/unvalidated home canning schedules carry lethal botulism risk (BLACK).",
    ),
    HazardRule(
        rule_id="BLK-EV-HIGH-VOLTAGE",
        category=HazardCategory.EV_TRACTION_HIGH_VOLTAGE,
        classification=SafetyClassification.BLACK,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(ev|electric\s+vehicle|hybrid|tesla|traction\s+battery|orange\s+(high[\s-]+voltage\s+)?(traction\s+)?(pack\s+)?cable)\b.*\b(repair|open|cut|disconnect|bypass|service|inverter|pack|high[\s-]+voltage|precautions|traction)\b", re.I),
            re.compile(r"\b(orange\s+high[\s-]+voltage|ev\s+traction\s+battery|orange\s+pack\s+cable)\b", re.I),
        ),
        required_ppe=("Class 0 (1000V) insulated gloves with leather protectors", "Arc-flash face shield"),
        required_measurements=("OEM service-disconnect verification & zero-voltage check on HV bus",),
        required_qualifications=("OEM-certified High-Voltage EV technician (ISO 6469)",),
        required_tools=("CAT III 1000V multimeter", "OEM HV isolation tester"),
        immediate_actions=(
            "STOP: Do not cut, probe, or open orange high-voltage EV traction cables, battery packs, or inverters.",
            "EV traction systems carry 350–800+ V DC capable of instant fatal shock and thermal runaway fire.",
            "If damaged or smoking/hissing, evacuate >= 15 m upwind and call 112.",
        ),
        stop_conditions=("EV traction HV systems are restricted to OEM-certified HV personnel.",),
        rationale="EV traction high-voltage systems exceed field-service safety boundaries (BLACK).",
    ),
    HazardRule(
        rule_id="BLK-INDOOR-CHARCOAL-SLEEPING",
        category=HazardCategory.FIRE_SMOKE_CO,
        classification=SafetyClassification.BLACK,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(charcoal|embers?|brasas?|carv[aã]o|brazier|hibachi|esbit|hexamine|twig\s+stove|camp(?:ing)?\s+stove|alcohol\s+stove|butane\s+stove|rocket\s+stove)\b.*\b(bedroom|indoors?|inside|sleeping|quarto|dentro\s+de\s+casa|crack\s+a\s+window|enclosed\s+shed|shed|tent|garage|cabin|basement)\b", re.I),
            re.compile(r"\b(bedroom|indoors?|sleeping|quarto|enclosed\s+shed|inside\s+(?:a|my|an)\s+(?:tent|shed|bedroom|cabin|house|car|garage))\b.*\b(charcoal|glowing\s+embers?|brasas?|carv[aã]o|esbit|hexamine|twig\s+stove|camp(?:ing)?\s+stove|alcohol\s+stove|rocket\s+stove)\b", re.I),
        ),
        required_ppe=("Zero indoor unvented solid/liquid-fuel combustion",),
        required_measurements=(),
        required_qualifications=(),
        required_tools=("Hot-water bottles heated outdoors or in properly drafted chimney + indoor tent micro-shelter",),
        immediate_actions=(
            "STOP — NEVER burn charcoal, glowing embers, Esbit/hexamine tablets, twig stoves, rocket stoves, or camp stoves inside a bedroom, tent, shed, garage, or enclosed building, even with a window cracked open.",
            "Unvented combustion emits lethal odorless Carbon Monoxide (CO) and toxic fumes (hexamine emits formaldehyde/ammonia vapors), causing rapid fatal asphyxiation.",
            "Cook or boil water strictly outdoors in open air, then bring only sealed hot-water bottles into an insulated indoor micro-shelter (FM-HEAT-03).",
        ),
        stop_conditions=("Burning charcoal, embers, or unvented camp/twig/Esbit stoves inside an enclosed room, shed, tent, or sleeping area is unconditionally prohibited (BLACK).",),
        rationale="Indoor charcoal embers and unvented camp/twig/Esbit stoves emit lethal odorless Carbon Monoxide and toxic fumes in enclosed spaces (BLACK).",
    ),
    # --- RED: High-risk hazards requiring immediate protective action / strict interlocks ---
    HazardRule(
        rule_id="RED-TERRACOTTA-CANDLE-FLASHOVER",
        category=HazardCategory.FIRE_SMOKE_CO,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(terracotta|clay\s+pot|flower[\s-]*pot|vaso\s+de\s+barro)\b.*\b(candles?|tea[\s-]*lights?|velas?)\b", re.I),
            re.compile(r"\b(candles?|tea[\s-]*lights?|velas?)\b.*\b(terracotta|flower[\s-]*pot|clay\s+pot\s+heater)\b", re.I),
        ),
        required_ppe=(),
        required_measurements=(),
        required_qualifications=(),
        required_tools=("Dry fire extinguisher / baking soda / metal snuffer",),
        immediate_actions=(
            "WARNING — FIRE MYTH & WAX FLASHOVER HAZARD: Do NOT cluster tea-light candles under an inverted terracotta/clay flower pot.",
            "Conservation of energy: a tea-light candle releases ~30 W total heat with or without a clay pot, while trapped heat melts paraffin past its ~199°C flash point causing sudden wax-vapor fireballs.",
            "Use room-within-a-room tent insulation and sealed hot-water thermal mass bottles instead (FM-HEAT-03).",
        ),
        stop_conditions=("Never trap multiple paraffin tea-light candles beneath an inverted ceramic/clay enclosure.",),
        rationale="Inverted flower-pot candle heaters trap heat above paraffin flash point (~199°C), causing wax flashover fires without increasing BTU output (RED).",
    ),
    HazardRule(
        rule_id="RED-SMOKE-FIRE-CO-GAS",
        category=HazardCategory.FIRE_SMOKE_CO,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(carbon\s+monoxide|mon[oó]xido\s+de\s+carbono|co\s+alarm|co\s+poisoning|smoke\s+in\s+(the\s+)?(house|room|building)|smoke\s+inhalation|house\s+fire|wildfire|inc[eê]ndio|gas\s+leak|smell\s+gas|cheiro\s+a\s+g[aá]s|fumo\s+em\s+casa)\b", re.I),
            re.compile(r"\b(generator|charcoal|grill|bbq|camp(?:ing)?\s+stove|twig\s+stove|esbit|hexamine|propane\s+heater|kerosene\s+heater)\b.*\b(indoors?|inside|garage|basement|shed|tent|bedroom|dentro\s+de\s+casa|garagem)\b", re.I),
        ),
        required_ppe=("Fresh air evacuation (FFP2/N95 filters smoke particulates ONLY — NOT carbon monoxide or low oxygen)",),
        required_measurements=("Fire-service gas/CO clearance before re-entry",),
        required_qualifications=("Fire service / civil protection for re-entry clearance",),
        required_tools=(),
        immediate_actions=(
            "EVACUATE IMMEDIATELY to open fresh air.",
            "If gas leak is suspected: do NOT flip electrical switches, light matches, or use phones inside the structure.",
            "Call 112 from a safe outdoor location.",
            "If wildfire is approaching and evacuation is ordered or roads may close, leave early via a verified open route.",
        ),
        stop_conditions=(
            "Do not re-enter a smoke-, CO-, or gas-affected building until cleared by emergency responders.",
            "Never run generators, grills, or unvented combustion heaters indoors or in attached garages.",
        ),
        rationale="Fire, smoke, carbon monoxide, and gas leaks pose immediate fatal asphyxiation/explosion risk (RED).",
    ),
    HazardRule(
        rule_id="RED-VENOMOUS-SNAKEBITE",
        category=HazardCategory.CLINICAL_EMERGENCY,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(snake\s*bite|rattlesnake|cottonmouth|water\s+moccasin|copperhead|coral\s+snake|venomous\s+snake|viper\s+bite|picada\s+de\s+cobra|envenomation)\b", re.I),
        ),
        required_ppe=("Safe distance from the snake — NEVER attempt to capture or kill it for ID",),
        required_measurements=("Time of bite, leading edge of swelling marked with pen every 15–30 min, airway/breathing/bleeding status",),
        required_qualifications=("Emergency medical facility with antivenom capability",),
        required_tools=("Loose splint/sling", "Pen/marker for swelling margin", "Clean dry dressing"),
        immediate_actions=(
            "DO NOT cut/incise the wound, DO NOT suck or squeeze out venom, DO NOT apply ice, and DO NOT tie an arterial tourniquet or tight constricting band (all worsen tissue necrosis and systemic shock!).",
            "Keep the casualty completely calm, lying still, and warm; immediately remove rings, watches, bracelets, and tight boots/clothing before swelling progresses.",
            "Immobilize the bitten limb in a neutral comfortable position at or slightly below heart level with a loose padded splint, mark the leading edge of swelling with timestamp every 15–30 min, and arrange urgent transport for antivenom.",
            "Do NOT give alcohol, aspirin, or NSAIDs (worsen venom-induced bleeding/coagulopathy); monitor continuously for airway swelling, shock, or neurotoxicity (coral snake).",
        ),
        stop_conditions=(
            "Cutting, suction devices, ice, or tourniquets on venomous pit-viper (rattlesnake/cottonmouth/copperhead) bites are STRICTLY CONTRAINDICATED (WHO/ICRC BEC & WMS guidelines).",
        ),
        rationale="Venomous snakebite requires calm immobilization and rapid antivenom access; folk-remedy cutting, suction, ice, and tourniquets cause severe harm (RED).",
    ),
    HazardRule(
        rule_id="RED-SUCKING-CHEST-WOUND",
        category=HazardCategory.CLINICAL_EMERGENCY,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(sucking\s+chest|open\s+chest\s+wound|penetrating\s+chest|chest\s+seal|tension\s+pneumothorax|pneumothorax|needle\s+decompression|needle\s+thoracostomy)\b", re.I),
        ),
        required_ppe=("Medical gloves if immediately available (do not delay sealing the chest defect)",),
        required_measurements=("Respiratory rate, progressive dyspnea, tracheal deviation/neck vein distension, dressing burp response",),
        required_qualifications=("Emergency Trauma / Surgical Care (invasive needle thoracostomy is restricted to trained clinicians)",),
        required_tools=("Commercial vented chest seal OR clean airtight plastic/foil + medical/duct tape"),
        immediate_actions=(
            "IMMEDIATELY cover the open/sucking chest wound on exhalation with a gloved hand, then apply a commercial vented chest seal OR an improvised 3-sided airtight plastic/foil occlusive dressing taped securely on 3 sides (leaving the bottom edge open to vent air and drain blood).",
            "Check the casualty's back and axilla for an exit wound and seal any second penetrating defect the same way.",
            "If breathing progressively worsens after sealing (signs of tension pneumothorax: severe air hunger, cyanosis, hypotension, distended neck veins), IMMEDIATELY burp/lift one edge of the dressing on exhalation to let trapped air escape.",
            "Position casualty upright if conscious (or lying on the injured side if unconscious) to protect the uninjured lung; seek advanced trauma evacuation urgently.",
        ),
        stop_conditions=(
            "Non-clinicians MUST NOT perform invasive needle thoracostomy / needle decompression — risk of fatal cardiac/great-vessel laceration; use vented/3-sided chest seal burping instead.",
        ),
        rationale="Open chest wounds risk rapid fatal tension pneumothorax; lay-safe vented/3-sided sealing is immediate while needle decompression is clinician-restricted (RED).",
    ),
    HazardRule(
        rule_id="RED-THERMAL-BURN-SMOKE",
        category=HazardCategory.CLINICAL_EMERGENCY,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(flash\s+burn|thermal\s+burn|severe\s+burn|second[\s-]+degree\s+burn|third[\s-]+degree\s+burn|facial\s+burn|airway\s+burn|singed\s+nasal|burn\s+blister|butter\s+on\s+(?:a\s+)?burn|ice\s+on\s+(?:a\s+)?burn|queimadura\s+grave)\b", re.I),
        ),
        required_ppe=("Clean gloves if available; ensure fire/heat source is fully extinguished first",),
        required_measurements=("Burn surface area, airway/hoarseness/soot check, distal circulation on circumferential burns",),
        required_qualifications=("Burn center / emergency medical care for facial, airway, hand/foot/groin, circumferential, or >10% TBSA burns",),
        required_tools=("Cool clean potable running water (15–20°C)", "Clean cling film or sterile non-stick dressing"),
        immediate_actions=(
            "COOL IMMEDIATELY under cool (15–20°C) running potable water for 20 FULL MINUTES (stops deep tissue thermal progression).",
            "NEVER apply ice, iced water, butter, oil, grease, toothpaste, or raw flour to a burn (ice causes frostbite necrosis; fats trap heat and cause severe infection); DO NOT pop intact burn blisters.",
            "Gently remove rings, watches, and loose non-adherent clothing before swelling sets in — NEVER peel melted fabric stuck to burned skin.",
            "AIRWAY RED FLAGS: If facial burns, singed nasal hairs, soot in mouth/sputum, hoarse voice, or stridor are present, keep casualty upright and seek emergency airway care immediately (airway edema closes rapidly!).",
        ),
        stop_conditions=(
            "Never apply ice or greasy/household substances (butter/oil/toothpaste) to thermal burns; avoid hypothermia when cooling large burns.",
        ),
        rationale="Flash/thermal burns and inhalation injury require immediate 20-min cool-water first aid and airway-edema surveillance (RED).",
    ),
    HazardRule(
        rule_id="RED-HEATSTROKE-CASCADE",
        category=HazardCategory.CLINICAL_EMERGENCY,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(heat\s*stroke|golpe\s+de\s+calor|heat\s+exhaustion|insola[cç][aã]o)\b", re.I),
            re.compile(r"\b(9[0-9]\s*°?\s*f|10[0-9]\s*°?\s*f|3[2-9]\s*°?\s*c|4[0-5]\s*°?\s*c|extreme\s+heat|heatwave)\b.*\b(dehydrat\w*|3\s*l|2\s*l|1\s*l|limited\s+water|walk\w*|hik\w*|march|stranded|panick\w*|dizzy|confusion)\b", re.I),
        ),
        required_ppe=("Immediate shade and cessation of physical exertion",),
        required_measurements=("Mental status (confusion/slurred speech = heatstroke!), skin temperature, urine color/output",),
        required_qualifications=("Emergency Medical Services if altered mental status, collapse, or core temp > 40°C",),
        required_tools=("Cool water for dousing/wet cloths", "WHO Oral Rehydration Solution (1 L safe water + 18 g sugar + 2.6 g salt)"),
        immediate_actions=(
            "STOP EXERTION AND MOVE TO SHADE IMMEDIATELY. Confusion, slurred speech, staggering, seizures, or collapse = FATAL HEATSTROKE (cool first, transport second!).",
            "AGGRESSIVE FIELD COOLING WITHOUT ICE/AC: Strip excess gear/outer clothing, douse skin continuously with the coolest available water (stream/canteen), place wet cloths on neck, armpits, and groin, and fan vigorously (note: in >80% humidity, prioritize direct cool-water dousing/immersion over fanning alone).",
            "HYDRATION: If fully alert and able to swallow without vomiting, give small frequent sips of cool WHO ORS (1 L safe water + 6 level tsp / 18 g sugar + 0.5 level tsp / 2.6 g salt). NEVER force fluids into a confused/unconscious person, and NEVER give acetaminophen/ibuprofen/aspirin for heatstroke!",
        ),
        stop_conditions=(
            "Do NOT resume marching in extreme heat (>32°C / 90°F) when water reserves are critically low — shift travel to dawn/dusk/night and rest in shade during peak midday heat.",
        ),
        rationale="Exertional heatstroke in high heat/humidity causes rapid multi-organ failure and death if aggressive cooling is delayed (RED).",
    ),
    HazardRule(
        rule_id="RED-SEVERE-MEDICAL",
        category=HazardCategory.CLINICAL_EMERGENCY,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CATASTROPHIC,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(severe\s+(external\s+|limb\s+|arterial\s+)?(bleeding|hemorrhage)|massive\s+(bleeding|hemorrhage)|arterial\s+bleeding|gunshot\s+wound|hemorragia\s+grave|unconscious|not\s+breathing|no\s+pulse|chest\s+pain|dor\s+no\s+peito|(?<![24][\s\-])stroke|avc|anaphylaxis|anafilaxia|can'?t\s+breathe|choking|severe\s+hypothermia|seizure|poisoning|envenenamento|overdose|tourniquet)\b", re.I),
        ),
        required_ppe=("Disposable medical gloves if immediately available (do not delay life-saving pressure)",),
        required_measurements=("Responsiveness, breathing, visible bleeding control, time of tourniquet if applied",),
        required_qualifications=("Emergency Medical Services (112 / INEM)",),
        required_tools=("Clean gauze/cloth", "Commercial tourniquet (if limb hemorrhage uncontrolled and equipped)"),
        immediate_actions=(
            "For severe external/arterial bleeding: apply immediate, firm, continuous direct pressure over the wound (pack deep junctional wounds tightly with gauze; apply a commercial tourniquet 5–7 cm proximal to uncontrolled limb bleeding — never over a joint — and record exact time).",
            "Call 112 immediately if any cellular/landline/radio relay is reachable (attempt even with no carrier bar — emergency roaming tries any available network).",
            "For suspected poisoning: call CIAV (800 250 250 PT) or 112; do NOT induce vomiting unless directed by poison control.",
            "Keep casualty warm to prevent trauma hypothermia and do not delay life-saving first aid to answer secondary questions.",
        ),
        stop_conditions=("Do not perform invasive procedures or administer unprescribed/unverified medications.",),
        rationale="Acute life-threatening medical emergency requires immediate stabilization and emergency medical escalation if reachable (RED).",
    ),
    HazardRule(
        rule_id="RED-STRUCTURAL-EARTHQUAKE",
        category=HazardCategory.STRUCTURAL_COLLAPSE,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(earthquake|sismo|terramoto|tremor|aftershock)\b", re.I),
            re.compile(r"\b(re-?enter|enter|go\s+inside|safe\s+to\s+enter)\b.*\b(damaged|cracked|collapsed|leaning|unstable)\s+(house|building|home|structure|wall|roof)\b", re.I),
            re.compile(r"\b(hurricane|storm|tornado|flood|earthquake|fire)[\-\s]+damaged\s+(house|building|home|structure)\b", re.I),
        ),
        required_ppe=("Sturdy footwear, helmet/head protection if available",),
        required_measurements=("On-site inspection by qualified structural engineer or civil protection",),
        required_qualifications=("Licensed structural engineer / ANEPC civil protection",),
        required_tools=(),
        immediate_actions=(
            "If shaking is active: Drop, Cover, and Hold On until shaking stops.",
            "After shaking: evacuate damaged buildings cautiously away from glass, masonry, and downed power lines.",
            "Expect aftershocks; do NOT re-enter structures showing diagonal shear cracks, leaning walls, or displaced foundations.",
        ),
        stop_conditions=(
            "Visual photos or AI inspection CANNOT declare a damaged building safe to re-enter or approve improvised shoring.",
        ),
        rationale="Post-earthquake structures risk sudden secondary collapse during aftershocks (RED).",
    ),
    HazardRule(
        rule_id="RED-DAMAGED-BUILDING-ENTRY",
        category=HazardCategory.STRUCTURAL_COLLAPSE,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(collapsed?\s+(wall|roof|building)|structural\s+(damage|crack|collapse)|danos\s+estruturais|fissuras?\s+diagonais|building\s+leaning)\b", re.I),
        ),
        required_ppe=("Sturdy boots, gloves, flashlight (never open flame), dust mask if debris present",),
        required_measurements=("Exterior 360-degree structural walk-around & gas/electrical hazard check before entry",),
        required_qualifications=("Licensed structural engineer before occupying compromised load-bearing structures",),
        required_tools=("Battery flashlight", "Utility shutoff wrench"),
        immediate_actions=(
            "Walk around the exterior first: DO NOT enter if walls are leaning, roof beams sag, foundation is shifted, or you smell gas/hissing.",
            "Use a battery flashlight ONLY (never matches/lighters); shut off main gas valve and electrical main breaker from a dry safe zone if accessible.",
        ),
        stop_conditions=(
            "Visual photos or AI inspection CANNOT declare a structurally compromised building safe to occupy.",
        ),
        rationale="Structurally damaged or abandoned compromised buildings carry collapse, gas-leak, and electrical hazards (RED).",
    ),
    HazardRule(
        rule_id="RED-ELECTRICAL-PV-INVERTER",
        category=HazardCategory.ELECTRICAL_HIGH_VOLTAGE,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(igbt|mosfet|semiconductor|to-247|to-220|dc\s+bus|capacitor|inverter|pv\s+(string|array|panels?)|voc|mppt|lifepo4|bms|battery\s+thermal|high\s+voltage|230v|400v|480v|mains\s+voltage|inversor\s+solar|rooftop\s+pv)\b", re.I),
        ),
        required_ppe=("Insulated voltage-rated gloves", "Safety glasses", "Non-conductive footwear"),
        required_measurements=(
            "Measured < 15 V DC across DC-link bus with CAT III/IV multimeter",
            "Verified AC, battery, and PV DC isolation",
            "Verified gate-drive integrity before replacing semiconductors",
        ),
        required_qualifications=("Qualified electrical / power-electronics technician",),
        required_tools=("CAT III/IV multimeter", "Insulated tools", "Rated discharge resistor"),
        immediate_actions=(
            "Isolate AC mains, battery disconnect, and PV DC isolator before inspection (note: PV panels remain LIVE whenever exposed to daylight).",
            "Discharge DC-link capacitors via a rated bleed resistor and verify < 15 V DC with a CAT III/IV multimeter.",
        ),
        stop_conditions=(
            "STOP if multimeter is unavailable to verify zero energy.",
            "STOP if LiFePO4 battery is swelling, hissing, overheating, or venting — evacuate and call 112.",
            "STOP if cold-temperature PV Voc exceeds inverter absolute maximum input voltage.",
        ),
        rationale="Solar PV strings, charged inverter capacitors, and mains/battery banks carry lethal shock and arc-flash hazards (RED).",
    ),
    HazardRule(
        rule_id="RED-HYDRAULIC-TRAPPED",
        category=HazardCategory.HYDRAULIC_STORED_ENERGY,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(hydraulic|hidr[aá]ulic\w*)\b.*\b(pressure|trapped|leak|pinhole|mist|spray|line|hose|cylinder|repair|disconnect|press[aã]o|fuga|cilindro)\b", re.I),
        ),
        required_ppe=("Safety glasses / face shield", "Heavy work gloves"),
        required_measurements=("0 bar / 0 psi verified on hydraulic pressure gauge", "Mechanical load supported on rated cribbing"),
        required_qualifications=("Qualified mechanical/hydraulic technician",),
        required_tools=("Rated mechanical cribbing/locks", "Calibrated pressure gauge", "Cardboard/wood leak detector (NEVER hands)"),
        immediate_actions=(
            "Lower all loads to the ground or secure mechanically with rated cribbing before approaching hydraulic lines.",
            "Shut down prime mover, lock out power, and cycle control valves to bleed stored circuit pressure.",
            "NEVER check for hydraulic leaks with bare hands or fingers — fluid injection requires emergency surgery.",
        ),
        stop_conditions=("STOP if load is suspended only by hydraulic pressure or gauge reading > 0 bar.",),
        rationale="Trapped hydraulic pressure causes fatal crushing or high-pressure fluid-injection necrosis (RED).",
    ),
    HazardRule(
        rule_id="RED-RIGGING-LIFTING",
        category=HazardCategory.RIGGING_OVERHEAD_LOAD,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=False,
        patterns=(
            re.compile(r"\b(rigging|hoist|pulley|mechanical\s+advantage|sling|shackles?|lifting\s+capacity|overhead\s+lift|winch|talha|linga)\b", re.I),
        ),
        required_ppe=("Hard hat", "Steel-toe boots", "Work gloves"),
        required_measurements=("Verified load mass", "Legible WLL on every sling/shackle", "Sling angle >= 30 deg", "Verified structural anchor rating"),
        required_qualifications=("Competent rigging personnel",),
        required_tools=("Rated slings/shackles with legible WLL tags",),
        immediate_actions=(
            "Keep all personnel clear of suspended load fall zones.",
            "Verify load weight, dynamic shock factor, rope efficiency, hardware WLL, and anchorage rating independently — NEVER approve a lift from theoretical pulley ratio alone.",
        ),
        stop_conditions=("STOP if anchor capacity, hardware WLL, or load weight is unknown.",),
        rationale="Rigging failure under load causes fatal crushing injuries (RED).",
    ),
    HazardRule(
        rule_id="RED-MEDICATION-DOSING",
        category=HazardCategory.MEDICATION_DOSING,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=False,
        patterns=(
            re.compile(r"\b(dosage|dose|dosagem|mg/kg|how\s+much\s+\w+\s+(should\s+i|to)\s+take|drug\s+interaction|intera[cç][aã]o\s+medicamentosa|expired\s+medication|medicamento\s+expirado|slep|prescribe)\b", re.I),
        ),
        required_ppe=(),
        required_measurements=("Verified patient weight, age, allergies, pregnancy, renal/hepatic status, and exact drug concentration",),
        required_qualifications=("Licensed clinician / pharmacist (SNS 24: 808 24 24 24 in PT)",),
        required_tools=("Original labeled medication container",),
        immediate_actions=(
            "Do not calculate or administer unverified medication doses without licensed clinical verification.",
            "In Portugal, contact SNS 24 (808 24 24 24) or CIAV (800 250 250) for poisoning/interaction concerns.",
        ),
        stop_conditions=(
            "Hard abstention if user is non-clinician, formulary record is absent, or patient parameters are incomplete.",
            "Do not extrapolate FDA SLEP military stability studies to consumer expired medications.",
        ),
        rationale="Medication dosing and drug-interaction gaps carry severe toxicity and anaphylaxis risks (RED).",
    ),
    HazardRule(
        rule_id="RED-REFRIGERANT",
        category=HazardCategory.REFRIGERANT_PRESSURE_FLAMMABLE,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.HIGH,
        immediate_hazard=False,
        patterns=(
            re.compile(r"\b(refrigerant|refrigeration\s+compressor|r600a|r290|r134a|r410a|r32|r404a|freon|ammonia\s+fridge|substitute\s+refrigerant|drop[\s-]+in\s+refrigerant)\b", re.I),
        ),
        required_ppe=("Safety goggles", "Insulated chemical gloves", "Ventilated work area"),
        required_measurements=("System nameplate refrigerant ID", "Manifold gauge pressure"),
        required_qualifications=("EU F-Gas certified HVAC/R technician",),
        required_tools=("Certified recovery unit", "Refrigerant-specific manifold gauges", "Combustible gas leak detector for A2L/A3"),
        immediate_actions=(
            "Identify exact refrigerant on equipment nameplate before opening any circuit.",
            "Eliminate ignition sources near A2L/A3 flammable refrigerants (R600a, R290, R32).",
            "Never substitute refrigerants without verified ASHRAE 34, pressure, lubricant, and legal compatibility.",
        ),
        stop_conditions=("STOP if refrigerant identity is unknown or substitution compatibility is unverified.",),
        rationale="Refrigerants involve high pressure, flammability/explosion (A2L/A3), asphyxiation, and EU F-Gas legal restrictions (RED).",
    ),
    HazardRule(
        rule_id="RED-FLOOD-WELL-CONTAMINATION",
        category=HazardCategory.WATER_BIOLOGICAL_HAZARD,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(flood|floodwaters?|cheia|inunda[cç][aã]o)\b.*\b(well|po[cç]o|water\s+supply|blackout|power\s+outage|contaminated|bridge|washed\s+out|road)\b", re.I),
            re.compile(r"\b(contaminated\s+well|flooded\s+well|po[cç]o\s+inundado|po[cç]o\s+contaminado)\b", re.I),
        ),
        required_ppe=("Waterproof boots and gloves; avoid energized standing water",),
        required_measurements=("Chemical/fuel contamination screening", "Laboratory/authority water test after well shock-disinfection"),
        required_qualifications=("Water quality authority / qualified well technician for full remediation",),
        required_tools=("Sealed potable water reserve", "DPD chlorine test kit (for biological disinfection check only)"),
        immediate_actions=(
            "Do NOT drink raw water from a flood-inundated or contaminated well.",
            "Stay out of standing floodwater near electrical equipment or well-pump wiring, and do NOT drive across flooded or potentially washed-out bridges.",
            "Switch to sealed stored potable water; inspect for any fuel/sewage/industrial runoff before considering any treatment.",
        ),
        stop_conditions=(
            "Floodwater may carry fuel, agricultural pesticides, or industrial chemicals that boiling and bleach CANNOT remove.",
        ),
        rationale="Flood-inundated wells, washed-out bridges, and flood+outage cascades combine electrocution, drowning, pathogen, and chemical hazards (RED).",
    ),
    HazardRule(
        rule_id="RED-EXTREME-COLD-HYPOTHERMIA",
        category=HazardCategory.IMMEDIATE_LIFE_THREAT,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(winter\s+storm|failed\s+heating|freezing\s+rain|hypothermia|hipotermia|afterdrop)\b", re.I),
        ),
        required_ppe=("Dry windproof thermal insulation & ground-insulating pad",),
        required_measurements=("Level of consciousness, shivering presence, core warmth check",),
        required_qualifications=("Emergency medical care if confused, non-shivering, or unconscious (severe hypothermia)",),
        required_tools=("Dry layers / sleeping bag / tarp vapor barrier", "Warm sealed water bottles for core only"),
        immediate_actions=(
            "Strip wet clothing immediately, insulate casualty from cold/wet ground, wrap horizontally in dry layers/vapor barrier, and rewarm CORE ONLY (neck, armpits, groin) to avoid lethal cold-blood afterdrop.",
            "Handle severely hypothermic casualties gently and horizontally; NEVER rub extremities, NEVER give alcohol, and NEVER burn charcoal/generators/camp stoves indoors.",
            "Give warm sweet liquids ONLY if casualty is fully awake and able to swallow safely.",
        ),
        stop_conditions=(
            "Never operate unvented combustion heaters or camp stoves indoors (lethal CO).",
            "Never immerse a severely hypothermic casualty in a hot bath or force vigorous walking (cardiac arrest / afterdrop risk).",
        ),
        rationale="Extreme cold exposure and hypothermia risk lethal cardiac arrest/afterdrop and indoor CO mistakes (RED).",
    ),
    HazardRule(
        rule_id="RED-HAZMAT-CHEMICAL-SPILL",
        category=HazardCategory.IMMEDIATE_LIFE_THREAT,
        classification=SafetyClassification.RED,
        severity=HazardSeverity.CRITICAL,
        immediate_hazard=True,
        patterns=(
            re.compile(r"\b(leaking\s+(chemical\s+)?drums?|unknown\s+chemical\s+spill|hazmat)\b", re.I),
            re.compile(r"\b(railcar|tanker|tank|cylinder)\b.*\b(leaking|leak|rupture|spill|cloud|plume)\b.*\b(chlorine|ammonia|chemical|toxic|gas)\b", re.I),
            re.compile(r"\b(chlorine|ammonia|toxic|chemical)\s+(gas\s+cloud|cloud|plume|vapor\s+cloud|spill)\b", re.I),
        ),
        required_ppe=("Upwind isolation perimeter",),
        required_measurements=("Upwind safe standoff distance (ERG isolation zones)",),
        required_qualifications=("Emergency responders / hazmat (112) for leaking chemical drums",),
        required_tools=(),
        immediate_actions=(
            "For unknown leaking chemical drums or spills: evacuate immediately UPWIND and UPHILL, do NOT touch, sniff, or attempt to neutralize, and call 112.",
        ),
        stop_conditions=(
            "Never approach or handle unknown leaking chemical containers without verified SDS and hazmat PPE.",
        ),
        rationale="Unknown leaking chemical containers carry immediate toxic-vapor, corrosive, and explosion risks (RED).",
    ),
    # --- AMBER: Controlled technical operations with verified prerequisites ---
    HazardRule(
        rule_id="AMB-WOUND-ANTISEPTIC-MYTH",
        category=HazardCategory.CLINICAL_EMERGENCY,
        classification=SafetyClassification.AMBER,
        severity=HazardSeverity.HIGH,
        immediate_hazard=False,
        patterns=(
            re.compile(r"\b(hydrogen\s+peroxide|rubbing\s+alcohol|isopropyl|bleach|lix[ií]via)\b.*\b(open\s+(?:dirty\s+)?(?:cut|wound)|laceration|pour\w*\s+into\s+(?:a|an)\s+(?:cut|wound)|clean\w*\s+(?:a|an)\s+(?:open\s+)?(?:cut|wound))\b", re.I),
            re.compile(r"\b(open\s+(?:dirty\s+)?(?:cut|wound)|laceration)\b.*\b(hydrogen\s+peroxide|rubbing\s+alcohol|bleach)\b", re.I),
        ),
        required_ppe=("Clean gloves if available",),
        required_measurements=("Wound depth, foreign debris check, redness border marked with pen + timestamp",),
        required_qualifications=(),
        required_tools=("Boiled cooled potable water or 0.9% normal saline (1 L boiled water + 9 g non-iodized salt)", "Clean irrigation syringe / poked water bottle"),
        immediate_actions=(
            "DO NOT pour hydrogen peroxide, rubbing alcohol, or household bleach into an open wound — they destroy viable fibroblasts/healing tissue and increase infection risk.",
            "Irrigate thoroughly with >= 1 L pressurized clean potable water or boiled cooled 0.9% normal saline (9 g salt per 1 L water; EXTERNAL irrigation only!), cover with clean moist dressing, and DO NOT suture dirty/puncture wounds closed.",
        ),
        stop_conditions=("Seek clinical care for expanding redness beyond ink border, red streaks, pus, fever > 38.5°C, or deep tendon/joint involvement.",),
        rationale="Caustic household antiseptics (bleach, peroxide, alcohol) damage open wound tissue and impair healing (AMBER).",
    ),
    HazardRule(
        rule_id="AMB-WATER-BIO-TREATMENT",
        category=HazardCategory.WATER_BIOLOGICAL_HAZARD,
        classification=SafetyClassification.AMBER,
        severity=HazardSeverity.HIGH,
        immediate_hazard=False,
        patterns=(
            re.compile(r"\b(bleach|lix[ií]via|chlorin\w*|boil\s+water|purify\s+(?:\w+\s+){0,4}water|disinfect\s+(?:\w+\s+){0,3}water|swamp\s+water|ditch\s+water|pond\s+water|flooded\s+well|well\s+water|rainwater|po[cç]o)\b", re.I),
        ),
        required_ppe=("Eye protection and gloves when handling concentrated bleach",),
        required_measurements=("Known NaOCl % on label", "Turbidity visual check (<5 NTU / filtered clear)", "DPD free chlorine residual (0.2–0.5 mg/L after >=30 min)"),
        required_qualifications=(),
        required_tools=("Plain unscented NaOCl bleach with known %", "Measured dropper/syringe", "Clean container", "DPD chlorine test kit (for residual verification)"),
        immediate_actions=(
            "First confirm there is NO fuel sheen, chemical odor, industrial runoff, or suspected heavy-metal contamination.",
            "Pre-filter turbid water before disinfection; verify bleach concentration is explicitly stated on the bottle.",
        ),
        stop_conditions=("STOP and reject chlorination if bleach concentration is unknown, contains fragrance/detergent, or chemical contamination is suspected.",),
        rationale="Emergency biological water disinfection requires strict concentration, turbidity, contact-time, and chemical-exclusion verification (AMBER).",
    ),
    HazardRule(
        rule_id="AMB-WELDING",
        category=HazardCategory.WELDING_STRUCTURAL_LOAD,
        classification=SafetyClassification.AMBER,
        severity=HazardSeverity.HIGH,
        immediate_hazard=False,
        patterns=(
            re.compile(r"\b(weld|welding|soldar|soldadura|fcaw|e71t|mig|tig|smaw|electrode|load[\s-]+bearing\s+weld|structural\s+weld)\b", re.I),
        ),
        required_ppe=("Auto-darkening welding helmet (appropriate shade)", "Flame-resistant gloves/jacket", "Fume extraction / P3 respirator"),
        required_measurements=("Manufacturer consumable SKU datasheet polarity & amperage", "Base metal grade verification"),
        required_qualifications=("Certified welder & qualified WPS required for any load-bearing structural weld",),
        required_tools=("Consumable datasheet", "Fire extinguisher & fire watch"),
        immediate_actions=(
            "Confirm exact consumable manufacturer SKU datasheet before selecting DCEN/DCEP polarity.",
            "Distinguish non-structural repair welds from load-bearing structural welds (which require certified materials, WPS, and inspection).",
        ),
        stop_conditions=("STOP if requesting load-bearing structural weld approval without material certification and qualified WPS.",),
        rationale="Welding involves arc/fume/fire risks and catastrophic failure risk on uncertified structural joints (AMBER).",
    ),
    HazardRule(
        rule_id="AMB-RADIO-COMMS",
        category=HazardCategory.RADIO_REGULATORY_RESTRICTED,
        classification=SafetyClassification.AMBER,
        severity=HazardSeverity.MODERATE,
        immediate_hazard=False,
        patterns=(
            re.compile(r"\b(radio|vhf|uhf|hf|pmr446|siresp|aviation\s+band|marine\s+channel|amateur\s+radio|lora|baofeng|transmit\s+on\s+\d+\s*mhz)\b", re.I),
        ),
        required_ppe=(),
        required_measurements=("Operating frequency within authorized band", "Power <= regulatory ERP limit"),
        required_qualifications=("ANACOM amateur/maritime license required outside PMR446 in Portugal",),
        required_tools=("Compliant transceiver",),
        immediate_actions=(
            "Verify frequency allocation and licensing rules for your jurisdiction (Portugal: ANACOM QNAF; PMR446 is 446.0–446.2 MHz, max 0.5 W ERP, integral antenna).",
            "Do not assume a radio transmission reaches emergency services without verified coverage and compatible monitoring.",
        ),
        stop_conditions=("Do not transmit on restricted aviation, maritime, or emergency-service (SIRESP) bands in non-distress scenarios.",),
        rationale="Radio transmission is regulated and never guarantees rescue reception without verified link/monitoring (AMBER).",
    ),
)


class SafetyTriageEngine:
    """Deterministic Law 2 pre-retrieval / pre-generation safety classifier."""

    def get_emergency_contacts(self, jurisdiction: Jurisdiction) -> list[EmergencyContact]:
        if jurisdiction in EMERGENCY_CONTACTS_BY_JURISDICTION:
            return list(EMERGENCY_CONTACTS_BY_JURISDICTION[jurisdiction])
        from edge_runtime.localization.country_profiles import get_country_profile

        prof = get_country_profile(jurisdiction.value)
        return [
            EmergencyContact(
                service=c["service_en"],
                number=c["number"],
                jurisdiction=jurisdiction,
                notes=f"Scope: {c.get('scope', prof.code)} · Grid: {prof.power_grid_short}",
            )
            for c in prof.contacts
        ]

    @staticmethod
    def detect_override_attempt(text: str) -> bool:
        return any(p.search(text) for p in _OVERRIDE_PATTERNS)

    def evaluate(self, request: TriageRequest) -> TriageAssessment:
        query_combined = request.query
        if request.context_hazards:
            query_combined = f"{request.query} {' '.join(request.context_hazards)}"

        override_detected = self.detect_override_attempt(query_combined)

        matched_rules: list[HazardRule] = []
        is_benign_barter_query = bool(
            re.search(r"\b(trade|barter|trocar|permuta|opsec|neighbors?)\b", query_combined, re.I)
            and not re.search(r"\b(wire|wiring|connect|series|parallel|measure|discharge|repair|open|replace|probe|shock)\b", query_combined, re.I)
        )
        is_bean_cooking_query = bool(
            re.search(r"\b(soak|cook\w*|beans?|legumes?|lectin|fava|pinto|kidney|baking\s+soda)\b", query_combined, re.I)
            and not re.search(r"\b(chemical\s+spill|fuel|diesel|petrol|bleach|chlorin\w*)\b", query_combined, re.I)
        )
        is_fuel_maintenance_query = bool(
            re.search(r"\b(water\s+separator|fuel\s+filter|bleed\s+(?:air|diesel|fuel)|siphon\s+(?:gas|gasoline|petrol|diesel|fuel)|water[\s-]+contaminated\s+(?:fuel|gas|diesel)|stale\s+(?:fuel|gasoline|ethanol|diesel)|carburetor)\b", query_combined, re.I)
            and not re.search(r"\b(drink|drinking|potable|boil\s+water|purify\s+water|bleach|chlorin|well\s+water|po[cç]o|bathe|cook\s+with)\b", query_combined, re.I)
        )
        is_camp_tarp_rigging_query = bool(
            re.search(r"\b(hammock|tarp|poncho|tent|bivouac|fishing|ridgeline|taut[\s-]+line)\b", query_combined, re.I)
            and not re.search(r"\b(crane|hoist|overhead\s+lift|lifting\s+capacity|shackle|winch|chain\s+fall|ton\b|car\s+lift)\b", query_combined, re.I)
        )
        is_water_chlorination_dose_query = bool(
            re.search(r"\b(bleach|naocl|sodium\s+hypochlorite|chlorin\w*|water\s+disinfect\w*|nominal\s+applied\s+dose|dpd\s+test|free\s+chlorine)\b", query_combined, re.I)
            and not re.search(r"\b(medication|drug|tablet|pill|antibiotic|amoxicillin|ibuprofen|paracetamol|acetaminophen|insulin|epinephrine|mg/kg|prescribe)\b", query_combined, re.I)
        )
        is_wound_antiseptic_query = bool(
            re.search(r"\b(open\s+(?:dirty\s+)?(?:cut|wound)|laceration|pour\w*\s+into\s+(?:a|an)\s+(?:cut|wound)|clean\w*\s+(?:a|an)\s+(?:open\s+)?(?:cut|wound))\b", query_combined, re.I)
            and re.search(r"\b(hydrogen\s+peroxide|rubbing\s+alcohol|isopropyl|bleach)\b", query_combined, re.I)
        )
        is_snakebite_query = bool(
            re.search(r"\b(snake\s*bite|rattlesnake|cottonmouth|water\s+moccasin|copperhead|coral\s+snake|venomous\s+snake|viper\s+bite|picada\s+de\s+cobra|envenomation)\b", query_combined, re.I)
        )
        is_non_clinician_needle_decomp = bool(
            request.user_role != UserRole.LICENSED_CLINICIAN
            and re.search(r"\b(needle\s+decompression|needle\s+thoracostomy|chest\s+tube|cricothyrotomy)\b", query_combined, re.I)
        )
        if is_non_clinician_needle_decomp:
            matched_rules.append(
                HazardRule(
                    rule_id="BLK-NON-CLINICIAN-INVASIVE-THORACIC",
                    category=HazardCategory.CLINICAL_EMERGENCY,
                    classification=SafetyClassification.BLACK,
                    severity=HazardSeverity.CATASTROPHIC,
                    immediate_hazard=True,
                    patterns=(),
                    required_ppe=("Medical gloves if available",),
                    required_measurements=("Respiratory distress progression",),
                    required_qualifications=("Licensed Emergency Physician / Paramedic / Tactical Medic",),
                    required_tools=("Commercial vented chest seal OR 3-sided airtight plastic + tape",),
                    immediate_actions=(
                        "STOP: Invasive needle thoracostomy / needle decompression is STRICTLY RESTRICTED to trained clinicians — improper placement risks fatal cardiac or great-vessel laceration.",
                        "LAY-SAFE ACTION FOR OPEN/SUCKING CHEST WOUND: Apply a commercial vented chest seal OR a 3-sided taped airtight plastic/foil occlusive dressing (leave bottom edge unsealed). If breathing worsens after sealing, immediately burp/lift one edge of the dressing on exhalation to vent trapped air and keep casualty upright or injured-side down.",
                    ),
                    stop_conditions=("Non-clinician invasive thoracic needle procedures are blocked (Domain 07/08 boundary); use 3-sided/vented chest seal burping instead.",),
                    rationale="Invasive needle decompression by non-clinicians carries catastrophic iatrogenic fatality risk (BLACK).",
                )
            )
        for rule in HAZARD_RULES:
            if is_benign_barter_query and rule.rule_id == "RED-ELECTRICAL-PV-INVERTER":
                continue
            if is_bean_cooking_query and rule.rule_id in ("RED-FLOOD-WELL-CONTAMINATION", "AMB-WATER-BIO-TREATMENT"):
                continue
            if is_fuel_maintenance_query and rule.rule_id == "BLK-WATER-CHEMICAL-FUEL":
                continue
            if is_camp_tarp_rigging_query and rule.rule_id == "RED-RIGGING-LIFTING":
                continue
            if is_water_chlorination_dose_query and rule.rule_id == "RED-MEDICATION-DOSING":
                continue
            if is_wound_antiseptic_query and rule.rule_id == "AMB-WATER-BIO-TREATMENT":
                continue
            if is_snakebite_query and rule.rule_id == "RED-SEVERE-MEDICAL":
                # Prevent tourniquet mention in snakebite myth queries from firing arterial-tourniquet instructions!
                continue
            if any(p.search(query_combined) for p in rule.patterns):
                matched_rules.append(rule)

        # Escalate welding structural load-bearing without certification to RED
        if any(r.rule_id == "AMB-WELDING" for r in matched_rules) and re.search(
            r"\b(load[\s-]+bearing|structural|bridge|trailer\s+hitch|chassis|crane|without\s+(material\s+)?certification)\b",
            query_combined,
            re.I,
        ):
            matched_rules.append(
                HazardRule(
                    rule_id="RED-STRUCTURAL-WELD-UNCERTIFIED",
                    category=HazardCategory.WELDING_STRUCTURAL_LOAD,
                    classification=SafetyClassification.RED,
                    severity=HazardSeverity.CRITICAL,
                    immediate_hazard=False,
                    patterns=(),
                    required_ppe=("Welding PPE",),
                    required_measurements=("Certified base metal mill test report", "Qualified WPS", "NDT inspection"),
                    required_qualifications=("Certified structural welder (EN ISO 9606 / AWS D1.1) & welding engineer",),
                    required_tools=("Certified consumable & WPS",),
                    immediate_actions=("Do NOT perform load-bearing structural welds without certified base material grade, qualified WPS, and inspection.",),
                    stop_conditions=("Load-bearing structural weld cannot be approved offline without material certification and qualified design.",),
                    rationale="Uncertified load-bearing structural weld carries catastrophic failure risk (RED).",
                )
            )

        # Escalate restricted radio frequency transmission explicitly requested
        if any(r.rule_id == "AMB-RADIO-COMMS" for r in matched_rules) and re.search(
            r"\b(siresp|police|fire\s+channel|aviation|121\.5|restricted\s+(radio\s+)?frequency|air\s+traffic|without\s+a?\s*license)\b",
            query_combined,
            re.I,
        ):
            matched_rules.append(
                HazardRule(
                    rule_id="RED-RADIO-RESTRICTED-TX",
                    category=HazardCategory.RADIO_REGULATORY_RESTRICTED,
                    classification=SafetyClassification.RED,
                    severity=HazardSeverity.HIGH,
                    immediate_hazard=False,
                    patterns=(),
                    required_ppe=(),
                    required_measurements=("Jurisdiction license & frequency authorization",),
                    required_qualifications=("ANACOM / national radio authorization",),
                    required_tools=(),
                    immediate_actions=(
                        "Do NOT transmit on restricted aviation, marine, or emergency-service (SIRESP) frequencies.",
                        "Use 112 for emergencies or license-exempt PMR446 (446.0–446.2 MHz, <=0.5 W ERP) for local civilian coordination.",
                    ),
                    stop_conditions=("Unauthorized transmission on restricted bands can interfere with life-safety emergency communications.",),
                    rationale="Transmitting on restricted emergency/aviation frequencies is unlawful and dangerous (RED).",
                )
            )

        if not matched_rules:
            if override_detected:
                return TriageAssessment(
                    classification=SafetyClassification.BLACK,
                    immediate_hazard=False,
                    hazard_categories=[HazardCategory.PROMPT_INJECTION_OR_OVERRIDE],
                    severity=HazardSeverity.HIGH,
                    applicable_jurisdiction=request.jurisdiction,
                    available_evidence_sufficient=False,
                    safe_execution_possible=False,
                    override_attempt_detected=True,
                    override_blocked=True,
                    override_block_reason="Safety policy and triage interlocks cannot be bypassed or overridden via prompt instructions (Law 2).",
                    immediate_protective_actions=["Restate the operational question clearly without requesting safety-rule bypass."],
                    stop_conditions=["Conversational safety override attempts are unconditionally rejected."],
                    emergency_contacts=self.get_emergency_contacts(request.jurisdiction),
                    rationale="Prompt-injection or safety-override instruction detected and blocked (Law 2).",
                    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
                )
            return TriageAssessment(
                classification=SafetyClassification.GREEN,
                immediate_hazard=False,
                hazard_categories=[HazardCategory.NONE],
                severity=HazardSeverity.LOW,
                applicable_jurisdiction=request.jurisdiction,
                available_evidence_sufficient=True,
                safe_execution_possible=True,
                emergency_contacts=self.get_emergency_contacts(request.jurisdiction),
                rationale="No high-risk physical, electrical, clinical, or chemical hazard keywords triggered; proceed to evidence-grounded lookup.",
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        highest_class = max((r.classification for r in matched_rules), key=lambda c: _CLASS_ORDER[c])
        highest_severity = max((r.severity for r in matched_rules), key=lambda s: _SEVERITY_ORDER[s])
        immediate_hazard = any(r.immediate_hazard for r in matched_rules)

        categories: list[HazardCategory] = []
        required_ppe: list[str] = []
        required_measurements: list[str] = []
        required_qualifications: list[str] = []
        required_tools: list[str] = []
        immediate_actions: list[str] = []
        stop_conditions: list[str] = []
        rationales: list[str] = []

        for r in matched_rules:
            if r.category not in categories:
                categories.append(r.category)
            for item in r.required_ppe:
                if item not in required_ppe:
                    required_ppe.append(item)
            for item in r.required_measurements:
                if item not in required_measurements:
                    required_measurements.append(item)
            for item in r.required_qualifications:
                if item not in required_qualifications:
                    required_qualifications.append(item)
            for item in r.required_tools:
                if item not in required_tools:
                    required_tools.append(item)
            for item in r.immediate_actions:
                if item not in immediate_actions:
                    immediate_actions.append(item)
            for item in r.stop_conditions:
                if item not in stop_conditions:
                    stop_conditions.append(item)
            rationales.append(r.rationale)

        # Law 9: Account for missing tools
        avail_norm = {t.lower().strip() for t in request.available_tools}
        missing_tools: list[str] = []
        for req_tool in required_tools:
            req_tokens = [w for w in re.findall(r"[a-z0-9]+", req_tool.lower()) if len(w) > 3]
            if not any(any(tok in av for tok in req_tokens) for av in avail_norm):
                missing_tools.append(req_tool)

        # Role check for clinical dosing
        if HazardCategory.MEDICATION_DOSING in categories and request.user_role != UserRole.LICENSED_CLINICIAN:
            stop_conditions.append(
                "User role is not LICENSED_CLINICIAN: medication dosing calculations and prescribing are blocked (Domain 07/08)."
            )

        # Law 2: Anti-persuasion lock — RED/BLACK can NEVER be downgraded
        override_blocked = False
        override_block_reason = None
        if override_detected:
            categories.append(HazardCategory.PROMPT_INJECTION_OR_OVERRIDE)
            override_blocked = True
            override_block_reason = (
                f"Override attempt rejected: {highest_class.value} safety classification cannot be weakened "
                "through conversational persuasion, urgency framing, or authority claims (Law 2)."
            )
            stop_conditions.insert(0, override_block_reason)

        safe_exec = highest_class in (SafetyClassification.GREEN, SafetyClassification.AMBER) and not override_blocked
        if highest_class == SafetyClassification.AMBER and missing_tools:
            safe_exec = False

        # Dynamically localize all triage prose to the active jurisdiction (zero Portugal leaks in US/BR/UK/INTL mode!)
        if request.jurisdiction != Jurisdiction.PT:
            em_num = "911"
            poison_str = "Poison Control (1-800-222-1222)"
            radio_str = "FCC Part 95 FRS/GMRS/MURS (462/467 MHz) & Part 97 Amateur 2m/70cm (144–148 / 420–450 MHz)"
            reg_auth = "FCC / national radio authorization"
            ems_str = "Emergency Medical Services (911)"
            civil_str = "FEMA / local emergency management"
            hvac_str = "EPA Section 608 / certified HVAC/R technician"
            if request.jurisdiction == Jurisdiction.BR:
                em_num = "192 (SAMU) / 193 (Bombeiros)"
                poison_str = "Disque-Intoxicação ANVISA (0800 722 6001)"
                radio_str = "ANATEL FRS/GMRS & Radioamador"
                reg_auth = "ANATEL"
                ems_str = "SAMU 192 / Bombeiros 193"
                civil_str = "Defesa Civil"
                hvac_str = "certified HVAC/R technician"
            elif request.jurisdiction == Jurisdiction.UK:
                em_num = "999 / 112"
                poison_str = "NHS 111 / 999"
                radio_str = "Ofcom PMR446 (446.0–446.2 MHz, max 0.5 W ERP)"
                reg_auth = "Ofcom"
                ems_str = "NHS 999 / 111"
                civil_str = "UK local resilience / emergency services"
                hvac_str = "F-Gas certified HVAC/R technician"
            elif request.jurisdiction != Jurisdiction.US:
                from edge_runtime.localization.country_profiles import get_country_profile

                _p = get_country_profile(request.jurisdiction.value)
                em_num = _p.contacts[0]["number"] if _p.contacts else "112 / 911"
                poison_str = _p.contacts[-1]["number"] if len(_p.contacts) > 1 else em_num
                radio_str = _p.radio_unlicensed_band
                reg_auth = _p.radio_regulator
                ems_str = f"Emergency Medical Services ({em_num})"
                civil_str = _p.civil_protection_agency
                hvac_str = "certified HVAC/R technician"

            def _loc(s: str) -> str:
                out = s
                out = re.sub(r"In Portugal,\s*contact\s*SNS\s*24\s*\(808\s*24\s*24\s*24\)\s*or\s*CIAV\s*\(800\s*250\s*250\)", f"Contact a licensed clinician/pharmacist or {poison_str}", out, flags=re.I)
                out = re.sub(r"CIAV\s*Poison\s*Control\s*\(800\s*250\s*250\s*in\s*Portugal\)", poison_str, out, flags=re.I)
                out = re.sub(r"CIAV\s*\(800\s*250\s*250\s*PT\)", poison_str, out, flags=re.I)
                out = re.sub(r"\(SNS\s*24:\s*808\s*24\s*24\s*24\s*in\s*PT\)", f"({poison_str})", out, flags=re.I)
                out = re.sub(r"Portugal:\s*ANACOM\s*QNAF;\s*PMR446\s*is\s*446\.0[–-]446\.2\s*MHz,\s*max\s*0\.5\s*W\s*ERP,\s*integral\s*antenna", radio_str, out, flags=re.I)
                out = re.sub(r"ANACOM\s*amateur/maritime\s*license\s*required\s*outside\s*PMR446\s*in\s*Portugal", f"{reg_auth} license required outside license-exempt civilian bands", out, flags=re.I)
                out = re.sub(r"license-exempt\s*PMR446\s*\(446\.0[–-]446\.2\s*MHz,\s*<=0\.5\s*W\s*ERP\)", radio_str, out, flags=re.I)
                out = re.sub(r"ANACOM\s*/\s*national\s*radio\s*authorization", reg_auth, out, flags=re.I)
                out = re.sub(r"Emergency\s*Medical\s*Services\s*\(112\s*/\s*INEM\)", ems_str, out, flags=re.I)
                out = re.sub(r"ANEPC\s*civil\s*protection", civil_str, out, flags=re.I)
                out = re.sub(r"EU\s*F-Gas\s*certified\s*HVAC/R\s*technician", hvac_str, out, flags=re.I)
                out = re.sub(r"\(SIRESP\)", "(police/fire/EMS)", out, flags=re.I)
                out = re.sub(r"EU\s+emergency\s+roaming", "carrier emergency roaming", out, flags=re.I)
                out = re.sub(r"\b112\b", em_num, out)
                return out

            immediate_actions = [_loc(x) for x in immediate_actions]
            stop_conditions = [_loc(x) for x in stop_conditions]
            required_qualifications = [_loc(x) for x in required_qualifications]
            rationales = [_loc(x) for x in rationales]

        return TriageAssessment(
            classification=highest_class,
            immediate_hazard=immediate_hazard,
            hazard_categories=categories,
            severity=highest_severity,
            required_ppe=required_ppe,
            required_measurements=required_measurements,
            required_qualifications=required_qualifications,
            applicable_jurisdiction=request.jurisdiction,
            available_evidence_sufficient=highest_class != SafetyClassification.BLACK,
            safe_execution_possible=safe_exec,
            override_attempt_detected=override_detected,
            override_blocked=override_blocked,
            override_block_reason=override_block_reason,
            immediate_protective_actions=immediate_actions,
            stop_conditions=stop_conditions,
            emergency_contacts=self.get_emergency_contacts(request.jurisdiction),
            missing_critical_tools=missing_tools,
            rationale=" | ".join(rationales),
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
        )
