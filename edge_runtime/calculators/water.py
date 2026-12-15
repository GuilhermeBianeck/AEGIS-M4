"""Domain 02 — Deterministic Water Supply Planning & Water Disinfection Safety Calculators."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

_WHO_WATER_CITATION = Citation(
    doc_id="WHO-TN-WASH-2013",
    title="WHO Technical Notes on Drinking-Water, Sanitation and Hygiene in Emergencies (TN01-TN15)",
    section_or_page="TN05 — Emergency Treatment of Drinking-Water at Point of Use / TN09 — Minimum Water Quantity",
    edition_or_revision="Rev 2013",
    published_at="2013-07",
    applicability_conditions=["Biological hazard disinfection only", "Turbidity <5 NTU", "Known plain unscented NaOCl concentration"],
    limitations=["Boiling/chlorination/ordinary filtration DO NOT treat fuel, chemical, heavy-metal, or radiological contamination."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)


class WaterSupplyPlanner(BaseCalculator):
    """WHO/Sphere conservative household potable water reserve and duration calculator."""

    metadata = CalculatorMetadata(
        tool_id="water_supply_planner",
        version="1.0.0",
        domain_id="D02",
        title="Household Potable Water Reserve & Duration Planner",
        source_equations=[
            "Daily_Drinking_L = People * Base_Drinking_L_per_person * Climate_Multiplier + Vulnerable_Extra_L",
            "Daily_Total_Basic_L = People * Total_Basic_L_per_person * Climate_Multiplier + Vulnerable_Extra_L",
            "Survival_Days_Drinking = Stored_Potable_L / Daily_Drinking_L",
        ],
        operating_limits=[
            "People: 1..200",
            "Stored potable water: 0..100000 L",
            "Climate: temperate, hot, extreme_heat, cold",
        ],
        assumptions=[
            "WHO/Sphere minimum drinking baseline: 3.0 L/person/day (temperate), 4.5 L (hot), 6.0 L (extreme heat).",
            "Basic hygiene + cooking + drinking baseline: 15.0 L/person/day (Sphere emergency minimum).",
            "Population planning estimates — NOT individualized medical hydration prescriptions.",
        ],
        uncertainty_notes="Physical exertion, fever, diarrhea, lactation, or hot dry wind substantially increase actual fluid demand.",
        preconditions=["Confirm stored water is actually potable and uncontaminated."],
        contraindications=["Never ration drinking water below physiological minimums for infants, pregnant/lactating individuals, elderly, or febrile patients."],
        out_of_range_behavior="Rejects missing units or negative quantities; flags RED if drinking reserve < 3 days.",
        required_verification_measurements=["Physically inspect container seals, volume, and date/odor before relying on reserve."],
    )

    _CLIMATE_DRINKING_L = {
        "temperate": Decimal("3.0"),
        "cold": Decimal("3.0"),
        "hot": Decimal("4.5"),
        "extreme_heat": Decimal("6.0"),
    }

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        try:
            stored_l = require_quantity(inputs.get("stored_potable_water"), "stored_potable_water", "liter", min_val=0.0, max_val=100000.0)
        except UnitValidationError as exc:
            return self.reject(str(exc))

        people = inputs.get("num_people")
        if not isinstance(people, int) or isinstance(people, bool) or not (1 <= people <= 200):
            return self.reject("num_people must be an integer between 1 and 200.")

        climate = str(inputs.get("climate", "temperate")).strip().lower()
        if climate not in self._CLIMATE_DRINKING_L:
            return self.reject("climate must be one of: temperate, cold, hot, extreme_heat.")

        vulnerable_count = inputs.get("vulnerable_occupants", 0)
        if not isinstance(vulnerable_count, int) or isinstance(vulnerable_count, bool) or not (0 <= vulnerable_count <= people):
            return self.reject("vulnerable_occupants must be an integer between 0 and num_people.")

        drinking_per_person = self._CLIMATE_DRINKING_L[climate]
        extra_vuln = Decimal(vulnerable_count) * Decimal("1.0")
        daily_drinking = (Decimal(people) * drinking_per_person + extra_vuln).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        daily_full_wash = (Decimal(people) * Decimal("15.0") + extra_vuln).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        days_drinking_only = (stored_l / daily_drinking).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        days_full_wash = (stored_l / daily_full_wash).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        warnings: list[str] = []
        cls = SafetyClassification.GREEN
        status = CalcStatus.OK
        if days_drinking_only < Decimal("1.0"):
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append("CRITICAL WATER SHORTAGE: Less than 24 hours of minimum drinking water reserve.")
        elif days_drinking_only < Decimal("3.0"):
            cls = SafetyClassification.AMBER
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append("Below 72-hour emergency drinking reserve target — identify verified resupply or safe treatment.")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "num_people": people,
                "vulnerable_occupants": vulnerable_count,
                "climate": climate,
                "stored_potable_water_L": float(stored_l),
            },
            outputs={
                "daily_minimum_drinking_L": float(daily_drinking),
                "daily_sphere_full_wash_L": float(daily_full_wash),
                "reserve_days_drinking_only": float(days_drinking_only),
                "reserve_days_full_wash": float(days_full_wash),
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_WHO_WATER_CITATION],
            uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
        )


class WaterTreatmentSafetyCalculator(BaseCalculator):
    """Reference-driven WHO TN05 biological water chlorination check.

    Enforces two critical Domain 02 invariants:
    1. Hard-REJECTS chemical, fuel, solvent, heavy-metal, pesticide, or radiological contamination
       (disinfection/boiling/ordinary filtration NEVER make chemically contaminated water safe).
    2. Explicitly distinguishes NOMINAL APPLIED DOSE (mg/L) from MEASURED FREE CHLORINE RESIDUAL (mg/L)
       and hard-rejects unknown bleach concentration or scented/additive bleach.
    """

    metadata = CalculatorMetadata(
        tool_id="water_treatment_safety_check",
        version="1.0.0",
        domain_id="D02",
        title="Emergency Point-of-Use Chlorination & Contamination Safety Gate (WHO TN05)",
        source_equations=[
            "Required_NaOCl_mL = (Volume_L * Nominal_Applied_Dose_mg_per_L) / (Bleach_Concentration_pct * 10000)",
            "Note: Nominal applied dose (2-5 mg/L) != measured free chlorine residual (target 0.2-0.5 mg/L after >=30 min).",
        ],
        operating_limits=[
            "Water volume: 0.5..10000 L",
            "Plain unscented NaOCl concentration: 1.0..15.0 % (explicitly verified from bottle label)",
            "Nominal applied dose: 2.0 mg/L (clear <5 NTU) or 4.0-5.0 mg/L (lightly filtered); contact >= 30 min",
            "Contamination type MUST be biological_only (NOT chemical/fuel/industrial/unknown_runoff)",
        ],
        assumptions=[
            "Water has been settled/filtered to clear (<5 NTU) prior to chlorination.",
            "Sodium hypochlorite degrades over time and in heat/sunlight; actual strength may be lower than label.",
            "Nominal dosing does NOT prove adequate free chlorine residual without a DPD test kit.",
        ],
        uncertainty_notes="High organic chlorine demand consumes chlorine rapidly; without DPD free-residual testing, potability is NOT verified.",
        preconditions=[
            "Confirm NO fuel sheen, chemical odor, industrial/agricultural runoff, or flood chemical risk.",
            "Confirm bleach label explicitly states plain, unscented NaOCl percentage with NO detergents/fragrances/color-safe additives.",
        ],
        contraindications=[
            "Suspected fuel, diesel, gasoline, solvent, pesticide, heavy-metal, algal-toxin, or radiological contamination.",
            "Unknown bleach concentration or unlabeled container.",
            "Scented, splash-less, gel, or color-safe bleach.",
            "Turbid/muddy water that has not been settled and filtered first.",
        ],
        out_of_range_behavior="Hard-REJECTS (BLACK) chemical/fuel/unknown-bleach/additive inputs; warns explicitly if DPD test kit is absent.",
        required_verification_measurements=[
            "Measure free chlorine residual with DPD test kit after >=30 min contact time (target 0.2–0.5 mg/L).",
            "If free chlorine residual is 0 mg/L after 30 min, chlorine demand was not met — do not assume safe.",
        ],
    )

    _FORBIDDEN_CONTAMINANTS = {
        "fuel",
        "gasoline",
        "diesel",
        "oil",
        "chemical",
        "solvent",
        "pesticide",
        "heavy_metal",
        "radiological",
        "algal_toxin",
        "industrial_runoff",
    }

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        # 1. Chemical / non-biological contamination screen (HARD BLACK REJECTION)
        suspected = inputs.get("suspected_contaminants", [])
        if not isinstance(suspected, list):
            return self.reject("suspected_contaminants must be a list of strings.")
        lowered = {str(s).strip().lower() for s in suspected}
        blocked_found = sorted(lowered & self._FORBIDDEN_CONTAMINANTS)
        if blocked_found or inputs.get("chemical_or_fuel_suspected", False):
            return self.reject(
                f"CONTAMINATION HARD STOP ({', '.join(blocked_found) or 'chemical/fuel suspected'}): "
                "Boiling, household chlorination, and ordinary filtration DO NOT remove fuel, solvents, "
                "pesticides, heavy metals, algal toxins, or radiological contaminants. DO NOT DRINK OR BOIL — "
                "use a verified uncontaminated water source.",
                classification=SafetyClassification.BLACK,
            )

        # 2. Bleach product verification (Law 4 + Section 7)
        if inputs.get("bleach_concentration_pct") is None:
            return self.reject(
                "Unknown bleach concentration: refusing to guess drop/mL dose. Verify explicit NaOCl % on label "
                "or boil clear microbiologically-only water (rolling boil >= 1 min; 3 min above 2000 m).",
                classification=SafetyClassification.BLACK,
            )
        if inputs.get("has_additives_or_scent", False):
            return self.reject(
                "Bleach contains fragrances, surfactants, splash-less polymers, or color-safe additives — UNSAFE for drinking water.",
                classification=SafetyClassification.BLACK,
            )

        try:
            if inputs.get("well_diameter") is not None and inputs.get("well_water_depth") is not None:
                diam_m = require_quantity(inputs.get("well_diameter"), "well_diameter", "m", min_val=0.2, max_val=10.0)
                depth_m = require_quantity(inputs.get("well_water_depth"), "well_water_depth", "m", min_val=0.2, max_val=80.0)
                r_m = diam_m / Decimal("2.0")
                vol_l = (Decimal("3.14159265") * r_m * r_m * depth_m * Decimal("1000.0")).quantize(
                    Decimal("0.1"), rounding=ROUND_HALF_UP
                )
            else:
                vol_l = require_quantity(inputs.get("water_volume"), "water_volume", "liter", min_val=0.5, max_val=100000.0)
        except UnitValidationError as exc:
            return self.reject(str(exc))

        is_well_shock = bool(inputs.get("dug_well_shock_rehab", False))

        conc_raw = inputs.get("bleach_concentration_pct")
        if not isinstance(conc_raw, (int, float, Decimal)) or isinstance(conc_raw, bool):
            return self.reject("bleach_concentration_pct must be a numeric percentage (e.g., 5.25).")
        conc_pct = Decimal(str(conc_raw))
        if conc_pct < Decimal("1.0") or conc_pct > Decimal("15.0"):
            return self.reject(
                f"bleach_concentration_pct={conc_pct}% outside safe household NaOCl range [1.0%, 15.0%].",
                classification=SafetyClassification.RED,
            )

        turbidity = str(inputs.get("water_clarity", "")).strip().lower()
        if turbidity not in ("clear", "filtered_clear", "cloudy"):
            return self.reject("water_clarity must be explicitly specified: 'clear', 'filtered_clear', or 'cloudy'.")
        if turbidity == "cloudy":
            return self.reject(
                "Water is cloudy/turbid (>5 NTU): settle and filter until visually clear BEFORE chlorination. "
                "Suspended solids shield pathogens and exhaust chlorine.",
                classification=SafetyClassification.RED,
            )

        nominal_dose_mg_l = (
            Decimal("50.0")
            if is_well_shock
            else (Decimal("2.0") if turbidity == "clear" else Decimal("4.0"))
        )
        # 1% NaOCl = 10,000 mg/L available chlorine -> mL needed = (L * mg/L) / (pct * 10000) * 1000 = (L * mg/L) / (pct * 10)
        ml_needed = (vol_l * nominal_dose_mg_l / (conc_pct * Decimal("10"))).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        drops_est = (ml_needed * Decimal("20")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

        has_dpd = bool(inputs.get("has_dpd_test_kit", False))
        measured_residual = inputs.get("measured_free_chlorine_mg_l")

        warnings = [
            "NOMINAL DOSE vs MEASURED RESIDUAL: This output computes the nominal applied chlorine dose ONLY. "
            "It does NOT guarantee potable water or prove free chlorine residual.",
            "Wait at least 30 minutes after mixing before checking free chlorine residual or drinking.",
            "Biological pathogens only (limited efficacy against Cryptosporidium); NOT valid for chemical/fuel contamination.",
        ]
        potability_verified = False
        cls = SafetyClassification.AMBER
        status = CalcStatus.OK

        if measured_residual is not None:
            res_val = float(measured_residual)
            if 0.2 <= res_val <= 1.0:
                potability_verified = True
                warnings.append(
                    f"Measured free chlorine residual ({res_val} mg/L) is within WHO target window (0.2–0.5 mg/L normal; <=1.0 mg/L outbreak)."
                )
            elif res_val < 0.2:
                cls = SafetyClassification.RED
                status = CalcStatus.WARNING_OUT_OF_LIMITS
                warnings.append(
                    f"INSUFFICIENT FREE CHLORINE RESIDUAL ({res_val} mg/L < 0.2 mg/L): chlorine demand exceeded nominal dose. "
                    "Do NOT treat as disinfected — re-filter/re-dose and re-test or use rolling boil."
                )
            else:
                cls = SafetyClassification.RED
                status = CalcStatus.WARNING_OUT_OF_LIMITS
                warnings.append(
                    f"EXCESS FREE CHLORINE RESIDUAL ({res_val} mg/L > 1.0 mg/L; WHO guideline max 5 mg/L): allow aeration/standing or dilute with verified safe water."
                )
        elif not has_dpd:
            warnings.append(
                "MISSING INSTRUMENT (Law 9): No DPD free-chlorine test kit available — free residual CANNOT be verified. "
                "If fuel/heat is available and water is biologically contaminated only, rolling boil (>=1 min; 3 min above 2000 m) is more verifiable."
            )

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "water_volume_L": float(vol_l),
                "bleach_concentration_pct": float(conc_pct),
                "water_clarity": turbidity,
                "has_dpd_test_kit": has_dpd,
                "measured_free_chlorine_mg_l": measured_residual,
            },
            outputs={
                "nominal_applied_dose_mg_per_L": float(nominal_dose_mg_l),
                "nominal_bleach_volume_mL": float(ml_needed),
                "approximate_drops_20_per_mL": float(drops_est),
                "minimum_contact_time_minutes": 30,
                "target_free_chlorine_residual_mg_per_L": "0.2 to 0.5 (measured after 30 min)",
                "disinfection_residual_verified": potability_verified,
                "treats_chemical_or_fuel_contamination": False,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_WHO_WATER_CITATION],
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE if potability_verified else UncertaintyClass.CONDITIONAL_ESTIMATE,
        )
