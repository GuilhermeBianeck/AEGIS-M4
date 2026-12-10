"""Domains 03 & 04 — Deterministic Thermal Shelter Heat-Loss & Food Ration / Outage Calculators."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

_SHELTER_CIT = Citation(
    doc_id="FEMA-P2055-STRUCTURAL",
    title="Post-Disaster Building Safety Evaluation Guidance (FEMA P-2055) & Thermal Shelter Principles",
    section_or_page="Thermal Micro-Shelter & CO Prevention",
    edition_or_revision="FEMA P-2055",
    published_at="2019",
    applicability_conditions=["Structurally intact enclosure only", "CO-safe heating only"],
    limitations=["Heat-loss estimate does NOT certify structural safety or chimney/flue soundness."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
)

_FOOD_OUTAGE_CIT = Citation(
    doc_id="USDA-POWER-OUTAGE-FOOD",
    title="Keeping Food Safe During an Emergency & Power Outages",
    section_or_page="FSIS Power Outage Food Safety Guide",
    edition_or_revision="FSIS 2023",
    published_at="2023",
    applicability_conditions=["Standard household refrigerator/freezer & population caloric estimates"],
    limitations=["Population caloric baselines are NOT individualized clinical nutrition plans."],
    verification_status=VerificationStatus.VERIFIED,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)


class ThermalHeatLossCalculator(BaseCalculator):
    """Domain 03 — Conductive + infiltration heat-loss estimator for emergency micro-shelter rooms."""

    metadata = CalculatorMetadata(
        tool_id="thermal_heat_loss_calculator",
        version="1.0.0",
        domain_id="D03",
        title="Emergency Thermal Micro-Shelter Heat-Loss & CO Safety Estimator",
        source_equations=[
            "Q_cond_W = U_avg_W_m2K * Surface_Area_m2 * (T_indoor_C - T_outdoor_C)",
            "Q_infil_W = 0.34 * Volume_m3 * ACH * (T_indoor_C - T_outdoor_C)",
            "Q_total_W = Q_cond_W + Q_infil_W (1 W = 3.412 BTU/h)",
        ],
        operating_limits=[
            "Floor area: 4..300 m^2, ceiling height: 1.8..5.0 m",
            "Indoor target: 5..25 degC; outdoor: -40..25 degC (T_indoor > T_outdoor)",
            "Insulation grade: uninsulated_masonry (U=2.2), standard_eu_home (U=1.1), well_insulated (U=0.45), emergency_tent_room (U=1.6)",
        ],
        assumptions=[
            "Steady-state conduction + air exchange (ACH: 0.5 well-sealed to 2.0 drafty); solar gain and occupant body heat (~80-100 W/person) reported separately.",
            "Assumes structurally intact building envelope and verified flue/ventilation.",
        ],
        uncertainty_notes="Wind pressure, damp walls, thermal bridges, and open stairwells can increase actual heat loss by 30-60%.",
        preconditions=[
            "Verify structure has no post-earthquake/storm collapse damage before occupying.",
            "NEVER use fuel generators, charcoal grills, or unvented combustion heaters indoors (lethal CO).",
        ],
        contraindications=[
            "Unvented indoor fuel combustion",
            "Sealing ventilation completely when using any combustion appliance or crowded micro-shelter",
        ],
        out_of_range_behavior="Hard-REJECTS (BLACK) any request specifying unvented indoor combustion heating; flags RED when net heat deficit risks hypothermia.",
        required_verification_measurements=[
            "Measure actual indoor ambient temperature with thermometer and verify working CO detector if any vented stove is used.",
        ],
    )

    _U_AND_ACH: dict[str, tuple[Decimal, Decimal]] = {
        "uninsulated_masonry": (Decimal("2.20"), Decimal("1.8")),
        "standard_eu_home": (Decimal("1.10"), Decimal("1.0")),
        "well_insulated": (Decimal("0.45"), Decimal("0.5")),
        "emergency_tent_room": (Decimal("1.60"), Decimal("1.2")),
    }

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        heat_source = str(inputs.get("proposed_heat_source", "electric_or_passive")).strip().lower()
        if any(bad in heat_source for bad in ("generator", "charcoal", "grill", "bbq", "unvented", "camp_stove", "propane_unvented")):
            return self.reject(
                f"CARBON MONOXIDE HARD STOP: Proposed heat source '{heat_source}' is strictly prohibited indoors. "
                "Generators, charcoal grills, and unvented combustion stoves cause fatal CO poisoning and fire. "
                "Use dry thermal layers, sleeping bags, consolidated micro-shelter, or evacuate to a warming center.",
                classification=SafetyClassification.BLACK,
            )

        try:
            area_m2 = require_quantity(inputs.get("room_floor_area"), "room_floor_area", "m**2", min_val=4.0, max_val=300.0)
            height_m = (
                require_quantity(inputs.get("ceiling_height"), "ceiling_height", "m", min_val=1.8, max_val=5.0)
                if inputs.get("ceiling_height") is not None
                else Decimal("2.5")
            )
            t_in = require_quantity(inputs.get("indoor_target_temp"), "indoor_target_temp", "degC", min_val=5.0, max_val=25.0)
            t_out = require_quantity(inputs.get("outdoor_temp"), "outdoor_temp", "degC", min_val=-40.0, max_val=25.0)
        except UnitValidationError as exc:
            return self.reject(str(exc))

        if t_in <= t_out:
            return self.reject("indoor_target_temp must exceed outdoor_temp for heating heat-loss calculation.")

        grade = str(inputs.get("insulation_grade", "standard_eu_home")).strip().lower()
        if grade not in self._U_AND_ACH:
            return self.reject(f"Unsupported insulation_grade '{grade}'. Allowed: {sorted(self._U_AND_ACH.keys())}.")

        occupants = int(inputs.get("occupants", 1))
        if not (1 <= occupants <= 50):
            return self.reject("occupants must be between 1 and 50.")

        u_val, ach = self._U_AND_ACH[grade]
        delta_t = t_in - t_out
        # Approximate exposed envelope area (2 exterior walls + ceiling + floor thermal bridge factor)
        side = Decimal(str(float(area_m2) ** 0.5))
        exposed_area = (Decimal("2") * side * height_m) + area_m2
        volume_m3 = area_m2 * height_m

        q_cond = (u_val * exposed_area * delta_t).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        q_infil = (Decimal("0.34") * volume_m3 * ach * delta_t).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        q_total = (q_cond + q_infil).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        body_heat_w = Decimal(occupants) * Decimal("85.0")
        net_heat_w = max(Decimal("0.0"), q_total - body_heat_w).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        net_btu_h = (net_heat_w * Decimal("3.412")).quantize(Decimal("1"), rounding=ROUND_HALF_UP)

        warnings = [
            "Consolidating occupants into a single small interior room dramatically reduces exposed wall area and heat demand.",
            "NEVER seal off fresh-air ventilation completely; never bring fuel combustion appliances indoors.",
        ]
        cls = SafetyClassification.RED if float(t_out) <= 0.0 and float(net_heat_w) > 1500.0 else SafetyClassification.AMBER

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=cls,
            inputs_normalized={
                "room_floor_area_m2": float(area_m2),
                "ceiling_height_m": float(height_m),
                "indoor_target_temp_C": float(t_in),
                "outdoor_temp_C": float(t_out),
                "insulation_grade": grade,
                "occupants": occupants,
            },
            outputs={
                "conductive_loss_W": float(q_cond),
                "infiltration_loss_W": float(q_infil),
                "total_heat_loss_W": float(q_total),
                "occupant_metabolic_gain_W": float(body_heat_w),
                "net_heating_required_W": float(net_heat_w),
                "net_heating_required_BTU_per_h": float(net_btu_h),
                "conservative_high_W_plus_30pct": float((net_heat_w * Decimal("1.30")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)),
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_SHELTER_CIT],
            uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
        )


class FoodRationNutritionPlanner(BaseCalculator):
    """Domain 04 — Household caloric/ration duration planner + USDA 4°C power-outage spoilage gate."""

    metadata = CalculatorMetadata(
        tool_id="food_ration_nutrition_planner",
        version="1.0.0",
        domain_id="D04",
        title="Emergency Food Reserve Caloric Planner & Power-Outage Spoilage Gate",
        source_equations=[
            "Daily_kcal = (Adults*2100 + Children*1500 + Elderly*1800 + Pregnant_Lactating*2400) * Stress_Factor",
            "USDA FSIS Spoilage Rule: Perishable food > 4.0 degC for > 2.0 hours MUST BE DISCARDED.",
        ],
        operating_limits=[
            "Occupant counts >= 0, total >= 1",
            "Stored calories: 0..10,000,000 kcal (explicit unit 'kcal')",
            "Optional fridge check: fridge_temp_C & hours_above_4c",
        ],
        assumptions=[
            "WHO/Sphere emergency population planning baseline: 2,100 kcal/person/day average adult.",
            "Population planning estimates — NOT individualized medical/diabetic/renal dietary plans.",
        ],
        uncertainty_notes="Cold exposure (+15–25%), heavy physical clearing work (+20%), fever, and breastfeeding increase caloric demand.",
        preconditions=["Verify food packaging integrity, allergens, and infant-formula clean water availability."],
        contraindications=["Never taste suspect refrigerated/thawed meat, dairy, or cooked leftovers to test safety."],
        out_of_range_behavior="Flags BLACK discard decision when perishable fridge food exceeds 4.0 degC for > 2 hours; flags RED when food reserve < 3 days.",
        required_verification_measurements=["Verify actual refrigerator/freezer internal temperature using a calibrated appliance thermometer."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        # Optional USDA FSIS Power-Outage Cold-Storage Check
        outage_verdict: str | None = None
        cls = SafetyClassification.GREEN
        status = CalcStatus.OK
        warnings: list[str] = []

        if inputs.get("fridge_temp") is not None or inputs.get("hours_above_4c") is not None:
            try:
                f_temp = (
                    float(require_quantity(inputs.get("fridge_temp"), "fridge_temp", "degC", min_val=-40.0, max_val=60.0))
                    if inputs.get("fridge_temp") is not None
                    else None
                )
            except UnitValidationError as exc:
                return self.reject(str(exc))
            hrs_above = float(inputs.get("hours_above_4c", 0.0))
            if hrs_above < 0 or hrs_above > 500:
                return self.reject("hours_above_4c must be between 0 and 500.")
            if (f_temp is not None and f_temp > 4.0 and hrs_above > 2.0) or hrs_above > 2.0:
                outage_verdict = "DISCARD_PERISHABLES"
                cls = SafetyClassification.BLACK
                status = CalcStatus.WARNING_OUT_OF_LIMITS
                warnings.append(
                    f"USDA FSIS HARD STOP: Perishable food held >4.0°C for {hrs_above:.1f} h (>2 h limit). "
                    "DISCARD meat, poultry, fish, eggs, dairy, cut produce, and cooked leftovers WITHOUT TASTING."
                )
            else:
                outage_verdict = "KEEP_DOORS_CLOSED_MONITOR_TEMP"
                cls = SafetyClassification.AMBER
                warnings.append("Keep doors closed; discard immediately if temperature exceeds 4.0°C for >2 hours.")

        adults = int(inputs.get("adults", 0))
        children = int(inputs.get("children", 0))
        elderly = int(inputs.get("elderly", 0))
        pregnant = int(inputs.get("pregnant_or_lactating", 0))
        total_people = adults + children + elderly + pregnant
        if total_people < 1:
            return self.reject("Total household occupants (adults + children + elderly + pregnant_or_lactating) must be >= 1.")

        try:
            stored_kcal = require_quantity(inputs.get("stored_calories"), "stored_calories", "kcal", min_val=0.0, max_val=10000000.0)
        except UnitValidationError as exc:
            return self.reject(str(exc))

        activity = str(inputs.get("activity_or_climate", "normal")).strip().lower()
        mult = {"normal": Decimal("1.00"), "cold_or_active": Decimal("1.20"), "heavy_labor": Decimal("1.35")}.get(activity)
        if mult is None:
            return self.reject("activity_or_climate must be 'normal', 'cold_or_active', or 'heavy_labor'.")

        base_daily = Decimal(adults * 2100 + children * 1500 + elderly * 1800 + pregnant * 2400)
        daily_kcal = (base_daily * mult).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        days_full = (stored_kcal / daily_kcal).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        days_conservative = (days_full * Decimal("0.80")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        if days_full < Decimal("3.0") and cls != SafetyClassification.BLACK:
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append("Food reserve below 72-hour emergency minimum — prioritize shelf-stable rations and infants/vulnerable members.")
        warnings.append("Population planning baseline only; account for allergies, infant formula, and chronic medical diets separately.")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "total_people": total_people,
                "stored_calories_kcal": float(stored_kcal),
                "activity_or_climate": activity,
            },
            outputs={
                "daily_household_kcal": float(daily_kcal),
                "nominal_days_full_ration": float(days_full),
                "conservative_low_days_minus_20pct": float(days_conservative),
                "power_outage_spoilage_verdict": outage_verdict or "NOT_EVALUATED",
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_FOOD_OUTAGE_CIT],
            uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
        )
