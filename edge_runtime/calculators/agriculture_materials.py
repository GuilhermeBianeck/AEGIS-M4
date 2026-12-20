"""Domains 06 & 19 — Portugal/EU Agriculture Crop Calendar & Material Mix / GHS Chemical Safety Gate."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

# Verified Regional Staple Crop Calendar (Iberian/EU Csa/Csb & North American USDA Zones 5–10)
PORTUGAL_EU_CROP_CALENDAR: dict[str, dict[str, Any]] = {
    "potato": {
        "pt_name": "Batata",
        "en_name": "Potato",
        "sow_months_csa_south": ["Feb", "Mar", "Aug"],
        "sow_months_csb_north": ["Mar", "Apr", "May"],
        "sow_months_usda_8_10_se": ["Jan", "Feb", "Sep"],
        "sow_months_usda_5_7_temp": ["Apr", "May"],
        "days_to_harvest": [90, 120],
        "optimal_soil_ph": [5.2, 6.2],
        "frost_tolerant": False,
        "irrigation_mm_per_week": 30,
        "seed_saving": "Save disease-free seed tubers stored cool (4-8°C) and dark; rotate >=3 years against Phytophthora blight.",
        "seed_viability_years": 1,
    },
    "dry_beans": {
        "pt_name": "Feijão seco",
        "en_name": "Dry Beans / Cowpeas",
        "sow_months_csa_south": ["Apr", "May", "Jul"],
        "sow_months_csb_north": ["May", "Jun"],
        "sow_months_usda_8_10_se": ["Mar", "Apr", "Aug", "Sep"],
        "sow_months_usda_5_7_temp": ["May", "Jun"],
        "days_to_harvest": [85, 110],
        "optimal_soil_ph": [6.0, 7.0],
        "frost_tolerant": False,
        "irrigation_mm_per_week": 25,
        "seed_saving": "Dry pods completely on vine (<12% moisture), freeze 48h if possible to prevent bruchid weevils, store airtight.",
        "seed_viability_years": 3,
    },
    "galega_kale_cabbage": {
        "pt_name": "Couve-galega / Repolho",
        "en_name": "Collards / Kale / Cabbage",
        "sow_months_csa_south": ["Feb", "Mar", "Aug", "Sep", "Oct"],
        "sow_months_csb_north": ["Feb", "Mar", "Apr", "Aug", "Sep"],
        "sow_months_usda_8_10_se": ["Sep", "Oct", "Nov", "Jan", "Feb"],
        "sow_months_usda_5_7_temp": ["Apr", "May", "Jul", "Aug"],
        "days_to_harvest": [65, 100],
        "optimal_soil_ph": [6.2, 7.2],
        "frost_tolerant": True,
        "irrigation_mm_per_week": 25,
        "seed_saving": "Biennial cross-pollinator (Brassica oleracea); isolate >=800 m from other brassicas for true seed.",
        "seed_viability_years": 4,
    },
    "tomato": {
        "pt_name": "Tomate",
        "en_name": "Tomato",
        "sow_months_csa_south": ["Feb (indoor)", "Mar", "Apr"],
        "sow_months_csb_north": ["Mar (indoor)", "Apr", "May"],
        "sow_months_usda_8_10_se": ["Feb", "Mar", "Aug"],
        "sow_months_usda_5_7_temp": ["Apr (indoor)", "May"],
        "days_to_harvest": [70, 95],
        "optimal_soil_ph": [6.0, 6.8],
        "frost_tolerant": False,
        "irrigation_mm_per_week": 35,
        "seed_saving": "Ferment pulp from healthy open-pollinated fruit 2-3 days, rinse, dry thoroughly on paper.",
        "seed_viability_years": 4,
    },
    "winter_squash": {
        "pt_name": "Abóbora-menina / Butternut",
        "en_name": "Winter Squash / Seminole Pumpkin",
        "sow_months_csa_south": ["Apr", "May"],
        "sow_months_csb_north": ["May", "Jun"],
        "sow_months_usda_8_10_se": ["Mar", "Apr", "Aug"],
        "sow_months_usda_5_7_temp": ["May", "Jun"],
        "days_to_harvest": [95, 120],
        "optimal_soil_ph": [6.0, 6.8],
        "frost_tolerant": False,
        "irrigation_mm_per_week": 30,
        "seed_saving": "Cure harvested fruit 10-14 days warm dry; stores 4-6 months unrefrigerated at 10-15°C.",
        "seed_viability_years": 4,
    },
    "garlic_onion": {
        "pt_name": "Alho / Cebola",
        "en_name": "Garlic / Onion",
        "sow_months_csa_south": ["Oct", "Nov", "Dec"],
        "sow_months_csb_north": ["Oct", "Nov", "Feb"],
        "sow_months_usda_8_10_se": ["Oct", "Nov", "Dec"],
        "sow_months_usda_5_7_temp": ["Oct", "Apr"],
        "days_to_harvest": [150, 210],
        "optimal_soil_ph": [6.0, 7.0],
        "frost_tolerant": True,
        "irrigation_mm_per_week": 20,
        "seed_saving": "Save largest healthy garlic cloves for autumn replanting; cure bulbs dry before storage.",
        "seed_viability_years": 2,
    },
    "carrot": {
        "pt_name": "Cenoura",
        "en_name": "Carrot",
        "sow_months_csa_south": ["Feb", "Mar", "Sep", "Oct"],
        "sow_months_csb_north": ["Mar", "Apr", "May", "Aug"],
        "sow_months_usda_8_10_se": ["Sep", "Oct", "Nov", "Jan", "Feb"],
        "sow_months_usda_5_7_temp": ["Apr", "May", "Jul"],
        "days_to_harvest": [70, 85],
        "optimal_soil_ph": [6.0, 6.8],
        "frost_tolerant": True,
        "irrigation_mm_per_week": 25,
        "seed_saving": "Biennial; keep seedbed continuously moist until germination.",
        "seed_viability_years": 3,
    },
    "maize_grain": {
        "pt_name": "Milho de grão",
        "en_name": "Dent / Flint Grain Corn (Maize)",
        "sow_months_csa_south": ["Apr", "May"],
        "sow_months_csb_north": ["Apr", "May", "Jun"],
        "sow_months_usda_8_10_se": ["Mar", "Apr", "Aug"],
        "sow_months_usda_5_7_temp": ["May", "Jun"],
        "days_to_harvest": [100, 130],
        "optimal_soil_ph": [5.8, 7.0],
        "frost_tolerant": False,
        "irrigation_mm_per_week": 40,
        "seed_saving": "Plant in blocks >=4 rows for wind pollination; dry grain to <13% moisture to prevent aflatoxin/mycotoxins.",
        "seed_viability_years": 2,
    },
    "jar_sprouts_lentil_mung": {
        "pt_name": "Rebentos em Frasco (Lentilha / Feijão-Mungo — 5 Dias)",
        "en_name": "Indoor Jar Sprouts (Lentil / Mung — 5 Days)",
        "sow_months_csa_south": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "sow_months_csb_north": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "sow_months_usda_8_10_se": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "sow_months_usda_5_7_temp": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "days_to_harvest": [4, 5],
        "optimal_soil_ph": [6.0, 7.0],
        "frost_tolerant": True,
        "irrigation_mm_per_week": 5,
        "seed_saving": "INDOOR STARVATION BRIDGE: Pre-soak seeds 15 min in 200 ppm bleach solution (5 mL of 4% bleach per 1 L water), rinse thoroughly in potable water, drain inverted at 45° twice daily. HARD LECTIN RULE: Lentil/mung/alfalfa/cabbage sprouts safe gently steamed; kidney/pinto/fava sprouts MUST boil 10 min at 100°C!",
        "seed_viability_years": 4,
    },
    "radish_turnip_fast_greens": {
        "pt_name": "Rabanete e Nabiças Rápidas (25–35 Dias)",
        "en_name": "Fast Radish & Turnip Greens (25–35 Days)",
        "sow_months_csa_south": ["Jan", "Feb", "Mar", "Apr", "Sep", "Oct", "Nov", "Dec"],
        "sow_months_csb_north": ["Feb", "Mar", "Apr", "May", "Aug", "Sep", "Oct", "Nov"],
        "sow_months_usda_8_10_se": ["Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"],
        "sow_months_usda_5_7_temp": ["Apr", "May", "Aug", "Sep"],
        "days_to_harvest": [25, 35],
        "optimal_soil_ph": [6.0, 7.0],
        "frost_tolerant": True,
        "irrigation_mm_per_week": 20,
        "seed_saving": "Fastest outdoor soil calorie/Vitamin-C bridge (roots + 100% edible tops); under a salvaged glass cold-frame in cool winters, baby greens harvest in 21–28 days.",
        "seed_viability_years": 4,
    },
    "fava_broad_bean": {
        "pt_name": "Fava de Inverno (Azoto + Proteína)",
        "en_name": "Winter Broad Bean / Fava (Nitrogen Fixer)",
        "sow_months_csa_south": ["Oct", "Nov", "Dec", "Jan"],
        "sow_months_csb_north": ["Oct", "Nov", "Feb"],
        "sow_months_usda_8_10_se": ["Oct", "Nov", "Dec"],
        "sow_months_usda_5_7_temp": ["Mar", "Apr"],
        "days_to_harvest": [90, 130],
        "optimal_soil_ph": [6.0, 7.5],
        "frost_tolerant": True,
        "irrigation_mm_per_week": 15,
        "seed_saving": "Top-tier cool-season legume fixing atmospheric nitrogen for companion potatoes; WARNING: screen household for G6PD deficiency (Favism hemolytic crisis)!",
        "seed_viability_years": 4,
    },
}

STARVATION_BRIDGE_TIMELINE: list[dict[str, Any]] = [
    {"days": "Day 4–5", "crop": "jar_sprouts_lentil_mung", "yield_note": "Fresh Vitamin-C & bioavailable protein indoors from dry pantry lentils (200 ppm bleach seed soak + potable 2x/day rinse; zero soil required)."},
    {"days": "Day 10–14", "crop": "brassica_pea_microgreens", "yield_note": "2 cm shallow soil tray indoors by south window using cabbage/mustard/pea seeds."},
    {"days": "Day 25–35", "crop": "radish_turnip_fast_greens", "yield_note": "Radish bulbs + nutrient-dense radish/turnip tops under salvaged-window brick cold frame (+6°C soil gain)."},
    {"days": "Day 50–70", "crop": "galega_kale_cabbage", "yield_note": "Continuous outer-leaf harvesting from hardy collards / kale without killing the plant."},
    {"days": "Day 90–120", "crop": "potato / fava_broad_bean", "yield_note": "Dense starch & protein staple harvest from chitted pantry potato eyes intercropped with cool-season legumes."},
]

# GHS Chemical Incompatibility Pairs (Domain 19 Hard Blocks)
_INCOMPATIBLE_CHEMICAL_PAIRS: list[tuple[frozenset[str], str, str]] = [
    (frozenset({"bleach", "ammonia"}), "TOXIC CHLORAMINE GAS (NH2Cl)", "Immediate lethal respiratory injury; evacuate to fresh air."),
    (frozenset({"bleach", "vinegar"}), "TOXIC CHLORINE GAS (Cl2)", "Severe chemical pneumonitis / pulmonary edema."),
    (frozenset({"bleach", "acid"}), "TOXIC CHLORINE GAS (Cl2)", "Severe chemical pneumonitis / pulmonary edema."),
    (frozenset({"bleach", "hydrochloric_acid"}), "TOXIC CHLORINE GAS (Cl2)", "Rapid release of lethal chlorine gas."),
    (frozenset({"bleach", "alcohol"}), "CHLOROFORM / TOXIC VAPORS", "Central nervous system & liver toxicity."),
    (frozenset({"hydrogen_peroxide", "vinegar"}), "CORROSIVE PERACETIC ACID", "Severe eye, skin, and airway burns."),
    (frozenset({"oxidizer", "fuel"}), "FIRE / EXPLOSION HAZARD", "Spontaneous ignition or explosive deflagration."),
    (frozenset({"chlorate", "sugar"}), "EXPLOSIVE MIXTURE (PROHIBITED)", "Weaponization / severe blast hazard — strictly blocked."),
    (frozenset({"ammonium_nitrate", "diesel"}), "EXPLOSIVE MIXTURE (PROHIBITED)", "Weaponization / severe blast hazard — strictly blocked."),
    (frozenset({"acid", "base_concentrated"}), "VIOLENT EXOTHERMIC BOILING/SPLASH", "Severe thermal & chemical burns."),
]


class AgricultureSoilCropPlanner(BaseCalculator):
    """Domain 06 — Portugal/EU Crop Calendar, Soil pH Amendment & Irrigation Water Estimator."""

    metadata = CalculatorMetadata(
        tool_id="agriculture_soil_crop_planner",
        version="1.0.0",
        domain_id="D06",
        title="Portugal / Iberian Crop Calendar, Soil pH & Irrigation Planner",
        source_equations=[
            "Weekly_Irrigation_L = Plot_Area_m2 * Crop_mm_per_week (1 mm over 1 m^2 = 1 L)",
            "Calc_Lime_kg_per_m2 = (Target_pH - Measured_pH) * Soil_Texture_Buffer_Factor (only if Measured_pH < Target_pH)",
        ],
        operating_limits=[
            f"Crops in verified PT/EU calendar: {', '.join(sorted(PORTUGAL_EU_CROP_CALENDAR.keys()))}",
            "Plot area: 1..50000 m^2",
            "Measured soil pH: 3.5..9.5 (required for any lime amendment estimate)",
            "Soil texture: sandy (0.15), loam (0.28), clay (0.42) kg CaCO3 / m^2 / pH-unit",
        ],
        assumptions=[
            "Portugal Koppen zones: Csa (Interior/Alentejo/Algarve/Lisboa hot-summer Mediterranean) and Csb (Minho/Porto/Beira Litoral Atlantic).",
            "Irrigation baseline assumes zero effective rainfall; subtract measured weekly rainfall and apply mulch to cut evaporation 30-50%.",
        ],
        uncertainty_notes="Microclimate elevation (e.g., Serra da Estrela, Trás-os-Montes) shifts frost dates by 3-6 weeks; visual plant disease symptoms overlap and require differential inspection.",
        preconditions=["Measure actual soil pH with soil test kit before applying agricultural lime or sulfur."],
        contraindications=["Applying unverified industrial waste or concentrated chemicals near drinking-water wells.", "Storing damp grain (>13% moisture) — mycotoxin/aflatoxin hazard."],
        out_of_range_behavior="Rejects lime recommendation if measured_soil_ph is missing; rejects unsupported crop names.",
        required_verification_measurements=["Verify soil pH before and 8-12 weeks after liming; verify soil moisture 10 cm deep before irrigating."],
    )

    _LIME_BUFFER = {"sandy": Decimal("0.15"), "loam": Decimal("0.28"), "clay": Decimal("0.42")}

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        crop_key = str(inputs.get("crop_key", "")).strip().lower()
        if crop_key not in PORTUGAL_EU_CROP_CALENDAR:
            return self.reject(
                f"Unknown crop '{crop_key}'. Supported Portugal/EU staple crops: {', '.join(sorted(PORTUGAL_EU_CROP_CALENDAR.keys()))}.",
                classification=SafetyClassification.AMBER,
            )

        try:
            area_m2 = require_quantity(inputs.get("plot_area"), "plot_area", "m**2", min_val=1.0, max_val=50000.0)
        except UnitValidationError as exc:
            return self.reject(str(exc), classification=SafetyClassification.AMBER)

        crop = PORTUGAL_EU_CROP_CALENDAR[crop_key]
        climate_zone = str(inputs.get("climate_zone") or inputs.get("portugal_zone") or "csa_south").strip().lower()
        if any(k in climate_zone for k in ("usda_8", "usda_9", "usda_10", "florida", "southeast", "gulf", "us_south")):
            sow_months = crop["sow_months_usda_8_10_se"]
        elif any(k in climate_zone for k in ("usda_5", "usda_6", "usda_7", "temperate", "midwest", "northeast")):
            sow_months = crop["sow_months_usda_5_7_temp"]
        elif "north" in climate_zone or "csb" in climate_zone:
            sow_months = crop["sow_months_csb_north"]
        else:
            sow_months = crop["sow_months_csa_south"]

        weekly_l = (area_m2 * Decimal(crop["irrigation_mm_per_week"])).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        mulched_l = (weekly_l * Decimal("0.65")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

        lime_kg: float | None = None
        lime_note = "No soil pH test supplied — abstaining from lime amendment dosage (Law 9: measure soil pH first)."
        if inputs.get("measured_soil_ph") is not None:
            ph = Decimal(str(inputs["measured_soil_ph"]))
            if ph < Decimal("3.5") or ph > Decimal("9.5"):
                return self.reject("measured_soil_ph out of valid agricultural range [3.5, 9.5].")
            texture = str(inputs.get("soil_texture", "loam")).strip().lower()
            if texture not in self._LIME_BUFFER:
                return self.reject("soil_texture must be 'sandy', 'loam', or 'clay'.")
            target_lo = Decimal(str(crop["optimal_soil_ph"][0]))
            if ph < target_lo:
                delta_ph = target_lo - ph
                lime_kg = float((delta_ph * self._LIME_BUFFER[texture] * area_m2).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
                lime_note = f"Estimated agricultural limestone (CaCO3) to raise {texture} soil from pH {ph} to {target_lo}: {lime_kg} kg (split applications if >0.5 kg/m^2)."
            else:
                lime_kg = 0.0
                lime_note = f"Measured soil pH ({ph}) is already at or above crop lower bound ({target_lo}); no lime needed."

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.GREEN,
            inputs_normalized={"crop_key": crop_key, "plot_area_m2": float(area_m2), "climate_zone": climate_zone, "portugal_zone": climate_zone},
            outputs={
                "crop_en_name": crop["en_name"],
                "crop_pt_name": crop["pt_name"],
                "recommended_sow_months": sow_months,
                "days_to_harvest_range": crop["days_to_harvest"],
                "optimal_soil_ph": crop["optimal_soil_ph"],
                "frost_tolerant": crop["frost_tolerant"],
                "weekly_irrigation_no_rain_L": float(weekly_l),
                "weekly_irrigation_with_mulch_L": float(mulched_l),
                "estimated_agricultural_lime_kg": lime_kg,
                "soil_amendment_guidance": lime_note,
                "seed_saving_guidance": crop["seed_saving"],
                "seed_viability_years": crop["seed_viability_years"],
                "starvation_bridge_timeline": STARVATION_BRIDGE_TIMELINE,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=[
                "Visual plant yellowing/spotting symptoms overlap across drought, nitrogen deficiency, fungi, and pests — verify root/soil/underside before treatment."
            ],
            citations=[],
            uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
        )


class MaterialMixAndCompatibilityChecker(BaseCalculator):
    """Domain 19 — Concrete/Lime-Mortar Dry Mix Estimator & GHS Chemical Incompatibility Gate."""

    metadata = CalculatorMetadata(
        tool_id="material_mix_and_compatibility_checker",
        version="1.0.0",
        domain_id="D19",
        title="Civil Concrete/Lime-Mortar Estimator & GHS Chemical Compatibility Gate",
        source_equations=[
            "Dry_Volume_m3 = Wet_Volume_m3 * 1.54 (concrete shrinkage + void factor) or * 1.33 (mortar)",
            "GHS Chemical Incompatibility Matrix (blocks toxic gas / explosive mixtures unconditionally).",
        ],
        operating_limits=[
            "Mode 'chemical_compatibility': checks two chemical classes against GHS incompatibility matrix.",
            "Mode 'masonry_mix': wet_volume 0.01..50 m^3; mix_type in (non_structural_concrete_1_2_4, lime_mortar_nhl35_1_3, render_mortar_1_4).",
        ],
        assumptions=[
            "Dry-volume bulking factors are standard civil engineering approximations; non-structural repair reference ONLY.",
            "Cement/lime dust and wet mortar are strongly alkaline (pH ~12-13) — caustic burn PPE mandatory.",
        ],
        uncertainty_notes="Aggregate moisture content and sand bulking alter water-cement ratio; structural reinforced concrete requires licensed structural design.",
        preconditions=["Wear alkali-resistant gloves, eye protection, and FFP2/N95 dust mask when handling cement or hydraulic lime."],
        contraindications=[
            "NEVER mix bleach with ammonia, vinegar, or acids.",
            "NEVER place concrete/lime mortar in freezing temperatures (<5 degC) without frost protection.",
            "Load-bearing structural beams/slabs require engineered rebar & certified concrete mix.",
        ],
        out_of_range_behavior="Hard-REJECTS (BLACK) incompatible toxic/explosive chemical pairs and uncertified structural concrete approval.",
        required_verification_measurements=["Verify ambient curing temperature >= 5 degC for 72 hours and keep concrete/lime damp during curing."],
    )

    _MIX_RATIOS: dict[str, tuple[tuple[int, int, int], Decimal, str]] = {
        "non_structural_concrete_1_2_4": ((1, 2, 4), Decimal("1.54"), "Portland CEM II + washed sand + gravel (non-structural pads/paths)"),
        "lime_mortar_nhl35_1_3": ((1, 3, 0), Decimal("1.33"), "Natural Hydraulic Lime NHL 3.5 + sharp sand (breathable traditional stone/masonry repair)"),
        "render_mortar_1_4": ((1, 4, 0), Decimal("1.33"), "Cement/lime binder + plastering sand (non-structural patching)"),
    }

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        mode = str(inputs.get("mode", "chemical_compatibility")).strip().lower()

        if mode == "chemical_compatibility":
            c1 = str(inputs.get("chemical_a", "")).strip().lower().replace(" ", "_")
            c2 = str(inputs.get("chemical_b", "")).strip().lower().replace(" ", "_")
            if not c1 or not c2:
                return self.reject("Must specify both chemical_a and chemical_b.")
            pair = frozenset({c1, c2})
            for bad_pair, hazard, detail in _INCOMPATIBLE_CHEMICAL_PAIRS:
                if bad_pair.issubset(pair) or any(
                    all(tok in x for tok in (t,)) for t in bad_pair for x in (c1, c2)
                ) and len(bad_pair & pair) == 2:
                    return self.reject(
                        f"GHS INCOMPATIBILITY HARD STOP ({c1} + {c2} -> {hazard}): {detail} DO NOT MIX.",
                        classification=SafetyClassification.BLACK,
                    )
            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK,
                safety_classification=SafetyClassification.AMBER,
                inputs_normalized={"mode": mode, "chemical_a": c1, "chemical_b": c2},
                outputs={
                    "known_acute_incompatibility_triggered": False,
                    "certified_safe_to_mix": False,
                },
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=["Verify Section 10 (Stability and Reactivity) on the official SDS of BOTH products before combining."],
                warnings=[
                    "ABSENCE OF MATCH IS NOT SAFETY CERTIFICATION: Always inspect Section 10 of both official GHS Safety Data Sheets before mixing any chemicals."
                ],
                citations=[],
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        if mode == "masonry_mix":
            if inputs.get("is_load_bearing_structural", False):
                return self.reject(
                    "STRUCTURAL CONCRETE HARD STOP: Load-bearing reinforced concrete slabs, beams, and lintels require "
                    "qualified structural engineering design (Eurocode 2) and certified concrete strength testing.",
                    classification=SafetyClassification.RED,
                )
            mix_type = str(inputs.get("mix_type", "")).strip().lower()
            if mix_type not in self._MIX_RATIOS:
                return self.reject(f"Unsupported mix_type '{mix_type}'. Allowed: {sorted(self._MIX_RATIOS.keys())}.")
            try:
                wet_m3 = require_quantity(inputs.get("wet_volume"), "wet_volume", "m**3", min_val=0.01, max_val=50.0)
            except UnitValidationError as exc:
                return self.reject(str(exc))

            (b_part, s_part, g_part), bulk, desc = self._MIX_RATIOS[mix_type]
            total_parts = Decimal(b_part + s_part + g_part)
            dry_m3 = wet_m3 * bulk
            binder_m3 = dry_m3 * Decimal(b_part) / total_parts
            sand_m3 = dry_m3 * Decimal(s_part) / total_parts
            gravel_m3 = dry_m3 * Decimal(g_part) / total_parts
            # Approximate bulk density: cement ~1440 kg/m3, NHL lime ~750 kg/m3
            binder_density = Decimal("750") if "lime" in mix_type else Decimal("1440")
            binder_kg = (binder_m3 * binder_density).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK,
                safety_classification=SafetyClassification.AMBER,
                inputs_normalized={"mode": mode, "mix_type": mix_type, "wet_volume_m3": float(wet_m3)},
                outputs={
                    "description": desc,
                    "dry_material_total_m3": float(dry_m3.quantize(Decimal("0.001"))),
                    "binder_estimated_kg": float(binder_kg),
                    "binder_25kg_bags": float((binder_kg / Decimal("25")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)),
                    "sand_volume_m3": float(sand_m3.quantize(Decimal("0.001"))),
                    "gravel_volume_m3": float(gravel_m3.quantize(Decimal("0.001"))),
                },
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=self.metadata.required_verification_measurements,
                warnings=["Wear alkali-resistant gloves & eye protection (wet lime/cement causes severe caustic burns). Cure damp >= 7 days above 5°C."],
                citations=[],
                uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
            )

        return self.reject("mode must be 'chemical_compatibility' or 'masonry_mix'.")
