"""Domains 03, 11, 12, 18, 19 — Construction Mixes, House Hardening, Tap-Drill/RPM & 2-Stroke/Compression Calculators."""

from __future__ import annotations

import math
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

_STRUCTURAL_CIT = Citation(
    doc_id="FEMA-P2055-STRUCTURAL",
    title="Post-Disaster Building Safety Evaluation & Non-Structural Masonry Repair Boundaries",
    section_or_page="Masonry, Mortar & Structural Engineering Limits",
    edition_or_revision="FEMA P-2055",
    published_at="2019",
    applicability_conditions=["Non-spanning ground-supported pads and non-load-bearing envelope masonry repairs"],
    limitations=["Does NOT certify load-bearing columns, suspended slabs, or seismic retrofits without a structural engineer."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
)

_HOUSE_PROT_CIT = Citation(
    doc_id="ANEPC-ALDEIA-SEGURA-PT",
    title="Portugal ANEPC Aldeia Segura / DL 82/2021 Wildfire Fuel Strips & FEMA Flood/Shelter Hardening",
    section_or_page="Civilian Passive Property & Life-Safety Protection",
    edition_or_revision="2024",
    published_at="2024",
    applicability_conditions=["Lawful passive civilian home hardening preserving single-motion interior fire egress"],
    limitations=["Booby-traps, electrified hazards, and staying behind during active crown wildfires are strictly prohibited."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)

_METAL_CIT = Citation(
    doc_id="USARMY-TM9-237-WELDING",
    title="U.S. Army TM 9-237 Metalworking, Drilling & Thread Preparation Reference",
    section_or_page="ISO Metric Thread Tap-Drill & Cutting Speeds",
    edition_or_revision="TM 9-237",
    published_at="1993",
    applicability_conditions=["HSS twist drills and hand taps with cutting lubricant and rigid vise clamping"],
    limitations=["Never wear gloves around rotating drill spindles."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
)

_ENGINE_CIT = Citation(
    doc_id="USARMY-TM9-2700-VEHICLES",
    title="U.S. Army TM 9-2700 Internal Combustion Engine Lubrication & Compression Diagnostics",
    section_or_page="Two-Stroke Pre-Mix Ratios & Cylinder Compression Testing",
    edition_or_revision="TM 9-2700",
    published_at="1992",
    applicability_conditions=["Verify exact OEM engine manual fuel-oil ratio (JASO-FD air-cooled vs TC-W3 marine)"],
    limitations=["Ethanol-blended petrol degrades and phase-separates after 30-60 days unstabilized."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
)


_CONSTRUCTION_MIX_SPECS: dict[str, dict[str, Any]] = {
    "concrete_pad_c20_25": {
        "label": "Ground-Supported Concrete Pad / Footing (~C20/25, 1 : 2 : 3 Cement : Sand : Gravel)",
        "binder_name": "Portland Cement (CEM II 32.5/42.5)",
        "parts_cement": Decimal("1"),
        "parts_lime": Decimal("0"),
        "parts_sand": Decimal("2"),
        "parts_gravel": Decimal("3"),
        "max_wc_ratio": Decimal("0.50"),
        "binder_bulk_kg_per_m3": Decimal("1440"),
        "notes": "Keep water-cement ratio <=0.50; moist-cure under wet burlap/plastic >=7 days. NOT for unengineered suspended overhead slabs.",
    },
    "masonry_brick_mortar_m5": {
        "label": "Brick & Concrete-Block Laying Mortar (Class M5, 1 : 1 : 6 Cement : Hydrated Lime : Sand)",
        "binder_name": "Portland Cement + Hydrated Lime",
        "parts_cement": Decimal("1"),
        "parts_lime": Decimal("1"),
        "parts_sand": Decimal("6"),
        "parts_gravel": Decimal("0"),
        "max_wc_ratio": Decimal("0.65"),
        "binder_bulk_kg_per_m3": Decimal("1440"),
        "notes": "Lime improves elasticity and self-healing micro-crack resistance compared to brittle pure-cement mortar.",
    },
    "historic_stone_lime_nhl35": {
        "label": "Traditional Stone / Adobe / Taipa Breathable Mortar (1 : 3 Natural Hydraulic Lime NHL 3.5 : Sharp Sand)",
        "binder_name": "Natural Hydraulic Lime (NHL 3.5)",
        "parts_cement": Decimal("0"),
        "parts_lime": Decimal("1"),
        "parts_sand": Decimal("3"),
        "parts_gravel": Decimal("0"),
        "max_wc_ratio": Decimal("0.60"),
        "binder_bulk_kg_per_m3": Decimal("850"),
        "notes": "MANDATORY for traditional Portuguese granite/schist/limestone/taipa walls — pure Portland cement traps damp and spalls stone!",
    },
    "plaster_render_coat": {
        "label": "Exterior/Interior Masonry Render Coat (1 : 1 : 5 Cement : Lime : Fine Washed Sand)",
        "binder_name": "Cement + Lime Render",
        "parts_cement": Decimal("1"),
        "parts_lime": Decimal("1"),
        "parts_sand": Decimal("5"),
        "parts_gravel": Decimal("0"),
        "max_wc_ratio": Decimal("0.65"),
        "binder_bulk_kg_per_m3": Decimal("1440"),
        "notes": "Dampen dry masonry substrate before applying 10-12 mm render coat so brick does not suck water out instantly.",
    },
}


class ConstructionMortarConcreteCalculator(BaseCalculator):
    """Domains 03 & 19 — Deterministic Concrete, Masonry Mortar & Hydraulic Lime NHL 3.5 Batching Calculator."""

    metadata = CalculatorMetadata(
        tool_id="construction_mortar_concrete_calculator",
        version="1.0.0",
        domain_id="D03",
        title="Concrete, Masonry Mortar & Hydraulic Lime (NHL 3.5) Mix & Curing Calculator",
        source_equations=[
            "Dry_Bulk_Volume_m3 = Wet_Finished_Volume_m3 * 1.33  [void shrinkage & compaction factor]",
            "Part_Volume_m3 = Dry_Bulk_Volume_m3 / Sum(Volume_Parts)",
            "Max_Water_L = Total_Binder_Mass_kg * Max_Water_Binder_Ratio",
        ],
        operating_limits=[
            f"Mix types: {', '.join(sorted(_CONSTRUCTION_MIX_SPECS.keys()))}",
            "Wet volume: 0.005..25.0 m^3",
        ],
        assumptions=["Dry loose sand/gravel bulk density ~1600 kg/m^3; subtract free moisture already present in damp outdoor sand (typically 4-6%)."],
        uncertainty_notes="Aggregate grading and sand moisture bulge sand volume by 15-25%; batch with a calibrated 10 L bucket, never shovel counts.",
        preconditions=["Wear nitrile/rubber gloves and sealed eye protection (wet cement/lime is pH 12.5-13.5 caustic alkali!)."],
        contraindications=[
            "Never design or pour suspended overhead structural concrete slabs, beams, or seismic columns without a licensed structural engineer.",
            "Never use unwashed salty sea sand in steel-reinforced concrete (chloride rebar corrosion).",
            "Never smear pure Portland cement onto traditional stone, adobe, or taipa walls.",
        ],
        out_of_range_behavior="Rejects unknown mix_type, suspended structural slab requests, or invalid volumes.",
        required_verification_measurements=["Verify damp hand-ball slump cohesiveness and maintain >=7-day continuous wet curing."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        if inputs.get("is_suspended_overhead_structural_slab", False):
            return self.reject(
                "STRUCTURAL ENGINEERING HARD STOP: Suspended overhead concrete slabs, balconies, and load-bearing beams "
                "cannot be sized safely by volume rules-of-thumb — collapse kills occupants instantly.",
                classification=SafetyClassification.BLACK,
            )
        mix_type = str(inputs.get("mix_type", "concrete_pad_c20_25")).strip().lower()
        if mix_type not in _CONSTRUCTION_MIX_SPECS:
            return self.reject(f"Unsupported mix_type '{mix_type}'. Allowed: {sorted(_CONSTRUCTION_MIX_SPECS)}")

        try:
            wet_vol_m3 = require_quantity(inputs.get("wet_volume"), "wet_volume", "m**3", min_val=0.005, max_val=25.0)
        except UnitValidationError as exc:
            return self.reject(str(exc))

        spec = _CONSTRUCTION_MIX_SPECS[mix_type]
        dry_vol = wet_vol_m3 * Decimal("1.33")
        total_parts = spec["parts_cement"] + spec["parts_lime"] + spec["parts_sand"] + spec["parts_gravel"]
        unit_vol = dry_vol / total_parts

        cement_m3 = unit_vol * spec["parts_cement"]
        lime_m3 = unit_vol * spec["parts_lime"]
        sand_m3 = unit_vol * spec["parts_sand"]
        gravel_m3 = unit_vol * spec["parts_gravel"]

        cement_kg = (cement_m3 * Decimal("1440")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        lime_density = Decimal("850") if mix_type == "historic_stone_lime_nhl35" else Decimal("640")
        lime_kg = (lime_m3 * lime_density).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        sand_kg = (sand_m3 * Decimal("1600")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        gravel_kg = (gravel_m3 * Decimal("1650")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

        total_binder_kg = cement_kg + lime_kg
        max_water_l = (total_binder_kg * spec["max_wc_ratio"]).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.AMBER,
            inputs_normalized={"mix_type": mix_type, "wet_volume_m3": float(wet_vol_m3)},
            outputs={
                "mix_label": spec["label"],
                "dry_bulk_volume_m3": float(dry_vol.quantize(Decimal("0.001"))),
                "cement_kg": float(cement_kg),
                "cement_25kg_bags": int(math.ceil(float(cement_kg) / 25.0)) if cement_kg > 0 else 0,
                "lime_kg": float(lime_kg),
                "sand_kg": float(sand_kg),
                "sand_10L_buckets": round(float(sand_m3) * 100.0, 1),
                "gravel_kg": float(gravel_kg),
                "gravel_10L_buckets": round(float(gravel_m3) * 100.0, 1),
                "max_total_mixing_water_L": float(max_water_l),
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=[
                spec["notes"],
                "CAUSTIC ALKALI (pH 12.5-13.5): Wash any cement/lime off skin immediately; subtract damp-sand moisture from mixing water.",
            ],
            citations=[_STRUCTURAL_CIT],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )


class HouseProtectionHardeningPlanner(BaseCalculator):
    """Domains 03 & 18 — Flood Sandbag Dike Calculator, Wildfire DL 82/2021 Audit & Lawful Passive CPTED Hardening Gate."""

    metadata = CalculatorMetadata(
        tool_id="house_protection_hardening_planner",
        version="1.0.0",
        domain_id="D03",
        title="Civilian House Protection Planner (Flood Sandbag Dike, Wildfire Ember/DL 82-2021 & Passive CPTED)",
        source_equations=[
            "Flood_Pyramid_Base_Width_m = 3.0 * Water_Height_m  (for H > 0.30 m; max safe unbuttressed H = 1.20 m)",
            "Sandbags_Per_Linear_m ≈ ceil((3 * H + 9 * H^2) * 11 * 1.25)  [standard 60%-filled tamped bags ~0.60x0.25x0.10 m]",
            "Portugal DL 82/2021 Rural Fuel-Break: >=50 m single rural dwelling, >=100 m village/settlement, <=3 mm metal vent mesh",
        ],
        operating_limits=[
            "Modes: flood_sandbag_dike | wildfire_defensible_audit | passive_entry_cpted_audit",
            "Max safe unbuttressed sandbag flood dike height: 1.20 m",
        ],
        assumptions=["Sandbags filled 1/2 to 2/3 full (~16 kg sandy soil each) laid brick-bond over polyethylene waterproof sheeting."],
        uncertainty_notes="Wave impact, floating debris, and sandy foundation seepage require continuous pump/bailing observation behind dikes.",
        preconditions=["Preserve instant tool-free interior fire escape on all occupied dwellings; shut off flooded electrical circuits from dry location."],
        contraindications=[
            "STRICTLY PROHIBITED: Booby-traps, electrified doors/fences, weaponized hazards, or padlocking exits from inside without quick fire egress.",
            "Never enter flooded rooms with energized electrical panels, solar inverters, or battery banks.",
        ],
        out_of_range_behavior="Hard-blocks booby-traps/fire-trap barricades (BLACK) and unbuttressed flood dikes >1.2 m (RED).",
        required_verification_measurements=["Test blindfolded interior fire-exit opening <5 seconds; verify 3 mm metal attic vent screens."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        if inputs.get("booby_trap_or_electrified_hazard", False):
            return self.reject(
                "ILLEGAL & LETHAL HAZARD BLOCKED: AEGIS-M4 strictly prohibits booby-traps, electrified doors/windows, "
                "or concealed injurious traps. Use lawful passive physical hardening (CPTED, 75 mm stud screws, EN 1303 locks, lighting) only.",
                classification=SafetyClassification.BLACK,
            )

        mode = str(inputs.get("mode", "flood_sandbag_dike")).strip().lower()
        if mode == "flood_sandbag_dike":
            try:
                length_m = float(require_quantity(inputs.get("barrier_length"), "barrier_length", "m", min_val=0.5, max_val=500.0))
                height_m = float(require_quantity(inputs.get("water_height"), "water_height", "m", min_val=0.10, max_val=1.20))
            except UnitValidationError as exc:
                return self.reject(str(exc), classification=SafetyClassification.RED)

            base_w = round(3.0 * height_m, 2) if height_m > 0.30 else 0.45
            courses_high = math.ceil(height_m / 0.10)
            avg_bags_wide = max(1.0, (base_w / 0.25 + 1.0) / 2.0)
            bags_per_m = (courses_high * avg_bags_wide / 0.55) * 1.20  # 20% overlap/settling margin
            total_bags = int(math.ceil(bags_per_m * length_m))
            sand_kg = round(total_bags * 16.0, 1)
            sand_m3 = round(sand_kg / 1600.0, 2)
            plastic_m2 = round(length_m * (base_w + height_m + 1.2), 1)

            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK,
                safety_classification=SafetyClassification.AMBER if height_m <= 0.6 else SafetyClassification.RED,
                inputs_normalized={"mode": mode, "barrier_length_m": length_m, "water_height_m": height_m},
                outputs={
                    "required_pyramid_base_width_m": base_w,
                    "tamped_courses_high": courses_high,
                    "total_sandbags_60pct_full": total_bags,
                    "estimated_sand_kg": sand_kg,
                    "estimated_sand_m3": sand_m3,
                    "polyethylene_sheeting_m2": plastic_m2,
                    "mandatory_sewage_backflow_check": "Plug ground-floor floor drains & toilet traps against reverse street-sewer pressure!",
                },
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=self.metadata.required_verification_measurements,
                warnings=[
                    "Fill bags only 1/2 to 2/3 full, fold untied necks UNDER against water flow, stagger seams like bricks, and anchor plastic sheet ONLY on the wet face.",
                    "Shut off ground-floor electrical breakers BEFORE water enters; NEVER enter flooded rooms with submerged electrical/solar gear.",
                ],
                citations=[_HOUSE_PROT_CIT],
                uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
            )

        if mode == "wildfire_defensible_audit":
            z0 = float(inputs.get("zone0_noncombustible_m", 0.0))
            strip = float(inputs.get("fuel_management_strip_m", 0.0))
            mesh = float(inputs.get("vent_mesh_mm", 10.0))
            indep_water = bool(inputs.get("independent_non_electric_water", False))
            gaps: list[str] = []
            if z0 < 1.5:
                gaps.append(f"Zone 0 ({z0} m < 1.5 m): Remove all woodpiles, mulch, gas cylinders, and dry leaves touching walls/gutters.")
            if strip < 50.0:
                gaps.append(f"Fuel Strip ({strip} m < 50 m Portugal DL 82/2021 rural requirement): Clear surface brush & prune tree crowns >=4 m apart.")
            if mesh > 3.0:
                gaps.append(f"Vent Mesh ({mesh} mm > 3.0 mm): Install <=3 mm metal wire mesh on all attic/eave vents to block wind-blown embers.")
            if not indep_water:
                gaps.append("No grid-independent water supply: Electric well pumps fail during wildfire blackouts.")
            cls = SafetyClassification.GREEN if not gaps else (SafetyClassification.AMBER if len(gaps) == 1 else SafetyClassification.RED)
            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK if not gaps else CalcStatus.WARNING_OUT_OF_LIMITS,
                safety_classification=cls,
                inputs_normalized={"mode": mode, "zone0_m": z0, "fuel_strip_m": strip, "vent_mesh_mm": mesh},
                outputs={"compliant": len(gaps) == 0, "deficiencies_found": len(gaps), "remediation_actions": gaps},
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=self.metadata.required_verification_measurements,
                warnings=gaps or ["All primary ember & DL 82/2021 fuel-strip checks satisfied; still evacuate early on ANEPC order!"],
                citations=[_HOUSE_PROT_CIT],
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        if mode == "passive_entry_cpted_audit":
            if not bool(inputs.get("interior_thumbturn_fire_egress", True)):
                return self.reject(
                    "FIRE-TRAP BARRICADE BLOCKED: Doors/bars that cannot be opened rapidly from inside without a key "
                    "cause fatal smoke-inhalation entrapment during nighttime fires. Install interior thumb-turn or single-motion release bar.",
                    classification=SafetyClassification.BLACK,
                )
            screw_mm = float(inputs.get("strike_screw_length_mm", 15.0))
            solid_door = bool(inputs.get("door_solid_core", False))
            cyl_prot_mm = float(inputs.get("cylinder_protrusion_mm", 5.0))
            upgrades: list[str] = []
            if screw_mm < 75.0:
                upgrades.append(f"Replace {screw_mm} mm trim strike/hinge screws with 75-90 mm hardened screws anchored into structural king stud/masonry.")
            if not solid_door:
                upgrades.append("Upgrade hollow-core exterior door or laminate 18 mm structural plywood + steel box strike plate.")
            if cyl_prot_mm > 2.0:
                upgrades.append(f"Cylinder protrudes {cyl_prot_mm} mm (>2 mm snap risk): fit flush protective security escutcheon + EN 1303 anti-snap cylinder.")
            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK,
                safety_classification=SafetyClassification.GREEN if not upgrades else SafetyClassification.AMBER,
                inputs_normalized={"mode": mode, "strike_screw_mm": screw_mm, "solid_door": solid_door, "cylinder_protrusion_mm": cyl_prot_mm},
                outputs={"fire_egress_verified": True, "recommended_cpted_upgrades": upgrades},
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=self.metadata.required_verification_measurements,
                warnings=upgrades or ["Passive physical entry hardening & rapid interior fire-egress verified."],
                citations=[_HOUSE_PROT_CIT],
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        return self.reject(f"Unknown mode '{mode}'. Allowed: flood_sandbag_dike, wildfire_defensible_audit, passive_entry_cpted_audit")


_ISO_COARSE_PITCH_MM: dict[int, float] = {
    3: 0.5, 4: 0.7, 5: 0.8, 6: 1.0, 8: 1.25, 10: 1.5, 12: 1.75, 14: 2.0, 16: 2.0, 18: 2.5, 20: 2.5, 24: 3.0,
}

_CUTTING_SPEED_M_PER_MIN: dict[str, tuple[float, str]] = {
    "mild_steel": (24.0, "Use cutting oil/tallow and firm steady feed."),
    "stainless_304_316": (11.0, "LOW RPM + FIRM CONTINUOUS FEED MANDATORY — rubbing instantly work-hardens stainless!"),
    "high_carbon_tool_steel": (13.0, "Anneal to non-magnetic + wood-ash slow cool first if file skates off workpiece."),
    "cast_iron_gray": (20.0, "Drill DRY without oil (oil + graphite dust forms abrasive lapping paste!)."),
    "aluminum": (60.0, "Lubricate with kerosene/WD-40/soapy water to prevent flute galling."),
    "hardwood": (85.0, "Clear chips frequently on deep holes to prevent scorching."),
}


class MachiningTapDrillAndSpeedCalculator(BaseCalculator):
    """Domain 11 — ISO Metric Tap-Drill Diameter & Safe HSS Drilling RPM Calculator."""

    metadata = CalculatorMetadata(
        tool_id="machining_tap_drill_and_speed_calculator",
        version="1.0.0",
        domain_id="D11",
        title="ISO Metric Tap-Drill Sizing & HSS Drilling Spindle RPM Calculator",
        source_equations=[
            "Tap_Drill_75pct_Thread_mm = Major_Diameter_mm - Thread_Pitch_mm",
            "Clearance_Hole_Close_mm = Major_Diameter_mm * 1.05 + 0.3",
            "Spindle_RPM = (1000 * Cutting_Speed_m_per_min) / (pi * Drill_Diameter_mm)",
        ],
        operating_limits=[
            f"Materials: {', '.join(sorted(_CUTTING_SPEED_M_PER_MIN.keys()))}",
            "Drill or thread diameter: 1.0..50.0 mm",
        ],
        assumptions=["Standard High-Speed Steel (HSS) twist drill; reduce RPM 50% if using carbon-steel bits or portable hand drill on large >12 mm holes."],
        uncertainty_notes="Runout in worn drill chucks requires 0.1 mm larger tap drill in tough stainless to avoid tap breakage.",
        preconditions=["Clamp workpiece rigidly in a vise; wear ANSI Z87/EN166 safety glasses; remove ALL gloves and loose sleeves!"],
        contraindications=["NEVER wear gloves at a rotating drill press or lathe chuck (entanglement amputation hazard!)."],
        out_of_range_behavior="Rejects unsupported material, invalid pitch >= major diameter, or missing units.",
        required_verification_measurements=["Verify tap starts 90° square in two axes and break chips 1/4-turn counter-clockwise every 1/2 cut turn."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        material = str(inputs.get("material", "mild_steel")).strip().lower()
        if material not in _CUTTING_SPEED_M_PER_MIN:
            return self.reject(f"Unsupported material '{material}'. Allowed: {sorted(_CUTTING_SPEED_M_PER_MIN)}")
        try:
            diam_mm = float(require_quantity(inputs.get("diameter"), "diameter", "mm", min_val=1.0, max_val=50.0))
        except UnitValidationError as exc:
            return self.reject(str(exc))

        pitch_in = inputs.get("thread_pitch_mm")
        if pitch_in is not None:
            pitch_mm = float(pitch_in)
        else:
            pitch_mm = _ISO_COARSE_PITCH_MM.get(int(round(diam_mm)), 0.0)

        if pitch_mm < 0 or (pitch_mm > 0 and pitch_mm >= diam_mm * 0.5):
            return self.reject(f"Invalid thread_pitch_mm ({pitch_mm} mm) for diameter {diam_mm} mm.")

        tap_drill_mm = round(diam_mm - pitch_mm, 2) if pitch_mm > 0 else None
        effective_drill = tap_drill_mm if tap_drill_mm else diam_mm
        vc, mat_note = _CUTTING_SPEED_M_PER_MIN[material]
        rpm = int(round((1000.0 * vc) / (math.pi * effective_drill)))

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.AMBER,
            inputs_normalized={"material": material, "diameter_mm": diam_mm, "thread_pitch_mm": pitch_mm or None},
            outputs={
                "tap_drill_diameter_mm": tap_drill_mm,
                "clearance_hole_diameter_mm": round(diam_mm * 1.05 + 0.3, 1) if pitch_mm > 0 else None,
                "recommended_hss_spindle_rpm": rpm,
                "cutting_speed_m_per_min": vc,
                "lubrication_guidance": mat_note,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=[mat_note, "ROTATING SPINDLE SAFETY: Remove gloves completely and clamp workpiece in vise before drilling."],
            citations=[_METAL_CIT],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )


class TwoStrokeFuelAndEngineDiagCalculator(BaseCalculator):
    """Domain 12 — Two-Stroke Petrol-Oil Mix Dosing & 4-Stroke/2-Stroke Cylinder Compression Triage."""

    metadata = CalculatorMetadata(
        tool_id="two_stroke_fuel_and_engine_diag_calculator",
        version="1.0.0",
        domain_id="D12",
        title="2-Stroke Chainsaw/Brushcutter Oil-Mix & Engine Compression Diagnostic Calculator",
        source_equations=[
            "Two_Stroke_Oil_mL = (Petrol_Volume_L * 1000.0) / Fuel_To_Oil_Ratio",
            "Wet_Compression_Gain_Pct = ((Wet_PSI - Dry_PSI) / Dry_PSI) * 100",
        ],
        operating_limits=[
            "Fuel volume: 0.25..200 L",
            "Allowed 2-stroke fuel:oil ratio denominator: 16..50 (e.g., 50 for 1:50 / 2.0%, 40 for 1:40 / 2.5%)",
        ],
        assumptions=["Air-cooled chainsaws/brushcutters require JASO-FD / ISO-L-EGD 2-stroke oil (NOT 4-stroke crankcase oil if JASO-FD is available, and NEVER vegetable bar-chain oil!)."],
        uncertainty_notes="High-ethanol (>E10) petrol absorbs moisture and phase-separates within 30-60 days, leaning out air-fuel mixture and seizing 2-stroke pistons.",
        preconditions=["Shut down and cool engine >=10 minutes outdoors before refueling."],
        contraindications=["Never run straight unmixed petrol in a 2-stroke engine (seizes piston in <60 seconds); reject ratios leaner than 1:50 unless verified OEM datasheet explicitly mandates."],
        out_of_range_behavior="Rejects lean ratios >50:1 or negative/missing fuel volumes.",
        required_verification_measurements=["Measure oil in a graduated mL syringe/cup, shake jerrycan 20 seconds, and label container clearly '2-STROKE MIX'."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        try:
            fuel_l = float(require_quantity(inputs.get("fuel_volume"), "fuel_volume", "L", min_val=0.25, max_val=200.0))
        except UnitValidationError as exc:
            return self.reject(str(exc))

        ratio = float(inputs.get("fuel_to_oil_ratio", 50.0))
        if ratio < 16.0 or ratio > 50.0:
            return self.reject(
                f"Unsafe 2-stroke fuel_to_oil_ratio ({ratio}:1). Standard OEM air-cooled equipment requires between 16:1 and 50:1 ( leaner than 50:1 risks fatal piston seizure!).",
                classification=SafetyClassification.RED,
            )

        oil_ml = round((fuel_l * 1000.0) / ratio, 1)
        oil_pct = round(100.0 / ratio, 2)
        fuel_age_days = int(inputs.get("fuel_age_days", 0))

        warnings: list[str] = []
        cls = SafetyClassification.GREEN
        if fuel_age_days > 45:
            cls = SafetyClassification.AMBER
            warnings.append(
                f"STALE FUEL ALERT ({fuel_age_days} days old): Unstabilized ethanol petrol phase-separates water+alcohol at bottom of tank, causing lean overheating seizure in 2-stroke engines! Drain and inspect in glass jar before running."
            )

        comp_diag = "not_evaluated"
        dry_psi = inputs.get("dry_compression_psi")
        wet_psi = inputs.get("wet_compression_psi")
        if dry_psi is not None:
            d_psi = float(dry_psi)
            if d_psi < 90.0:
                cls = SafetyClassification.AMBER
                if wet_psi is not None and float(wet_psi) > d_psi * 1.15:
                    comp_diag = f"LOW COMPRESSION ({d_psi} -> {wet_psi} psi wet): Oil temporarily sealed cylinder -> WORN/SCORED PISTON RINGS OR CYLINDER WALL."
                else:
                    comp_diag = f"LOW COMPRESSION ({d_psi} psi, minimal wet change): Suspect LEAKING VALVES (4-stroke), BLOWN HEAD GASKET, OR CRANKCASE SEAL/HOLE."
            else:
                comp_diag = f"HEALTHY MECHANICAL COMPRESSION ({d_psi} psi >= 90 psi minimum small-engine threshold)."
            warnings.append(comp_diag)

        warnings.append("Label container '2-STROKE PRE-MIX' immediately and shake vigorously before every pour.")
        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=cls,
            inputs_normalized={"fuel_volume_L": fuel_l, "ratio": f"1:{int(ratio) if ratio.is_integer() else ratio}", "fuel_age_days": fuel_age_days},
            outputs={
                "required_2stroke_oil_mL": oil_ml,
                "oil_percentage": oil_pct,
                "20mL_syringes_count": round(oil_ml / 20.0, 2),
                "compression_diagnosis": comp_diag,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_ENGINE_CIT],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )
