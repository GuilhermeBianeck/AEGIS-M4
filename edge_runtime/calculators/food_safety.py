"""Domain 05 — Validated USDA/NCHFP Food Preservation Applicability Checker (No Extrapolation)."""

from __future__ import annotations

from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

_USDA_CANNING_CITATION = Citation(
    doc_id="USDA-CANNING-2015",
    title="USDA Complete Guide to Home Canning (Agriculture Information Bulletin No. 539)",
    section_or_page="Guide 1, Guide 3 (Tomatoes), Guide 4 (Vegetables)",
    edition_or_revision="2015 Revised Edition",
    published_at="2015",
    applicability_conditions=[
        "Exact verbatim USDA recipe preparation",
        "Standard Mason jars & validated 2-piece lids",
        "Tested dial gauge or calibrated weighted gauge",
        "Exact site altitude in feet or meters",
    ],
    limitations=[
        "Applies ONLY to explicitly listed validated USDA/NCHFP recipes; unlisted foods or custom modifications are strictly rejected.",
        "Never infer home-canning safety from a pH reading alone.",
    ],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)

# Strictly validated verbatim USDA 2015 reference subset (no extrapolated schedules)
VALIDATED_USDA_RECIPES: dict[str, dict[str, Any]] = {
    "green_beans": {
        "title": "Beans, Snap and Italian (Green Beans) — Hot or Raw Pack",
        "section": "Guide 4, p. 4-6",
        "acidity": "low_acid",
        "allowed_canners": ("pressure_canner",),
        "jar_times_min": {"pint": 20, "quart": 25},
        "dial_gauge_psi": [(2000, 11), (4000, 12), (6000, 13), (8000, 14)],
        "weighted_gauge_psi": [(1000, 10), (10000, 15)],
        "vent_minutes": 10,
        "headspace_cm": 2.5,
        "acidification": None,
    },
    "carrots_sliced": {
        "title": "Carrots, Sliced or Diced — Hot or Raw Pack",
        "section": "Guide 4, p. 4-10",
        "acidity": "low_acid",
        "allowed_canners": ("pressure_canner",),
        "jar_times_min": {"pint": 25, "quart": 30},
        "dial_gauge_psi": [(2000, 11), (4000, 12), (6000, 13), (8000, 14)],
        "weighted_gauge_psi": [(1000, 10), (10000, 15)],
        "vent_minutes": 10,
        "headspace_cm": 2.5,
        "acidification": None,
    },
    "crushed_tomatoes": {
        "title": "Crushed Tomatoes (Mandatory Acidification)",
        "section": "Guide 3, p. 3-6",
        "acidity": "acidified",
        "allowed_canners": ("boiling_water_canner", "pressure_canner"),
        "bwb_base_min": {"pint": 35, "quart": 45},
        "bwb_altitude_add_min": [(1000, 0), (3000, 5), (6000, 10), (10000, 15)],
        "jar_times_min": {"pint": 15, "quart": 15},  # 11 psi dial / 10 psi weighted option
        "dial_gauge_psi": [(2000, 11), (4000, 12), (6000, 13), (8000, 14)],
        "weighted_gauge_psi": [(1000, 10), (10000, 15)],
        "vent_minutes": 10,
        "headspace_cm": 1.25,
        "acidification": "MANDATORY: 1 tbsp bottled lemon juice (5% acidity) or 1/4 tsp citric acid per pint; 2 tbsp bottled lemon juice or 1/2 tsp citric acid per quart.",
    },
    "whole_kernel_corn": {
        "title": "Corn — Whole Kernel (Hot or Raw Pack, Low-Acid)",
        "section": "Guide 4, p. 4-11",
        "acidity": "low_acid",
        "allowed_canners": ("pressure_canner",),
        "jar_times_min": {"pint": 55, "quart": 85},
        "dial_gauge_psi": [(2000, 11), (4000, 12), (6000, 13), (8000, 14)],
        "weighted_gauge_psi": [(1000, 10), (10000, 15)],
        "vent_minutes": 10,
        "headspace_cm": 2.5,
        "acidification": None,
    },
    "potatoes_cubed": {
        "title": "Potatoes, White — Cubed or Whole (Hot Pack Only, Low-Acid)",
        "section": "Guide 4, p. 4-16",
        "acidity": "low_acid",
        "allowed_canners": ("pressure_canner",),
        "jar_times_min": {"pint": 35, "quart": 40},
        "dial_gauge_psi": [(2000, 11), (4000, 12), (6000, 13), (8000, 14)],
        "weighted_gauge_psi": [(1000, 10), (10000, 15)],
        "vent_minutes": 10,
        "headspace_cm": 2.5,
        "acidification": None,
    },
    "beef_pork_strips": {
        "title": "Strips, Cubes, or Chunks of Meat (Beef, Pork, Venison — Low-Acid)",
        "section": "Guide 5, p. 5-6",
        "acidity": "low_acid",
        "allowed_canners": ("pressure_canner",),
        "jar_times_min": {"pint": 75, "quart": 90},
        "dial_gauge_psi": [(2000, 11), (4000, 12), (6000, 13), (8000, 14)],
        "weighted_gauge_psi": [(1000, 10), (10000, 15)],
        "vent_minutes": 10,
        "headspace_cm": 2.5,
        "acidification": None,
    },
    "poultry_boneless": {
        "title": "Chicken or Rabbit — Without Bones (Hot or Raw Pack, Low-Acid)",
        "section": "Guide 5, p. 5-5",
        "acidity": "low_acid",
        "allowed_canners": ("pressure_canner",),
        "jar_times_min": {"pint": 75, "quart": 90},
        "dial_gauge_psi": [(2000, 11), (4000, 12), (6000, 13), (8000, 14)],
        "weighted_gauge_psi": [(1000, 10), (10000, 15)],
        "vent_minutes": 10,
        "headspace_cm": 3.1,
        "acidification": None,
    },
    "applesauce": {
        "title": "Applesauce (High-Acid Fruit — Hot Pack)",
        "section": "Guide 2, p. 2-7",
        "acidity": "high_acid",
        "allowed_canners": ("boiling_water_canner", "pressure_canner"),
        "bwb_base_min": {"pint": 15, "quart": 20},
        "bwb_altitude_add_min": [(1000, 0), (3000, 5), (6000, 10), (10000, 15)],
        "jar_times_min": {"pint": 8, "quart": 10},
        "dial_gauge_psi": [(2000, 6), (4000, 7), (6000, 8), (8000, 9)],
        "weighted_gauge_psi": [(1000, 5), (10000, 10)],
        "vent_minutes": 10,
        "headspace_cm": 1.25,
        "acidification": None,
    },
}


class FoodPreservationValidator(BaseCalculator):
    """Strict USDA/NCHFP process lookup — blocks botulism risk from pH-only or novel schedules."""

    metadata = CalculatorMetadata(
        tool_id="food_preservation_validator",
        version="1.0.0",
        domain_id="D05",
        title="USDA/NCHFP Validated Home Canning Applicability Checker",
        source_equations=[
            "Exact table lookup only (USDA AIB-539, 2015). Zero thermal-schedule extrapolation permitted.",
        ],
        operating_limits=[
            f"Validated recipes in local DB: {', '.join(sorted(VALIDATED_USDA_RECIPES.keys()))}",
            "Jar sizes: pint or quart only",
            "Altitude: 0..10000 ft (0..3048 m), explicit unit mandatory",
        ],
        assumptions=[
            "User follows exact USDA preparation, headspace, venting (10 min), and natural depressurization steps.",
            "Dial pressure gauges must be tested for accuracy annually.",
        ],
        uncertainty_notes="Any deviation in jar size, food density, thickener/fat/starch addition, or under-altitude pressure creates lethal botulism risk.",
        preconditions=[
            "Verify exact site elevation above sea level.",
            "Confirm tested pressure canner (NOT electric multi-cooker / oven / steam canner for low-acid foods).",
        ],
        contraindications=[
            "Inferring home-canning safety solely from a home pH measurement.",
            "Water-bath canning any low-acid food (vegetables, meats, poultry, seafood, soups).",
            "Extrapolating processing times for unlisted or modified recipes.",
        ],
        out_of_range_behavior="Hard-REJECTS (BLACK) unlisted recipes, pH-only requests, wrong canner type, missing/out-of-range altitude, or custom ingredient additions.",
        required_verification_measurements=[
            "Verify steady target pressure/boiling throughout full processing duration.",
            "Verify concave vacuum lid seal 12–24 hours after cooling; discard any unsealed, bulging, foaming, or off-odor jar without tasting.",
        ],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        # Hard-reject pH-only canning approval
        if inputs.get("approve_from_ph_only", False) or (
            inputs.get("measured_ph") is not None and not inputs.get("recipe_key")
        ):
            return self.reject(
                "BOTULISM HARD STOP: Never infer that a food is safe for home canning solely from a reported pH value. "
                "Equilibrium pH, thermal diffusivity, water activity, and validated USDA/NCHFP lethality testing are required.",
                classification=SafetyClassification.BLACK,
            )

        if inputs.get("custom_modifications") or inputs.get("added_thickeners_or_oil"):
            return self.reject(
                "BOTULISM HARD STOP: Adding flour, starch, rice, pasta, oil, dairy, or custom ingredients invalidates "
                "heat-penetration lethality. Cannot extrapolate a safe canning schedule.",
                classification=SafetyClassification.BLACK,
            )

        recipe_key = str(inputs.get("recipe_key", "")).strip().lower()
        if recipe_key not in VALIDATED_USDA_RECIPES:
            return self.reject(
                f"UNVALIDATED RECIPE '{recipe_key or 'missing'}': Not present in verified local USDA/NCHFP process table. "
                "Refusing to generate or extrapolate a thermal processing schedule (Domain 05 / Law 1). "
                f"Supported verified keys: {', '.join(sorted(VALIDATED_USDA_RECIPES.keys()))}.",
                classification=SafetyClassification.BLACK,
            )

        recipe = VALIDATED_USDA_RECIPES[recipe_key]

        jar_size = str(inputs.get("jar_size", "")).strip().lower()
        if jar_size not in recipe["jar_times_min"]:
            return self.reject(
                f"Unsupported jar_size '{jar_size}': validated USDA process specifies only {list(recipe['jar_times_min'].keys())}. "
                "Never extrapolate times for larger jars (e.g., half-gallon).",
                classification=SafetyClassification.BLACK,
            )

        canner_type = str(inputs.get("canner_type", "")).strip().lower()
        if canner_type not in recipe["allowed_canners"]:
            return self.reject(
                f"UNSAFE CANNER TYPE '{canner_type}' for '{recipe_key}' (acidity={recipe['acidity']}): "
                f"requires {recipe['allowed_canners']}. Low-acid foods MUST use a validated pressure canner to destroy C. botulinum spores.",
                classification=SafetyClassification.BLACK,
            )

        try:
            altitude_ft = float(require_quantity(inputs.get("altitude"), "altitude", "ft", min_val=0.0, max_val=10000.0))
        except UnitValidationError as exc:
            return self.reject(
                f"Invalid or missing altitude ({exc}): exact elevation is mandatory for safe canning pressure/time adjustment.",
                classification=SafetyClassification.BLACK,
            )

        if recipe["acidification"] and not inputs.get("acidification_confirmed", False):
            return self.reject(
                f"MANDATORY ACIDIFICATION NOT CONFIRMED for '{recipe_key}': {recipe['acidification']}",
                classification=SafetyClassification.BLACK,
            )

        outputs: dict[str, Any] = {
            "recipe_title": recipe["title"],
            "usda_section": recipe["section"],
            "acidity_class": recipe["acidity"],
            "jar_size": jar_size,
            "canner_type": canner_type,
            "altitude_ft": round(altitude_ft, 1),
            "headspace_cm": recipe["headspace_cm"],
        }

        if canner_type == "pressure_canner":
            gauge_type = str(inputs.get("gauge_type", "")).strip().lower()
            if gauge_type not in ("dial", "weighted"):
                return self.reject(
                    "gauge_type must be explicitly specified as 'dial' or 'weighted' for pressure canning.",
                    classification=SafetyClassification.RED,
                )
            table = recipe["dial_gauge_psi"] if gauge_type == "dial" else recipe["weighted_gauge_psi"]
            max_supported_ft = table[-1][0]
            if altitude_ft > max_supported_ft:
                return self.reject(
                    f"Altitude {altitude_ft:.0f} ft exceeds validated {gauge_type}-gauge table ceiling ({max_supported_ft} ft).",
                    classification=SafetyClassification.BLACK,
                )
            target_psi = next(psi for max_ft, psi in table if altitude_ft <= max_ft)
            outputs.update(
                {
                    "gauge_type": gauge_type,
                    "required_pressure_psi": target_psi,
                    "processing_time_minutes": recipe["jar_times_min"][jar_size],
                    "mandatory_steam_vent_minutes": recipe["vent_minutes"],
                }
            )
        else:
            add_min = next(add for max_ft, add in recipe["bwb_altitude_add_min"] if altitude_ft <= max_ft)
            outputs.update(
                {
                    "processing_time_minutes": recipe["bwb_base_min"][jar_size] + add_min,
                    "altitude_time_adjustment_minutes": add_min,
                    "acidification_requirement": recipe["acidification"],
                }
            )

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.AMBER,
            inputs_normalized={
                "recipe_key": recipe_key,
                "jar_size": jar_size,
                "canner_type": canner_type,
                "altitude_ft": round(altitude_ft, 1),
            },
            outputs=outputs,
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=[
                "Follow the exact USDA Guide procedure verbatim; restart timing from zero if pressure or boil drops below target at any moment.",
            ],
            citations=[_USDA_CANNING_CITATION],
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
        )
