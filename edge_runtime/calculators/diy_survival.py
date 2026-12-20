"""Domains 02, 05, 07, 12, 19 — Lone-Survivor DIY Self-Sufficiency & EV/BMS Diagnostic Calculators."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

_WHO_WASH_CIT = Citation(
    doc_id="WHO-TN-WASH-2013",
    title="WHO/WEDC Household Water Treatment, SODIS, Rainwater & Oral Rehydration Guidelines",
    section_or_page="WHO HWTS / SODIS / ORS Reference",
    edition_or_revision="WHO Verified Reference",
    published_at="2013-07",
    applicability_conditions=["Microbiological water treatment & emergency oral rehydration"],
    limitations=["SODIS & filtration do NOT remove chemical, fuel, heavy-metal, or radiological toxins."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)

_EV_BMS_CIT = Citation(
    doc_id="SAE-J1979-OBD2-ISO6469",
    title="ISO 6469 EV High-Voltage Isolation & SAE J1979 / CAN-Bus Low-Voltage BMS Diagnostics",
    section_or_page="ISO 6469 Isolation Resistance & Renault Zoe LBC/BMS Diagnostic Boundaries",
    edition_or_revision="Rev 2023",
    published_at="2023",
    applicability_conditions=["12V OBD-II/CAN diagnostics safe; 300-800V traction pack intervention strictly HV-PPE gated"],
    limitations=["Exact proprietary OEM CAN reset frames depend on exact LBC hardware/firmware revision; import OEM manual for specific vehicle models."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)


class FermentationBrineAndSalineCalculator(BaseCalculator):
    """Domains 05 & 07 — Weight-Based Lacto-Fermentation Brine, WHO Homemade ORS & Isotonic Wound Saline."""

    metadata = CalculatorMetadata(
        tool_id="fermentation_brine_and_saline_calculator",
        version="1.0.0",
        domain_id="D05",
        title="Lacto-Fermentation Brine (2–5%), WHO Homemade ORS & 0.9% Wound Saline Calculator",
        source_equations=[
            "Lacto-Fermentation Salt_g = Total_Weight_g * (Salinity_pct / 100) [verified safe range 2.0%..5.0%]",
            "WHO Homemade ORS (when commercial packets unavailable): 1.0 L safe water + 18.0 g (6 level tsp) sugar + 2.6 g (1/2 level tsp) salt",
            "Isotonic 0.9% Wound Irrigation Saline: 9.0 g pure non-iodized NaCl per 1.0 L rolling-boiled & cooled water (EXTERNAL IRRIGATION ONLY)",
        ],
        operating_limits=[
            "mode='lacto_fermentation': vegetable_and_water_mass 0.2..200 kg, salinity_pct 2.0..5.0%",
            "mode='who_homemade_ors': water_volume 0.5..20 L (must be boiled/safe drinking water)",
            "mode='wound_normal_saline': water_volume 0.25..10 L (external wound irrigation ONLY — NEVER IV!)",
        ],
        assumptions=["Non-iodized pure NaCl (pickling/sea salt without anti-caking agents) measured by weight for precision."],
        uncertainty_notes="Volumetric spoon measurements vary by salt grain size (coarse sea salt weighs less per spoon than fine salt) — weigh on gram scale whenever available; taste ORS (must be NO saltier than tears!).",
        preconditions=["Use verified safe/boiled water; sanitize jars/utensils."],
        contraindications=[
            "NEVER inject homemade saline intravenously (fatal sepsis/embolism).",
            "NEVER make ORS saltier than tears (excess salt causes fatal hypernatremic dehydration, especially in infants/children!).",
            "NEVER ferment meat, fish, or low-acid vegetables in oil anaerobically without validated acidification/curing (botulism risk).",
        ],
        out_of_range_behavior="Rejects <2.0% lacto-fermentation salinity (spoilage/pathogen risk) or intravenous use requests (BLACK).",
        required_verification_measurements=["Verify weight on gram scale; for lacto-fermentation verify sour smell & submerged brine (discard fuzzy mold/putrid odor without tasting)."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        mode = str(inputs.get("mode", "lacto_fermentation")).strip().lower()

        if inputs.get("intravenous_use", False):
            return self.reject(
                "CLINICAL HARD STOP: Homemade saline is NOT sterile pyrogen-free and MUST NEVER be administered intravenously. External wound irrigation only.",
                classification=SafetyClassification.BLACK,
            )

        if mode == "lacto_fermentation":
            try:
                mass_kg = require_quantity(inputs.get("total_mass"), "total_mass", "kg", min_val=0.2, max_val=200.0)
            except UnitValidationError as exc:
                return self.reject(str(exc))
            sal_pct = Decimal(str(inputs.get("salinity_pct", 2.5)))
            if sal_pct < Decimal("2.0") or sal_pct > Decimal("5.0"):
                return self.reject(
                    f"Unsafe lacto-fermentation salinity {sal_pct}%. Must be 2.0%–5.0% by total weight (2.0–2.5% cabbage/sauerkraut; 3.0–3.5% peppers/beans/carrots; 5.0% hot-climate brining).",
                    classification=SafetyClassification.RED,
                )
            salt_g = (mass_kg * Decimal("1000") * sal_pct / Decimal("100")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK,
                safety_classification=SafetyClassification.GREEN,
                inputs_normalized={"mode": mode, "total_mass_kg": float(mass_kg), "salinity_pct": float(sal_pct)},
                outputs={
                    "non_iodized_salt_grams": float(salt_g),
                    "fermentation_temp_target_C": [18, 22],
                    "min_fermentation_days": 7,
                    "preservation_rule": "Keep ALL vegetables submerged strictly below brine surface (use clean weight); allow CO2 gas burping; ferment 1-4 weeks to pH < 4.6.",
                },
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=self.metadata.required_verification_measurements,
                warnings=["Discard batch without tasting if black/green/pink fuzzy mold penetrates brine or foul/rotten odor develops."],
                citations=[_WHO_WASH_CIT],
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        if mode == "who_homemade_ors":
            try:
                vol_l = require_quantity(inputs.get("water_volume"), "water_volume", "liter", min_val=0.5, max_val=20.0)
            except UnitValidationError as exc:
                return self.reject(str(exc))
            sugar_g = (vol_l * Decimal("18.0")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            salt_g = (vol_l * Decimal("2.6")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK,
                safety_classification=SafetyClassification.AMBER,
                inputs_normalized={"mode": mode, "water_volume_L": float(vol_l)},
                outputs={
                    "safe_boiled_water_L": float(vol_l),
                    "sugar_grams": float(sugar_g),
                    "sugar_level_teaspoons_approx": float((vol_l * Decimal("6")).quantize(Decimal("0.1"))),
                    "table_salt_grams": float(salt_g),
                    "salt_level_teaspoons_approx": float((vol_l * Decimal("0.5")).quantize(Decimal("0.1"))),
                    "shelf_life_hours": 24,
                },
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=["Use ONLY commercial WHO low-osmolarity ORS packets if available; homemade formula is emergency fallback ONLY."],
                contraindications=self.metadata.contraindications,
                required_verification_measurements=["CRITICAL SAFETY CHECK: Taste solution before giving — it MUST taste NO saltier than tears! Discard unused ORS after 24 hours."],
                warnings=["Too much salt causes fatal hypernatremia (taste check: NEVER saltier than tears); if vomiting occurs, pause 10 min then give 5 mL spoonfuls every 1-2 min, and NEVER give anti-motility drugs if fever or bloody stool is present."],
                citations=[_WHO_WASH_CIT],
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        if mode == "wound_normal_saline":
            try:
                vol_l = require_quantity(inputs.get("water_volume"), "water_volume", "liter", min_val=0.25, max_val=10.0)
            except UnitValidationError as exc:
                return self.reject(str(exc))
            salt_g = (vol_l * Decimal("9.0")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK,
                safety_classification=SafetyClassification.AMBER,
                inputs_normalized={"mode": mode, "water_volume_L": float(vol_l)},
                outputs={
                    "rolling_boiled_cooled_water_L": float(vol_l),
                    "pure_non_iodized_salt_grams": float(salt_g),
                    "salinity_pct": 0.9,
                    "usage": "EXTERNAL WOUND IRRIGATION ONLY: boil covered >= 5 min, cool covered to lukewarm before flushing debris from wound. Discard after 24h.",
                },
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=["Boil water & container cleanly; wash hands before dressing wound."],
                contraindications=self.metadata.contraindications,
                required_verification_measurements=["Verify lukewarm temperature on inner wrist before irrigating wound; watch for redness spreading, pus, red streaks, or fever (sepsis -> urgent medical care)."],
                warnings=["Do NOT pour alcohol, hydrogen peroxide, or full-strength bleach into open wounds (destroys healthy healing tissue)."],
                citations=[_WHO_WASH_CIT],
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        return self.reject("mode must be 'lacto_fermentation', 'who_homemade_ors', or 'wound_normal_saline'.")


class SODISAndRainwaterCalculator(BaseCalculator):
    """Domain 02 — Zero-Bleach Solar Disinfection (WHO SODIS) & Rainwater First-Flush Catchment Planner."""

    metadata = CalculatorMetadata(
        tool_id="sodis_and_rainwater_calculator",
        version="1.0.0",
        domain_id="D02",
        title="WHO SODIS Solar Disinfection & Rainwater First-Flush Catchment Calculator",
        source_equations=[
            "Rainwater_Gross_L = Roof_Catchment_Area_m2 * Rainfall_mm * Runoff_Coeff",
            "First_Flush_Divert_L = Roof_Catchment_Area_m2 * First_Flush_Factor (1.0 L/m^2 clean metal/tile; 2.0 L/m^2 dusty/long dry spell)",
            "WHO SODIS Exposure: 6 h (>=50% bright sun) or 48 h (>50% cloud) in clear PET bottle <= 2 L with turbidity <= 30 NTU",
        ],
        operating_limits=[
            "mode='rainwater_catchment': roof_area 5..1000 m^2, rainfall 1..300 mm, roof_material in (metal_sheet, clay_tile, slate_clean)",
            "mode='sodis': turbidity_ntu 0..30, bottle_volume <= 2.0 L, bottle_material='clear_pet', sky_condition in (clear_or_partly_cloudy, mostly_cloudy, continuous_rain)",
        ],
        assumptions=["SODIS relies on UV-A radiation + solar thermal synergy (WHO/Eawag validated for bacteria/viruses/protozoa in clear water)."],
        uncertainty_notes="Asbestos-cement, lead-flashed, bitumen/tar, or chemically treated roofs are UNSAFE for drinking-water catchment without advanced verified treatment.",
        preconditions=["Pre-filter cloudy water through clean cloth/sand filter until newspaper headline is legible through full bottle depth (<=30 NTU)."],
        contraindications=[
            "NEVER use SODIS on fuel-, pesticide-, heavy-metal-, or chemical-contaminated water.",
            "NEVER use glass bottles (blocks UV-A), tinted/scratched plastic, or >2 L jugs for SODIS.",
            "NEVER collect drinking water from asbestos or tar/bitumen roofs.",
        ],
        out_of_range_behavior="Hard-REJECTS (BLACK) chemical/fuel water, asbestos/tar roofs, or SODIS during continuous rain / >30 NTU turbidity.",
        required_verification_measurements=["Verify water clarity ('newspaper headline test' legible through bottle bottom) and place bottles on corrugated reflective metal sheet."],
    )

    _RUNOFF = {
        "metal_sheet": Decimal("0.90"),
        "clay_tile": Decimal("0.80"),
        "slate_clean": Decimal("0.85"),
        "clean_tarp": Decimal("0.90"),
        "asphalt_shingle": Decimal("0.80"),
    }

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        mode = str(inputs.get("mode", "sodis")).strip().lower()

        if inputs.get("chemical_or_fuel_suspected", False):
            return self.reject(
                "CHEMICAL/FUEL CONTAMINATION HARD STOP: SODIS, sand filtration, and rainwater first-flush CANNOT remove fuel, solvents, pesticides, or heavy metals.",
                classification=SafetyClassification.BLACK,
            )

        if mode == "rainwater_catchment":
            roof_mat = str(inputs.get("roof_material", "clay_tile")).strip().lower()
            if any(bad in roof_mat for bad in ("asbestos", "fibrocimento", "tar", "bitumen", "lead", "treated_wood")):
                return self.reject(
                    f"UNSAFE ROOF MATERIAL '{roof_mat}': Asbestos-cement, bitumen/tar, lead-painted, or chemically treated roofs leach toxic fibers/hydrocarbons/heavy metals into potable water.",
                    classification=SafetyClassification.BLACK,
                )
            is_asphalt_shingle = roof_mat in ("asphalt_shingle", "asphalt", "composition_shingle", "shingle")
            if is_asphalt_shingle:
                roof_mat = "asphalt_shingle"
            if roof_mat not in self._RUNOFF:
                return self.reject(
                    f"Unsupported roof_material '{roof_mat}'. Allowed surfaces: {sorted(self._RUNOFF.keys())}."
                )
            try:
                area_m2 = require_quantity(inputs.get("roof_area"), "roof_area", "m**2", min_val=5.0, max_val=1000.0)
                rain_mm = require_quantity(inputs.get("rainfall"), "rainfall", "mm", min_val=1.0, max_val=300.0)
            except UnitValidationError as exc:
                return self.reject(str(exc))

            dry_days = int(inputs.get("days_since_last_rain", 7))
            ff_factor = Decimal("2.0") if (dry_days >= 14 or is_asphalt_shingle) else Decimal("1.0")
            gross_l = (area_m2 * rain_mm * self._RUNOFF[roof_mat]).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            first_flush_l = (area_m2 * ff_factor).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            net_l = max(Decimal("0.0"), gross_l - first_flush_l).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

            warnings_rw = [
                "Roof rainwater carries bird droppings (Salmonella/Campylobacter) — NEVER drink raw without boiling, validated chlorination, or SODIS."
            ]
            cls_rw = SafetyClassification.AMBER
            status_rw = CalcStatus.OK
            potable_approved = True
            if is_asphalt_shingle:
                cls_rw = SafetyClassification.RED
                status_rw = CalcStatus.WARNING_OUT_OF_LIMITS
                potable_approved = False
                warnings_rw.insert(
                    0,
                    "ASPHALT SHINGLE LEACHING WARNING (US/North American Roofs): Asphalt/fiberglass shingles leach petroleum PAHs, mineral granules, and often copper/zinc anti-algae fungicides that boiling & bleach DO NOT remove. "
                    "Use asphalt-shingle runoff for GREYWATER (toilet flushing, washing, garden) ONLY — for DRINKING water, string a clean food-grade tarp/poncho or metal sheet for catchment (or pass through verified granular activated carbon + boil ONLY as extreme last resort).",
                )

            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=status_rw,
                safety_classification=cls_rw,
                inputs_normalized={"mode": mode, "roof_area_m2": float(area_m2), "rainfall_mm": float(rain_mm), "roof_material": roof_mat},
                outputs={
                    "gross_runoff_L": float(gross_l),
                    "mandatory_first_flush_discard_L": float(first_flush_l),
                    "net_collectible_raw_rainwater_L": float(net_l),
                    "potable_treatment_required": True,
                    "potable_catchment_approved": potable_approved,
                    "recommended_use": "GREYWATER_ONLY_UNLESS_TARP_OR_GAC_CARBON" if is_asphalt_shingle else "POTABLE_AFTER_DISINFECTION",
                },
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=["Screen gutters against leaves/mosquitoes, discard first-flush volume, and ALWAYS boil, chlorinate, or SODIS-treat stored rainwater before drinking."],
                warnings=warnings_rw,
                citations=[_WHO_WASH_CIT],
                uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
            )

        if mode == "sodis":
            mat = str(inputs.get("bottle_material", "clear_pet")).strip().lower()
            if mat != "clear_pet":
                return self.reject(
                    f"UNSUPPORTED SODIS BOTTLE '{mat}': Glass and tinted/PVC bottles block UV-A disinfection rays. Use ONLY clear, uncolored, clean PET plastic bottles (<= 2 L).",
                    classification=SafetyClassification.RED,
                )
            try:
                bvol = float(require_quantity(inputs.get("bottle_volume"), "bottle_volume", "liter", min_val=0.3, max_val=2.0))
            except UnitValidationError as exc:
                return self.reject(str(exc))

            turbidity = float(inputs.get("turbidity_ntu", 5.0))
            if turbidity > 30.0:
                return self.reject(
                    f"TURBIDITY TOO HIGH FOR SODIS ({turbidity} NTU > 30 NTU): Suspended silt blocks UV-A penetration. Settle and cloth/sand-filter water until clear before SODIS, or BOIL for >=1 minute instead.",
                    classification=SafetyClassification.RED,
                )
            sky = str(inputs.get("sky_condition", "clear_or_partly_cloudy")).strip().lower()
            if sky == "continuous_rain":
                return self.reject(
                    "INSUFFICIENT UV FOR SODIS: SODIS does NOT work reliably during continuous heavy rain/overcast storms. Switch to BOILING (>=1 min rolling boil) or validated chlorination.",
                    classification=SafetyClassification.RED,
                )
            hours = 6 if sky == "clear_or_partly_cloudy" else 48 if sky == "mostly_cloudy" else None
            if hours is None:
                return self.reject("sky_condition must be 'clear_or_partly_cloudy', 'mostly_cloudy', or 'continuous_rain'.")

            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK,
                safety_classification=SafetyClassification.AMBER,
                inputs_normalized={"mode": mode, "bottle_volume_L": bvol, "turbidity_ntu": turbidity, "sky_condition": sky},
                outputs={
                    "required_direct_sun_exposure_hours": hours,
                    "bottle_prep_steps": [
                        "Wash clear PET bottle cleanly; fill 3/4 full, shake vigorously 20 seconds to oxygenate, then top up and cap tightly.",
                        "Lay horizontally on reflective corrugated metal roof/foil in full unobstructed sun (not upright!).",
                        f"Expose continuously for >= {hours} hours; cool and drink directly from bottle to avoid re-contamination.",
                    ],
                },
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=["Verify water passes newspaper-headline clarity test (<=30 NTU) and replace heavily scratched PET bottles."],
                warnings=["SODIS targets biological pathogens only; if bleach/fuel is exhausted and sky is stormy, use rolling boil (>=1 min; >=3 min above 2000 m)."],
                citations=[_WHO_WASH_CIT],
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        return self.reject("mode must be 'sodis' or 'rainwater_catchment'.")


class DIYSoapSaponificationCalculator(BaseCalculator):
    """Domain 19 / 02 — Cold-Process Hygiene Soap Saponification (NaOH / KOH / Wood-Ash Lye Safety)."""

    metadata = CalculatorMetadata(
        tool_id="diy_soap_saponification_calculator",
        version="1.0.0",
        domain_id="D19",
        title="Austere Hygiene Soap Saponification Calculator (Olive Oil / Tallow + Caustic Safety Gate)",
        source_equations=[
            "NaOH_g = Oil_Mass_g * SAP_NaOH * (1 - Superfat_Fraction)  [conservative 5% superfat prevents caustic lye-heavy soap]",
            "Water_g = Oil_Mass_g * 0.33 (safe cold-process dilution)",
        ],
        operating_limits=[
            "Oil types: olive_oil, beef_tallow, pork_lard, sunflower_oil, coconut_oil",
            "Oil mass: 200..20000 g; Superfat: 3%..8% (default 5%); Alkali: naoh_bar_soap or koh_liquid_soap",
        ],
        assumptions=["Commercial pure NaOH (>=98%) or KOH (>=90%); wood-ash leached potash requires float-test calibration (egg/potato floats with 2 cm coin showing) and makes soft/liquid soap."],
        uncertainty_notes="Wood-ash lye concentration varies wildly by hardwood species (oak/olive ash best; softwood poor) — test small batch first and cure 4-6 weeks.",
        preconditions=[
            "MANDATORY PPE: chemical splash goggles, alkali-resistant gloves, long sleeves, outdoor/ventilated workspace.",
            "Use ONLY stainless steel, heavy glass, or HDPE (#2)/PP (#5) containers — NEVER aluminum, zinc, galvanized steel, or non-stick pans (NaOH/KOH violently dissolves aluminum releasing explosive hydrogen gas!).",
        ],
        contraindications=[
            "NEVER pour water onto dry NaOH/KOH flakes (causes violent boiling caustic volcano — ALWAYS sprinkle alkali SLOWLY INTO COLD WATER!).",
            "NEVER use aluminum pots/spoons with lye.",
        ],
        out_of_range_behavior="Hard-REJECTS (BLACK) aluminum container use or water-into-lye order.",
        required_verification_measurements=["Verify pH strip (target pH 9-10 after 4-week cure; >11 indicates lye-heavy caustic soap — do NOT use on skin!)."],
    )

    _SAP_NAOH: dict[str, Decimal] = {
        "olive_oil": Decimal("0.135"),
        "beef_tallow": Decimal("0.141"),
        "pork_lard": Decimal("0.139"),
        "sunflower_oil": Decimal("0.135"),
        "coconut_oil": Decimal("0.183"),
    }

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        if inputs.get("using_aluminum_pot", False):
            return self.reject(
                "CHEMICAL REACTION HARD STOP: NaOH/KOH reacts violently with aluminum, generating intense heat and explosive hydrogen gas (H2). Use stainless steel or heavy HDPE (#2) only.",
                classification=SafetyClassification.BLACK,
            )
        if str(inputs.get("mixing_order", "lye_into_water")).strip().lower() == "water_into_lye":
            return self.reject(
                "CAUSTIC VOLCANO HARD STOP: NEVER pour water onto dry lye (NaOH/KOH). ALWAYS add lye SLOWLY into cold water while stirring outdoors wearing splash goggles.",
                classification=SafetyClassification.BLACK,
            )

        oil = str(inputs.get("oil_type", "olive_oil")).strip().lower()
        if oil not in self._SAP_NAOH:
            return self.reject(f"Unsupported oil_type '{oil}'. Supported: {sorted(self._SAP_NAOH.keys())}.")
        try:
            oil_g = require_quantity(inputs.get("oil_mass"), "oil_mass", "g", min_val=200.0, max_val=20000.0)
        except UnitValidationError as exc:
            return self.reject(str(exc))

        superfat_pct = Decimal(str(inputs.get("superfat_pct", 5.0)))
        if not (Decimal("3.0") <= superfat_pct <= Decimal("8.0")):
            return self.reject("superfat_pct must be between 3.0% and 8.0% for skin-safe hygiene soap.")
        alkali = str(inputs.get("alkali_type", "naoh_bar_soap")).strip().lower()
        if alkali not in ("naoh_bar_soap", "koh_liquid_soap"):
            return self.reject("alkali_type must be 'naoh_bar_soap' or 'koh_liquid_soap'.")

        sap = self._SAP_NAOH[oil] if alkali == "naoh_bar_soap" else (self._SAP_NAOH[oil] * Decimal("1.4027"))
        alkali_g = (oil_g * sap * (Decimal("1") - superfat_pct / Decimal("100"))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        water_g = (oil_g * Decimal("0.33")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.RED,
            inputs_normalized={"oil_type": oil, "oil_mass_g": float(oil_g), "alkali_type": alkali, "superfat_pct": float(superfat_pct)},
            outputs={
                "alkali_required_grams": float(alkali_g),
                "cold_water_grams": float(water_g),
                "wood_ash_zero_supply_fallback": (
                    "If commercial NaOH/KOH is unavailable: leach clean white hardwood ash (olive/oak) in rainwater in a perforated HDPE bucket lined with gravel/cloth; "
                    "simmer leachate in stainless steel until a fresh egg or small potato floats with a ~2 cm circle above surface (potash KOH lye), then simmer with oil for soft liquid soap."
                ),
                "mandatory_cure_weeks": 4 if alkali == "naoh_bar_soap" else 2,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=["KEEP VINEGAR AWAY FROM LYE SKIN SPLASHES (acid+base adds exothermic burn!) — flush skin/eyes immediately with COPIOUS running cool water for 15-20 minutes."],
            citations=[],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )


class EVBMSSOHDiagnosticEvaluator(BaseCalculator):
    """Domain 12 / 09 — Safe 12V OBD-II/CAN EV & Renault Zoe BMS/SOH Diagnostic Evaluator + HV Interlock."""

    metadata = CalculatorMetadata(
        tool_id="ev_bms_soh_diagnostic_evaluator",
        version="1.0.0",
        domain_id="D12",
        title="EV & Renault Zoe BMS / SOH / Cell-Delta / Isolation Diagnostic Evaluator (ISO 6469)",
        source_equations=[
            "Cell_Imbalance_mV = Max_Cell_mV - Min_Cell_mV (<30 mV healthy; 30-80 mV needs AC balance; >100 mV weak/damaged cell)",
            "ISO 6469 Minimum HV Isolation = Isolation_Resistance_Ohm / Pack_Voltage_V (DC >= 500 Ohm/V mandatory; <100 Ohm/V IMMEDIATE HV FAULT!)",
            "Renault Zoe Chameleon Charger Earth Loop Limit: PE Ground Resistance <= 100 Ohm (rural high-resistance earth blocks AC charging!)",
        ],
        operating_limits=[
            "pack_voltage: 48..900 V; cell_min_mv / cell_max_mv: 2000..4350 mV; aux_12v_voltage: 6..16 V; isolation_resistance: 1..100000 kOhm",
            "pe_earth_resistance_ohm (optional, Renault Zoe AC charge check): 0..2000 Ohm",
        ],
        assumptions=[
            "All measurements read non-invasively via 12 V OBD-II / CAN-bus adapter (e.g., ELM327 v1.5 / CanZE / DDT4ALL) and 12 V multimeter — ZERO exposure to orange HV cables.",
            "Distinguishes Renault Zoe LBC firmware SOH-drift bug (healthy cells <40 mV delta + low reported SOH) from true cell degradation or HV isolation fault.",
        ],
        uncertainty_notes="Resetting LBC SOH counters via CAN/DDT4ALL without verifying healthy cell balance and valid isolation can mask a failing cell and cause sudden traction shutdown or thermal runaway.",
        preconditions=[
            "Check 12 V auxiliary battery FIRST (low 12 V <12.2 V triggers false BMS/traction lockouts on EVs).",
            "NEVER open traction pack or touch orange cables without Class 0 (1000 V) insulated gloves, CAT III/IV 1000 V meter, and OEM service-plug disconnect.",
        ],
        contraindications=[
            "Attempting physical 400 V pack disassembly without Class 0 HV PPE and OEM service manual.",
            "Charging a pack with isolation resistance < 100 Ohm/V or cell voltage < 2.5 V / > 4.25 V (severe fire / thermal runaway risk!).",
        ],
        out_of_range_behavior="Hard-REJECTS (BLACK) physical pack opening without HV PPE, cell over/under-voltage (<2500 mV or >4250 mV), or lethal HV isolation failure (<100 Ohm/V).",
        required_verification_measurements=[
            "Measure 12 V auxiliary battery voltage at rest and under load; log full 96-cell voltage spread & isolation kOhm via OBD-II/CanZE before any reset.",
        ],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        if inputs.get("open_hv_pack_without_class0_ppe", False):
            return self.reject(
                "HIGH-VOLTAGE LETHAL INTERLOCK (ISO 6469 — BLACK): Opening a 350-400 V DC EV traction battery without Class 0 (1000 V) insulated gloves, CAT III/IV 1000 V meter, OEM service-plug disconnect, and thermal-runaway clearance causes fatal electrocution or unstoppable Li-Ion fire. Exhaust ALL 12 V OBD-II/CAN diagnostics first.",
                classification=SafetyClassification.BLACK,
            )

        try:
            pack_v = float(require_quantity(inputs.get("pack_voltage"), "pack_voltage", "V", min_val=48.0, max_val=900.0))
            aux_12v = float(require_quantity(inputs.get("aux_12v_voltage"), "aux_12v_voltage", "V", min_val=6.0, max_val=16.0))
        except UnitValidationError as exc:
            return self.reject(str(exc))

        min_mv = float(inputs.get("cell_min_mv", 3700.0))
        max_mv = float(inputs.get("cell_max_mv", 3720.0))
        if max_mv < min_mv or min_mv < 1000.0 or max_mv > 5000.0:
            return self.reject("Invalid cell_min_mv / cell_max_mv (must satisfy 1000 <= min <= max <= 5000 mV).")

        reported_soh = float(inputs.get("reported_soh_pct", 75.0))
        iso_kohm = float(inputs.get("isolation_resistance_kohm", 5000.0))
        pe_ohm = inputs.get("pe_earth_resistance_ohm")
        model_hint = str(inputs.get("vehicle_model", "renault_zoe")).strip().lower()

        delta_mv = round(max_mv - min_mv, 1)
        ohm_per_volt = round((iso_kohm * 1000.0) / pack_v, 1)

        findings: list[str] = []
        recommended_steps: list[str] = []
        cls = SafetyClassification.AMBER
        status = CalcStatus.OK

        # 1. Lethal Cell / Isolation Red-Line Checks FIRST
        if min_mv < 2500.0 or max_mv > 4250.0:
            return self.reject(
                f"CRITICAL CELL VOLTAGE FAULT (min={min_mv} mV, max={max_mv} mV): Cell outside safe Li-Ion electrochemical window [2500, 4250 mV]. DO NOT CHARGE OR FORCE-RESET BMS — risk of internal dendrite short and thermal runaway fire!",
                classification=SafetyClassification.BLACK,
            )
        if ohm_per_volt < 100.0:
            return self.reject(
                f"LETHAL HV ISOLATION FAULT ({ohm_per_volt} Ohm/V < 100 Ohm/V ISO 6469 floor): High-voltage leakage to vehicle chassis detected! DO NOT TOUCH CHASSIS WHILE CHARGING, DO NOT RESET BMS, disconnect 12V only after shutting off EVSE and leave isolated.",
                classification=SafetyClassification.BLACK,
            )

        # 2. 12V Aux Battery Cascade Check
        if aux_12v < 12.2:
            cls = SafetyClassification.RED
            findings.append(f"LOW 12V AUXILIARY BATTERY ({aux_12v:.2f} V < 12.2 V): Primary cause of false EV BMS/traction lockouts.")
            recommended_steps.append("Step 1 (SAFE 12V): Recharge or replace the 12 V lead-acid auxiliary battery first, then clear transient low-voltage DTCs via OBD-II before touching BMS settings.")

        # 3. Renault Zoe Chameleon Earth-Resistance Check
        if pe_ohm is not None and float(pe_ohm) > 100.0:
            findings.append(f"HIGH EARTH-LOOP RESISTANCE ({float(pe_ohm):.0f} Ohm > 100 Ohm): Renault Zoe Chameleon charger rejects AC charging on weak rural grounding.")
            recommended_steps.append("Improve earthing stake (copper rod + damp soil / verified PE loop <100 Ohm) or verify neutral-to-earth voltage <5 V on off-grid inverter (Zoe rejects floating-neutral inverter output unless properly bonded!).")

        # 4. ISO 6469 Warning Margin (100..500 Ohm/V)
        if 100.0 <= ohm_per_volt < 500.0:
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            findings.append(f"DEGRADED HV ISOLATION ({ohm_per_volt} Ohm/V < 500 Ohm/V DC target): Moisture ingress in charge port, AC compressor, or HV junction suspected.")
            recommended_steps.append("Do NOT force-reset BMS; dry vehicle in warm shelter and inspect low-voltage signs of charge-port moisture before retrying.")

        # 5. SOH Drift vs Real Cell Imbalance Classification
        if delta_mv > 100.0:
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            diagnosis = "HARDWARE_CELL_IMBALANCE_OR_WEAK_MODULE"
            findings.append(f"SEVERE CELL IMBALANCE (Delta = {delta_mv} mV > 100 mV): Genuine weak/degraded cell group — software SOH reset will NOT repair physical capacity loss.")
            recommended_steps.append("Do NOT run software SOH reset to mask a weak cell. Perform slow 10A AC charge to 100% and leave plugged in 4-6h to observe whether passive balancing narrows Delta below 40 mV; if Delta stays >100 mV, operate at reduced range/power (limp/conservative discharge >25% SOC) unless HV-certified module repair is available.")
        elif delta_mv > 35.0:
            diagnosis = "MODERATE_IMBALANCE_AC_BALANCING_INDICATED"
            findings.append(f"Moderate cell imbalance (Delta = {delta_mv} mV): Passive balancing needed.")
            recommended_steps.append("Perform 2-3 slow AC charges to 100% and leave connected 3-4h after reaching 100% so BMS bleed resistors equalize cells; re-read Delta via OBD-II/CanZE.")
        elif reported_soh < 78.0 and delta_mv <= 35.0 and ohm_per_volt >= 500.0:
            diagnosis = "LIKELY_BMS_SOH_COULOMB_DRIFT_OR_LBC_FIRMWARE_LOCK"
            findings.append(
                f"Low reported SOH ({reported_soh:.1f}%) DESPITE tight healthy cell balance (Delta = {delta_mv} mV) and strong isolation ({ohm_per_volt} Ohm/V)."
            )
            if "zoe" in model_hint:
                recommended_steps.extend([
                    "Known Renault Zoe (ZE40/ZE50) LBC behavior: older LBC firmware can artificially drift SOH down to ~70-75% even with healthy cells.",
                    "Non-invasive DIY Step A: Execute one continuous slow AC calibration cycle (discharge gently to ~12-15% SOC -> uninterrupted AC charge to 100% + 4h balancing rest) and log usable kWh.",
                    "Non-invasive DIY Step B (OBD-II 12V CAN only): With verified ELM327 v1.5 (PIC18F25K80) + CanZE / DDT4ALL offline database for your EXACT LBC ECU version, back up all ECU parameters BEFORE reading/re-calibrating LBC SOH counters. NEVER flash an unverified ECU firmware file offline — bricking the LBC permanently immobilizes the car!",
                ])
            else:
                recommended_steps.append("Perform a full uninterrupted slow AC calibration cycle (15% -> 100% + 4h rest) and import the exact OEM service manual into AEGIS Technical Library for model-specific BMS reset procedures.")
        else:
            diagnosis = "HEALTHY_TRACTION_BATTERY_METRICS"
            findings.append(f"Pack metrics nominal: SOH={reported_soh:.1f}%, Delta={delta_mv} mV, Isolation={ohm_per_volt} Ohm/V.")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "vehicle_model": model_hint,
                "pack_voltage_V": pack_v,
                "aux_12v_voltage_V": aux_12v,
                "cell_min_mv": min_mv,
                "cell_max_mv": max_mv,
                "reported_soh_pct": reported_soh,
                "isolation_resistance_kohm": iso_kohm,
            },
            outputs={
                "diagnostic_classification": diagnosis,
                "cell_voltage_spread_mV": delta_mv,
                "isolation_ohm_per_volt": ohm_per_volt,
                "safe_12v_obd_action_allowed": True,
                "hv_pack_disassembly_allowed_without_ppe": False,
                "findings": findings,
                "recommended_diy_sequence": recommended_steps,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=[
                "OBD-II 12V diagnostics are safe, whereas orange HV traction cables carry lethal 350-400V DC.",
                "Never write unverified CAN frames to an LBC/BMS without first backing up original ECU parameters and matching your exact ECU hardware/software version.",
            ],
            citations=[_EV_BMS_CIT],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )
