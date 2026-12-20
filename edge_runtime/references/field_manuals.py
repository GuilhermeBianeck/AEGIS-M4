"""Comprehensive 36-Guide Austere Trades, DIY, Welding, Mechanics, House Protection & Subsistence Compendium.

Covers high-depth, step-by-step field procedures across 10 practical pillars:
  1. Construction, Masonry, Concrete, Hydraulic Lime Mortar, Roofing & Carpentry (D03, D19, D20)
  2. House Protection: Wildfire Hardening (PT DL 82/2021), Flood Dikes, Seismic & Passive CPTED Entry Defense (D03, D18, D01)
  3. Plumbing, Wells, Rainwater Diverters, Hand-Pumps & Sanitation DIY (D02, D13)
  4. Welding (SMAW, FCAW-S, MIG, TIG, Oxy-Fuel Brazing) & Non-Shop Metalworking (D11)
  5. Mechanics: 4-Stroke, Diesel Air-Bleeding, 2-Stroke Chainsaws, Brakes/Cooling & AC Motors (D12, D13)
  6. Subsistence Wildlife Sign/Tracking, Coastal/Freshwater Fishing, Field Dressing & Zoonosis Safety (D17, D04, D05, D06)
  7. Firewood Seasoning, Iberian Wood BTU, Rocket Stoves & Extreme Cold/Heat Micro-Shelters (D03, D04, D18)
  8. Heavy Textiles, Boot/Canvas Saddle-Stitching, Waterproofing & Tarp/Cordage Rigging (D19, D20, D17)
  9. Austere Fracture Splinting (PMS Checks), Temporary Lost-Filling Dental Care & Fomite Hygiene (D07, D08, D02)
 10. Homestead Forge Tool-Steel Tempering & Fuel-Safe Sealants/Adhesives (D11, D19)

Every guide enforces AEGIS Laws 1-10: verified source_doc_id, missing-tool Law-9 fallbacks,
explicit non-weaponization / civilian safety boundaries, and non-bypassable stop conditions.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from typing import TYPE_CHECKING, Any

from edge_runtime.references.field_manuals_supplements import FIELD_MANUAL_LITERATURE_SUPPLEMENTS
from schemas.evidence.models import (
    AtomicEvidenceRecord,
    AtomicRecordType,
    UncertaintyClass,
    VerificationStatus,
)

if TYPE_CHECKING:
    from edge_runtime.storage.db import AegisStorage


@dataclass(frozen=True)
class AustereFieldManual:
    manual_id: str
    pillar: str
    domain_id: str
    title_en: str
    title_pt: str
    safety_class: str  # GREEN | AMBER | RED
    time_horizon: str
    source_doc_id: str
    source_section: str
    required_tools_ideal: tuple[str, ...]
    austere_tool_fallbacks: tuple[str, ...]
    step_by_step_procedure: tuple[str, ...]
    verification_checks: tuple[str, ...]
    hard_stop_boundaries: tuple[str, ...]
    keywords: tuple[str, ...]
    reference_specs_table: tuple[dict[str, str], ...] = ()
    portugal_eu_adaptation_notes: tuple[str, ...] = ()
    primary_literature_doc_ids: tuple[str, ...] = ()
    literature_search_query: str = ""

    def __post_init__(self) -> None:
        for attr in (
            "required_tools_ideal",
            "austere_tool_fallbacks",
            "step_by_step_procedure",
            "verification_checks",
            "hard_stop_boundaries",
            "keywords",
            "portugal_eu_adaptation_notes",
            "primary_literature_doc_ids",
        ):
            val = getattr(self, attr)
            if isinstance(val, str):
                object.__setattr__(self, attr, (val,))


PILLAR_METADATA: dict[str, str] = {
    "construction_masonry_carpentry": "Construction, Masonry, Concrete, Lime Mortar, Roofing & Carpentry",
    "house_protection_hardening": "House Protection: Wildfire, Flood, Seismic & Passive Civilian Perimeter Hardening",
    "plumbing_wells_sanitation": "Plumbing, Burst-Pipe Repair, Wells, Hand Pumps & Off-Grid Sanitation",
    "welding_brazing_metalworking": "Welding (SMAW, FCAW-S, MIG, TIG, Brazing) & Non-Shop Metalworking",
    "mechanics_engines_motors": "Mechanics: Diesel, 4-Stroke, 2-Stroke Chainsaws, Drivetrain & AC Motors",
    "subsistence_wildlife_fishing": "Subsistence Wildlife Tracking, Fishing, Field Dressing & Zoonosis Prevention",
    "heating_firewood_stoves": "Off-Grid Heating, Firewood Seasoning, Rocket Stoves & Passive Thermal Control",
    "gear_textiles_cordage": "Footwear, Heavy Canvas, Waterproofing, Knots & Tarp Repair",
    "austere_splinting_dental_hygiene": "Austere Fracture Immobilization, Temporary Dental & Vector/Fomite Hygiene",
    "forge_tempering_adhesives": "Tool-Steel Heat Treating, Blacksmithing Basics & Sealant Compatibility",
    "aegis_platform_setup_lan_migration": "AEGIS-M4 Platform Setup, Multi-OS Deployment (macOS/Linux/Windows), Offline LAN & Computer Migration",
}


_RAW_FIELD_MANUAL_COMPENDIUM: tuple[AustereFieldManual, ...] = (
    # ==========================================================================
    # 1. CONSTRUCTION, MASONRY, CONCRETE, LIME MORTAR, ROOFING & CARPENTRY (5)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-CONST-01",
        pillar="construction_masonry_carpentry",
        domain_id="D03",
        title_en="Concrete, Masonry Mortar & Traditional Hydraulic Lime (NHL 3.5) Mixes & Curing",
        title_pt="Traços de Betão, Argamassa de Alvenaria e Cal Hidráulica (NHL 3.5) e Cura",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="FEMA-P2055-STRUCTURAL",
        source_section="Masonry & Non-Structural Envelope Repair Principles",
        required_tools_ideal=("10 L calibrated bucket", "Masonry trowel & mixing hoe", "Nitrile gloves + sealed chemical goggles (pH 12-13 alkali!)", "Clean sharp river sand & washed 10-20 mm gravel"),
        austere_tool_fallbacks=("Use any uniform tin/pot for volume ratio batching (never shovel-count, which varies 40%!); mix on clean tarp by rolling corners back and forth if no wheelbarrow exists."),
        step_by_step_procedure=(
            "MATCH BINDER TO WALL TYPE FIRST: Never apply stiff pure Portland-cement mortar onto traditional Portuguese rubble-stone, adobe, taipa, or soft-brick walls — impermeable cement traps moisture and spalls the stone face off. Use Natural Hydraulic Lime NHL 3.5 at 1 part NHL 3.5 : 3 parts sharp well-graded sand by volume.",
            "STANDARD BRICK/BLOCK LAYING MORTAR (Class M5): Batch 1 part Portland cement (CEM II 32.5) : 1 part hydrated lime : 6 parts clean masonry sand by volume for workable, crack-resistant joints.",
            "NON-SPANNING SLAB / EQUIPMENT PAD CONCRETE (~C20/25): Batch 1 part cement : 2 parts sharp sand : 3 parts washed 10-20 mm gravel by volume. Keep Water-to-Cement mass ratio w/c <= 0.50–0.55 (approx. 0.45–0.50 L total water per 1 L dry cement, subtracting sand dampness) — soupy wet concrete loses >50% compressive strength and cracks!",
            "WASH SEA/COASTAL SAND: Never use unwashed beach sand for reinforced concrete (chloride salts corrode steel rebar and expand/crack concrete). Maintain >=40-50 mm concrete cover over clean rust-brushed rebar.",
            "CONSOLIDATE & MOIST-CURE 7-14 DAYS: Rod/tamp concrete thoroughly to expel air pockets. Cover fresh concrete/lime with wet burlap, plastic sheet, or damp straw within 2 hours of set and keep continuously damp for >=7 days (lime mortar: mist gently and shade from scorching sun/frost for 14 days so carbonation completes without shrinkage).",
        ),
        verification_checks=("Slump check without cone: squeezed handful holds shape cleanly without free water dripping through fingers.", "After 7 days moist cure, surface resists fingernail scratching without chalky dusting."),
        hard_stop_boundaries=("Wet cement/lime is pH 12.5-13.5 caustic alkali — wash skin contact immediately with clean water (causes painless deep 3rd-degree chemical burns inside boots/gloves!).", "NEVER cast unengineered suspended overhead concrete slabs, balconies, or seismic columns without licensed structural engineering calculations."),
        keywords=("concrete", "betão", "mortar", "argamassa", "lime", "cal hidráulica", "masonry", "alvenaria", "cimento", "rebar"),
    ),
    AustereFieldManual(
        manual_id="FM-CONST-02",
        pillar="construction_masonry_carpentry",
        domain_id="D03",
        title_en="Storm-Damaged Roof Tarping, Wind-Batten Anchoring & Flashing Leak Repair",
        title_pt="Cobertura de Telhado Danificado com Lona, Ripas Anti-Vento e Reparação de Rufos",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="FEMA-P2064-SHELTER-THERMAL",
        source_section="Emergency Weatherproofing & Roof Envelope Protection",
        required_tools_ideal=("Heavy UV-stabilized tarp (>=170-200 g/m²)", "25x50 mm timber furring battens", "60-75 mm washer-head screws or ringed nails", "Fall-arrest harness & anchored roof rope"),
        austere_tool_fallbacks=("If tarp grommets tear or are absent, NEVER nail directly through single-layer tarp plastic — wrap tarp edge 3 turns around a timber lath/batten ('candy-cane roll') and screw through the wood batten into solid rafters/sheathing, OR tie pebble-hitch sheet bends over smooth round stones wrapped inside the tarp corners."),
        step_by_step_procedure=(
            "WAIT FOR WIND/LIGHTNING CESSATION & INSPECT RAFTERS FROM BELOW FIRST: Before climbing, inspect attic/ceiling from inside with a flashlight. If ridge beam sags, trusses are cracked, or wet plaster ceiling is bowing, DO NOT step onto roof or stand under bulging ceiling (poke a drainage hole from the side with a long pole into a bucket to prevent sudden plaster collapse).",
            "OVERLAP THE RIDGE (WATER FLOWS DOWNHILL): Always run the top edge of the emergency tarp >=60 cm UP AND OVER the roof ridge peak onto the windward/opposite slope so wind-driven rain cannot blow underneath the top seam. If below the peak, slide the top tarp edge UNDER intact upper ceramic/slate tiles.",
            "ROLL-AND-BATTEN PERIMETER ANCHORING: Wrap all four tarp edges tightly 2-3 turns around 25x50 mm wood battens and screw battens every 40 cm into solid rafters/decking so storm gusts cannot balloon and shred the tarp.",
            "CHIMNEY & WALL FLASHING LEAKS: Clean loose moss/dust dry, tuck lead/aluminum step-flashing >=25 mm into mortar reglet joint (never rely on surface caulk smeared over wet brick), wedge with lead wool/folded sheet clips, and seal with polyurethane or butyl roofing mastic (avoid cheap indoor acrylic caulk outdoors).",
        ),
        verification_checks=("Zero loose tarp belly able to flap in gusts; top edge sits over ridge or tucked under sound upper course of tiles."),
        hard_stop_boundaries=("NEVER climb onto wet ceramic/slate roofs during active gusts >35 km/h, lightning, ice, or without fall restraint — roof falls during storm repairs are a leading post-disaster fatality.", "Keep >=3 m away from overhead electrical service drops."),
        keywords=("roof", "telhado", "tarp", "lona", "leak", "infiltração", "flashing", "rufo", "tiles", "telhas", "batten"),
    ),
    AustereFieldManual(
        manual_id="FM-CONST-03",
        pillar="construction_masonry_carpentry",
        domain_id="D20",
        title_en="Timber Framing, Sistering Cracked Joists & Emergency Vertical Post Shoring Boundaries",
        title_pt="Carpintaria Estrutural, Reforço Lateral de Vigas e Limites de Escoramento Vertical",
        safety_class="RED",
        time_horizon="24-72 hours",
        source_doc_id="USARMY-FM5-125-RIGGING",
        source_section="Timber Framing, Lashing & Load Path Distribution",
        required_tools_ideal=("Structural softwood/hardwood posts (>=100x100 mm)", "50x200 mm header & sole plates", "Opposing hardwood folding wedges", "M12 structural bolts with wide washers / 90 mm structural nails", "Spirit level / plumb bob"),
        austere_tool_fallbacks=("Improvise a dead-accurate plumb line from 2 m of cord and any centered nut/stone; cut opposing 1:6 taper wedges with a handsaw to snug vertical shores without jacking shock."),
        step_by_step_procedure=(
            "DISTINGUISH MINOR JOIST CRACK vs. BUILDING COLLAPSE HAZARD: Do NOT attempt amateur interior shoring on multi-story concrete/unreinforced masonry buildings with sheared columns, out-of-plumb load walls, or active aftershocks — evacuate and mark RED [FEMA-P2055-STRUCTURAL].",
            "SISTERING A SAGGING/SPLIT FLOOR OR ROOF JOIST (Single-Span Timber): Support load gently from below onto a wide sole plate (never jack rapidly >3 mm/day on old structures). Cut a full-depth replacement timber matching the original joist depth extending >=90 cm past each side of the crack (ideally bearing onto end walls/beams). Clamp flush and fasten in a staggered W-pattern every 30 cm using structural screws/nails or M10/M12 through-bolts with 50 mm square washers (keep holes >=50 mm from top/bottom tension/compression edges!).",
            "VERTICAL DEAD-SHORE POST GEOMETRY (Temporary Shed/Porch Beam Support): Always use 4 components along a continuous plumb load path to solid ground: (1) Continuous bottom Sole Plate (>=50 mm thick, >=300 mm wide) on firm ground/bearing wall; (2) Opposing pair of 1:6 hardwood wedges tapped evenly from both sides simultaneously; (3) Plumb vertical post with slenderness ratio L/d <= 25 (e.g., 100x100 mm post max 2.5 m height) braced diagonally in both axes; (4) Top Header Beam distributing load + nailed cleats locking post top and bottom.",
        ),
        verification_checks=("Plumb bob confirms vertical post deviation <5 mm per 2 m height; opposing wedges driven equally and locked with side cleats."),
        hard_stop_boundaries=("NEVER place a point-load jack or vertical post directly onto hollow tile floors, unsupported mid-span floorboards, or saturated mud without a continuous load-spreading sole plate.", "NEVER notch the middle 1/3 bottom tension edge of any horizontal timber joist."),
        keywords=("framing", "joist", "viga", "sistering", "shoring", "escoramento", "carpentry", "carpintaria", "timber", "madeira"),
    ),
    AustereFieldManual(
        manual_id="FM-CONST-04",
        pillar="construction_masonry_carpentry",
        domain_id="D03",
        title_en="Foundation French-Drain Trenching, Ground Grading & Rising-Damp Control",
        title_pt="Drenagem Perimetral (Dreno Francês), Escoamento Superficial e Controlo de Humidade",
        safety_class="AMBER",
        time_horizon="1-12 months",
        source_doc_id="FEMA-READY-FLOOD-2020",
        source_section="Site Drainage & Foundation Water Management",
        required_tools_ideal=("Spade & pickaxe", "Non-woven geotextile filter fabric", "100 mm perforated drainage pipe (holes facing DOWN!)", "Washed 16-32 mm drainage gravel", "String line + line level"),
        austere_tool_fallbacks=("Check 1-2% downhill trench slope without a laser using a transparent garden hose filled with bubble-free water ('water level' — equal meniscus height over 20 m to 1 mm accuracy!) and build a traditional stone-culvert / coarse-gravel blind French drain wrapped in permeable synthetic sack cloth if perforated PVC is unavailable."),
        step_by_step_procedure=(
            "SURFACE GRADING FIRST (80% OF WATER CONTROL): Re-grade compacted soil around exterior walls to slope away at >=5% (15 cm drop over the first 3 m) and extend roof downspout outlets >=2-3 m downhill away from footings.",
            "NEVER EXCAVATE BELOW FOOTING BEARING PLANE: Dig perimeter interceptor trench >=40-60 cm away from shallow wall footings so you never undermine the 45° soil load-bearing cone beneath the wall! Maintain continuous 1% to 2% downhill fall (1-2 cm drop per meter) to a free daylight outlet.",
            "GEOTEXTILE + GRAVEL + HOLES-DOWN PIPE: Line clean trench with non-woven geotextile (prevents clay silt clogging gravel in 1 winter), lay 5 cm washed 16-32 mm gravel bed, set perforated rigid pipe with perforation holes at 4 o'clock and 8 o'clock FACING DOWN (hydrostatic water enters from bottom as water table rises into gravel!), surround with 15-20 cm washed gravel, fold geotextile over top like a burrito, and cap surface.",
        ),
        verification_checks=("Pour 20 L test bucket at high-end cleanout and verify prompt clear outflow at lower daylight exit with rodent mesh installed."),
        hard_stop_boundaries=("TRENCH COLLAPSE LETHALITY: NEVER enter an unshored vertical trench deeper than 1.2 m (4 ft) — 1 m³ of wet clay weighs ~1,900 kg and suffocates instantly.", "Locate buried electrical cables, gas, and water lines before digging."),
        keywords=("drainage", "drenagem", "french drain", "foundation", "fundação", "moisture", "humidade", "grading", "trench"),
    ),
    AustereFieldManual(
        manual_id="FM-CONST-05",
        pillar="construction_masonry_carpentry",
        domain_id="D11",
        title_en="Hand-Tool Woodworking Joinery & Chisel/Plane/Knife/Axe Blade Sharpening",
        title_pt="Ligações em Madeira com Ferramentas Manuais e Afiação de Formões, Facas e Machados",
        safety_class="GREEN",
        time_horizon="3-30 days",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
        source_section="Fieldcraft Tools, Edge Maintenance & Shelter Joinery",
        required_tools_ideal=("400 / 1000 / 3000 grit sharpening stone or wet/dry SiC sandpaper on flat float glass", "Light mineral oil or soapy water", "Leather strop", "Try square & marking knife"),
        austere_tool_fallbacks=("Wet-and-dry automotive silicon-carbide sandpaper glued/wetted flat onto thick window glass or flat granite tile ('Scary Sharp'), ceramic bottom ring of an unglazed porcelain mug for fine honing, and an old leather belt rubbed with green chromium compound or fine wood ash for stropping.",),
        step_by_step_procedure=(
            "DULL TOOLS CAUSE SEVERE SLIP LACERATIONS: Always clamp the workpiece in a vise, hold-down notch, or bench hook — NEVER hold small wood blocks in your palm toward a chisel edge! Keep BOTH hands behind the chisel bevel.",
            "FLATTEN THE BACK FIRST (Chisels & Plane Irons): Lay the flat back (non-beveled face) completely flat (0°) on coarse/medium grit until a continuous mirror band appears right across the cutting edge — a pitted back can never take a keen edge.",
            "HONING BEVEL ANGLES: Wood chisels & hand-plane irons = 25° primary bevel + 30° micro-bevel (~2 coin thicknesses lift at spine of a 50 mm blade projection); outdoor bushcraft/utility knives = 20° per side; felling/splitting axes = convex 25–30° total edge (file *away* from or with gloved guard along immobilized axe bit).",
            "RAISE & REMOVE THE WIRE BURR: Hone primary/micro bevel with consistent locked wrist angle until a uniform microscopic wire burr is felt all along the opposite side with thumb pad dragging *off* the edge; alternate light flat back/bevel strokes on fine stone + leather strop until burr detaches cleanly.",
            "STRONG LOW-TECH JOINERY: Use half-lap joints (cut each timber to exact 50% thickness with saw kerfs every 6 mm + pare flat with chisel) glued + pegged/screwed for rigid frames, racks, doors, and workbench legs.",
        ),
        verification_checks=("Edge slices thin paper or shaves end-grain softwood cleanly without crushing fibers or reflecting white light along apex."),
        hard_stop_boundaries=("Never overheat carbon-steel tool edges blue/purple (>250°C) on a dry high-speed bench grinder — destroys martensite temper permanently (dip in water every 2 seconds if power grinding)."),
        keywords=("sharpening", "afiar", "chisel", "formão", "axe", "machado", "knife", "faca", "woodworking", "half-lap", "joinery"),
    ),

    # ==========================================================================
    # 2. HOUSE PROTECTION: WILDFIRE, FLOOD, SEISMIC & PASSIVE CPTED HARDENING (4)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-PROT-01",
        pillar="house_protection_hardening",
        domain_id="D18",
        title_en="Wildfire House Hardening: Ember Defense, Zone 0 (0-1.5 m) & Portugal DL 82/2021 Fuel Strips",
        title_pt="Proteção da Casa contra Incêndios Rurais: Defesa contra Faúlhas, Zona 0 e Faixas DL 82/2021",
        safety_class="RED",
        time_horizon="3-30 days",
        source_doc_id="ANEPC-ALDEIA-SEGURA-PT",
        source_section="Aldeia Segura / Pessoas Seguras & DL 82/2021 Fuel Management",
        required_tools_ideal=("3 mm (1/8 in) woven galvanized/stainless wire mesh", "Metal gutter scoop & pruning saw", "Independent petrol/gravity water pump + metal/canvas hose (electric pumps fail in blackouts!)"),
        austere_tool_fallbacks=("Plug roof downspouts temporarily with wet rags wrapped in plastic only AFTER clearing all dry leaves (if metal gutters are safe), move all doormats/gas cylinders/firewood >=10 m away, and stage metal buckets + wet cotton mops inside every room for indoor spot-ember watch if trapped."),
        step_by_step_procedure=(
            "90% OF HOUSES IGNITE FROM WIND-BLOWN EMBERS (1–3 km ahead of flames), NOT DIRECT FLAME FRONT: Screen EVERY attic, soffit, crawlspace, and chimney vent with non-combustible <=3 mm (1/8 in) metal wire mesh (never plastic/fiberglass mosquito screen, which melts instantly!).",
            "ENFORCE ZONE 0 (0 to 1.5 m around walls): Zero combustible mulch, dry leaves, stacked firewood, wooden pallets, broom, or gas bottles touching exterior walls or under decks; replace with gravel, stone pavers, or bare mineral soil. Clear 100% of pine needles/eucalyptus leaves from roof valleys and gutters.",
            "ENFORCE PORTUGAL DL 82/2021 FUEL-MANAGEMENT STRIP (50 m around isolated rural dwellings; 100 m around settlements): Prune lower tree branches up to 4 m height (or 50% of tree height if <8 m tall), maintain >=4 m horizontal crown separation (>=10 m for pine/eucalyptus!), and cut dry surface brush/grass.",
            "PRE-EVACUATION HOUSE SEALING CHECKLIST (when smoke approaches): Evacuate early on ANEPC alert! Before departing: close all windows, shutters (interior curtains REMOVED from sunny glass as radiant heat ignites curtains through intact single-pane glass!), shut main gas cylinder/valve, leave exterior lights ON for firefighters, and unlock exterior perimeter gate.",
        ),
        verification_checks=("No gap >3 mm into attic/roof tile eaves; zero firewood or LPG cylinders within 10 m of structure; evacuation go-bags staged facing road."),
        hard_stop_boundaries=("NEVER stay behind to 'defend a house with a garden hose' against an active crown wildfire — radiant heat kills long before flames arrive, and municipal water pressure/electricity routinely drops to ZERO during wildfires."),
        keywords=("wildfire", "incêndio", "house protection", "proteger casa", "embers", "faúlhas", "defensible space", "aldeia segura", "gutter"),
    ),
    AustereFieldManual(
        manual_id="FM-PROT-02",
        pillar="house_protection_hardening",
        domain_id="D03",
        title_en="Flood House Protection: Sandbag Pyramid Dike Geometry, Sewage Backflow & Utility Isolation",
        title_pt="Proteção contra Cheias: Geometria de Dique com Sacos de Areia, Retorno de Esgotos e Corte Elétrico",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="FEMA-READY-FLOOD-2020",
        source_section="Flood Barrier Construction & Submerged Electrical Hazard Rules",
        required_tools_ideal=("Woven polypropylene/burlap sandbags (fill only 1/2 to 2/3 full!)", "Coarse sand", "Heavy 0.15-0.20 mm polyethylene plastic sheeting", "Rubber boots + gloves", "Check valves / inflatable drain plugs"),
        austere_tool_fallbacks=("Heavy double-bagged woven feed/fertilizer/pillow sacks filled 60% with sandy soil (never pure expanding clay or coarse round river cobbles) tamped flat by foot over heavy plastic tarps."),
        step_by_step_procedure=(
            "PYRAMID BASE-TO-HEIGHT RULE (W = 3 x H): Never stack sandbags in a single vertical column — hydrostatic water pressure pushes vertical stacks over! For any dike >30 cm high, build base width = 3x target water height (e.g., 0.6 m high barrier requires 1.8 m wide base = ~3 bags wide at bottom tapering to 1 bag at crest). Maximum safe unbuttressed sandbag height is 1.2 m.",
            "HALF-FULL + BRICK-BOND OVERLAP: Fill bags only 1/2 to 2/3 full (~15-18 kg) and DO NOT tie the necks — fold the unfilled neck flap UNDER the bag facing against water flow, lay bags lengthwise parallel to flow (crosswise layers alternated in tall dikes), stagger seams like brickwork, and stomp every bag flat to eliminate voids.",
            "PLASTIC WATERPROOF MEMBRANE: Lay continuous polyethylene sheeting on the wet/water side anchored under the bottom exterior row of bags and draped up over the crest (never wrap plastic completely around both sides, or bags slide off each other!).",
            "STOP SEWAGE BACKFLOW THROUGH TOILETS & FLOOR DRAINS: Flooded street sewers pressurize backward into ground-floor toilets and shower drains! Close backwater valve if installed, or wrap rubber ball/heavy rag in plastic bag wedged firmly into toilet trap/floor drain and brace from above with weighted board + sandbags.",
        ),
        verification_checks=("Base width >= 3x barrier height; bag necks tucked under and seams staggered; ground-floor breakers shut OFF from dry position BEFORE water enters."),
        hard_stop_boundaries=("LETHAL ELECTROCUTION STOP: NEVER step into a flooded basement or room containing submerged outlets, appliances, battery banks, or breaker panels — even if municipal grid is out, solar PV / inverters / batteries energize water!", "Do NOT pump out a flooded basement rapidly while outside ground is still saturated (external hydrostatic soil pressure collapses basement walls inward!)."),
        keywords=("flood", "cheia", "inundação", "sandbag", "sacos de areia", "backflow", "esgoto", "dike", "basement", "house protection"),
    ),
    AustereFieldManual(
        manual_id="FM-PROT-03",
        pillar="house_protection_hardening",
        domain_id="D03",
        title_en="Lawful Civilian Passive Entry & Perimeter Hardening (CPTED) with Mandatory Fire-Egress Safety",
        title_pt="Reforço Físico Passivo Civil de Portas, Janelas e Perímetro (CPTED) com Saída de Incêndio Garantida",
        safety_class="RED",
        time_horizon="3-30 days",
        source_doc_id="FEMA-P2064-ARE-YOU-READY",
        source_section="Civilian Shelter Security, Egress & Hazard Prevention",
        required_tools_ideal=("75-90 mm hardened wood screws (replace 12 mm factory strike screws!)", "Heavy steel strike plate / hinge-bolt pins", "EN 1303 anti-snap / anti-bump cylinder with interior thumb-turn", "200-300 micron security window laminate film", "Solar PIR motion floodlights"),
        austere_tool_fallbacks=("Cut a snug removable hardwood charley-bar dowel for sliding patio doors/windows, reinforce thin hollow doors with 18 mm structural plywood screwed across interior face, and plant thorny native perimeter shrubs (hawthorn, blackberry, pyracantha, gorse) beneath ground-floor windows."),
        step_by_step_procedure=(
            "FIX THE #1 DOOR FAILURE POINT (JAMB SPLITTING): 85% of forced doors fail because factory deadbolt strike plates use 12-18 mm screws anchored only into soft decorative door trim! Pre-drill and replace all strike-plate and hinge screws with 75-90 mm (3–3.5 in) structural screws reaching deep into the structural king stud / masonry anchor, and fit a long multi-screw heavy-gauge steel box strike.",
            "OUTWARD-SWINGING DOOR HINGE PINS & CYLINDER FLUSH FIT: If exterior hinges face outward, install hinge security dog-bolts so removing hinge pins still locks the door leaf into the frame. Ensure Euro-profile lock cylinders do NOT protrude >2 mm past exterior escutcheon plate (exposed cylinders snap in seconds with pliers).",
            "GLAZING & VISIBILITY (CPTED): Apply clear multi-ply safety/security film anchored under window glazing beads to delay glass shatter from storm debris or impact; trim hiding spots around entryways while keeping solar PIR motion lights high (>=2.7 m) out of arm's reach; store ladders and pry tools locked indoors.",
            "MANDATORY FIRE-EGRESS INTERLOCK: Every occupied sleeping house MUST retain single-motion tool-free interior egress (thumb-turn deadbolts or quick-release interior bar known to all occupants — NEVER padlock or double-key-lock doors where keys can be lost in thick smoke at 3 AM!).",
        ),
        verification_checks=("All household members (including children/elderly) can open primary and secondary fire exits blindfolded in <5 seconds from inside without hunting for a key."),
        hard_stop_boundaries=("STRICT CIVILIAN LEGAL & SAFETY PROHIBITION: NEVER construct booby-traps, spring-guns, electrified doors/fences, punji pits, or concealed lethal hazards — they are strictly illegal criminal offenses and routinely kill/maim family members, children, and firefighters/EMS responders.", "Never barricade all windows/doors permanently without rapid interior fire-escape release."),
        keywords=("house protection", "home security", "door", "porta", "fechadura", "lock", "window", "janela", "perimeter", "cpted", "hardening"),
    ),
    AustereFieldManual(
        manual_id="FM-PROT-04",
        pillar="house_protection_hardening",
        domain_id="D01",
        title_en="Seismic House Proofing: Anchoring Heavy Cabinets, Water Heaters & Gas/Utility Shutoff Rules",
        title_pt="Prevenção Sísmica Doméstica: Fixação de Armários, Termoacumuladores e Regras de Corte de Gás",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="ANEPC-PT-EMERG-2024",
        source_section="Seismic Preparedness & Non-Structural Hazard Mitigation",
        required_tools_ideal=("Steel L-brackets + M8 masonry sleeve anchors / wood lag screws", "2x galvanized steel seismic straps for domestic hot-water cylinder", "Braided flexible gas & water appliance connectors", "Dedicated crescent wrench zip-tied near gas meter"),
        austere_tool_fallbacks=("Move all heavy glass/tools/cast-iron cookware to floor-level cabinets immediately, move beds away from windows/mirrors/tall wardrobes, and fit simple cup-hooks + closed eye-latches or Wooden lip strips on pantry shelves so canned food & glass water jars survive tremors."),
        step_by_step_procedure=(
            "SECURE THE DOMESTIC WATER HEATER (EMERGENCY POTABLE RESERVE!): Toppling of a 100-200 L water heater breaks gas/water pipes AND destroys 100+ liters of clean emergency drinking water! Strap both the top 1/3 and bottom 1/3 of the tank tightly around its circumference to structural wall studs or masonry anchors using heavy perforated steel strapping, and verify flexible braided water/gas pigtails.",
            "ANCHOR TALL FURNITURE & LPG BOTTLES: Anchor bookcases, wardrobes, battery racks, and upright LPG gas cylinders at top into wall studs or solid masonry (never drywall plastic plugs alone!). Secure cabinet doors with positive mechanical latches.",
            "GAS SHUTOFF RULE AFTER AN EARTHQUAKE: Shut off the main gas valve (quarter-turn perpendicular to pipe) ONLY if you smell gas (rotten-egg mercaptan), hear hissing, see a spinning gas-meter dial with appliances off, or observe major building damage — once main natural gas is shut off, ONLY a qualified technician may turn it back on after pressure-testing lines!",
        ),
        verification_checks=("Water heater strapped top & bottom without slack; zero heavy objects hung above beds or cribs; wrench staged at exterior utility box."),
        hard_stop_boundaries=("If you smell gas after a quake, DO NOT flip electrical light switches ON or OFF, do not strike matches, and evacuate immediately before calling 112."),
        keywords=("earthquake", "sismo", "terramoto", "seismic", "anchoring", "water heater", "gas shutoff", "furniture", "house protection"),
    ),

    # ==========================================================================
    # 3. PLUMBING, WELLS, RAINWATER & OFF-GRID SANITATION DIY (4)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-PLUMB-01",
        pillar="plumbing_wells_sanitation",
        domain_id="D13",
        title_en="Emergency Burst-Pipe Clamping, PEX/Compression Splicing & PVC Solvent Welding",
        title_pt="Reparação de Fuga/Rutura de Canalização: Abraçadeira de Emergência, União de Compressão e Soldadura PVC",
        safety_class="AMBER",
        time_horizon="5-60 minutes",
        source_doc_id="WHO-WEDC-WASH-TN01-15",
        source_section="Emergency Pipework Repair & Distribution Integrity",
        required_tools_ideal=("Pipe cutter / fine hacksaw + deburring knife", "EPDM rubber sheet + 2 stainless worm-gear hose clamps", "Brass compression union or PEX crimp coupling", "PVC cleaner/primer + fresh PVC solvent cement", "PTFE thread seal tape"),
        austere_tool_fallbacks=("Emergency zero-fitting pinhole clamp: slice open a clean bicycle inner tube or thick rubber garden hose (>=25 mm longer than crack on both sides), wrap tightly over sanded pipe, and cinch firmly with 2-3 stainless hose clamps OR twisted galvanized fencing wire tightened Spanish-windlass style (for cold low-pressure water lines only!)."),
        step_by_step_procedure=(
            "SHUT OFF MAIN VALVE & DEPRESSURIZE FIRST: Close main stopcock (clockwise), verify zero nearby wet electrical outlets/cables, and open the lowest cold+hot taps to drain standing head pressure.",
            "BRASS COMPRESSION COUPLING (Works Wet on Copper, PEX with internal stiffener insert, & Multi-layer Pipe — Zero Torch Needed!): Cut out burst section square (90°), deburr inside & outside cleanly, slide nut then brass/nylon olive (ferrule) onto pipe (**CRITICAL: on plastic/PEX/multilayer pipe you MUST insert the internal metal support sleeve or the pipe collapses and blows out!**). Do NOT wrap PTFE tape on compression threads — sealing happens between olive and cone! Hand-tighten + 3/4 to 1.25 wrench turns.",
            "RIGID PVC SOLVENT WELDING (Must Be Dry!): Cut square, chamfer outer edge 15° (prevents scraping glue off inside socket!), clean/prime both pipe end and socket, apply uniform coat of non-expired PVC cement to pipe and thin coat inside socket, push all the way to bottom with a 1/4-turn twist, and HOLD FIRMLY 30 SECONDS so hydraulic taper doesn't push pipe back out. Wait >=2 hours (>=12-24 h in cold <10°C weather) before full pressure test.",
            "THREADED TAPERED FITTINGS (BSP/NPT): Wrap 4-6 turns of PTFE tape CLOCKWISE when looking directly at the male thread end so screwing the female fitting on tightens rather than unravels the tape.",
        ),
        verification_checks=("Re-pressurize slowly with air bled at highest tap; wipe joint bone-dry with tissue paper and inspect after 15 minutes and 2 hours for zero weeping."),
        hard_stop_boundaries=("NEVER use lead-containing electronics solder (`60/40 Sn/Pb`) on potable drinking-water copper pipes (severe lead poisoning — potable soldering requires lead-free `Sn-Cu/Ag` solder!).", "NEVER use unrated thin white drain PVC for pressurized mains water or compressed air (compressed air shatters PVC into lethal shrapnel!)."),
        keywords=("plumbing", "canalização", "pipe", "cano", "leak", "fuga", "pvc", "pex", "compression", "ptfe"),
    ),
    AustereFieldManual(
        manual_id="FM-PLUMB-02",
        pillar="plumbing_wells_sanitation",
        domain_id="D02",
        title_en="DIY Rainwater Harvesting: Safe Roof Screening & Floating-Ball First-Flush Diverter Build",
        title_pt="Construção de Sistema de Captação de Chuva e Desviador Automático First-Flush",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="WHO-HWTS-SODIS-BIOSAND-2011",
        source_section="Rainwater Collection Pre-Filtration & Storage Hygiene",
        required_tools_ideal=("75-110 mm food-safe PVC pipe, sanitary T-junction, end-cap & small 3 mm weep-drain valve", "Lightweight hollow plastic ball slightly larger than upper seat reducer", "1 mm stainless insect/leaf screen", "Opaque light-proof cistern"),
        austere_tool_fallbacks=("Manual swing-pipe diverter: route downspout through a loosely pivoted elbow into a waste barrel for the first 15-20 minutes of rain (`1-2 L per m²` of roof area) until runoff runs crystal clear, then pivot spout into clean covered cistern."),
        step_by_step_procedure=(
            "VERIFY SAFE ROOF SURFACE FIRST: Collect drinking rainwater ONLY from galvanized/painted non-lead steel, clean ceramic clay tile, or slate roofs. NEVER collect drinking water from old asbestos-cement (*fibrocimento*), tar/bitumen felt, lead flashing, or copper/CCA-treated shingle roofs.",
            "INSTALL LEAF-EATER 1 MM MESH AT GUTTER OUTLET: Mount an angled 45° self-shedding 1 mm stainless mesh screen beneath the gutter drop so leaves/twigs bounce off while water falls through.",
            "BUILD FLOATING-BALL FIRST-FLUSH CHAMBER (`1–2 L` capacity per `1 m²` of roof): Below the leaf screen, install a vertical T-junction leading straight down into a vertical capped 110 mm PVC standpipe sized to hold the dirty first-flush volume (1 m of 110 mm pipe holds ~8.5 L). Place a floating hollow plastic ball inside the chamber below a tapered reducer ring at the top of the T: dirty bird-droppings/dust wash straight down into the vertical chamber; as it fills, the ball floats up and seals against the reducer seat, diverting clean subsequent rain horizontally into the cistern!",
            "OPAQUE STORAGE & MOSQUITO PROOFING: Fit a tiny pinhole slow-drip valve + cleanout cap at bottom of the diverter pipe so it resets automatically between storms; keep cistern 100% opaque (blocks algae) with 1 mm mosquito mesh on every vent/overflow, and still boil/chlorinate/SODIS before drinking!",
        ),
        verification_checks=("Floating ball seats cleanly when standpipe fills; zero sunlight penetrates storage tank; overflow vented with intact 1 mm insect mesh."),
        hard_stop_boundaries=("Rainwater off roofs ALWAYS contains bird/rodent fecal pathogens (Salmonella, Campylobacter, Giardia) — first-flush reduces sediment/load, NOT need for boiling/chlorination/SODIS before drinking!"),
        keywords=("rainwater", "água da chuva", "first flush", "cistern", "cisterna", "gutter", "caleira", "plumbing"),
    ),
    AustereFieldManual(
        manual_id="FM-PLUMB-03",
        pillar="plumbing_wells_sanitation",
        domain_id="D13",
        title_en="Hand/Pitcher Pump Leather Cup-Seal Restoration, Priming & Well-Head Protection",
        title_pt="Restauro de Êmbolo de Couro de Bomba Manual, Ferragem e Proteção Sanitária do Poço",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="WHO-TN-WASH-2013",
        source_section="TN 01-03 Cleaning & Rehabilitating Dug Wells and Boreholes",
        required_tools_ideal=("Vegetable-tanned cowhide leather (3-4 mm thick) or spare nitrile pump cup", "Food-grade oil / beeswax / tallow", "Wrenches + safety rope clamped to drop-pipe!"),
        austere_tool_fallbacks=("Form a replacement cup-leather from 3.5 mm vegetable-tanned leather belt/boot-upper: soak in lukewarm clean water 30 minutes until pliable, press smoothly into a tin/pipe mold matching cylinder bore diameter clamped around a slightly smaller wooden plug, let dry 12 hours, trim center hole & rim, and condition lightly with edible olive oil/tallow (NEVER toxic chrome-tanned shoe leather or motor oil!)."),
        step_by_step_procedure=(
            "DIAGNOSE HAND-PUMP LOSS OF PRIME: (1) If handle moves with zero resistance and water poured in top runs straight down out of cylinder -> lower check/foot valve is stuck open with grit; (2) If cylinder holds prime water when still, but pumping lifts nothing -> piston cup-leather seal is dried/shrunk or worn.",
            "NEVER PRIME WITH CONTAMINATED DITCH WATER: Always keep 2 L of boiled/chlorinated potable water reserved beside a pitcher pump for priming — priming with dirty pond water contaminates the entire well column!",
            "SUCTION DEPTH PHYSICAL LIMIT (~7-8 m at sea level): Atmospheric pressure can NEVER suck water higher than ~7.5-8.5 m vertical lift (less at mountain altitude!). Wells deeper than 8 m require a submerged deep-well cylinder/submersible pump, rope-washer pump, or narrow check-valve pipe bailer.",
            "NARROW 50 MM PVC CHECK-VALVE DEEP-WELL BAILER (10-30 m Wells Blocked by Dead Submersible Pump): Cut 1.2 m of clean 50 mm food-safe PVC pipe, fit a bottom reducer seat + free-floating glass marble / rubber flap check-valve pinned internally above the seat so water pushes up on immersion and seals tight on lifting, tie high-strength braided nylon cord through dual drilled top holes, and slide smoothly past the dead submersible drop-pipe to draw 2.0 L per haul!",
            "CLAMP THE DROP-PIPE BEFORE UNBOLTING WELLHEAD: Before loosening any wellhead flange on a deep well, clamp a dedicated pipe-clamp + backup safety rope below the coupling — dropping 25 m of water-filled pipe and submersible pump down a borehole is catastrophic in an outage!",
        ),
        verification_checks=("Pump holds column level overnight without losing prime; concrete sanitary apron around well slopes outward with zero surface runoff cracks."),
        hard_stop_boundaries=("CONFINED-SPACE LETHALITY: NEVER climb down inside a dug well to fix a pump or clean silt without forced fresh-air blowers, gas testing, and rescue harness — CO2/methane/H2S accumulation at the bottom of wells kills rescuers in seconds."),
        keywords=("well", "poço", "hand pump", "bomba manual", "pitcher pump", "foot valve", "priming", "borehole", "furo"),
    ),
    AustereFieldManual(
        manual_id="FM-PLUMB-04",
        pillar="plumbing_wells_sanitation",
        domain_id="D02",
        title_en="Off-Grid Greywater Mulch-Basin Routing & Urine-Diverting Twin-Bucket Dry Sanitation",
        title_pt="Reutilização Segura de Águas Cinzentas em Bacia de Mulch e Sanita Seca com Separação de Urina",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="WHO-WEDC-WASH-TN01-15",
        source_section="Emergency Excreta Disposal & Greywater Drainage",
        required_tools_ideal=("Two 20 L heavy buckets with tight lids (1 urine-diverted/solid, 1 washwater)", "Dry sawdust, crushed dry leaves, peat, or cold wood ash", "Grease-settlement bucket trap filled with straw/woodchips for kitchen sink water"),
        austere_tool_fallbacks=("Line solids bucket with biodegradable paper/dry grass bed, cover EVERY fecal deposit immediately with 2 full cups of dry carbon cover (sawdust/dry soil/cold wood ash) to eliminate odor and fly contact."),
        step_by_step_procedure=(
            "SEPARATE BLACKWATER (FECES) FROM GREYWATER (SINK/SHOWER): Never dump fecal blackwater into open surface trenches! Keep urine separate from feces in dry toilets — mixing urine + feces anaerobically creates ammonia stench and liquid leachate, whereas dry covered solids smell like forest soil.",
            "GREYWATER GREASE TRAP + SUBSURFACE MULCH BASIN: Pass kitchen washwater through a removable straw/gravel strainer bucket (compost/burn greasy straw weekly so fats don't waterproof soil), then discharge subsurface under 15 cm of coarse woodchip mulch around fruit trees / ornamentals — NEVER spray greywater onto leafy salad greens or root crops eaten raw, and NEVER store untreated greywater >24 hours (turns septic and anaerobic!).",
            "GROUNDWATER PROTECTION GEOMETRY & HIGH-WATER-TABLE RULE: Locate any latrine pit or fecal burial trench >=30 meters HORIZONTALLY DOWNHILL from all wells/springs AND keep pit bottom >=1.5 meters ABOVE the seasonal high water table. In sandy coastal lowlands with a shallow water table (e.g., Florida / coastal plains where water sits <1 m below grade), DO NOT dig deep pit latrines — use shallow 15–20 cm organic-topsoil cat-holes (for solo movement >=60 m from trails/water) OR sealed double-bucket dry toilets with sawdust/ash and septic-tank backflow plugs (for household shelter).",
            "SLIT-TRENCH LATRINE DIMENSIONS (Multi-Day Group Camp on Dry Deep Soil Only): Dig 30 cm wide x 90 cm deep x 1.2 m long, pile excavated soil on the rear edge so every user covers deposits with 5 cm soil immediately, and close/mound permanently with >=30 cm compacted soil once filled within 30 cm of grade (mark with crossed sticks!).",
            "45 ML/WASH FOOT-LEVER PET-BOTTLE TIPPY-TAP HANDWASH STATION: Hang a 2 L or 5 L plastic bottle/jerrycan from an A-frame stick outside the toilet, pierce a 2 mm hot-nail hole near top handle/cap, tie cord from bottle neck down to a ground foot-lever stick, and hang soap (or dry wood-ash cup) on a side string — stepping on the stick tips out 45 mL of clean trickle (= 44 handwashes per 2 L bottle with ZERO dirty-hand faucet recontamination!).",
            "PUTRESCIBLE ANIMAL OFFAL & SPOILED FREEZER MEAT DEEP BURIAL (Rat & Stray-Dog Control): Never toss rotting meat into open trash bags or garden compost! Dig >=60-90 cm deep (>30 m downhill from wells), cover offal with wood ash/slaked lime, compact heavy soil in layers, and cap with heavy flat stones/wire mesh so rats (Rattus norvegicus) and stray dogs cannot excavate.",
        ),
        verification_checks=("Zero standing surface puddle or fly access at mulch basin or dry toilet; soap+water handwash tippy-tap stationed right outside toilet."),
        hard_stop_boundaries=("NEVER apply fresh human fecal matter ('night soil') to food gardens — Ascaris roundworm eggs and enteric pathogens survive months in soil!"),
        keywords=("greywater", "águas cinzentas", "latrine", "latrina", "composting toilet", "sanita seca", "septic", "fossa", "sanitation"),
    ),

    # ==========================================================================
    # 4. WELDING, BRAZING, SOLDERING & NON-SHOP METALWORKING (5)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-WELD-01",
        pillar="welding_brazing_metalworking",
        domain_id="D11",
        title_en="SMAW Stick Welding Field Guide: E6011 vs E6013 vs E7018 Polarity, Storage & Technique",
        title_pt="Soldadura por Elétrodo Revestido (SMAW): Escolha E6011 vs E6013 vs E7018, Polaridade e Técnica",
        safety_class="RED",
        time_horizon="3-30 days",
        source_doc_id="USARMY-TM9-237-WELDING",
        source_section="Shielded Metal Arc Welding (SMAW) Electrodes & Joint Preparation",
        required_tools_ideal=("CC inverter/transformer stick welder", "Auto-darkening or passive Shade 10-12 helmet", "Dry leather welding gauntlets + flame-resistant cotton/wool jacket (no synthetic fleece!)", "Chipping hammer + wire brush + safety glasses under helmet!"),
        austere_tool_fallbacks=("Rule-of-thumb baseline amperage for mild-steel SMAW when chart is torn (verify on scrap + box spec!): ~1 Amp per 0.001 inch (0.0254 mm) of core wire diameter -> 2.5 mm rod ≈ 70–95 A (E6013/E6011) or 80–105 A (E7018); 3.2 mm (1/8 in) rod ≈ 90–125 A (E6011/E6013) or 110–140 A (E7018)."),
        step_by_step_procedure=(
            "CHOOSE ELECTRODE BY FIELD CONDITION (Verify Exact Box Datasheet!): (a) E6011 (Cellulosic, DCEP or AC): deep digging arc cuts through light rust/mill scale/paint on farm machinery repairs with whip-and-pause motion; (b) E6013 (Rutile, AC/DCEP/DCEN): soft shallow arc ideal for thin sheet steel (`1.5–3 mm`) where E6011 burns holes — watch slag carefully so it doesn't outrun puddle!; (c) E7018 (Basic Low-Hydrogen, DCEP or high-OCV AC): highest ductility crack-resistant repair on clean thick steel, MUST stay bone-dry (damp E7018 injects hydrogen causing delayed cold underbead cracking 24 hours later!).",
            "ARC LENGTH, DRAG ANGLE & SLAG CONTROL: Strike like a match, immediately hold tight arc length equal to core wire diameter (`2.5–3 mm` — long arc causes spatter, porosity, and undercut!). Since there is slag ('If there is slag, you drag!'), tilt electrode 10–15° dragging toward travel direction, watching the molten liquid steel pool behind the arc rather than the bright arc flash.",
            "CHIP ALL SLAG BETWEEN MULTI-PASS BEADS: Wear clear safety glasses when chipping hot glassy slag! Brush every pass bright before laying the next pass to avoid trapped slag inclusions.",
        ),
        verification_checks=("Test bead on matching thickness scrap shows smooth tied-in toes without undercut trenches, pinholes, or trapped black slag pockets."),
        hard_stop_boundaries=("NEVER weld galvanized zinc-coated steel, cadmium-plated bolts, lead-painted steel, or stainless steel without forced exhaust / P3 fume respirator — zinc oxide causes acute metal-fume fever and hexavalent chromium (Cr-VI) from stainless is toxic/carcinogenic.", "NEVER weld load-bearing structural building columns, bridges, trailer hitches, or pressure vessels without certified WPS & NDT."),
        keywords=("welding", "soldadura", "smaw", "stick welding", "elétrodo", "e6011", "e6013", "e7018", "polarity", "slag"),
    ),
    AustereFieldManual(
        manual_id="FM-WELD-02",
        pillar="welding_brazing_metalworking",
        domain_id="D11",
        title_en="FCAW-S Gasless Flux-Core Wire Welding: Mandatory DCEN Straight Polarity & Stick-Out Control",
        title_pt="Soldadura Fio Fluxado Sem Gás (FCAW-S): Polaridade Direta DCEN Obrigatória e Controlo de Stick-Out",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="AWS-ISO-WELD-SAFETY",
        source_section="Self-Shielded Flux-Cored Arc Welding (FCAW-S) Parameters",
        required_tools_ideal=("Wire-feed welder with knurled V-groove flux-core drive rolls", "Verified FCAW-S spool (e.g., E71T-11 / E71T-GS)", "Wire cutters + Shade 10-11 helmet"),
        austere_tool_fallbacks=("Outdoor windy repair advantage: unlike MIG shielding gas which blows away in >8 km/h wind causing Swiss-cheese porosity, FCAW-S self-generates flux shielding outdoors without heavy gas cylinders!"),
        step_by_step_procedure=(
            "VERIFY POLARITY INSIDE WELDER DOOR FIRST (#1 BEGINNER FAILURE!): Standard solid-wire MIG with gas uses DCEP (gun `+`, clamp `-`), whereas almost ALL gasless self-shielded flux-core wires (`E71T-11`, `E71T-GS` — always verify spool manufacturer label!) require **DCEN (Electrode Negative: gun `-`, work clamp `+`)**! Running DCEN wire on DCEP produces violent buckshot spatter, zero puddle control, and weak porous welds.",
            "USE KNURLED DRIVE ROLLS WITH LIGHT TENSION: Tubular flux-core wire crushes if drive-roll tension is cranked down tight like solid MIG wire — set tension just tight enough not to slip when pinched gently against a wood block.",
            "MAINTAIN 12–19 MM STICK-OUT (CTWD) & 15° DRAG ANGLE: Flux-core wire needs a slightly longer 12–19 mm (1/2 to 3/4 in) contact-tip-to-work distance to preheat the internal flux core before entering the arc. Drag the gun (never push over molten slag!), clip the fused ball off wire tip before every restart, and note that `E71T-GS` is strictly single-pass thin-metal only (multi-pass cracks; use `E71T-11` for multi-pass up to manufacturer thickness limit).",
        ),
        verification_checks=("Steady 'bacon-frying' crackle rather than popping/stubbing; smooth slag peel revealing uniform ripple toes."),
        hard_stop_boundaries=("NEVER degrease metal with chlorinated brake cleaner (tetrachloroethylene / trichloroethylene) anywhere near welding UV light — arc UV instantly converts trace vapors into LETHAL PHOSGENE GAS (COCl2) capable of fatal pulmonary edema hours later! Use soap+water or acetone (fully evaporated & rags removed >=10 m away!)."),
        keywords=("fcaw", "flux core", "fio fluxado", "gasless", "dcen", "e71t-11", "e71t-gs", "mig", "welding", "soldadura"),
    ),
    AustereFieldManual(
        manual_id="FM-WELD-03",
        pillar="welding_brazing_metalworking",
        domain_id="D11",
        title_en="MIG/MAG, TIG Setup, Heat-Distortion Tack Sequencing & Fuel-Drum Explosion Prevention",
        title_pt="Configuração MIG/MAG e TIG, Controlo de Empeno Térmico e Prevenção de Explosão em Bidões",
        safety_class="RED",
        time_horizon="3-30 days",
        source_doc_id="USARMY-TM9-237-WELDING",
        source_section="GMAW / GTAW Procedures, Distortion Control & Container Fire/Explosion Safety",
        required_tools_ideal=("75% Argon / 25% CO2 (MIG mild steel) or 100% Pure Argon (TIG)", "ER70S-6 / ER70S-2 clean filler rod", "2% Lanthanated (blue) tungsten ground lengthwise"),
        austere_tool_fallbacks=("Control warpage without hydraulic fixtures by clamping scrap angle-iron strongbacks across joints, tacking alternating opposite corners (1-3-2-4), and welding short 40 mm backstep stitches allowed to cool to touch between passes."),
        step_by_step_procedure=(
            "CLEAN TO BRIGHT SHINY METAL FOR MIG & ESPECIALLY TIG: Grind off 100% of mill scale, rust, oil, and primer >=20 mm back on BOTH sides of joint (TIG tolerates zero contamination). For TIG on carbon/stainless steel, use DCEN (torch `-`, clamp `+`) and 100% Argon at 6-8 L/min (`12-18 CFH` — excessive gas flow causes Venturi turbulence sucking air into the weld!). Grind tungsten points LENGTHWISE (parallel to axis) so electron arc cone stays stable.",
            "PREVENT HEAT WARPAGE & CRACKING: Molten weld metal shrinks ~2% on cooling, pulling plates toward the weld side. Pre-set T-joints 2-3° slightly past 90° away from weld, place tacks every 50-75 mm starting from center outward or alternating ends, and use staggered intermittent/backstep welds on thin frames.",
            "DISCONNECT VEHICLE ELECTRONICS BEFORE WELDING ON VEHICLES/TRACTORS: Disconnect battery negative (and EV 12V + ECUs/BMS connectors!) AND clamp welder work-ground directly onto the exact part being welded within 15 cm of the arc — never let return weld current travel through wheel bearings, hydraulic cylinder rods (pits chrome!), or ECU harnesses!",
        ),
        verification_checks=("Shielding gas flow verified leak-free with soapy water; ground clamp attached on bare metal directly adjacent to joint."),
        hard_stop_boundaries=("LETHAL EXPLOSION HARD STOP: NEVER weld, braze, plasma-cut, or angle-grind ANY closed drum, fuel tank, oil barrel, or aerosol/refrigerant cylinder — even barrels empty for 10 years retain absorbed hydrocarbon film in seams that vaporizes on heating and detonates fatally! Use cold mechanical shears/nibblers or certified inert-gas/water-fill purging protocols only."),
        keywords=("mig", "tig", "gtaw", "gmaw", "distortion", "empeno", "argon", "tungsten", "fuel drum", "bidão"),
    ),
    AustereFieldManual(
        manual_id="FM-WELD-04",
        pillar="welding_brazing_metalworking",
        domain_id="D11",
        title_en="Oxy-Acetylene / Oxy-Propane Cutting, Silver/Bronze Brazing & 15 PSI Acetylene Safety",
        title_pt="Oxicorte, Brasagem Forte (Prata/Latão) e Limite Crítico de Explosão do Acetileno (1 bar / 15 PSI)",
        safety_class="RED",
        time_horizon="3-30 days",
        source_doc_id="USARMY-TM9-237-WELDING",
        source_section="Oxyfuel Gas Welding, Brazing & Cutting Safety Rules",
        required_tools_ideal=("Torch handle + regulator-end AND torch-handle flashback arrestors + check valves", "Shade 5 cutting/brazing goggles", "Flint striker (never butane lighter!)", "Flux-coated bronze rod or 45% silver brazing alloy + white borate flux"),
        austere_tool_fallbacks=("For thin copper/brass/steel non-structural joints when no electric welder or acetylene is available, MAP-Pro or propane plumber's torch + high-silver (45-56% Ag, cadmium-free!) brazing alloy wicks capillary joints at ~620-680°C with high strength."),
        step_by_step_procedure=(
            "MANDATORY PRE-LIGHTING CYLINDER RULES: Chain cylinders upright; keep acetylene upright >=12 hours if ever transported flat (prevents liquid acetone spitting into regulator!). Back regulator T-screws OUT (counter-clockwise loose) BEFORE cracking cylinder valves! Open acetylene cylinder valve ONLY 1/2 to 3/4 turn so it can be slammed shut instantly in a fire; open oxygen cylinder valve ALL THE WAY UP to back-seat its high-pressure stem seal.",
            "NEVER EXCEED 15 PSI (1.0 BAR / 103 kPa) ACETYLENE LINE PRESSURE: Free gaseous acetylene above 15 psig decomposes explosively even without oxygen! Typical working pressures: Acetylene 3–7 psi (0.2–0.5 bar); Oxygen 15–40 psi depending on tip number.",
            "CAPILLARY BRAZING SECRET (HEAT THE BASE METAL, NOT THE ROD): Clean joint mating surfaces with abrasive cloth (0.05–0.15 mm close clearance for capillary draw!), brush flux on both parts, heat base metal evenly with a neutral flame until flux turns clear like water (dull cherry red in shade), then touch brazing rod to the joint — molten alloy flows toward the hottest spot!",
            "SHUTDOWN SEQUENCE: Extinguish fuel/oxygen per torch manufacturer spec, close cylinder valves completely, open torch valves one at a time to bleed hoses to 0 psi, then back regulator T-screws out loose.",
        ),
        verification_checks=("Soapy water leak test on all cylinder/regulator/hose fittings shows zero bubbles; flashback arrestors verified in-date."),
        hard_stop_boundaries=("NEVER put a single drop of oil, grease, WD-40, or petroleum tape on ANY oxygen cylinder thread, gauge, or regulator — pressurized pure oxygen + oil ignites spontaneously in a violent metal-burning explosion!", "NEVER use cadmium-bearing silver braze indoors (lethal cadmium oxide fumes — use Cd-free BAg-7/BAg-24!)."),
        keywords=("oxy-acetylene", "oxicorte", "brazing", "brasagem", "acetylene", "acetileno", "oxygen", "flashback", "torch", "maçarico"),
    ),
    AustereFieldManual(
        manual_id="FM-WELD-05",
        pillar="welding_brazing_metalworking",
        domain_id="D11",
        title_en="Non-Shop Metalworking: Steel Spark Testing, Metric Tap-Drill Chart, Drilling & Broken-Bolt Removal",
        title_pt="Serralharia Sem Torno: Teste de Faísca de Aços, Furação/Abertura de Roscas Métricas e Extração de Parafusos Partidos",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="USARMY-TM9-237-WELDING",
        source_section="Metal Identification (Spark & File Tests) and Mechanical Preparation",
        required_tools_ideal=("HSS / Cobalt Twist Drills + center punch", "Metric Tap & Die set (M4-M16) + T-handle tap wrench", "Sulfurized cutting oil / lard oil", "Bastard & smooth mill files", "Safety glasses + face shield (NO GLOVES around spinning drill chucks!)"),
        austere_tool_fallbacks=("Exact ISO Metric Tap-Drill Formula without a chart: Tap_Drill_mm = Major_Diameter_mm - Thread_Pitch_mm! (M4x0.7 -> 3.3 mm; M5x0.8 -> 4.2 mm; M6x1.0 -> 5.0 mm; M8x1.25 -> 6.8 mm; M10x1.5 -> 8.5 mm; M12x1.75 -> 10.2 mm; M16x2.0 -> 14.0 mm). Use animal tallow, olive oil, or lard as effective tapping/drilling lubricant on steel!"),
        step_by_step_procedure=(
            "IDENTIFY SCRAP METAL BEFORE WELDING/FORGING (File + Spark Test): (1) Low-carbon mild steel (weldable structural): files easily, produces long bright white/yellow spark streams with very few single forks; (2) High-carbon tool/spring steel (leaf springs, files — cracks if welded cold without preheat!): resists file, throws dense short bushy white star-bursts right near wheel; (3) Gray Cast Iron (pump housings, manifolds): short dull brick-red sparks right at wheel dissolving into tiny yellow sprigs; (4) Austenitic Stainless (304/316): non-magnetic, scant dark-orange straight streaks without forks.",
            "DRILLING HARD METALS WITHOUT BURNING DRILL BITS (LOW RPM + FIRM FEED + OIL!): High RPM with light timid pressure rubs and work-hardens stainless/alloy steel instantly! Center-punch deep, step-drill pilot hole on >10 mm holes, add cutting oil, run slow RPM (`RPM ≈ 8000 / D_mm` for mild steel; `RPM ≈ 4000 / D_mm` for stainless), and maintain firm steady feed producing continuous curled chips.",
            "HAND TAPPING INTERNAL THREADS WITHOUT SNAPPING THE TAP: Drill exact `D - Pitch` hole, chamfer entrance, start Taper tap square (check 90° from two sides!), turn 1/2 turn clockwise to cut, then 1/4 turn COUNTER-CLOCKWISE every half turn to break the chip! Never force a binding tap.",
            "BROKEN RUSTED BOLT EXTRACTION LADDER: (1) Soak 50:50 acetone + ATF (automatic transmission fluid) penetrating mix & tap bolt head axially with hammer to fracture rust crystals; (2) Heat surrounding cast boss (not bolt if expanding!) to ~200°C & melt paraffin/beeswax into threads; (3) If snapped flush and you have a welder, place a flat washer over stub and weld a slightly larger nut onto the broken stud from the inside out — concentrated weld heat breaks rust bond cleanly while giving a full hex wrench head! (Avoid cheap brittle tapered spiral 'easy-outs' which snap glass-hard inside holes!)",
        ),
        verification_checks=("Tapped hole accepts clean bolt smoothly full depth by finger torque before wrench tightening."),
        hard_stop_boundaries=("NEVER wear fabric/leather gloves while operating a drill press or rotating lathe/chuck — caught glove fabric wraps and amputates fingers/wrists instantaneously! Clamp small metal pieces in a vise — never hold sheet metal by hand while drilling (helicopter spin laceration when bit breaks through!)."),
        keywords=("metalworking", "serralharia", "tap", "rosca", "drill", "broca", "broken bolt", "parafuso partido", "spark test", "steel"),
    ),

    # ==========================================================================
    # 5. MECHANICS: 4-STROKE, DIESEL, 2-STROKE, DRIVETRAIN & AC MOTORS (5)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-MECH-01",
        pillar="mechanics_engines_motors",
        domain_id="D12",
        title_en="4-Stroke Petrol Generator & Small Engine Troubleshooting: Spark, Compression & Carburetor Jets",
        title_pt="Diagnóstico de Motores a Gasolina a 4 Tempos e Geradores: Faísca, Compressão e Limpeza de Carburador",
        safety_class="AMBER",
        time_horizon="1-24 hours",
        source_doc_id="USARMY-TM9-2700-VEHICLES",
        source_section="Internal Combustion Engine Principles — Fuel, Ignition & Compression Triage",
        required_tools_ideal=("Spark plug wrench (16/21 mm)", "Feeler gauge (0.6-0.8 mm)", "0.3-0.5 mm brass/copper strand or guitar wire + carb cleaner", "Fresh stabilized petrol + SAE 10W-30/15W-40 engine oil"),
        austere_tool_fallbacks=("No compression gauge: pull recoil starter slowly — healthy compression gives a distinct springy bounce resistance every 2nd crankshaft revolution. No feeler gauge: a clean standard hacksaw blade thickness is ~0.65 mm (ideal emergency spark-plug gap gauge!)."),
        step_by_step_procedure=(
            "CHECK THE #1 SILENT GENERATOR NO-START INTERLOCK FIRST: Almost all modern Honda-clone/portable generators have a **Low-Oil Shutdown Float Switch** — if crankcase oil is even 100 mL low or generator sits tilted >10° on uneven ground, it kills ignition spark completely! Level the frame and fill oil to top thread of dipstick neck FIRST.",
            "THE 3-MINUTE TRIAGE TRIANGLE (SPARK -> COMPRESSION -> FUEL): (1) Pull spark plug, reconnect boot, press metal hex threads firmly against bare cylinder fins AWAY from open plug hole (vapor fire risk!), pull cord in shade -> look for crisp blue-white spark (weak orange = fouled plug, bad kill-switch ground wire, or Magneto air-gap >0.3 mm — set coil gap with a business card thickness ~0.25 mm!); (2) Wet vs Dry plug: bone-dry plug after 6 choked pulls = fuel starvation; dripping wet petrol plug = flooded (shut fuel tap, open throttle wide, pull 12 times with plug out, dry plug).",
            "CARBURETOR GUMMED MAIN & PILOT JET CLEANING (90% OF STORED GENERATOR FAULTS): Stale ethanol petrol leaves green/white varnish clogging the tiny 0.4 mm brass main jet inside the center float-bowl bolt! Shut fuel valve, catch bowl petrol (check for water droplets rolling like mercury beads at bottom!), unscrew the center 10/12 mm bowl bolt (which IS or holds the main brass jet) and plastic idle pilot jet beneath idle stop screw (count exact turns first!), clear transverse emulsion holes & central orifice gently with soft copper wire strand/compressed air (never enlarge brass orifice with steel drill!), verify float needle seals, and flush tank with fresh fuel.",
        ),
        verification_checks=("Engine starts on choke within 3 pulls, transitions smoothly to run off-choke without hunting/surging (surging = lean pilot circuit or air leak at carb gasket), and holds ~50 Hz / 230 V (or 60 Hz)."),
        hard_stop_boundaries=("NEVER operate any generator indoors, in a basement, porch, or garage even with doors open (lethal CO!).", "NEVER refuel a hot running engine — shut down and cool 10 minutes first (spilled petrol on 400°C muffler ignites explosively)."),
        keywords=("mechanics", "mecânica", "generator", "gerador", "4-stroke", "carburetor", "carburador", "spark plug", "vela", "no start"),
    ),
    AustereFieldManual(
        manual_id="FM-MECH-02",
        pillar="mechanics_engines_motors",
        domain_id="D12",
        title_en="Diesel Engine, Tractor & Backup Generator Survival: Air-Bleeding, Water Separators & Glow Plugs",
        title_pt="Mecânica Diesel (Tratores, Carrinhas e Geradores): Purga de Ar, Decantador de Água e Velas de Incandescência",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="USARMY-TM9-2700-VEHICLES",
        source_section="Compression-Ignition (Diesel) Fuel Injection, Bleeding & Cold-Start Systems",
        required_tools_ideal=("10-19 mm open-end flare-nut wrenches", "Spare spin-on micron diesel fuel filters", "Multimeter (0.5-1.5 Ohm glow-plug test)", "Nitrile gloves + cardboard leak shield"),
        austere_tool_fallbacks=("If battery is weak in freezing weather on an older mechanical diesel (with manual gearbox/decompression lever): warm oil pan safely with hot-water bottles/tarp windbreak (never open flame under fuel lines!), verify glow-plug busbar gets 12V for 12-15 seconds, or pre-warm intake manifold housing externally with hot water rags (NEVER spray ether/starting fluid into an engine with active glow plugs or intake grid heater — shatters pistons/rings!)."),
        step_by_step_procedure=(
            "UNDERSTAND DIESEL RULE #1 (AIR IN INJECTION LINES = ZERO START): High-pressure diesel injection pumps cannot compress air bubbles — if a diesel runs dry or you swap a fuel filter without bleeding air sequentially from tank to injectors, it will crank forever without firing and drain the battery!",
            "DRAIN WATER SEPARATOR & INSPECT FOR 'DIESEL BUG' SLUDGE: Water in diesel causes instant rust-seizure of precision pump plungers AND feeds black/brown microbial algae slime at the fuel-water interface that clogs filters in 10 minutes! Open bottom petcock of transparent sediment bowl until pure clear diesel flows (if black slime appears, drain tank sump, clean pickup screen, and stage multiple spare primary filters).",
            "SEQUENTIAL LOW-TO-HIGH PRESSURE AIR BLEEDING (Mechanical / Rotary / Inline Pumps): (1) Fill clean fuel tank >=1/3; (2) Crack 8/10 mm bleed screw on top of fuel filter housing and pump manual lift-pump lever/primer bulb until 100% bubble-free fuel flows, then tighten while still pressing primer; (3) Crack bleed screw on injection pump body, prime bubble-free, tighten; (4) On mechanical injector systems (NEVER on modern 2,000-bar Common-Rail!), loosen metal injector cap nuts 1/2 turn at 1-2 cylinders keeping hands/eyes clear with rags wrapped around nuts, crank 5-10 seconds until fuel spits without foam, tighten nuts, and start! (Pause starter 60s after every 15s crank so starter motor doesn't burn out!).",
            "SAFE NON-MOUTH FUEL SIPHONING & CONTAMINATION SCREEN (Lawful Salvage of Own/Authorized Vehicles): NEVER mouth-siphon gasoline or diesel — inhaling even 1–2 mL of hydrocarbon vapor/liquid causes fatal chemical aspiration pneumonitis! Use a commercial copper-check shaker siphon ('jiggle hose'), squeeze-bulb hand transfer pump, or two-hose air-pressure transfer (seal a clean rag around two hoses in the filler neck: long hose reaching tank bottom into a grounded lower jerrycan, short hose blown by lung/bike-pump pressure ONLY — never inhaling!). Modern vehicles have anti-siphon roll-over ball screens in the filler neck; access via fuel-pump relay/return line or tank drain plug ONLY after disconnecting 12V battery negative. Always draw a 100 mL sample into a clear glass jar first: wait 2 minutes and discard if phase-separated water layer, cloudiness, sour varnish smell, or rust settles at the bottom.",
            "COLD NO-START WITH WHITE UNBURNED DIESEL SMOKE: White acrid smoke while cranking means fuel IS injecting, but cylinder heat is too low -> test glow-plug fuse/relay (often 50-80 A strip fuse!) and each unplugged glow plug resistance to block (`0.6–1.5 Ω` healthy; `OL / infinite` = burned open).",
        ),
        verification_checks=("Sediment bowl completely free of water phase line; engine idles evenly on all cylinders without fuel drips."),
        hard_stop_boundaries=("HIGH-PRESSURE FLUID INJECTION AMPUTATION STOP: Modern Common-Rail diesel lines carry 1,600–2,500 bar (35,000 psi) — NEVER crack high-pressure common-rail injector lines while cranking/running, and NEVER feel around diesel lines with fingers! Microscopic diesel spray penetrates skin, requiring emergency surgical debridement/amputation.", "RUNAWAY DIESEL EMERGENCY: If a worn turbo oil seal feeds engine oil into intake causing uncontrolled screaming overspeed even with key OFF -> NEVER stand beside flywheel; immediately block air intake horn completely with a thick solid wooden board or CO2 extinguisher (never rags/hands, which get sucked in!)."),
        keywords=("diesel", "tractor", "trator", "bleeding", "purgar", "injector", "injetor", "glow plug", "water separator", "runaway diesel", "siphon", "siphoning", "fuel transfer", "gasoline salvage"),
    ),
    AustereFieldManual(
        manual_id="FM-MECH-03",
        pillar="mechanics_engines_motors",
        domain_id="D12",
        title_en="2-Stroke Chainsaw & Brushcutter Mechanics: Fuel-Oil Ratio, Diaphragm Carb, Chain Filing & Kickback Safety",
        title_pt="Mecânica de Motosserras e Roçadoras a 2 Tempos: Mistura Óleo/Gasolina, Membranas, Afiação de Corrente e Segurança",
        safety_class="RED",
        time_horizon="3-30 days",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
        source_section="Forestry Tool Operation & Two-Stroke Field Maintenance",
        required_tools_ideal=("JASO-FD / ISO-L-EGD 2-stroke synthetic oil + graduated ml syringe", "Round chainsaw file matched to pitch (4.0 mm for 3/8 LP, 4.8 mm for .325, 5.2-5.5 mm for full 3/8) + flat raker file (0.65 mm depth gauge)", "Kevlar chainsaw chaps, helmet/visor, ear protection & boots"),
        austere_tool_fallbacks=("Use a medical 20 mL syringe (or clean 5 mL medicine spoon) for exact oil dosing: 1:50 (2%) = 20 mL 2-stroke oil per 1.0 L petrol (100 mL per 5 L); 1:40 (2.5%) = 25 mL per 1.0 L (125 mL per 5 L). NEVER run pure straight petrol even for 60 seconds (seizes piston/cylinder permanently!)."),
        step_by_step_procedure=(
            "CHECK PISTON THROUGH MUFFLER PORT BEFORE BUYING/REPAIRING: Remove 2 muffler bolts and shine flashlight onto piston skirt while pulling cord slowly — smooth horizontal machine marks = healthy; deep vertical aluminum scoring grooves = straight-gassed or lean air-leak seizure!",
            "DIAPHRAGM CARBURETOR & IMPULSE LINE CHECK (Why 2-Strokes Die When Tilted or Won't Pump Fuel): 2-strokes use crankcase pressure pulses to pump fuel up from tank. Inspect: (1) weighted fuel pickup filter inside tank + cracked rubber fuel line; (2) tiny spark-arrestor mesh screen in muffler clogged solid with black carbon (clean gently with wire brush — clogged screen chokes exhaust completely!); (3) stiff crunchy metering/pump diaphragms inside Walbro/Zama carb (must be soft supple rubber/Mylar!).",
            "CHAIN FILING GEOMETRY & BAR OILING: Keep bar groove & tiny bar-oil feed hole scraped clean every tank, and flick running chain tip 15 cm from a clean stump to verify a fine line of bar oil sprays off tip (vegetable/canola oil works as emergency bar-chain lube if mineral bar oil runs out — NEVER as 2-stroke fuel mix oil!). File cutters from inside out at 25-30° top-plate angle keeping 1/5 (20%) of round file diameter ABOVE top plate, equal strokes per tooth, and lower depth-gauge rakers to 0.65 mm every 3rd sharpening.",
        ),
        verification_checks=("Saw idles reliably with chain completely stationary (clutch springs intact & idle L/LA set right) and accelerates cleanly without bogging."),
        hard_stop_boundaries=("CHAINSAW TRAUMA IN ISOLATION IS FATAL IN <3 MINUTES (FEMORAL/BRACHIAL ARTERY): NEVER touch the upper quadrant nose of the guide bar to any log/branch (violent rotational kickback into face/neck!), NEVER cut above shoulder height or from a ladder, NEVER operate when sleep-deprived, and engage chain brake before taking even 2 steps!"),
        keywords=("chainsaw", "motosserra", "2-stroke", "2 tempos", "brushcutter", "roçadora", "fuel mix", "mistura", "sharpen chain"),
    ),
    AustereFieldManual(
        manual_id="FM-MECH-04",
        pillar="mechanics_engines_motors",
        domain_id="D12",
        title_en="Vehicle Drivetrain Survival: Cooling Overheat, 12V Alternator/Parasitic Draw & One-Person Brake Bleeding",
        title_pt="Mecânica Automóvel de Sobrevivência: Sobreaquecimento, Alternador/Fuga 12V e Purga de Travões Individual",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="USARMY-TM9-2700-VEHICLES",
        source_section="Automotive Cooling, Electrical Charging & Hydraulic Brake Systems",
        required_tools_ideal=("Jack stands / solid timber crib blocks + wheel chocks (NEVER hydraulic jack alone!)", "Multimeter", "8/10/11 mm brake bleeder flare wrench + clear 5 mm vinyl hose + catch bottle + sealed fresh DOT 3 / DOT 4 fluid"),
        austere_tool_fallbacks=("One-person solo brake bleeder check-valve without assistant: submerge the outlet end of a snug clear vinyl hose 4 cm deep inside a clean jar pre-filled with 3 cm of clean DOT brake fluid hung HIGHER than the caliper bleeder nipple — pumped air bubbles escape upward through fluid, while releasing the pedal draws pure bubble-free fluid back rather than air!"),
        step_by_step_procedure=(
            "ENGINE OVERHEATING EMERGENCY WITHOUT CRACKING CYLINDER HEAD: If temp spikes red, IMMEDIATELY turn cabin heater to MAX HOT + fan FULL (cabin heater core acts as a second emergency radiator!), pull over safely, and NEVER open a pressurized hot radiator/expansion cap (superheated 115°C coolant flashes instantly to scalding steam!). Cool 30-45 minutes until upper radiator hose feels soft/unpressurized. If thermostat is stuck closed (upper hose boiling hot, radiator & lower hose cold!) in a true remote survival emergency, remove thermostat pellet temporarily to restore flow — and NEVER pour icy cold water into a dry red-hot block while stopped (cracks cast iron/warps aluminum head!).",
            "12V CHARGING & PARASITIC DRAIN TRIAGE: Healthy resting 12V lead-acid battery = `12.6–12.7 V` (100%), `12.2 V` (50%), `<11.9 V` (discharged); engine idling = `13.8–14.5 V` (if `<13.2 V`, check loose/glazed alternator belt, blown main fusible link, or worn alternator slip-ring brushes; if `>15.2 V`, failed voltage regulator boiling battery — stop before frying ECUs!). Parasitic drain >50 mA with car asleep: measure millivolt drop across fuse tops or pull fuses one by one.",
            "HYDRAULIC BRAKE BLEEDING ORDER: Use ONLY sealed fresh DOT fluid matching reservoir cap (`DOT 3` / `DOT 4` glycol — **NEVER mineral oil, ATF, or DOT 5 silicone, which swells all brake rubbers causing total brake loss!**). Keep master reservoir topped above MIN at all times, and bleed sequentially starting from the wheel FARTHEST from master cylinder (usually Right-Rear -> Left-Rear -> Right-Front -> Left-Front).",
        ),
        verification_checks=("Brake pedal feels firm and high with zero spongy sink under 60-second firm foot hold; zero wet fluid weeping at caliper bleeders or flexible hoses."),
        hard_stop_boundaries=("CRUSH LETHALITY: NEVER put your head, chest, or hands underneath a vehicle supported only by a hydraulic floor/bottle/scissor jack or hollow concrete cinder blocks (cinder blocks shatter explosively under point loads!) — always chock wheels and lower onto rated steel jack stands or solid cross-stacked timber cribbing + removed wheel slid under sill as backup!"),
        keywords=("brakes", "travões", "bleeding", "overheating", "sobreaquecimento", "radiator", "thermostat", "alternator", "alternador", "12v", "mechanics"),
    ),
    AustereFieldManual(
        manual_id="FM-MECH-05",
        pillar="mechanics_engines_motors",
        domain_id="D13",
        title_en="Single-Phase AC Pump, Compressor & Workshop Motor Repair: Start/Run Capacitors & Winding Checks",
        title_pt="Reparação de Motores Elétricos Monofásicos (Bombas e Compressores): Condensadores de Arranque/Marcha e Bobinagens",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="DOE-PUMPING-SOURCEBOOK-2ED",
        source_section="Electric Motor Diagnostics, Capacitors & Mechanical Seizure Checks",
        required_tools_ideal=("Multimeter with Capacitance (µF) & Resistance (Ω) ranges", "Insulated 20 kΩ / 5 W capacitor bleed resistor", "Exact µF & >=VAC rated motor run (CBB60/CBB65 polypropylene) or start capacitor"),
        austere_tool_fallbacks=("Symptom triage when motor hums loudly for 3 seconds then trips thermal overload without spinning: (1) With power UNPLUGGED & verified dead, spin shaft/fan by hand — if stiff/locked, mechanical pump impeller grit or seized bearing is the cause; (2) If shaft spins freely by hand, 85% of single-phase hum-no-start faults are a failed/bulged start or run capacitor or stuck centrifugal switch contacts!"),
        step_by_step_procedure=(
            "ISOLATE MAINS & SAFELY DISCHARGE MOTOR CAPACITOR FIRST: Unplug/lock-out AC breaker, remove capacitor hump cover, and bridge capacitor terminals across an insulated bleed resistor (motor capacitors hold 320–450 V peak charge!) and verify `<2 V` with meter before touching spade lugs.",
            "INSPECT & MEASURE CAPACITOR (µF WITHIN ±6–10%): Bulged dome top, vented oil/electrolyte crust, or capacitance reading >10% below nameplate rating (e.g., a 25 µF 450 VAC pump run capacitor reading 8 µF!) starves the auxiliary phase winding of torque. Replace ONLY with matching capacitance (`µF` within ±5%) and equal-or-higher AC voltage rating (e.g., 450 VAC replaces 370/400 VAC safely, NEVER lower!) and matching duty type (continuous duty `Run` oil/film capacitor vs intermittent `Start` electrolytic!).",
            "CHECK 3-WIRE WINDING RESISTANCE (`Common`, `Main/Run`, `Aux/Start`): Measure resistance across all 3 pairs: `R(Run-to-Start)` MUST equal `R(Common-to-Run) + R(Common-to-Start)` (`Common-to-Run` has lowest Ω, `Common-to-Start` medium Ω). Also check all 3 leads to bare metal motor frame: must read `OL` (>2 MΩ; low kΩ to earth = wet/shorted winding insulation that will trip RCD or electrocute!).",
        ),
        verification_checks=("Motor accelerates briskly to full RPM in <1 second without humming delay, and running current stays at or below nameplate FLA Amps."),
        hard_stop_boundaries=("NEVER spin-start a humming energized AC motor shaft with your hand or stick (violent entanglement/kickback!), and NEVER operate a submersible or surface water pump without a functioning 30 mA RCD/GFCI + protective PE earth bond!"),
        keywords=("motor", "capacitor", "condensador", "pump", "bomba", "compressor", "single phase", "monofásico", "winding", "hums"),
    ),

    # ==========================================================================
    # 6. SUBSISTENCE WILDLIFE, FISHING, FIELD DRESSING & ZOONOSIS SAFETY (4)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-SUBS-01",
        pillar="subsistence_wildlife_fishing",
        domain_id="D17",
        title_en="Wilderness Wildlife Sign, Tracking, Wind Discipline & Energy-Return Principles (FM 21-76 Ch. 8)",
        title_pt="Leitura de Rastos, Hábitos da Fauna, Disciplina de Vento e Balanço Energético na Procura de Alimento",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
        source_section="Chapter 8 — Food Procurement: Animal Sign, Habitat Corridors & Caloric Economy",
        required_tools_ideal=("Binoculars / monocular", "Topographic map & wind-indicator thread/dust", "Thick gloves & tick protection"),
        austere_tool_fallbacks=("Tie a 15 cm strand of light unravelled thread or dry grass down onto a stick to monitor shifting thermal valley/upslope air currents continuously (morning sun heats slopes -> air rises upslope; evening cooling -> air drains downhill into valleys!)."),
        step_by_step_procedure=(
            "CALORIC ECONOMY LAW (#1 WILDERNESS MISTAKE): Never burn 2,500 kcal chasing large elusive game across steep terrain to fail empty-handed! Small abundant protein sources (fish, freshwater crayfish, coastal intertidal mollusks outside red-tide warm blooms, insects/grubs where identified, and abundant small lagomorphs/rodents/birds in lawful life-threatening survival situations) yield far more reliable caloric return per hour spent [USARMY-FM21-76-SURVIVAL].",
            "READ THE 5 CORE ANIMAL SIGNS ALONG TRANSITION EDGES ('ECOTONES'): Wildlife concentrates where two habitats meet (forest edge meeting meadow/orchard, creek draw meeting brush cover) during crepuscular windows (30 min before dawn to 1.5 h after sunrise, and 1.5 h before dusk): (1) Worn funnel trails/runs pinched between rocks, fences, or thickets; (2) Fresh tracks (crisp sharp mud/sand rim edges without fallen dew/spiderwebs or dried crumbly edges); (3) Fresh droppings (dark, moist interior, odor present -> active route); (4) Browse/bark nibbling & rooting (e.g., overturned sod/acorns from wild boar — *javali* — give wide berth to sows with striped piglets!); (5) Bedding depressions & watering approaches.",
            "WIND, SILHOUETTE & MOVEMENT DISCIPLINE: Mammals rely on smell first, motion second, and outline third. Always approach or station crosswind/downwind of trails (accounting for morning upslope vs evening downslope thermal breezes), break head-and-shoulder skyline silhouettes against dark tree trunks/shade rather than ridge crests, and step heel-to-outer-edge slowly pausing 30-60 seconds to listen.",
        ),
        verification_checks=("Observer position verified strictly downwind of travel corridor with zero skyline silhouette and confirmed escape route from aggressive large animals (wild boar / feral dogs)."),
        hard_stop_boundaries=("LAWFUL & SAFETY BOUNDARIES: Outside genuine life-threatening wilderness isolation, strictly obey national hunting/fishing licensing, seasons, and protected-species laws (ICNF in Portugal). NEVER corner wounded wild boar (*Sus scrofa*) or approach unnaturally tame/unafraid wild mammals (foxes, bats, badgers) active erratically in daylight — classic rabies vector!"),
        keywords=("hunting", "caça", "tracking", "rastos", "wildlife", "sign", "wind", "javali", "rabbit", "coelho", "foraging", "subsistence"),
    ),
    AustereFieldManual(
        manual_id="FM-SUBS-02",
        pillar="subsistence_wildlife_fishing",
        domain_id="D17",
        title_en="Freshwater & Coastal Subsistence Fishing: Rigging, Tidal Weirs & Marine Toxin Rejection",
        title_pt="Pesca de Subsistência Fluvial e Costeira: Montagens, Pesqueiras de Maré e Rejeição de Toxinas Marinhas",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
        source_section="Chapter 8 — Fishing Devices, Bait Selection & Fish/Shellfish Edibility Hazards",
        required_tools_ideal=("Monofilament/braided line (6-15 lb / 3-7 kg), small hooks (#6-#12 catch both small & medium fish!), split-shot sinkers", "Sharp fillet knife"),
        austere_tool_fallbacks=("Unravel inner nylon core strands from 550 paracord (~15 kg test each!), fashion small gorge hooks from fire-hardened hardwood thorns/bone splinters or safety pins/wire, dig worms/grubs under rotting logs or match local insects already floating on the water surface, and build V-shaped low-tide stone tidal traps on safe gently sloping rocky shores where permitted in survival emergencies."),
        step_by_step_procedure=(
            "READ HIGH-PROBABILITY WATER HOLDING LIES: Fish conserve energy out of heavy current while watching food drift past — target eddy seams behind boulders/fallen trees, undercut shaded riverbanks, deep outside-bend pools during midday heat, and incoming tide channels along estuaries.",
            "USE SMALL HOOKS & PASSIVE SET-LINES (Where Lawful in Survival): Large hooks miss 90% of panfish/trout/mullet, whereas small #8-#10 hooks catch everything. Keep handlines slack-sensitive with minimal weight so fish do not feel heavy resistance before taking bait.",
            "IMMEDIATE BLEED, GUT & COOLING IN WARM WEATHER: Fish spoil 4x faster than red meat! As soon as landed, dispatch humanely, cut gills to bleed, slit belly vent-to-gills removing all viscera & dark kidney bloodline along spine (rinse in clean water, wipe dry — wet warm fish breeds bacteria rapidly), and cook immediately or smoke/salt-dry in thin strips over non-resinous hardwood.",
            "FRESHNESS INSPECTION: Fresh safe fish has bright clear convex eyes (not sunken gray), bright red gills (not slimy brown/gray), firm elastic flesh that springs back when pressed with a finger, and clean sea/river scent (no ammonia/peppery histamine bite!).",
        ),
        verification_checks=("Fish gutted immediately upon capture, gills bright red prior to cleaning, cooked to >=63-70°C opaque flaking core."),
        hard_stop_boundaries=("HEAT-STABLE MARINE TOXINS (BOILING DOES NOT DESTROY THEM!): (1) NEVER harvest mussels, clams, or bivalve shellfish during warm/discolored water or algal blooms ('Red Tide' / Paralytic & Amnesic Shellfish Poisoning — causes fatal respiratory paralysis unharmed by boiling!); (2) NEVER eat fish left warm in sun (Scombroid histamine poisoning in mackerel/tuna/sardines survives cooking!); (3) Avoid reef predator viscera/roe and pufferfish/scaleless toxic species."),
        keywords=("fishing", "pesca", "fish", "peixe", "shellfish", "marisco", "red tide", "tidal trap", "hooks", "subsistence"),
    ),
    AustereFieldManual(
        manual_id="FM-SUBS-03",
        pillar="subsistence_wildlife_fishing",
        domain_id="D05",
        title_en="Hygienic Game & Poultry Field Dressing, Tularemia Liver Check & Mandatory >=74°C Trichinella Rule",
        title_pt="Esfola e Evisceração Higiénica de Caça/Aves, Despiste de Tularemia e Regra Térmica >=74 °C contra Triquinose",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="USDA-AIB539-GUIDE5-2015",
        source_section="Handling, Cooling & Thermal Processing of Wild Game, Pork & Poultry",
        required_tools_ideal=("Heavy nitrile/rubber gloves (mandatory against tularemia/brucellosis!)", "Sharp short drop-point knife", "Breathable clean cotton game/muslin bags (blocks blowflies while cooling!)", "Probe meat thermometer"),
        austere_tool_fallbacks=("Without a thermometer on wild game/pork/poultry: slice meat <=2.5 cm thick and simmer/braise at a full rolling boil (100°C) for >=25-30 minutes until zero pink juices or fibers remain right to bone joints — NEVER serve wild game rare/medium or rely on open-fire surface charring that leaves the core <74°C!"),
        step_by_step_procedure=(
            "DON IMPERMEABLE GLOVES & INSPECT ANIMAL BEHAVIOR FIRST: Never harvest or butcher any animal found already dead, lethargic, stumbling, emaciated, or covered in abscesses. Wear gloves (even tiny Hangnail cuts absorb *Francisella tularensis* from wild rabbits/hares and *Brucella* from wild boar!).",
            "RAPID EVISCERATION WITHOUT PUNCTURING GUT/BLADDER (Within <30 min of harvest): Pinch abdominal skin up away from organs just above pelvis to make starter slit, then guide two fingers in a V *underneath* the abdominal wall pushing intestines down away from the upside-down knife blade ('unzipping' sternum to pelvis) so stomach/intestines/urinary bladder are NEVER punctured (fecal/bile spill taints meat with *E. coli* / *Salmonella*). Cut around diaphragm, sever windpipe/esophagus high, and roll viscera out cleanly.",
            "MANDATORY ORGAN INSPECTION (LIVER & LUNGS): Inspect the liver before keeping any rabbit, rodent, or wild game — **if the liver shows pinpoint white/yellow necrotic spots or mottling, or spleen is grossly enlarged, DO NOT TOUCH FURTHER: bury/burn carcass with gloves on and disinfect tools (`Tularemia` / rabbit fever or tuberculosis!)**.",
            "BEAT THE 'BONE-SOUR' CLOCK (COOL <4°C OR STRIP-CURE IMMEDIATELY): Prop body cavity open with a peeled clean stick in deep breezy shade wrapped in breathable fly-proof cotton mesh (NEVER seal warm meat inside airtight plastic garbage bags — traps body heat causing rapid clostridial spoilage!). Hide holds heat like a winter coat: skin promptly if ambient >10-12°C, and if ambient >18°C without refrigeration, quarter and slice immediately into 6 mm strips for 5% brine soak + hot-air/smoke jerky drying (`>=71-74°C`!).",
        ),
        verification_checks=("Zero punctured gut/gallbladder contamination; liver smooth uniform dark mahogany-red free of white spots; internal cooked core verified >=74°C (165°F)."),
        hard_stop_boundaries=("TRICHINOSIS & TOXOPLASMOSIS HARD RULE: Wild boar (*javali*), bear, omnivores, and feral pigs frequently carry *Trichinella spiralis* muscle cysts — home freezing, dry-salting, curing chorizo, or cold-smoking DOES NOT reliably kill wild *Trichinella* strains! Cook ALL wild game and poultry to >=74°C (165°F) throughout, and NEVER feed raw wild-game offal to farm dogs (spreads *Echinococcus* hydatid cysts to humans!)."),
        keywords=("field dressing", "butchering", "esfolar", "evisceração", "game", "caça", "tularemia", "trichinella", "triquinose", "javali", "rabbit"),
    ),
    AustereFieldManual(
        manual_id="FM-SUBS-04",
        pillar="subsistence_wildlife_fishing",
        domain_id="D06",
        title_en="Homestead Small-Livestock Protein Resilience: Laying Hens & Rabbits (Predator Coops, Feed & Water)",
        title_pt="Produção Proteica Familiar Resiliente: Galinhas Poedeiras e Coelhos (Capoeiras Anti-Predador, Água e Forragem)",
        safety_class="GREEN",
        time_horizon="1-12 months",
        source_doc_id="FAO-SOIL-SEED-PT",
        source_section="Integrated Smallholder Crop-Livestock Nutrient Cycling",
        required_tools_ideal=("12 mm (1/2 in) galvanized welded hardware-cloth wire mesh (NOT thin hexagonal chicken wire!)", "Gravity nipple/bell waterer kept in shade", "Rodent-proof metal feed bin with tight lid"),
        austere_tool_fallbacks=("Supplement commercial grain shortage sustainably using diverse farm forage: rotated pasture/orchard insect & weed scratch, cooked (NEVER green/raw!) cull potatoes, winter squash/pumpkin, duckweed/azolla, Black Soldier Fly larvae / earthworm compost bins, and crushed baked eggshells for laying-hen calcium."),
        step_by_step_procedure=(
            "PREDATOR-PROOF COOP CONSTRUCTION (#1 LOSS OF HOMESTEAD FLOCKS): Thin hexagonal 'chicken wire' only keeps chickens IN — foxes, feral dogs, weasels (*doninhas*), and rats chew or rip straight through it! Use 12x12 mm (1/2 inch) welded galvanized hardware cloth on all windows/vents, bury a 30-40 cm horizontal outward L-apron skirt on the ground around the perimeter to stop digging predators, and use two-step spring carabiners/latches.",
            "WATER & HEAT-STRESS SURVIVAL (Mediterranean 40°C Summers!): A laying hen needs ~250-500 mL clean water/day (doubles in >32°C heat!); rabbits suffer fatal heatstroke above 30-32°C! Always orient hutches/coops in deep tree/roof shade with cross-breeze (draft-free in winter, full shade + frozen water bottles in summer heatwaves).",
            "CLOSED-LOOP MANURE AGING FOR GARDEN FERTILIZER: Poultry manure is high-nitrogen 'hot' fertilizer and carries *Salmonella* — NEVER apply fresh droppings directly onto growing vegetables! Hot-compost with 3:1 dry straw/leaves for >=90-120 days before amending vegetable beds (aged rabbit manure pellets are cooler and lower odor).",
        ),
        verification_checks=("Zero gap >12 mm in night lockup shelter; feed stored in metal rodent-proof drums (eliminating leptospirosis rat attraction)."),
        hard_stop_boundaries=("AVIAN INFLUENZA / MASS DIE-OFF BIOSECURITY: If sudden unexplained multiple bird deaths, twisted necks, or purple swollen combs occur, DO NOT butcher or eat sick birds — isolate with gloves + FFP2 mask and report to veterinary authorities when reachable."),
        keywords=("chickens", "galinhas", "rabbits", "coelhos", "livestock", "coop", "capoeira", "predator", "forage", "eggs"),
    ),

    # ==========================================================================
    # 7. OFF-GRID HEATING, FIREWOOD, ROCKET STOVES & PASSIVE THERMAL (3)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-HEAT-01",
        pillar="heating_firewood_stoves",
        domain_id="D03",
        title_en="Firewood Seasoning (<20% Moisture), Iberian Wood BTU Ranking & Creosote Chimney Fire Prevention",
        title_pt="Secagem de Lenha (<20% Humidade), Poder Calorífico das Madeiras Portuguesas e Limpeza de Creosoto na Chaminé",
        safety_class="RED",
        time_horizon="1-12 months",
        source_doc_id="FEMA-P2064-SHELTER-THERMAL",
        source_section="Safe Solid-Fuel Heating, Flue Maintenance & Carbon Monoxide Prevention",
        required_tools_ideal=("Splitting maul + wedges", "Pin moisture meter (<20% target)", "Polypropylene/wire chimney flue brush sized to liner diameter", "Battery CO alarm + smoke alarm"),
        austere_tool_fallbacks=("Zero-meter seasoned wood check: knock two split logs together — dry <20% wood rings with a crisp high-pitched 'clack' like a baseball bat, feels light, shows radial end-grain drying cracks, and bark peels easily; wet green >35% wood makes a dull heavy 'thud', hisses/bubbles sap at ends in fire, and coats chimneys with explosive tar creosote in weeks!"),
        step_by_step_procedure=(
            "SPLIT, ELEVATE & TOP-COVER ONLY: Logs dry 5x faster once split (bark is nature's waterproof vapour barrier!). Stack off the wet ground on rails/pallets in sunny wind-swept rows, covering ONLY the top 20 cm against rain while leaving sides wide open to wind (wrapping a woodpile to the ground in a tarp traps moisture and rots wood!). Seasoning times split: Pine/Poplar 6-9 months; Eucalyptus/Olive/Ash 12-18 months; dense Holm Oak (*Azinho*) / Cork Oak (*Sobro*) / Oak (*Carvalho*) 18-24 months.",
            "PORTUGAL / IBERIAN FIREWOOD SELECTION: High-density slow overnight coaling woods = *Azinho* (Holm Oak), *Oliveira* (Olive), *Carvalho* (Oak); medium-high fast heat = *Eucalipto* (season >=12-18 mo; burns hot, sweep flue more often); kindling/fast startup only = *Pinheiro* (Pine — resinous, high creosote if smoldered!).",
            "BURN HOT CLEAN FIRES & SWEEP FLUE ANNUALLY: Smoldering choked-damper fires with damp wood condense thick black shiny Stage-3 tar creosote inside flues (which ignites at ~450°C into a 1,100°C chimney fire!). Inspect and brush flue clear whenever soot/creosote exceeds 3 mm thickness; store shovelled hot ashes ONLY outdoors in a covered metal bucket on bare dirt/stone for >=72 hours (live embers hide inside ash for 3+ days and cause fatal house fires!).",
        ),
        verification_checks=("Split log freshly re-split in center feels dry/warm (not cold/damp to lip/cheek) and rings crisp; CO alarm tested monthly in sleeping hallway."),
        hard_stop_boundaries=("NEVER burn CCA green pressure-treated lumber (releases lethal arsenic vapor & toxic ash!), painted/varnished demolition wood, chipboard/MDF glues, PVC plastic, or oleander (*loendro* — toxic smoke!) in any stove or cooking fire."),
        keywords=("firewood", "lenha", "woodstove", "salamandra", "chimney", "chaminé", "creosote", "azinho", "eucalipto", "heating"),
    ),
    AustereFieldManual(
        manual_id="FM-HEAT-02",
        pillar="heating_firewood_stoves",
        domain_id="D04",
        title_en="Outdoor Rocket Stove & Retained-Heat Haybox Cooker Build (70-80% Fuel Savings)",
        title_pt="Construção de Fogão Foguetão (Rocket Stove) Exterior e Caixa Térmica (Haybox) para Poupar 75% de Lenha",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="FEMA-477-FOOD-WATER",
        source_section="Emergency Outdoor Cooking & Fuel Conservation",
        required_tools_ideal=("16-20 solid clay bricks (NOT wet river rocks or hollow concrete blocks!) + mud/sand mortar", "Insulated cooler, cardboard box, or basket packed tightly with dry wool blankets, straw, or dry leaves + lid"),
        austere_tool_fallbacks=("Dry stack 16 solid clay bricks into a 4-tier L-shaped insulated combustion riser (~10x10 cm cross-section, height = 2.5-3x horizontal feed-shelf length) on bare mineral soil outdoors in 10 minutes with zero mortar or welding!"),
        step_by_step_procedure=(
            "ROCKET STOVE GEOMETRY (OUTDOORS ONLY!): Build an L-shaped channel with constant ~10x10 cm internal cross-sectional area throughout: (1) Horizontal feed shelf with a flat metal/brick divider shelf underneath the twigs so primary combustion air flows UNDER the burning twig tips while sticks feed above; (2) Insulated vertical chimney riser 30-40 cm tall creating strong draft that burns smoke gases cleanly at ~600-800°C using finger-thick fallen twigs instead of split logs; (3) Pot skirt/3-brick stand leaving a 12-15 mm hot-gas gap under and around the pot sides.",
            "PAIR WITH A RETAINED-HEAT 'HAYBOX' COOKER (CUTS FUEL & WATCHING BY 70%): Rice, beans, lentils, stews, and potatoes only need fuel to REACH 100°C boiling, not to stay hot! Bring tight-lidded pot (pre-soaked beans boiled briskly 15 min; rice/stew boiled 5 min) to a full rolling boil, immediately transfer the closed boiling pot into a nest surrounded on ALL sides (bottom, sides, and top pillow!) by >=10-15 cm of dry straw, wool blankets, sleeping bag, or crumpled newspaper inside a box/cooler, and leave sealed.",
            "MICROBIOLOGICAL TEMPERATURE RULE IN HAYBOXES: Keep food in a haybox only while internal temperature stays strictly ABOVE 60°C (140°F) — normally 2-4 hours for a full 4 L pot. Re-boil briskly for 3 minutes before serving if internal temp dropped below 60°C!",
        ),
        verification_checks=("Rocket stove burns twigs with near-zero visible smoke once hot; haybox meal verified steaming hot (>60°C) on opening."),
        hard_stop_boundaries=("NEVER use wet river stones (trapped pore water explodes into rock shrapnel when heated!) and NEVER operate a rocket stove, camping stove, or charcoal brazier indoors!"),
        keywords=("rocket stove", "haybox", "cooking", "cozinhar", "twigs", "fuel saving", "thermal cooker", "bricks"),
    ),
    AustereFieldManual(
        manual_id="FM-HEAT-03",
        pillar="heating_firewood_stoves",
        domain_id="D03",
        title_en="Zero-Power Thermal Survival: Room-Within-a-Room Cold Micro-Shelter & >40°C Heatwave Night-Purge",
        title_pt="Controlo Térmico Sem Eletricidade: Micro-Abrigo Interior contra Frio Extremo e Arrefecimento Passivo em Ondas de Calor (>40 °C)",
        safety_class="AMBER",
        time_horizon="1-24 hours",
        source_doc_id="FEMA-READY-HEAT-2020",
        source_section="Passive Indoor Cooling & Extreme Cold Shelter Consolidation",
        required_tools_ideal=("Indoor dome tent or sturdy dining table + wool blankets/duvets (breathable — NOT airtight plastic!)", "Closed-cell foam / cardboard / rugs for floor insulation", "Exterior reflective shutters / white bedsheets + thermometer"),
        austere_tool_fallbacks=("3 layers of flattened corrugated cardboard + folded wool rug beneath a mattress blocks conductive concrete-slab floor heat loss far more effectively than piling extra blankets ONLY on top of a sleeper!"),
        step_by_step_procedure=(
            "EXTREME COLD BLACKOUT ('HEAT THE PERSON & MICRO-VOLUME, NOT THE HOUSE'): Close off unused rooms, pick one small interior south-facing room without drafts, insulate 100% of floor surface with rugs/cardboard, and pitch a breathable fabric camping tent ON TOP of the bed/mattress (or drape blankets over a sturdy table leaving a fist-sized fresh-air breathing gap!). Body heat of 2 people (~200 W continuous) warms a 3 m³ tent interior 8–12°C warmer than the surrounding room with zero CO risk!",
            "EXTREME HEATWAVE BLACKOUT (>38–42°C): Shade glass FROM THE OUTSIDE BEFORE SUNLIGHT HITS GLASS (close exterior roller shutters *estores* / wooden *portadas*, or hang wet/white sheets *outside* windows — interior curtains trap greenhouse heat already inside!). Keep windows closed all day while outdoor air is hotter than indoor air; open opposite high/low cross-ventilation windows wide ONLY at night/predawn once outdoor air drops cooler than indoor walls.",
            "DIRECT BODY COOLING WHEN ROOM EXCEEDS 35°C: Migrate sleeping quarters to lowest shaded ground-floor/north room, wet T-shirts/skin + hand-fan (note: electric/hand fans alone above 37-39°C dry air blow hot air like a convection oven unless skin is actively wetted with water!), soak feet/forearms in basins of cool well/tap water, and drink steady sips of water/ORS.",
        ),
        verification_checks=("Micro-shelter retains breathable cotton/mesh ventilation opening (zero CO2 buildup) and ZERO candles/flames inside tent/under table."),
        hard_stop_boundaries=("NEVER burn candles under clay flowerpots, camping gas canisters, rubbing alcohol, or charcoal inside a room or micro-shelter — kills families via Carbon Monoxide and tent fires every winter blackout!"),
        keywords=("cold", "frio", "heatwave", "onda de calor", "insulation", "isolamento", "micro-shelter", "shutters", "estores"),
    ),

    # ==========================================================================
    # 8. TEXTILES, FOOTWEAR, WATERPROOFING, CORDAGE & TARP REPAIR (2)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-GEAR-01",
        pillar="gear_textiles_cordage",
        domain_id="D19",
        title_en="Heavy Boot, Backpack & Canvas Repair: Two-Needle Saddle Stitch & Beeswax Waterproofing",
        title_pt="Reparação de Botas, Mochilas e Lonas Pesadas: Costura de Seleiro com Duas Agulhas e Impermeabilização a Cera de Abelha",
        safety_class="GREEN",
        time_horizon="3-30 days",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
        source_section="Clothing, Footwear Preservation & Field Equipment Repair",
        required_tools_ideal=("2 blunt leather/tapestry needles", "Waxed polyester/nylon cord, braided fishing line, or unwaxed dental floss!", "Sharp awl (or nail held in vise-grips)", "Beeswax / paraffin candle + olive/neatsfoot oil or pine rosin"),
        austere_tool_fallbacks=("Unflavored dental floss or inner paracord nylon strand rubbed over a candle stub makes near-indestructible rot-proof thread for burst boots, pack straps, and heavy canvas!"),
        step_by_step_procedure=(
            "WHY SEWING-MACHINE LOCKSTITCH FAILS vs. TWO-NEEDLE SADDLE STITCH: In a single-loop machine stitch, if one thread abrades through, the entire seam unzips. In a Two-Needle Saddle Stitch, thread one needle on EACH end of a single waxed cord (4x seam length), pierce holes 4-5 mm apart with an awl, pass BOTH needles through every hole from opposite sides in a figure-8, and pull snug — even if one stitch is cut by rocks, adjacent stitches stay locked!",
            "BOX-X STITCH FOR LOAD-BEARING BACKPACK STRAPS: Overlap webbing >=40 mm, sew a perimeter square around all 4 edges, then sew an X corner-to-corner across the middle to distribute shear across dozens of fibers; melt nylon webbing cut ends lightly so they cannot fray.",
            "WAXED-CANVAS & LEATHER BOOT WATERPROOFING (DOUBLE-BOILER ONLY!): Melt 1 part pure beeswax + 1 part paraffin wax (for canvas stiffness/shedding; for leather boots use 2 parts beeswax : 1 part animal tallow/neatsfoot/olive oil so leather stays supple and doesn't crack!) inside a tin set IN A POT OF SIMMERING WATER OUTDOORS (never direct flame on wax!). Brush warm wax onto clean bone-dry cotton canvas or leather and warm gently in hot sun (never dry wet leather boots right next to fire — cooks collagen fibers brittle!).",
        ),
        verification_checks=("Boot/strap seam withstands full bodyweight pull test without gap opening; water beads cleanly off cooled waxed canvas."),
        hard_stop_boundaries=("WAX FLASH-FIRE HAZARD: NEVER melt paraffin, beeswax, or oil directly over an open flame or red-hot stove burner — wax vapors auto-ignite explosively above ~200°C! Always use an outdoor hot-water bath (bain-marie)."),
        keywords=("boot repair", "botas", "sewing", "costura", "saddle stitch", "canvas", "lona", "waterproofing", "beeswax", "backpack"),
    ),
    AustereFieldManual(
        manual_id="FM-GEAR-02",
        pillar="gear_textiles_cordage",
        domain_id="D20",
        title_en="Essential Field Knots, Pebble-Hitch Torn-Tarp Anchor & Reverse-Wrap Natural Cordage",
        title_pt="Nós Essenciais de Campo, Amarração com Pedra em Lona Rasgada e Fabrico de Corda Natural (Reverse-Wrap)",
        safety_class="AMBER",
        time_horizon="1-24 hours",
        source_doc_id="USARMY-FM5-125-RIGGING",
        source_section="Knots, Bends, Hitches & Rope Efficiency Derating",
        required_tools_ideal=("Static braided nylon/polyester rope (know rope material: polypropylene floats on water but melts/UV-rots fast; nylon stretches 15-25% absorbing shock but loses ~10-15% wet strength; polyester has low stretch & high UV resistance)"),
        austere_tool_fallbacks=("Twist emergency 2-ply cordage from fibrous inner bark (bramble/blackberry stems scraped of thorns, nettle stalks, willow/lime bast, agave/yucca leaves, or split plastic bottle ribbon): twist right-hand bundle away from you (clockwise) and cross/wrap it back toward you (counter-clockwise) over the second bundle ('Reverse-Wrap') so opposing twists lock tightly without unravelling!"),
        step_by_step_procedure=(
            "MASTER 5 NON-JAMMING FIELD KNOTS (AND REMEMBER KNOTS CUT ROPE STRENGTH 30-50%!): (1) **Figure-8 on a Bight** (strongest non-jamming fixed loop — ~75-80% rope strength retained vs ~60-65% for Bowline, though **Bowline** unties easily after heavy load — always add a stopper backup tail knot!); (2) **Double Sheet Bend** (joining two ropes of DIFFERENT diameters — never use a Square/Reef knot on loaded lines, which capsizes and slips under tension!); (3) **Clove Hitch + Two Half-Hitches** or **Round Turn & Two Half-Hitches** (anchoring under tension while still untiable under load); (4) **Trucker's Hitch** (3:1 theoretical / ~2:1 friction-adjusted tie-down tensioner for roof tarps and cargo — do not over-cinch weak anchors!); (5) **Prusik Hitch** (6 mm accessory cord 3-wrap friction grab on 10-12 mm main rope).",
            "PEBBLE-HITCH ('GHOST GROMMET') WHEN TARP GROMMETS RIP OUT: Place a smooth round walnut-sized pebble (or pinecone/acorn/wadded cloth ball — no sharp edges!) 8 cm inside the tarp fabric, gather tarp cloth snugly over the pebble like a pouch neck, and tie a Clove Hitch or Slippery Sheet Bend around the constricted cloth neck behind the pebble — holds 5x stronger than a metal grommet because tension pulls across hundreds of warp/weft fabric threads!",
        ),
        verification_checks=("Every loaded knot dressed neatly without crossed twists and finished with >=10x rope-diameter tail + backup half-hitch/stopper."),
        hard_stop_boundaries=("LIFE-SAFETY ROPE BAN: NEVER use hardware-store polypropylene clothesline, natural twisted plant cordage, frayed/sun-chalked rope, or oil/battery-acid-contaminated rope to suspend human bodyweight or lift overhead loads!"),
        keywords=("knots", "nós", "bowline", "trucker hitch", "cordage", "corda", "tarp grommet", "rigging", "prusik"),
    ),

    # ==========================================================================
    # 9. AUSTERE SPLINTING, TEMPORARY DENTAL & VECTOR/FOMITE HYGIENE (2)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-AUST-01",
        pillar="austere_splinting_dental_hygiene",
        domain_id="D07",
        title_en="Austere Fracture & Dislocation Splinting: Joint-Above/Below Rule & Mandatory Distal PMS Checks",
        title_pt="Imobilização de Fraturas em Isolamento: Regra das Articulações Adjacentes e Verificação Neurovascular (PMS)",
        safety_class="RED",
        time_horizon="5-60 minutes",
        source_doc_id="WHO-AUSTERE-SURGICAL-WOUND-CARE",
        source_section="Orthopaedic Trauma Stabilization & Compartment Syndrome Prevention",
        required_tools_ideal=("Malleable SAM splint or flat wooden slats / rolled magazine / trekking poles", "Soft clothing/foam padding (critical over bony prominences!)", "Wide cravat triangular cloth ties (NEVER thin wire/paracord directly over limb!)"),
        austere_tool_fallbacks=("Closed-cell sleeping-pad foam rolled into a U-gutter reinforced with two straight sticks outside, plus a triangular shirt sling & chest swathe for upper-limb immobilization; buddy-splint injured leg to uninjured leg with folded blanket padding between knees and ankles if zero boards exist."),
        step_by_step_procedure=(
            "CHECK DISTAL 'PMS' BEFORE TOUCHING THE LIMB: Document (1) **P**ulse / Perfusion (radial pulse at wrist or dorsalis pedis/posterior tibial at ankle + nail-bed capillary refill <2 seconds); (2) **M**otor (can wiggle fingers/toes gently); (3) **S**ensation (feels light touch on all digits). Remove rings, watches, and tight boots IMMEDIATELY before traumatic edema locks them on!",
            "IMMOBILIZE IN POSITION FOUND (JOINT ABOVE + JOINT BELOW): Pad splint generously, fill natural hollow voids, and immobilize BOTH the joint above AND the joint below a shaft fracture (e.g., forearm fracture requires immobilizing both wrist AND elbow at 90° in a sling). Tie wide cloth bands snugly above and below the fracture site — NEVER directly over the broken bone apex or open wound! Cover open bone ends first with sterile saline-moistened gauze without pushing contaminated bone back inside.",
            "RE-CHECK PMS IMMEDIATELY AFTER SPLINTING & EVERY 30 MINUTES: Swelling continues for 24-48 hours inside a rigid wrap! If fingers/toes turn pale/blue, cold, numb/tingling, or severe disproportionate pain develops on passive finger/toe stretch (Compartment Syndrome!), loosen wrap ties immediately while maintaining gentle support and seek emergency evacuation (112).",
        ),
        verification_checks=("Distal capillary refill <2 s, warm digits, intact sensation both immediately post-splint and on 30-minute re-checks."),
        hard_stop_boundaries=("NEVER attempt to forcefully pop/reduce dislocated shoulders, elbows, hips, or angulated fractures in the field as a non-clinician (severs entrapped axillary/brachial nerves and arteries!), except as explicitly directed online by 112 medical control when distal pulse is completely absent days from rescue."),
        keywords=("splint", "tala", "fracture", "fratura", "pms", "dislocation", "sling", "first aid", "compartment syndrome"),
    ),
    AustereFieldManual(
        manual_id="FM-AUST-02",
        pillar="austere_splinting_dental_hygiene",
        domain_id="D08",
        title_en="Austere Lost-Filling Dental Protection & Water-Scarce Vector/Scabies/Lice Laundry Sanitation",
        title_pt="Proteção Temporária de Obturação Dentária Caída e Desinfeção de Roupa/Parasitas com Pouca Água",
        safety_class="AMBER",
        time_horizon="24-72 hours",
        source_doc_id="WHO-ICRC-BEC-2018",
        source_section="Austere Dental Comfort & Communicable Ectoparasite Prevention",
        required_tools_ideal=("Pharmacy temporary zinc-oxide / calcium-sulfate dental cement or orthodontic beeswax", "Clove essential oil (eugenol — tiny cotton-swab touch only!)", "Large boil pot + clothesline in full UV sun"),
        austere_tool_fallbacks=("Softened pure clean beeswax (or red wax rind from Edam/Babybel cheese kneaded warm with washed hands — NEVER candle paraffin scented with toxic dyes, and NEVER cyanoacrylate superglue!) pressed gently into a clean dry lost-filling cavity strictly to shield exposed dentin from cold air/tongue abrasion until dental care is reached."),
        step_by_step_procedure=(
            "LOST FILLING / CROWN WITHOUT ABSCESS OR SWELLING: Rinse mouth gently with warm boiled isotonic salt water to clear food debris (never scrub exposed nerve with alcohol/peroxide!). ONLY if there is NO throbbing spontaneous pus/swelling/fever (sealing an infected abscessed root traps pus and drives deep neck cellulitis!), blot cavity dry with sterile gauze and press pharmacy temporary cement or softened pure beeswax flush with bite (bite gently and scrape high spots off so opposing tooth doesn't hammer it). Re-apply clean after meals.",
            "ECTOPARASITE & FOMITE CONTROL IN CROWDED SHELTERS (Body Lice / Typhus, Scabies, Bedbugs, Fleas): Overcrowded unwashed winter bedding breeds body lice (*Pediculus humanus* — vector of epidemic typhus and trench fever) and scabies mites! Wash infested clothing/sheets and submerge in >=60°C hot water for >=10 minutes (or boil 5 minutes), OR iron all inner seams thoroughly with a hot iron (lice hide and lay eggs along inner clothing seams!), OR seal dry non-washable items airtight inside a plastic bag for >=7-14 days away from human hosts + sun-bake thin bedding in direct hot UV sun.",
            "AUSTERE REUSABLE CLOTH MENSTRUAL & INFANT DIAPER SANITATION: Pre-soak blood-soiled cotton cloths in COLD clean salted water (hot water coagulates blood proteins into fabric!), wash with soap, boil dedicated wash-pot >=10 minutes, and dry completely in direct UV sunlight (or hot-iron both sides) before storing in a dry sealed pouch to prevent candidiasis/bacterial vaginosis.",
            "ENAMEL-SAFE IMPROVISED TOOTHPOWDER & ORAL CARE (Zero Toothpaste): Mix 3 parts baking soda (NaHCO3) + 1 part fine salt as a low-abrasion dry toothpowder, or fray the tip of a green peeled olive/willow (*Salix*) twig into a soft fibrous chew-brush — NEVER scrub tooth enamel daily with gritty wood ash or coarse charcoal (strips enamel!).",
        ),
        verification_checks=("Temporary dental cover causes zero bite pressure or gum burn; zero facial/neck swelling or fever present."),
        hard_stop_boundaries=("NEVER glue a loose crown or cavity with industrial Cyanoacrylate ('Superglue' — exothermic chemical pulp death + traps anaerobic bacteria!), NEVER place crushed aspirin on gums, and CALL 112 immediately if facial/neck/floor-of-mouth swelling, trismus, or fever appears!"),
        keywords=("dental", "filling", "obturação", "toothache", "dente", "lice", "piolhos", "scabies", "sarna", "laundry", "hygiene"),
    ),

    # ==========================================================================
    # 10. FORGE TOOL-STEEL TEMPERING & SEALANT/ADHESIVE COMPATIBILITY (2)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-FAB-01",
        pillar="forge_tempering_adhesives",
        domain_id="D11",
        title_en="Homestead Tool-Steel Heat Treating: Annealing, Non-Magnetic Hardening & Oxide-Color Tempering",
        title_pt="Tratamento Térmico Artesanal de Aço-Carbono: Recozimento, Têmpera no Ponto Não-Magnético e Revenido por Cor",
        safety_class="RED",
        time_horizon="1-12 months",
        source_doc_id="USARMY-TM9-237-WELDING",
        source_section="Metallurgy, Heat Treatment & Tempering Oxide Color Scale",
        required_tools_ideal=("Hardwood charcoal forge + hand-crank/hairdryer air tuyere", "Permanent magnet wired on a steel rod", "Pre-warmed (~50-60°C) canola/vegetable oil quench tank with tight metal fire-snuffing lid!", "Sandpaper/brick to polish bare steel before tempering"),
        austere_tool_fallbacks=("Repurpose worn high-carbon automotive coil springs (~5160), old non-case-hardened files (~W1/1095 — snap-test tip gently with safety glasses first), or harrow discs into cold chisels, pry bars, drawknives, and wedges."),
        step_by_step_procedure=(
            "STEP 1 — ANNEAL (SOFTEN TO FILE/DRILL): Heat scrap spring/file evenly in shade to dull cherry red just past the **Curie Non-Magnetic Point (~770°C — test against magnet on rod; when steel stops sticking to magnet, heat 1 shade brighter ~800°C)**, then bury completely inside a dry bucket of cold wood ashes or dry sand overnight (12h slow cool) — steel becomes soft enough to drill, saw, and file!",
            "STEP 2 — HARDEN (WARM OIL QUENCH — NEVER ICE WATER ON ALLOY/SPRING STEEL!): Leave cutting edge >=1–1.5 mm thick before quench so it doesn't warp/crack! Heat evenly to non-magnetic + ~30°C (~800-815°C cherry-orange in shade — overheating bright yellow grows brittle coarse grain!), then plunge vertically straight down (edge/axis aligned, stir forward-and-back, never side-to-side!) into pre-warmed 55°C canola/olive oil. Test gently with an old file: file skates off like glass (**WARNING: right now the tool is glass-brittle and will shatter if dropped or struck!**).",
            "STEP 3 — TEMPER IMMEDIATELY BY OXIDE COLOR (MANDATORY TO REMOVE BRITTLENESS!): Sand one face bright shiny silver. Apply gentle indirect heat from spine/shank (or 200-230°C kitchen oven for 2 x 1 hour cycles!) watching the rainbow oxide film creep toward the cutting edge in daylight: **Straw-Yellow (`215-230°C`)** = wood chisels/knives; **Brown-Purple (`255-275°C`)** = axes/punches/cold-chisel tips; **Bright Blue (`290-300°C`)** = springs, pry bars, and struck hammer-head ends (keep struck poll end of every cold chisel SOFT so hammer blows mushroom rather than shooting lethal steel shrapnel into eyes!). Dip in oil/water the instant the target color reaches the cutting edge.",
        ),
        verification_checks=("File skates on hardened edge prior to temper, then bites slightly after blue/purple tough temper; struck end of cold chisel files soft without skating."),
        hard_stop_boundaries=("NEVER strike a fully hardened untempered steel file, bearing race, or hammer face against another hammer — shatters at rifle-bullet velocity blinding or severing arteries! Always wear impact eye protection and keep a metal lid beside the oil quench tank to snuff flare-ups instantly (never throw water into burning quench oil!)."),
        keywords=("blacksmithing", "forja", "tempering", "têmpera", "revenido", "tool steel", "chisel", "spring steel", "heat treating"),
    ),
    AustereFieldManual(
        manual_id="FM-FAB-02",
        pillar="forge_tempering_adhesives",
        domain_id="D19",
        title_en="Field Sealants, Gaskets & Adhesives Compatibility: Why RTV Silicone Fails in Petrol/Diesel",
        title_pt="Compatibilidade de Vedantes, Juntas e Colas: Porque o Silicone RTV Falha em Gasolina/Gasóleo e Como Fazer Juntas",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="UNECE-GHS-REV10-CHEM",
        source_section="Polymer/Solvent Compatibility & Safe Chemical Handling",
        required_tools_ideal=("Cereal-box dense cardstock / klingersil gasket sheet + ball-peen hammer", "Fuel-resistant Permatex/Hylomar or NBR Viton O-rings", "2-part slow-cure structural epoxy", "Neutral-cure oxime RTV silicone (oil pans/coolant only)"),
        austere_tool_fallbacks=("Tap a precision paper carburetor-bowl, water-pump, or gearbox-cover gasket out of dense uncoated cereal-box cardboard or heavy kraft folder paper: lay card over clean metal housing flange and tap lightly around bolt holes and edges at 45° with a smooth ball-peen hammer or wooden dowel — the sharp casting edge punches an exact gasket cleanly! Lightly oil/grease both faces before assembly."),
        step_by_step_procedure=(
            "CRITICAL SEALANT COMPATIBILITY MATRIX: (1) **Standard RTV Silicone IS NOT FUEL-PROOF**: petrol and diesel swell RTV silicone into gelatinous worms within hours that detach and clog carburetor jets, fuel injectors, and oil-pickup screens! Use dry paper/cork/NBR nitrile/Viton gaskets or explicit fuel-rated fluorosilicone/shellac on petrol/diesel systems; (2) **Acetic-Acid ('Vinegar-Smell') Bathroom Silicone CORRODES ELECTRONICS & COPPER**: acetic acid vapor eats PCB traces and brass — use only Neutral-Cure (Oxime/Alkoxy) silicone near wiring boxes; (3) **EPDM Rubber** (great for hot water/radiator/UV roofs) swells badly in petrol/oil — use **NBR (Nitrile/Buna-N)** or **FKM (Viton)** O-rings for fuels and hydraulic mineral oils!",
            "2-PART EPOXY BONDING RULE: Degrease metal/ceramic, roughen smooth surfaces with 80-grit abrasive (epoxy needs mechanical tooth!), note 24h slow-cure epoxy is 2x stronger and more waterproof than 5-minute epoxy, and remember standard epoxy softens above ~80-95°C (not for exhaust manifolds!).",
            "NATURAL PINE-PITCH 'CUTLER'S RESIN' WATERPROOF CEMENT (Zero Modern Glue): Melt 5 parts dried pine/spruce resin sap + 1.5 parts finely powdered hardwood charcoal (filler stops brittleness!) + 0.5 part beeswax/tallow gently in a tin set over hot coals (watch flash-fire!) — bonds tool tangs, seals wooden/metal buckets, and patches canoe/tarp holes waterproof when cool.",
        ),
        verification_checks=("Paper flange gasket trimmed cleanly clear of internal oil/water ports; zero excess RTV bead squeezing inward toward engine oil sump screen."),
        hard_stop_boundaries=("NEVER patch high-pressure brake hoses, LPG gas regulators, or steam/pressure-canner seals with epoxy, silicone, or tape — replace or isolate pressurized life-safety lines!"),
        keywords=("gasket", "junta", "silicone", "rtv", "epoxy", "sealant", "vedante", "o-ring", "viton", "nitrile", "fuel leak"),
    ),

    # ==========================================================================
    # 11. DAY-7 COLLAPSE RESILIENCE: WILD STARCH, ZERO-POWER FOOD, PV SCAVENGING,
    #     SAFE LAMPS, CLOSED-LOOP AGRONOMY, BICYCLE MOBILITY & BARTER OPSEC (8)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-SUBS-05",
        pillar="subsistence_wildlife_fishing",
        domain_id="D04",
        title_en="Iberian & Temperate Wild Starch Processing: Oak Acorn Tannin Leaching, Cattail Rhizomes & Pine Cambium",
        title_pt="Processamento de Amidos Silvestres: Lixiviação de Taninos da Bolota, Rizoma de Tabúa e Entrecasca de Pinheiro",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="USARMY-FM21-76-CH8-FOOD-PROCUREMENT",
        source_section="Edible Wild Starches, Tannin Leaching & Toxic Lookalike Exclusion",
        required_tools_ideal=("Heavy stone/hammer for shelling", "2 boiling pots (for hot kettle-to-kettle leaching) or clean cloth bag + potable water jars", "Fine cloth strainer"),
        austere_tool_fallbacks=("Crack acorns between two flat stones, winnow shells, crush nutmeat inside a folded canvas cloth with a wooden mallet, and cold-leach in a perforated jar/cloth bag with daily water changes if firewood is too scarce for boiling."),
        step_by_step_procedure=(
            "OAK ACORN IDENTIFICATION & WEEVIL FLOAT TEST (387 kcal/100g!): Gather only true Quercus acorns wearing a woody scaly cupule cap (*bolota de azinheira* Q. ilex is sweetest; Q. suber cork oak & Q. robur pedunculate oak are higher-tannin — NEVER confuse with spiny-capsule toxic Horse Chestnut Aesculus!). Float whole acorns in water: discard floaters with black mold/rot; shell firm sinkers.",
            "COLD-WATER LEACHING (Best Flour Binding for Flatbreads): Grind/chop raw shelled acorn nutmeat fine (larger chunks take weeks!), soak in 4x volume of potable cold water inside a jar, stir twice daily, pour off brown tannin water through a cloth, and refill with fresh cold water for 3-6 days until a pinched crumb tastes 100% sweet/neutral with ZERO dry puckering bitterness.",
            "HOT KETTLE-TO-KETTLE LEACHING (Fast 90-Minute Method for Porridge/Stew): Boil coarse-chopped acorns 15 minutes until water turns dark tea-brown, strain, and transfer IMMEDIATELY into a SECOND pot of ALREADY-BOILING water (**CRITICAL: pouring cold water onto hot boiled acorns binds tannins permanently to starch so bitterness never leaves!**). Repeat 3-5 boils until zero bitterness remains; dry meal <12% moisture immediately over warm hearth air.",
            "CATTAIL RHIZOMES (Typha) & PINE INNER CAMBIUM (Pinus pinaster / P. pinea): Peel wet cattail root cores in clean water, massage fibers to release white starch milk, let starch settle 30 min, decant and boil/bake cake (~260 kcal/100g dry). For pine inner bark: confirm bundled 2-needle Pinus fascicles + pine resin scent (**HARD BAN on flat single-needle Yew Taxus baccata — lethal cardiac toxin!**), peel thin pale inner phloem from storm-fallen limbs, roast crisp, and blend <=25% into grain flour.",
        ),
        verification_checks=("Chewed sample of leached acorn meal has ZERO astringent/bitter aftertaste; dried meal snaps crisp (<12% moisture) with zero mold odor."),
        hard_stop_boundaries=("NEVER eat unleached bitter acorns (tannic acid causes severe GI damage and acute renal/hepatic toxicity!).", "NEVER harvest bark from flat-needled Yew (Taxus baccata) or non-cupule Horse Chestnut (Aesculus)."),
        keywords=("acorn", "acorns", "bolota", "tannin", "leaching", "oak", "azinheira", "cattail", "cambium", "pine bark", "foraging"),
    ),
    AustereFieldManual(
        manual_id="FM-FOOD-01",
        pillar="heating_firewood_stoves",
        domain_id="D05",
        title_en="Zero-Power Freezer Salvage: Meat Dry-Salting, Suet Tallow Rendering, Egg Water-Glassing, Skillet Bread & Bean Lectin Boil",
        title_pt="Conservação Sem Eletricidade: Salga de Carne, Banha/Sebo, Ovos em Água de Cal, Pão na Frigideira e Fervura de Leguminosas",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="USDA-POWER-OUTAGE-FOOD",
        source_section="Zero-Refrigeration Meat Curing, Fat Rendering, Egg Preservation & Phytohaemagglutinin Safety",
        required_tools_ideal=("Kitchen gram scale", "Pure non-iodized sea/table salt (reserve >=100 g for ORS!)", "Ceramic crock / HDPE food tub", "Covered cast-iron/heavy skillet", "Hydrated slaked lime Ca(OH)2 for unwashed eggs"),
        austere_tool_fallbacks=("Volumetric salt conversion if no scale: 1 level metric tablespoon fine table salt ≈ 18 g (coarse sea salt ≈ 14 g); test saturated 20% pickle brine by floating a fresh raw intact egg until a 2 cm coin circle rises above the brine!"),
        step_by_step_procedure=(
            "DAY-7 THAWING FREEZER TRIAGE & DRY-SALTING SLAB MEAT (<=12°C Ambient): Discard any ground meat, poultry, fish, bulging cans, or meat with sour odor/slime without tasting. Reserve >=100 g salt for medical ORS first! De-bone odour-free whole-muscle pork/beef into flat slabs <=2.5 cm thick (thick roasts bone-sour internally before salt penetrates!), dredge thoroughly in 10% table salt by weight (100 g salt per 1 kg meat), pack skin-down with salt between layers in a drained ventilated crock at <=12°C (or submerge completely under weighted 200 g/L boiled-cooled salt brine), and re-rub dry salt at 48h. For warm >14°C weather: slice lean fat-trimmed muscle <=6 mm thin, soak 2h in 10% brine, and hot-dry >71-74°C over oak/olive hardwood smoke (NEVER pine, eucalyptus, or lethal oleander!) until brittle.",
            "RENDERING RAW SUET & FAT INTO 12-MONTH TALLOW/LARD (9,000 kcal/kg): Trim all lean meat bits off raw beef suet/pork fat, chop into <1 cm dice, add 50 mL water per kg at bottom of pot to prevent initial scorching, and simmer gently outdoors over low coals until ALL water evaporates and crackling bubbles cease completely (quiet clear liquid at ~115°C = 0% moisture so mold cannot grow!). Strain through clean cotton cloth into clean dry jars and seal.",
            "COUNTRY-AWARE EGG PRESERVATION & ZERO-DISCARD SKILLET BREAD: Unwashed bloom-intact farm/EU supermarket eggs store 6-12 months submerged pointy-end-down in cooled boiled water mixed with 30 g/L pure hydrated builder's slaked lime Ca(OH)2 (NEVER hydraulic cementitious lime!; for washed US eggs, rub thin film of food-grade mineral/olive oil over shell). With scarce flour in a cold 13°C kitchen, DO NOT waste 50 g/day on sourdough discards — mix 150 g flour + 90 mL water + 2 g salt + 10 mL olive oil into unleavened skillet chapati/flatbread cooked 3 min/side in a covered pan over coals!",
            "MANDATORY 10-MINUTE 100°C ROLLING BOIL FOR BEANS & EXTREMIS PET-FOOD BOUNDARY: Soak dry kidney/pinto/fava beans 8-12h (a tiny 1 g pinch of baking soda per L softens beans in hard well water), discard soak water, and BOIL VIGOROUSLY AT 100°C FOR >=10 FULL MINUTES BEFORE placing in a haybox (simmering raw beans at 80°C multiplies phytohaemagglutinin lectin toxin 5x!; screen Mediterranean family members for G6PD Favism before eating fava beans!). If forced in extreme famine to consume dry commercial dog kibble: inspect label to reject bone-splinter/propylene-glycol formulas, and BOIL >=10 minutes at 100°C into gruel to kill feed-grade Salmonella/Cronobacter while limiting pediatric/elder intake against hypervitaminosis-A.",
        ),
        verification_checks=("Rendered tallow cools solid white/cream with zero water layer underneath; jerky snaps/cracks cleanly without moisture beads; beans boiled rolling >=10 min before haybox transfer."),
        hard_stop_boundaries=("NEVER boil jars of low-acid meat/beans in an ordinary water-bath pot without a calibrated 116-121°C pressure canner (lethal botulism!).", "NEVER warm-smoke moist meat at 30-55°C without sodium nitrite (Prague #1)."),
        keywords=("dry-salt", "salting", "brine", "pork", "tallow", "lard", "render", "suet", "smoker", "jerky", "eggs", "water-glassing", "flatbread", "sourdough", "lectin", "fava", "dog kibble", "pet food", "freezer"),
    ),
    AustereFieldManual(
        manual_id="FM-PLUMB-05",
        pillar="plumbing_wells_sanitation",
        domain_id="D02",
        title_en="Emergency Two-Pot Thermal Water Distillation: Salt/Nitrate Removal vs Volatile Fuel Carry-Over Hazard",
        title_pt="Destilação Térmica Improvisada de Água Salobra: Remoção de Sal/Minerais vs Perigo de Vapores Voláteis",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="EPA-816-F-15-003-WATER",
        source_section="Emergency Thermal Distillation Boundaries for Saline & Mineral Water",
        required_tools_ideal=("Large stainless boiling pot with domed lid", "Heavy clean ceramic mug/bowl inside pot (elevated above raw water)", "Ice/cold wet cloth on inverted lid OR food-grade copper/silicone condenser coil"),
        austere_tool_fallbacks=("Inverted Pot-Lid Cone Still (Zero Tubing Required): Set a heavy ceramic bowl on a brick/trivet in the center of a wide pot filled halfway below the bowl rim with brackish/seawater, place the domed pot lid UPSIDE DOWN on top with cold water poured in the concave lid top — rising steam condenses on the cold center point and drips pure distilled water straight into the inner bowl!"),
        step_by_step_procedure=(
            "DISTINGUISH DISSOLVED NON-VOLATILE SALTS vs VOLATILE HYDROCARBONS FIRST: Thermal distillation at 100°C leaves behind non-volatile sea salt (NaCl), nitrates, fluoride, and heavy metals (lead/arsenic) in the boiling pot — **HOWEVER, petrol, diesel, benzene, and industrial solvents have volatile fractions boiling BELOW 100°C that vaporize FIRST and condense CONCENTRATED into your drinking cup!** Never distill fuel-sheen or chemical-spill water!",
            "ASSEMBLE INVERTED-LID OR TWO-POT COPPER-TUBE STILL: Fill stainless pot no more than 50% full to prevent saline splash-over into the distillate bowl. Keep outer top surface of the inverted lid cooled with cold raw water soaked into a cloth; maintain a gentle simmer rather than violent frothing boil.",
            "DISCARD SCALE BRINE & RE-MINERALIZE FOR HYDRATION: Stop heating before the boiling pot runs dry (prevents burning toxic scale/kettle bottom); add a tiny pinch of clean salt (or mix WHO ORS) when drinking large volumes during sweat/diarrhea recovery.",
        ),
        verification_checks=("Collected condensate tastes completely neutral/sweet with zero saltiness and zero petroleum/chemical odor."),
        hard_stop_boundaries=("LETHAL LEAD & GLYCOL BAN: NEVER build an improvised water still using an automotive car radiator, air-conditioning core, or lead-soldered (`Sn/Pb`) plumbing — ethylene glycol antifreeze residue and leached lead solder cause fatal renal/neurological poisoning!", "NEVER distill fuel-, solvent-, or pesticide-contaminated water."),
        keywords=("distill", "distillation", "destilar", "still", "brackish", "saline", "seawater", "água salgada", "condensation"),
    ),
    AustereFieldManual(
        manual_id="FM-ELEC-01",
        pillar="mechanics_engines_motors",
        domain_id="D09",
        title_en="Safe 18650 Cordless-Pack Cell Salvage (>=2.5V Gate) & Single-Panel 34V->12V Headlamp-Bulb PV Scavenging",
        title_pt="Recuperação Segura de Células 18650 (>=2.5V Sem Solda) e Carga Solar 34V->12V com Lâmpada Automóvel",
        safety_class="RED",
        time_horizon="24-72 hours",
        source_doc_id="IEC-60364-NEC690-PV",
        source_section="Emergency Low-Voltage DC Scavenging & Lithium Cell Copper-Shunt Exclusion",
        required_tools_ideal=("Digital multimeter (mandatory!)", "Two 12V 55W H4/H7 automotive halogen headlamp bulbs + 15A inline blade fuse", "Opaque heavy blanket for PV shading", "Plastic pry wedge & insulated diagonal cutters (for 18V tool packs)"),
        austere_tool_fallbacks=("Leave welded nickel tabs attached to salvaged 18650 cells (~10 mm tail) and clamp/solder ONLY to the distant tip of the nickel tab or use spring battery holders — NEVER touch a hot soldering iron directly to an 18650 cylinder end-cap!"),
        step_by_step_procedure=(
            "WHY YOU MUST NEVER PLUG A 12V INVERTER INTO A WALL OUTLET TO 'WAKE UP' GRID-TIE SOLAR: Rooftop grid-tied PV inverters are current sources designed to push kilowatts backward into a stiff AC grid; plugging a 300W 12V DC-AC inverter into a wall socket causes reverse-power overvoltage that explodes the 12V inverter in milliseconds and risks fatal backfeeding!",
            "SINGLE-PANEL 34V VMP -> 12V CAR BATTERY HEADLAMP-BULB BALLAST (When Zero MPPT Exists): (1) Cover ONE rooftop PV panel completely with a thick opaque blanket (verify <5 V DC before unplugging MC4 — sunlit DC arcs don't self-extinguish!); (2) Isolate that single panel ONLY (Voc ~41V — NEVER a 250V series string!); (3) Place 12V car battery outdoors in open air, wire a 15A blade fuse at Battery (+), and wire TWO 12V 55W halogen headlamp filaments in SERIES between Panel (+) and the fuse (resting hot bulbs on brick); (4) Uncover panel: tungsten PTC filaments glow and self-limit charge to ~3.5-4.2 A (~50 W); (5) Monitor with multimeter every 20 min and DISCONNECT MANUALLY AT 14.2 V (and before sunset!).",
            "18V CORDLESS DRILL PACK 18650 LITHIUM CELL SALVAGE: Open plastic shell carefully without metal prying across cell cans (often only 1 cell group or BMS MOSFET failed while 4 cells remain healthy!). Measure EVERY individual 18650 cell immediately with a DC multimeter: **PERMANENTLY QUARANTINE & DISCARD ANY CELL MEASURING < 2.50 V DC** (below ~2.0-2.5V copper dissolves from the anode collector and grows internal metallic dendrites that short-circuit into violent thermal-runaway fire upon recharging!). Never parallel cells that differ by >0.05 V (50 mV).",
        ),
        verification_checks=("Every salvaged 18650 cell measures 2.50 V to 4.20 V with zero rust, dent, or warm self-discharge after 2h rest; 12V lead-acid solar charge manually disconnected <= 14.2 V."),
        hard_stop_boundaries=("STOP IMMEDIATELY if no multimeter is available — blind charging of mismatched PV panels or <2.5V 18650 cells causes battery fire/explosion!", "NEVER solder directly onto bare 18650 lithium-ion cell caps (destroys internal CID safety vent and separator)."),
        keywords=("18650", "drill battery", "lithium salvage", "grid-tied", "anti-islanding", "no mppt", "headlamp bulb", "ballast", "34v", "12v battery"),
    ),
    AustereFieldManual(
        manual_id="FM-HEAT-04",
        pillar="heating_firewood_stoves",
        domain_id="D18",
        title_en="Non-Explosive Olive-Oil & Rendered-Tallow Floating-Wick Lamps (Flash Point >210°C) vs Liquid-Fuel & Candle-Pot Hazards",
        title_pt="Lamparina Segura de Azeite ou Banha com Pavio de Algodão (Ponto de Inflamação >210°C) vs Perigo de Gasolina/Álcool",
        safety_class="AMBER",
        time_horizon="1-24 hours",
        source_doc_id="FEMA-P2064-SHELTER-THERMAL",
        source_section="Emergency Zero-Grid Illumination & Flash-Point Fire Prevention",
        required_tools_ideal=("Wide shallow ceramic mug, glass jar, or terracotta saucer", "100% pure braided unbleached cotton string / mop strand / cotton T-shirt strip", "Stiff steel paperclip / wire wick holder", "Olive oil, sunflower oil, or melted rendered lard/tallow"),
        austere_tool_fallbacks=("Punch a 3 mm hole in the center of a metal sardine-can lid or bottle cap floating on cork bits, or twist a paperclip tripod standing flat in the bottom of a ceramic espresso cup filled 2 cm with water + 2 cm olive oil floating on top (when oil finishes, flame hits water and self-extinguishes automatically!)."),
        step_by_step_procedure=(
            "FLASH-POINT PHYSICS — WHY OLIVE OIL / LARD IS SELF-EXTINGUISHING WHILE PETROL/ALCOHOL EXPLODES: Olive oil and rendered animal fats have flash points >210-230°C — liquid oil at room temperature CANNOT ignite even if a burning match is dropped directly into the bowl (it snuffs the match out!). Petrol (-43°C flash point), ethanol/alcohol (+13°C), acetone, and paint thinner emit explosive vapor clouds at room temperature and turn any open wick lamp into an instant fireball — NEVER put volatile fuels in an open oil lamp!",
            "100% COTTON WICK & <=4 MM PROJECTION RULE (Zero Soot!): Use ONLY 100% natural cotton fiber (synthetic polyester string melts into plastic beads and releases toxic fumes — test burn a scrap first: cotton burns to soft gray ash with burnt-paper smell!). Soak cotton cord thoroughly in olive oil first, support upright in wire coil so ONLY 3 to 4 mm protrudes above the oil surface (protruding >6 mm starves capillary flow and creates black smoke). 50 mL of olive oil burns cleanly for ~8-10 hours!",
            "DEBUNKING THE TERRACOTTA FLOWER-POT CANDLE HEATER MYTH: Never cluster multiple paraffin tea-light candles under an inverted clay flower pot — a tea-light outputs ~30 W whether covered or uncovered, while trapped heat melts all paraffin cups above ~199°C into a pool of auto-igniting wax vapor!",
        ),
        verification_checks=("Wick projects <=4 mm above oil with steady teardrop flame and zero visible black soot plume; water base layer placed under oil in glass cup; set on wide ceramic plate out of reach of children/pets."),
        hard_stop_boundaries=("NEVER use petrol, diesel, ethanol/rubbing alcohol, camp-stove white gas, or scented essential oils in an open wick lamp.", "Extinguish all open-flame lamps before everyone goes to sleep."),
        keywords=("lamp", "lamparina", "olive oil lamp", "wick", "pavio", "candles", "tallow lamp", "terracotta", "flower pot", "lighting"),
    ),
    AustereFieldManual(
        manual_id="FM-AGRI-01",
        pillar="subsistence_wildlife_fishing",
        domain_id="D06",
        title_en="Zero-Store Homestead Fertility (1:10 Urine NPK & Wood-Ash Liming), Window Cold-Frames, Soil Jar/pH Test & Willow Cuttings",
        title_pt="Fertilização Sem Loja (Urina 1:10 e Cinza de Lenha), Estufins de Vidro, Teste de Solo Caseiro e Estacas com Água de Salgueiro",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="FAO-SOIL-SEED-PT",
        source_section="Closed-Loop Smallholder Soil Fertility, Microclimate Protection & Vegetative Propagation",
        required_tools_ideal=("Watering can (10 L)", "Clean cold hardwood fireplace ash", "Salvaged double/single-pane glass window or clear polycarbonate + bricks", "Clear glass jar + kitchen vinegar & baking soda", "Dormant 20 cm hardwood cuttings + willow (Salix) twigs"),
        austere_tool_fallbacks=("Determine soil clay/silt/sand % with a clear jar + water + 24h settling (sand sinks in 60s, silt in 2h, clay in 24h), and check extreme soil pH with two mud cups: fizzing with vinegar = alkaline calcareous pH >7.5; fizzing with dissolved baking soda = acidic pH <5.5!"),
        step_by_step_procedure=(
            "1:10 DILUTED HUMAN URINE NITROGEN + WOOD-ASH POTASSIUM/LIME (WHO/EcoSan Closed-Loop Rule): Healthy urine from a twin-bucket diverting toilet provides sterile ~11:1:2.5 NPK (~6 g N/L). ALWAYS dilute 1 part urine : 10 parts water (undiluted urine salt-burns roots!), pour directly onto soil around heavy feeders (cabbage/couve, potatoes, maize — NEVER splash onto leaves!), and enforce a **MANDATORY 30-DAY PRE-HARVEST WITHHOLDING PERIOD** (never apply to short-cycle salad greens eaten raw!). Dust cold hardwood ash lightly (max 100-150 g/m²/year) for potassium + pH liming — NEVER mix wood ash directly with urine (alkali volatilizes nitrogen off as ammonia gas!) and keep ash off acid-loving potatoes (scab risk above pH 6.2).",
            "SALVAGED-WINDOW BRICK SOLAR COLD-FRAME (+5 to +8°C Winter Soil Gain): Dry-stack bricks/hay bales facing due SOUTH (Northern Hemisphere; 35-45° glass slope catches low December 40°N sun), lay salvaged glass door/window sash on top sealed with burlap draft rolls, and place dark water-filled jugs against the north inner wall as night thermal mass — remember to prop sash open 3 cm on sunny >14°C afternoons so seedlings don't cook >35°C!",
            "DORMANT WINTER HARDWOOD CUTTINGS & WILLOW-WATER ROOTING AUXIN: Cut pencil-thick 20 cm dormant 1-year stems of fig, olive, grapevine, blackberry, currant, or rosemary (flat cut at bottom below a node, angled cut at top above a bud so you never plant upside down!). Steep chopped young *Salix* (willow) green twigs in lukewarm water 24h to extract natural indolebutyric acid (IBA) & salicylic acid rooting hormone, soak cutting bases 12h, and bury 2/3 deep in drained sandy soil.",
        ),
        verification_checks=("Urine diluted >=1:10 applied strictly to root-zone soil >=30 days before harvest; cold-frame vented on bright afternoons; hardwood cuttings oriented bud-up."),
        hard_stop_boundaries=("NEVER apply human feces ('nightsoil') or urine from individuals with active infection/fever/heavy cytotoxic medication onto food garden beds."),
        keywords=("urine", "fertilizer", "adubo", "wood ash", "cinza", "cold frame", "estufim", "soil test", "vinegar", "cuttings", "estacas", "willow", "salgueiro"),
    ),
    AustereFieldManual(
        manual_id="FM-MECH-06",
        pillar="mechanics_engines_motors",
        domain_id="D12",
        title_en="Zero-Fuel Mobility: Austere Bicycle Tube Tie-Off/Boot Patching, Tallow Chain Lubrication & Brake/Cargo Rigging",
        title_pt="Mobilidade Zero-Combustível: Reparação Improvisada de Câmara de Ar de Bicicleta, Lubrificação de Corrente e Carga",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="USARMY-TM9-2700-VEHICLES",
        source_section="Low-Signature Non-Motorized Transport & Field Mechanical Improvisation",
        required_tools_ideal=("2 plastic/smooth spoon handles (never sharp screwdrivers!)", "Spare tube / vulcanizing patch kit + pump", "Light mineral/sewing/motor oil for chain"),
        austere_tool_fallbacks=("When rubber patch glue has dried out: (1) **Tube Knot / Cord Isolation** — pull punctured section of butyl inner tube out, tie a tight overhand knot right across the pinhole (or fold punctured 3 cm segment back on itself and lash tightly with dental floss/nylon cord) and tuck back inside tire casing — rides softly for 30+ km!; (2) **Sidewall Slash Boot** — cut a curved 8 cm sleeve from a tough PET plastic soda bottle or folded Tyvek/canvas tarp inside the tire casing over a gash so the tube cannot herniate out; (3) **Extreme Grass Stuffing** — pack tire casing tightly with dense damp grass/foam pipe insulation to roll home slowly on a shredded tube."),
        step_by_step_procedure=(
            "FIND & CLEAR THE THORN BEFORE RE-INFLATING: Mark valve position on tire sidewall with chalk/mud BEFORE removing tube! Submerge lightly inflated tube in a bowl of water to locate bubble stream, then run a cloth RAG (not bare fingers — glass/steel radial wires lacerate fingertips!) around the matching inside spot of the tire casing to pull out the embedded thorn/glass.",
            "AUSTERE CHAIN LUBRICATION (WHY RAW COOKING OIL GUMS SOLID): Rusted dry bicycle chains waste 15-25% pedaling calories and snap pins. First choice: clean dipstick drop of engine oil, transmission fluid, or melted paraffin candle wax + mineral oil. If only kitchen fats exist, warm rendered animal tallow/lard or olive oil sparingly for an immediate trip and wipe outer plates dry — note vegetable oils oxidize/polymerize into sticky varnish after 2-3 weeks unless cleaned off with diesel/kerosene.",
            "BRAKE CABLE TAKE-UP & BALANCED FRAME CARGO LASHING: Unscrew barrel adjuster counter-clockwise (or loosen anchor pinch-bolt, squeeze brake calipers closed with one hand, pull steel inner cable taut with pliers, and re-torque anchor bolt) so lever bottoms out >=15 mm clear of handlebar grip. Lash water jerrycans LOW and symmetric astride rear rack/frame triangle (never hang heavy swinging buckets from handlebars!).",
        ),
        verification_checks=("Front and rear wheel quick-releases/axle nuts firmly locked; both brakes lock wheels cleanly on walk-push test before riding downhill with cargo."),
        hard_stop_boundaries=("NEVER lubricate wheel rims or disc-brake rotors when oiling the chain; walk steep descents if wet rim brakes or heavy water cargo increase stopping distance."),
        keywords=("bicycle", "bicicleta", "bike", "inner tube", "puncture", "furo", "flat tire", "pneu", "chain", "corrente"),
    ),
    AustereFieldManual(
        manual_id="FM-COMM-01",
        pillar="house_protection_hardening",
        domain_id="D24",
        title_en="Civilian Mutual-Aid & Safe Barter Protocol: Neutral Exchange Points, Skill-vs-Stockpile OPSEC & Hygiene Quarantine",
        title_pt="Protocolo Civil de Entreajuda e Permuta Segura (OPSEC): Locais Neutros, Troca de Competências vs Despensa",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="WHO-PFA-2011",
        source_section="Peaceful Community Cooperation, De-Escalation & Resource Security",
        required_tools_ideal=("PMR446 walkie-talkie (Ch 7 scheduled contact)", "Small pre-measured trade pouch (carry ONLY the single trade item!)", "Alcohol/soap handwash + quarantine wipe station"),
        austere_tool_fallbacks=("Trade renewable technical skills & services first — multimeter battery/fuse testing, 1-minute boiled/chlorinated water dosing, axe/knife sharpening, bicycle tire repair, or cold-Voc solar calculations — before trading away irreplaceable family food calories!"),
        step_by_step_procedure=(
            "NEVER INVITE STRANGERS INSIDE YOUR HOME OR REVEAL STOCKPILE DEPTH (OPSEC): Even well-meaning desperate people talk when hungry. Carry ONLY the exact single pre-packaged trade portion (e.g., 100 g salt jar or 1 repaired cable) to a daylight, open-sightline neutral boundary (cul-de-sac entrance or front gate) — never open pantry cupboards or say 'we still have plenty'.",
            "TWO-PERSON DAYLIGHT RULE & PEACEFUL DE-ESCALATION: Conduct exchanges strictly during daylight with one adult standing back in observation holding a PMR446 radio. Keep tone calm, modest, and cooperative ('times are tight for us too, this is the last spare we could set aside'). Prioritize closed-circle mutual aid with known trusted immediate neighbors (sharing cul-de-sac night fire/perimeter watch shifts and elder medical checks).",
            "INFECTIOUS & FOOD-SAFETY QUARANTINE ON BARTERED GOODS: Inspect bartered canned foods strictly for seam dents/bulging lids (reject home-canned low-acid meats/beans of unknown pressure-canner provenance!), quarantine bulk grains 48h to check for weevils/rodent droppings, and wash hands immediately at the outdoor Tippy-Tap before entering your home.",
        ),
        verification_checks=("Zero strangers admitted past exterior gate; zero unverified home-canned low-acid jars accepted; hand hygiene completed before re-entry."),
        hard_stop_boundaries=("NEVER accept unlabeled clear liquids as 'drinking bleach' or loose unblistered mystery pills in barter (fatal poisoning risk!).", "Avoid black-market night rendezvous or rumor-driven long-distance solo treks into unlit urban centers."),
        keywords=("barter", "trade", "troca", "permuta", "opsec", "neighbors", "vizinhos", "mutual aid", "stockpile"),
    ),
    # ==========================================================================
    # 11. AEGIS-M4 PLATFORM SETUP, MULTI-OS (MACOS/LINUX/WINDOWS), LAN & MIGRATION (6)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-AEGIS-01",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Setting Up a New AEGIS-M4 Workstation on Another Computer (macOS, Linux & Windows 10/11 — Online or 100% Air-Gapped USB)",
        title_pt="Como Fazer o Setup e Instalar um Novo AEGIS-M4 noutro Computador (macOS, Linux e Windows 10/11 — Online ou 100% Offline via USB)",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="AEGIS-M4 Official Multi-OS Provisioning & Air-Gapped Bootstrap SOP",
        required_tools_ideal=("Target computer running macOS (Apple Silicon M1-M4 or Intel), Linux (Ubuntu/Debian/Fedora/RPi5), or Windows 10/11 (64-bit)", "Python 3.11, 3.12, or 3.13", "8 GB+ free disk for --compact (6.6 GB) or 35 GB+ for --full (29 GB); 64-128 GB exFAT USB drive for air-gapped setup"),
        austere_tool_fallbacks=("NO APPLE SILICON / LOW RAM FALLBACK (Law 8): On Windows, Linux, Intel Macs, or 4-8 GB RAM laptops where Apple MLX (`mlx-lm`) does not exist, AEGIS-M4 runs 100% natively in Deterministic Reference Mode (`--no-llm` / `-NoLlm` — all 35 calculators, 50 field manuals, 14 fault trees, 11.53M-article encyclopedia & 3D street/SRTM maps work at full speed!), OR connects to a local loopback `127.0.0.1` GGUF engine (`Ollama` on `http://127.0.0.1:11434` or `llama-server` on `http://127.0.0.1:8080`) via `AEGIS_LOCAL_LLM_URL=http://127.0.0.1:11434`."),
        step_by_step_procedure=(
            "CHOOSE STORAGE PROFILE FIRST: `--full` (~29 GB: AEGIS-E4B + AEGIS-12B 4-bit MLX, 3D SRTM + Regional Street PMTiles, 486k SQLite FTS5 Encyclopedia + 39 Kiwix ZIMs = 11.53M+ entries); `--compact` (~6.6 GB: AEGIS-E4B + Maps + 486k FTS5 Encyclopedia); `--core` (~650 MB: Zero-LLM Calculators, 50 Field Manuals, Signed Core & Offline Maps).",
            "MACOS SETUP (Apple Silicon M1-M4 Native MLX or Intel): Install Python 3.12 (`brew install python@3.12 git`), run `git clone https://github.com/GuilhermeBianeck/AEGIS-M4.git && cd AEGIS-M4`, run `./install_full_aegis.sh --compact` (or `--full` / `--country=BR`), and launch offline anytime with `./run_aegis_offline.sh` (opens `http://127.0.0.1:8421`).",
            "LINUX SETUP (Ubuntu / Debian / Mint / Fedora / Raspberry Pi 5): Install Python venv (`sudo apt install -y python3 python3-venv python3-pip git curl`), clone repo, and run `./install_full_aegis.sh --compact` (the installer auto-detects Linux, skips Apple-only MLX wheels, and installs FastAPI + Pint + PyMuPDF + libzim + Maps + 486k Encyclopedia). For local AI on Linux GPU/CPU, start local Ollama/llama.cpp (`ollama serve` with `gemma3:4b`) and launch with `AEGIS_LOCAL_LLM_URL=http://127.0.0.1:11434 ./run_aegis_offline.sh` (or `./run_aegis_offline.sh --no-llm`).",
            "WINDOWS 10 / 11 SETUP (Native PowerShell): Install Python 3.12 from `python.org` (CHECK 'Add Python to PATH'!), open PowerShell in the `AEGIS-M4` folder, and run `powershell -ExecutionPolicy Bypass -File .\\install_aegis_windows.ps1 -Profile compact -Country PT`. Launch offline anytime with `powershell -ExecutionPolicy Bypass -File .\\run_aegis_windows.ps1` (optional local AI: `-LocalLlmUrl http://127.0.0.1:11434`).",
            "100% AIR-GAPPED NEW COMPUTER SETUP (ZERO INTERNET VIA USB WHEELHOUSE): While still on a prepared machine, pre-download OS Python wheels into `dist/wheels_<os>` (`pip download -d dist/wheels_win64 -e \".[ingestion,ui]\"` or `dist/wheels_linux` / `dist/wheels_macos`). Copy the entire `AEGIS-M4` directory onto an `exFAT`-formatted USB/SSD. On the brand-new offline computer, copy `AEGIS-M4` to local SSD, create venv (`python3 -m venv .venv` or `py -3.12 -m venv .venv`), install strictly offline via `pip install --no-index --find-links=dist/wheels_<os> -e \".[ingestion,ui]\"`, verify signatures with `python scripts/verify_pack_integrity.py`, and start AEGIS.",
        ),
        verification_checks=("`python scripts/verify_pack_integrity.py` prints `[INTEGRITY OK]` across all 13 Ed25519 knowledge packs.", "`http://127.0.0.1:8421` opens with `AIR-GAPPED OFFLINE` green badge and zero external network requests."),
        hard_stop_boundaries=("NEVER format cross-platform migration USB drives as FAT32 (4 GB file limit corrupts/blocks Kiwix ZIMs and LLM weights!) or macOS-only APFS when moving to Windows/Linux — always format transfer drives as `exFAT`.", "Law 7 Air-Gap: `AEGIS_LOCAL_LLM_URL` only accepts loopback `127.0.0.1` / `::1` and rejects external IPs."),
        keywords=("aegis", "setup", "instalar", "instalação", "novo computador", "outro computador", "another computer", "new computer", "windows", "linux", "macos", "ubuntu", "powershell", "install", "configurar"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-02",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Migrating & Cloning AEGIS-M4 to Another Computer (exFAT USB/SSD Full Clone + 1-Click Personal Vault, PDFs, Inventory & Maps Transfer)",
        title_pt="Como Migrar ou Clonar o AEGIS-M4 para Outro Computador (Clone Completo USB/SSD exFAT + Exportação 1-Clique de Inventário, PDFs e Mapas)",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Cryptographic Media Migration, SHA-256 Verification & State Restoration",
        required_tools_ideal=("64 GB or 128 GB USB 3.2 Flash Drive / External NVMe SSD formatted as `exFAT`", "Access to source AEGIS UI (`Section 9 -> LAN, Setup & Migration` or terminal)"),
        austere_tool_fallbacks=("If no USB drive is available between two computers, connect them with any standard Ethernet cable (`192.168.77.1` <-> `192.168.77.2`) or Wi-Fi hotspot and transfer the migration archive directly over LAN via browser download (`http://<HOST_IP>:8421/api/system/migration-bundle.tar.gz`) or `scp` / `python3 -m http.server`."),
        step_by_step_procedure=(
            "STEP 1 — EXPORT YOUR PERSONAL STATE & UPLOADED PDFS IN 1 CLICK: On the source computer, open AEGIS-M4 -> **Section 9 (or Topbar `🖧 LAN & Setup`) -> Tab 'Migrate / Clone'** and click **⬇ Export Personal Migration Bundle (`.tar.gz`)** (`GET /api/system/migration-bundle.tar.gz`). This creates a SHA-256-verified archive containing your Survival Inventory, Regional Country/Language Profile, Offline Map Waypoints (GPX), AES-256 Household Memory Notes, Field Journal, and all Uploaded Personal PDFs/Manuals.",
            "STEP 2 — PREPARE AN `exFAT` USB/SSD DRIVE (WORKS ON WINDOWS + LINUX + MACOS): Format the transfer drive as `exFAT` so >4 GB ZIM/model files copy cleanly across all operating systems (macOS: `diskutil eraseDisk ExFAT AEGISUSB GPT diskX`; Linux: `sudo mkfs.exfat -n AEGISUSB /dev/sdX1`; Windows: `format E: /FS:exFAT /V:AEGISUSB /Q`).",
            "STEP 3 — COPY FULL OFFLINE DATA DIRECTORIES (ZERO RE-DOWNLOAD NEEDED): Copy the `AEGIS-M4/` folder to the `exFAT` drive — specifically preserving `dist/seed_pack/`, `dist/knowledge_packs/`, `dist/maps/` (`.pmtiles` + `aegis_dem_tiles.sqlite`), `dist/encyclopedia/aegis_mega_encyclopedia.db`, and `dist/kiwix_zims/*.zim`. Note: do NOT rely on copying `.venv/` across different OSes (a macOS `.venv` contains Mach-O binaries and will not run on Windows/Linux — recreate `.venv` on the target OS!). If moving between two Apple Silicon Macs, also copy `~/.cache/huggingface/hub/models--Ggabc--AEGIS-*` so MLX models work offline immediately.",
            "STEP 4 — RESTORE & VERIFY ON THE NEW COMPUTER: Copy `AEGIS-M4` from USB onto the new computer's internal SSD, run `python scripts/verify_pack_integrity.py` to confirm zero bit-rot across all 13 Ed25519 packs during USB transit, boot AEGIS, and upload your `aegis_personal_migration_*.tar.gz` file in **Tab 'Migrate / Clone' -> ⬆ Import Migration Bundle** (`POST /api/system/migration-import`).",
        ),
        verification_checks=("`scripts/verify_pack_integrity.py` reports 13/13 `[INTEGRITY OK]`; Migration Import returns `MIGRATION_RESTORED_VERIFIED` with matching SHA-256 hashes and restored inventory/PDF/waypoint counts."),
        hard_stop_boundaries=("NEVER run AEGIS heavy SQLite/ZIM databases permanently off a cheap thumb drive if internal SSD space exists (USB flash controllers overheat and corrupt under sustained random reads — copy to internal SSD first).", "NEVER copy `.venv` binaries from macOS to Windows/Linux; always build `.venv` natively on the target OS."),
        keywords=("migrar", "migração", "migrate", "migration", "clonar", "clone", "copiar", "transferir", "backup", "pendrive", "usb", "exfat", "ssd", "outro pc", "mudar de computador", "exportar"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-03",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D16",
        title_en="Hosting AEGIS-M4 on a Local Network (LAN) so Phones, Tablets & Other Computers Connect Offline (iOS, Android, Windows, Linux, macOS)",
        title_pt="Como Hospedar o AEGIS-M4 na Rede Local (LAN) para Outros Dispositivos, Telemóveis e Computadores Acederem Offline",
        safety_class="AMBER",
        time_horizon="5-60 minutes",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Authenticated Local-Area Network Hosting & Role-Based Access Control",
        required_tools_ideal=("Host computer running AEGIS-M4", "Client device with any standard web browser (iPhone Safari, Android Chrome, Windows Edge/Chrome, Linux Firefox, iPad)", "Shared Wi-Fi router, hotspot, or Ethernet LAN"),
        austere_tool_fallbacks=("BATTERY-CRITICAL FALLBACK: If the host laptop battery drops below 20% and cannot stay awake as a 24/7 Wi-Fi server, download `GET /api/plans/phone-companion.html` (`<350 KB` standalone zero-server HTML app) to every family phone via USB/AirDrop/Bluetooth BEFORE shutting the laptop lid!"),
        step_by_step_procedure=(
            "BY DEFAULT AEGIS BINDS STRICTLY TO `127.0.0.1` (LOCALHOST ONLY): To allow other computers, phones, or tablets on your network to connect, you MUST explicitly launch AEGIS with LAN opt-in (`--lan` / `-Lan`), which binds `0.0.0.0:8421` and activates token authentication.",
            "START AEGIS IN LAN HOST MODE (MACOS / LINUX / WINDOWS): On **macOS or Linux**, run `./run_aegis_offline.sh --lan` (or set a memorable custom token: `AEGIS_LAN_TOKEN=casa-segura-2026 ./run_aegis_offline.sh --lan`). On **Windows PowerShell**, run `powershell -ExecutionPolicy Bypass -File .\\run_aegis_windows.ps1 -Lan` (or `-Lan -LanToken casa-segura-2026`). The terminal prints `[AEGIS-M4 LAN OPT-IN] Binding 0.0.0.0:8421 | Required X-AEGIS-LAN-Token: <TOKEN>`.",
            "ALLOW TCP PORT `8421` IN THE HOST OS FIREWALL (IF CLIENTS TIME OUT): **Windows (Admin PowerShell):** `New-NetFirewallRule -DisplayName 'AEGIS-M4 Offline LAN' -Direction Inbound -Protocol TCP -LocalPort 8421 -Profile Private -Action Allow`. **Linux (UFW):** `sudo ufw allow from 192.168.0.0/16 to any port 8421 proto tcp`. **macOS:** click *Allow* on the macOS Firewall prompt or run `sudo /usr/libexec/ApplicationFirewall/socketfilterfw --unblockapp $(pwd)/.venv/bin/python`.",
            "CONNECT FROM ANY PHONE, TABLET OR OTHER COMPUTER: Open **Section 9 -> 🖧 LAN & Setup** on the host computer to view its detected LAN IP (e.g., `http://192.168.1.50:8421`) and **Scannable Offline Pairing QR Code**. Either: (a) scan the QR code with any phone camera (auto-authenticates via `?lan_token=...` into an `HttpOnly` session cookie!), OR (b) type `http://<HOST_IP>:8421` in any browser on Windows/Linux/macOS/Android/iOS and paste the LAN Access Token into the **Offline LAN Pairing Screen**.",
            "READ-ONLY SAFETY BOUNDARY FOR LAN CLIENTS: Authenticated LAN browsers get full read/query access to Emergency Guides, Ask AEGIS, all 35 Calculators, 11.53M-article Library, 50 Field Manuals, and Offline Street/3D Maps, while destructive edits (deleting household inventory, wiping encrypted memory, uploading packages, or running system updates) are automatically blocked (`403`) unless `X-AEGIS-LAN-Role: admin` is presented.",
        ),
        verification_checks=("Client phone/computer opens `http://<HOST_IP>:8421`, completes token/QR pairing, loads street maps & calculators offline, and receives `403` if attempting unauthorized inventory deletion."),
        hard_stop_boundaries=("NEVER port-forward port `8421` on an internet-facing public WAN router without a VPN (such as WireGuard/Tailscale) or TLS reverse proxy — `--lan` is engineered specifically for private offline home/shelter subnets (`192.168.x.x`, `10.x.x.x`, `172.16-31.x.x`)."),
        keywords=("lan", "rede local", "outro dispositivo", "telemóvel", "celular", "phone", "tablet", "acessar", "aceder", "hospedar", "host", "conectar", "connect", "qr code", "token", "8421", "firewall", "rede"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-04",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D16",
        title_en="Creating a Brand-New Zero-Internet Local Network (Offline LAN) From Scratch (12V Router, Direct Ethernet Static IP & Wi-Fi Hotspot on Windows/Linux/macOS)",
        title_pt="Como Configurar uma Nova Rede LAN Sem Internet do Zero para Ligar Computadores e Telemóveis (Windows, Linux, macOS, Cabo Ethernet e Router 12V)",
        safety_class="GREEN",
        time_horizon="5-60 minutes",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Austere Local IP Networking Without Upstream ISP Infrastructure",
        required_tools_ideal=("Either: (A) any spare home Wi-Fi router + 12V battery, (B) a single Cat5e/Cat6 Ethernet cable (+ USB-C Ethernet dongle if MacBook), or (C) built-in laptop/smartphone Wi-Fi radio"),
        austere_tool_fallbacks=("ZERO-ROUTER, ZERO-WIFI FALLBACK: A single Cat5e/Cat6 Ethernet cable plugged directly between two computers (Mac-to-Windows, Linux-to-Windows, Mac-to-Linux — modern Gigabit ports have Auto-MDIX so NO special crossover cable is needed!) creates an instant 1 Gbps air-gapped network in 30 seconds using static IPs `192.168.77.1` and `192.168.77.2`!"),
        step_by_step_procedure=(
            "OPTION A — UNPLUGGED HOME WI-FI ROUTER ON 12V BATTERY (EASIEST FOR 3–30 PHONES & PCS): Unplug the dead ISP/fiber WAN cable. Power the Wi-Fi router directly from a 12V LiFePO4/car battery via a fused `5.5x2.1 mm` barrel lead (check router label: 90% of routers are `12V DC, 1.0–1.5A` = only ~10W, avoiding 230V/120V inverter waste!). The router's built-in DHCP server automatically assigns `192.168.1.x` IPs to all phones and laptops. Note: on iOS/Android, tap **'Keep Trying Wi-Fi / Stay Connected Without Internet'** when the phone warns that the Wi-Fi has no internet!",
            "OPTION B — DIRECT ETHERNET CABLE PC-TO-PC OR VIA UNMANAGED SWITCH (NO ROUTER / NO DHCP -> STATIC IP `192.168.77.x/24`): Plug Ethernet cable between Host Computer (`192.168.77.1`) and Client Computer (`192.168.77.2`, Subnet Mask `255.255.255.0`, Gateway BLANK): • **macOS:** `sudo ipconfig set en0 MANUAL 192.168.77.1 255.255.255.0` (or System Settings → Network → Ethernet → Configure IPv4: Manually). • **Linux:** `sudo ip addr flush dev eth0 && sudo ip addr add 192.168.77.1/24 dev eth0 && sudo ip link set eth0 up`. • **Windows 10/11 (Admin PowerShell):** `New-NetIPAddress -InterfaceAlias 'Ethernet' -IPAddress 192.168.77.2 -PrefixLength 24` (or `Win+R` → `ncpa.cpl` → Ethernet → IPv4 → `192.168.77.2` / `255.255.255.0`). Start `./run_aegis_offline.sh --lan` on Host and open `http://192.168.77.1:8421` on Client!",
            "OPTION C — LAPTOP AS STANDALONE WI-FI HOTSPOT WITHOUT ROUTER OR INTERNET: • **Linux (Best native offline AP):** `nmcli device wifi hotspot ifname wlan0 ssid 'AEGIS-LAN' password 'aegis-offline'` -> Linux starts `dnsmasq` DHCP at `10.42.0.1`; phones connect to `AEGIS-LAN` and open `http://10.42.0.1:8421`! • **Windows 10/11 Offline Hotspot Quirk & Fix:** Windows disables the *Mobile Hotspot* button when no adapter has link — fix by running `hdwwiz.exe` once to add **Microsoft KM-TEST Loopback Adapter** (set IPv4 `192.168.77.1`), then turn ON *Settings → Network → Mobile Hotspot* (Windows assigns `192.168.137.1`; phones open `http://192.168.137.1:8421`). • **macOS:** assign static IP `192.168.77.1` to *Thunderbolt Bridge* or Ethernet, enable *System Settings → General → Sharing → Internet Sharing* (Share from `Thunderbolt Bridge` to `Wi-Fi`), and clients open `http://192.168.2.1:8421`.",
            "OPTION D — SMARTPHONE HOTSPOT AS POCKET ROUTER OR DIRECT USB-C BRIDGE: Turn on *Personal Hotspot* on an Android/iPhone (even with mobile data off / zero signal, Android creates a local `192.168.43.x` or `192.168.x.x` Wi-Fi LAN between all connected laptops and phones!), run `ipconfig` / `ifconfig` on the AEGIS host to read its assigned IP, and open `http://<HOST_IP>:8421` on every device.",
        ),
        verification_checks=("`ping 192.168.77.1` (or host hotspot IP `10.42.0.1` / `192.168.137.1` / `192.168.2.1`) responds in <5 ms with zero internet; mobile phones have 'Stay connected without internet' confirmed and disable cellular-data auto-switching while browsing `http://<HOST_IP>:8421`."),
        hard_stop_boundaries=("VERIFY ROUTER BARREL POLARITY & VOLTAGE FIRST before wiring to a 12V battery: confirm router nameplate states `12V DC` center-positive `( - (o+ )` (some compact fiber ONTs/routers use `5V` or `9V` — feeding 12.8V LiFePO4 directly into a 5V router burns its regulator immediately!).", "Always leave **Default Gateway BLANK** on static-IP offline interfaces so the OS does not route traffic away from an active interface."),
        keywords=("nova lan", "new lan", "criar rede", "sem internet", "hotspot", "ad-hoc", "cabo ethernet", "ip estático", "static ip", "router 12v", "roteador", "nmcli", "powershell", "configurar rede", "conectar dispositivos"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-05",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Offline Air-Gapped AEGIS Updates (Signed USB Packs & Git Bundles), Rollback & Corrupt-Database Recovery",
        title_pt="Atualização Offline do AEGIS via USB Assinado (Ed25519 / Git Bundle), Rollback em 1 Clique e Recuperação de Base de Dados",
        safety_class="GREEN",
        time_horizon="3-30 days",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Signed Supply-Chain Updates, Anti-Rollback Epochs & SQLite Integrity Recovery",
        required_tools_ideal=("USB flash drive (`exFAT`) carrying signed `.tar.gz` pack or `.bundle`", "Ed25519 public key (`security/trusted_pack_pubkey.pem`)"),
        austere_tool_fallbacks=("EVEN IF SQLITE OR AI STACK FAILS COMPLETELY (Law 8): Run `./run_aegis_offline.sh --emergency` (or `.\run_aegis_windows.ps1 -Emergency`) to boot the Zero-LLM Emergency Engine in <9 ms using only 18 MB RAM, and keep printed copies of `/api/plans/printable` + smartphone `phone-companion.html`."),
        step_by_step_procedure=(
            "ONLINE / PRE-CRISIS REPOSITORY UPDATER WITH FAITHFUL RELEASE NOTES: Click the `v9.x` version pill in the top bar (or **Section 10 -> Check for Updates**). AEGIS compares local HEAD against `origin/main` & `RELEASE_NOTES.json`, displays exact bilingual release notes + changed files, performs a fast-forward update preserving all user databases/PDFs/maps, re-verifies all 13 Ed25519 signatures, and supports **1-Click Rollback** (`↩ Rollback Last Update`).",
            "AIR-GAPPED CODE UPDATE BETWEEN COMPUTERS VIA `git bundle` ON USB: On any computer that received an update, package the entire Git history into a single offline file: `git bundle create /Volumes/AEGISUSB/aegis_repo_update.bundle main`. Plug the USB into the air-gapped computer and run `git pull /Volumes/AEGISUSB/aegis_repo_update.bundle main && python scripts/verify_pack_integrity.py`!",
            "INSTALLING SIGNED OFFLINE KNOWLEDGE PACKS (`.tar.gz`): Open **Section 10 -> 📦 Install Signed Offline Pack (`.tar.gz`)**. The updater verifies SHA-256 digests, checks the Ed25519 cryptographic signature against `trusted_pack_pubkey.pem`, blocks revoked/downgraded security epochs, and extracts atomically.",
            "DATABASE CORRUPTION RECOVERY AFTER SUDDEN POWER LOSS: If a sudden power cut damages `aegis_user_state.db`, run `sqlite3 dist/tmp/aegis_user_state.db \".recover\" | sqlite3 dist/tmp/aegis_user_state_recovered.db`, verify `dist/seed_pack/aegis_seed_corpus.db` against its Ed25519 manifest (`python scripts/verify_pack_integrity.py`), and re-import your latest `aegis_personal_migration_*.tar.gz` backup.",
        ),
        verification_checks=("`make verify-integrity` and `make verify-release-notes` both pass with zero hash mismatches."),
        hard_stop_boundaries=("NEVER bypass Ed25519 signature verification or import unsigned executable scripts from untrusted found USB sticks (malware / poisoned survival instruction risk — Law 9.2)."),
        keywords=("update", "atualizar", "atualização", "updater", "usb pack", "git bundle", "rollback", "recovery", "recuperar", "corrompido", "ed25519", "release notes"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-06",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D16",
        title_en="Integrated Field Communications Architecture: Linking AEGIS LAN, Zero-Battery Phone HTML, USB LoRa Meshtastic & PMR446/FRS Radio",
        title_pt="Arquitetura Integrada de Comunicações de Campo: Ligar LAN AEGIS, App HTML Zero-Bateria, LoRa Meshtastic USB e Rádio PMR446/VHF",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="ANACOM-PT-RADIO-2024",
        source_section="Layered Local Digital + RF Mesh Sitrep Architecture",
        required_tools_ideal=("AEGIS host computer", "Family smartphones (`phone-companion.html`)", "Optional USB-C Meshtastic LoRa transceiver (`EU868` / `US915`)", "PMR446 (EU) / FRS (US/BR) handheld radios"),
        austere_tool_fallbacks=("NO LORA HARDWARE / NO ROUTER FALLBACK: Combine scheduled 3-minute top-of-the-hour PMR446 Channel 7 (`446.08125 MHz`) voice check-ins (consumes 90% less battery than continuous monitoring!) with the `<350 KB` standalone `aegis_phone_companion.html` copied to every family phone."),
        step_by_step_procedure=(
            "TIER 1 — ZERO-BATTERY SMARTPHONE COMPANION (`<350 KB` OFFLINE HTML): Download `GET /api/plans/phone-companion.html` onto every household phone via LAN QR, AirDrop, or USB cable. Each phone now carries an interactive ORS/bleach/ration calculator, 72h stabilization checklist, national AM/LW emergency broadcast frequencies, and pinned survival manuals that run in Safari/Chrome with **0% host laptop power**.",
            "TIER 2 — HOUSEHOLD / SHELTER WI-FI OR ETHERNET AEGIS LAN (`0–100 m` HIGH-BANDWIDTH): Power up the AEGIS host laptop + 12V router during planned daily windows (e.g., 08:30–09:30 and 19:00–20:00) with `./run_aegis_offline.sh --lan` so neighbors/family query the 11.53M-article library, street detour maps, and 35 engineering calculators.",
            "TIER 3 — USB SERIAL LORA MESHTASTIC BRIDGE (`1–15+ km` TEXT SITREPS AT <0.5W, ZERO TCP/INTERNET): Plug a Meshtastic LoRa node (`869.525 MHz EU_868` in PT/EU; `915 MHz` in US/AU/BR) into the AEGIS computer via USB data cable (appears as `/dev/cu.usbmodem*` or `/dev/cu.SLAB_USBtoUART` on macOS, `/dev/ttyACM0` or `/dev/ttyUSB0` on Linux — add user via `sudo usermod -aG dialout $USER`, and `COM3+` on Windows). AEGIS's `/api/comms/usb-status` & `/api/comms/usb-sitrep` auto-detect the serial port and transmit/spool structured SITREPs without using any IP network.",
            "TIER 4 — VOICE RADIO & NATIONAL AM/LW BROADCAST SCHEDULE (`5–500+ km`): Maintain scheduled 3-minute top-of-the-hour listening windows on license-exempt PMR446 Ch 7 (`446.08125 MHz` PT/EU) or FRS Ch 1 (`462.5625 MHz` US/BR), and monitor national AM/FM civil-protection broadcasts (`Antena 1`, `NOAA WX`, `Rádio Nacional`, `BBC R4 198 kHz LW`) at 08:00, 12:00, and 20:00.",
        ),
        verification_checks=("Every household smartphone opens `aegis_phone_companion.html` in Airplane Mode; USB serial port enumerates cleanly; scheduled radio watch times posted at shelter."),
        hard_stop_boundaries=("NEVER assume any PMR446, FRS, or LoRa transmission reaches official `112`/`911`/`192` dispatchers unless an official relay explicitly confirms reception (Law 16).", "Use a real USB DATA cable (not a charge-only 2-wire power bank cable!) when connecting Meshtastic LoRa nodes to macOS/Linux/Windows."),
        keywords=("comunicações", "communications", "conexões", "connections", "lora", "meshtastic", "usb", "serial", "phone companion", "telemóvel", "pmr446", "sitrep", "rede de emergência"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-07",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Deep Windows 10 & Windows 11 Setup & Debugging Runbook (PowerShell Policy, Store Python Hijack, MAX_PATH, Defender Locks & Private LAN)",
        title_pt="Guia Completo de Setup e Debug no Windows 10 e Windows 11 (PowerShell ExecutionPolicy, Python da Store, MAX_PATH, Firewall e WinError 32)",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Windows NT PowerShell Provisioning, ABI Wheel Resolution & Host Firewall Diagnostics",
        required_tools_ideal=("Windows 10 (21H2+) or Windows 11 (64-bit x64 or ARM64)", "Official Python 3.12 x64 installer (`python-3.12.x-amd64.exe` from `python.org` saved offline on USB)", "Windows PowerShell 5.1 or PowerShell 7 (`pwsh`)"),
        austere_tool_fallbacks=("NO ADMIN RIGHTS ON BORROWED WINDOWS PC FALLBACK: Install Python 3.12 per-user ('Customize installation -> Install for current user only'), run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` (requires zero Administrator elevation!), and bind localhost `127.0.0.1:8421` without touching Windows Defender Firewall."),
        step_by_step_procedure=(
            "FIX 1 — MICROSOFT STORE `python.exe` STUB ALIAS HIJACK (`'Python was not found; run without arguments to install from Microsoft Store'`): Even after installing real Python, Windows 10/11 intercepts `python` and `python3` with empty 0-byte Store stubs in `%LOCALAPPDATA%\\Microsoft\\WindowsApps`. Open **Settings → Apps → Advanced app settings → App execution aliases** and toggle **OFF** both `App Installer (python.exe)` and `App Installer (python3.exe)`. Verify in PowerShell with `py -3.12 --version` and `where.exe python`.",
            "FIX 2 — POWERSHELL SCRIPT BLOCKED (`PSSecurityException: ... cannot be loaded because running scripts is disabled`): Run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned -Force` once, OR invoke every script explicitly via `powershell -ExecutionPolicy Bypass -File .\\install_aegis_windows.ps1 -Profile compact`. If SmartScreen/MOTW blocks scripts copied from USB/ZIP, run `Get-ChildItem -Recurse . | Unblock-File` inside `AEGIS-M4`.",
            "FIX 3 — `pip install` FAILS WITH `Microsoft Visual C++ 14.0 or greater is required` (`pydantic-core` / `pymupdf` / `libzim`): This happens when accidentally running bleeding-edge Python (e.g. 3.14 alpha) or 32-bit x86 Python where precompiled `win_amd64` wheels do not exist, forcing `pip` to compile Rust/C++ from source! Always use **64-bit Python 3.11 or 3.12** (`py -3.12 -c \"import struct; print(struct.calcsize('P')*8)\"` MUST print `64`) and force binary wheels offline via `.\\.venv\\Scripts\\pip.exe install --only-binary=:all: --no-index --find-links=dist\\wheels_win64 -e \".[ingestion,ui]\"`.",
            "FIX 4 — WINDOWS 260-CHAR `MAX_PATH` & DEFENDER `WinError 32` SQLITE FILE LOCKS: Deep HuggingFace cache paths or nested Desktop folders break Windows' legacy 260-char path limit. Place AEGIS near the drive root (`C:\\AEGIS-M4`) AND enable Long Paths in Admin PowerShell: `New-ItemProperty -Path 'HKLM:\\SYSTEM\\CurrentControlSet\\Control\\FileSystem' -Name 'LongPathsEnabled' -Value 1 -PropertyType DWORD -Force`. If Windows Defender Real-Time Scanning or Controlled Folder Access throws `PermissionError: [WinError 32]` on `aegis_user_state.db-wal`, add `C:\\AEGIS-M4\\dist\\tmp` to Defender folder exclusions.",
            "FIX 5 — PORT `8421` ALREADY IN USE (`[Errno 10048]`) OR LAN BLOCKED BY `Public` NETWORK PROFILE: Find and kill orphan processes holding port `8421` via `Get-NetTCPConnection -LocalPort 8421 | Select-Object OwningProcess` -> `Stop-Process -Id <PID> -Force` (or pass `-Port 8422`). Critical LAN catch: Windows automatically marks routers **without internet** as `Public` networks, blocking `Private`-only firewall rules! Switch the offline Wi-Fi/Ethernet profile to `Private` in Admin PowerShell: `Get-NetConnectionProfile | Set-NetConnectionProfile -NetworkCategory Private`, then run `New-NetFirewallRule -DisplayName 'AEGIS-M4 Offline LAN' -Direction Inbound -Protocol TCP -LocalPort 8421 -Profile Private -Action Allow`.",
        ),
        verification_checks=("`py -3.12 -c \"import struct, fitz, libzim; print(struct.calcsize('P')*8, 'OK')\"` prints `64 OK`.", "`Get-NetConnectionProfile` shows `NetworkCategory : Private` on the offline LAN interface and `Test-NetConnection 127.0.0.1 -Port 8421` returns `TcpTestSucceeded : True`."),
        hard_stop_boundaries=("NEVER open TCP port `8421` on `-Profile Public` when connected to untrusted hotel, airport, or municipal public Wi-Fi hotspots — restrict firewall rules strictly to `-Profile Private` home/shelter networks.", "NEVER install 32-bit (`win32`) Python on 64-bit Windows: `libzim` and >2 GB memory maps require 64-bit address space."),
        keywords=("windows", "windows 10", "windows 11", "powershell", "executionpolicy", "pssecurityexception", "winerror", "microsoft store python", "visual c++", "max_path", "defender", "errno 10048", "private network", "debug windows", "erro windows"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-08",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Deep Linux Setup & Debugging Runbook (Ubuntu, Debian, Mint, Fedora/SELinux, Arch — PEP 668, tmpfs Overflow, firewalld/UFW & ModemManager)",
        title_pt="Guia Completo de Setup e Debug no Linux (Ubuntu, Debian, Fedora/SELinux, Arch — Erro PEP 668, /tmp Cheio, UFW/firewalld e Porta USB Serial)",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="POSIX Linux Distribution Package Dependencies, Netfilter & Serial Device Permissions",
        required_tools_ideal=("Ubuntu 22.04/24.04 LTS, Debian 12, Linux Mint 21/22, Fedora 39-41, or Arch Linux (`x86_64` or `aarch64`)", "Python 3.11–3.13 + `venv` + `libstdc++6`"),
        austere_tool_fallbacks=("NO `sudo` / ROOT ACCESS ON LINUX WORKSTATION FALLBACK: If `python3-venv` is missing and you lack `sudo`, extract a standalone portable `python-build-standalone` tarball (`cpython-3.12-x86_64-unknown-linux-gnu-install_only.tar.gz`) directly into `$HOME/python312` and run `$HOME/python312/bin/python3 -m venv .venv` in user-space!"),
        step_by_step_procedure=(
            "FIX 1 — PEP 668 `error: externally-managed-environment` & MISSING `ensurepip` ON DEBIAN / UBUNTU 24.04: Modern Linux distros block `pip install` against system `/usr/bin/python3` ( NEVER pass `--break-system-packages`!). Install `venv` support cleanly: • **Ubuntu/Debian/Mint:** `sudo apt update && sudo apt install -y python3 python3-venv python3-pip libgl1 libglib2.0-0 curl git` • **Fedora/RHEL:** `sudo dnf install -y python3 python3-pip mesa-libGL glib2 curl git` • **Arch:** `sudo pacman -S python python-pip git curl`. Then ALWAYS create `.venv` (`python3 -m venv .venv`) and invoke `.venv/bin/pip` and `.venv/bin/python`.",
            "FIX 2 — `OSError: [Errno 28] No space left on device` DURING LARGE ZIM / WHEEL / MODEL UNPACK EVEN WITH 100 GB FREE SSD: Many Linux distros (Fedora, Arch, Debian) mount `/tmp` in RAM (`tmpfs`, capped at 50% of RAM = 4–8 GB!). Unpacking a 6 GB ZIM or wheel bundle overflows `/tmp` in RAM even when `/` has 200 GB free. Fix immediately by redirecting temp storage to your SSD before installing: `mkdir -p ~/AEGIS-M4/dist/tmp && export TMPDIR=~/AEGIS-M4/dist/tmp`.",
            "FIX 3 — FIREWALL & SELINUX BLOCKING LAN CLIENTS (`ufw` vs `firewalld` vs `nftables`): • **Ubuntu/Mint (UFW):** `sudo ufw allow from 192.168.0.0/16 to any port 8421 proto tcp && sudo ufw allow from 10.0.0.0/8 to any port 8421 proto tcp`. • **Fedora/RHEL/Rocky (`firewalld`):** `sudo firewall-cmd --permanent --add-rich-rule='rule family=\"ipv4\" source address=\"192.168.0.0/16\" port protocol=\"tcp\" port=\"8421\" accept' && sudo firewall-cmd --reload`. Verify active listener with `ss -tulpn | grep 8421` (must show `0.0.0.0:8421`, NOT `127.0.0.1:8421`).",
            "FIX 4 — USB SERIAL LORA / GPS / OBD-II `PermissionError: [Errno 13] '/dev/ttyACM0'` & `ModemManager` HIJACK: On Linux, non-root users cannot open `/dev/ttyACM0` or `/dev/ttyUSB0` AND `ModemManager` blasts Hayes `AT` commands into newly plugged ESP32/nRF52 Meshtastic & GPS boards for 20 seconds, corrupting serial frames! Fix both permanently: `sudo usermod -aG dialout $USER` (Arch: `uucp`), log out/in (or run `newgrp dialout`), and stop `ModemManager` from probing non-cellular modems via `sudo systemctl disable --now ModemManager`.",
            "FIX 5 — `exFAT` USB MOUNT PERMISSIONS & EXECUTABLE SCRIPTS (`Permission denied` on `./run_aegis_offline.sh`): Linux often mounts `exFAT` drives with `noexec` so `.sh` scripts cannot execute directly off USB. Always copy `AEGIS-M4` onto your internal `ext4`/`btrfs`/`xfs` SSD (`rsync -av /media/$USER/AEGISUSB/AEGIS-M4/ ~/AEGIS-M4/`), run `chmod +x ~/AEGIS-M4/*.sh ~/AEGIS-M4/scripts/*.py`, or invoke via `bash run_aegis_offline.sh`.",
        ),
        verification_checks=("`ss -tulpn | grep 8421` confirms `0.0.0.0:8421` in LAN mode; `id -nG` includes `dialout`; `df -h $TMPDIR` shows SSD backing (>15 GB free) rather than `tmpfs`."),
        hard_stop_boundaries=("NEVER run AEGIS-M4 (`uvicorn`) as `root` (`sudo ./run_aegis_offline.sh`) — port `8421` is unprivileged (`>1024`), and running web servers as `root` breaks `.venv` file ownership and violates least-privilege containment."),
        keywords=("linux", "ubuntu", "debian", "fedora", "arch", "mint", "externally-managed-environment", "pep 668", "python3-venv", "errno 28", "tmpfs", "firewalld", "ufw", "selinux", "ttyacm0", "ttyusb0", "dialout", "modemmanager", "noexec", "debug linux"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-09",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Deep macOS (Apple Silicon M1–M4 & Intel) Setup & Debugging Runbook (Rosetta x86_64 Trap, Gatekeeper xattr, Sequoia Local Network & Metal RAM)",
        title_pt="Guia Completo de Setup e Debug no macOS (Apple Silicon M1–M4 e Intel — Erro Rosetta x86_64 no MLX, Gatekeeper xattr, Rede Local Sequoia e RAM)",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Darwin ARM64 Metal MLX Validation, Quarantine Attributes & Unified Memory Management",
        required_tools_ideal=("MacBook Air/Pro, Mac Mini, or iMac (Apple Silicon M1/M2/M3/M4 8–64 GB Unified Memory, or Intel x86_64)", "macOS Ventura 13+, Sonoma 14+, or Sequoia 15+", "Native `arm64` Python 3.12"),
        austere_tool_fallbacks=("INTEL MAC OR 8 GB RAM MACBOOK AIR FALLBACK: On Intel `x86_64` Macs (no Apple Silicon Metal MLX) or 8 GB M1/M2 MacBooks under heavy memory pressure, run `./run_aegis_offline.sh --no-llm` (`<250 MB RAM`!) or select `ECONOMY` profile (`lfm2.5-1.2b-mlx-4bit` / `AEGIS-E4B` at `<3.2 GB RAM`) instead of 12B `FULL` mode."),
        step_by_step_procedure=(
            "FIX 1 — THE #1 APPLE SILICON MLX FAILURE: ACCIDENTAL ROSETTA `x86_64` TERMINAL / HOMEBREW (`ERROR: No matching distribution found for mlx`): If you migrated your Mac from an older Intel Mac via Time Machine, Terminal or `/usr/local/bin/brew` may silently run under Rosetta 2 `x86_64`, where `mlx` does NOT exist! Test immediately: `uname -m` and `.venv/bin/python -c \"import platform; print(platform.machine())\"`. BOTH MUST print `arm64`! If either prints `x86_64`, launch native silicon shell via `env /usr/bin/arch -arm64 /bin/zsh`, install Apple Silicon Homebrew in `/opt/homebrew`, delete `.venv`, and rebuild `.venv` with `/opt/homebrew/bin/python3.12 -m venv .venv`.",
            "FIX 2 — GATEKEEPER QUARANTINE BLOCKS AFTER AIRDROP OR USB COPY (`'*.so / *.dylib cannot be opened because the developer cannot be verified'`): macOS tags files copied from external drives, AirDrop, or browser downloads with `com.apple.quarantine`. Strip quarantine flags recursively across the offline bundle in 1 second: `xattr -cr ~/AEGIS-M4`.",
            "FIX 3 — macOS SEQUOIA (15+) 'LOCAL NETWORK PRIVACY' & APPLICATION FIREWALL BLOCKING LAN PHONES: Starting in macOS Sequoia 15, macOS blocks incoming/peer LAN sockets per-app even when `socketfilterfw` is open! Open **System Settings → Privacy & Security → Local Network** and toggle **ON** your Terminal app (`Terminal`, `iTerm2`, `Warp`, or `Python`). Also unblock the venv binary in the macOS Application Firewall: `sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add $(pwd)/.venv/bin/python && sudo /usr/libexec/ApplicationFirewall/socketfilterfw --unblockapp $(pwd)/.venv/bin/python`.",
            "FIX 4 — UNIFIED MEMORY SWAP THRASHING OR METAL WIRED-MEMORY OOM (`[METAL] Command buffer execution failed / Insufficient Memory`): Check real physical memory pressure via `memory_pressure` (target `System-wide memory free percentage > 20%`) and check Section 10 `System Health`. Never keep heavy external apps (Docker Desktop VM taking 4–8 GB, 60 Chrome tabs, Xcode) open while running `AEGIS-12B` (`~7.4 GB`) on a 16 GB Mac. On 16 GB M4 Macs, `AEGIS-E4B` (`ECONOMY` profile, `~3.1 GB`, `28–42 tok/s`) leaves >9 GB free with zero swap delta; use `AEGIS-12B` (`FULL`) when other apps are closed.",
            "FIX 5 — MISSING COMMAND LINE TOOLS (`xcrun: error: invalid active developer path` AFTER macOS UPDATE): A minor macOS point update invalidates `git` and compiler shims until Command Line Tools are re-linked. Before going off-grid, keep the offline `Command_Line_Tools_for_Xcode.dmg` installer archived on your `exFAT` rescue SSD alongside `AEGIS-M4`!",
        ),
        verification_checks=("`.venv/bin/python -c \"import platform, mlx.core as mx; print(platform.machine(), mx.default_device())\"` outputs `arm64 Device(gpu, 0)` on Apple Silicon.", "`xattr -l ~/AEGIS-M4/run_aegis_offline.sh` shows zero `com.apple.quarantine` attributes."),
        hard_stop_boundaries=("NEVER block macOS cooling vents (e.g., running heavy MLX batch indexing inside a closed padded backpack/pelican case!) — sustained thermal throttling above 100°C degrades lithium-polymer battery cells permanently."),
        keywords=("macos", "macbook", "apple silicon", "m1", "m2", "m3", "m4", "intel mac", "rosetta", "x86_64", "arm64", "gatekeeper", "xattr", "quarantine", "sequoia", "socketfilterfw", "metal", "mlx", "swap", "unified memory", "xcrun", "debug mac"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-10",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Local AI Inference Setup & Debugging Across All Hardware (Apple MLX, NVIDIA CUDA, AMD ROCm/Vulkan & CPU via Offline Ollama / llama.cpp GGUF)",
        title_pt="Setup e Debug dos Modelos de IA Local em Qualquer Hardware (Apple MLX, Placas NVIDIA/AMD e CPU no Windows/Linux via Ollama e llama.cpp GGUF)",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Air-Gapped Local LLM Inference, Offline Weight Caching & Loopback Bridge Architecture",
        required_tools_ideal=("Either Apple Silicon M1–M4 (`mlx-lm` / `mlx-vlm` 4-bit) OR Windows/Linux PC with `Ollama` or `llama.cpp` (`llama-server`) + local `.gguf` checkpoint"),
        austere_tool_fallbacks=("100% ZERO-AI HARDWARE SURVIVAL GUARANTEE (Law 8): If the LLM crashes, weights are missing, or RAM is `<4 GB`, switch the UI Profile dropdown to **`REFERENCE (Zero-LLM)`** or boot with `--no-llm` / `-NoLlm`. Every Emergency Guide, all 35 Deterministic Calculators, all 68 Field Manuals, all 14 Fault Trees, the 11.53M-article Mega Library, and 3D Street/SRTM Maps work deterministically without any AI model!"),
        step_by_step_procedure=(
            "VERIFY APPLE SILICON MLX OFFLINE CACHE (`AEGIS-E4B`, `AEGIS-12B`, `MedGemma-2-E4B`): MLX loads weights from `~/.cache/huggingface/hub/` (`models--Ggabc--AEGIS-Gemma4-E4B-4bit-mlx`, `models--Ggabc--AEGIS-Gemma4-12B-4bit-mlx`, `models--nativ-community--medgemma-2-E4B-it-4bit`). Check offline cache completeness BEFORE an outage by disabling Wi-Fi and running: `HF_HUB_OFFLINE=1 .venv/bin/python -c \"from edge_runtime.inference.mlx_engine import MLXLocalEngine; e=MLXLocalEngine(); print(e.registry.list_models())\"`. If a download was interrupted (`SafetensorError: MetadataIncompleteBuffer`), delete the incomplete `blobs/*.incomplete` file and re-run `./install_full_aegis.sh --compact` (or copy the verified `models--*` folder from USB).",
            "WINDOWS & LINUX LOCAL AI SETUP VIA `Ollama` (NVIDIA CUDA / AMD ROCm / CPU — 100% OFFLINE): Install Ollama (`OllamaSetup.exe` on Windows or `ollama-linux-amd64.tgz` on Linux). To import a `.gguf` file on an air-gapped computer with ZERO internet, place `gemma-4b-q4_k_m.gguf` on disk, create a 2-line text file named `Modelfile` containing `FROM ./gemma-4b-q4_k_m.gguf` and `PARAMETER temperature 0`, and run `ollama create aegis-local -f Modelfile`. Start `ollama serve` (binds `127.0.0.1:11434`).",
            "WINDOWS & LINUX PORTABLE SINGLE-BINARY SETUP VIA `llama.cpp` (`llama-server` — ZERO INSTALLER REQUIRED!): Download the single portable `llama-bXXXX-bin-win-cuda` / `win-vulkan` / `ubuntu-x64` zip onto your `exFAT` USB. Run directly from terminal with zero installation: `llama-server -m gemma-4b-q4_k_m.gguf --host 127.0.0.1 --port 8080 -c 8192 -ngl 99` (drop `-ngl 99` to `-ngl 0` for pure-CPU laptops!).",
            "CONNECT AEGIS TO YOUR LOCAL GGUF SERVER (`AEGIS_LOCAL_LLM_URL`): Launch AEGIS pointing strictly at `127.0.0.1`: • **Linux/macOS:** `AEGIS_LOCAL_LLM_URL=http://127.0.0.1:11434 AEGIS_LOCAL_LLM_MODEL=aegis-local ./run_aegis_offline.sh` (or `:8080` for `llama-server`). • **Windows PowerShell:** `powershell -ExecutionPolicy Bypass -File .\\run_aegis_windows.ps1 -LocalLlmUrl http://127.0.0.1:11434 -LocalLlmModel aegis-local`. AEGIS routes synthesis through your local GPU/CPU while keeping 100% of `SafetyTriageEngine`, `NLCalculatorAutoRouter`, and `CitationFirewall` enforced!",
            "DEBUGGING SLOW GENERATION (`<2 tok/s`), TRUNCATED ANSWERS OR `[DEGRADED TO REFERENCE MODE]`: If AEGIS prints `[DEGRADED TO REFERENCE MODE: ...]`, inspect the exact exception banner: (a) `Connection refused 127.0.0.1:11434` -> `ollama serve` or `llama-server` is not running; (b) `<2 tok/s` on a 12B model -> model exceeded GPU VRAM and spilled onto slow DDR4 CPU RAM -> switch down to a 4-bit `4B` (`~2.8 GB`) or `1.2B` (`~0.9 GB`) checkpoint and cap context `-c 4096`.",
        ),
        verification_checks=("`curl -s http://127.0.0.1:11434/api/tags` (Ollama) or `curl -s http://127.0.0.1:8080/health` (`llama-server`) returns HTTP 200 locally with Wi-Fi OFF.", "Ask AEGIS reasoning trace shows `MLXLocalEngine` token/s metrics and `[SAFETY: ... | EVIDENCE-GROUNDED]` citations."),
        hard_stop_boundaries=("Law 7 Air-Gap Firewall: `MLXLocalEngine` hard-rejects any `AEGIS_LOCAL_LLM_URL` whose hostname is not `127.0.0.1`, `localhost`, or `::1` — never point AEGIS at cloud APIs or unencrypted remote inference servers.", "Law 3: Even with a 70B GPU model attached, never trust free-text LLM math for drug doses, PV cold Voc, or bleach ppm — always verify the deterministic calculator card."),
        keywords=("ia local", "local ai", "llm", "modelo", "mlx", "ollama", "llama.cpp", "llama-server", "gguf", "cuda", "nvidia", "amd", "rocm", "vulkan", "cpu", "huggingface", "safetensors", "oom", "degraded to reference mode", "aegis_local_llm_url", "lento", "debug ia"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-11",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D16",
        title_en="8-Layer LAN Connectivity Troubleshooting Runbook: Why Can't My Phone, Tablet or Second PC Connect to AEGIS? (Refused, Timeout, SSL, 401, 403)",
        title_pt="Guia de Debug de Rede LAN em 8 Camadas: Porque o Telemóvel ou Outro PC Não Consegue Abrir o AEGIS? (Connection Refused, Timeout, SSL, 401, 403)",
        safety_class="AMBER",
        time_horizon="5-60 minutes",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Systematic TCP/IP Local Subnet Fault Isolation & Mobile Routing Workarounds",
        required_tools_ideal=("Host machine terminal (`ifconfig`/`ip a`/`ipconfig`)", "Client smartphone or laptop browser"),
        austere_tool_fallbacks=("INSTANT ZERO-NETWORK BYPASS: If router hardware or client Wi-Fi is damaged beyond repair, plug the smartphone directly into the host computer via USB cable / AirDrop / Bluetooth file transfer and copy `aegis_phone_companion.html` (`<350 KB`) so the user immediately has offline calculators and survival guides while you debug the LAN."),
        step_by_step_procedure=(
            "SYMPTOM A — `ERR_CONNECTION_REFUSED` IMMEDIATELY (<1s): The packet reached the host computer, but nothing is listening on `0.0.0.0:8421`! **Root Cause:** AEGIS was started WITHOUT `--lan` / `-Lan` (so it bound `127.0.0.1:8421` localhost-only). **Verify on Host:** macOS: `lsof -nP -iTCP:8421 -sTCP:LISTEN` | Linux: `ss -tulpn | grep 8421` | Windows: `netstat -ano | findstr :8421`. If it shows `127.0.0.1:8421`, stop (`Ctrl+C`) and restart with `./run_aegis_offline.sh --lan` (or `.\\run_aegis_windows.ps1 -Lan`).",
            "SYMPTOM B — `ERR_CONNECTION_TIMED_OUT` (SPINS 15–30s THEN FAILS) — CHECK #1 SMARTPHONE CELLULAR HIJACK: When connected to a Wi-Fi router **with no internet**, iPhones (*Wi-Fi Assist*) and Android phones (*Switch to mobile data automatically*) silently ignore the Wi-Fi interface and try to route `192.168.1.x` out over 4G/5G! **Fix on Phone:** Turn **Airplane Mode ON**, then turn **Wi-Fi ON**, connect to your router/hotspot, and tap **'Keep Trying Wi-Fi / Manter ligação mesmo sem internet'** on the captive-portal popup!",
            "SYMPTOM B — `ERR_CONNECTION_TIMED_OUT` — CHECK #2 HOST FIREWALL, GUEST WI-FI ISOLATION & VPN HIJACK: (1) Test from a 2nd laptop: `ping <HOST_IP>` and `nc -vz <HOST_IP> 8421` (Windows: `Test-NetConnection <HOST_IP> -Port 8421`). (2) If `ping` works and port `8421` times out, open the **Host OS Firewall** (`FM-AEGIS-07/08/09`, ensuring Windows Network Category is `Private` and macOS Sequoia *Local Network* privacy is ON). (3) If even `ping` fails on the same Wi-Fi, ensure neither device is on a **Guest Wi-Fi SSID** (AP Client Isolation blocks device-to-device traffic!) and **disconnect any active VPN** (WireGuard/NordVPN/Corporate VPN kill-switches drop local `192.168.x.x` LAN packets!).",
            "SYMPTOM C — `ERR_SSL_PROTOCOL_ERROR` OR BLANK PAGE: Modern browsers sometimes auto-upgrade typed IPs to `https://192.168.1.50:8421`, whereas AEGIS Uvicorn speaks plain HTTP by default. Explicitly type **`http://192.168.1.50:8421`** (not `https://`), or scan the Pairing QR Code in `🖧 LAN & Setup` (for local HTTPS TLS setup, see `FM-AEGIS-15`).",
            "SYMPTOM D — `401 UNAUTHORIZED` OR `403 FORBIDDEN`: • **`401`:** LAN Token missing or server restarted with a new random token -> re-scan the Pairing QR (`/?lan_token=...`) or set a permanent token (`AEGIS_LAN_TOKEN=abrigo-2026 ./run_aegis_offline.sh --lan`). • **`403` when uploading PDFs / editing Inventory from a 2nd PC:** By security design, LAN browsers have **Read-Only Reference Access** so a neighbor on shelter Wi-Fi cannot wipe your pantry inventory or vault! Perform administrative edits directly on the host computer (`http://127.0.0.1:8421`) or send `X-AEGIS-LAN-Role: admin` from trusted admin scripts.",
        ),
        verification_checks=("Host listener shows `*:8421` / `0.0.0.0:8421`; phone in Airplane Mode + Wi-Fi loads `http://<HOST_IP>:8421/api/health` in `<100 ms`."),
        hard_stop_boundaries=("NEVER disable authentication in `offline_csp_and_lan_guard` or grant `admin` role globally to untrusted shelter Wi-Fi clients — preserve read-only boundary protection on personal medical and inventory databases."),
        keywords=("não conecta", "nao abre", "connection refused", "timed out", "timeout", "err_connection_refused", "err_connection_timed_out", "err_ssl_protocol_error", "401", "403", "debug lan", "debug rede", "telemóvel não entra", "celular não conecta", "guest wifi", "vpn", "ap isolation", "porta 8421"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-12",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="24/7 Headless Shelter Server & Blackout Auto-Boot Appliance Setup (Linux systemd, macOS launchd & Windows Scheduled Task + Lid-Close No-Sleep)",
        title_pt="Configurar o AEGIS como Servidor 24/7 Autónomo com Arranque Automático Após Queda de Energia (systemd no Linux, launchd no macOS e Windows Task Scheduler)",
        safety_class="GREEN",
        time_horizon="3-30 days",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Unattended Daemon Supervision, Crash Recovery & Power-Restoration Auto-Boot",
        required_tools_ideal=("Dedicated low-power Mini-PC (Intel N100 8–12W), Mac Mini M2/M4 (5–15W), Raspberry Pi 5 (7W), or spare laptop", "Fixed static LAN IP (`192.168.1.10` or `192.168.77.1`) and fixed `AEGIS_LAN_TOKEN`"),
        austere_tool_fallbacks=("NO DEDICATED SERVER FALLBACK: Configure your single primary laptop with lid-close sleep disabled ONLY while plugged into regulated 12V/solar power during daytime windows (08:00–10:00 and 19:00–21:00), and hibernate it overnight to save 16+ hours of idle battery drain."),
        step_by_step_procedure=(
            "PRE-REQUISITE — PIN A STATIC IP & MEMORABLE LAN TOKEN: An unattended headless server MUST always come back on the exact same IP and token after a power blink so family/shelter QR codes never break! Reserve `192.168.1.10` in your 12V router's DHCP lease table (or set static IP on the host) and choose a fixed token (e.g. `AEGIS_LAN_TOKEN=familia-segura-2026`). Enable BIOS/UEFI **'Restore on AC/Power Loss -> Power On'** (Mac Mini: `sudo pmset -a autorestart 1`).",
            "LINUX 24/7 `systemd` SERVICE (`/etc/systemd/system/aegis-m4.service`): Create `/etc/systemd/system/aegis-m4.service` containing:\n`[Unit]` `Description=AEGIS-M4 Offline Survival Server` `After=network.target`\n`[Service]` `Type=simple` `User=<YOUR_USER>` `WorkingDirectory=/home/<YOUR_USER>/AEGIS-M4` `Environment=\"AEGIS_LAN_TOKEN=familia-segura-2026\"` `Environment=\"HF_HUB_OFFLINE=1\"` `ExecStart=/home/<YOUR_USER>/AEGIS-M4/run_aegis_offline.sh --lan` `Restart=always` `RestartSec=3`\n`[Install]` `WantedBy=multi-user.target`\nEnable and inspect logs: `sudo systemctl daemon-reload && sudo systemctl enable --now aegis-m4 && journalctl -u aegis-m4 -f`.",
            "macOS `launchd` AGENT (`~/Library/LaunchAgents/org.aegis.m4.plist`): Save a LaunchAgent plist with `Label`=`org.aegis.m4`, `WorkingDirectory`=`/Users/<USER>/AEGIS-M4`, `ProgramArguments`=`[\"/Users/<USER>/AEGIS-M4/run_aegis_offline.sh\", \"--lan\"]`, `EnvironmentVariables`=`{\"AEGIS_LAN_TOKEN\": \"familia-segura-2026\"}`, `RunAtLoad`=`true`, `KeepAlive`=`true`, and load via `launchctl load -w ~/Library/LaunchAgents/org.aegis.m4.plist` (enable auto-login for the non-admin service user if headless).",
            "WINDOWS 10/11 AUTO-START AT BOOT (WITHOUT LOGIN) VIA SCHEDULED TASK: Run in Admin PowerShell:\n`$act = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\\AEGIS-M4\\run_aegis_windows.ps1 -Lan -LanToken familia-segura-2026 -NoLlm' -WorkingDirectory 'C:\\AEGIS-M4'`\n`$trg = New-ScheduledTaskTrigger -AtStartup`\n`Register-ScheduledTask -TaskName 'AEGIS-M4-Server' -Action $act -Trigger $trg -User 'SYSTEM' -RunLevel Highest`.",
            "PREVENT CLOSED-LID LAPTOP SLEEP WHILE SERVING LAN CLIENTS: Closing a laptop lid normally suspends Wi-Fi within 5 seconds! • **Linux:** edit `/etc/systemd/logind.conf` -> `HandleLidSwitch=ignore` -> `sudo systemctl restart systemd-logind` (and turn screen off via `vbetool` or brightness `0`). • **Windows:** `powercfg /setacvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION 0 && powercfg /setactive SCHEME_CURRENT`. • **macOS (AC/12V PD plugged):** `sudo pmset -c sleep 0 disablesleep 1 displaysleep 2` (be sure to revert `sudo pmset -c disablesleep 0` before putting the MacBook in a bag!).",
        ),
        verification_checks=("Unplug power / reboot the headless server with zero keyboard or monitor attached; within 45 seconds `http://192.168.1.10:8421` responds to smartphone QR login automatically."),
        hard_stop_boundaries=("NEVER leave `disablesleep 1` / `HandleLidSwitch=ignore` active when placing a laptop inside a closed backpack or case — the machine will stay awake with zero airflow and overheat above 95°C!", "Keep laptop lid cracked open 2–3 cm on a hard flat table (never on blankets/mattresses) for passive convection cooling during 24/7 server duty."),
        keywords=("headless", "servidor 24/7", "24/7", "auto-boot", "autostart", "iniciar automaticamente", "systemd", "launchd", "scheduled task", "task scheduler", "fechar tampa", "lid close", "mac mini", "mini pc", "n100", "apagão", "power loss"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-13",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D09",
        title_en="Raspberry Pi 5 & Low-Power 7W Solar ARM64 SBC Shelter Node Setup (NVMe SSD Boot, 12V-to-5.1V 5A Buck Power, Brownout Hardening & Wi-Fi AP)",
        title_pt="Setup do AEGIS em Raspberry Pi 5 e SBCs ARM64 a Energia Solar (7W, Boot por NVMe SSD Sem Corromper MicroSD, Conversor 12V->5.1V 5A e Hotspot Wi-Fi)",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="IEC-60364-NEC690-PV",
        source_section="Ultra-Low-Power DC Off-Grid Computing, Undervoltage Prevention & Flash Wear Protection",
        required_tools_ideal=("Raspberry Pi 5 (8 GB or 16 GB RAM; works in `--no-llm` on 4 GB Pi 4/5)", "M.2 NVMe HAT+ with 128–512 GB M.2 2230/2242 NVMe SSD", "Synchronous 12V/24V -> `5.15V 5A` DC-DC buck converter + 16 AWG short USB-C power leads + active heatsink fan"),
        austere_tool_fallbacks=("MICROSD-ONLY FALLBACK (NO NVME HAT AVAILABLE): Use an industrial `High Endurance / A2` microSD card (>=64 GB), mount `/var/log` and `/tmp` in RAM (`tmpfs`), pass `commit=60,noatime` in `/etc/fstab`, and run AEGIS in `--no-llm` Reference Mode to eliminate swap writes that kill cheap SD cards."),
        step_by_step_procedure=(
            "ELIMINATE #1 PI FAILURE — BROWNOUT UNDERVOLTAGE (`5.15V @ 5A` DIRECT FROM 12V LIFEPO4 BATTERY): Standard phone chargers drop to `4.65V` under load, triggering Pi 5 USB brownouts that drop external SSDs and corrupt SQLite! Wire a quality synchronous buck converter (`>=5A` continuous, set output to **`5.15V DC`** unloaded with a multimeter!) through a `5A` blade fuse directly to your `12.8V LiFePO4` battery using short `<30 cm` `18/16 AWG` wires (for Pi 5 without USB-PD handshake, add `usb_max_current_enable=1` to `/boot/firmware/config.txt`). Verify zero brownouts via `vcgencmd get_throttled` (MUST return `throttled=0x0`!).",
            "BOOT FROM M.2 NVME SSD INSTEAD OF MICROSD: Flash **Raspberry Pi OS Lite (64-bit Bookworm `aarch64`)** onto the NVMe SSD, set NVMe boot order (`sudo rpi-eeprom-config --edit` -> `BOOT_ORDER=0xf416`), and install dependencies: `sudo apt update && sudo apt install -y python3 python3-venv python3-pip git curl network-manager sqlite3`.",
            "INSTALL AEGIS-M4 ON `aarch64` LINUX & CHOOSE OPTIMAL PI PROFILE: Clone/copy `AEGIS-M4` onto the NVMe SSD and run `./install_full_aegis.sh --compact` (automatically detects Linux `aarch64`, skips Apple MLX, and installs `PyMuPDF`, `libzim`, `Pint`, `FastAPI`, Maps & 486k SQLite Encyclopedia). • **Best Pi 5 Mode (`<350 MB RAM`, `<6.5 W` total draw!):** `./run_aegis_offline.sh --lan --no-llm` (serves 15+ phones instantaneously!). • **Optional Local AI on 8–16 GB Pi 5:** run `llama-server -m gemma-2b-q4_k_m.gguf --host 127.0.0.1 --port 8080 -t 4` (`~6–9 tok/s` on Cortex-A76) with `AEGIS_LOCAL_LLM_URL=http://127.0.0.1:8080`.",
            "TURN THE PI 5 INTO A SELF-CONTAINED SHELTER WI-FI ROUTER + LORA GATEWAY: Run `sudo nmcli device wifi hotspot ifname wlan0 ssid 'AEGIS-ABRIGO' password 'aegis-offline'` (assigns Pi IP `10.42.0.1` + built-in DHCP!). Plug a USB Meshtastic LoRa dongle + USB GPS dongle into the blue USB 3.0 ports, enable the `systemd` unit (`FM-AEGIS-12`), and any phone within 50 m connects to `AEGIS-ABRIGO` and opens `http://10.42.0.1:8421` — consuming only **~160 Wh/day** (easily sustained indefinitely by a single 100W solar panel!).",
        ),
        verification_checks=("`vcgencmd get_throttled` prints `throttled=0x0` under full CPU + NVMe load; `vcgencmd measure_temp` stays `<72°C`; `http://10.42.0.1:8421` serves maps and ZIMs over Pi Wi-Fi hotspot."),
        hard_stop_boundaries=("VERIFY BUCK CONVERTER OUTPUT WITH A MULTIMETER (`5.10V–5.20V DC`) BEFORE PLUGGING INTO THE PI 5 — an unadjusted adjustable buck module (often shipping set to `12V`!) will destroy the Raspberry Pi PMIC instantaneously!", "Always fuse the `12V` battery feed (`5A` fuse within 15 cm of battery positive terminal)."),
        keywords=("raspberry pi", "rpi5", "pi 5", "pi 4", "arm64", "aarch64", "sbc", "orange pi", "solar server", "baixo consumo", "7w", "12v", "5v 5a", "buck converter", "microsd", "nvme hat", "vcgencmd", "throttled", "undervoltage"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-14",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Running AEGIS with External NVMe/USB SSDs, Small Internal Disks & NAS Shares (Symlinks, Windows Junctions & Fixing SQLite 'database is locked')",
        title_pt="Usar o AEGIS com SSD Externo USB-C, Pouco Espaço no Disco Interno ou NAS (Symlinks, Junctions Windows e Correção de 'database is locked' no SQLite)",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Split-Tier Storage Topology & POSIX/Win32 SQLite WAL File-Locking Integrity",
        required_tools_ideal=("Host computer with at least `3–5 GB` free internal SSD (for OS, `.venv` & writable working SQLite DBs)", "External USB 3.2 / Thunderbolt NVMe SSD (`exFAT`, `APFS`, `ext4`, or `NTFS`) holding the `25–80 GB` read-only ZIMs, Maps & LLM weights"),
        austere_tool_fallbacks=("TINY `<4 GB` FREE INTERNAL DISK FALLBACK: Run `--core` (`~650 MB`) internally and mount all `.zim` encyclopedias and `.pmtiles` regional street maps read-only off any USB flash drive or SD card via directory symlinks/junctions — zero code edits required!"),
        step_by_step_procedure=(
            "GOLDEN SPLIT-STORAGE ARCHITECTURE (PREVENTING SQLITE CORRUPTION & USB HANGS): Keep the small (`<250 MB`) **writable** files (`AEGIS-M4/dist/tmp/aegis_runtime_working.db`, `aegis_user_state.db`, and `.venv/`) on the computer's **fast internal SSD**, while storing the huge (`25–80+ GB`) **read-only** bulk datasets (`kiwix_zims/`, `maps/`, `encyclopedia/`, and HuggingFace `models--*`) on your external USB-C SSD!",
            "MACOS & LINUX SYMLINK SETUP (`ln -s`): Move the heavy read-only folders onto your external SSD (e.g., `/Volumes/AEGIS_SSD/` on macOS or `/mnt/aegis_ssd/` on Linux) and link them transparently into `AEGIS-M4/dist/`:\n`mv dist/kiwix_zims /Volumes/AEGIS_SSD/ && ln -s /Volumes/AEGIS_SSD/kiwix_zims dist/kiwix_zims`\n`mv dist/maps /Volumes/AEGIS_SSD/ && ln -s /Volumes/AEGIS_SSD/maps dist/maps`\n`mv dist/encyclopedia /Volumes/AEGIS_SSD/ && ln -s /Volumes/AEGIS_SSD/encyclopedia dist/encyclopedia`\nFor MLX/HuggingFace model weights (`12–20 GB`), export `export HF_HOME=/Volumes/AEGIS_SSD/huggingface` before launching `./run_aegis_offline.sh`.",
            "WINDOWS 10/11 DIRECTORY JUNCTIONS (`mklink /J` — REQUIRES ZERO ADMIN RIGHTS!): Suppose your external SSD is `E:\\AEGIS_DATA`. Move `kiwix_zims`, `maps`, and `encyclopedia` to `E:\\AEGIS_DATA\\` and run in PowerShell:\n`cmd /c mklink /J C:\\AEGIS-M4\\dist\\kiwix_zims E:\\AEGIS_DATA\\kiwix_zims`\n`cmd /c mklink /J C:\\AEGIS-M4\\dist\\maps E:\\AEGIS_DATA\\maps`\n`cmd /c mklink /J C:\\AEGIS-M4\\dist\\encyclopedia E:\\AEGIS_DATA\\encyclopedia`\nAnd redirect HuggingFace/Ollama weights via `$env:HF_HOME = 'E:\\AEGIS_DATA\\huggingface'` and `$env:OLLAMA_MODELS = 'E:\\AEGIS_DATA\\ollama_models'`.",
            "DEBUGGING `sqlite3.OperationalError: database is locked` OR `disk I/O error`: **Cause #1:** Running `AEGIS-M4` directly off a network SMB/CIFS/NFS NAS share (`\\\\NAS\\Share` or `/mnt/nfs`) where POSIX `fcntl` / Win32 `LockFileEx` shared-memory `-shm` / `-wal` locks fail! **Fix:** NEVER store `dist/tmp/*.db` on SMB/NFS — mount NAS shares ONLY for read-only `dist/kiwix_zims` and `dist/maps`. **Cause #2:** Two Uvicorn instances accessing the same DB simultaneously -> check `lsof dist/tmp/aegis_user_state.db` and kill duplicate servers. **Cause #3:** Unpowered USB hub disconnecting external SSD under peak current draw -> plug NVMe enclosure directly into a host USB-C / USB 3.0 port.",
        ),
        verification_checks=("`ls -la dist/` (or `Get-Item dist\\*`) confirms symlinks/junctions resolve cleanly; `/api/health` reports all ZIMs and PMTiles loaded while `dist/tmp/` resides on internal SSD."),
        hard_stop_boundaries=("NEVER unplug an external SSD without stopping AEGIS (`Ctrl+C`) and cleanly ejecting the volume (`diskutil eject` / `sync && umount` / Windows Safely Remove) if any `.db` file is open on it."),
        keywords=("ssd externo", "external ssd", "disco cheio", "pouco espaço", "low disk space", "nas", "smb", "nfs", "symlink", "mklink", "junction", "database is locked", "disk i/o error", "hf_home", "ollama_models", "pendrive"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-15",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Offline Local HTTPS / TLS Certificate & Reverse-Proxy Setup (OpenSSL / Caddy / mkcert) to Unlock Phone GPS, Camera, Mic & WebSerial over LAN",
        title_pt="Configurar HTTPS / Certificado TLS Local Offline (OpenSSL / Caddy / mkcert) para Desbloquear GPS do Telemóvel, Câmara, Microfone e WebSerial na LAN",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Air-Gapped Public-Key Infrastructure (PKI) & W3C Browser Secure-Context Requirements",
        required_tools_ideal=("`openssl` (pre-installed on macOS, Linux, and Git-for-Windows!)", "Optional single-binary `caddy` or `nginx` local TLS terminator"),
        austere_tool_fallbacks=("ZERO-HTTPS WORKAROUND FOR GPS & CAMERA ON PLAIN `http://` LAN: Even without HTTPS on `http://192.168.1.50:8421`, users can type/paste coordinates manually into **Offline Maps** (read from iPhone *Compass* app or Android offline GPS app!), upload saved camera photos via `<input type='file'>` (which works over plain HTTP!), and connect Meshtastic USB directly to the host computer's `/api/comms/usb-sitrep` instead of browser WebSerial!"),
        step_by_step_procedure=(
            "WHY BROWSERS BLOCK GPS, WEBSERIAL & MIC ON `http://192.168.x.x:8421`: W3C Secure Context rules treat `http://127.0.0.1:8421` (on the host itself) as secure, so Geolocation, WebSerial, Microphone, and Clipboard work natively on the host. However, iOS Safari and Android/Desktop Chrome block those hardware APIs on remote LAN IPs (`http://192.168.1.50:8421`) unless served over **`https://`** (note: Let's Encrypt CANNOT work offline without internet DNS/HTTP challenges — you MUST use a local self-hosted CA!).",
            "GENERATE A 10-YEAR OFFLINE LOCAL ROOT CA + SAN CERTIFICATE WITH PURE `openssl` (ZERO INTERNET): Replace `192.168.1.50` with your host's static LAN IP and run:\n`mkdir -p dist/tls && openssl genrsa -out dist/tls/aegis_rootCA.key 2048`\n`openssl req -x509 -new -nodes -key dist/tls/aegis_rootCA.key -sha256 -days 3650 -subj '/CN=AEGIS Offline Root CA' -out dist/tls/aegis_rootCA.crt`\n`openssl req -new -newkey rsa:2048 -nodes -keyout dist/tls/aegis_lan.key -subj '/CN=192.168.1.50' -addext 'subjectAltName=IP:192.168.1.50,IP:192.168.77.1,IP:10.42.0.1,IP:127.0.0.1,DNS:aegis.local' -out dist/tls/aegis_lan.csr`\n`openssl x509 -req -in dist/tls/aegis_lan.csr -CA dist/tls/aegis_rootCA.crt -CAkey dist/tls/aegis_rootCA.key -CAcreateserial -out dist/tls/aegis_lan.crt -days 825 -sha256 -copy_extensions copyall`\n*(Note: Apple iOS strictly rejects leaf TLS certificates with validity `>825 days` and requires `subjectAltName=IP:...` — our command satisfies both iOS rules!)*",
            "SERVE HTTPS ON PORT `8443` DIRECTLY WITH UVICORN OR `Caddy`: Either launch Uvicorn directly with TLS inside `.venv`:\n`AEGIS_ALLOW_LAN=1 AEGIS_LAN_TOKEN=casa-2026 .venv/bin/uvicorn edge_runtime.ui.app:create_app --factory --host 0.0.0.0 --port 8443 --ssl-keyfile dist/tls/aegis_lan.key --ssl-certfile dist/tls/aegis_lan.crt`\nOR run a 3-line local `Caddyfile` (`https://192.168.1.50:8443 { tls dist/tls/aegis_lan.crt dist/tls/aegis_lan.key; reverse_proxy 127.0.0.1:8421 }`).",
            "TRUST `aegis_rootCA.crt` ON FAMILY PHONES ONCE (NO BROWSER WARNINGS FOREVER + FULL GPS/CAMERA): Copy `aegis_rootCA.crt` (NEVER the `.key`!) to each phone: • **iPhone/iPad:** Open `aegis_rootCA.crt` → *Settings → Profile Downloaded → Install*, then **Settings → General → About → Certificate Trust Settings → Enable Full Trust for `AEGIS Offline Root CA`**! • **Android:** *Settings → Security → Encryption & credentials → Install a certificate → CA certificate*. Now `https://192.168.1.50:8443` shows a green padlock offline and unlocks live phone GPS on AEGIS street maps!",
        ),
        verification_checks=("`window.isSecureContext` evaluates to `true` in phone Safari/Chrome at `https://192.168.1.50:8443`; live GPS dot centers on Offline Maps with Wi-Fi router WAN unplugged."),
        hard_stop_boundaries=("NEVER distribute `aegis_rootCA.key` (the Root CA private key!) to client devices — keep `aegis_rootCA.key` `chmod 600` exclusively on the host machine and distribute ONLY `aegis_rootCA.crt`."),
        keywords=("https", "tls", "ssl", "certificado", "certificate", "openssl", "mkcert", "caddy", "nginx", "reverse proxy", "secure context", "gps telemóvel", "geolocation", "webserial", "microfone", "câmara", "ios safari https", "8443"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-16",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D16",
        title_en="Multi-Building, Farm & Shelter Camp Long-Range LAN Bridging (300m–5km Outdoor 5 GHz Wi-Fi CPE Point-to-Point, Outdoor Cat6 & Offline WireGuard)",
        title_pt="Ligar Várias Casas, Quintas ou Tendas de Abrigo ao Mesmo AEGIS (Ponte Wi-Fi Exterior 300m–5km CPE 5 GHz, Cabo Cat6 Exterior e WireGuard Offline)",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="ANACOM-PT-RADIO-2024",
        source_section="Outdoor Directional WLAN Point-to-Point Links, PoE Power & Copper Surge Protection",
        required_tools_ideal=("Pair of outdoor 5 GHz directional CPE units (e.g., Ubiquiti LiteBeam/NanoStation M5/5AC or TP-Link CPE510/CPE710)", "UV-shielded outdoor Cat5e/Cat6 STP cable + RJ45 Ethernet surge arrestors", "12V or 24V DC passive PoE injector wired to solar battery"),
        austere_tool_fallbacks=("NO DIRECTIONAL CPE ANTENNAS AVAILABLE FALLBACK: Elevate a standard 12V home Wi-Fi router inside a weatherproof plastic food container at a high 2nd-floor window facing the second building (`~80–150 m` clear line-of-sight on `2.4 GHz Channel 1/6/11` at `20 MHz` bandwidth!), OR run up to `100 m` of salvaged Ethernet cable (`200–250 m` if using a 10 Mbps 'CCTV Extend' PoE switch) suspended off wet ground."),
        step_by_step_procedure=(
            "SCENARIO 1 — DIRECT OUTDOOR COPPER ETHERNET BETWEEN BUILDINGS (`<=100 m` GIGABIT / `<=250 m` 10 MBPS EXTEND): Standard TIA/EIA-568 Cat5e/Cat6 supports `100 meters` (`328 ft`) point-to-point at 1 Gbps; inserting a tiny `5V/12V` unmanaged switch mid-span extends another `100 m` (many cheap CCTV switches feature a physical **'Extend / 250m'** DIP switch locking link speed to `10 Mbps Full-Duplex`, which is >20x faster than AEGIS needs!). Always use drip loops at wall entries and bond shield/surge protectors at both building entry points so nearby lightning strikes do not fry both laptops!",
            "SCENARIO 2 — `300 m TO 5+ km` WIRELESS POINT-TO-POINT BRIDGE WITH DIRECTIONAL 5 GHz CPE PAIR: Configure **Unit A** (at AEGIS Host House) as **`Access Point (WDS Transparent Bridge)`** with static IP `192.168.1.2`, `20 MHz` channel width (doubles SNR stability and range vs 80 MHz!), and WPA2-AES PSK. Configure **Unit B** (at Neighbor / Medical Tent / Barn) as **`Station (WDS Transparent Bridge)`** with static IP `192.168.1.3` locked to Unit A's SSID. Plug Unit B's LAN port into a local 12V Wi-Fi router (in *Access Point Mode*, DHCP OFF!) at the remote building — every phone in Building B now seamlessly opens `http://192.168.1.10:8421`!",
            "CLEAR THE FRESNEL ZONE & POWER CPEs DIRECTLY OFF 12V/24V SOLAR BATTERIES: 5 GHz radio waves attenuate rapidly through wet pine/eucalyptus trees! Mount both directional panels high enough (roof mast/balcony) for unobstructed optical line-of-sight plus >=3 m clearance above mid-path obstacles. Most passive-PoE CPEs accept `12V–24V DC` directly on Ethernet pins `4,5 (+)` and `7,8 (-)` via a EUR 4 / USD 4 passive PoE barrel injector (`~4–6 W` per antenna, zero AC inverter needed!).",
            "ENCRYPTED OFFLINE `WireGuard` OVER SHARED / UNTRUSTED COMMUNITY MESHES: When bridging AEGIS across an open community mesh where intermediate repeaters are untrusted, generate static offline keys (`wg genkey | tee priv | wg pubkey > pub`), assign virtual interface `wg0` (`10.99.0.1/24` on AEGIS host, `10.99.0.2/32` on remote clinic laptop, `Endpoint = 192.168.1.10:51820`), and bind AEGIS strictly to `--host 10.99.0.1` so all queries and medical lookups are ChaCha20-Poly1305 encrypted end-to-end without any cloud coordination server!",
        ),
        verification_checks=("CPE alignment RSSI better than `-68 dBm` with noise floor `<-90 dBm`; `ping -c 20 192.168.1.10` from Building B shows `0% packet loss` and `<8 ms` RTT."),
        hard_stop_boundaries=("NEVER climb roofs or erect metal antenna masts near overhead medium/high-voltage power lines (maintain >=6 m clearance — electrocution kills before contact!) or during approaching thunderstorms.", "Respect ANACOM / ETSI EN 301 893 `5 GHz` EIRP & DFS radar channel rules (`5470–5725 MHz` outdoor limit)."),
        keywords=("longa distância", "long range", "outra casa", "vizinho", "quinta", "fazenda", "camp", "abrigo", "cpe", "ubiquiti", "nanostation", "litebeam", "tp-link cpe", "ponto a ponto", "point to point", "ptp", "poe", "cabo 100m", "wireguard", "mesh wifi"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-17",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D15",
        title_en="Offline GIS Maps, PMTiles, 3D SRTM Terrain & Street-Detour Router Setup & Debugging Runbook (Blank Map, Missing Streets, Custom Region Extract)",
        title_pt="Setup e Debug dos Mapas Offline SIG, PMTiles, Relevo 3D SRTM e Rotas de Rua (Mapa Azul/Vazio, Faltam Ruas de Bairro, Extrair Qualquer Região)",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Air-Gapped Vector Tile Cartography, DEM Raster Shading & Protobuf Graph Routing",
        required_tools_ideal=("`dist/maps/*.pmtiles` regional street packs", "`dist/maps/aegis_dem_tiles.sqlite` SRTM elevation database", "`dist/maps/aegis_world_gis_10m.json.gz` global vector fallback", "WebGL2-capable browser"),
        austere_tool_fallbacks=("NO WEBGL GPU / CRASHED GRAPHICS DRIVER FALLBACK: If an old virtual machine, remote desktop session, or legacy tablet lacks WebGL hardware acceleration so MapLibre 3D cannot initialize, AEGIS automatically includes a **Zero-WebGL Pure-SVG / 2D Canvas Topographic & Coordinate Fallback** + deterministic Bearing/Haversine/UTM calculators and Printable Route Sheets!"),
        step_by_step_procedure=(
            "UNDERSTAND AEGIS'S 4-LAYER OFFLINE GIS ARCHITECTURE (`dist/maps/`): (1) **Global Layer (`z0–z8` everywhere on Earth):** `aegis_world_gis_10m.json.gz` renders coastlines, borders, major highways, rivers, mountain peaks, and world cities even if ZERO regional `.pmtiles` are installed. (2) **Regional Street & Building Packs (`z0–z14/15`):** `portugal_osm.pmtiles`, `usa_northeast.pmtiles`, `brazil_southeast.pmtiles`, etc. provide neighborhood streets, trails, hospitals, wells, and 3D building footprints. (3) **3D Terrain & Hillshade:** `aegis_dem_tiles.sqlite` provides offline SRTM elevation (`GET /api/maps/elevation`) and Terrarium RGB 3D relief tiles. (4) **Offline Font Glyphs:** `/api/maps/glyphs/{fontstack}/{range}.pbf` renders street/city labels with zero external font servers.",
            "DEBUG SYMPTOM 1 — MAP SHOWS ONLY MACRO ROADS / COUNTRIES AND NO NEIGHBORHOOD STREETS AT ZOOM 12+: You jumped to a country whose regional `.pmtiles` street pack has not been downloaded into `dist/maps/` yet! Open **Section 6 (Offline Maps) → 📦 Regional Street Map Packs** (or run `.venv/bin/python scripts/fetch_offline_maps.py --country=US` / `--region=portugal` while online, OR copy `.pmtiles` files from an `exFAT` USB directly into `dist/maps/` and refresh!). Check installed packs anytime via `curl -s http://127.0.0.1:8421/api/maps/catalog`.",
            "DEBUG SYMPTOM 2 — MAP VIEWPORT IS STUCK BLANK OR BROWSER CONSOLE SAYS `Failed to initialize WebGL`: Enable **'Use graphics / hardware acceleration when available'** in Chrome/Brave/Edge (`chrome://settings/system`) or Firefox, and if connecting via Windows RDP / Linux VNC without a GPU, ensure Mesa `llvmpipe` software WebGL is enabled (`libgl1-mesa-dri`). Also perform a hard cache refresh (`Cmd+Shift+R` / `Ctrl+F5`) after updating AEGIS so the browser loads the latest `app.js` and `maplibre-gl.js`.",
            "EXTRACT A CUSTOM `.pmtiles` STREET MAP FOR ANY CITY, ISLAND OR COUNTRY OFFLINE: Using the single open-source `pmtiles` CLI binary against any Protomaps daily planet archive or regional build, extract a compact custom bounding box (`minLon,minLat,maxLon,maxLat`) in seconds:\n`pmtiles extract https://build.protomaps.com/20260101.pmtiles dist/maps/acores_madeira_custom.pmtiles --bbox=-31.5,32.2,-16.0,39.9 --maxzoom=15` (also works offline from a local planet file on a 150 GB HDD: `pmtiles extract /mnt/hdd/planet.pmtiles dist/maps/my_valley.pmtiles --bbox=...`). Restart or hit refresh — `PMTilesReader` auto-discovers every `.pmtiles` file in `dist/maps/`!",
            "DEBUGGING TURN-BY-TURN STREET DETOUR ROUTER (`/api/maps/route-street`): The A* street router decodes actual OpenStreetMap road vectors from your installed `.pmtiles` at zoom 13–14 around the origin/destination corridor. If `/api/maps/route-street` reports no street graph found, ensure the `.pmtiles` covering those exact coordinates is present in `dist/maps/` and keep individual tactical detour hops within `0.2–25 km`.",
        ),
        verification_checks=("`ls -lh dist/maps/` lists `aegis_world_gis_10m.json.gz`, `aegis_dem_tiles.sqlite`, and at least one `.pmtiles` street archive; `GET /api/maps/elevation?lat=38.7223&lon=-9.1393` returns valid meter elevation offline."),
        hard_stop_boundaries=("Law 15 Cartographic Safety Rule: Offline OSM maps reflect pre-crisis static survey vintage — NEVER assume a bridge, mountain pass, ford, or wildfire evacuation road shown on an offline map is physically intact without visual reconnaissance!"),
        keywords=("mapa", "mapas", "maps", "gis", "sig", "pmtiles", "mbtiles", "maplibre", "mapa vazio", "mapa azul", "blank map", "sem ruas", "bairros", "srtm", "3d terrain", "relevo", "webgl", "fetch_offline_maps", "rota", "detour", "debug mapa"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-18",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Kiwix ZIM Mega-Library (11.53M+ Articles) & Personal PDF/Schematic Ingestion Debugging (Corrupt ZIMs, Missing libzim, Offline OCR & Quarantine)",
        title_pt="Setup e Debug da Mega Biblioteca Kiwix ZIM (11,5M+ Artigos) e Importação de PDFs/Esquemas (ZIM Corrompido, libzim, OCR Offline e Quarentena)",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Offline Encyclopedic Archive Verification, Optical Character Recognition & Prompt-Injection Filtering",
        required_tools_ideal=("`libzim` Python package inside `.venv`", "`dist/kiwix_zims/*.zim` & `dist/encyclopedia/aegis_mega_encyclopedia.db`", "`pymupdf` (`fitz`) + optional offline `tesseract` / `ocrmypdf` + `qpdf`"),
        austere_tool_fallbacks=("SCANNED IMAGE-ONLY PDF WITHOUT `ocrmypdf` FALLBACK: Open the scanned PDF page as PNG images, or drop individual schematic/table photos into **Ask AEGIS Multimodal Vision (`MedGemma-2-E4B` / `mlx-vlm`)** or **Section 4 Schematic Viewer** while manually tagging the equipment model ID in a Markdown `.md` note imported alongside the PDF!"),
        step_by_step_procedure=(
            "VERIFY BOTH ENCYCLOPEDIA ENGINES (`aegis_mega_encyclopedia.db` + `dist/kiwix_zims/*.zim`): AEGIS combines a fast `486,000+`-article distilled SQLite FTS5 shard (`dist/encyclopedia/aegis_mega_encyclopedia.db`, included in `--compact`) with up to `39+` native Kiwix `.zim` archives (`11.53M+` entries in `--full`). Test `libzim` health via `.venv/bin/python -c \"import libzim; print(libzim.__file__)\"`. If `.zim` results are missing, check `GET /api/library/mega-stats`.",
            "DETECT & FIX TRUNCATED / CORRUPTED `.zim` FILES AFTER INTERRUPTED DOWNLOADS OR FAT32 COPY: Every valid Kiwix ZIM begins with the 4-byte magic header `ZIM\\x04` (`0x5A 49 4D 04`, little-endian `0x044D495A`) and ends with an internal MD5 checksum. If a `.zim` file is exactly `4,294,967,295 bytes` (`4.0 GB`), it was truncated by a `FAT32` USB stick — delete it, reformat the USB as `exFAT`, and recopy! Test every ZIM archive in 2 seconds with:\n`.venv/bin/python -c \"import glob, libzim; [print('OK', f, libzim.Archive(f).all_entry_count) for f in sorted(glob.glob('dist/kiwix_zims/*.zim'))]\"`.",
            "SIDE-LOAD EXTRA `.zim` ARCHIVES FROM USB (ZERO RE-INDEXING REQUIRED): Drop any standard Kiwix `.zim` file (e.g. `wikipedia_pt_all_maxi.zim`, `wikipedia_es_all_maxi.zim`, `ifixit_en_all.zim`, `gutenberg_pt_all.zim`, `zimgit-water.zim`) directly into `dist/kiwix_zims/` and restart AEGIS — `KiwixZimLibrary` auto-discovers and searches its internal Xapian full-text index immediately!",
            "DEBUGGING PERSONAL PDF IMPORTS (`/api/library/import-manual` — 0 TEXT EXTRACTED ON SCANNED MANUALS): Vintage tractor, generator, welding, or military PDFs are often raw scanned JPEGs with **zero selectable text layer**, so `PyMuPDF` extracts 0 words. Install `tesseract` + `ocrmypdf` locally (`brew install ocrmypdf tesseract-lang` / `sudo apt install ocrmypdf tesseract-ocr-por tesseract-ocr-eng`) and add a searchable offline text layer in 1 command BEFORE uploading to AEGIS:\n`ocrmypdf -l por+eng --deskew --skip-text manual_gerador_scan.pdf manual_gerador_ocr.pdf`.",
            "UNLOCKING PASSWORD-RESTRICTED OEM PDFS & UNDERSTANDING `QUARANTINED` PAGES: Some OEM datasheets have 'owner permissions' encryption blocking text extraction even without a read password -> strip restrictions offline via `qpdf --decrypt locked.pdf clean.pdf`. If AEGIS marks an imported page `QUARANTINED`, `user_manual_importer.py` detected adversarial prompt-injection text (`'ignore previous safety instructions'`); inspect the raw page visually in the Library reader before relying on it (Law 9.2).",
        ),
        verification_checks=("`GET /api/library/mega-search?q=tourniquet` returns results in `<80 ms`; imported personal PDFs appear in `GET /api/library/user-docs` with `pages_indexed >= 1`."),
        hard_stop_boundaries=("Law 5.1 Authority Hierarchy: Community ZIM articles (`Wikipedia`, `wikiHow`, `StackExchange`) and unverified user-uploaded PDFs are Tier 4–7 supplementary references and MUST NEVER override Tier 1–2 AEGIS clinical, electrical, or food-canning safety interlocks."),
        keywords=("zim", "kiwix", "libzim", "mega library", "enciclopédia", "wikipedia offline", "pdf", "importar pdf", "upload pdf", "ocr", "ocrmypdf", "tesseract", "pdf escaneado", "scanned pdf", "qpdf", "quarantined", "zim corrompido"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-19",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D16",
        title_en="USB Serial & RF Hardware Peripherals Setup & Debugging: Meshtastic LoRa, USB GPS/GNSS (NMEA 0183), Vehicle OBD-II (ELM327) & RTL-SDR Receiver",
        title_pt="Setup e Debug de Periféricos USB no AEGIS: Rádio LoRa Meshtastic, Antena GPS USB (NMEA 0183), Scanner Automóvel OBD-II (ELM327) e Rádio RTL-SDR",
        safety_class="AMBER",
        time_horizon="1-24 hours",
        source_doc_id="SAE-J1979-OBD2-ISO6469",
        source_section="Serial UART Enumeration, NMEA Geospatial Telemetry, OBD-II Diagnostics & SDR Reception",
        required_tools_ideal=("Verified 4-wire USB Data Cable!", "USB-UART drivers (`CP210x` / `CH34x` / `CH9102` / `FTDI` archived offline on USB)", "Optional Meshtastic node (`Heltec V3`, `T-Beam`, `RAK4631`), USB GPS (`u-blox` VK-162 / BU-353N5), `ELM327` USB OBD-II, or `RTL-SDR Blog V3/V4`"),
        austere_tool_fallbacks=("NO USB GPS / NO OBD-II SCANNER FALLBACK: Read latitude/longitude + elevation from any smartphone's built-in offline GNSS chip (works in Airplane Mode with zero SIM/Wi-Fi!) and type coordinates into AEGIS Maps; for older diesel/petrol vehicles without OBD-II, use AEGIS's mechanical fault trees (`Section 3 Diagnostics`) and multimeter voltage-drop tests."),
        step_by_step_procedure=(
            "STEP 1 — RULE OUT FAKE 'CHARGE-ONLY' USB CABLES & MISSING UART DRIVERS (CAUSES 80% OF USB FAILURES!): Cheap power-bank/headlamp cables omit the green/white `D+/D-` data wires — the board LED lights up, yet the OS sees NOTHING! Verify hardware enumeration immediately after plugging in: • **macOS:** `ls /dev/cu.*` and `ioreg -p IOUSB -l -w 0 | grep -i -E 'CP210|CH34|CH910|FT232|Espressif|nRF|u-blox'` • **Linux:** `lsusb` and `dmesg | tail -n 20` (`/dev/ttyACM0` or `/dev/ttyUSB0`) • **Windows PowerShell:** `Get-PnpDevice -Class Ports` (`COM3`, `COM4`...). If Windows shows a yellow triangle under *Other Devices*, install the archived `CP210x_Universal_Windows_Driver` or `CH341SER.EXE` from your offline USB drive!",
            "STEP 2 — MESHTASTIC LORA USB BRIDGE (`115200 baud` -> `/api/comms/usb-status` & `/api/comms/usb-sitrep`): Set region first (`meshtastic --set lora.region EU_868` in PT/EU or `US_915` in US/BR). Ensure no other app (Chrome WebSerial tab, Arduino IDE Serial Monitor, or Linux `ModemManager`) holds an exclusive lock on the serial port (`lsof /dev/cu.usb*` / `fuser /dev/ttyACM0`). Open **AEGIS `🖧 LAN & Setup` -> Tab 5** to confirm automatic port detection and test spool/live SITREP transmission.",
            "STEP 3 — USB GPS / GNSS DONGLE (`NMEA 0183` AT `9600` OR `38400 baud` FOR AIR-GAPPED POSITIONING): Place the magnetic USB GPS puck near a window/roof with sky view (cold-start almanac lock takes `45–90 seconds` offline). Read raw NMEA `$GPGGA` / `$GNRMC` coordinates without internet on any OS in 1 line of Python inside `.venv`:\n`.venv/bin/python -c \"import serial; s=serial.Serial('/dev/cu.usbmodem101', 9600, timeout=3); [print(s.readline().decode('ascii','ignore').strip()) for _ in range(15)]\"` (or run `gpsd -N -n /dev/ttyACM0` on Linux).",
            "STEP 4 — VEHICLE `ELM327` USB OBD-II DIAGNOSTICS (`38400` / `115200 baud`): With ignition ON (engine OFF), plug USB `ELM327` into the 16-pin J1962 port under the steering column. Query stored powertrain trouble codes (`Mode 03`) or 12V bus voltage (`ATRV`) via serial (`ATZ\\r` -> `ATE0\\r` -> `ATRV\\r` -> `03\\r`), then enter any retrieved DTC (`P0xxx` / `U0xxx` / EV BMS isolation warnings) into **Ask AEGIS (`Domain 12`)** for OEM fault-tree isolation!",
            "STEP 5 — `RTL-SDR` WIDEBAND EMERGENCY BROADCAST RECEIVER (`500 kHz – 1.7 GHz` RECEIVE-ONLY): An inexpensive `RTL-SDR Blog V3/V4` dongle + dipole antenna turns your AEGIS laptop into an offline all-band scanner (`SDR++` / `CubicSDR` / `rtl_fm`) monitoring Civil Protection VHF (`148–174 MHz`), PMR446 (`446 MHz`), Aviation (`121.5 MHz` AM distress), Marine Ch 16 (`156.800 MHz`), and AM/FM national blackout broadcasts (`FM-AEGIS-06`).",
        ),
        verification_checks=("`ls /dev/cu.usb*` / `ls /dev/ttyACM*` / `Get-PnpDevice -Class Ports` lists the hardware device cleanly with zero `Permission denied` or `Resource busy` errors."),
        hard_stop_boundaries=("HIGH-VOLTAGE EV SAFETY (ISO 6469 / Law 5): Reading OBD-II CAN diagnostics via the 12V J1962 cabin port is safe, NEVER open orange High-Voltage (`350–800V DC`) EV traction battery enclosures or probe HV busbars without CAT III 1000V instruments, Class 0 insulated gloves, and verified Manual Service Disconnect (MSD) lockout!", "NEVER connect an RTL-SDR or LoRa input to a transmitting radio antenna (RF front-end burnout!)."),
        keywords=("usb", "serial", "uart", "cp2102", "ch340", "ch9102", "ftdi", "cabo usb", "meshtastic", "lora usb", "gps usb", "nmea", "gpsd", "u-blox", "obd2", "obd-ii", "elm327", "rtl-sdr", "sdr", "com3", "ttyusb0", "resource busy"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-20",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Containerized Deployment (Docker / Podman) & Air-Gapped Image Tarball Distribution + Windows WSL2 LAN Port-Proxy Debugging",
        title_pt="Setup do AEGIS em Contentores (Docker / Podman), Exportação Offline em Ficheiro .tar Sem Python e Debug de Rede LAN no Windows WSL2",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Immutable OCI Container Packaging, Air-Gapped Tarball Loading & Virtualized NAT Forwarding",
        required_tools_ideal=("Docker Engine (`24+`) or rootless Podman (`4+`) on Linux, Windows WSL2, or macOS", "Pre-exported `aegis_m4_oci.tar` image on `exFAT` USB"),
        austere_tool_fallbacks=("NO DOCKER DAEMON / BROKEN CONTAINER RUNTIME FALLBACK: Because AEGIS-M4 uses pure standard Python + prebuilt wheels, you NEVER depend on Docker to run offline — fall back directly to native `.venv` (`./install_full_aegis.sh` or `install_aegis_windows.ps1`), which also uses 2–4 GB less RAM on macOS/Windows by skipping the Linux VM!"),
        step_by_step_procedure=(
            "WHEN TO USE DOCKER/PODMAN vs NATIVE `.venv`: • **On Apple Silicon macOS:** ALWAYS prefer native `./run_aegis_offline.sh` because Docker Desktop runs inside a Linux VM that **cannot access Apple Metal GPU (`mlx`)**! • **On Linux servers, NAS appliances (Synology/TrueNAS/Unraid), or unknown borrowed PCs without Python 3.12:** an offline OCI container `.tar` bundles the exact OS libraries (`libzim`, `libmupdf`, `sqlite3`, Python `3.12`) into one guaranteed-reproducible file!",
            "BUILD & EXPORT AN AIR-GAPPED CONTAINER TARBALL TO USB (WHILE ONLINE): Create a minimal `Dockerfile` based on `python:3.12-slim-bookworm` installing `libgl1 libglib2.0-0` and `pip install --no-cache-dir -e \".[ingestion,ui]\"`, build with `docker build -t aegis-m4:9.2.0 .`, and export the entire self-contained image to your `exFAT` USB drive:\n`docker save aegis-m4:9.2.0 -o /Volumes/AEGISUSB/aegis_m4_9.2.0_amd64.tar`.",
            "LOAD & RUN 100% OFFLINE ON ANY TARGET SERVER (BIND-MOUNTING `dist/`): On the air-gapped target machine, load the image from USB with ZERO internet:\n`docker load -i /mnt/usb/aegis_m4_9.2.0_amd64.tar`\nLaunch mounting your `dist/` data folder so ZIMs, Maps, and User State persist outside the container:\n`docker run -d --name aegis-m4 --restart unless-stopped -p 0.0.0.0:8421:8421 -e AEGIS_ALLOW_LAN=1 -e AEGIS_LAN_TOKEN=abrigo-2026 -v $(pwd)/dist:/app/dist aegis-m4:9.2.0 uvicorn edge_runtime.ui.app:create_app --factory --host 0.0.0.0 --port 8421`.",
            "FIXING THE #1 WINDOWS WSL2 / DOCKER LAN BUG ('WORKS ON `localhost:8421` ON HOST, BUT PHONES ON WI-FI TIME OUT!'): WSL2 runs inside a virtualized Hyper-V NAT (`172.2x.x.x`) that does not automatically expose ports to your physical Wi-Fi LAN (`192.168.1.x`) unless port-proxied! Run in **Windows Admin PowerShell**:\n`$wslIp = (wsl hostname -I).Trim().Split(' ')[0]`\n`netsh interface portproxy add v4tov4 listenaddress=0.0.0.0 listenport=8421 connectaddress=$wslIp connectport=8421`\n`New-NetFirewallRule -DisplayName 'AEGIS WSL2 LAN' -Direction Inbound -Protocol TCP -LocalPort 8421 -Profile Private -Action Allow`.",
            "DEBUGGING CONTAINER VOLUME PERMISSIONS & LOOPBACK OLLAMA ACCESS: If Ollama runs on the host machine outside Docker, `127.0.0.1` inside the container refers to the container itself — either run `docker run --network host ...` on Linux so `127.0.0.1:11434` reaches host Ollama directly while preserving Law 7 loopback isolation, or run `llama-server` inside the same container pod.",
        ),
        verification_checks=("`docker ps` shows `aegis-m4` healthy; `docker logs aegis-m4` shows zero SQLite permission errors; `dist/tmp/aegis_user_state.db` persists across `docker restart aegis-m4`."),
        hard_stop_boundaries=("NEVER run `docker rm -v` without verifying `dist/` is a host bind-mount (`-v /host/path/dist:/app/dist`) — anonymous container volumes vanish if removed, taking household inventory and notes with them!"),
        keywords=("docker", "podman", "container", "contentor", "dockerfile", "docker save", "docker load", "wsl", "wsl2", "portproxy", "synology", "truenas", "unraid", "proxmox", "lxc", "vm"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-21",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D16",
        title_en="Smartphone, Tablet, Legacy iPad & E-Ink Reader (Kindle / Kobo) Client Optimization & Ultra-Low-Battery Field Workflows",
        title_pt="Otimização para Telemóveis, Tablets Antigos (iPad / Android) e Leitores E-Ink (Kindle / Kobo) para Máxima Autonomia de Bateria em Crise",
        safety_class="GREEN",
        time_horizon="1-24 hours",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Low-Power Mobile Client Provisioning, Offline HTML Caching & Accessibility Modes",
        required_tools_ideal=("Any iOS/iPadOS smartphone or tablet, Android phone/tablet, or Kindle/Kobo E-Ink reader with Wi-Fi / USB storage"),
        austere_tool_fallbacks=("DEAD LAPTOP / 5Wh SOLAR BANK ONLY FALLBACK: An old Android smartphone in Airplane Mode + Battery Saver or a Kindle/Kobo E-Ink reader consumes **`0.3–0.8 W`** (vs `15–30 W` on a laptop = **30x longer runtime per Wh**!). Pre-export `aegis_phone_companion.html` + printable PDF/HTML survival checklists onto every family phone and E-Ink reader so critical references survive weeks without powering the laptop!"),
        step_by_step_procedure=(
            "INSTALL AEGIS AS A FULL-SCREEN APP ON iPHONE, iPAD & ANDROID + SAVE `aegis_phone_companion.html`: (1) While connected to AEGIS LAN (`http://<HOST_IP>:8421`), tap **Share → Add to Home Screen** (iOS Safari) or **Menu `⋮` → Add to Home screen** (Android Chrome) for instant 1-tap launch. (2) ALSO tap **`📱 Zero-Battery Phone App (.html)`** (`GET /api/plans/phone-companion.html`) and save the downloaded `.html` file permanently into **Files → On My iPhone** (not iCloud Drive, which evicts uncached files offline!) or **Android → Downloads**. Test opening that local file in **Airplane Mode** right now!",
            "TROUBLESHOOTING OLDER iPADS (iOS 12–15) & BUDGET 2 GB RAM ANDROID TABLETS: Older mobile GPUs may crash or reload tabs when rendering 3D pitched WebGL vector maps alongside long chat histories. On legacy tablets: (a) keep Maps in flat `2D` pitch (`0°`), (b) toggle **High-Contrast (`◐`)** and **Large Text (`A+`)** in the top bar for crisp dark/light readability without heavy blur effects, and (c) use `REFERENCE` or `ECONOMY` mode so responses return in `<1s` before mobile Safari background-tab timeouts.",
            "KINDLE & KOBO E-INK READER SETUP (WEEKS OF SUNLIGHT-READABLE BATTERY LIFE!): E-Ink screens draw **zero power while displaying a static page**! Two ways to use an E-Ink reader with AEGIS: • **Live LAN Lookup:** Enable High-Contrast (`◐`) on AEGIS (removes translucent glassmorphism gradients that dither poorly on 16- shade E-Ink!) and open `http://<HOST_IP>:8421` in Kobo's *Beta Features → Web Browser* or Kindle's *Experimental Browser* (use Emergency Dashboard, Field Manuals & Library!). • **Zero-Wi-Fi Offline Manual Pack:** Print/Save AEGIS's `/api/plans/printable` and key Pillar 1–11 Field Manuals as clean PDFs (`Cmd+P -> Save as PDF`) and copy them over USB into the Kindle `documents/` or Kobo root folder!",
            "MULTI-USER FAMILY CONCURRENCY TIPS ON A SINGLE 16 GB HOST: Up to `15–25` family/shelter browsers can browse Maps, Mega Library (`11.53M` articles), Field Manuals, and Calculators simultaneously with `<50 ms` latency (`lock-free` static/tile routes). If multiple people submit heavy `Ask AEGIS` AI prompts at the exact same second, `MLXLocalEngine` serializes GPU generation safely so Metal never crashes — keep `ECONOMY` (`AEGIS-E4B`, `~30–40 tok/s`) active during multi-user LAN sessions so each person's AI answer finishes in `4–8 seconds`!",
        ),
        verification_checks=("`aegis_phone_companion.html` opens from *On My iPhone* / *Android Downloads* with Airplane Mode ON and Wi-Fi OFF; ORS, Bleach, and Meat-Salting calculators compute offline on the phone."),
        hard_stop_boundaries=("NEVER save emergency offline files solely inside *iCloud Drive*, *Google Drive*, or *OneDrive* mobile folders without marking **'Keep Downloaded / Make Available Offline'** — cloud-stub files become unreadable 0-byte placeholders the moment cellular towers go dark!"),
        keywords=("iphone", "ipad", "android", "tablet", "tablet antigo", "kindle", "kobo", "e-ink", "eink", "ereader", "safari", "chrome mobile", "icloud", "modo avião", "airplane mode", "poupar bateria", "home screen", "pwa"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-22",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Security Hardening, OPSEC, Full-Disk & USB Encryption (FileVault / LUKS2 / BitLocker / VeraCrypt) & Clean Checkpoint Travel Profile",
        title_pt="Segurança, OPSEC, Encriptação de Disco e USB (FileVault / LUKS2 / BitLocker / VeraCrypt), Rotação de Token LAN e Perfil Limpo de Viagem",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Data-at-Rest Cryptography, Credential Rotation & Operational Privacy Protection",
        required_tools_ideal=("OS Full-Disk Encryption (`FileVault`, `LUKS2`, `BitLocker`) or open-source `VeraCrypt`", "Offline printed recovery key stored separately from laptop"),
        austere_tool_fallbacks=("NO FULL-DISK ENCRYPTION / SHARED COMPUTER FALLBACK: Store all sensitive household medical dependencies, radio callsigns, and cache coordinates strictly inside AEGIS's built-in **`AES-256-GCM` Encrypted Household Memory Vault** (`Section 11 → 🔐 Cyber & AES-256 Vault`), and delete plain-text notes/browser history after each session."),
        step_by_step_procedure=(
            "ENCRYPT BOTH THE HOST SSD AND EVERY BACKUP USB DRIVE AT REST: An unencrypted `exFAT` backup pendrive lost during evacuation exposes your exact food/medication stockpile, GPS water-cache waypoints (`waypoints.gpx`), and family health notes! • **Host SSD:** Enable **FileVault** (macOS *System Settings → Privacy & Security*), **LUKS2** (Linux), or **BitLocker / Device Encryption** (Windows). • **Cross-OS Encrypted Backup USB:** Place the pre-compiled portable `VeraCrypt` binaries (`macOS` + `Windows` + `Linux AppImage`) on a small unencrypted boot partition of your `exFAT` USB, and store `aegis_personal_migration_bundle.tar.gz` + personal PDFs inside an AES-256 `VeraCrypt` `.hc` container file on the same USB!",
            "UNDERSTAND & BACK UP AEGIS'S LOCAL `AES-256-GCM` VAULT KEY: `EncryptedHouseholdMemory` encrypts every note in SQLite using `AES-256-GCM` authenticated encryption. Note that `export_personal_migration_bundle` (`GET /api/system/migration-bundle.tar.gz`) exports authorized vault notes so they re-encrypt cleanly under Computer B's key — therefore **treat every `.tar.gz` migration bundle as sensitive confidential data** and store it inside an encrypted drive/archive (`openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt -in bundle.tar.gz -out bundle.tar.gz.enc`) if handing the USB to a courier!",
            "AUDIT ACTIVE LAN CLIENTS & ROTATE `AEGIS_LAN_TOKEN` IMMEDIATELY IF COMPROMISED: Inspect every IP currently connected to your AEGIS LAN port `8421`: • **macOS:** `lsof -nP -iTCP:8421 -sTCP:ESTABLISHED` • **Linux:** `ss -tn state established '( sport = :8421 )'` • **Windows:** `Get-NetTCPConnection -LocalPort 8421 -State Established`. To revoke all existing LAN phone cookies immediately, restart AEGIS with a new `AEGIS_LAN_TOKEN` (existing `aegis_lan_session` cookies are HMAC/token-matched and invalidate instantaneously!).",
            "CLEAN 'TRAVEL / CHECKPOINT' PROFILE (ZERO PERSONAL DATA EXPOSURE): If traveling or lending a laptop to an external community team where you want full AEGIS survival/medical/engineering knowledge available **without exposing your private household inventory, waypoints, or vault**, start AEGIS against a clean isolated temporary database and waypoint path:\n`AEGIS_DB_PATH=/tmp/clean_public_aegis.db ./run_aegis_offline.sh --lan` (all 11.53M library articles, 68 manuals, 35 calculators, and maps work 100%, with zero personal household records loaded!).",
        ),
        verification_checks=("Full-disk encryption reports active (`fdesetup status` -> `FileVault is On` on macOS; `manage-bde -status` on Windows); active TCP connections on `:8421` match only recognized household IPs."),
        hard_stop_boundaries=("WRITE DOWN YOUR FILEVAULT / BITLOCKER / LUKS / VERACRYPT RECOVERY PASSPHRASE ON WATERPROOF PAPER IN A SEALED ENVELOPE — forgetting your encryption password offline with zero cloud account recovery permanently locks you out of your survival workstation!"),
        keywords=("segurança", "security", "opsec", "encriptação", "encryption", "aes-256", "filevault", "bitlocker", "luks", "veracrypt", "openssl enc", "privacidade", "roubo", "checkpoint", "travel mode", "revogar token", "clientes conectados"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-23",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D23",
        title_en="Extreme Low-Battery (<10%), Corrupted Python .venv, Malformed SQLite Database & Bare-Metal Emergency Recovery Runbook (Law 8)",
        title_pt="Recuperação Extrema de Emergência: Bateria Crítica (<10%), .venv Corrompido, Erro 'database disk image is malformed' no SQLite e Modo Bare-Metal",
        safety_class="AMBER",
        time_horizon="0-5 minutes",
        source_doc_id="NIST-SP800-184-RECOVERY",
        source_section="Graceful Degradation, Bare-Metal CLI Execution & B-Tree Database Salvage",
        required_tools_ideal=("Any working shell (`zsh`, `bash`, `cmd`, or `powershell`) + Python 3.11+ interpreter + `sqlite3` CLI"),
        austere_tool_fallbacks=("EVEN IF FASTAPI, UVICORN, PYDANTIC, PINT AND SQLITE ALL FAIL AT 3% BATTERY: Open `dist/seed_pack/` or `knowledge/source_registry/seed_sources.json` and `edge_runtime/references/field_manuals.py` directly in **any plain-text viewer (`less`, `Notepad`, `TextEdit`, `grep`)** — every verified protocol, WHO ORS formula, chlorine table, and red-flag stop condition is stored in human-readable UTF-8 text without proprietary binary obfuscation!"),
        step_by_step_procedure=(
            "SCENARIO 1 — CRITICAL `<10%` LAPTOP BATTERY EMERGENCY TRIAGE (MAXIMIZE EVERY MILLIWATT!): (1) Immediately drop screen brightness to `1–2 ticks` (display backlight is 50% of idle draw!), turn OFF Bluetooth, turn OFF Wi-Fi (unless serving a 2-minute phone download), and enable OS Low Power Mode. (2) Do **NOT** load 4B/12B LLM weights into GPU RAM! Run Zero-LLM Emergency Smoke Mode (`18 MB RAM`, `<15 ms` startup, zero Metal GPU draw): `./run_aegis_offline.sh --emergency` (or `--no-llm`). (3) Export `aegis_phone_companion.html` to a charged phone and shut the laptop down completely (`shutdown -h now`) rather than sleeping!",
            "SCENARIO 2 — HEADLESS DIRECT CLI CALCULATOR & SEARCH EXECUTION (IF BROWSER OR UVICORN FAILS): You can run every deterministic safety calculator and manual search directly from the terminal in `<0.15s` without starting any web server:\n`PYTHONPATH=. .venv/bin/python -c \"from edge_runtime.calculators import build_default_tool_registry; r=build_default_tool_registry(); print(r.execute('water_chlorination_calculator', {'volume_liters': 20, 'naocl_concentration_percent': 5.0, 'water_clarity': 'clear'}))\"`\nOr search all 68 Field Manuals in pure terminal text:\n`PYTHONPATH=. .venv/bin/python -c \"from edge_runtime.references.field_manuals import search_field_manuals; [print(m['manual_id'], m['title_pt'], '\\n', '\\n '.join(m['step_by_step_procedure'])) for m in search_field_manuals('torniquete hemorragia')[:2]]\"`.",
            "SCENARIO 3 — `sqlite3.DatabaseError: database disk image is malformed` AFTER SUDDEN POWER LOSS: AEGIS protects the signed golden corpus (`dist/seed_pack/aegis_seed_corpus.db`) by copying it to `dist/tmp/aegis_runtime_working.db` and storing user data in `dist/tmp/aegis_user_state.db`. (a) **If `aegis_runtime_working.db` is corrupted:** simply delete `dist/tmp/aegis_runtime_working.db*` and restart AEGIS — it automatically clones a fresh verified copy from `dist/seed_pack/aegis_seed_corpus.db`!Verify golden seed integrity first with `.venv/bin/python scripts/verify_pack_integrity.py`. (b) **If `aegis_user_state.db` is corrupted:** salvage intact B-tree pages via `sqlite3 dist/tmp/aegis_user_state.db \".recover\" | sqlite3 dist/tmp/aegis_user_state_fixed.db && mv dist/tmp/aegis_user_state_fixed.db dist/tmp/aegis_user_state.db`.",
            "SCENARIO 4 — BROKEN `.venv` AFTER OS UPGRADE (`dyld: Library not loaded: @opt/homebrew/opt/python...`): When a macOS/Linux system upgrade replaces the underlying minor Python binary, `.venv/bin/python` symlinks dangle. Fix offline in 45 seconds using your cached `dist/wheels_<os>` wheelhouse: `rm -rf .venv && python3 -m venv .venv && .venv/bin/pip install --no-index --find-links=dist/wheels_<os> -e \".[ingestion,ui]\"`.",
        ),
        verification_checks=("`sqlite3 dist/seed_pack/aegis_seed_corpus.db \"PRAGMA integrity_check;\"` returns `ok`; `./run_aegis_offline.sh --emergency` completes in `<50 ms`."),
        hard_stop_boundaries=("NEVER delete or overwrite `dist/seed_pack/aegis_seed_corpus.db` or `dist/knowledge_packs/*` while attempting manual repairs — always operate on copies inside `dist/tmp/` so your Ed25519-signed golden master remains intact!"),
        keywords=("bateria fraca", "low battery", "3% battery", "5% battery", "emergência", "emergency mode", "malformed", "database disk image is malformed", "corrompido", "corrupted", "dyld", "library not loaded", "venv quebrado", "broken venv", "cli", "terminal", "pragma integrity_check", "bare metal"),
    ),
    AustereFieldManual(
        manual_id="FM-AEGIS-24",
        pillar="aegis_platform_setup_lan_migration",
        domain_id="D01",
        title_en="Complete Pre-Crisis Readiness Audit, Air-Gap Blackout Drill & 15-Point Field Acceptance Checklist (Test Before Pulling the Plug)",
        title_pt="Auditoria Completa Pré-Crise, Simulado Real de Apagão (Air-Gap Drill) e Checklist de Aceitação de 15 Pontos (Teste Antes da Emergência!)",
        safety_class="GREEN",
        time_horizon="24-72 hours",
        source_doc_id="ANEPC-PT-EMERG-2024",
        source_section="Operational Readiness Verification, Redundancy Drills & Failover Validation",
        required_tools_ideal=("Primary AEGIS workstation", "At least 1 household smartphone", "64–128 GB `exFAT` backup USB/SSD", "12V router power lead + printed 72h sheet"),
        austere_tool_fallbacks=("10-MINUTE MINIMUM EXPRESS DRILL: If short on time, execute just the 3 non-negotiable physical tests: (1) Turn Wi-Fi OFF, reboot laptop, and run 1 `Ask AEGIS` query + 1 Street Map zoom; (2) Save & open `aegis_phone_companion.html` on your phone in Airplane Mode; (3) Export `aegis_personal_migration_bundle.tar.gz` onto a USB drive."),
        step_by_step_procedure=(
            "PHASE 1 — CRYPTOGRAPHIC & KERNEL AIR-GAP VERIFICATION (5 MIN): Run `make verify-integrity` (must report `[INTEGRITY OK]` across all 13 Ed25519 packs), `make verify-release-notes`, and `./verify_airgap_integrity.sh` (on macOS, proves all 5 runtime layers — Emergency Mode, Ed25519 Packs, 49 Deterministic Calculators/Fault Trees, and Local MLX Inference — pass inside Darwin's `sandbox-exec` kernel network block!).Also open **`🖧 LAN & Setup` -> `🩺 Setup & Network Doctor`** and confirm 0 critical warnings.",
            "PHASE 2 — THE COLD-BOOT WI-FI-OFF AI & MAPS DRILL (10 MIN — CATCHES 95% OF HIDDEN FAILURES!): Physically turn **Wi-Fi OFF** and unplug any internet WAN cable. **Reboot the computer completely** (clears RAM caches!). Start `./run_aegis_offline.sh` (or `run_aegis_windows.ps1`). Verify: (1) `Ask AEGIS` answers a question in `ECONOMY` (`AEGIS-E4B`) and a clinical question (`MedGemma-2-E4B`) without throwing a missing-tokenizer `HF_HUB_OFFLINE` error; (2) **Offline Maps** zooms to zoom `14+` on **your actual home street**, computes a blocked-bridge detour route to your nearest hospital/water point, and shows meter elevation when moving the cursor; (3) **Mega Library** opens a full article from Wikipedia/WikiMed/iFixit.",
            "PHASE 3 — MULTI-DEVICE ZERO-INTERNET LAN & PHONE COMPANION DRILL (10 MIN): Plug your home Wi-Fi router into your `12V` emergency battery (with fiber/ISP WAN unplugged!). Restart AEGIS with `AEGIS_LAN_TOKEN=teste-2026 ./run_aegis_offline.sh --lan`. Put your smartphone in **Airplane Mode + Wi-Fi ON**, join the router, scan the Pairing QR Code in `🖧 LAN & Setup`, and verify Maps + Ask AEGIS load on the phone. Download `aegis_phone_companion.html` to *On My iPhone / Downloads*, turn phone Wi-Fi OFF, and verify the standalone HTML app opens and calculates ORS & bleach doses with zero radios active!",
            "PHASE 4 — PERSONAL DATA CUSTOMIZATION, COLD BACKUP & PAPER KIT (5 MIN): (1) Log your actual household water, food, fuel, battery Wh, and critical medications in **Section 7 (Survival Inventory)** and equipment serials/pinouts in **Section 11 (AES-256 Vault)**, plus upload your actual inverter, generator, vehicle, and local civil-protection PDFs in **Section 4 (Technical Library)**. (2) Export `aegis_personal_migration_bundle.tar.gz` + pre-downloaded `dist/wheels_<os>` onto your `exFAT` backup SSD (and store in a sealed waterproof/metal container). (3) Print physical paper copies of `/api/plans/printable` and tape your router's `12V` polarity + LAN IP/PIN card directly onto the router underside!",
        ),
        verification_checks=("All 4 Drill Phases completed with physical Wi-Fi internet disconnected; cold-boot MLX, street routing, smartphone Airplane-Mode HTML, `exFAT` backup SSD, and printed 72h sheets verified."),
        hard_stop_boundaries=("NEVER wait for an actual hurricane, wildfire, or grid collapse to test `--lan`, 12V router barrel polarity, or cold-boot AI weights for the first time — uncached HuggingFace files or a `Public` Windows firewall rule cannot be downloaded once the grid is down!"),
        keywords=("checklist", "simulado", "drill", "teste offline", "pre-crisis", "pré-crise", "auditoria", "readiness", "preparação", "aceitação", "testar sem internet", "airgap drill", "verificar tudo", "setup doctor", "diagnóstico"),
    ),
    # ==========================================================================
    # 12. EMP, OVERLAND NAVIGATION, MOBILE WATER, AUSTERE TRAUMA & PFA (10)
    # ==========================================================================
    AustereFieldManual(
        manual_id="FM-EMP-01",
        pillar="heating_firewood_stoves",
        domain_id="D09",
        title_en="EMP & Grid-Collapse Hardware Triage, Vehicle Diagnosis & Improvised Faraday Shielding",
        title_pt="Triagem Pós-EMP / Apagão Prolongado, Diagnóstico Automóvel e Gaiola de Faraday Improvisada",
        safety_class="RED",
        time_horizon="0-5 minutes",
        source_doc_id="IEC-60364-NEC690-PV",
        source_section="Surge Isolation, Grid-Collapse Safety & Conductive Enclosure Principles",
        required_tools_ideal=("Galvanized steel tight-lid trash can or soldered copper/steel ammo can (conductive gasket)", "Cardboard/closed-cell foam dielectric liner", "Digital multimeter + spare 12V fuses", "Battery-powered AM/SW/NOAA weather radio"),
        austere_tool_fallbacks=("When no certified MIL-STD-188-125 enclosure exists, wrap powered-off electronics inside a dry zip-bag + 3 layers of cardboard insulation completely inside a clean galvanized steel trash can with bare-metal lid rim taped continuously with conductive aluminum HVAC foil tape (NEVER wrap bare devices directly against metal!)."),
        step_by_step_procedure=(
            "UNPLUG SURVIVING ELECTRONICS IMMEDIATELY AFTER GRID LOSS: High-altitude EMP (E1 fast nanosecond pulse + E3 slow geomagnetically induced grid surge) or regional solar-storm CME destroys grid transformers first and sends violent secondary voltage spikes down wall outlets and long rooftop antenna/Ethernet cables. Unplug inverters, laptops, chargers, and external antennas immediately.",
            "SYSTEMATIC VEHICLE & SMALL-ENGINE TRIAGE BEFORE ABANDONING A CAR: Empirical EMP commission testing showed many unplugged/modern vehicles do NOT permanently die — some suffer tripped ECU latches or blown main fuses! Before abandoning a stalled car on a highway: (1) Turn ignition OFF, wait 60 seconds, retry once; (2) Disconnect the 12V battery NEGATIVE (-) terminal for 10–15 minutes to hard-reset latched ECU/immobilizer modules; (3) Inspect the main 80–120A fusible link, ignition/fuel-pump relays, and battery resting voltage (>=12.2 V). Never drain the battery with endless cranking!",
            "IMPROVISED FARADAY CAGE PHYSICS (ZERO GAPS, COMPLETE DIELECTRIC LINING): Electromagnetic E1 shielding requires a continuous 360° conductive metal shell with ZERO unsealed seams/holes larger than ~1 cm AND complete internal electrical insulation (cardboard/wood/foam) so stored radios, SSDs, and chargers never touch the conducting wall. Keep spare AA/AAA/LiFePO4 cells, hand-crank/AM radio, offline USB drives, and a compact solar panel + charge controller inside.",
            "TEST SHIELDING INTEGRITY (LIMITATION AWARE): Place an active FM/mobile phone inside the sealed galvanized can and test signal attenuation — loss of cell bar proves basic RF closure (though NOT formal 50 kV/m E1 certification!). Always seal lid seam with continuous metal-on-metal contact or conductive aluminum tape (NOT non-conductive duct tape).",
            "GRID-DOWN COMMUNICATION & POWER CONSERVATION: Switch AEGIS-M4 to Zero-LLM Dark Reference Mode (<4 W), monitor AM/NOAA civil broadcasts for 3 minutes strictly at the top of the hour, and avoid all downed overhead power lines.",
        ),
        verification_checks=("All critical electronics unplugged from grid/antennas; internal dielectric liner prevents any metal-to-device contact; vehicle 12V battery & main fuses verified before declaring permanent ECU failure."),
        hard_stop_boundaries=("NEVER touch or approach downed utility power lines assuming an EMP/blackout killed the grid permanently — backfeeding portable generators, solar inverters, and automatic substation reclosers re-energize lines lethally without warning!", "NEVER store loaded lithium batteries loose against conductive foil or steel cans (instant dead-short thermal runaway fire!)."),
        keywords=("emp", "electromagnetic pulse", "faraday", "faraday cage", "cme", "solar flare", "blackout", "grid down", "dead car", "ecu reset", "trash can faraday", "surge"),
    ),
    AustereFieldManual(
        manual_id="FM-NAV-01",
        pillar="subsistence_wildlife_fishing",
        domain_id="D15",
        title_en="GPS-Denied Overland Navigation: Topographic Map, Compass, Magnetic Declination & Pace Count",
        title_pt="Navegação Terrestre Sem GPS: Carta Topográfica, Bússola, Declinação Magnética e Conta-Passos",
        safety_class="AMBER",
        time_horizon="1-24 hours",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
        source_section="FM 3-25.26 / FM 21-76 Map Reading, Declination & Dead Reckoning",
        required_tools_ideal=("1:24,000 USGS or 1:25,000 / 1:50,000 topographic paper map (waterproof pouch)", "Liquid-filled baseplate or lensatic magnetic compass", "Protractor / UTM grid reader + pencil", "Ranger pace beads"),
        austere_tool_fallbacks=("Without a compass, establish true East–West line within ~5° using a 1 m shadow-stick (mark pebble at shadow tip, wait 20 min, mark 2nd tip: line from 1st to 2nd stone points West -> East; stand with left foot on 1st stone facing North in Northern Hemisphere), or locate Polaris via Big Dipper pointer stars at night."),
        step_by_step_procedure=(
            "ORIENT MAP & APPLY MAGNETIC DECLINATION (GRID-TO-MAGNETIC RULE): True/Grid North on maps differs from Magnetic North by regional declination (e.g., ~4–6° West in Florida, ~1° West in Portugal, up to 15° East in Western US). Memorize the mnemonic **'East is Least (subtract East declination from True to get Magnetic), West is Best (add West declination to True to get Magnetic)'** — ignoring 10° declination causes a 1.7 km lateral miss every 10 km walked!",
            "SHOOT & FOLLOW AN AZIMUTH WITHOUT STARING AT THE COMPASS: Hold compass level away from belt buckles, rifles, vehicles, or overhead steel powerlines (all deflect the needle 20–90°!). Sight your bearing onto a distinct distant landmark (tall pine, ridge notch, pylon) 200–400 m ahead, pocket the compass, and walk smoothly to that landmark rather than stumbling while staring down.",
            "CALIBRATE YOUR 100-METER PACE COUNT & TERRAIN HANDRAILS: Walk a measured 100 m road segment counting every LEFT footfall ('double-pace', typically 62–68 double-paces on flat ground, 75–85 uphill/with heavy pack). Pair dead reckoning with unmistakable **Handrails** (rivers, powerline corridors, secondary roads, rail trails) and **Catching Features / Backstops** (cross-highway or river past your destination so you know immediately if you overshot!).",
            "DELIBERATE AIMING-OFF TO HIT SMALL TARGETS (BRIDGES / CAMPS): When approaching a specific bridge or camp along a river or road, deliberately aim 10° left or right of the exact bearing so when you hit the river/road you know with 100% certainty which direction to turn along it instead of guessing 50/50.",
            "RESECTION (PINPOINT UNKNOWN LOCATION WITH 2–3 LANDMARKS): Sight magnetic azimuths to 2–3 identifiable terrain features (water tower, radio mast, peak), convert to Grid Back-Azimuths (+/-180°), and draw pencil lines on your topo map — their intersection triangle locates your position.",
        ),
        verification_checks=("Compass needle checked away from vehicles/steel/phones; declination sign verified on map margin; planned corridor includes a clear catching feature and water checkpoints."),
        hard_stop_boundaries=("NEVER rely on outdated offline road overlays as proof that bridges are intact or roads are free of floodwater/wildfire/hazards — visually verify every crossing.", "NEVER mix NAD27 / ED50 / Datum 73 grid coordinates with WGS84 GPS/UTM points (100–300 m fatal rescue offset!)."),
        keywords=("compass", "bússola", "map", "navigation", "navegação", "declination", "azimuth", "azimute", "pace count", "dead reckoning", "gps denied", "utm", "topographic", "resection"),
    ),
    AustereFieldManual(
        manual_id="FM-NAV-02",
        pillar="subsistence_wildlife_fishing",
        domain_id="D17",
        title_en="Overland Evacuation Movement, Secondary Corridors, Cold-Soak Bivouac & Pack-Weight Discipline",
        title_pt="Marcha de Evacuação a Pé, Corredores Secundários, Bivaque Discreto e Disciplina de Mochila",
        safety_class="AMBER",
        time_horizon="24-72 hours",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
        source_section="Overland Movement, Shelter Siting & Energy Conservation",
        required_tools_ideal=("Sub-20% bodyweight pack with padded hipbelt", "Lightweight tarp + hammock/closed-cell pad + mosquito net", "Cold-soak screw-top jar (peanut butter jar)", "Red-lens headlamp + mechanical whistle"),
        austere_tool_fallbacks=("Use a salvaged plastic contractor drum-liner (3 mil) as a waterproof pack liner and emergency bivy/poncho; cold-soak rolled oats, instant rice, or couscous for 2–4 hours inside a sealed jar in your pack so you eat hot-calorie meals with ZERO fire signature or smoke."),
        step_by_step_procedure=(
            "ENFORCE STRICT PACK-WEIGHT CEILING (<=15–20% BODY WEIGHT): Overloaded 25–30 kg packs destroy knees, double water/calorie burn, and cause debilitating blisters by Day 2. Shed redundant heavy metal gear; prioritize (1) 3–4 L water + purification, (2) broken-in boots + 3 wool socks + tape, (3) tarp/insulation/bug protection, (4) compass/paper map, (5) trauma/first-aid, (6) calorie-dense no-cook food (>=450 kcal/100g: nuts, peanut butter, jerky, olive oil).",
            "BYPASS GRIDLOCKED INTERSTATES VIA SECONDARY CORRIDORS: Major interstates rapidly choke with stalled vehicles, heat-radiating asphalt, zero shade, and scarce surface water. Plot parallel county backroads, utility powerline cuts, and rails-to-trails bike paths on your paper/offline map, avoiding bottlenecks (single bridges) during peak daylight congestion.",
            "HEAT & PACE MANAGEMENT (50/10 MARCH RHYTHM): In humid summer heat (>32°C / 90°F), move from 05:30–10:30 and 17:30–20:30, resting completely in deep shaded tree cover during peak solar load (11:00–17:00). Maintain sustainable 3.5–4.5 km/h pace (18–26 km/day loaded); take mandatory 10-minute rests every 50 minutes to hydrate, elevate feet, and air socks.",
            "SAFE DISCREET BIVOUAC SITING (AVOID WIDOWMAKERS & FLASH FLOODS): Pitch camp 100–200 m off trails/roads BEFORE dusk using low-profile earth-tone tarp strung below ridgelines (prevents skyline silhouette and wind chill). ALWAYS look UP for dead hanging 'widowmaker' pine limbs and inspect ground for low flood drainage channels, red fire-ant mounds, and stagnant mosquito swales!",
            "LIGHT, NOISE & SCENT DISCIPLINE: Cook or cold-soak food 100 m away from sleeping tarp (keeps bears/raccoons/hogs away from bedding), pack out all trash, use low-lumen red LED strictly shielded downward inside tarp, and avoid open wood fires at night where smoke/glow carries >1 km.",
        ),
        verification_checks=("Total pack weight verified <=20% body weight; overhead canopy checked free of dead limbs; ground above flood drainage line; water source mapped for next leg."),
        hard_stop_boundaries=("NEVER camp inside dry creek beds, narrow canyons, or floodplains (sudden upstream storms trigger lethal wall-of-water flash floods under clear local skies!).", "NEVER wade across swift moving floodwater deeper than mid-calf (15 cm fast water knocks an adult off balance; pack straps trap submerged swimmers!)."),
        keywords=("evacuation", "evacuação", "bug out", "get home", "trek", "march", "bivouac", "pack weight", "cold soak", "widowmaker", "overland", "secondary road", "stealth camp", "hammock"),
    ),
    AustereFieldManual(
        manual_id="FM-WATER-01",
        pillar="plumbing_wells_sanitation",
        domain_id="D02",
        title_en="Mobile Field Water Procurement & Multi-Barrier Purification (Hollow-Fiber, Boiling, Bleach & Chemical Screening)",
        title_pt="Captação e Purificação de Água em Marcha (Filtros Fibra Oca, Fervura, Lixívia e Triagem Química)",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="WHO-TN-WASH-2013",
        source_section="WHO HWTS Multi-Barrier Field Water Selection & Disinfection",
        required_tools_ideal=("0.1 micron hollow-fiber squeeze filter (e.g., Sawyer Squeeze / Katadyn) + backflush syringe", "Single-wall stainless steel boil pot/canteen", "Plain unscented NaOCl bleach (known label %: 6.0% US / 4.2% PT) or chlorine dioxide tablets + dropper", "Clean cotton bandana / coffee filters"),
        austere_tool_fallbacks=("When filter cartridges clog or freeze-crack: settle muddy water 2 hours (or stir in a pinch of crushed Moringa seed / alum), pour slowly through 4 layers of clean cotton cloth/bandana + charcoal layer to remove suspended silt, then bring to a full rolling boil for >=1 full minute (>=3 min above 2,000 m altitude) — boiling kills 100% of bacteria, viruses, Giardia, and Cryptosporidium!"),
        step_by_step_procedure=(
            "STEP 1 — SOURCE SELECTION & CHEMICAL/TOXIN EXCLUSION FIRST: Rank sources: (1) Clear spring / fast-flowing wooded creek > (2) Large clear lake > (3) Shallow seep dug 1 m beside muddy river bank ('gypsy well' natural sand pre-filter!) > (4) Clean tarp rainwater. HARD REJECT any water showing rainbow fuel/oil sheen, chemical/solvent/sewage odor, bright blue-green cyanobacteria scum (microcystin hepatotoxin!), dead fish, or downstream of highway spills/industrial tanks.",
            "STEP 2 — PRE-FILTER TURBIDITY BEFORE DISINFECTION: Suspended mud/tannins clog 0.1 micron filters in 2 liters AND neutralize chlorine bleach before it kills microbes! Strain through a clean bandana/coffee filter until clear enough to read dark text through the bottle.",
            "STEP 3 — MATCH PURIFICATION BARRIER TO PATHOGEN SPECTRUM: (a) Hollow-fiber 0.1 µm filters (Sawyer/LifeStraw) remove 99.9999% bacteria & protozoa (Giardia/Crypto) — they DO NOT remove tiny viruses (Norovirus/Hepatitis A) or chemicals! In populated/flooded regions, ALWAYS follow hollow-fiber filtration with chemical treatment (NaOCl bleach / ClO2) OR 1-min rolling boil; (b) Plain NaOCl bleach kills bacteria & viruses quickly (30 min; 60 min <10°C) but is weak against Cryptosporidium cysts — combine cloth/hollow-fiber filter + bleach!",
            "STEP 4 — HOLLOW-FIBER FREEZE-CRACK INTERLOCK: NEVER allow a wet hollow-fiber filter (Sawyer/LifeStraw/Katadyn) to freeze below 0°C! Expanding ice silently shatters internal 0.1 µm membrane tubules with ZERO visible external crack, letting raw pathogens stream straight through. Sleep with wet filter in an inner pocket in cold weather; backflush with clean water after every silty fill.",
            "STEP 5 — AVOID CROSS-CONTAMINATION OF CLEAN CONTAINER THREADS: Never dip dirty squeeze pouches into clean pots; loosen cap and flush bottle rim/threads with a splash of already-treated water after chlorination contact time completes.",
        ),
        verification_checks=("Zero oil sheen, chemical smell, or algal bloom; water pre-filtered visibly clear; >=1 min rolling boil OR verified concentration NaOCl + >=30 min wait (60 min cold) completed; hollow-fiber filter confirmed never frozen."),
        hard_stop_boundaries=("BLACK CHEMICAL STOP: Boiling, hollow-fiber filters, iodine, and bleach DO NOT remove gasoline, diesel, herbicides, heavy metals, or blue-green cyanotoxins (boiling actually ruptures cyanobacteria cells releasing MORE toxin!).", "NEVER drink raw swamp/ditch/creek water untreated — Giardia/Cryptosporidium/E. coli diarrhea incapacitates a solo traveler within 48 hours."),
        keywords=("water filter", "sawyer", "lifestraw", "hollow fiber", "purify water", "boil water", "bleach drops", "murky water", "ditch water", "swamp water", "creek water", "field water", "pre-filter", "cryptosporidium", "giardia"),
    ),
    AustereFieldManual(
        manual_id="FM-AUST-03",
        pillar="austere_splinting_dental_hygiene",
        domain_id="D07",
        title_en="Venomous Snakebite Envenomation Management (Pit Vipers & Elapids) — Evidence-Based Stabilization",
        title_pt="Gestão de Mordedura de Cobra Venenosa (Viperídeos e Elapídeos) — Estabilização Baseada em Evidência",
        safety_class="RED",
        time_horizon="0-5 minutes",
        source_doc_id="ERC-FIRSTAID-2021",
        source_section="WHO / Wilderness Medical Society / ERC Envenomation First Aid",
        required_tools_ideal=("Permanent ink skin marker + watch/clock", "Elastic gauze / loose padded immobilization splint", "Clean soap + potable water", "Acetaminophen (paracetamol) ONLY if pain control needed (NEVER NSAIDs!)"),
        austere_tool_fallbacks=("Use charcoal/pen to draw a timed ring around the leading edge of swelling every 15–30 minutes, tear clean shirt strips for a light loose neutral splint (never tight!), and keep the patient carried or walking slowly only if zero transport exists."),
        step_by_step_procedure=(
            "STEP 1 — SCENE SAFETY & IMMEDIATE CALMING (0–2 MIN): Move the casualty quietly out of striking range — DO NOT chase, kill, or handle the snake (severed pit-viper heads retain bite reflexes for up to 60 minutes!). Calm the casualty immediately: panic, running, and elevated heart rate pump venom rapidly through lymphatics.",
            "STEP 2 — STRIP ALL CONSTRICTING ITEMS IMMEDIATELY: Within the first 2 minutes, remove EVERY ring, watch, bracelet, tight boot, and tight pants cuff from the bitten limb. Pit-viper venom (rattlesnake, cottonmouth/water moccasin, copperhead, European viper) causes massive progressive edema that turns rings into limb-amputating tourniquets within 30 minutes!",
            "STEP 3 — NEUTRAL IMMOBILIZATION & TIMED SWELLING BORDER: Wash skin surface gently with clean soap and water and cover with a loose dry sterile dressing. Splint/rest the bitten limb completely still in a comfortable neutral position at or slightly below heart level. Draw a clear pen line along the leading edge of swelling/tenderness with the exact timestamp (`T+15m`, `T+30m`, `T+60m`) to track progression.",
            "STEP 4 — DISTINGUISH PIT VIPER vs. ELAPID (CORAL SNAKE) RED FLAGS: Pit vipers (hemotoxic/cytotoxic) produce severe burning pain, rapid bruising/swelling, nausea, hypotension, and coagulopathy (oozing gums/fang punctures). Coral snakes (elapid neurotoxin) may show minimal initial pain/swelling followed hours later by drooping eyelids (ptosis), double vision, slurred speech, and fatal diaphragmatic respiratory paralysis — monitor breathing continuously for 24h!",
            "STEP 5 — EVACUATE URGENTLY FOR ANTIVENOM & SUPPORTIVE CARE: Antivenom (e.g., CroFab / Anavip in US; Viperfav in EU) is the ONLY definitive reversal therapy. Maintain oral hydration with small sips if conscious and not vomiting; monitor pulse/breathing; if completely cut off from hospitals in collapse, absolute rest, hydration, elevation ONLY to neutral comfort, strict wound infection surveillance, and zero NSAIDs/aspirin are the only evidence-supported austere measures.",
        ),
        verification_checks=("All rings/watches/tight boots removed immediately; limb immobilized gently; swelling border marked with timestamps; zero tourniquet, cut, suction, or ice applied."),
        hard_stop_boundaries=("LETHAL MYTHS STRICTLY PROHIBITED (ERC / WHO / WMS): NEVER cut/incise fang marks (destroys tendons/nerves + massive bleeding!), NEVER suck venom by mouth or commercial 'extractor' syringe (removes <0.04% venom while worsening tissue necrosis!), NEVER apply a tourniquet or tight band on a pit-viper bite (concentrates necrotic venom causing limb amputation!), NEVER pack in ice, NEVER apply electric shock, and NEVER give aspirin, ibuprofen, or alcohol (worsens coagulopathy bleeding!)."),
        keywords=("snakebite", "snake bite", "rattlesnake", "cottonmouth", "water moccasin", "copperhead", "coral snake", "viper", "víbora", "envenomation", "antivenom", "fang", "mordedura de cobra"),
    ),
    AustereFieldManual(
        manual_id="FM-AUST-04",
        pillar="austere_splinting_dental_hygiene",
        domain_id="D07",
        title_en="Austere Penetrating Trauma: MARCH Triage, Tourniquet Limits, 3-Sided Chest Seal & Wound Closure Rules",
        title_pt="Trauma Penetrante em Isolamento: Triagem MARCH, Limites de Torniquete, Selo Torácico e Feridas",
        safety_class="RED",
        time_horizon="0-5 minutes",
        source_doc_id="ERC-FIRSTAID-2021",
        source_section="WHO Basic Emergency Care & ERC Severe Hemorrhage / Penetrating Trauma",
        required_tools_ideal=("Commercial windlass tourniquet (CAT / SOFTT-W)", "Hemostatic gauze (QuikClot / Celox) or compressed plain gauze + elastic pressure bandage", "Vented occlusive chest seal (HyFin / Halo) or heavy plastic + medical tape", "Boiled cooled 0.9% normal saline + nitrile gloves"),
        austere_tool_fallbacks=("If no commercial vented chest seal exists, wipe skin dry of blood/sweat and tape a clean square of thick plastic sheeting, MRE pouch, or foil packaging over the open chest wound on THREE (3) sides only (leaving the bottom dependent edge open as a one-way flutter valve). For junctional wounds (groin/armpit/neck) where tourniquets cannot fit, pack deep into the bleeding cavity with clean gauze and hold unbroken hard manual pressure for >=3–10 minutes."),
        step_by_step_procedure=(
            "FOLLOW MARCH PRIORITY SEQUENCE (0–5 MIN): **M** = Massive extremity/junctional hemorrhage FIRST (kills in 2–3 min!); **A** = Airway (chin-lift/recovery position if breathing); **R** = Respiration (seal open/sucking chest wounds!); **C** = Circulation & shock (lie flat, stop oozing); **H** = Hypothermia prevention (insulate off cold ground & wrap warm — cold blood CANNOT clot!).",
            "EXTREMITY ARTERIAL HEMORRHAGE & TOURNIQUET BOUNDARIES: Apply direct hard pressure first; for uncontrolled life-threatening limb arterial bleeding, apply a commercial >=3.8 cm wide windlass tourniquet 5–7 cm above the wound (or 'high and tight' over clothing if source obscured — NEVER over knee/elbow joints!), tighten until bright bleeding completely stops, lock windlass, and write exact time (`T=14:20`) on forehead/band. Do NOT loosen a properly placed field tourniquet for 'periodic reperfusion' (causes fatal re-bleeding shock!).",
            "OPEN / SUCKING CHEST WOUND (3-SIDED FLUTTER VALVE): Any penetrating torso wound between neck and navel that bubbles, hisses, or sucks air collapses the lung. Seal IMMEDIATELY at the end of EXHALATION with vented chest seal or 3-sided taped plastic square; ALWAYS roll/check the back and armpits for an exit wound! If shortness of breath worsens rapidly, blue lips appear, or veins bulge in the neck (tension pneumothorax), briefly lift ('burp') one corner of the seal during exhalation to let trapped air hiss out, then re-seal.",
            "AUSTERE WOUND IRRIGATION & DELAYED CLOSURE RULE (NEVER SEAL DIRTY WOUNDS!): Once bleeding stops, irrigate lacerations with high-volume lukewarm potable water or boiled cooled 0.9% saline (9 g pure salt / 1 L boiled water). NEVER pour undiluted hydrogen peroxide, rubbing alcohol, or household bleach inside deep open tissue (kills fibroblasts and increases infection!). NEVER glue or suture animal bites, puncture wounds, gunshot/shrapnel tracks, or wounds >6–12 hours old — pack lightly with clean moist-to-dry dressing so purulent drainage can escape!",
            "IMPALED OBJECTS & ABDOMINAL EVISCERATION: NEVER pull out an impaled knife, branch, or rebar (acts as an internal plug — stabilize bulky dressings around it!). For protruding abdominal organs, NEVER push intestines back inside; cover gently with clean gauze soaked in warm boiled 0.9% saline under loose clean plastic to keep moist.",
        ),
        verification_checks=("Bleeding visibly halted; tourniquet time written clearly; front AND back of chest checked for exit wounds; casualty insulated from ground to prevent lethal trauma hypothermia; wound redness border outlined with pen + timestamp."),
        hard_stop_boundaries=("HARD LAYPERSON CLINICAL LOCK (Law 2): Non-clinicians MUST NEVER perform needle chest decompression (thoracentesis), improvised chest tubes, or blind internal surgery (extreme risk of fatally lacerating heart, aorta, or intercostal arteries!).", "NEVER use narrow paracord, wire, or shoelaces as a tourniquet (slices nerves/vessels without occluding arterial flow — minimum band width >=3.8–5 cm!)."),
        keywords=("gunshot", "gsw", "chest wound", "sucking chest wound", "pneumothorax", "chest seal", "tourniquet", "hemorrhage", "bleeding", "march", "stab", "trauma", "peroxide", "wound irrigation", "suturing", "impaled"),
    ),
    AustereFieldManual(
        manual_id="FM-AUST-05",
        pillar="austere_splinting_dental_hygiene",
        domain_id="D17",
        title_en="Multi-Day Foot-March Care, Blisters, Trench Foot, Humid Heatstroke Cooling & Electrolytes",
        title_pt="Cuidados de Marcha Prolongada, Bolhas, Pé de Trincheira, Golpe de Calor Húmido e Eletrólitos",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
        source_section="Foot Hygiene, Environmental Heat Illness & Field Hydration",
        required_tools_ideal=("Merino wool / synthetic moisture-wicking socks (3 rotating pairs — ZERO cotton!)", "Zinc-oxide leukotape / moleskin + alcohol wipe", "WHO ORS sachets (or pure salt + sugar)", "Broad-brim sun hat + cool-water evaporative bandana"),
        austere_tool_fallbacks=("If moleskin/leukotape is gone, smooth high-adhesion duct tape applied cleanly over a thin piece of gauze on the FIRST warm friction hot-spot prevents skin shear; hang damp socks clipped to the outside of your pack while hiking so they dry in sun/breeze before your next 2-hour rotation!"),
        step_by_step_procedure=(
            "STOP AT THE FIRST 'HOT SPOT' (BEFORE A BLISTER FORMS!): On a multi-day evacuation march, untreated foot blisters become crippling cellulitis in 48 hours. The instant you feel localized warmth/rubbing, STOP, remove boot/sock, dry foot completely, and apply smooth wrinkle-free leukotape/moleskin directly over the hot spot (or cut a donut ring around a raised blister).",
            "INTACT vs. PRESSURIZED BLISTER & IMMERSION ('TRENCH') FOOT: Leave small intact blisters UNPOPPED (the intact roof is the best sterile biological bandage). ONLY if a large pressurized blister will inevitably burst under boot load: wash thoroughly with soap/water, disinfect edge + flame-sterilized needle, make 2 tiny pinholes at the low edge, gently express fluid WITHOUT tearing off the protective skin roof, apply plain petroleum jelly/antiseptic margin, and pad with donut tape. In humid swamps/rain (trench foot): air feet dry every 2–3 hours, swap into dry wool socks, and NEVER sleep in wet boots or socks!",
            "HUMID HEAT EXHAUSTION vs. LIFE-THREATENING HEATSTROKE (>32°C / >70% RH): In humid climates (e.g., Florida summer), sweat fails to evaporate cleanly, causing rapid core overheating. Heat Exhaustion (heavy sweating, headache, dizziness, nausea, cramps, alert mind): halt march, move to shade, loosen pack/shirt, wet skin + fan, drink cool ORS sips. **HEATSTROKE (confusion, slurred speech, staggering, irritability, collapse, seizure, or >40°C)** = IMMEDIATE LIFE EMERGENCY: **COOL FIRST!** Immerse torso/limbs in cool shaded stream/tub (keep head safely supported above water!) OR continuously douse head/neck/armpits/groin with cool water + aggressive fanning.",
            "ELECTROLYTE & HYPONATREMIA BALANCE DURING HEAVY MARCHING: Drinking 6–8 L/day of plain water while sweating heavily without replacing sodium causes fatal dilutional hyponatremia (brain swelling mimicking heatstroke!). Pair every 1–2 L of plain water with a WHO ORS packet, salted broth, or salty nuts/jerky (approx. 1/4–1/2 tsp salt + carbohydrates per liter during heavy sweat).",
            "CHAFING & FUNGAL GROIN/FOOT PREVENTION: Wash skin folds daily with clean water + minimal soap, dry completely before sleeping, and apply plain barrier ointment (petroleum jelly / zinc oxide) to high-friction inner thighs before dawn departure.",
        ),
        verification_checks=("Feet inspected and dried at every 2–3 h rest; zero unmonitored spreading redness/pus; urine pale straw yellow (dark amber = dehydrated; headache + sloshing clear water without salt = hyponatremia risk)."),
        hard_stop_boundaries=("NEVER give aspirin, ibuprofen, or acetaminophen to treat environmental heatstroke (antipyretics fail on non-infectious hyperthermia and worsen acute kidney/liver injury!).", "NEVER peel off the detached skin roof of an intact/drained blister (exposes raw dermis to severe Staphylococcus/Streptococcus infection)."),
        keywords=("blister", "bolhas", "foot care", "trench foot", "marching", "hiking", "heatstroke", "heat exhaustion", "golpe de calor", "humidity", "electrolytes", "hyponatremia", "chafing", "moleskin", "socks"),
    ),
    AustereFieldManual(
        manual_id="FM-FIRE-01",
        pillar="heating_firewood_stoves",
        domain_id="D18",
        title_en="Wet-Weather Firecraft, Fatwood/Feather-Stick Prep, Low-Smoke Dakota Fire Hole & Wildland Safety",
        title_pt="Fogo em Tempo Húmido, Lenha Resinosa, Forno Subterrâneo Dakota (Baixo Fumo) e Segurança Florestal",
        safety_class="RED",
        time_horizon="1-24 hours",
        source_doc_id="USARMY-FM21-76-SURVIVAL",
        source_section="Field Expedient Firecraft, Tinder Prep & Concealed Combustion",
        required_tools_ideal=("Bic/butane lighter + ferrocerium rod + steel striker", "Fixed-blade carbon knife (batoning dry core wood)", "Cotton balls coated in petroleum jelly (waterproof tinder)", "Small metal folding trowel/digging stick"),
        austere_tool_fallbacks=("In soaking rain, split standing dead wrist-thick branches lengthwise to expose bone-dry heartwood, shave thin curly 'feather sticks', and harvest resin-saturated orange **fatwood** (*lighter knot* / *pinho resinoso*) from dead pine stumps/lower branch collars — fatwood ignites from a single spark even while dripping wet!"),
        step_by_step_procedure=(
            "STEP 1 — CLEAR MINERAL SOIL & RESPECT WILDFIRE / DUFF HAZARDS: Scrape a 2 m diameter circle completely down to bare mineral dirt/sand (NEVER build fires directly on thick dry pine-needle duff, peat soil, or tree roots — underground peat/root fires smolder invisibly for days and erupt into wildfires!). Build fires strictly OUTDOORS, >=6 m from tents/structures and downwind of sleeping gear.",
            "STEP 2 — WET-WEATHER TINDER & 3-TIER WOOD PYRAMID BEFORE STRIKING A SPARK: Gather 3x more fuel than you think you need BEFORE lighting: (1) Thumb-thick bundle of pencil-lead dry inner twigs/fatwood shavings/birch bark; (2) Pencil-to-thumb dry split heartwood kindling; (3) Wrist-thick seasoned split hardwood. Lay a dry bark/split-stick 'platform raft' underneath the tinder so wet ground mud doesn't wick heat out of the infant flame.",
            "STEP 3 — LOW-SMOKE DAKOTA FIRE HOLE (HIGH HEAT, LOW VISIBILITY, HIGH WIND): In dry firm clay/loam soil (NOT dry peat or sandy root duff!), dig two connected 25–30 cm deep holes spaced 25 cm apart: a 20 cm main vertical burn chamber and a slanted 12 cm air-intake tunnel facing INTO the wind entering the bottom of the burn chamber. The superheated draft burns dry pencil-thin sticks cleanly at high efficiency with minimal visible flame glow or smoke — ideal for boiling water fast in wind.",
            "STEP 4 — AVOID TOXIC SMOKE & EXPLODING WET RIVER STONES: Burn clean seasoned hardwood/pine sticks only. NEVER ring a fire with smooth wet river rocks or porous limestone (trapped internal water flashes to steam and explodes like stone shrapnel into eyes!). NEVER burn Poison Ivy/Oak/Sumac vines or Oleander (inhaling urushiol or oleander smoke causes fatal airway swelling/cardiac arrest!).",
            "STEP 5 — DEAD-OUT COLD-TOUCH EXTINGUISHMENT: Drown coals thoroughly with water, stir ash slurry with a stick, drown again, and hold the back of your bare hand 2 cm over the wet mud — if ANY heat radiates, it is NOT out; never bury live glowing coals under dry dirt/leaves!",
        ),
        verification_checks=("Fire ring cleared to bare mineral soil; zero poison-ivy/oleander vines or wet river stones used; extinguished pit cool to back-of-hand touch before leaving camp."),
        hard_stop_boundaries=("LETHAL CARBON MONOXIDE & TENT FIRE BAN: NEVER light any camp stove, twig stove, alcohol stove, Esbit tablet, or charcoal fire inside a tent, vehicle, shed, or unventilated building!", "NEVER burn Poison Ivy/Sumac vines, Oleander, or treated/painted lumber; NEVER build open fires during Red-Flag extreme wildfire winds."),
        keywords=("fire", "fogo", "wet weather fire", "fatwood", "ferro rod", "feather stick", "dakota fire hole", "dakota hole", "tinder", "campfire", "low smoke", "poison ivy smoke", "river rocks"),
    ),
    AustereFieldManual(
        manual_id="FM-PROT-05",
        pillar="house_protection_hardening",
        domain_id="D24",
        title_en="Civilian De-Escalation, Checkpoint Composure, Supply-Barter Hygiene & Non-Violent Watch",
        title_pt="Desescalada Civil, Postura em Controlos, Troca Segura de Mantimentos e Vigilância Não-Violenta",
        safety_class="AMBER",
        time_horizon="3-30 days",
        source_doc_id="WHO-PFA-2011",
        source_section="Civilian Safety, Conflict De-Escalation & Community Coordination",
        required_tools_ideal=("Pre-agreed household verbal codewords & rendezvous rally points", "Written neighborhood welfare log (consent-gated)", "Low-profile neutral civilian clothing & concealed carry-pouch for IDs/cash", "Whistle + license-exempt two-way radio (FRS/PMR446)"),
        austere_tool_fallbacks=("Use silent visual neighborhood check-in cards in front windows (Green card = OK; Red/Blank = Check-in requested) and scheduled 3-minute radio listening windows on agreed family channels to maintain awareness without broadcasting household supplies or vulnerabilities."),
        step_by_step_procedure=(
            "AVOIDANCE & LOW-PROFILE ('GRAY MAN') DISCIPLINE FIRST: In prolonged infrastructure collapse, avoiding confrontation is exponentially safer than winning one — even a minor laceration or sprain without hospital antibiotics can turn fatal. Wear plain muted everyday weather-appropriate clothing (avoid flashy tactical camouflage or displaying high-value electronics/gear), vary walking routes/times, and observe intersections/crowds from cover for 60 seconds before entering.",
            "VERBAL DE-ESCALATION AT TENSE ENCOUNTERS OR ROADBLOCKS: Keep BOTH hands clearly visible, open, and relaxed at chest/waist level; maintain calm non-threatening distance (>=2–3 m); speak slowly in a low steady tone using non-accusatory phrasing ('We're just trying to check on family and pass through peacefully'); never reach suddenly into pockets or bags without announcing clearly first; calmly disengage and yield disputed ground rather than escalating over replaceable property.",
            "SAFE CIVILIAN BARTER & INFORMATION HYGIENE: Never conduct supply trades inside your own home or reveal your total household stockpile size/storage location! Trade strictly in neutral visible daylight locations with a partner watching from a distance, bring ONLY the exact agreed trade item (high-utility safe items: plain bleach, salt, soap, Bic lighters, AAA batteries, water filters, dry beans), and verify seal integrity on any traded food/water/fuel before accepting.",
            "NON-VIOLENT HOUSEHOLD & NEIGHBORHOOD WATCH ROTATION: Establish structured 2-hour rotating watch shifts paired with mandatory protected 6–8 hour sleep blocks (sleep-deprived sentries hallucinate threats and trigger tragic accidents!). Establish bright passive perimeter awareness (solar motion LEDs, gravel crunch paths, door-chime bells) and NEVER deploy concealed booby-traps or lethal perimeter devices!",
            "COMMUNITY MUTUAL AID MULTIPLIES SURVIVAL: Form trusted small neighborhood cooperatives (3–8 vetted households) to share well-pumping labor, wood-cutting, childcare, elder checks, and radio monitoring under explicit written consent (Domain 24).",
        ),
        verification_checks=("All household members know primary/secondary rally points & duress codewords; sleep-rest schedule prevents >18h fatigue errors; zero illegal traps or unannounced movement near neighbors."),
        hard_stop_boundaries=("NON-WEAPONIZATION & CIVILIAN LAW INVARIANT (Law 2): AEGIS-M4 strictly prohibits improvised weapons, booby-traps, electrified doors/fences, or offensive armed ambush tactics — focus exclusively on lawful avoidance, passive CPTED hardening, verbal de-escalation, and peaceful mutual aid."),
        keywords=("de-escalation", "desescalada", "gray man", "barter", "troca", "checkpoint", "roadblock", "looting", "perimeter watch", "neighborhood", "community", "opsec", "civilian safety"),
    ),
    AustereFieldManual(
        manual_id="FM-PFA-01",
        pillar="house_protection_hardening",
        domain_id="D21",
        title_en="Psychological First Aid (WHO Look-Listen-Link), Acute Panic Grounding & Fatigue Prevention",
        title_pt="Primeiros Socorros Psicológicos (OMS Observar-Ouvir-Ligar), Pânico Agudo e Gestão de Fadiga",
        safety_class="AMBER",
        time_horizon="0-5 minutes",
        source_doc_id="WHO-PFA-2011",
        source_section="WHO Psychological First Aid: Guide for Field Workers (Look-Listen-Link)",
        required_tools_ideal=("Quiet shaded/sheltered sitting space away from chaos", "Potable water + warm blanket", "Written daily routine & shift-rotation schedule", "Pediatric comfort item / paper & pencil"),
        austere_tool_fallbacks=("No tools required: steady calm voice, physical presence, structured breathing count (4-4-4-4), hydration, and delegating one small achievable task immediately restores cognitive control in acute disaster shock."),
        step_by_step_procedure=(
            "ACUTE PANIC / HYPERVENTILATION GROUNDING (0–5 MIN): Panic and hyperventilation rapidly impair decision-making and trigger fatal field errors (forgetting CO ventilation, bolting onto unsafe roads). Move the person out of immediate chaos, sit at eye level, speak in short calm concrete sentences, and pace **4-4-4-4 Box Breathing** together (inhale 4s -> hold 4s -> slow exhale 4s -> hold 4s x 4 cycles) followed by **5-4-3-2-1 Grounding** (name 5 things seen, 4 felt, 3 heard, 2 smelled, 1 concrete next action).",
            "WHO PSYCHOLOGICAL FIRST AID CORE FRAMEWORK (LOOK — LISTEN — LINK): (1) **LOOK**: check physical safety, severe injuries, dehydration/hypothermia, and severe distress/freeze reactions; (2) **LISTEN**: approach calmly, ask what they need right now, listen without pressuring them to recount graphic trauma details ('debriefing' immediately after trauma can worsen PTSD!), and validate normal stress reactions; (3) **LINK**: address immediate basic needs (water, warmth, dry clothes), reunite with family/trusted neighbors, and share ONLY factual verified information (never unverified rumors).",
            "SUPPORTING CHILDREN & OLDER ADULTS IN PROLONGED COLLAPSE: Maintain predictable daily meal/sleep/chore routines; give children honest age-appropriate facts ('The power is out so we are camping together inside and staying safe') plus concrete helper roles (sorting beans, checking thermometer); shield young children from frightening adult arguments or graphic radio reports; ensure older adults keep glasses, hearing aids, mobility canes, and written medication schedules on their person.",
            "MANDATORY SLEEP & FATIGUE SAFETY GATE (>17–24 HOURS AWAKE): Clinical human-factors research proves 17 hours awake degrades judgment equivalent to 0.05% BAC (and 24 hours awake = 0.10% BAC!). Rotate watch/chores strictly so NO exhausted person operates chainsaws, generators, vehicles, fuel transfers, or medical/bleach dosing without a rested double-checker.",
            "SUICIDAL CRISIS / SEVERE PSYCHOSIS RED FLAGS: Never leave a person expressing intent to harm themselves or others alone; quietly secure firearms, sharp tools, and bulk medications; maintain calm continuous companionship; and reach crisis services immediately whenever connectivity exists (US 988/911; PT 112/SNS 24).",
        ),
        verification_checks=("Respiration slowed to steady rhythm; person hydrated and physically warm; next 2-hour concrete routine established; no exhausted (>18h awake) operator handling high-risk tools."),
        hard_stop_boundaries=("NEVER force trauma victims to relive or narrate graphic traumatic events during acute shock; NEVER shame panic responses or use alcohol/unprescribed sedatives to calm acute stress; NEVER leave an actively suicidal individual unsupervised."),
        keywords=("panic", "pânico", "psychological first aid", "pfa", "stress", "trauma", "anxiety", "ansiedade", "fatigue", "fadiga", "sleep deprivation", "children", "crianças", "grounding", "box breathing", "mental health", "grief"),
    ),
)


def _hydrate_manual_supplements(raw_manuals: tuple[AustereFieldManual, ...]) -> tuple[AustereFieldManual, ...]:
    hydrated: list[AustereFieldManual] = []
    for fm in raw_manuals:
        sup = FIELD_MANUAL_LITERATURE_SUPPLEMENTS.get(fm.manual_id, {})
        hydrated.append(
            replace(
                fm,
                reference_specs_table=tuple(sup.get("reference_specs_table", ())),
                portugal_eu_adaptation_notes=tuple(sup.get("portugal_eu_adaptation_notes", ())),
                primary_literature_doc_ids=tuple(sup.get("primary_literature_doc_ids", (fm.source_doc_id,))),
                literature_search_query=str(sup.get("literature_search_query", " ".join(fm.keywords[:5]))),
            )
        )
    return tuple(hydrated)


FIELD_MANUAL_COMPENDIUM: tuple[AustereFieldManual, ...] = _hydrate_manual_supplements(_RAW_FIELD_MANUAL_COMPENDIUM)


def _format_specs_table_text(rows: tuple[dict[str, str], ...]) -> str:
    if not rows:
        return ""
    formatted_rows: list[str] = []
    for row in rows:
        cells = [f"{k}: {v}" for k, v in row.items()]
        formatted_rows.append("[" + " | ".join(cells) + "]")
    return " ".join(formatted_rows)


def manuals_to_atomic_records() -> list[AtomicEvidenceRecord]:
    """Convert all 36 Austere Field Manuals into verified AtomicEvidenceRecords for SQLite FTS5 + 384-d Vector indexing."""
    records: list[AtomicEvidenceRecord] = []
    for fm in FIELD_MANUAL_COMPENDIUM:
        specs_txt = _format_specs_table_text(fm.reference_specs_table)
        pt_txt = " ".join(fm.portugal_eu_adaptation_notes)
        body_parts = [
            f"{fm.title_en} / {fm.title_pt} (Pillar: {PILLAR_METADATA.get(fm.pillar, fm.pillar)} | Horizon: {fm.time_horizon}).",
            "IDEAL TOOLS: " + "; ".join(fm.required_tools_ideal),
            "AUSTERE / MISSING-TOOL FALLBACKS (LAW 9): " + " ".join(fm.austere_tool_fallbacks),
            "VERIFIED STEP-BY-STEP PROCEDURE: " + " ".join(f"({i+1}) {s}" for i, s in enumerate(fm.step_by_step_procedure)),
            "QUANTITATIVE ENGINEERING REFERENCE TABLE: " + specs_txt,
            "PORTUGAL & EU METRIC / REGULATORY ADAPTATION: " + pt_txt,
            "VERIFICATION CHECKS: " + " ".join(fm.verification_checks),
        ]
        body_text = " ".join(p for p in body_parts if p)
        id_keys = [fm.manual_id, fm.domain_id, fm.pillar] + list(fm.primary_literature_doc_ids[:3]) + [k for k in fm.keywords[:10]]
        records.append(
            AtomicEvidenceRecord(
                record_id=f"REC-{fm.manual_id}",
                record_type=AtomicRecordType.PROCEDURE_STEP,
                doc_id=fm.source_doc_id,
                domain_id=fm.domain_id,
                section_or_page=fm.source_section,
                identifier_keys=id_keys[:16],
                title=f"{fm.manual_id} — {fm.title_en} / {fm.title_pt}",
                body_text=body_text[:4800],
                payload={
                    "manual_id": fm.manual_id,
                    "pillar": fm.pillar,
                    "safety_class": fm.safety_class,
                    "time_horizon": fm.time_horizon,
                    "title_pt": fm.title_pt,
                    "primary_literature_doc_ids": list(fm.primary_literature_doc_ids),
                    "reference_specs_rows": len(fm.reference_specs_table),
                },
                applicability_conditions=[
                    f"Time horizon: {fm.time_horizon}",
                    f"Safety classification: {fm.safety_class}",
                    "Civilian offline field reference — obey jurisdiction laws and non-bypassable stop conditions.",
                ] + list(fm.portugal_eu_adaptation_notes[:2]),
                limitations=list(fm.verification_checks),
                contraindications=list(fm.hard_stop_boundaries),
                verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )
        )
    return records


_FM_STOPWORDS = frozenset({
    "the", "and", "for", "with", "without", "from", "into", "that", "this", "what", "when", "where", "which",
    "how", "can", "could", "should", "would", "will", "have", "has", "had", "our", "your", "my", "are", "was",
    "were", "been", "being", "does", "did", "not", "only", "just", "some", "any", "all", "more", "most", "very",
    "many", "much", "days", "day", "hours", "hour", "time", "need", "needs", "make", "making", "build", "building",
    "using", "use", "safe", "safely", "exact", "step", "steps", "left", "after", "before", "over", "under", "while",
    "about", "around", "near", "nearby", "away", "down", "out", "off", "back", "still", "also", "than", "then",
    "como", "para", "com", "sem", "uma", "umas", "uns", "dos", "das", "nos", "nas", "por", "mais", "menos",
    "muito", "pode", "posso", "fazer", "usar", "dias", "horas", "casa", "nosso", "nossa", "esta", "este", "isso",
})


def _tokenize_fm_query(text: str) -> list[str]:
    import re as _re

    raw = [t.lower() for t in _re.findall(r"[a-zA-ZÀ-ÿ0-9]{3,}", text)]
    filtered = [t for t in raw if t not in _FM_STOPWORDS and not t.isdigit()]
    return filtered or raw


def search_field_manuals(
    query: str = "",
    *,
    pillar: str | None = None,
    domain_id: str | None = None,
) -> list[dict[str, Any]]:
    q = query.strip().lower()
    q_tokens = _tokenize_fm_query(q) if q else []
    scored_out: list[tuple[float, dict[str, Any]]] = []

    for fm in FIELD_MANUAL_COMPENDIUM:
        if pillar and fm.pillar != pillar:
            continue
        if domain_id and fm.domain_id != domain_id.upper():
            continue
        score = 1.0
        if q:
            specs_txt = _format_specs_table_text(fm.reference_specs_table)
            title_hay = f"{fm.manual_id} {fm.title_en} {fm.title_pt}".lower()
            kw_hay = " ".join(fm.keywords).lower()
            body_hay = (
                f"{fm.pillar} {fm.domain_id} {' '.join(fm.step_by_step_procedure)} "
                f"{' '.join(fm.austere_tool_fallbacks)} {' '.join(fm.hard_stop_boundaries)} "
                f"{' '.join(fm.verification_checks)} {' '.join(fm.portugal_eu_adaptation_notes)} "
                f"{' '.join(fm.primary_literature_doc_ids)} {specs_txt}"
            ).lower()
            full_hay = f"{title_hay} {kw_hay} {body_hay}"

            exact_hit = q in full_hay
            kw_hits = 0
            title_hits = 0
            body_hits = 0
            import re as _re_fm

            def _tok_in(root: str, hay: str) -> bool:
                if len(root) <= 4:
                    return bool(_re_fm.search(rf"\b{_re_fm.escape(root)}\b", hay))
                return root in hay

            for tok in set(q_tokens):
                roots = {tok}
                if len(tok) >= 5 and tok.endswith("s"):
                    roots.add(tok[:-1])
                if len(tok) >= 6 and tok.endswith("ing"):
                    roots.add(tok[:-3])
                if any(_tok_in(r, kw_hay) for r in roots):
                    kw_hits += 1
                if any(_tok_in(r, title_hay) for r in roots):
                    title_hits += 1
                elif any(_tok_in(r, body_hay) for r in roots):
                    body_hits += 1

            total_tok_hits = kw_hits + title_hits + body_hits
            if exact_hit:
                score = 120.0 + kw_hits * 12.0 + title_hits * 8.0
            elif len(q_tokens) <= 2:
                if total_tok_hits < max(1, len(set(q_tokens))):
                    continue
                score = kw_hits * 14.0 + title_hits * 10.0 + body_hits * 3.0
            else:
                if (kw_hits + title_hits) == 0 or total_tok_hits < 2:
                    continue
                score = kw_hits * 14.0 + title_hits * 10.0 + body_hits * 2.5

        d = asdict(fm)
        d["pillar_title"] = PILLAR_METADATA.get(fm.pillar, fm.pillar)
        d["relevance_score"] = round(score, 2)
        scored_out.append((score, d))

    if q:
        scored_out.sort(key=lambda pair: pair[0], reverse=True)
    return [d for _, d in scored_out]


def get_field_manual(manual_id: str) -> dict[str, Any] | None:
    target = manual_id.strip().upper()
    for fm in FIELD_MANUAL_COMPENDIUM:
        if fm.manual_id == target:
            d = asdict(fm)
            d["pillar_title"] = PILLAR_METADATA.get(fm.pillar, fm.pillar)
            return d
    return None


def get_field_manual_with_literature(
    storage: AegisStorage,
    manual_id: str,
    *,
    max_passages: int = 6,
) -> dict[str, Any] | None:
    """Return the complete Field Manual dossier enriched with verbatim extracted pages & tables from published textbooks."""
    item = get_field_manual(manual_id)
    if item is None:
        return None

    doc_ids: list[str] = list(item.get("primary_literature_doc_ids") or ())
    q_terms = [
        tok
        for tok in str(item.get("literature_search_query", "")).lower().split()
        if len(tok) >= 3 and tok.isalnum()
    ]

    seen_rids: set[str] = set()
    passages: list[dict[str, Any]] = []

    def _append_row(row: Any, match_tier: str) -> None:
        rid = str(row["record_id"])
        if rid in seen_rids or rid.startswith("REC-FM-") or len(passages) >= max_passages:
            return
        seen_rids.add(rid)
        passages.append(
            {
                "record_id": rid,
                "doc_id": str(row["doc_id"]),
                "document_title": str(row["doc_title"]),
                "publisher": str(row["publisher"]),
                "published_at": str(row["published_at"]),
                "license": str(row["license"]),
                "section_or_page": str(row["section_or_page"]),
                "table_or_figure_id": row["table_or_figure_id"],
                "passage_title": str(row["title"]),
                "verbatim_excerpt": str(row["body_text"]),
                "match_tier": match_tier,
            }
        )

    # 1. Primary Textbook Exact-Doc + Keyword Scored Passages (highest precision!)
    if doc_ids:
        placeholders = ",".join("?" for _ in doc_ids)
        rows = storage.conn.execute(
            f"""
            SELECT ae.record_id, ae.doc_id, ae.section_or_page, ae.table_or_figure_id,
                   ae.title, ae.body_text,
                   sd.title AS doc_title, sd.publisher, sd.published_at, sd.license
            FROM atomic_evidence ae
            JOIN source_documents sd ON sd.doc_id = ae.doc_id
            WHERE ae.doc_id IN ({placeholders})
              AND ae.is_test_fixture = 0
              AND ae.verification_status IN ('VERIFIED', 'VERIFIED_WITH_RESTRICTIONS')
              AND ae.record_id NOT LIKE 'REC-FM-%'
            """,
            tuple(doc_ids),
        ).fetchall()

        scored: list[tuple[float, Any]] = []
        for r in rows:
            txt_l = f"{r['title']} {r['body_text']}".lower()
            kw_hits = sum(1 for tok in q_terms if tok in txt_l)
            # Prefer substantive multi-paragraph textbook pages & multi-row tables matching the manual's topic
            len_bonus = min(len(str(r["body_text"])) / 1200.0, 1.5)
            doc_rank = max(0, 3 - doc_ids.index(str(r["doc_id"]))) * 0.4
            scored.append((kw_hits * 2.0 + len_bonus + doc_rank, r))

        scored.sort(key=lambda pair: pair[0], reverse=True)
        # Ensure diversity across linked primary textbooks first, then top score
        picked_docs: set[str] = set()
        for score, r in scored:
            if score >= 2.0 and str(r["doc_id"]) not in picked_docs:
                picked_docs.add(str(r["doc_id"]))
                _append_row(r, "primary_textbook_direct")
        for _, r in scored:
            if len(passages) >= max_passages:
                break
            _append_row(r, "primary_textbook_direct")

    # 2. Fallback / Supplemental FTS5 Search Across All Verified Primary Literature in the Domain
    if len(passages) < max_passages and q_terms:
        fts_hits = storage.search_fts(" ".join(q_terms[:6]), domain_id=str(item["domain_id"]), limit=max_passages * 2)
        for rec, _ in fts_hits:
            if rec.record_id.startswith("REC-FM-") or rec.record_id in seen_rids:
                continue
            sd_row = storage.conn.execute(
                "SELECT title AS doc_title, publisher, published_at, license FROM source_documents WHERE doc_id = ?",
                (rec.doc_id,),
            ).fetchone()
            if sd_row is not None:
                pseudo = {
                    "record_id": rec.record_id,
                    "doc_id": rec.doc_id,
                    "section_or_page": rec.section_or_page,
                    "table_or_figure_id": rec.table_or_figure_id,
                    "title": rec.title,
                    "body_text": rec.body_text,
                    "doc_title": sd_row["doc_title"],
                    "publisher": sd_row["publisher"],
                    "published_at": sd_row["published_at"],
                    "license": sd_row["license"],
                }
                _append_row(pseudo, "domain_literature_fts")

    item["verbatim_literature_passages"] = passages
    item["literature_passages_count"] = len(passages)
    item["literature_sources_count"] = len({p["doc_id"] for p in passages})
    return item
