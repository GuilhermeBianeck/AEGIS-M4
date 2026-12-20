"""Quantitative Engineering Specification Tables, Portugal/EU Metric & Code Adaptations, and Primary Textbook Links for all 36 Field Manuals."""

from __future__ import annotations

from typing import Any

FIELD_MANUAL_LITERATURE_SUPPLEMENTS: dict[str, dict[str, Any]] = {
    # ==========================================================================
    # 1. CONSTRUCTION, MASONRY, CONCRETE, LIME MORTAR, ROOFING & CARPENTRY (5)
    # ==========================================================================
    "FM-CONST-01": {
        "primary_literature_doc_ids": (
            "USARMY-FM5-428-CONCRETE-MASONRY",
            "USARMY-FM5-428-MORTAR-MATERIALS",
            "FEMA-P2055-STRUCTURAL",
        ),
        "literature_search_query": "concrete mix water cement ratio mortar masonry curing sand aggregate",
        "reference_specs_table": (
            {
                "application": "Traditional Rubble Stone / Taipa / Soft Brick Repointing",
                "volumetric_ratio": "1 NHL 3.5 Hydraulic Lime : 3 Sharp Sand (0-4 mm)",
                "w_c_or_consistence": "Stiff plastic (no bleed water); mist cure 14 d",
                "target_strength_class": "EN 998-2 M2.5–M3.5 (breathable vapor-open)",
            },
            {
                "application": "Clay Brick & Concrete Block Laying Mortar",
                "volumetric_ratio": "1 CEM II 32.5N : 1 Hydrated Lime : 6 Masonry Sand",
                "w_c_or_consistence": "Workable trowel bead; 10–12 mm bed joint",
                "target_strength_class": "EN 998-2 Class M5 (ASTM Type N equivalent)",
            },
            {
                "application": "Non-Spanning Slab / Generator Pad / Footing Concrete",
                "volumetric_ratio": "1 CEM II 32.5/42.5 : 2 Sharp Sand : 3 Gravel (10-20 mm)",
                "w_c_or_consistence": "w/c mass ratio <= 0.50–0.55 (~25–35 mm hand slump)",
                "target_strength_class": "EN 206 C20/25 (~25 MPa @ 28 d; >=45 mm rebar cover)",
            },
            {
                "application": "Fence Post / Non-Structural Blinding Concrete",
                "volumetric_ratio": "1 CEM II 32.5N : 3 Sand : 5 Gravel",
                "w_c_or_consistence": "w/c <= 0.60; tamped in 150 mm lifts",
                "target_strength_class": "EN 206 C12/15 (~15 MPa @ 28 d)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "FM 5-428 specifies US ASTM Type I/II Portland cement and Type N/S masonry mortars in cubic feet/gallons; in Portugal/EU use EN 197-1 CEM II/B-L 32.5N (limestone Portland) for general masonry/pads and EN 459-1 NHL 3.5 (Cal Hidráulica Natural) on pre-1950 granite/schist/limestone/taipa walls.",
            "Coastal Portugal (Atlantic salt spray <5 km inland) corresponds to Eurocode 2 Exposure Class XS1: require >=45–50 mm concrete cover over B500NR steel rebar and wash marine chlorides out of sand completely.",
        ),
    },
    "FM-CONST-02": {
        "primary_literature_doc_ids": (
            "USARMY-FM5-426-CARPENTRY",
            "FEMA-P2064-SHELTER-THERMAL",
            "FEMA-P737-WILDFIRE-HOME-ENVELOPE",
        ),
        "literature_search_query": "roof framing rafters sheathing flashing tarping ridge weatherproofing",
        "reference_specs_table": (
            {
                "component": "Emergency Roof Tarp Sheet",
                "specification": "HDPE/PVC woven >= 170–220 g/m² UV-stabilized",
                "overlap_or_spacing": ">= 600 mm overlap UP AND OVER roof ridge peak",
                "fastening_rule": "Never nail bare tarp; wrap 3 turns around wood batten",
            },
            {
                "component": "Perimeter & Slope Wind Battens (Ripas)",
                "specification": "25 x 50 mm treated pine furring strips",
                "overlap_or_spacing": "Vertical battens every 600–900 mm aligned over rafters",
                "fastening_rule": "60–75 mm washer-head screws every 400 mm into rafters",
            },
            {
                "component": "Masonry Chimney / Parapet Step Flashing (Rufo)",
                "specification": "Lead (Code 4, 1.8 mm) or 0.7 mm zinc/aluminum",
                "overlap_or_spacing": ">= 25 mm mortar reglet chase depth; >= 100 mm headlap",
                "fastening_rule": "Lead wedges + neutral polyurethane/butyl roofing sealant",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Portuguese pitched roofs predominantly use curved ceramic Lusa/Marselha/Canudo clay tiles over discontinuous timber/precast concrete *ripas* rather than US plywood shingle decks (FM 5-426): slide upper tarp edge under sound upper ceramic tiles or anchor battens into *varas* (rafters), never into brittle hollow clay *abobadilha* blocks alone.",
            "Maintain >= 3.0 m clearance from E-REDES 230/400 V overhead LV drop cables (*baixadas aéreas*) before stepping onto any roof.",
        ),
    },
    "FM-CONST-03": {
        "primary_literature_doc_ids": (
            "USARMY-FM5-426-CARPENTRY",
            "USARMY-FM5-426-TIMBER-SHORING",
            "USARMY-FM5-125-RIGGING",
        ),
        "literature_search_query": "joist framing beam post bracing splice header sole plate load",
        "reference_specs_table": (
            {
                "structural_element": "Joist Sistering Splice (Reforço Lateral de Viga)",
                "minimum_dimension": "Match full original joist depth (e.g. 50x180 or 75x200 mm)",
                "geometric_limit": "Overlap >= 900 mm past each side of crack (full span ideal)",
                "fastener_schedule": "Staggered W-pattern M10/M12 bolts or 90 mm structural screws @ 300 mm",
            },
            {
                "structural_element": "Vertical Dead-Shore Post (Prumo de Escoramento)",
                "minimum_dimension": "100 x 100 mm solid timber (up to 2.5 m) or 150 x 150 mm (up to 3.7 m)",
                "geometric_limit": "Slenderness L/d <= 25; plumb deviation < 5 mm per 2.0 m",
                "fastener_schedule": "2-axis diagonal 25x150 mm sway braces + top/bottom nailed cleats",
            },
            {
                "structural_element": "Sole Plate & Opposing Folding Wedges",
                "minimum_dimension": ">= 50 mm thick x 300 mm wide continuous timber sole plate",
                "geometric_limit": "Hardwood wedges cut at 1:6 taper driven simultaneously from both sides",
                "fastener_schedule": "Lock wedges with side keeper blocks once snug (max lift <= 3 mm/day)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Convert FM 5-426 US nominal lumber ('2x8', '4x4' = 38x184 mm, 89x89 mm) to European metric structural sawn softwood (*Pinho Bravo* C18/C24 per Eurocode 5 EN 1995-1-1: 50x150, 75x200, 100x100 mm).",
            "In older Portuguese buildings with hollow ceramic-pot slab floors (*lajes aligeiradas de vigotas e abobadilhas*), NEVER rest a vertical shore post between precast concrete *vigotas* — span a heavy timber sole plate perpendicular across >= 3 *vigotas* or down to ground bearing.",
        ),
    },
    "FM-CONST-04": {
        "primary_literature_doc_ids": (
            "USARMY-FM5-428-CONCRETE-MASONRY",
            "FEMA-FLOOD-MOLD-RECOVERY",
            "FEMA-READY-FLOOD-2020",
        ),
        "literature_search_query": "drainage foundation footing moisture grading water table",
        "reference_specs_table": (
            {
                "zone": "Exterior Soil Surface Apron",
                "slope_or_offset": ">= 5% outward fall (150 mm drop over first 3.0 m)",
                "material_spec": "Compacted low-permeability soil or ventilated stone apron",
                "critical_constraint": "Keep finished grade >= 150 mm below interior floor / wood sill",
            },
            {
                "zone": "Perimeter French-Drain Trench Offset",
                "slope_or_offset": ">= 400–600 mm horizontally outside shallow wall footing edge",
                "material_spec": "1–2% longitudinal downhill fall (10–20 mm drop per meter)",
                "critical_constraint": "NEVER undercut the 45° footing load-distribution plane; max depth <= 1.2 m unshored",
            },
            {
                "zone": "Filter Envelope & Perforated Pipe",
                "slope_or_offset": "Holes oriented at 4 o'clock & 8 o'clock FACING DOWN",
                "material_spec": "Non-woven geotextile (120–150 g/m²) + washed 16–32 mm gravel + DN100 rigid pipe",
                "critical_constraint": "Wrap geotextile fully over gravel ('burrito') so clay silt cannot blind voids",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Traditional Portuguese granite/limestone farmhouses (*casas de pedra sem fundação profunda*) often lack damp-proof courses: never seal rising-damp walls with plastic paint or cement render; dig a ventilated exterior pebble drain (*caixa de ar / dreno perimetral*) so wall bases evaporate freely.",
            "Under Portuguese/EU trench safety rules (DL 50/2005), unshored vertical trenches deeper than 1.20 m are strictly prohibited due to instant fatal cave-in risk in winter-saturated clays.",
        ),
    },
    "FM-CONST-05": {
        "primary_literature_doc_ids": (
            "USARMY-FM5-426-CARPENTRY",
            "USARMY-TC9-524-MACHINE-TOOLS",
            "USARMY-FM21-76-PDF-PUBLIC",
        ),
        "literature_search_query": "chisel plane saw sharpening bevel angle wood joint half lap",
        "reference_specs_table": (
            {
                "edge_tool": "Bench Chisel & Hand-Plane Iron (Formão / Plaina)",
                "primary_bevel_deg": "25° primary grind (back flattened to 0° mirror first)",
                "micro_bevel_deg": "30° honed micro-bevel (~2.5:1 bevel-length-to-thickness)",
                "abrasive_progression": "400 grit -> 1000 grit -> 3000 grit / leather strop",
            },
            {
                "edge_tool": "Bushcraft / Field Utility Knife",
                "primary_bevel_deg": "20° per side (40° inclusive; Scandi ~11–14° per side)",
                "micro_bevel_deg": "Light 22° ceramic/strop deburr",
                "abrasive_progression": "400/800 stone -> unglazed ceramic mug rim -> leather belt",
            },
            {
                "edge_tool": "Felling / Limbing Axe & Hatchet (Machado)",
                "primary_bevel_deg": "Convex 25–30° total inclusive wedge (cheeks thinned smooth)",
                "micro_bevel_deg": "Deburred convex apex (no fragile hollow grind!)",
                "abrasive_progression": "Single-cut bastard mill file + dual-grit puck stone",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Dense dry Iberian hardwoods (*Azinho*, *Sobro*, *Oliveira*, seasoned *Eucalipto*) chip 20° softwood chisel bevels: hone a 30–32° micro-bevel when mortising Portuguese hardwoods vs 25° for *Pinho*.",
            "Float glass (6–10 mm) + automotive waterproof silicon-carbide paper (*lixa de água* P400/P1000/P2500 available at any hardware/*drogaria*) delivers 0.01 mm reference flatness without expensive imported waterstones.",
        ),
    },
    # ==========================================================================
    # 2. HOUSE PROTECTION: WILDFIRE, FLOOD, SEISMIC & PASSIVE CPTED HARDENING (4)
    # ==========================================================================
    "FM-PROT-01": {
        "primary_literature_doc_ids": (
            "FEMA-P737-WILDFIRE-HOME-ENVELOPE",
            "FEMA-P737-WILDFIRE-DEFENSIBLE-SPACE",
            "ANEPC-ALDEIA-SEGURA-PT",
        ),
        "literature_search_query": "wildfire embers vents mesh roof eaves gutters defensible space",
        "reference_specs_table": (
            {
                "defense_ring": "Envelope & Attic/Eave Vents (FEMA P-737)",
                "distance_or_opening": "<= 3.0 mm (1/8 inch) galvanized or stainless metal wire mesh",
                "mandatory_action": "Screen 100% of attic, soffit, ridge, crawlspace & chimney vents; mortar open clay-tile birdstops",
                "rationale": "90% of WUI house losses start from wind-borne embers entering >3 mm gaps",
            },
            {
                "defense_ring": "Zone 0 Immediate Ignition-Free Apron",
                "distance_or_opening": "0 to 1.5 m around all exterior walls & decks",
                "mandatory_action": "Bare mineral gravel/stone pavers only; zero mulch, dry leaves, firewood, brooms, or gas bottles",
                "rationale": "Prevents smoldering ember beds from igniting siding, shutters, or window frames",
            },
            {
                "defense_ring": "Portugal Legal Rural Fuel Strip (DL 82/2021 SGIFR)",
                "distance_or_opening": ">= 50 m around isolated rural houses; >= 100 m around villages (*aglomerados*)",
                "mandatory_action": "Prune tree limbs up 4 m (or 50% height if <8 m); >= 10 m crown gap for pine/eucalyptus (>= 4 m other species)",
                "rationale": "Drops approaching crown fire to lower-intensity surface fire & protects evacuation/firefighter access",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Portugal Decreto-Lei n.º 82/2021 (SGIFR) legally mandates 50 m / 100 m fuel-management strips (*faixas de gestão de combustível*) with specific 10 m crown spacing for *Pinheiro-bravo* and *Eucalipto* (stricter than generic US FEMA P-737 30 ft Zone 1 rules!).",
            "Follow ANEPC *Aldeia Segura, Pessoas Seguras* evacuation orders early via 112 / civil-protection SMS; pull interior fabric curtains back from single-pane windows before evacuating so radiant heat through glass cannot ignite curtains.",
        ),
    },
    "FM-PROT-02": {
        "primary_literature_doc_ids": (
            "FEMA-READY-FLOOD-2020",
            "FEMA-FLOOD-MOLD-RECOVERY",
            "USARMY-EN5112-WASTE-SANITATION",
        ),
        "literature_search_query": "flood sandbag barrier backflow water electrical drying mold",
        "reference_specs_table": (
            {
                "dike_height_m": "0.30 m (Doorway Threshold Splash Barrier)",
                "required_base_width_m": "0.90 m (W = 3 x H pyramid)",
                "filled_bag_mass_kg": "15–18 kg (1/2 to 2/3 full coarse sand; neck folded under, untied)",
                "approx_bags_per_linear_m": "~18–22 bags per linear meter",
            },
            {
                "dike_height_m": "0.60 m (Ground-Floor Flood Dike)",
                "required_base_width_m": "1.80 m (3 bags wide at base tapering to 1 at crest)",
                "filled_bag_mass_kg": "15–18 kg tamped flat in staggered brick-bond courses",
                "approx_bags_per_linear_m": "~60–70 bags per linear meter + 0.15 mm poly sheet on wet face",
            },
            {
                "dike_height_m": "1.00 m (High-Water Perimeter Dike; max 1.2 m unbuttressed)",
                "required_base_width_m": "3.00 m (alternating lengthwise & crosswise courses)",
                "filled_bag_mass_kg": "15–18 kg; key bottom trench 100 mm into firm soil if possible",
                "approx_bags_per_linear_m": "~165–180 bags per linear meter",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In Portuguese masonry dwellings with ground-floor *quadro elétrico* / solar hybrid inverters, isolate BOTH the E-REDES main breaker AND PV DC isolator / LiFePO4 BMS disconnect from dry footing before water reaches floor level.",
            "After flood recession (FEMA Mold Recovery), open interior cavities within 24–48 h in humid Atlantic winters to prevent toxic *Stachybotrys*/*Aspergillus* growth, and never run petrol dewatering pumps inside basements (fatal CO).",
        ),
    },
    "FM-PROT-03": {
        "primary_literature_doc_ids": (
            "USARMY-FM5-426-CARPENTRY",
            "FEMA-P2064-ARE-YOU-READY",
            "FEMA-P2064-SHELTER-THERMAL",
        ),
        "literature_search_query": "door frame jamb hardware hinges window glazing shelter egress",
        "reference_specs_table": (
            {
                "entry_point": "Exterior Door Strike Plate & Hinges",
                "vulnerability_fixed": "12–18 mm factory trim screws ripping out of soft jamb",
                "hardening_spec": "75–90 mm x 4.5/5.0 mm hardened structural screws into king stud / M8 masonry anchors + heavy box strike",
                "fire_egress_constraint": "Zero effect on single-motion interior opening",
            },
            {
                "entry_point": "Euro-Profile Lock Cylinder (Canhão Europeu)",
                "vulnerability_fixed": "Cylinder snapping with pliers when protruding >3 mm",
                "hardening_spec": "EN 1303 anti-snap/anti-drill cylinder flush <= 2 mm with armored steel escutcheon (*espelho blindado*)",
                "fire_egress_constraint": "MANDATORY interior thumb-turn (*borboleta interior*) — never key-locked inside while occupied!",
            },
            {
                "entry_point": "Ground-Floor Glazing & Sliding Doors",
                "vulnerability_fixed": "Glass shatter & sliding track lift-out",
                "hardening_spec": "200–300 µm EN 356 P2A security laminate film under beading + snug hardwood track dowel + upper track anti-lift screws",
                "fire_egress_constraint": "Bedroom fire-escape shutter/dowel lifts tool-free from inside in <5 seconds",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "European exterior doors overwhelmingly use Euro-profile DIN 18252 / EN 1303 cylinders (unlike US cylindrical deadbolts in FM 5-426): ensure cylinder length matches door thickness + armor escutcheon flush (<= 2 mm projection) with an interior thumb-turn for smoke egress.",
            "Under Portuguese Penal Code (Código Penal), any lethal/injurious booby-trap, electrified fence/door, or concealed hazard constitutes severe criminal liability and endangers family members and INEM/Bombeiros.",
        ),
    },
    "FM-PROT-04": {
        "primary_literature_doc_ids": (
            "FEMA-P2064-ARE-YOU-READY",
            "USARMY-FM5-426-CARPENTRY",
            "ANEPC-PT-EMERG-2024",
        ),
        "literature_search_query": "earthquake water heater gas shutoff anchor furniture nonstructural",
        "reference_specs_table": (
            {
                "household_asset": "100–200 L Domestic Hot-Water Cylinder (Termoacumulador)",
                "anchor_geometry": "2x galvanized 1.2 mm steel straps wrapping full circumference at top 1/3 and bottom 1/3",
                "fastener_spec": "M8x75 mm lag bolts into studs or M8/M10 expansion/chemical anchors into solid masonry",
                "secondary_requirement": "Braided flexible water/gas connectors (>= 300 mm slack loop)",
            },
            {
                "household_asset": "Tall Bookcases, Wardrobes & LiFePO4 Battery Racks",
                "anchor_geometry": "2x steel L-brackets at top framing rail into structural wall (never gypsum plasterboard plugs!)",
                "fastener_spec": "M6/M8 structural anchors; heavy items stored strictly on bottom shelf",
                "secondary_requirement": "Positive mechanical latches or 40 mm wooden lip cleats on pantry jar shelves",
            },
            {
                "household_asset": "Natural Gas / Bottled Butane-Propane (GPL) Supply",
                "anchor_geometry": "Chain GPL cylinders upright; stage dedicated wrench at exterior gas shutoff cock",
                "fastener_spec": "Quarter-turn ball valve (handle perpendicular to pipe = OFF)",
                "secondary_requirement": "Shut main gas ONLY if odor, hiss, spinning meter, or structural damage — tech reset required",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Lower Tagus Valley / Lisbon, Algarve, and Azores sit in high Eurocode 8 seismic zones (1755/1909/1980 fault systems); older Portuguese hollow-brick (*tijolo furado*) interior partitions require wide toggle/chemical sleeve anchors or through-bolting rather than plastic wall plugs.",
            "Portuguese bottled gas (*botijas de butano 13 kg / propano 11–45 kg*) has a clip-on/screw regulator shutoff lever: flip regulator lever OFF and chain spare bottles outdoors in ventilated shade (GPL is heavier than air and pools explosively in basements!).",
        ),
    },
    # ==========================================================================
    # 3. PLUMBING, WELLS, RAINWATER & OFF-GRID SANITATION DIY (4)
    # ==========================================================================
    "FM-PLUMB-01": {
        "primary_literature_doc_ids": (
            "USARMY-EN5111-WATER-PLUMBING",
            "USARMY-TM5-810-5-PLUMBING",
            "WHO-WEDC-WASH-TN01-15",
        ),
        "literature_search_query": "pipe repair compression coupling pvc solvent cement joint valve leak",
        "reference_specs_table": (
            {
                "joint_method": "Emergency EPDM Rubber + Dual Hose-Clamp Patch",
                "compatible_pipes": "Cold low-pressure Copper, Galvanized Steel, rigid PVC, PE (pinhole/hairline split)",
                "assembly_parameter": "3 mm EPDM rubber extending >= 25 mm past crack ends + 2–3 stainless worm clamps",
                "cure_or_pressure_limit": "Immediate restart; temporary <= 3–4 bar cold water only",
            },
            {
                "joint_method": "Brass Compression Coupling (União Bicone)",
                "compatible_pipes": "Copper, Multilayer (*Multicamada*), PEX (MANDATORY internal brass stiffener sleeve!)",
                "assembly_parameter": "Zero PTFE tape on nut threads! Hand-tight + 3/4 to 1.25 wrench turns on olive",
                "cure_or_pressure_limit": "Works on wet lines immediately; rated up to 10–16 bar",
            },
            {
                "joint_method": "Rigid PVC-U Solvent-Weld Socket",
                "compatible_pipes": "Dry matching PVC-U pressure pipe & socket ONLY (never PP/PE/PEX!)",
                "assembly_parameter": "Square cut + 15° chamfer + cleaner + cement + 1/4-turn push & hold 30 s",
                "cure_or_pressure_limit": ">= 2 h cure @ 20 °C (>= 12–24 h below 10 °C) before full mains pressure",
            },
            {
                "joint_method": "Tapered Threaded Brass/Galvanized (BSP / EN 10226)",
                "compatible_pipes": "1/2\", 3/4\", 1\" BSP male-to-female threaded fittings",
                "assembly_parameter": "4–6 clockwise wraps PTFE tape (or flax hemp + potable joint paste)",
                "cure_or_pressure_limit": "Immediate pressure test; do not over-torque split female brass bosses",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "US manuals (TM 5-810-5 / EN 5111) specify NPT 60° threads and inch copper (`1/2 in OD = 5/8 in`); Portugal/EU uses metric copper (`15, 18, 22, 28 mm`), Multilayer (`16x2.0, 20x2.0 mm`), HDPE (`PEAD PN10/16 20/25/32 mm`), and BSP/ISO 7-1 55° threads (1/2\", 3/4\") — NEVER cross-thread NPT onto BSP above 1/2\"!",
            "Flax hemp (*linho de canalizador*) + potable sealing paste remains standard across Portugal on brass/galvanized BSP threads because it allows slight micro-alignment back-turning without leaking (unlike PTFE tape).",
        ),
    },
    "FM-PLUMB-02": {
        "primary_literature_doc_ids": (
            "WHO-WEDC-WASH-TN01-15",
            "WHO-HWTS-SODIS-BIOSAND-2011",
            "USARMY-TM5-810-5-PLUMBING",
        ),
        "literature_search_query": "rainwater harvesting roof storage tank filtration disinfection turbidity",
        "reference_specs_table": (
            {
                "roof_catchment_m2": "50 m² Cottage / Shed Roof",
                "first_flush_divert_liters": "50–100 L dirty first-flush diverted (1–2 L per m²)",
                "dn110_pipe_chamber_length": "1 vertical DN110 pipe = ~8.5 L/m (use 60–100 L food-safe drum with ball seat)",
                "yield_per_10mm_rain": "~425 L net clean harvest per 10 mm rainfall (at 0.85 runoff efficiency)",
            },
            {
                "roof_catchment_m2": "120 m² Family House Roof",
                "first_flush_divert_liters": "120–240 L dirty first-flush diverted after dry summer dust",
                "dn110_pipe_chamber_length": "200 L food-grade HDPE barrel diverter + 2 mm slow reset drip valve",
                "yield_per_10mm_rain": "~1,020 L net harvest per 10 mm rainfall",
            },
            {
                "roof_catchment_m2": "Storage & Bio-Barrier Spec",
                "first_flush_divert_liters": "1.0 mm 304/316 stainless mesh on gutter inlet & tank overflow",
                "dn110_pipe_chamber_length": "100% opaque tank (blocks photosynthetic algae)",
                "yield_per_10mm_rain": "Mandatory boil (1 min) or chlorine (0.5 mg/L free Cl2 @ 30 min) before drinking",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Mediterranean Portugal experiences 3–4 dry summer months accumulating Saharan dust, bird guano, and pollen on clay tiles: divert >= 2 L/m² on the first autumn storm (*primeiras chuvas de setembro/outubro*).",
            "Many pre-1990 Portuguese agricultural outbuildings used corrugated *fibrocimento* (asbestos-cement, Lusalite) sheets: NEVER harvest potable drinking rainwater from weathered asbestos-cement roofs.",
        ),
    },
    "FM-PLUMB-03": {
        "primary_literature_doc_ids": (
            "WHO-WEDC-WASH-TN01-15",
            "DOE-PUMPING-SOURCEBOOK-2ED",
            "USARMY-EN5111-WATER-PLUMBING",
        ),
        "literature_search_query": "well borehole hand pump suction head foot valve priming disinfection",
        "reference_specs_table": (
            {
                "site_elevation": "Sea Level (0 m — Coastal Portugal)",
                "atmospheric_pressure_kpa": "101.3 kPa (10.33 m theoretical vacuum column)",
                "max_practical_suction_lift": "7.0–7.5 m max vertical water-table-to-pump lift (NPSH + pipe friction)",
                "deeper_well_requirement": "If water >7.5 m deep: must use submerged cylinder, deep-well jet, or submersible pump",
            },
            {
                "site_elevation": "1,000 m Mountain (Serra da Estrela / Montemuro)",
                "atmospheric_pressure_kpa": "89.9 kPa (9.16 m theoretical vacuum column)",
                "max_practical_suction_lift": "6.0–6.5 m max practical suction lift",
                "deeper_well_requirement": "Pitcher pumps lose 1 m of suction lift per ~1,000 m altitude gain",
            },
            {
                "site_elevation": "Cup-Leather Piston Seal Molding",
                "atmospheric_pressure_kpa": "3.5–4.0 mm vegetable-tanned cowhide soaked 30 min warm water",
                "max_practical_suction_lift": "Wet-formed 12 h in cylinder-sized die; dressed with edible olive oil/tallow",
                "deeper_well_requirement": "NEVER use chrome-tanned shoe leather or petroleum motor oil in drinking wells",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Traditional Portuguese shallow dug wells (*poços de anéis de betão ou alvenaria de pedra*) must have a raised >= 0.5 m parapet, sealed cover slab, and >= 1.5 m outward-sloping concrete apron (*laje sanitária*) per WHO WEDC TN 01 before shock-chlorination dewatering.",
            "Never descend into a Portuguese *poço* or *mina de água* gallery to clear a foot valve — hypoxic CO2 / radon / H2S pockets (*ar viciado*) cause immediate unconsciousness.",
        ),
    },
    "FM-PLUMB-04": {
        "primary_literature_doc_ids": (
            "WHO-WEDC-WASH-TN01-15",
            "USARMY-EN5112-WASTE-SANITATION",
            "FAO-COMPOSTING-2003",
        ),
        "literature_search_query": "sanitation latrine excreta septic trap distance groundwater drainage",
        "reference_specs_table": (
            {
                "sanitation_element": "Pit Latrine / Fecal Burial Setback to Well or Spring",
                "minimum_dimension": ">= 30 m horizontal distance strictly DOWNHILL of water source",
                "vertical_water_table_gap": ">= 1.5 m unsaturated soil above seasonal high groundwater table",
                "pathogen_control": "Prevent bacterial/nitrate plume reaching drinking aquifer (WHO TN 05/13)",
            },
            {
                "sanitation_element": "Urine-Diverting Twin-Bucket Dry Toilet",
                "minimum_dimension": "20 L food-grade HDPE bucket + tight lid + separate urine funnel",
                "vertical_water_table_gap": "500 mL (2 cups) dry sawdust/peat/crushed leaves over EVERY fecal deposit",
                "pathogen_control": "Eliminates anaerobic ammonia stench, fly vector contact & liquid leachate",
            },
            {
                "sanitation_element": "Kitchen/Shower Greywater Mulch Basin",
                "minimum_dimension": "Straw/gravel grease trap -> subsurface discharge under >= 150 mm woodchip mulch",
                "vertical_water_table_gap": "Zero storage > 24 h (greywater turns septic/anaerobic after 24 h!)",
                "pathogen_control": "Irrigate fruit trees/ornamentals ONLY; NEVER touch raw salad greens or root crops",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In fractured granite/schist or karst limestone terrains common in Central/Northern Portugal and Algarve/Aire, fissured rock conducts contamination >30 m rapidly without sand filtration — use sealed twin-bucket dry containment rather than unlined pits near boreholes (*furos*).",
            "Use traditional Portuguese biodegradable potassium/olive-oil soap (*sabão azul e branco* without bleach/borax) when routing wash greywater to orchard mulch basins.",
        ),
    },
    # ==========================================================================
    # 4. WELDING, BRAZING, SOLDERING & NON-SHOP METALWORKING (5)
    # ==========================================================================
    "FM-WELD-01": {
        "primary_literature_doc_ids": (
            "USARMY-TM9-237-WELDING",
            "AWS-ISO-WELD-SAFETY",
        ),
        "literature_search_query": "shielded metal arc welding electrode polarity amperage slag E6011 E6013 E7018",
        "reference_specs_table": (
            {
                "electrode_class": "AWS E6011 (Cellulosic Deep-Penetration)",
                "polarity": "DCEP (Reverse: Holder +) or AC",
                "amps_2_5mm_rod": "60–90 A",
                "amps_3_2mm_rod": "85–125 A (cuts through light rust/mill scale; whip-and-pause)",
            },
            {
                "electrode_class": "AWS E6013 / ISO E 38 0 R (Rutile Sheet/General)",
                "polarity": "AC, DCEN (thin sheet <2.5 mm), or DCEP",
                "amps_2_5mm_rod": "60–95 A",
                "amps_3_2mm_rod": "90–130 A (soft shallow arc; keep tight arc so slag doesn't flood toe)",
            },
            {
                "electrode_class": "AWS E7018 / ISO E 42 4 B (Basic Low-Hydrogen)",
                "polarity": "DCEP (Holder +) or high-OCV AC (>= 70–80 V OCV)",
                "amps_2_5mm_rod": "75–105 A",
                "amps_3_2mm_rod": "110–150 A (MUST keep dry/rebaked 300–350 °C; steady drag, never whip!)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In Portuguese/EU shops, electrodes carry EN ISO 2560-A codes alongside AWS: E6013 = `E 38 0 R 12` (the ubiquitous hardware-store *elétrodo rutilo 2.5 mm*) and E7018 = `E 42 4 B 42 H5` (*elétrodo básico*).",
            "A portable 230 V / 16 A Schuko domestic circuit in Portugal (`3.68 kVA` breaker limit) comfortably runs 2.5 mm rods at 75–95 A on a modern IGBT inverter welder, whereas 3.2 mm rods at >135 A may trip a 16 A B-curve breaker unless fed from a 20–32 A CEE blue workshop socket.",
        ),
    },
    "FM-WELD-02": {
        "primary_literature_doc_ids": (
            "USARMY-TM9-237-WELDING",
            "AWS-ISO-WELD-SAFETY",
        ),
        "literature_search_query": "flux cored arc welding polarity wire feed contact tip voltage spatter",
        "reference_specs_table": (
            {
                "wire_classification": "AWS E71T-GS (0.8 mm / .030 in Gasless Self-Shielded)",
                "mandatory_polarity": "DCEN (Straight: Gun -, Work Clamp +) — verify spool label!",
                "voltage_and_ctwd": "14.5–17.5 V | Stick-out (CTWD) = 12–16 mm | Knurled V-roll light tension",
                "pass_limit": "STRICTLY SINGLE-PASS ONLY on thin mild steel (1.2–4.8 mm); multi-pass cracks!",
            },
            {
                "wire_classification": "AWS E71T-11 (0.8 mm / 0.9 mm Gasless Self-Shielded)",
                "mandatory_polarity": "DCEN (Gun -, Work Clamp +)",
                "voltage_and_ctwd": "15.5–19.5 V | Stick-out (CTWD) = 13–19 mm | 10–15° drag angle",
                "pass_limit": "Multi-pass permitted up to ~9.5–12.7 mm plate (chip all slag between passes!)",
            },
            {
                "wire_classification": "Degreaser Safety Interlock",
                "mandatory_polarity": "ZERO chlorinated brake cleaner within 15 m of welding arc UV",
                "voltage_and_ctwd": "Arc UV + trichloroethylene/perchloroethylene -> lethal Phosgene (COCl2) gas",
                "pass_limit": "Clean exclusively with grinding, soap/water, or fully evaporated acetone",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "European 0.8 mm / 0.9 mm gasless flux-core spools (*fio fluxado sem gás*) sold for 230 V compact MIG/MAG machines require swapping the internal brass busbar jumpers inside the wire-feeder cabinet from MIG (`+` torch) to FCAW-S (`-` torch) before welding.",
            "Ideal for windy Atlantic coastal/farm repairs in Portugal where bottled Argon/CO2 is depleted or blown away by >8 km/h wind.",
        ),
    },
    "FM-WELD-03": {
        "primary_literature_doc_ids": (
            "USARMY-TM9-237-WELDING",
            "AWS-ISO-WELD-SAFETY",
        ),
        "literature_search_query": "gas metal tungsten arc welding distortion tacking shielding argon container explosion",
        "reference_specs_table": (
            {
                "process": "GMAW / MAG Mild Steel (ER70S-6 / G3Si1, 0.8 mm wire)",
                "shielding_gas_and_flow": "75–82% Argon / 18–25% CO2 (EN ISO 14175 M21) @ 10–14 L/min",
                "polarity_and_angle": "DCEP (Gun +, Clamp -) | 10° push angle | 8–12 mm stick-out",
                "base_prep": "Mill scale/rust ground bright; indoors/windscreened (<5 km/h draft)",
            },
            {
                "process": "GTAW / TIG Carbon & Stainless Steel (ER70S-2 / ER308L)",
                "shielding_gas_and_flow": "100% Pure Argon (ISO 14175 I1) @ 6–9 L/min (#6–#8 cup)",
                "polarity_and_angle": "DCEN (Torch -, Clamp +) | 2% Lanthanated (blue) tungsten ground lengthwise",
                "base_prep": "Surgical acetone wipe + stainless-only brush; zero oil/paint/oxide",
            },
            {
                "process": "Closed Drum / Fuel Tank Hard Interlock",
                "shielding_gas_and_flow": "PROHIBITED — NEVER weld, braze, plasma-cut, or grind empty fuel/oil drums",
                "polarity_and_angle": "Residual seam hydrocarbons vaporize and detonate fatally even years later",
                "base_prep": "Use cold mechanical shears/chisels or certified water-fill + N2/CO2 purge only",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In EU cylinder color coding (EN 1089-3), pure Argon has a **dark green** shoulder and Argon/CO2 M21 mix has a **bright green** shoulder — always read the neck collar label rather than body paint alone.",
            "Before welding on 12 V / 24 V tractors or vehicles, disconnect battery negative AND clamp work return directly onto the welded component within 150 mm of the joint.",
        ),
    },
    "FM-WELD-04": {
        "primary_literature_doc_ids": (
            "USARMY-TM9-237-WELDING",
            "USARMY-EN5111-WATER-PLUMBING",
        ),
        "literature_search_query": "oxyacetylene brazing cutting flame pressure regulator flashback oxygen",
        "reference_specs_table": (
            {
                "operation": "Acetylene Free-Gas Absolute Safety Ceiling",
                "fuel_pressure": "NEVER EXCEED 1.0 bar / 15 psig (103 kPa) line pressure!",
                "oxygen_pressure": "N/A (Acetylene >1.0 bar decomposes explosively without oxygen)",
                "flame_or_clearance": "Store cylinder upright >= 12 h before opening valve 1/2 to 3/4 turn max",
            },
            {
                "operation": "Oxy-Acetylene Mild-Steel Cutting (6–12 mm plate)",
                "fuel_pressure": "0.25–0.45 bar (4–7 psig) Acetylene",
                "oxygen_pressure": "1.7–2.8 bar (25–40 psig) Oxygen (back-seat cylinder valve fully open)",
                "flame_or_clearance": "Neutral preheat cones to bright cherry-orange (~870 °C) before squeezing O2 jet",
            },
            {
                "operation": "Capillary Silver Brazing (Cd-Free BAg-7 / ISO Ag 156, 56% Ag)",
                "fuel_pressure": "Oxy-fuel or MAP-Pro/Propane air-fuel torch",
                "oxygen_pressure": "Joint clearance = 0.05–0.13 mm (capillary wick zone)",
                "flame_or_clearance": "Flow temp ~620–650 °C (flux turns clear water-like; heat base metal, not rod!)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Under EN 1089-3 (Portugal/EU), Oxygen cylinder shoulders are **white** (right-hand thread) and Acetylene cylinder shoulders are **maroon/chestnut brown** (left-hand notched nut / stirrup) — fit EN 730-1 flashback arrestors (*válvulas anti-retorno corta-chamas*) at regulators.",
            "Use exclusively Cadmium-free silver brazing rods (`ISO 17672 Ag 145 / Ag 155`) and zero oil/grease anywhere near oxygen fittings.",
        ),
    },
    "FM-WELD-05": {
        "primary_literature_doc_ids": (
            "USARMY-TC9-524-MACHINE-TOOLS",
            "USARMY-TM9-237-WELDING",
        ),
        "literature_search_query": "twist drill tap thread pitch cutting speed file hacksaw spark test",
        "reference_specs_table": (
            {
                "metric_thread": "M5 x 0.8 / M6 x 1.0 (ISO Coarse)",
                "tap_drill_mm": "4.2 mm (M5) | 5.0 mm (M6)  [Formula: D - Pitch]",
                "hss_rpm_mild_steel": "~1,600 RPM (5 mm) | cutting oil + steady chip feed",
                "hss_rpm_stainless_304": "~800 RPM (5 mm) — firm feed so bit never rubs/work-hardens!",
            },
            {
                "metric_thread": "M8 x 1.25 / M10 x 1.5 (ISO Coarse)",
                "tap_drill_mm": "6.8 mm (M8) | 8.5 mm (M10)",
                "hss_rpm_mild_steel": "~1,150 RPM (6.8 mm) | ~940 RPM (8.5 mm)",
                "hss_rpm_stainless_304": "~550 RPM (6.8 mm) | ~450 RPM (8.5 mm)",
            },
            {
                "metric_thread": "M12 x 1.75 / M16 x 2.0 (ISO Coarse)",
                "tap_drill_mm": "10.2 mm (M12) | 14.0 mm (M16)  [Step-drill 5 mm pilot first!]",
                "hss_rpm_mild_steel": "~780 RPM (10.2 mm) | ~570 RPM (14.0 mm)",
                "hss_rpm_stainless_304": "~380 RPM (10.2 mm) | ~280 RPM (14.0 mm)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "TC 9-524 lists UNC/UNF fractional inch tap drills (#7, 5/16\", 27/64\"); in Portugal/EU 99% of machinery uses ISO Metric Coarse (`M = D - Pitch`), with occasional M10x1.25 / M12x1.25 fine pitch on Japanese/European automotive suspension & brake banjos (measure thread pitch before tapping!).",
            "Olive oil or animal tallow/lard (*banha de porco sem sal*) is a superb extreme-pressure boundary lubricant for hand-tapping and slow HSS drilling in steel when commercial cutting fluid is unavailable.",
        ),
    },
    # ==========================================================================
    # 5. MECHANICS: 4-STROKE, DIESEL, 2-STROKE, DRIVETRAIN & AC MOTORS (5)
    # ==========================================================================
    "FM-MECH-01": {
        "primary_literature_doc_ids": (
            "USARMY-TM9-2700-VEHICLES",
            "DOE-NLR-MICROGRID-GEN",
        ),
        "literature_search_query": "four stroke engine spark plug carburetor float jet compression ignition",
        "reference_specs_table": (
            {
                "checkpoint": "Crankcase Oil Level & Low-Oil Sensor",
                "nominal_spec": "SAE 10W-30 / 15W-40 API SJ+ to top of filler neck threads on level ground",
                "fault_symptom": "Zero spark when cranking despite healthy coil (sensor grounds ignition <10° tilt)",
                "austere_gauge_fallback": "Level frame horizontally with water-filled bottle before pulling cord",
            },
            {
                "checkpoint": "Spark Plug Gap & Ignition Coil Air-Gap",
                "nominal_spec": "Plug gap = 0.70–0.80 mm | Flywheel magneto coil air-gap = 0.25–0.35 mm",
                "fault_symptom": "Weak orange spark or misfire under load",
                "austere_gauge_fallback": "Standard hacksaw blade = ~0.65–0.70 mm (plug); business card = ~0.25 mm (coil)",
            },
            {
                "checkpoint": "OHV Valve Lash (Cold TDC Compression, Honda GX / Clones)",
                "nominal_spec": "Intake = 0.15 mm | Exhaust = 0.20 mm (cold @ TDC compression stroke)",
                "fault_symptom": "Hard kickback on pull cord (exhaust lash too wide disables auto-decompressor) or zero compression (tight)",
                "austere_gauge_fallback": "Aluminium beverage can wall = ~0.10–0.11 mm feeler strip",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Portuguese/EU portable generators regulate to **230 V / 50 Hz** (`3,000 RPM` mechanical governor on 2-pole alternators, vs 3,600 RPM / 60 Hz in US manuals): verify unloaded governor speed ~51.5–52.0 Hz settling to 49.5–50.5 Hz under load.",
            "European E5/E10 unleaded petrol (*Gasolina Simples 95*) absorbs moisture and phase-separates in 60–90 days: always drain carburetor float bowl via its bottom 10 mm drain screw before storing any generator >30 days.",
        ),
    },
    "FM-MECH-02": {
        "primary_literature_doc_ids": (
            "USARMY-TM9-2700-VEHICLES",
            "DOE-NLR-MICROGRID-GEN",
        ),
        "literature_search_query": "diesel fuel injection pump filter bleeding air water separator glow",
        "reference_specs_table": (
            {
                "subsystem": "Water Separator & Micron Fuel Filters",
                "healthy_spec": "Zero free-water layer or black *Hormoconis* microbial sludge in bowl",
                "failure_signature": "Power loss under load, filter clogged slimy brown/black, pump plunger rust seizure",
                "field_action": "Drain bowl sump daily on stored diesel; carry >= 3 spare primary/secondary cartridges",
            },
            {
                "subsystem": "Low-Pressure & Mechanical Injection Air Bleeding",
                "healthy_spec": "100% bubble-free diesel stream from Tank -> Filter Bleed -> Pump Body -> Mechanical Injectors",
                "failure_signature": "Cranks briskly with zero firing after running tank dry or filter change",
                "field_action": "Bleed low-to-high sequentially; NEVER crack 1,600–2,500 bar Common-Rail high-pressure lines!",
            },
            {
                "subsystem": "12 V Diesel Glow Plugs (Velas de Incandescência)",
                "healthy_spec": "0.6–1.5 Ω per unplugged glow plug to cylinder head (~10–18 A initial draw each)",
                "failure_signature": "Cold cranking emits thick white acrid unburned diesel vapor without catching",
                "field_action": "Check 50–80 A strip fuse, glow relay 12 V output, and individual plug Ω (`OL` = open dead plug)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "European road/agricultural diesel (*Gasóleo Rodoviário B7 / Gasóleo Agrícola Colorido*) contains up to 7% FAME biodiesel methyl-esters, which accelerates hygroscopic water absorption and microbial 'diesel bug' (*bactérias/fungos do gasóleo*) during >6-month storage — store tanks 98% full to minimize condensation headspace and drain water traps monthly.",
            "Keep a solid flat plywood/plank board beside older mechanical turbo-diesels to smother the air intake horn instantly in case of turbo-seal oil runaway.",
        ),
    },
    "FM-MECH-03": {
        "primary_literature_doc_ids": (
            "USARMY-TM9-2700-VEHICLES",
            "USARMY-TC9-524-MACHINE-TOOLS",
            "USARMY-FM21-76-PDF-PUBLIC",
        ),
        "literature_search_query": "two stroke engine lubrication fuel oil mixture carburetor exhaust port",
        "reference_specs_table": (
            {
                "parameter": "2-Stroke Fuel-to-Oil Mix (JASO-FD / ISO-L-EGD Synthetic)",
                "spec_1_to_50_modern": "1:50 (2.0%) = 20 mL oil per 1 L petrol | 100 mL per 5 L jerrycan",
                "spec_1_to_40_heavy_or_older": "1:40 (2.5%) = 25 mL oil per 1 L petrol | 125 mL per 5 L jerrycan",
                "critical_note": "NEVER use 4-stroke motor oil or straight petrol (piston seizes in <60 s!)",
            },
            {
                "parameter": "Saw Chain Round-File Diameter by Chain Pitch",
                "spec_1_to_50_modern": "3/8\" Low-Profile (Picco) -> 4.0 mm (5/32\") | .325\" Pitch -> 4.8 mm (3/16\")",
                "spec_1_to_40_heavy_or_older": "Full 3/8\" Forestry Pitch -> 5.2 mm (Stihl 13/64\") or 5.5 mm (7/32\")",
                "critical_note": "Hold 20% (1/5) of file diameter above top plate @ 25–30°; raker depth = 0.65 mm",
            },
            {
                "parameter": "Walbro / Zama Diaphragm Carburetor Baseline Needles",
                "spec_1_to_50_modern": "Typical factory baseline (verify OEM!): L = 1 to 1.25 turns out, H = 1 to 1.25 turns out",
                "spec_1_to_40_heavy_or_older": "Idle LA set so chain stays 100% stationary at warm idle; H rich enough to 4-stroke unloaded",
                "critical_note": "Over-leaning H screw causes catastrophic high-RPM overheating piston seizure!",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In Portugal, *motosserras* and *roçadoras* (brushcutters) are critical for mandatory DL 82/2021 spring fuel-strip clearing: NEVER operate steel brushcutter blades or chainsaws on dry rocky terrain during IPMA/ANEPC *Perigo de Incêndio Rural Muito Elevado / Máximo* days (stone-strike sparks ignite wildfires; law restricts machinery hours/use!).",
            "Rapeseed/sunflower cooking oil works cleanly as an emergency biodegradable *óleo de corrente* (bar-and-chain lube), though clean it before multi-month storage so it does not gum the oil pump.",
        ),
    },
    "FM-MECH-04": {
        "primary_literature_doc_ids": (
            "USARMY-TM9-2700-VEHICLES",
            "DOE-OSTI-BESS-BMS-SOH",
        ),
        "literature_search_query": "cooling radiator thermostat alternator battery voltage hydraulic brake bleeding",
        "reference_specs_table": (
            {
                "vehicle_system": "12 V Lead-Acid / AGM Battery & Alternator Voltage",
                "normal_reading": "Resting (2 h off): 12.6–12.7 V (100%), 12.2 V (50%) | Running: 13.8–14.5 V",
                "danger_or_fault": "<13.2 V running = no charge (belt/brushes/fuse) | >15.2 V = overcharge boiling battery/ECU!",
                "field_remedy": "Parasitic draw asleep must be <50 mA; isolate battery negative clamp when parked >5 days",
            },
            {
                "vehicle_system": "Pressurized Cooling System (50/50 Glycol-Water, ~1.1–1.4 bar cap)",
                "normal_reading": "88–98 °C normal operating temp; boiling point ~124 °C when pressurized",
                "danger_or_fault": "Opening hot cap drops pressure to 0 bar -> 115 °C coolant explodes into scalding steam!",
                "field_remedy": "Cabin heater MAX HOT immediately; cool 45 min until upper hose squeezes soft zero-pressure",
            },
            {
                "vehicle_system": "Hydraulic Disc/Drum Brake Fluid & Bleeding Sequence",
                "normal_reading": "Fresh sealed glycol DOT 3 / DOT 4 / DOT 5.1 ONLY (per reservoir cap)",
                "danger_or_fault": "Mineral oil / LHM / ATF / power-steering fluid destroys EPDM caliper seals -> total brake failure!",
                "field_remedy": "Bleed RR -> LR -> RF -> LF keeping master reservoir strictly above MIN",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Note for legacy Citroën hydro-pneumatic vehicles occasionally found in rural Portugal: green LHM mineral fluid systems must NEVER receive DOT glycol fluid, and standard DOT vehicles must NEVER receive LHM/mineral oil — always read reservoir cap embossing!",
            "Always chock wheels and place rated steel jack stands (*preguiças*) + removed road wheel under sill before working beneath any vehicle.",
        ),
    },
    "FM-MECH-05": {
        "primary_literature_doc_ids": (
            "DOE-PUMPING-SOURCEBOOK-2ED",
            "USNAVY-NEETS-MOD07-SOLIDSTATE",
            "USARMY-EN5111-WATER-PLUMBING",
        ),
        "literature_search_query": "single phase induction motor capacitor winding pump resistance overload",
        "reference_specs_table": (
            {
                "component": "Permanent Split-Capacitor (PSC) Run Capacitor (CBB60/CBB65)",
                "healthy_measurement": "Measured µF within ±5–6% of label (e.g., 16, 20, 25, 30 µF); Voltage >= 450 VAC",
                "fault_indication": "Bulged top, <90% rated µF, or open -> motor hums loudly and trips thermal cutout in 3–5 s",
                "replacement_rule": "Match exact µF (±5%); >= 450 VAC film run cap (NEVER use intermittent plastic electrolytic start cap as run cap!)",
            },
            {
                "component": "Single-Phase 3-Lead Stator Windings (Common C, Run R, Start S)",
                "healthy_measurement": "R(C-to-R) = lowest Ω (e.g. 2–6 Ω); R(C-to-S) = higher Ω (6–18 Ω); R(R-to-S) = R(C-R) + R(C-S)",
                "fault_indication": "OL (open winding) or shorted turn (near 0 Ω + instant breaker trip)",
                "replacement_rule": "Verify thermal cutout switch in Common lead isn't simply hot/open before condemning motor",
            },
            {
                "component": "Frame Earth Insulation & Mechanical Shaft Free-Spin",
                "healthy_measurement": "All leads to bare steel frame = OL (>2 MΩ on DMM; >=1 MΩ @ 500 V megger); shaft turns smoothly by hand",
                "fault_indication": "Low kΩ to frame trips 30 mA RCD (water ingress in submersible seal / terminal box)",
                "replacement_rule": "Dry wet surface motor stator at 60–75 °C gentle airflow 12 h & re-test insulation before energizing via 30 mA RCD",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Portuguese 230 V / 50 Hz borehole and surface centrifugal pumps (*bombas submersíveis e de superfície*) overwhelmingly use cylindrical white polypropylene `450 VAC 50/60 Hz` CBB60 run capacitors (`12.5 µF` to `40 µF` inside the control box or top terminal hood): keeping one spare matched capacitor for your well pump costs <€10 and prevents 80% of outage water losses!",
            "RTIEBT mandatory safety: every water pump circuit in Portugal MUST be protected by a working `30 mA` residual-current device (*diferencial 30 mA*) and green/yellow PE earth conductor.",
        ),
    },
    # ==========================================================================
    # 6. SUBSISTENCE WILDLIFE, FISHING, FIELD DRESSING & ZOONOSIS SAFETY (4)
    # ==========================================================================
    "FM-SUBS-01": {
        "primary_literature_doc_ids": (
            "USARMY-FM21-76-CH8-FOOD-PROCUREMENT",
            "USARMY-FM21-76-PDF-PUBLIC",
        ),
        "literature_search_query": "food procurement animal signs tracks trails snares habitats wind",
        "reference_specs_table": (
            {
                "field_factor": "Diurnal Thermal Wind Shift (Mountain/Valley Terrain)",
                "morning_condition": "Sunrise +1 h through afternoon: solar heating drives air UPSLOPE (approach from above/crosswind)",
                "evening_condition": "Sunset cooling through predawn: dense cool air drains DOWNSLOPE into valleys (approach from below/crosswind)",
                "survival_application": "Test micro-breeze every 15 min with light thread tied on stick",
            },
            {
                "field_factor": "Track & Dropping Age Assessment",
                "morning_condition": "<2–4 h Fresh: sharp damp soil grain edges, zero dew/cobwebs inside print, warm/moist aromatic scat",
                "evening_condition": ">24 h Old: rounded wind-crumbled print rims, leaf litter/rain pockmarks inside, dry crusted scat",
                "survival_application": "Focus effort exclusively on active ecotones showing fresh daily trails & water runs",
            },
            {
                "field_factor": "Caloric Return Priority (FM 21-76 Ch. 8)",
                "morning_condition": "Tier 1 Highest Net Return: Passive river/estuary fishing, crayfish, safe-season rocky shore gastropods",
                "evening_condition": "Tier 2 Small Game Corridors vs Tier 3 Exhausting Large-Game Pursuit (high injury/energy deficit risk)",
                "survival_application": "Never expend more kcal in pursuit than reliable expected edible yield",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In Portugal, strictly comply with ICNF (*Instituto da Conservação da Natureza e das Florestas*) hunting/fishing regulations during peacetime; in genuine life-threatening isolation, prioritize abundant non-protected river/coastal resources and watch out for aggressive wild boar (*javali — Sus scrofa*) sows with piglets in oak/chestnut *montado* and corn edges.",
            "Wear tick protection (*carraças* carry Mediterranean Spotted Fever — *febre escaro-nodular* / *Rickettsia conorii* — in Portuguese brushland; inspect skin and remove ticks straight upward with fine tweezers without crushing!).",
        ),
    },
    "FM-SUBS-02": {
        "primary_literature_doc_ids": (
            "USARMY-FM21-76-CH8-FOOD-PROCUREMENT",
            "USARMY-FM21-76-PDF-PUBLIC",
            "USDA-AIB539-GUIDE5-2015",
        ),
        "literature_search_query": "fish fishing hooks bait traps gill gutting shellfish poison",
        "reference_specs_table": (
            {
                "target_zone": "Iberian Streams, Reservoirs & Estuaries",
                "tackle_spec": "Small hooks #8–#12 on 3–6 kg line (catches barbel, trout, carp, mullet, bream; big hooks miss small fish!)",
                "natural_baits": "Earthworms, overturning streamside stones for caddis/nymphs, grasshoppers, shrimp/limpet flesh on coast",
                "handling_rule": "Bleed gills & gut immediately; cook >= 63–70 °C or split-brine & hot-smoke same hour",
            },
            {
                "target_zone": "Freshness Organoleptic Pass/Reject Gate",
                "tackle_spec": "SAFE: Clear convex eyes, bright red gills, firm elastic flesh, clean water scent",
                "natural_baits": "REJECT: Sunken cloudy gray eyes, slimy brown gills, finger dent stays sunken, ammonia/peppery odor",
                "handling_rule": "Scombroid histamine in warm-spoiled mackerel/sardines/tuna is HEAT-STABLE (boiling will NOT detoxify!)",
            },
            {
                "target_zone": "Coastal Bivalve Biotoxin Interlock (PSP / DSP / ASP)",
                "tackle_spec": "Mussels (*mexilhão*), clams (*amêijoa*), cockles (*berbigão*) filter-concentrate dinoflagellate neurotoxins",
                "natural_baits": "HARD ABSTAIN during warm water, discolored water, or without IPMA biotoxin clearance",
                "handling_rule": "Saxitoxin / Domoic acid survive 100 °C boiling and pressure canning completely!",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Along the Portuguese Atlantic coast, IPMA (*Instituto Português do Mar e da Atmosfera*) routinely closes bivalve harvesting months each year due to DSP/PSP phytoplankton toxins even when water looks clear to the naked eye — without active IPMA bulletin verification in an outage, rely on finfish (sargo, robalo, tainha, cavala freshly iced/cooked) and avoid filter-feeding bivalves.",
            "Beware venomous lesser weever fish (*peixe-aranha — Echiichthys vipera*) buried in shallow Portuguese sandy surf: if stung, immerse foot/hand in hot water (`40–45 °C`, tested on healthy skin first so it does not scald!) for 30–90 min to denature heat-labile venom protein, and seek medical care.",
        ),
    },
    "FM-SUBS-03": {
        "primary_literature_doc_ids": (
            "USARMY-FM21-76-CH8-FOOD-PROCUREMENT",
            "USDA-AIB539-GUIDE5-2015",
            "USDA-EXT-MEAT-CURING",
        ),
        "literature_search_query": "meat game poultry cleaning dressing cooling smoking drying curing",
        "reference_specs_table": (
            {
                "meat_category": "Wild Boar (*Javali*), Feral Pork, Carnivores/Omnivores & All Poultry",
                "mandatory_core_temp": ">= 74 °C (165 °F) throughout thickest muscle & bone joint",
                "target_pathogens_killed": "*Trichinella spiralis* cysts, *Toxoplasma*, *Salmonella*, *Brucella*, *Campylobacter*",
                "preservation_warning": "Home freezing (-18 °C), dry-salting, or cold-smoking DOES NOT reliably kill wild *Trichinella*!",
            },
            {
                "meat_category": "Wild Rabbit / Hare (*Coelho-bravo / Lebre*) Organ Screen",
                "mandatory_core_temp": "Gloves mandatory during skinning; cook >= 74 °C",
                "target_pathogens_killed": "*Francisella tularensis* (Tularemia) & *Myxoma/RHD* check",
                "preservation_warning": "HARD REJECT & BURY carcass if liver has pinpoint white/yellow spots or enlarged spleen!",
            },
            {
                "meat_category": "Austere Jerky / Hot-Smoked Meat Strips (USDA Lethality Step)",
                "mandatory_core_temp": "Pre-heat strips in >= 71–74 °C (160–165 °F) moist marinade/steam BEFORE low-temp dehydration",
                "target_pathogens_killed": "Prevents heat-adapted *E. coli* O157:H7 & *Salmonella* surviving dry 55 °C dehydration!",
                "preservation_warning": "Trim 100% of fat (rancidity), slice <= 6 mm, 5% salt soak, dry until brittle-pliable without moisture beads",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Wild boar (*javali*) across Portugal and Spain carries documented *Trichinella* and *Tuberculose bovina/suína* risk (DGAV warnings): never prepare raw/cold-smoked homemade *chouriço de javali* without official veterinary trichinoscopy — always cook all wild boar dishes to >= 74–77 °C internal temperature.",
            "In warm Portuguese >18 °C weather without working refrigeration, carcass 'bone sour' starts within 4–6 hours if hide is left on: skin, quarter, hang in fly-proof breathable cotton sacks (*sacos de pano*) in shaded wind, and process immediately.",
        ),
    },
    "FM-SUBS-04": {
        "primary_literature_doc_ids": (
            "FAO-COMPOSTING-2003",
            "FAO-SEED-GRAIN-STORAGE",
            "FAO-POTATO-CULTIVATION-IPM-2008",
        ),
        "literature_search_query": "compost manure grain storage feed potato pest soil organic",
        "reference_specs_table": (
            {
                "species": "Laying Hens (*Galinhas Poedeiras*)",
                "daily_water_and_feed": "250–500 mL clean water/day (doubles >32 °C!) | ~110–130 g balanced ration + grit + calcium",
                "housing_and_mesh": ">= 0.25–0.35 m² indoor roost + predator run with 12x12 mm welded galvanized hardware cloth",
                "thermal_limit": "Productive 5–28 °C; provide deep shade & cool water >32 °C",
            },
            {
                "species": "Meat / Breeding Rabbits (*Coelhos*)",
                "daily_water_and_feed": "250–600 mL water/day (lactating doe up to 1.5 L/day!) | hay/forage + greens + pellets",
                "housing_and_mesh": "Draft-free shaded hutch elevated >= 0.7 m off damp ground with 12 mm predator mesh",
                "thermal_limit": "HIGH HEATSTROKE MORTALITY > 30–32 °C! Must have deep shade, breeze & frozen bottles/wet tiles in Alentejo/interior summers",
            },
            {
                "species": "Poultry / Rabbit Manure Composting Cycle",
                "daily_water_and_feed": "C:N ~25–30:1 -> mix 1 part fresh droppings : 3 parts dry straw/leaves + damp sponge moisture",
                "housing_and_mesh": "Thermophilic core 55–65 °C for >= 15 days + cure >= 90–120 days total before vegetable beds",
                "thermal_limit": "Kills *Salmonella*, *E. coli* & weed seeds while preventing root ammonia burn",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Common Portuguese rural predators include red fox (*raposa*), beech marten (*fuinha*), weasel (*doninha*), genet (*gineta*), feral dogs, and rats: standard thin hexagonal *rede capoeira* twists open under fox/dog bite — use `12x12 mm` or `13x13 mm` *rede eletrossoldada galvanizada* (>= 1.0–1.2 mm wire) with a 35 cm buried outward anti-dig apron.",
            "Never feed raw green/sprouted potato peels to chickens or rabbits (solanine glycoalkaloid toxicity — boil non-green cull potatoes thoroughly first!).",
        ),
    },
    # ==========================================================================
    # 7. OFF-GRID HEATING, FIREWOOD, ROCKET STOVES & PASSIVE THERMAL (3)
    # ==========================================================================
    "FM-HEAT-01": {
        "primary_literature_doc_ids": (
            "FEMA-P2064-SHELTER-THERMAL",
            "FEMA-P737-WILDFIRE-DEFENSIBLE-SPACE",
            "USARMY-FM21-76-PDF-PUBLIC",
        ),
        "literature_search_query": "heating wood fire chimney ventilation carbon monoxide smoke",
        "reference_specs_table": (
            {
                "iberian_wood_species": "Azinho / Sobro (Holm / Cork Oak) & Oliveira (Olive)",
                "air_dry_density_kg_m3": "850–980 kg/m³ (@ <20% moisture)",
                "seasoning_time_split": "18–24 months split & top-covered in wind",
                "burn_character": "~4.1–4.3 kWh/kg; ultra-long overnight glowing coal bed, low spark, minimal creosote when dry",
            },
            {
                "iberian_wood_species": "Carvalho / Castanho / Freixo (Oak / Chestnut / Ash)",
                "air_dry_density_kg_m3": "650–760 kg/m³",
                "seasoning_time_split": "12–18 months (Ash 9–12 mo; Chestnut pops sparks — use closed stove glass/screen!)",
                "burn_character": "~4.1 kWh/kg; steady clean heat",
            },
            {
                "iberian_wood_species": "Eucalipto (*Eucalyptus globulus*) & Pinheiro-Bravo (Maritime Pine)",
                "air_dry_density_kg_m3": "Eucalyptus 700–800 kg/m³ | Pine 480–550 kg/m³",
                "seasoning_time_split": "Eucalyptus 12–18 mo (split green while soft!) | Pine 6–9 mo",
                "burn_character": "Pine is resinous fast kindling ONLY (heavy tar creosote if smoldered!); Eucalyptus burns very hot — sweep flue >=1–2x/yr",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "NEVER burn poisonous Mediterranean Oleander (*Loendro / Cevadilha — Nerium oleander*, common along southern Portuguese dry streams and highway medians) or CCA green treated vineyard posts — smoke and ash cause severe cardiac glycoside / arsenic poisoning!",
            "Traditional open Portuguese *lareiras* are only 10–15% efficient (sucking warm house air up the chimney) vs 70–80% in a closed glass-door *recuperador de calor* or *salamandra* with battery EN 50291 Carbon Monoxide alarm installed.",
        ),
    },
    "FM-HEAT-02": {
        "primary_literature_doc_ids": (
            "FEMA-477-FOOD-WATER",
            "USARMY-FM5-428-CONCRETE-MASONRY",
            "WHO-TREATMENT-DIARRHOEA-ORS",
        ),
        "literature_search_query": "cooking emergency fuel brick boiling food temperature safety",
        "reference_specs_table": (
            {
                "device_zone": "16-Brick L-Tube Rocket Stove Core (Outdoor Only)",
                "geometry_spec": "100 x 100 mm constant internal cross-section; insulated riser height = 300–400 mm (3x feed tunnel)",
                "operating_regime": "Primary air shelf under twig tips; ~650–800 °C draft combustion burning 70% less wood than open 3-stone fire",
                "safety_boundary": "Use solid fired clay bricks (*tijolo maciço/refratário*) — NEVER wet river stones or hollow concrete blocks!",
            },
            {
                "device_zone": "Retained-Heat Haybox Cooker (*Caixa Térmica de Cozedura*)",
                "geometry_spec": ">= 100–150 mm dry wool/straw/closed-cell insulation on ALL 6 sides around tight-lidded boiling pot",
                "operating_regime": "Rice: 5 min boil -> 45 min haybox | Pre-soaked beans/chickpeas: 15 min rolling boil -> 2.5–3.5 h haybox",
                "safety_boundary": "Internal food temperature MUST stay >= 60 °C (140 °F) throughout holding window!",
            },
            {
                "device_zone": "Kidney Bean Phytohaemagglutinin Lectin Rule",
                "geometry_spec": "Dry red/white beans (*feijão*) contain toxic lectin destroyed ONLY at 100 °C",
                "operating_regime": "Boil vigorously at full 100 °C for >= 10–15 full minutes BEFORE transferring pot into haybox",
                "safety_boundary": "Slow 75–80 °C simmering without prior 10 min 100 °C boil increases lectin toxicity 5-fold!",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Dry *tijolo burro maciço* (solid Portuguese clay brick) dry-stacked outdoors with earth-sand mortar creates an instant smokeless twig rocket stove using pruned olive/vine/pine twigs without consuming winter stove logs.",
            "During Portuguese summer fire-ban periods, never light open outdoor twig stoves near forest/brush edges — use enclosed outdoor masonry courtyards cleared >= 3 m to mineral paving with water bucket at hand.",
        ),
    },
    "FM-HEAT-03": {
        "primary_literature_doc_ids": (
            "FEMA-READY-HEAT-2020",
            "NOAA-NWS-HEAT-SAFETY",
            "FEMA-P2064-SHELTER-THERMAL",
        ),
        "literature_search_query": "extreme heat cold hypothermia heatstroke shelter ventilation insulation",
        "reference_specs_table": (
            {
                "scenario": "Winter Blackout Indoor Micro-Shelter ('Room-Within-a-Room')",
                "setup_parameters": "2-person breathable fabric dome tent pitched on mattress over 3x cardboard + wool rug floor barrier",
                "thermal_effect": "~180–200 W metabolic heat raises 3 m³ tent 8–12 °C above unheated 60 m³ masonry room",
                "safety_rule": "Keep mesh vent slot cracked open for O2/CO2 exchange; ZERO candles, alcohol, or gas flames!",
            },
            {
                "scenario": "Iberian >40 °C Heatwave Solar Blocking & Night Purge",
                "setup_parameters": "Close exterior *estores* / *portadas* before 08:30; keep windows shut all day while T_out > T_in",
                "thermal_effect": "Exterior shading blocks ~80% solar gain vs ~35% for indoor curtains",
                "safety_rule": "Open opposite high/low windows ONLY once outdoor night air drops below indoor wall temperature",
            },
            {
                "scenario": "Evaporative Body Cooling Above 37 °C Dry Air",
                "setup_parameters": "Wet cotton shirt/skin + forearm/foot cool-water basin immersion + airflow + WHO ORS sips",
                "thermal_effect": "Water evaporation absorbs 2,420 kJ per liter evaporated off skin",
                "safety_rule": "Dry electric/hand fanning above 38–39 °C WITHOUT wetting skin accelerates convective heat gain!",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Many Portuguese dwellings built 1960–2000 have uninsulated reinforced-concrete slabs and thermal bridges that drop to 8–11 °C indoors in winter while soaring >36 °C on top floors in Alentejo/Douro/Ribatejo August heatwaves: use exterior *estores* properly (slats closed daytime, vented night-purge) and floor conduction barriers in winter.",
            "Remember WHO Oral Rehydration Solution exact ratio for heat exhaustion / profuse sweating: `1.0 L safe water + 6 level teaspoons sugar (25 g) + 1/2 level teaspoon table salt (2.5–3 g)`.",
        ),
    },
    # ==========================================================================
    # 8. TEXTILES, FOOTWEAR, WATERPROOFING, CORDAGE & TARP REPAIR (2)
    # ==========================================================================
    "FM-GEAR-01": {
        "primary_literature_doc_ids": (
            "USARMY-FM21-76-PDF-PUBLIC",
            "USARMY-FM5-125-RIGGING",
        ),
        "literature_search_query": "clothing repair sewing leather boots canvas rope cord",
        "reference_specs_table": (
            {
                "repair_task": "Two-Needle Harness / Boot Saddle Stitch",
                "thread_and_needle": "0.8–1.0 mm waxed polyester/nylon (or waxed dental floss / paracord core) + 2 blunt harness needles",
                "stitch_geometry": "Awl holes 4–5 mm spacing, >= 4 mm from torn edge; figure-8 opposing pass through every hole; back-stitch 3 holes",
                "advantage": "Independent locked loops — cutting 1 stitch will NEVER unzip seam (unlike machine lockstitch)",
            },
            {
                "repair_task": "Load-Bearing Webbing Strap Box-X Stitch",
                "thread_and_needle": "Bonded nylon #69 / braided PE fishing line / paracord inner strand",
                "stitch_geometry": ">= 40 mm strap overlap; perimeter square + diagonal X; heat-sear cut nylon ends",
                "advantage": "Distributes shear load evenly across full webbing width without tearing edge fibers",
            },
            {
                "repair_task": "Bain-Marie Waterproofing Wax Formulas",
                "thread_and_needle": "Cotton Canvas: 50% Beeswax + 50% Paraffin | Leather Boots: 65% Beeswax + 35% Olive/Neatsfoot Oil or Tallow",
                "stitch_geometry": "Melt strictly in tin inside simmering water bath OUTDOORS (<95 °C water bath)",
                "advantage": "Paraffin stiffens/sheds rain on tarps; oil plasticizer keeps boot leather supple without cracking",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Pure local Portuguese beeswax (*cera de abelha pura de apicultor*) + virgin olive oil (*azeite*) or unsalted tallow (*sebo*) creates lifetime boot waterproofing without synthetic fluorocarbons; never dry soaked leather boots on top of a hot *salamandra* (shrinks and cracks collagen >50 °C — stuff with dry newspaper at room temperature!).",
            "Never heat wax tins directly on gas/wood burners — wax vapor flash-point is ~200–220 °C.",
        ),
    },
    "FM-GEAR-02": {
        "primary_literature_doc_ids": (
            "USARMY-FM5-125-RIGGING",
            "USARMY-FM21-76-PDF-PUBLIC",
        ),
        "literature_search_query": "knots bowline figure eight sheet bend clove hitch rope efficiency strength",
        "reference_specs_table": (
            {
                "knot_name": "Figure-8 on a Bight (Oito Duplo / Azelha em Oito)",
                "primary_use": "High-strength fixed end loop",
                "retained_rope_efficiency": "~75–80% of straight-line breaking strength",
                "critical_caveat": "Stronger than Bowline; dress parallel strands cleanly & leave >= 10d tail",
            },
            {
                "knot_name": "Bowline + Backup Stopper (Lais de Guia com Nó de Segurança)",
                "primary_use": "Fixed loop around post/ring that unties easily after heavy load",
                "retained_rope_efficiency": "~60–65% retained strength",
                "critical_caveat": "Can shake loose in stiff synthetic rope when unloaded — ALWAYS tie double-overhand stopper on working tail!",
            },
            {
                "knot_name": "Double Sheet Bend (Escota Duplo)",
                "primary_use": "Joining two ropes of UNEQUAL diameter (or wet/slippery tarps + pebble hitch)",
                "retained_rope_efficiency": "~55–60% retained strength",
                "critical_caveat": "Thinner line MUST form the double wrap; NEVER use a Square/Reef knot on loaded lines!",
            },
            {
                "knot_name": "Trucker's Hitch + Two Half-Hitches (Nó de Camionista)",
                "primary_use": "Tensioning ridge lines, roof tarps & vehicle cargo",
                "retained_rope_efficiency": "~2:1 real friction-adjusted mechanical pull (3:1 theoretical); ~55% rope strength at bend",
                "critical_caveat": "Use directional figure-8/alpine loop (not slipknot) for upper pulley eye; avoid crushing fragile anchors",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "FM 5-125 safe Working Load Limit (WLL) rule: apply >= 5:1 safety factor for general material rigging (and >= 10:1 certified EN 1891 kernmantle static rope ONLY for human life-safety) AFTER derating 40–50% for knot bend loss and 15% for wet nylon!",
            "Common blue/orange twisted polypropylene hardware cord (*corda de polipropileno*) degrades rapidly in strong Portuguese UV sunlight — inspect for chalky brittle fibers before tensioning.",
        ),
    },
    # ==========================================================================
    # 9. AUSTERE SPLINTING, TEMPORARY DENTAL & VECTOR/FOMITE HYGIENE (2)
    # ==========================================================================
    "FM-AUST-01": {
        "primary_literature_doc_ids": (
            "WHO-AUSTERE-SURGICAL-WOUND-CARE",
            "WHO-ICRC-BEC-2018",
        ),
        "literature_search_query": "fracture splint immobilization limb circulation pulse compartment syndrome",
        "reference_specs_table": (
            {
                "injury_region": "Forearm / Wrist Shaft Fracture (Radius / Ulna)",
                "joints_immobilized": "Wrist + Elbow at 90° flexion + Collar-and-Cuff / Triangular Sling",
                "padding_and_position": "Pad bony ulnar styloid & olecranon; thumb pointing UP ('handshake' neutral position) + soft roll in palm",
                "pms_recheck_schedule": "Radial pulse, capillary refill <2 s, finger wiggle & median/ulnar touch pre-splint, post-splint & every 30 min",
            },
            {
                "injury_region": "Lower Leg / Ankle Fracture (Tibia / Fibula / Malleoli)",
                "joints_immobilized": "Ankle at 90° + Knee (3-sided padded U-stirrup + posterior gutter or padded buddy-leg splint)",
                "padding_and_position": "Pad malleoli, heel (prevent pressure necrosis!) & fibular neck below lateral knee (common peroneal nerve!)",
                "pms_recheck_schedule": "Dorsalis pedis + posterior tibial pulse, toe warmth/refill <2 s & dorsiflexion every 30 min",
            },
            {
                "injury_region": "Compartment Syndrome Red-Flag Emergency",
                "joints_immobilized": "Pain out of proportion on passive digit stretch, tight wood-hard calf/forearm, paresthesia, pallor/pulselessness",
                "padding_and_position": "IMMEDIATELY split/loosen ALL constrictive wraps down to skin while keeping limb supported neutral at heart level",
                "pms_recheck_schedule": "Urgent 112 surgical evacuation (irreversible muscle/nerve ischemia begins within 4–6 hours!)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In Portugal, dial **112** (works via ANY available mobile operator tower even without SIM balance if any carrier has signal) or **SNS 24 (`808 24 24 24`)** for non-critical triage; share exact WGS84 decimal degrees (`Lat, Lon`) if stranded in remote mountain terrain.",
            "Remove all finger rings, bracelets, watches, and laced boots within the first 5 minutes after limb trauma before swelling makes removal impossible without ring cutters.",
        ),
    },
    "FM-AUST-02": {
        "primary_literature_doc_ids": (
            "WHO-ICRC-BEC-2018",
            "WHO-WEDC-WASH-TN01-15",
            "WHO-AUSTERE-SURGICAL-WOUND-CARE",
        ),
        "literature_search_query": "infection hygiene abscess dental fever disinfection water washing",
        "reference_specs_table": (
            {
                "condition_or_vector": "Uncomplicated Lost Filling / Exposed Dentin (NO swelling/pus/fever)",
                "safe_austere_protocol": "Warm boiled isotonic saline rinse (4.5 g salt / 500 mL) -> blot dry -> ZnO temporary cement or pure softened beeswax",
                "contraindication_gate": "DO NOT SEAL if spontaneous throbbing pain, gum boil/pus, facial swelling, or fever exists (traps abscess!)",
                "escalation_sign": "Floor-of-mouth swelling, difficulty swallowing/breathing (Ludwig's angina), trismus, fever -> IMMEDIATE 112!",
            },
            {
                "condition_or_vector": "Body/Head Lice (*Pediculus*) & Scabies Mites (*Sarcoptes scabiei*) on Bedding/Clothes",
                "safe_austere_protocol": "Submerge laundry in >= 60 °C water for >= 10 min (or rolling boil 5 min) + hot-iron all inner seams",
                "contraindication_gate": "For non-washable wool/coats: seal airtight in plastic bag >= 10–14 days away from human contact",
                "escalation_sign": "Prevents epidemic louse-borne typhus & secondary streptococcal skin pyoderma in crowded shelters",
            },
            {
                "condition_or_vector": "Water-Scarce Handwashing ('Tippy-Tap' Foot-Lever Jug)",
                "safe_austere_protocol": "40–50 mL running trickle per soap handwash (vs 500+ mL open tap) -> 20x water conservation",
                "contraindication_gate": "NEVER use shared stagnant hand-dipping bowls (spreads Shigella/Norovirus across entire household!)",
                "escalation_sign": "Station outside toilet & food-prep area with soap + gravel soakaway",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Portuguese pharmacies (*farmácias*) stock inexpensive OTC zinc-oxide/calcium-sulfate temporary filling paste (*cimento dentário provisório*) — include a sealed tube in household first-aid kits; for poisoning exposures in Portugal call **CIAV (`800 250 250`)**.",
            "Never apply industrial cyanoacrylate ('Supercola 3'), battery acid, aspirin tablets, or household bleach inside the mouth.",
        ),
    },
    # ==========================================================================
    # 10. FORGE TOOL-STEEL TEMPERING & SEALANT/ADHESIVE COMPATIBILITY (2)
    # ==========================================================================
    "FM-FAB-01": {
        "primary_literature_doc_ids": (
            "USARMY-TC9-524-MACHINE-TOOLS",
            "USARMY-TM9-237-WELDING",
        ),
        "literature_search_query": "heat treatment hardening annealing tempering carbon steel quench color",
        "reference_specs_table": (
            {
                "oxide_color_in_daylight": "Pale Straw to Medium Straw-Yellow",
                "temperature_c": "210–230 °C (410–450 °F)",
                "approx_hardness_hrc": "~58–61 HRC (on W1/1095/O1 high-carbon steel)",
                "target_tools": "Wood chisels, hand-plane irons, carving knives, scraper blades (high edge retention, low impact)",
            },
            {
                "oxide_color_in_daylight": "Brown-Bronze to Peacock Purple",
                "temperature_c": "255–275 °C (490–530 °F)",
                "approx_hardness_hrc": "~53–56 HRC",
                "target_tools": "Cold-chisel cutting tips, center punches, drift pins, axes, machetes (impact-tough cutting edge)",
            },
            {
                "oxide_color_in_daylight": "Bright Dark Blue to Pale Blue",
                "temperature_c": "290–310 °C (555–590 °F)",
                "approx_hardness_hrc": "~46–51 HRC (springy shock-absorbing)",
                "target_tools": "Pry bars, screwdrivers, flat springs; keep struck hammer-poll ends of chisels unquenched/soft (<40 HRC)!",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Automotive coil/leaf springs (*molas de suspensão* — typically 5160 / 55Cr3 spring steel) and worn agricultural harrow discs (*discos de grade*) across rural Portugal quench safely in pre-warmed `55 °C` canola/sunflower/olive oil — NEVER quench 5160 alloy spring steel in cold water (micro-cracks and shatters!).",
            "Always test non-magnetic Curie transformation (`~770 °C`) in shaded forge light using a magnet wired on a steel rod so bright Mediterranean sunlight doesn't fool your eye into overheating steel yellow-white (`>1,000 °C` grain-growth embrittlement!).",
        ),
    },
    "FM-FAB-02": {
        "primary_literature_doc_ids": (
            "USARMY-TM9-2700-VEHICLES",
            "WHO-CHEM-HAZARDS-D19",
            "USARMY-EN5111-WATER-PLUMBING",
        ),
        "literature_search_query": "gasket seal rubber oil fuel solvent corrosion chemical compatibility",
        "reference_specs_table": (
            {
                "material_or_sealant": "NBR (Nitrile / Buna-N) & FKM (Viton) O-Rings / Cork-Nitrile Sheet",
                "petrol_diesel_mineral_oil": "EXCELLENT (FKM handles E10 ethanol petrol + up to 200 °C; NBR up to 100 °C)",
                "hot_water_glycol_uv": "Good (NBR ages faster in ozone/UV than EPDM)",
                "critical_restriction": "Standard choice for carburetors, diesel filters, injectors & hydraulic oil",
            },
            {
                "material_or_sealant": "EPDM Rubber (Automotive Hose / Plumbing Washer / Roof Membrane)",
                "petrol_diesel_mineral_oil": "FAILS CATASTROPHICALLY — swells 100%+ and turns mushy in petrol, diesel, or grease!",
                "hot_water_glycol_uv": "EXCELLENT (potable water, radiator coolant, glycol brake fluid DOT 3/4, solar UV)",
                "critical_restriction": "NEVER lubricate EPDM brake seals or potable O-rings with petroleum grease (use silicone grease / brake fluid)",
            },
            {
                "material_or_sealant": "Standard RTV Silicone (Oxime Neutral vs Acetic Bathroom)",
                "petrol_diesel_mineral_oil": "FAILS IN IMMERSED PETROL/DIESEL — swells into jelly worms clogging jets & oil pickups!",
                "hot_water_glycol_uv": "Neutral-Cure Oxime RTV good for oil-pan flanges & thermostat housings; Acetic corrodes copper/PCBs!",
                "critical_restriction": "Use tapped dry dense cardstock/gasket paper on carburetor bowls; never acetic silicone on electronics",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "European E5/E10 ethanol-blended *Gasolina 95* attacks older natural rubber and cheap neoprene rapidly — select FKM (Viton, brown/green or marked FKM) or genuine fuel-hose stamped `SAE J30R7 / R9` or `DIN 73379` at auto-parts stores.",
            "Natural Portuguese Maritime Pine (*Pinheiro-bravo*) resin + finely crushed hardwood charcoal (`5 : 1.5 : 0.5 beeswax`) melted gently over coals yields waterproof traditional pitch cement (*breu*) for tool handles, buckets, and outdoor patches.",
        ),
    },
    # ==========================================================================
    # 11. DAY-7 COLLAPSE RESILIENCE SUPPLEMENTS (8 NEW MANUALS: 37..44)
    # ==========================================================================
    "FM-SUBS-05": {
        "primary_literature_doc_ids": (
            "USARMY-FM21-76-CH8-FOOD-PROCUREMENT",
            "USARMY-FM21-76-SURVIVAL",
            "FAO-SEED-GRAIN-STORAGE",
        ),
        "literature_search_query": "acorn oak tannin leaching cattail pine inner bark edible starch",
        "reference_specs_table": (
            {
                "wild_starch_source": "Holm Oak Acorn (Bolota de Azinheira — Quercus ilex / rotundifolia)",
                "caloric_density": "~387 kcal / 100 g dry leached meal (~8% fat, ~7% protein)",
                "leaching_requirement": "Low-to-moderate tannin; 1-3 cold water changes or 2 hot kettle transfers",
                "drying_and_storage": "Dry < 12% moisture immediately against Aspergillus aflatoxin",
            },
            {
                "wild_starch_source": "Cork & Pedunculate Oak Acorn (Sobreiro Q. suber / Carvalho Q. robur)",
                "caloric_density": "~370–385 kcal / 100 g dry leached meal",
                "leaching_requirement": "High tannin; grind fine & cold-leach 4-6 days OR 4-5 hot boiling kettle changes",
                "drying_and_storage": "NEVER add cold water to hot boiled acorns (locks tannins permanently)",
            },
            {
                "wild_starch_source": "Cattail Rhizome Core (Tabúa — Typha domingensis / latifolia)",
                "caloric_density": "~260 kcal / 100 g settled dry starch",
                "leaching_requirement": "Wet-crush clean core fibers in potable water, settle 30 min, BOIL >=1 min",
                "drying_and_storage": "Always cook river/marsh rhizomes thoroughly (Fasciola liver-fluke exclusion)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Portugal's *Montado* and central oak woodlands (*Azinheira* Q. rotundifolia, *Sobreiro* Q. suber, *Carvalho-alvarinho* Q. robur, *Carvalho-negral* Q. pyrenaica) drop abundant acorns from October through January — one mature oak yields 20–50+ kg of high-calorie starch.",
            "In Portuguese parks/gardens, strictly reject *Castanha-da-Índia* (*Aesculus hippocastanum*, smooth shiny nut inside a warty/spiny green capsule WITHOUT a scaly oak cap) and *Teixo* (*Taxus baccata*, flat single needles with red berry arils).",
        ),
    },
    "FM-FOOD-01": {
        "primary_literature_doc_ids": (
            "USDA-POWER-OUTAGE-FOOD",
            "USDA-EXT-MEAT-CURING",
            "USDA-AIB539-GUIDE1-2015",
        ),
        "literature_search_query": "meat salting curing brine tallow rendering jerky botulism beans",
        "reference_specs_table": (
            {
                "preservation_method": "Heavy Salt-Box Dry Cure (Whole-Muscle Pork/Beef <= 2.5 cm thick)",
                "nacl_ratio": "100 g pure salt per 1.0 kg meat (10% NaCl mass ratio)",
                "temperature_and_time": "Ambient <= 12 °C; cure >= 5–7 days (reserve >= 100 g household salt for ORS!)",
                "microbiological_boundary": "Never cure ground meat or meat with slime/sour odor; soak & boil before eating",
            },
            {
                "preservation_method": "Rendered Beef Tallow / Pork Lard (Sebo / Banha)",
                "nacl_ratio": "0 g salt required (preservation via 0.0% residual water activity)",
                "temperature_and_time": "Simmer chopped fat slowly to ~115 °C until all water steam bubbles cease",
                "microbiological_boundary": "9,000 kcal/kg; keeps 6–12 months unrefrigerated in sealed clean jars",
            },
            {
                "preservation_method": "Dried Kidney / Pinto / Fava Beans before Haybox Cooking",
                "nacl_ratio": "Optional 1 g NaHCO3/L in hard well soak water; discard soak water",
                "temperature_and_time": "MANDATORY >= 10 min vigorous 100 °C rolling boil BEFORE 80 °C haybox!",
                "microbiological_boundary": "80 °C slow cooking without 100 °C boil increases phytohaemagglutinin toxin 5x",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Portuguese/EU supermarket eggs are unwashed Class-A (*ovos Classe A não lavados*), preserving their natural cuticle bloom — making traditional Portuguese *água de cal* (`30 g` pure hydrated slaked lime `Ca(OH)2` per `1 L` cooled boiled water) directly effective, unlike pre-washed US eggs which require food-grade oil coating.",
            "In Portugal and Mediterranean populations (~1–3% G6PD enzyme deficiency prevalence), screen household history for *Favismo* before relying heavily on *Fava* (*Vicia faba*) rations.",
        ),
    },
    "FM-PLUMB-05": {
        "primary_literature_doc_ids": (
            "EPA-816-F-15-003-WATER",
            "WHO-TN-WASH-2013",
            "WHO-WEDC-WASH-TN01-15",
        ),
        "literature_search_query": "water distillation boiling saline mineral contamination heavy metals",
        "reference_specs_table": (
            {
                "contaminant_class": "Dissolved Sea Salt (NaCl), Nitrates, Fluoride, Heavy Metals (Lead/Arsenic)",
                "boiling_alone_100c": "FAILS — concentrates dissolved salts/metals as water evaporates!",
                "two_pot_steam_distillation": "REMOVES (>99% non-volatile ions remain in boiler brine)",
                "critical_safety_rule": "Stop boiling before pot runs dry; discard concentrated scale brine safely",
            },
            {
                "contaminant_class": "Petrol, Diesel, Benzene (BTEX), Solvents, Volatile Pesticides",
                "boiling_alone_100c": "FAILS — releases toxic/flammable vapors",
                "two_pot_steam_distillation": "FAILS DANGEROUSLY — VOCs (<100 °C bp) co-distill & concentrate in cup!",
                "critical_safety_rule": "HARD BLACK BAN: Never distill fuel-sheen or chemical-spill water",
            },
            {
                "contaminant_class": "Bacteria, Viruses & Protozoan Cysts (Cryptosporidium / Giardia)",
                "boiling_alone_100c": "INACTIVATES (>= 1 min full rolling boil @ < 2,000 m altitude)",
                "two_pot_steam_distillation": "REMOVES & INACTIVATES (100 °C steam phase separation)",
                "critical_safety_rule": "Boiling alone uses 5x less firewood than full distillation when water is fresh!",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Applicable along brackish Portuguese estuaries (*Tejo*, *Sado*, *Mondego*, *Ria de Aveiro*, *Ria Formosa*) when upstream freshwater wells fail; use stainless-steel kitchen pressure-cooker pots (without weight) + food-grade copper tubing (`EN 1057`), NEVER automotive radiators.",
            "In Portugal, plumbing solder installed after EU RoHS / EN ISO 9453 potable rules uses lead-free `Sn99Cu1`, whereas salvaged old radio/electronics solder and antique brass repairs contain 40–60% toxic Lead (`Pb`) — never expose soldered scraps to boiling drinking steam.",
        ),
    },
    "FM-ELEC-01": {
        "primary_literature_doc_ids": (
            "IEC-60364-NEC690-PV",
            "NREL-TP-7A40-73822-PVOM",
            "SANDIA-LITHIUM-BATTERY-FIRE",
        ),
        "literature_search_query": "photovoltaic dc voltage isolation battery fuse lithium cell thermal runaway",
        "reference_specs_table": (
            {
                "circuit_stage": "1 Single Shaded Rooftop PV Panel (34 V Vmp / 41 V Voc) -> 12 V 60 Ah Lead-Acid",
                "ballast_and_protection": "TWO 12 V 55 W H4 halogen filaments in SERIES + 15 A blade fuse at Batt (+)",
                "expected_current": "~3.5–4.2 A (~48–55 W into 12 V battery; PTC tungsten self-limiting)",
                "hard_cutoff_limit": "Manual multimeter watch: DISCONNECT at 14.2 V DC & before sunset!",
            },
            {
                "circuit_stage": "Salvaged 18650 Li-Ion Cells from 18 V (5S) Cordless Power-Tool Pack",
                "ballast_and_protection": "Spring holder or tab-tip connection ONLY (ZERO direct cap soldering!)",
                "expected_current": "<= 0.5 C charge via dedicated TP4056 / Li-ion CC-CV module (4.20 V max)",
                "hard_cutoff_limit": "PERMANENTLY REJECT any cell found < 2.50 V DC (internal copper dendrite short!)",
            },
            {
                "circuit_stage": "12 V Car Battery -> M4 MacBook Pro (66 Wh) Recharging Path",
                "ballast_and_protection": "Direct 12 V Cigarette-Socket USB-C PD 65 W Buck-Boost Adapter (5–10 A fused)",
                "expected_current": "~92% DC-DC efficiency (~5.0 laptop charges from 50% DoD 60 Ah battery)",
                "hard_cutoff_limit": "Stop discharge at >= 12.1 V resting (~50% SoC) so diesel engine still cranks!",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Portuguese residential *UPAC* rooftop solar installations (`230 V / 50 Hz` grid-tied under EN 50549-1 / E-REDES rules) trip off immediately via anti-islanding during grid blackouts; never attempt 230 V Schuko 'suicide-cord' backfeeding.",
            "Standard European H4 (`60/55 W` dual-filament) or two H7 (`55 W`) halogen bulbs salvaged from any vehicle spare-bulb kit (*caixa de lâmpadas suplentes*) provide an instant 24 V-rated tungsten PTC series ballast.",
        ),
    },
    "FM-HEAT-04": {
        "primary_literature_doc_ids": (
            "FEMA-P2064-SHELTER-THERMAL",
            "FEMA-READY-HEAT-2020",
            "UNECE-GHS-REV10-CHEM",
        ),
        "literature_search_query": "flash point fire indoor heating flame candle oil ventilation safety",
        "reference_specs_table": (
            {
                "lamp_fuel": "Olive Oil (Azeite), Sunflower Oil, or Rendered Lard/Tallow",
                "flash_point_c": "> 210–230 °C (non-volatile; self-extinguishes if tipped over)",
                "wick_specification": "100% pure cotton string protruding <= 3–4 mm above oil (~8-10 h / 50 mL)",
                "safety_verdict": "APPROVED for supervised zero-grid indoor illumination on ceramic plate",
            },
            {
                "lamp_fuel": "Petrol (Gasolina 95), Ethanol/Alcohol, Acetone, White Gas",
                "flash_point_c": "-43 °C (petrol) to +13 °C (ethanol) — explosive vapor at room temp!",
                "wick_specification": "PROHIBITED IN OPEN WICK LAMPS",
                "safety_verdict": "HARD BLACK BAN — instant vapor deflagration / room fireball",
            },
            {
                "lamp_fuel": "Clustered Paraffin Tea-Lights Under Inverted Terracotta Flower Pot",
                "flash_point_c": "~199 °C liquid paraffin flashover threshold exceeded inside enclosed pot!",
                "wick_specification": "Adds 0 W extra heat (~30 W/candle) while pooling superheated liquid wax",
                "safety_verdict": "RED FIRE HAZARD — DO NOT BUILD (use FM-HEAT-03 hot-water bottles instead)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Traditional Portuguese *azeite* (even rancid/old olive oil unfit for salad) burns cleanly and virtually odor-free with a 3 mm pure cotton wick floated over 2 cm of water inside a *chávena* or glass jar.",
            "Keep open-flame oil lamps away from drafty curtains and extinguish completely before sleep; NEVER confuse safe kitchen *azeite* with Portuguese *álcool etílico desnaturado* (96% alcohol, flash point +13 °C — explodes in open bowls!).",
        ),
    },
    "FM-AGRI-01": {
        "primary_literature_doc_ids": (
            "FAO-SOIL-SEED-PT",
            "WHO-WEDC-WASH-TN01-15",
            "FAO-POTATO-CULTIVATION-IPM-2008",
        ),
        "literature_search_query": "soil fertility pH organic nitrogen potassium mulch propagation crop",
        "reference_specs_table": (
            {
                "homestead_amendment": "Diverted Healthy Human Urine (EcoSan Liquid Nitrogen)",
                "nutrient_profile": "~6 g N/L, ~11 : 1 : 2.5 NPK ratio",
                "safe_application_dose": "Dilute 1 : 10 in water; soil-drench root zone ONLY (max 1-2 L urine/m²/crop)",
                "safety_restriction": "MANDATORY >= 30-day pre-harvest withholding; NEVER foliar on raw salad greens",
            },
            {
                "homestead_amendment": "Cold Unpainted Hardwood Fireplace Ash (Olive / Oak)",
                "nutrient_profile": "~5–10% K2O potassium + ~25–35% CaCO3 liming equivalent",
                "safe_application_dose": "Light dusting 80–120 g/m²/year on acidic granite/pine soils (pH < 6.0)",
                "safety_restriction": "Keep off potato beds > pH 6.2 (scab) & NEVER mix directly into liquid urine",
            },
            {
                "homestead_amendment": "Crushed Young Willow Twig Steep (Salix alba / atrocinerea)",
                "nutrient_profile": "Natural Indolebutyric Acid (IBA) & Salicylic Acid Rooting Auxins",
                "safe_application_dose": "Steep 2 cm chopped green willow shoots in lukewarm water 24h; soak cuttings 12h",
                "safety_restriction": "Use on 20 cm dormant winter cuttings of fig, olive, grapevine & blackberry",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Northern and Central Portugal (*Minho*, *Beiras* — granite/schist soils, typically acidic pH 4.8–5.6) benefit strongly from hardwood ash liming for brassicas/favas, whereas calcareous *Estremadura/Algarve barrocal* soils (pH > 7.4, fizzing with vinegar) should NOT receive wood ash.",
            "Native Portuguese river willows (*Salgueiro-branco* Salix alba and *Borrazeira-preta* Salix atrocinerea) line creeks across Coimbra/Mondego and supply reliable zero-cost rooting auxins throughout winter.",
        ),
    },
    "FM-MECH-06": {
        "primary_literature_doc_ids": (
            "USARMY-TM9-2700-VEHICLES",
            "USARMY-FM5-125-RIGGING",
            "USARMY-FM21-76-SURVIVAL",
        ),
        "literature_search_query": "tire puncture repair lubrication cable brake tension mechanical",
        "reference_specs_table": (
            {
                "bicycle_fault": "Inner-Tube Pinhole Puncture with Zero Glue / Patch Kit",
                "austere_field_repair": "Tie tight overhand knot or fold-and-lash punctured 3 cm segment with waxed floss",
                "service_envelope": "Restores ~85% air volume; rideable 30–100+ km at moderate pressure",
                "safety_check": "Sweep inside tire casing with cloth rag first to remove thorn/wire!",
            },
            {
                "bicycle_fault": "Gashed Tire Sidewall (Tube Bulging Out)",
                "austere_field_repair": "Insert curved 8 cm PET soda-bottle sleeve or folded canvas boot inside tire",
                "service_envelope": "Prevents high-pressure blowout herniation on gravel roads",
                "safety_check": "Ensure smooth rounded PET edges so boot doesn't chafe inner tube",
            },
            {
                "bicycle_fault": "Dry / Rusted Roller Chain Without Bike Lube",
                "austere_field_repair": "1 drop/link clean motor dipstick oil or melted paraffin + mineral oil (tallow in extremis)",
                "service_envelope": "Recovers 15–25% drivetrain efficiency; wipe outer sideplates clean of grit",
                "safety_check": "Keep oil strictly off brake rims/rotors; flush vegetable oils every 2 weeks",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Across semi-rural Portuguese municipalities (*Coimbra*, *Aveiro*, *Santarém*, *Évora*), a repaired bicycle hauls 25–35 kg of water/food over 15 km radius burning ~300 kcal vs ~1,200 kcal on foot while preserving scarce automotive diesel.",
            "Check tire valve type before scavenging pumps: Portuguese MTB/city bikes mix wide automotive **Schrader** valves (fits any car 12V/foot pump) and narrow **Presta** valves (wrap 4 turns of PTFE/electrical tape around an unscrewed Presta tip to inflate gently from a Schrader chuck in an emergency!).",
        ),
    },
    "FM-COMM-01": {
        "primary_literature_doc_ids": (
            "WHO-PFA-2011",
            "ANEPC-ALDEIA-SEGURA-PT",
            "ANACOM-PT-RADIO-2024",
        ),
        "literature_search_query": "community emergency coordination communication check-in safety hygiene",
        "reference_specs_table": (
            {
                "barter_protocol_rule": "Exchange Location & Timing",
                "safe_practice": "Daylight only, open-sightline outdoor boundary >= 30 m from home pantry",
                "high_risk_mistake": "Inviting strangers inside kitchen or disclosing remaining food weeks",
                "rationale": "Preserves household OPSEC while enabling peaceful neighborhood mutual aid",
            },
            {
                "barter_protocol_rule": "Preferred Trade Currency Priority",
                "safe_practice": "1st: Renewable skills (multimeter/solar/sharpening/boiled water); 2nd: Surplus salt/seeds",
                "high_risk_mistake": "Trading away primary family calories or accepting unlabeled liquids/home-canned meat",
                "rationale": "Skills replenish at zero caloric cost; unverified low-acid cans risk botulism",
            },
            {
                "barter_protocol_rule": "Cul-de-Sac Night Watch & Elder Check-In Schedule",
                "safe_practice": "6 households sharing 2-hour paired passive fire/gate observation shifts + 09:00 check-in",
                "high_risk_mistake": "Solo homeowner staying awake all night (<4h sleep -> severe fatigue errors)",
                "rationale": "Guarantees 7+ hours sleep per adult while protecting vulnerable neighbors",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Pair neighborhood cul-de-sac mutual aid with Portugal's *Aldeia Segura / Pessoas Seguras* civil-protection check-in principles and ANACOM license-exempt PMR446 Ch 7 (`446.08125 MHz`) 3-minute top-of-the-hour listening watches.",
            "All cooperative community watch and barter guidance under Portuguese law is strictly passive civilian observation, fire-watch, and consensual mutual aid — never impersonate security forces (*PSP/GNR*) or obstruct public roads.",
        ),
    },
    # ==========================================================================
    # 11. AEGIS-M4 PLATFORM SETUP, MULTI-OS, LAN & COMPUTER MIGRATION (6)
    # ==========================================================================
    "FM-AEGIS-01": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "WHO-COMM-EMERG-PREP-1999",
            "FEMA-P2064-ARE-YOU-READY",
        ),
        "literature_search_query": "recovery system configuration backup verification offline integrity hardware",
        "reference_specs_table": (
            {
                "operating_system": "macOS (Apple Silicon M1/M2/M3/M4 — Primary Native Target)",
                "install_and_launch_cmd": "`./install_full_aegis.sh --compact` (or `--full`) -> `./run_aegis_offline.sh`",
                "local_ai_backend": "Native 4-bit Metal MLX (`AEGIS-E4B` @ ~35 tok/s, `AEGIS-12B` @ ~14 tok/s, `MedGemma 2 E4B`)",
                "disk_and_ram_budget": "16 GB Unified RAM recommended (<=12.5 GB cap); 6.6 GB (`--compact`) to 29 GB (`--full`)",
            },
            {
                "operating_system": "Linux (Ubuntu / Debian / Fedora / Mint / Raspberry Pi 5)",
                "install_and_launch_cmd": "`sudo apt install python3-venv python3-pip git` -> `./install_full_aegis.sh --compact` -> `./run_aegis_offline.sh`",
                "local_ai_backend": "Zero-LLM Deterministic Reference Mode OR Local GGUF (`AEGIS_LOCAL_LLM_URL=http://127.0.0.1:11434` via Ollama / `llama.cpp`)",
                "disk_and_ram_budget": ">=4 GB RAM for Reference/Maps/11.5M Library; >=8-16 GB RAM/VRAM for local 4B/12B GGUF",
            },
            {
                "operating_system": "Windows 10 / Windows 11 (x64 & ARM64 — Native PowerShell)",
                "install_and_launch_cmd": "`powershell -ExecutionPolicy Bypass -File .\\install_aegis_windows.ps1 -Profile compact` -> `.\\run_aegis_windows.ps1`",
                "local_ai_backend": "Zero-LLM Deterministic Reference Mode OR Local GGUF (`-LocalLlmUrl http://127.0.0.1:11434` via Ollama / `llama-server.exe`)",
                "disk_and_ram_budget": "Python 3.11–3.13 ('Add to PATH'); 650 MB (`core`), 6.6 GB (`compact`), or 29 GB (`full`)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Pass `--country=PT` (or `-Country PT` on Windows, `--country=BR` for Brazil, `--country=US` for USA) during setup so complete OpenStreetMap street & neighborhood `.pmtiles` maps and 230V/50Hz ANEPC/ANACOM regional profiles are pre-installed out of the box.",
            "Pre-build an `exFAT` USB rescue drive containing `AEGIS-M4` + `dist/wheels_win64` + `dist/wheels_linux` + `dist/wheels_macos_arm64` so any spare family or municipal PC can be turned into a full AEGIS workstation during a national blackout.",
        ),
    },
    "FM-AEGIS-02": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "WHO-COMM-EMERG-PREP-1999",
            "FEMA-P2064-ARE-YOU-READY",
        ),
        "literature_search_query": "backup restore integrity verification media storage recovery",
        "reference_specs_table": (
            {
                "migration_layer": "1-Click Personal State & Vault Bundle (`aegis_personal_migration_*.tar.gz`)",
                "included_paths": "Inventory, Regional Profile, Map Waypoints (GPX), AES-256 Household Notes, Field Journal & Uploaded PDFs",
                "transfer_method": "UI Tab `Migrate / Clone` (`GET /api/system/migration-bundle.tar.gz` -> `POST /api/system/migration-import`)",
                "integrity_check": "Automatic per-file SHA-256 manifest verification + path-traversal quarantine",
            },
            {
                "migration_layer": "Full Offline Knowledge, Maps & ZIM Clone (`dist/` Directory)",
                "included_paths": "`dist/seed_pack/`, `dist/knowledge_packs/`, `dist/maps/`, `dist/encyclopedia/`, `dist/kiwix_zims/`",
                "transfer_method": "64–128 GB `exFAT` USB 3.2 SSD/Pendrive (`cp -R`, `rsync -av`, or Windows `robocopy /E`)",
                "integrity_check": "Run `python scripts/verify_pack_integrity.py` on target PC (13/13 Ed25519 + SHA-256 checks)",
            },
            {
                "migration_layer": "Python Virtual Environment (`.venv`) Across Operating Systems",
                "included_paths": "OS/CPU-specific compiled binaries (`pydantic_core`, `pymupdf`, `cryptography`, `libzim`)",
                "transfer_method": "DO NOT copy `.venv` across macOS <-> Windows <-> Linux; recreate via `python -m venv .venv` + offline `dist/wheels_<os>`",
                "integrity_check": "`./run_aegis_offline.sh --check` confirms FastAPI, SQLite & Emergency Mode boot cleanly",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Format emergency USB drives as `exFAT` (never `FAT32`, which fails at 4.0 GB on `wikipedia_pt_all` / `wikipedia_en_top1m.zim` and `AEGIS-12B` weights, and never `APFS`, which Windows/Linux cannot mount natively).",
            "Keep a redundant cold-storage `exFAT` SSD copy inside a grounded metal tin/Faraday pouch alongside household emergency documents.",
        ),
    },
    "FM-AEGIS-03": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "CISA-NIFOG-V202-2024",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "network authentication access control security communication local",
        "reference_specs_table": (
            {
                "host_os": "macOS / Linux Host -> Any Phone, Tablet, or PC Client",
                "start_lan_command": "`./run_aegis_offline.sh --lan` (optional fixed PIN: `AEGIS_LAN_TOKEN=meu-pin ./run_aegis_offline.sh --lan`)",
                "firewall_command": "macOS: allow Python prompt | Linux UFW: `sudo ufw allow from 192.168.0.0/16 to any port 8421 proto tcp`",
                "client_browser_login": "Scan Pairing QR Code in Section 9 OR open `http://<HOST_IP>:8421` & enter LAN Token",
            },
            {
                "host_os": "Windows 10 / 11 Host -> Any Phone, Tablet, or PC Client",
                "start_lan_command": "`powershell -ExecutionPolicy Bypass -File .\\run_aegis_windows.ps1 -Lan`",
                "firewall_command": "`New-NetFirewallRule -DisplayName 'AEGIS-M4 LAN' -Direction Inbound -Protocol TCP -LocalPort 8421 -Profile Private -Action Allow`",
                "client_browser_login": "Find IP via `ipconfig` (e.g. `192.168.1.50`), open `http://192.168.1.50:8421` on client browser",
            },
            {
                "host_os": "LAN Client Privilege Matrix (Security Boundary)",
                "start_lan_command": "Cookie `aegis_lan_session` (`HttpOnly; SameSite=Strict`) or Header `X-AEGIS-LAN-Token`",
                "firewall_command": "Read/Query ALLOWED (Emergency, Ask AEGIS, 35 Calculators, 11.5M Library, Offline Maps)",
                "client_browser_login": "Mutations BLOCKED (`403`) on Inventory, Vault, Uploads & Updater unless `X-AEGIS-LAN-Role: admin`",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In multi-family buildings or *Aldeia Segura* shelter points in Portugal/EU, one 16 GB MacBook running `./run_aegis_offline.sh --lan` can serve offline maps, medical references, and calculators simultaneously to 15+ smartphones over a single 10W Wi-Fi router.",
            "Remember on Android and iOS smartphones to tap *'Manter ligação Wi-Fi sem internet' / 'Keep Trying Wi-Fi'* when connecting to an air-gapped router so the phone does not fall back to dead mobile data.",
        ),
    },
    "FM-AEGIS-04": {
        "primary_literature_doc_ids": (
            "CISA-NIFOG-V202-2024",
            "NIST-SP800-184-CYBER",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "network field communications radio interoperability frequency power channel",
        "reference_specs_table": (
            {
                "offline_lan_topology": "1. Unplugged Home Wi-Fi Router on 12V Battery (`5.5x2.1mm` DC)",
                "host_ip_and_subnet": "Router DHCP (`192.168.1.x/24` or `192.168.0.x/24`), WAN unplugged",
                "setup_command": "Verify `12V DC` center-positive label -> wire via 3A fuse to 12V battery -> `./run_aegis_offline.sh --lan`",
                "device_capacity": "3–30+ phones, tablets & laptops simultaneously (~8–12 W draw)",
            },
            {
                "offline_lan_topology": "2. Direct Ethernet Cable PC-to-PC or Unmanaged Switch (Zero Router)",
                "host_ip_and_subnet": "Host `192.168.77.1/24` | Client `192.168.77.2/24` (Mask `255.255.255.0`, Gateway BLANK)",
                "setup_command": "macOS: `sudo ipconfig set en0 MANUAL 192.168.77.1 255.255.255.0` | Linux: `sudo ip addr add 192.168.77.1/24 dev eth0` | Win: `New-NetIPAddress -InterfaceAlias Ethernet -IPAddress 192.168.77.2 -PrefixLength 24`",
                "device_capacity": "2 PCs direct (Auto-MDIX Cat5e/Cat6) or 5–16 PCs via 5V/12V switch (zero RF signature)",
            },
            {
                "offline_lan_topology": "3. Standalone Laptop Wi-Fi Hotspot (Zero Router & Zero ISP)",
                "host_ip_and_subnet": "Linux `10.42.0.1` | macOS `192.168.2.1` | Windows `192.168.137.1`",
                "setup_command": "Linux: `nmcli device wifi hotspot ssid AEGIS-LAN password aegis-offline` | Win: add `KM-TEST Loopback` (`hdwwiz.exe`) + Mobile Hotspot | macOS: Internet Sharing -> Wi-Fi",
                "device_capacity": "2–10 phones & laptops directly to host laptop Wi-Fi",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Standard Portuguese ISP routers (*MEO FiberGateway*, *NOS*, *Vodafone Smart Router*) almost universally use `12V DC` (`1.5A–2.5A`) barrel jacks: keeping a pre-made `12V` battery clip-to-`5.5x2.1mm` fused cable in your emergency kit restores instant home Wi-Fi LAN for AEGIS during an *E-Redes* grid blackout.",
            "Always leave the **Gateway / Router** field empty on manual static-IP interfaces (`192.168.77.x`) so macOS, Windows, and Linux never misroute packets.",
        ),
    },
    "FM-AEGIS-05": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "WHO-COMM-EMERG-PREP-1999",
            "FEMA-P2064-ARE-YOU-READY",
        ),
        "literature_search_query": "recovery integrity verification cryptographic restore incident",
        "reference_specs_table": (
            {
                "maintenance_workflow": "Air-Gapped Code Transfer via `git bundle`",
                "command_or_endpoint": "`git bundle create aegis_update.bundle main` -> `git pull /usb/aegis_update.bundle main`",
                "verification_gate": "`python scripts/verify_pack_integrity.py` + `scripts/sync_release_notes.py --verify`",
                "safety_guarantee": "Transfers full commit history over USB with zero internet exposure",
            },
            {
                "maintenance_workflow": "Signed Offline Knowledge Pack Installation",
                "command_or_endpoint": "Section 10 -> `📦 Install Signed Offline Pack (.tar.gz)` (`POST /api/updater/install-pack`)",
                "verification_gate": "Ed25519 signature (`trusted_pack_pubkey.pem`) + SHA-256 + anti-rollback epoch check",
                "safety_guarantee": "Quarantines tampered, unsigned, or downgraded packs automatically",
            },
            {
                "maintenance_workflow": "Power-Loss Database & Zero-LLM Emergency Recovery",
                "command_or_endpoint": "`./run_aegis_offline.sh --emergency` (<9 ms boot, 18 MB RSS) + `sqlite3 .recover`",
                "verification_gate": "`./verify_airgap_integrity.sh` (5/5 Darwin sandbox-exec checks)",
                "safety_guarantee": "Critical life-safety protocols survive even if Python UI or MLX models fail",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Before wildfire or winter storm seasons in Portugal/EU, run **Section 10 -> Check for Updates** while internet is still operational, export a fresh `aegis_personal_migration_*.tar.gz`, and print `/api/plans/printable`.",
            "Treat found or borrowed USB drives in emergency shelters as untrusted media: never execute binaries from them and only import verified PDFs or Ed25519-signed AEGIS packs.",
        ),
    },
    "FM-AEGIS-06": {
        "primary_literature_doc_ids": (
            "CISA-NIFOG-V202-2024",
            "ANACOM-PT-RADIO-2024",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "radio communications interoperability relay channel antenna emergency",
        "reference_specs_table": (
            {
                "comms_tier": "Tier 1: Zero-Battery Smartphone Companion (`<350 KB` HTML)",
                "range_and_power": "Personal pocket reference | 0 W laptop draw (runs in phone browser Airplane Mode)",
                "interface": "`GET /api/plans/phone-companion.html` via LAN QR, USB cable, or AirDrop",
                "primary_use": "ORS/chlorine/ration math, 72h checklist, AM/LW frequencies & pinned manuals",
            },
            {
                "comms_tier": "Tier 2: AEGIS Offline Wi-Fi / Ethernet LAN Server",
                "range_and_power": "0–100 m building/camp | ~12–22 W total (MacBook Economy Mode + 12V router)",
                "interface": "`./run_aegis_offline.sh --lan` -> `http://<HOST_IP>:8421` (QR / Token)",
                "primary_use": "Full 11.53M encyclopedia, street A* detour maps, 35 calculators & local AI",
            },
            {
                "comms_tier": "Tier 3 & 4: USB LoRa Meshtastic + PMR446 / National AM-LW Radio",
                "range_and_power": "1–15+ km LoRa mesh (<0.5 W) + 2–8 km PMR446 voice + 500 km AM/LW receive",
                "interface": "USB Serial (`/dev/cu.usb*`, `/dev/ttyACM0`, `COM3+`) + PMR446 Ch 7 (`446.08125 MHz`)",
                "primary_use": "Zero-internet neighborhood SITREPs & scheduled 3-min top-of-hour voice nets",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In Portugal and EU jurisdictions (ANACOM QNAF), configure LoRa Meshtastic nodes strictly to `EU_868` (`869.525 MHz`, <=500 mW ERP, 10% duty cycle) and handheld walkie-talkies to license-exempt `PMR446` (`446.0–446.2 MHz`, <=0.5 W ERP, integral antenna).",
            "In the Americas (`US`, `CA`, `BR`) and `AU`, switch AEGIS's Country Profile so radio checks automatically adapt to `US_915` / `ANZ_915` LoRa and `FRS` / `GMRS` / `UHF CB` allocations.",
        ),
    },
    "FM-AEGIS-07": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "CISA-NIFOG-V202-2024",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "system configuration recovery verification security access",
        "reference_specs_table": (
            {
                "windows_error_symptom": "`Python was not found; run without arguments to install from Microsoft Store`",
                "root_cause": "0-byte Microsoft Store `python.exe` App Execution Alias hijacking `%PATH%`",
                "exact_powershell_fix": "Settings → Apps → Advanced app settings → App execution aliases → Toggle OFF `python.exe` & `python3.exe`; run `py -3.12 -m venv .venv`",
            },
            {
                "windows_error_symptom": "`PSSecurityException` / `Microsoft Visual C++ 14.0 is required` / `MAX_PATH`",
                "root_cause": "Restricted script policy, non-64-bit/bleeding-edge Python missing binary wheels, or >260-char path",
                "exact_powershell_fix": "`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`; use 64-bit Python `3.12` + `--only-binary=:all:`; place repo at `C:\\AEGIS-M4` & set `LongPathsEnabled=1`",
            },
            {
                "windows_error_symptom": "Phones time out on `192.168.x.x:8421` even with Firewall rule OR `WinError 32` DB lock",
                "root_cause": "Offline Wi-Fi marked `Public` by Windows NCSI probe, or Defender locking `.db-wal`",
                "exact_powershell_fix": "`Get-NetConnectionProfile | Set-NetConnectionProfile -NetworkCategory Private` + exclude `C:\\AEGIS-M4\\dist\\tmp` in Defender",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "On Portuguese/Brazilian Windows 10/11 installations where usernames often contain accented characters (`C:\\Users\\João\\Área de Trabalho\\...`), ALWAYS install AEGIS at an ASCII root path (`C:\\AEGIS-M4`) so C++ extensions (`libzim`, `PyMuPDF`) never fail on Win32 ANSI path APIs.",
            "Keep the offline `python-3.12.8-amd64.exe` installer and `dist\\wheels_win64` archived on your `exFAT` USB stick so any Windows PC can be provisioned without Microsoft Store or internet.",
        ),
    },
    "FM-AEGIS-08": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "CISA-NIFOG-V202-2024",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "operating system recovery configuration access verification",
        "reference_specs_table": (
            {
                "linux_error_symptom": "`error: externally-managed-environment` (PEP 668) or `ensurepip is not available`",
                "distro_scope": "Ubuntu 24.04 / Debian 12 / Mint 22 / Fedora 40+",
                "exact_shell_fix": "`sudo apt install -y python3-venv python3-pip libgl1 libglib2.0-0` -> `python3 -m venv .venv && .venv/bin/pip install ...`",
            },
            {
                "linux_error_symptom": "`OSError: [Errno 28] No space left on device` with 100+ GB free on `/`",
                "distro_scope": "Fedora, Arch, Debian with RAM-backed `/tmp` (`tmpfs` capped at 50% RAM)",
                "exact_shell_fix": "`mkdir -p ~/AEGIS-M4/dist/tmp && export TMPDIR=~/AEGIS-M4/dist/tmp` before unpacking wheels/ZIMs",
            },
            {
                "linux_error_symptom": "`PermissionError: [Errno 13] '/dev/ttyACM0'` or `ModemManager` garbling LoRa/GPS",
                "distro_scope": "All systemd Linux distributions with USB serial devices",
                "exact_shell_fix": "`sudo usermod -aG dialout $USER` (re-login) + `sudo systemctl disable --now ModemManager`",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Refurbished European business ThinkPads/Latitudes (8–16 GB RAM) running Ubuntu 24.04 LTS or Debian 12 make ideal low-cost, zero-telemetry municipal or *Aldeia Segura* AEGIS LAN workstations.",
            "Remember on Fedora/RHEL systems that `firewalld` blocks TCP `8421` by default even on home subnets until explicitly opened for `192.168.0.0/16`.",
        ),
    },
    "FM-AEGIS-09": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "WHO-COMM-EMERG-PREP-1999",
            "FEMA-P2064-ARE-YOU-READY",
        ),
        "literature_search_query": "system memory hardware verification integrity configuration",
        "reference_specs_table": (
            {
                "macos_error_symptom": "`No matching distribution found for mlx` on an M1/M2/M3/M4 Mac",
                "root_cause": "Terminal or `/usr/local/bin/python3` running under Intel Rosetta 2 (`x86_64`) emulation",
                "exact_macos_fix": "`env /usr/bin/arch -arm64 /bin/zsh` -> verify `uname -m` == `arm64` -> rebuild `.venv` with `/opt/homebrew/bin/python3.12`",
            },
            {
                "macos_error_symptom": "`cannot be opened because the developer cannot be verified` / LAN blocked on macOS 15+",
                "root_cause": "`com.apple.quarantine` extended attributes from USB/AirDrop, or Sequoia *Local Network* toggle OFF",
                "exact_macos_fix": "`xattr -cr ~/AEGIS-M4` + enable Terminal/Python in *System Settings → Privacy & Security → Local Network*",
            },
            {
                "macos_error_symptom": "Unified Memory swap growth or Metal OOM on 8 GB / 16 GB MacBook",
                "root_cause": "Running `AEGIS-12B` (`~7.4 GB`) concurrently with heavy background VMs/browsers",
                "exact_macos_fix": "Use `ECONOMY` (`AEGIS-E4B`, `~3.1 GB`, `30+ tok/s`) for zero-swap multitasking, or `REFERENCE` (`<250 MB`) on 8 GB Macs",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "An Apple Silicon M4 MacBook Pro consumes only `~8–14 W` in AEGIS `ECONOMY` / `REFERENCE` mode, running `5–9x` longer per Wh on a 12V USB-C PD (`65W`) car/solar adapter than an older x86 gaming laptop.",
            "Archive `Command_Line_Tools_for_Xcode.dmg` on your `exFAT` backup SSD so a macOS system update never strands `git` or Python headers offline.",
        ),
    },
    "FM-AEGIS-10": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "WHO-COMM-EMERG-PREP-1999",
            "CISA-NIFOG-V202-2024",
        ),
        "literature_search_query": "architecture verification testing operational fallback",
        "reference_specs_table": (
            {
                "hardware_tier": "Apple Silicon M1–M4 (`16 GB+` Unified Memory)",
                "recommended_engine": "Native 4-bit MLX (`AEGIS-E4B` `~3.1 GB`, `AEGIS-12B` `~7.4 GB`, `MedGemma-2-E4B` `~3.2 GB`)",
                "offline_launch_config": "`HF_HUB_OFFLINE=1 ./run_aegis_offline.sh` (verify `~/.cache/huggingface/hub/models--*` cached)",
            },
            {
                "hardware_tier": "Windows / Linux with NVIDIA RTX (`6–24 GB VRAM`) or AMD GPU (`ROCm`/`Vulkan`)",
                "recommended_engine": "Offline `Ollama` (`127.0.0.1:11434`) or portable `llama-server` (`127.0.0.1:8080`) with `Q4_K_M` GGUF (`-ngl 99`)",
                "offline_launch_config": "`AEGIS_LOCAL_LLM_URL=http://127.0.0.1:11434 AEGIS_LOCAL_LLM_MODEL=aegis-local ./run_aegis_offline.sh`",
            },
            {
                "hardware_tier": "Pure-CPU Windows / Linux / Intel Mac (`4–8 GB RAM`) or Degraded Battery",
                "recommended_engine": "Deterministic `REFERENCE` Mode (`--no-llm` / `-NoLlm`) OR compact `1.2B–2B Q4_K_M` GGUF (`-ngl 0`)",
                "offline_launch_config": "`./run_aegis_offline.sh --no-llm` (`<250 MB RAM`, `<50 ms` exact lookups across all 35 calculators & 11.5M library)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Even when attaching an external local `Ollama` or `llama.cpp` GGUF checkpoint on Windows/Linux, AEGIS's Portuguese/EU localization adapter (`country_profiles.py`), `SafetyTriageEngine`, and `CitationFirewall` remain 100% active in front of and behind the model.",
            "Test cold-loading your local AI model with Wi-Fi physically disabled at least once after installation so missing tokenizer JSON files are caught before an outage.",
        ),
    },
    "FM-AEGIS-11": {
        "primary_literature_doc_ids": (
            "CISA-NIFOG-V202-2024",
            "NIST-SP800-184-CYBER",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "network troubleshooting connectivity access communications",
        "reference_specs_table": (
            {
                "browser_error": "`ERR_CONNECTION_REFUSED` (<1 second)",
                "probable_layer_cause": "AEGIS started without `--lan` / `-Lan` (bound only to `127.0.0.1:8421`)",
                "diagnostic_and_fix": "Check `lsof -nP -iTCP:8421` / `netstat -ano | findstr 8421` -> restart with `./run_aegis_offline.sh --lan`",
            },
            {
                "browser_error": "`ERR_CONNECTION_TIMED_OUT` (15–30 seconds)",
                "probable_layer_cause": "Phone 4G/5G cellular fallback, Host Firewall (`Public` profile / Sequoia privacy), Guest Wi-Fi AP Isolation, or VPN",
                "diagnostic_and_fix": "Phone: **Airplane Mode ON + Wi-Fi ON** ('Keep Trying Wi-Fi'); Host: open TCP `8421` on Private LAN & turn OFF VPNs",
            },
            {
                "browser_error": "`ERR_SSL_PROTOCOL_ERROR`, `401 Unauthorized`, or `403 Forbidden`",
                "probable_layer_cause": "Browser typed `https://` on HTTP port `8421`, stale LAN token cookie, or non-admin LAN mutation guard",
                "diagnostic_and_fix": "Use explicit `http://<HOST_IP>:8421`, re-scan Pairing QR (`/?lan_token=...`), and run edits on localhost (or `X-AEGIS-LAN-Role: admin`)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Notice on Portuguese/European ISP routers (*MEO*, *NOS*, *Vodafone*): the secondary `*_Guest` / `*_Convidados` Wi-Fi network has **AP Client Isolation** hardcoded ON — always connect both the AEGIS laptop and family phones to the primary home Wi-Fi SSID!",
            "iOS *Assistência Wi-Fi* (*Settings → Mobile Service → Wi-Fi Assist*) frequently hijacks local `192.168.1.x` requests when fiber is cut; toggling Airplane Mode + Wi-Fi fixes it instantaneously.",
        ),
    },
    "FM-AEGIS-12": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "FEMA-P2064-ARE-YOU-READY",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "power outage recovery automatic service continuity",
        "reference_specs_table": (
            {
                "platform_daemon": "Linux `systemd` (`/etc/systemd/system/aegis-m4.service`)",
                "boot_and_crash_policy": "`WantedBy=multi-user.target` + `Restart=always` (`RestartSec=3`)",
                "lid_and_power_setting": "`HandleLidSwitch=ignore` in `/etc/systemd/logind.conf` + BIOS `AC Power Recovery = On`",
            },
            {
                "platform_daemon": "macOS `launchd` (`~/Library/LaunchAgents/org.aegis.m4.plist`)",
                "boot_and_crash_policy": "`RunAtLoad=true` + `KeepAlive=true` with fixed `AEGIS_LAN_TOKEN`",
                "lid_and_power_setting": "`sudo pmset -c sleep 0 disablesleep 1 autorestart 1 displaysleep 2` (revert `disablesleep 0` before bagging!)",
            },
            {
                "platform_daemon": "Windows 10/11 Task Scheduler (`Register-ScheduledTask -AtStartup`)",
                "boot_and_crash_policy": "Runs `run_aegis_windows.ps1 -Lan -LanToken ...` under `SYSTEM` prior to interactive login",
                "lid_and_power_setting": "`powercfg /setacvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION 0`",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "An `8–12 W` Intel N100 Mini-PC or Mac Mini M4 running AEGIS 24/7 via `systemd`/`launchd` draws `<250 Wh/day`, easily powered around the clock by a single `12.8V 100Ah LiFePO4` (`1,280 Wh`) solar battery in an off-grid *quinta* or municipal shelter.",
            "Always print and laminate a small card taped to the server showing its static IP (`http://192.168.1.10:8421`), LAN PIN, and laminated Pairing QR Code so any family member can connect even if the operator is away.",
        ),
    },
    "FM-AEGIS-13": {
        "primary_literature_doc_ids": (
            "IEC-60364-NEC690-PV",
            "NIST-SP800-184-CYBER",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "solar battery dc voltage current protection power",
        "reference_specs_table": (
            {
                "sbc_subsystem": "DC Power Supply (`12.8V/25.6V LiFePO4 -> 5.15V DC @ 5A`)",
                "engineering_requirement": "Synchronous buck converter set to `5.15V` unloaded, `5A` inline fuse, `<30 cm` `16–18 AWG` leads",
                "diagnostic_verification": "`vcgencmd get_throttled` MUST output `throttled=0x0` under NVMe + CPU load",
            },
            {
                "sbc_subsystem": "Storage Medium (M.2 NVMe HAT+ vs Industrial High-Endurance microSD)",
                "engineering_requirement": "`BOOT_ORDER=0xf416` NVMe SSD strongly preferred; if microSD, mount `/tmp` & `/var/log` as `tmpfs`",
                "diagnostic_verification": "`lsblk` confirms `/` mounted on `/dev/nvme0n1p2` with `noatime`",
            },
            {
                "sbc_subsystem": "All-in-One `6.5 W` Solar Shelter Node (`wlan0` AP + AEGIS `--lan --no-llm`)",
                "engineering_requirement": "`nmcli device wifi hotspot ssid AEGIS-ABRIGO password aegis-offline` (`10.42.0.1:8421`)",
                "diagnostic_verification": "`~155 Wh/day` energy budget; `<350 MB` RSS serving 15+ smartphones simultaneously",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In sunny Iberian/Mediterranean climates (even winter `2.5–3.5 peak sun hours` in Portugal), a single `100 W` 12V solar panel + `50 Ah LiFePO4` battery powers a Raspberry Pi 5 AEGIS shelter server + USB Meshtastic LoRa gateway 24/7 indefinitely.",
            "Never connect a `12V` battery directly to a Raspberry Pi `5V` USB-C port without verifying the buck converter output voltage (`5.15V DC`) first with a multimeter.",
        ),
    },
    "FM-AEGIS-14": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "FEMA-P2064-ARE-YOU-READY",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "storage database integrity recovery file system backup",
        "reference_specs_table": (
            {
                "data_category": "Writable Runtime & User State (`dist/tmp/*.db`, `.db-wal`, `.venv/`)",
                "size_footprint": "`~150 MB – 1.2 GB`",
                "mandatory_placement": "**Internal Host SSD ONLY** (NEVER on SMB/NFS NAS shares — prevents `database is locked`)",
            },
            {
                "data_category": "Read-Only Bulk Encyclopedias & Maps (`dist/kiwix_zims/`, `dist/maps/`, `dist/encyclopedia/`)",
                "size_footprint": "`6 GB – 65+ GB`",
                "mandatory_placement": "External USB 3.2 NVMe SSD or NAS via `ln -s` (macOS/Linux) or `cmd /c mklink /J` (Windows, no Admin needed)",
            },
            {
                "data_category": "Local AI Checkpoints (`HF_HOME` / `OLLAMA_MODELS` / `.gguf`)",
                "size_footprint": "`3 GB – 18 GB`",
                "mandatory_placement": "Internal SSD or USB-C `10 Gbps` NVMe SSD (`export HF_HOME=/Volumes/AEGIS_SSD/hf`)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "This split-storage topology lets older `128 GB` MacBook Airs or school/municipal laptops with only `5 GB` free internal disk serve the entire `29 GB+` `--full` AEGIS encyclopedia and maps off an external USB-C SSD.",
            "Always plug external NVMe enclosures directly into the laptop chassis USB-C/USB 3.0 port rather than unpowered 4-port USB 2.0 hubs to avoid peak-current disconnects.",
        ),
    },
    "FM-AEGIS-15": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "CISA-NIFOG-V202-2024",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "cryptographic certificate authentication security network",
        "reference_specs_table": (
            {
                "browser_capability": "Emergency Guides, Ask AEGIS, 35 Calculators, 11.5M Library, Maps Pan/Zoom & File Upload",
                "plain_http_lan_status": "**WORKS 100% ON PLAIN `http://<HOST_IP>:8421`** (Zero TLS setup required!)",
                "https_lan_requirement": "Optional",
            },
            {
                "browser_capability": "Live Smartphone `navigator.geolocation` GPS Dot, Browser `WebSerial` & Live Microphone",
                "plain_http_lan_status": "Allowed on `http://127.0.0.1:8421`, **Blocked by iOS/Chrome on remote `http://192.168.x.x`**",
                "https_lan_requirement": "Requires local `https://<HOST_IP>:8443` via offline `openssl` SAN cert (`<=825 days` + `IP:` SAN)",
            },
            {
                "browser_capability": "iOS / Android Root CA Full Trust (`aegis_rootCA.crt`)",
                "plain_http_lan_status": "N/A",
                "https_lan_requirement": "iOS: Install Profile + *Settings → General → About → Certificate Trust Settings → ON* (keep `.key` secret on host!)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Public CA certificates (such as Let's Encrypt) expire every 90 days and fail completely during a prolonged internet outage, whereas an offline `3650-day` local `aegis_rootCA.crt` remains valid for 10 years without internet!",
            "Even without setting up HTTPS, any user can read exact offline GPS coordinates from their phone's built-in Compass/GPS app and type them into AEGIS Maps over plain HTTP.",
        ),
    },
    "FM-AEGIS-16": {
        "primary_literature_doc_ids": (
            "CISA-NIFOG-V202-2024",
            "ANACOM-PT-RADIO-2024",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "antenna line of sight radio relay frequency link power",
        "reference_specs_table": (
            {
                "bridge_medium": "Outdoor Shielded Cat5e / Cat6 STP Copper Ethernet",
                "effective_range": "`<= 100 m` at `1 Gbps` (`<= 250 m` at `10 Mbps` CCTV-Extend mode)",
                "power_and_protection": "`0 W` passive cable (or `3 W` mid-span switch) + mandatory grounded RJ45 lightning surge arrestors",
            },
            {
                "bridge_medium": "5 GHz Directional Outdoor CPE Pair (WDS Transparent Bridge, `20 MHz` width)",
                "effective_range": "`300 m – 5+ km` unobstructed optical + Fresnel line-of-sight (`RSSI > -68 dBm`)",
                "power_and_protection": "`~4.5–6 W` per unit via `12V/24V` passive PoE injector directly off solar battery",
            },
            {
                "bridge_medium": "Offline Static `WireGuard` Layer-3 Tunnel (`wg0` `10.99.0.1/24`)",
                "effective_range": "Across any shared or untrusted multi-hop community Wi-Fi mesh",
                "power_and_protection": "ChaCha20-Poly1305 end-to-end encryption with zero internet coordination servers",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In rural Portuguese *aldeias*, *quintas*, or dispersed farmsteads, a single pair of `24V/12V` passive-PoE 5 GHz outdoor CPE panels (~9 W total) connects a hillside main house and valley workshop/neighbor shelter up to 3–5 km away to one shared AEGIS server.",
            "Comply with ANACOM / ETSI `EN 301 893` outdoor `5 GHz` (`5470–5725 MHz`) EIRP and DFS radar-avoidance settings on all outdoor directional bridges.",
        ),
    },
    "FM-AEGIS-17": {
        "primary_literature_doc_ids": (
            "FEMA-P2064-ARE-YOU-READY",
            "WHO-COMM-EMERG-PREP-1999",
            "CISA-NIFOG-V202-2024",
        ),
        "literature_search_query": "evacuation route map hazard location terrain planning",
        "reference_specs_table": (
            {
                "gis_layer": "Global Base Atlas (`dist/maps/aegis_world_gis_10m.json.gz`)",
                "zoom_and_resolution": "`z0 – z8` worldwide (Natural Earth `1:10m` coastlines, borders, highways, rivers, peaks, cities)",
                "troubleshooting_check": "Always renders everywhere on Earth even when zero regional `.pmtiles` packs are installed",
            },
            {
                "gis_layer": "Regional Street, Building & POI Archives (`dist/maps/*.pmtiles`)",
                "zoom_and_resolution": "`z0 – z14/15` OpenStreetMap streets, paths, hospitals, water points & 3D buildings",
                "troubleshooting_check": "Check `/api/maps/catalog`; extract custom bbox via `pmtiles extract src.pmtiles dst.pmtiles --bbox=...`",
            },
            {
                "gis_layer": "SRTM 3D DEM & Hillshade (`dist/maps/aegis_dem_tiles.sqlite`)",
                "zoom_and_resolution": "Terrarium RGB elevation tiles + cursor meter altitude + well/route elevation profiling",
                "troubleshooting_check": "Test `GET /api/maps/elevation?lat=38.72&lon=-9.13`; ensure browser WebGL hardware acceleration is ON",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Remember to include Atlantic/island bounding boxes (`Açores` `-31.5,36.8,-24.9,39.9` and `Madeira` `-17.3,32.3,-16.2,33.2`) if deploying AEGIS in the Portuguese autonomous regions (`fetch_offline_maps.py --country=PT` covers Mainland + Islands when present).",
            "After upgrading AEGIS, press `Cmd+Shift+R` (`Ctrl+F5` on Windows/Linux) once in the browser so cached map style definitions refresh cleanly.",
        ),
    },
    "FM-AEGIS-18": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "WHO-COMM-EMERG-PREP-1999",
            "FEMA-P2064-ARE-YOU-READY",
        ),
        "literature_search_query": "document archive verification integrity quarantine extraction",
        "reference_specs_table": (
            {
                "library_symptom": "`.zim` file fails to open in `libzim` or measures exactly `4,294,967,295 bytes` (`4.0 GB`)",
                "root_cause": "Interrupted download or silent 4 GB truncation caused by copying onto a `FAT32` USB drive",
                "exact_fix": "Verify `libzim.Archive(path).all_entry_count`; re-copy intact `.zim` via `exFAT`-formatted USB into `dist/kiwix_zims/`",
            },
            {
                "library_symptom": "Uploaded OEM service manual PDF returns `0` searchable words in Ask AEGIS / Library",
                "root_cause": "Vintage scanned raster PDF containing JPEG page images with no embedded OCR text layer",
                "exact_fix": "Run offline OCR first: `ocrmypdf -l por+eng --deskew --skip-text raw_scan.pdf searchable_manual.pdf`",
            },
            {
                "library_symptom": "PDF blocked by owner-encryption flag OR page flagged `QUARANTINED` after upload",
                "root_cause": "PDF permission bit set, or `user_manual_importer.py` caught embedded prompt-injection phrasing",
                "exact_fix": "Unlock unpassworded PDFs via `qpdf --decrypt in.pdf out.pdf`; visually inspect `QUARANTINED` pages (Law 9.2)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Install `tesseract-ocr-por` alongside `tesseract-ocr-eng` on your workstation before a crisis so scanned Portuguese civil-protection, *RTIEBT* electrical, agricultural, and tractor manuals OCR with 99%+ diacritic accuracy.",
            "Any standard `.zim` downloaded from `download.kiwix.org` (such as `wikipedia_pt_all_maxi.zim`) works via simple drag-and-drop into `dist/kiwix_zims/`.",
        ),
    },
    "FM-AEGIS-19": {
        "primary_literature_doc_ids": (
            "SAE-J1979-OBD2-ISO6469",
            "CISA-NIFOG-V202-2024",
            "ANACOM-PT-RADIO-2024",
        ),
        "literature_search_query": "diagnostic connector serial radio frequency vehicle fault",
        "reference_specs_table": (
            {
                "usb_peripheral": "Meshtastic LoRa Transceiver (`Heltec V3`, `LILYGO T-Beam`, `RAK4631`)",
                "uart_chip_and_baud": "`CP2102` / `CH9102` / `nRF52 CDC` @ `115200 baud` (`/dev/cu.usb*`, `/dev/ttyACM0`, `COM3+`)",
                "aegis_integration": "`GET /api/comms/usb-status` & `POST /api/comms/usb-sitrep` (`EU_868` in PT/EU; `US_915` in US/BR)",
            },
            {
                "usb_peripheral": "USB GPS / GNSS Receiver (`u-blox` VK-162 / GlobalSat BU-353N5)",
                "uart_chip_and_baud": "`CDC-ACM` / `PL2303` @ `9600` or `38400 baud` (`NMEA 0183` `$GPGGA` / `$GNRMC`)",
                "aegis_integration": "Zero-internet latitude, longitude & altitude fix in `45–90s` sky view -> enter/feed into Offline Maps",
            },
            {
                "usb_peripheral": "Vehicle `ELM327` USB OBD-II Scanner & `RTL-SDR Blog V3/V4` Wideband Receiver",
                "uart_chip_and_baud": "ELM327: `CH340`/`FT232` @ `38400`/`115200 baud` (`ATRV`/`03`) | RTL-SDR: `RTL2832U` (`0.5–1766 MHz` RX)",
                "aegis_integration": "Read vehicle DTCs (`P0xxx`/`U0xxx`) for Domain 12 fault trees; receive VHF/AM/PMR446 emergency broadcasts",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Archive offline Windows/macOS installers for `Silicon Labs CP210x`, `WCH CH340/CH9102`, and `FTDI FT232` USB-UART chips on your `exFAT` rescue USB — without those 5 MB drivers, Windows cannot open `COM` ports for LoRa, GPS, or OBD-II cables offline!",
            "Always label real 4-wire **DATA** USB-C/Micro-USB cables with colored tape in your field kit so you never waste time debugging a 2-wire charge-only cable.",
        ),
    },
    "FM-AEGIS-20": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "CISA-NIFOG-V202-2024",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "deployment isolation recovery verification configuration network",
        "reference_specs_table": (
            {
                "container_scenario": "Air-Gapped Linux / NAS Server (`Synology`, `TrueNAS`, `Proxmox`, `Ubuntu Server`)",
                "packaging_and_run_cmd": "`docker save aegis-m4:latest -o aegis_oci.tar` -> `docker load -i aegis_oci.tar` -> `-v $(pwd)/dist:/app/dist`",
                "gpu_and_network_note": "Use `--network host` on Linux if bridging to host `127.0.0.1:11434` Ollama while keeping Law 7 air-gap",
            },
            {
                "container_scenario": "Windows 10/11 WSL2 Container Accessible to Physical Wi-Fi Phones",
                "packaging_and_run_cmd": "`netsh interface portproxy add v4tov4 listenaddress=0.0.0.0 listenport=8421 connectaddress=<WSL_IP> connectport=8421`",
                "gpu_and_network_note": "Required because WSL2 Hyper-V NAT (`172.2x.x.x`) isolates container ports from physical `192.168.1.x` Wi-Fi",
            },
            {
                "container_scenario": "Apple Silicon M1–M4 MacBook Workstation",
                "packaging_and_run_cmd": "**Use native `.venv` (`./run_aegis_offline.sh`) instead of Docker!**",
                "gpu_and_network_note": "Docker Desktop's Linux VM cannot access Apple Metal `mlx` GPU and wastes `2–4 GB` Unified Memory",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Keeping a pre-built `aegis_m4_amd64.tar` OCI image on your `exFAT` rescue SSD guarantees instant deployment on any borrowed Linux server or municipal NAS without needing matching system Python or C libraries.",
            "Always verify `-v /host/path/dist:/app/dist` bind-mount persistence before storing personal inventory or medical notes inside a container.",
        ),
    },
    "FM-AEGIS-21": {
        "primary_literature_doc_ids": (
            "WHO-COMM-EMERG-PREP-1999",
            "FEMA-P2064-ARE-YOU-READY",
            "CISA-NIFOG-V202-2024",
        ),
        "literature_search_query": "battery power conservation emergency communication access",
        "reference_specs_table": (
            {
                "client_device_class": "Modern iPhone / Android Smartphone (`Safari` / `Chrome`)",
                "typical_power_draw": "`0.5 – 1.2 W` (`10–25x` lower than a laptop!)",
                "optimal_aegis_workflow": "Add `http://<HOST_IP>:8421` to Home Screen + save `aegis_phone_companion.html` into *On My iPhone / Downloads*",
            },
            {
                "client_device_class": "Legacy iPad (`iOS 12–15`) or Budget `2 GB RAM` Android Tablet",
                "typical_power_draw": "`1.5 – 3.0 W`",
                "optimal_aegis_workflow": "Keep Maps in `2D` (`0°` pitch), enable High-Contrast (`◐`) + Large Text (`A+`), use `REFERENCE`/`ECONOMY` profile",
            },
            {
                "client_device_class": "E-Ink Reader (`Kindle` / `Kobo` `6\"–10\"` E-Paper Display)",
                "typical_power_draw": "`0.0 W` static page hold (`2–4 weeks` per charge, readable in direct midday sun!)",
                "optimal_aegis_workflow": "Export `/api/plans/printable` & key Pillar 1–11 Field Manuals as PDFs over USB, or browse LAN in High-Contrast (`◐`)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "On iPhones/iPads, verify offline files are saved under **Ficheiros → No Meu iPhone** (*On My iPhone*), NOT *iCloud Drive*, which silently offloads files when storage gets tight.",
            "A cheap second-hand Kobo/Kindle loaded with exported AEGIS PDF manuals and national Portuguese/EU emergency tables provides an indestructible zero-glare field manual in outdoor repair or agricultural work.",
        ),
    },
    "FM-AEGIS-22": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "WHO-COMM-EMERG-PREP-1999",
            "CISA-NIFOG-V202-2024",
        ),
        "literature_search_query": "encryption confidentiality access control credential security",
        "reference_specs_table": (
            {
                "protection_boundary": "Host Internal SSD & External Backup USB Media",
                "cryptographic_control": "`FileVault` (macOS), `LUKS2` (Linux), `BitLocker` (Windows) + portable `VeraCrypt` container / `openssl -aes-256-cbc -pbkdf2`",
                "threat_mitigated": "Physical theft or loss of laptop/pendrive exposing stockpile inventory, medical dependencies & cache GPS waypoints",
            },
            {
                "protection_boundary": "Active Multi-User Shelter Wi-Fi / Ethernet LAN (`0.0.0.0:8421`)",
                "cryptographic_control": "Token-authenticated `HttpOnly; SameSite=Strict` cookie + non-admin `403` mutation firewall + instant token rotation",
                "threat_mitigated": "Unauthorized LAN client reading personal migration tarballs or deleting household pantry/vault records",
            },
            {
                "protection_boundary": "Checkpoint / Shared Team Lending ('Clean Travel Profile')",
                "cryptographic_control": "Boot with isolated database path (`AEGIS_DB_PATH=/tmp/public_aegis.db ./run_aegis_offline.sh`)",
                "threat_mitigated": "Provides 100% public medical/engineering/map intelligence while mounting zero private household records",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In compliance with European privacy principles (GDPR / Domain 24 civilian consent), Section 9 *Aldeia Segura* neighborhood welfare rosters require explicit opt-in consent before logging any resident's medical power or evacuation dependency.",
            "Store written recovery keys for FileVault/BitLocker/VeraCrypt inside a physical waterproof document pouch separate from the laptop bag.",
        ),
    },
    "FM-AEGIS-23": {
        "primary_literature_doc_ids": (
            "NIST-SP800-184-CYBER",
            "FEMA-P2064-ARE-YOU-READY",
            "WHO-COMM-EMERG-PREP-1999",
        ),
        "literature_search_query": "corrupted recovery degraded fallback bare metal emergency",
        "reference_specs_table": (
            {
                "catastrophic_failure": "Laptop at `<= 5–10%` battery with zero charging until morning",
                "immediate_recovery_command": "`./run_aegis_offline.sh --emergency` (`18 MB RAM`, `<15 ms` boot, zero GPU spin-up) + export `phone-companion.html` -> power OFF",
                "rto_and_guarantee": "`< 15 seconds` to secure life-safety references onto smartphone before shutting laptop down",
            },
            {
                "catastrophic_failure": "`sqlite3.DatabaseError: database disk image is malformed` after hard power cut",
                "immediate_recovery_command": "Delete `dist/tmp/aegis_runtime_working.db*` (auto-clones golden `seed_pack`); run `sqlite3 dist/tmp/aegis_user_state.db \".recover\"`",
                "rto_and_guarantee": "`< 60 seconds`; signed `dist/seed_pack/aegis_seed_corpus.db` remains untouched and Ed25519-verifiable",
            },
            {
                "catastrophic_failure": "Broken `.venv` after OS update OR dead web browser",
                "immediate_recovery_command": "Rebuild offline from `dist/wheels_<os>` (`pip install --no-index --find-links=...`) OR invoke calculators/manuals via `python -c` / `grep`",
                "rto_and_guarantee": "Law 8 guarantee: deterministic calculators & plain-text UTF-8 manuals work without browser or LLM",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Keep a cheap USB-C power meter (`€8`) in your laptop sleeve: seeing real-time watt draw drop from `28 W` (screen bright + 12B LLM) down to `4.5 W` (screen 10% + `--no-llm` Reference Mode) stretches a single MacBook charge across an entire week of scheduled check-ins.",
            "Never modify files directly inside `dist/seed_pack/` or `dist/knowledge_packs/` so `make verify-integrity` always has an immutable cryptographic baseline.",
        ),
    },
    "FM-AEGIS-24": {
        "primary_literature_doc_ids": (
            "FEMA-P2064-ARE-YOU-READY",
            "WHO-COMM-EMERG-PREP-1999",
            "NIST-SP800-184-CYBER",
        ),
        "literature_search_query": "preparedness drill checklist verification testing emergency plan",
        "reference_specs_table": (
            {
                "drill_phase": "Phase 1 & 2: Cryptographic Integrity + Cold-Boot Air-Gap AI & Street Maps",
                "physical_test_condition": "Wi-Fi physically OFF + WAN cable unplugged + full OS reboot",
                "pass_criteria": "`13/13` Ed25519 packs `OK`; `AEGIS-E4B` & `MedGemma-2-E4B` answer offline; home street zooms to `z14+` with A* detour & SRTM elevation",
            },
            {
                "drill_phase": "Phase 3: 12V Battery Router LAN + Airplane-Mode Phone Companion",
                "physical_test_condition": "Router powered off `12V` battery (`WAN` empty); phone in **Airplane Mode + Wi-Fi ON**",
                "pass_criteria": "Phone scans Pairing QR, queries `http://<HOST_IP>:8421`, downloads `aegis_phone_companion.html`, and runs it with Wi-Fi OFF",
            },
            {
                "drill_phase": "Phase 4: Second-PC Migration Restore + Physical Paper Kit",
                "physical_test_condition": "64–128 GB `exFAT` rescue SSD + printed `/api/plans/printable` waterproof binder",
                "pass_criteria": "`aegis_personal_migration_bundle.tar.gz` + `dist/wheels_<os>` verified on 2nd computer with SHA-256 match",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Run this 30-minute Air-Gap Blackout Drill twice a year in Portugal/EU: once in **May** (before summer rural wildfire season) and once in **October** (before Atlantic winter storms and flooding).",
            "Upload your municipality's official *Plano Municipal de Emergência de Proteção Civil* PDF and your exact household solar inverter/generator manuals into Section 4 before exporting your `exFAT` rescue bundle.",
        ),
    },
    # ==========================================================================
    # 12. EMP, OVERLAND NAVIGATION, MOBILE WATER, AUSTERE TRAUMA & PFA (10)
    # ==========================================================================
    "FM-EMP-01": {
        "primary_literature_doc_ids": (
            "FEMA-READY-OUTAGE-2020",
            "ORNL-NWSS-KEARNY-FALLOUT",
            "DOE-NLR-MICROGRID-GEN",
            "IEC-60364-NEC690-PV",
        ),
        "literature_search_query": "power outage surge disconnect generator battery electronics blackout",
        "reference_specs_table": (
            {
                "component": "Improvised Galvanized Steel Faraday Bin",
                "specification": "0.5–0.8 mm continuous galvanized steel can + bare-metal rim lid + conductive Al foil tape",
                "critical_tolerance": "Zero unsealed slots >10 mm; 100% internal cardboard/foam dielectric lining",
                "verification_check": "RF attenuation check (cell/FM signal drop) — note: NOT formal 50 kV/m MIL-STD certification",
            },
            {
                "component": "Post-EMP Vehicle ECU Latch Triage",
                "specification": "Disconnect 12V negative (-) post for 10–15 min; inspect 80–120A main fuse & fuel-pump relay",
                "critical_tolerance": "Resting 12V lead-acid >= 12.2 V before cranking; max 15 s crank / 60 s cool",
                "verification_check": "Confirm dash check-engine illumination & fuel-pump prime hum on Key-ON",
            },
            {
                "component": "Offline Workstation Power Preservation",
                "specification": "Switch AEGIS-M4 to Zero-LLM Dark Reference Mode (<4 W vs 22 W FULL GPU)",
                "critical_tolerance": "Export <350 KB Phone Companion HTML before shutting laptop completely OFF",
                "verification_check": "Verify 12V USB-C PD car charging (92% eff) vs idling AC inverter (~55% eff)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Applies universally across 120V/60Hz North American (NEC/NFPA 70) and 230V/50Hz European (IEC 60364 / RTIEBT) grids: immediately open the main service disconnect breaker (Disjuntor Geral / Main 200A Breaker) after a violent grid anomaly to protect surviving household appliances from destructive utility re-energization spikes.",
            "Keep a pre-printed emergency radio schedule matching your region (US NOAA Weather Radio 162.400–162.550 MHz + AM 640–1610 kHz; Portugal Antena 1 AM 666/720/756 kHz + FM) inside the shielded container.",
        ),
    },
    "FM-NAV-01": {
        "primary_literature_doc_ids": (
            "USARMY-FM3-25-26-LANDNAV",
            "USGS-TOPO-MAP-SYMBOLS",
            "USARMY-FM21-76-PDF-PUBLIC",
        ),
        "literature_search_query": "compass azimuth declination map contour grid utm pace count navigation",
        "reference_specs_table": (
            {
                "parameter": "Magnetic Declination Conversion (True <-> Magnetic)",
                "rule_or_formula": "East is Least (Mag = True - East°); West is Best (Mag = True + West°)",
                "field_magnitude": "Florida ~5° W; Portugal ~1° W; US West Coast ~12–15° E (10° error = 175 m/km drift)",
                "verification_check": "Verify declination diagram & publication year on map margin",
            },
            {
                "parameter": "100-Meter Calibrated Double-Pace Count",
                "rule_or_formula": "Count every left footfall over measured 100 m flat (typically 62–68 paces)",
                "field_magnitude": "Add +15–25% pace adjustment uphill, in soft sand/swamp, or with heavy pack",
                "verification_check": "Track every 100 m on ranger beads; cross-check against terrain handrails",
            },
            {
                "parameter": "Compass Magnetic Interference Stand-Off Distances",
                "rule_or_formula": "Keep compass away from ferromagnetic steel & live DC/AC conductors",
                "field_magnitude": "Car/truck >= 10 m; high-voltage tower >= 55 m; barbed wire >= 10 m; rifle/radio >= 1–2 m",
                "verification_check": "Take back-azimuth (+/-180°) from distant clear spot to verify needle stability",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In Portugal/EU use 1:25,000 IGeoE Military Topographic Series (ETRS89/WGS84 UTM Zone 29N) and in the United States use 1:24,000 USGS 7.5-minute quads (NAD83/WGS84 UTM Zones 10N–19N) — NEVER mix legacy Datum 73 / ED50 / NAD27 coordinates with WGS84 without applying datum shifts.",
            "Keep a waterproof printed copy of local 1:50,000 corridor maps with pre-plotted water sources, secondary bridges, and magnetic azimuths in your pack so navigation survives complete battery or EMP loss.",
        ),
    },
    "FM-NAV-02": {
        "primary_literature_doc_ids": (
            "USARMY-FM21-76-PDF-PUBLIC",
            "USARMY-FM3-25-26-LANDNAV",
            "FEMA-P2064-KIT-LOGISTICS",
        ),
        "literature_search_query": "evacuation march shelter travel movement pack water conservation bivouac",
        "reference_specs_table": (
            {
                "planning_metric": "Maximum Sustainable Loaded Foot-March Pack Weight",
                "recommended_limit": "<= 15–20% of lean body weight (e.g., 12–16 kg / 26–35 lb for 80 kg adult)",
                "failure_mode_if_exceeded": "Rapid knee/ankle tendinitis, severe foot blisters, and +40% water/calorie depletion",
                "mitigation": "Drop heavy non-essentials; prioritize water, filtration, wool socks, tarp & high-kcal food",
            },
            {
                "planning_metric": "Daily Overland Foot Travel Pace & Work-Rest Cadence",
                "recommended_limit": "50 min steady walk / 10 min shaded rest (3.5–4.5 km/h flat; 18–26 km/day loaded)",
                "failure_mode_if_exceeded": "Heatstroke in >32°C humidity, blisters, or darkness navigation errors",
                "mitigation": "Shift travel to 05:30–10:30 and 17:30–20:30 during summer heatwaves; rest mid-day",
            },
            {
                "planning_metric": "Safe Discreet Bivouac Siting Buffers",
                "recommended_limit": "100–200 m off roads/trails; >= 60 m from water; zero overhead dead limbs; above flood line",
                "failure_mode_if_exceeded": "Flash-flood drowning, falling pine widowmakers, or unwanted roadside encounters",
                "mitigation": "Cold-soak meals in sealed jar 100 m away from sleeping tarp; red-LED light discipline",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Applies across both North American long-distance rural evacuations (county roads, rail-trails, utility corridors) and Iberian/European mountainous routes (apply Naismith +1 hour per 600 m vertical climb in Serra da Estrela / Minho / Appalachian terrain).",
            "In both Mediterranean/Portuguese dry summers and Florida/US pine flatwoods, respect strict wildland fire bans and use zero-flame cold-soak meals whenever vegetation is dry or smoke visibility must stay zero.",
        ),
    },
    "FM-WATER-01": {
        "primary_literature_doc_ids": (
            "WHO-HWTS-SODIS-BIOSAND-2011",
            "WHO-WEDC-WASH-TN01-15",
            "EPA-816-F-15-003-WATER",
            "WHO-TN-WASH-2013",
        ),
        "literature_search_query": "filtration boiling chlorine disinfection turbidity hollow fiber pathogen water",
        "reference_specs_table": (
            {
                "treatment_barrier": "0.1 Micron Hollow-Fiber Filter (Sawyer / Katadyn)",
                "pathogens_removed": "Bacteria (99.9999%) + Protozoa/Giardia/Crypto (99.999%)",
                "critical_blind_spot": "DOES NOT remove Viruses or Chemicals; silently destroyed if frozen wet (<0°C)!",
                "field_verification": "Pre-filter turbid water through cloth; sleep with wet filter in jacket in frost; pair with ClO2/bleach/boil",
            },
            {
                "treatment_barrier": "Rolling Thermal Boil (Single-Wall Metal Pot)",
                "pathogens_removed": "100% of Bacteria, Viruses, Protozoa & Helminth eggs",
                "critical_blind_spot": "DOES NOT remove fuel, solvents, heavy metals, or blue-green cyanotoxins!",
                "field_verification": "Full rolling bubbles >= 1 full minute (>= 3 min above 2,000 m / 6,500 ft)",
            },
            {
                "treatment_barrier": "Labeled Plain Unscented NaOCl Bleach Chlorination",
                "pathogens_removed": "Bacteria + Viruses (weak against Cryptosporidium unless pre-filtered <=1 µm)",
                "critical_blind_spot": "Inactivated by mud/tannins; NEVER dose unknown-% or scented/splashless bleach!",
                "field_verification": "6% US bleach = ~0.33 mL (7 drops)/10 L clear (~14 drops settled); 4.2% PT = ~0.48 mL/10 L; wait >=30 min (60 min <10°C)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Verify exact household bleach NaOCl % on the bottle label before calculating drops: standard US plain unscented bleach is typically **6.0% or 7.5%**, whereas Portuguese/EU plain *lixívia tradicional* is typically **3.5%–5.0%** (and Brazilian *água sanitária* is **2.0%–2.5%**) — always run `water_treatment_safety_check` with exact label %.",
            "After regional floods or hurricanes in both Florida and Portugal/EU river valleys, assume surface ditches and shallow wells carry agricultural/sewage/fuel runoff: screen visually/olfactorily first and combine sediment pre-filtration + 0.1 µm filter + boiling or validated chlorination.",
        ),
    },
    "FM-AUST-03": {
        "primary_literature_doc_ids": (
            "WHO-ICRC-BEC-2018",
            "USARMY-FM21-76-PDF-PUBLIC",
            "ERC-FIRSTAID-2021",
        ),
        "literature_search_query": "snakebite venom viper envenomation immobilize swelling tourniquet first aid",
        "reference_specs_table": (
            {
                "snake_group": "North American Pit Vipers (Rattlesnake, Cottonmouth, Copperhead) & EU Vipers",
                "primary_toxicity": "Hemotoxic / Cytotoxic (progressive edema, necrosis, coagulopathy bleeding)",
                "mandatory_first_aid": "Calm & immobilize limb at/slightly below heart; remove rings/watches/boots immediately; mark swelling border + time",
                "strictly_prohibited": "NO tourniquet, NO cutting/sucking, NO ice, NO electric shock, NO aspirin/ibuprofen!",
            },
            {
                "snake_group": "Elapids (Eastern/Texas Coral Snake — Neurotoxic)",
                "primary_toxicity": "Post-synaptic neurotoxin (delayed ptosis, dysphagia, diaphragmatic respiratory arrest)",
                "mandatory_first_aid": "Immobilize casualty completely; monitor airway & breathing for >=24 hours; urgent hospital evacuation",
                "strictly_prohibited": "NEVER assume minimal early swelling/pain means harmless dry bite!",
            },
            {
                "snake_group": "Monitoring Cadence & Definitive Escalation",
                "primary_toxicity": "Compartment-like tension, shock, or delayed bleeding over 2–12 hours",
                "mandatory_first_aid": "Mark leading edema edge every 15–30 min; maintain hydration; contact Poison Control / EMS",
                "strictly_prohibited": "NEVER chase/handle snake (severed heads strike reflexively up to 60 min post-mortem)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "United States Poison Control (`1-800-222-1222` / `911`) stocks Crotalidae Polyvalent Fab/F(ab')2 antivenom (CroFab / Anavip) for rattlesnakes, cottonmouths, and copperheads; Portugal/EU (`112` / CIAV `800 250 250`) treats native *Vipera latastei* and *Vipera seoanei* bites with identical evidence-based immobilization and hospital Viperfav/antivenom escalation.",
            "Ignore outdated pre-1995 survival manuals that still depict blade-incision ('cut-and-suck') or tourniquets for pit-viper bites — modern Wilderness Medical Society, ERC, and WHO guidelines strictly ban both practices due to severe tendon/arterial injury and tissue necrosis.",
        ),
    },
    "FM-AUST-04": {
        "primary_literature_doc_ids": (
            "WHO-ICRC-BEC-2018",
            "WHO-AUSTERE-SURGICAL-WOUND-CARE",
            "ERC-FIRSTAID-2021",
        ),
        "literature_search_query": "hemorrhage bleeding tourniquet chest wound pneumothorax wound irrigation dressing",
        "reference_specs_table": (
            {
                "injury_pattern": "Life-Threatening Limb Arterial Bleed",
                "immediate_intervention": "Direct pressure -> commercial windlass tourniquet (>=3.8 cm wide) 5–7 cm proximal to wound",
                "verification_and_monitoring": "Bright arterial bleeding stops completely; write exact application time on casualty",
                "hard_layperson_boundary": "Do NOT periodically loosen field tourniquet; NEVER use narrow wire/paracord",
            },
            {
                "injury_pattern": "Open / Bubbling ('Sucking') Chest Wound",
                "immediate_intervention": "Seal on EXHALATION with vented chest seal OR clean heavy plastic taped on THREE (3) sides",
                "verification_and_monitoring": "Check back/axilla for exit wound; 'burp' corner on exhale if dyspnea/cyanosis worsens",
                "hard_layperson_boundary": "BLACK STOP: Non-clinicians MUST NEVER perform needle chest decompression or thoracostomy!",
            },
            {
                "injury_pattern": "Contaminated Laceration / Puncture / Animal Bite",
                "immediate_intervention": "High-volume lukewarm potable water or boiled cooled 0.9% saline (9 g salt/1 L); leave dirty wounds open",
                "verification_and_monitoring": "Mark skin redness border + timestamp; monitor fever, pus, or red streaks",
                "hard_layperson_boundary": "NEVER pour peroxide/bleach/alcohol inside deep wounds; NEVER glue/suture bites or dirty >6h wounds",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Follows synchronized WHO Basic Emergency Care (BEC 2018), ERC First Aid 2021, and American College of Surgeons Stop-the-Bleed priorities — universally valid in Portugal/EU (`112`), United States (`911`), and prolonged grid-down austerity.",
            "Trauma hypothermia ('lethal triad': hypothermia + acidosis + coagulopathy) kills casualties even in 20°C air: strip wet clothes, insulate underneath off damp ground/concrete, and wrap torso immediately after hemorrhage control.",
        ),
    },
    "FM-AUST-05": {
        "primary_literature_doc_ids": (
            "NOAA-NWS-HEAT-SAFETY",
            "FEMA-READY-HEAT-2020",
            "WHO-ICRC-BEC-2018",
            "USARMY-FM21-76-PDF-PUBLIC",
        ),
        "literature_search_query": "heatstroke heat exhaustion cooling hydration blister foot care electrolyte",
        "reference_specs_table": (
            {
                "condition": "Friction Hot-Spot / Intact vs Pressurized Blister",
                "trigger_threshold": "First localized warm rub inside boot (BEFORE fluid bubble lifts skin)",
                "austere_action": "Dry foot completely; apply smooth zinc-oxide leukotape/moleskin; keep blister roof INTACT",
                "hard_contraindication": "NEVER peel blister roof off; NEVER hike in cotton socks or sleep in wet boots (trench foot)",
            },
            {
                "condition": "Humid Heat Exhaustion (Alert, Sweating, Weak)",
                "trigger_threshold": "Heat Index >= 32°C (90°F) or >70% RH heavy marching",
                "austere_action": "Stop exertion -> deep shade -> loosen gear -> wet skin + vigorous fanning -> cool WHO ORS sips",
                "hard_contraindication": "NEVER drink 6+ L plain water without electrolytes (fatal dilutional hyponatremia)",
            },
            {
                "condition": "Heatstroke (Confusion, Slurred Speech, Collapse, >40°C)",
                "trigger_threshold": "ANY altered mental status in hot/humid environment = IMMEDIATE LIFE THREAT",
                "austere_action": "COOL FIRST: rapid cool-water immersion (head above water!) or continuous wet-sheet + intense fanning",
                "hard_contraindication": "NEVER give aspirin, ibuprofen, or acetaminophen for heatstroke (ineffective + organ injury!)",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Crucial for both humid Southeast US summers (Florida / Gulf Coast Heat Index 40–46°C where evaporative cooling slows near wet-bulb limits) and Iberian Alentejo / interior Portugal 42–45°C heatwaves: always schedule heavy foot movement for dawn/dusk and carry measured ORS electrolytes.",
            "Cross-check ambient temperature & relative humidity with AEGIS `environmental_exposure_calculator` before starting any loaded march.",
        ),
    },
    "FM-FIRE-01": {
        "primary_literature_doc_ids": (
            "USARMY-FM21-76-PDF-PUBLIC",
            "FEMA-P737-WILDFIRE-DEFENSIBLE-SPACE",
            "FEMA-P2064-SHELTER-THERMAL",
        ),
        "literature_search_query": "fire tinder wood kindling stove smoke ventilation carbon monoxide wildfire",
        "reference_specs_table": (
            {
                "technique": "Wet-Weather Fatwood & Split Heartwood Prep",
                "key_dimension": "Split dead standing timber >= 6 cm dia; shave fine dry curls + resinous pine fatwood",
                "operating_advantage": "Ignites from ferrocerium spark in pouring rain without liquid fuel accelerants",
                "safety_boundary": "Build on dry bark raft above bare mineral soil (clear >= 2 m ring)",
            },
            {
                "technique": "Low-Smoke Dakota Fire Hole (Firm Mineral Soil Only)",
                "key_dimension": "25–30 cm deep x 20 cm burn pit + 12 cm windward slant air-intake tunnel spaced 25 cm",
                "operating_advantage": "High-oxygen vortex burns pencil-thin dry twigs hot with minimal smoke/flame glow",
                "safety_boundary": "NEVER dig in dry peat/pine-duff root beds (causes undetectable underground wildfires)",
            },
            {
                "technique": "Combustion & Thermal Safety Clearance",
                "key_dimension": ">= 6 m from tents/structures; ZERO indoor unvented fires/stoves; cold-hand drown check",
                "operating_advantage": "Eliminates carbon monoxide asphyxiation, tent flash fires & wildfire escape",
                "safety_boundary": "NEVER burn wet river stones (explode!), Poison Ivy/Sumac, or Oleander wood",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "In Portugal (ICNF / DL 82/2021) and US National Forests / Florida Red-Flag seasons, open outdoor fires are strictly prohibited during high fire-danger alerts: during dry fire weather, default strictly to enclosed cold-soak food preparation or safe off-grid electric/Solar cooking.",
            "Both Iberian *Pinho Bravo* and North American Slash/Longleaf Pine produce abundant natural resinous fatwood (*lenha de nó resinoso*) in dead stump roots for reliable emergency ignition in winter rain.",
        ),
    },
    "FM-PROT-05": {
        "primary_literature_doc_ids": (
            "WHO-PFA-FIELD-GUIDE-2011",
            "WHO-COMM-EMERG-PREP-1999",
            "FEMA-P2064-ARE-YOU-READY",
        ),
        "literature_search_query": "community coordination safety communication preparedness shelter emergency",
        "reference_specs_table": (
            {
                "protocol_domain": "Low-Profile Movement & Verbal De-Escalation",
                "operational_standard": "Plain muted clothing; visible open hands; calm steady speech at >= 2–3 m standoff",
                "risk_reduced": "Prevents avoidable violent escalation, robbery targeting & unrecoverable field trauma",
                "non_negotiable_rule": "Yield disputed ground/replaceable items peacefully rather than fighting over property",
            },
            {
                "protocol_domain": "Neutral-Site Barter & Stockpile Privacy",
                "operational_standard": "Trade in visible daylight neutral site with buddy; bring ONLY the exact agreed trade item",
                "risk_reduced": "Protects household storage location & prevents counterfeit/contaminated food/fuel trades",
                "non_negotiable_rule": "Inspect factory seals on water/food/fuel; never disclose total household reserves",
            },
            {
                "protocol_domain": "Civilian Mutual-Aid & Watch Cadence",
                "operational_standard": "2 h rotating watch paired with mandatory 6–8 h protected sleep; consent-gated roster",
                "risk_reduced": "Eliminates sleep-deprived guard errors and multiplies labor for water/wood/elder care",
                "non_negotiable_rule": "ZERO booby-traps, ZERO electrified barriers, ZERO unauthenticated personal-data broadcasts",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Aligns with both US FEMA Community Emergency Response Team (CERT) civilian mutual-aid frameworks and Portugal's ANEPC *Aldeia Segura* neighborhood coordination guidelines — strictly peaceful, lawful, and consent-based.",
            "Use AEGIS Section 9 Community Recovery consent-gated check-in bundles and legal regional license-exempt channels (US FCC Part 95 FRS/MURS; PT/EU ANACOM PMR446) for scheduled welfare roll calls.",
        ),
    },
    "FM-PFA-01": {
        "primary_literature_doc_ids": (
            "WHO-PFA-FIELD-GUIDE-2011",
            "WHO-COMM-EMERG-PREP-1999",
            "WHO-PFA-2011",
        ),
        "literature_search_query": "psychological first aid look listen link stress children distress support",
        "reference_specs_table": (
            {
                "intervention_phase": "Acute Panic / Hyperventilation (0–5 min)",
                "verified_protocol": "4-4-4-4 Box Breathing (4 cycles) + 5-4-3-2-1 Sensory Grounding + 1 concrete small task",
                "clinical_goal": "Restores prefrontal executive judgment before hazardous travel or tool operation",
                "harm_avoidance": "Do NOT force trauma narration ('debriefing') or give alcohol/unprescribed sedatives",
            },
            {
                "intervention_phase": "WHO PFA Core Triad (5–60 min)",
                "verified_protocol": "LOOK (safety/basic needs) -> LISTEN (calm presence, no pressure) -> LINK (family, water, facts)",
                "clinical_goal": "Stabilizes shock, restores agency & prevents panic-driven abandonment of safety rules",
                "harm_avoidance": "Share ONLY verified factual information; never make false promises of rescue timelines",
            },
            {
                "intervention_phase": "Sleep Deprivation & High-Risk Task Gate",
                "verified_protocol": "Enforce >= 6–8 h sleep/24 h; mandatory rested double-check if awake >= 17–18 hours",
                "clinical_goal": "Prevents cognitive impairment equivalent to 0.05–0.10% BAC during generator/saw/dosing work",
                "harm_avoidance": "Never leave an actively suicidal/psychotic individual alone; secure hazards & reach 988/911/112",
            },
        ),
        "portugal_eu_adaptation_notes": (
            "Grounded directly in the World Health Organization *Psychological First Aid: Guide for Field Workers* (2011), valid globally across US (`988` Suicide & Crisis Lifeline / `911`), Portugal (`112` / `SNS 24` Psychological Counseling Line `808 24 24 24`), and completely disconnected off-grid survival.",
            "Pair `FM-PFA-01` with AEGIS deterministic calculator `work_rest_fatigue_planner` to verify safe operator shift rotations during multi-day infrastructure outages.",
        ),
    },
}
