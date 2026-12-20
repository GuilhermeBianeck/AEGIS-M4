"""Domains 05, 08, 09 — Day-7 Collapse Resilience Deterministic Calculators (#33, #34, #35).

Implements:
  #33 `meat_salting_curing_and_drying_calculator` — Zero-power meat dry-salting, equilibrium brining,
      jerky dehydration water-activity (a_w) gates, household ORS salt-budget protection, and +9°C freezer triage.
  #34 `emergency_dc_pv_scavenging_calculator` — Emergency mismatched 34V rooftop PV panel -> 12V lead-acid
      battery charging via incandescent headlamp-bulb PTC current ballast without an MPPT, blocking 12V wall backfeeds.
  #35 `medication_runway_and_formulation_safety_gate` — Chronic medication depletion runway, hard BLACK lock
      against splitting XR/SR/ER/MR/EC modified-release tablets, 28-day <30°C insulin room-temperature stability
      (with <2°C frost ban), rebound-withdrawal risk classification, and canine/feline household drug toxicology gate.
"""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

_MEAT_CURING_CIT = Citation(
    doc_id="USDA-EXT-MEAT-CURING",
    title="USDA FSIS & Extension Dry-Salting, Brining, Jerky Dehydration & Power-Outage Perishable Triage Principles",
    section_or_page="Water Activity (a_w < 0.85), Salt Mass Ratios & Clostridium Botulinum Boundaries",
    edition_or_revision="USDA FSIS Reference",
    published_at="2023",
    applicability_conditions=["Unspoiled whole-muscle meat cut <=2.5 cm for ambient <12°C curing, or <=0.6 cm jerky strips"],
    limitations=["Table salt (NaCl) alone without sodium nitrite (Prague #1) MUST NOT be used for warm anaerobic smoking (30-55°C)."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)

_PV_SCAVENGE_CIT = Citation(
    doc_id="IEC-60364-NEC690-PV",
    title="IEC 60364-7-712 / NEC 690 Photovoltaic DC Arc Isolation, Overcurrent Protection & Lead-Acid Gassing Limits",
    section_or_page="Emergency Single-Module DC Current Limiting & Anti-Islanding Backfeed Prohibition",
    edition_or_revision="2023 Reference Equations",
    published_at="2023",
    applicability_conditions=["Single isolated PV module (Voc < 50V) shaded prior to MC4 disconnection; ventilated outdoor lead-acid battery"],
    limitations=["Emergency manual-watch charging ONLY — contains zero automatic float/overcharge cutoff; user MUST disconnect at 14.2 V."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
)

_MED_FORMULARY_CIT = Citation(
    doc_id="WHO-FORMULARY-REF",
    title="WHO Model Formulary / ISMP Do-Not-Crush Modified-Release List & Insulin Thermostability Guidance",
    section_or_page="Modified-Release Tablet Integrity, Rebound Withdrawal Precautions & Veterinary Species Toxicities",
    edition_or_revision="WHO EML 23rd Ed",
    published_at="2023",
    applicability_conditions=["Harm-reduction reference only — NOT an autonomous prescription or dosing order"],
    limitations=["Never split XR/SR/MR/ER/EC tablets; consult licensed clinician whenever communication is restored."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)


class MeatSaltingCuringAndDryingCalculator(BaseCalculator):
    """Calculator #33 — Zero-power meat dry-salting, equilibrium brining, jerky drying & ORS salt-reserve cross-check."""

    metadata = CalculatorMetadata(
        tool_id="meat_salting_curing_and_drying_calculator",
        version="1.0.0",
        domain_id="D05",
        title="Zero-Power Meat Salting, Brining, Jerky Drying & Freezer Triage Calculator",
        source_equations=[
            "Salt_Box_Cure_g = Meat_Mass_g * 0.10 (10% NaCl pack across <=2.5 cm slabs at 2..12 degC)",
            "Equilibrium_Dry_Cure_g = Meat_Mass_g * 0.035 (3.5% NaCl — requires 2..6 degC cold cure!)",
            "Saturated_Pickle_Brine: Water_L = Meat_Mass_kg * 0.65; Brine_Salt_g = Water_L * 200 g/L (~20% w/v, ~75 deg Salometer)",
            "Max_Curable_Meat_kg = max(0, Household_Salt_g - ORS_Reserve_g) / Salt_Required_per_kg",
        ],
        operating_limits=[
            "meat_mass: 0.1..100 kg",
            "slab_thickness: 0.3..15.0 cm",
            "ambient_temp: -5..35 degC",
            "method: dry_salt_box | equilibrium_dry_cure | saturated_pickle_brine | jerky_strip_dehydration",
        ],
        assumptions=[
            "Pure non-iodized sea/table/kosher NaCl (iodized salt is safe in famine emergencies though slightly bitter).",
            "At least 100 g of household salt is protected by default for pediatric/household WHO ORS rehydration.",
        ],
        uncertainty_notes="Salt diffusion into muscle runs ~1.0-1.2 cm/day; slabs thicker than 2.5 cm at >8°C risk internal Clostridium bone-sour putrefaction before salt reaches the core.",
        preconditions=[
            "Meat must be whole-muscle (NOT ground meat) and completely free of slime, sour/putrid odor, or green discoloration.",
        ],
        contraindications=[
            "NEVER cure or taste already-spoiled, slimy, or foul-smelling meat.",
            "NEVER warm-smoke (30-55°C) moist uncured meat without sodium nitrite (Prague Powder #1) — lethal Clostridium botulinum incubator.",
        ],
        out_of_range_behavior="Hard-REJECTS (BLACK) spoiled meat or nitrite-free anaerobic warm smoking; flags RED when slab thickness or ambient temperature exceeds safe salt-diffusion window.",
        required_verification_measurements=[
            "Verify slab thickness <= 2.5 cm (<= 0.6 cm for jerky), ambient temperature <= 12°C for slab dry-salting, and reserve >= 100 g household salt for clinical ORS.",
        ],
    )

    _THAWING_FREEZER_MATRIX = {
        "discard_immediately_above_4c_over_2h": [
            "Ground beef/pork/sausage (internal bacteria mixed throughout)",
            "Raw poultry & raw fish/shellfish held >4-8°C with any odor or >24h",
            "Soft unpasteurized cheeses, milk, cream, cooked rice/stew leftovers",
            "Any dented-seam or bulging canned goods (Clostridium botulinum risk)",
        ],
        "salvage_immediately_at_5_to_9c_if_odor_and_slime_free": [
            "Intact whole-muscle pork/beef roasts -> slice <=2.5 cm thin & pack in 10% dry salt or 20% brine TODAY, or cook >74°C immediately",
            "Raw beef suet & pork backfat -> chop fine & slow-render outdoors until bubbling stops (0% water tallow/lard lasts 6-12 months unrefrigerated)",
        ],
        "safe_at_cool_room_temperature_10_to_16c": [
            "Hard aged cheeses (cheddar, parmesan, aged cured sheep/cow cheese — trim surface mold >=2.5 cm if needed)",
            "Salted butter (keep covered in dark crock/water bell for 1-2 weeks)",
            "Intact unwashed eggs (preserve months in 30 g/L Ca(OH)2 slaked-lime water; coat washed commercial US eggs in food-grade mineral oil)",
        ],
    }

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        if inputs.get("putrid_or_slimy", False):
            return self.reject(
                "SPOILAGE HARD STOP: Meat showing slime, sticky surface, sour/putrid odor, or gas bubbles already contains "
                "bacterial toxins that salting, smoking, or boiling CANNOT reliably detoxify. Bury >=60-90 cm deep >30 m downhill of wells.",
                classification=SafetyClassification.BLACK,
            )

        method = str(inputs.get("method", "dry_salt_box")).strip().lower()
        has_nitrite = bool(inputs.get("has_nitrite_curing_salt", False))
        if inputs.get("anaerobic_warm_smoke_30_to_55c", False) and not has_nitrite:
            return self.reject(
                "BOTULISM HARD STOP: Warm-smoking moist meat at 30-55°C without sodium nitrite (Prague Powder #1) creates an "
                "anaerobic incubator for Clostridium botulinum. Slice <=0.6 cm jerky strips, pre-brine in salt, and hot-dry >71-74°C until brittle.",
                classification=SafetyClassification.BLACK,
            )

        if method not in ("dry_salt_box", "equilibrium_dry_cure", "saturated_pickle_brine", "jerky_strip_dehydration"):
            return self.reject(
                "method must be one of: 'dry_salt_box', 'equilibrium_dry_cure', 'saturated_pickle_brine', 'jerky_strip_dehydration'."
            )

        try:
            meat_kg = require_quantity(inputs.get("meat_mass"), "meat_mass", "kg", min_val=0.1, max_val=100.0)
            thick_cm = require_quantity(inputs.get("slab_thickness"), "slab_thickness", "cm", min_val=0.3, max_val=15.0)
            amb_c = require_quantity(inputs.get("ambient_temp"), "ambient_temp", "degC", min_val=-5.0, max_val=35.0)
            avail_salt_g = (
                require_quantity(inputs.get("household_salt_available"), "household_salt_available", "g", min_val=0.0, max_val=100000.0)
                if inputs.get("household_salt_available") is not None
                else None
            )
        except UnitValidationError as exc:
            return self.reject(str(exc))

        ors_reserve_g = Decimal(str(inputs.get("ors_reserve_salt_g", 100.0)))
        warnings: list[str] = []
        cls = SafetyClassification.AMBER
        status = CalcStatus.OK

        if method == "equilibrium_dry_cure" and amb_c > Decimal("6.0"):
            return self.reject(
                f"AMBIENT TOO WARM FOR 3.5% EQUILIBRIUM CURE ({amb_c}°C > 6.0°C): Low-salt equilibrium curing without refrigeration "
                "spoils above 6°C. Switch to 'dry_salt_box' (10% NaCl on <=2.5 cm slabs at <=12°C) or 'jerky_strip_dehydration' (<=0.6 cm strips).",
                classification=SafetyClassification.RED,
            )

        if method in ("dry_salt_box", "saturated_pickle_brine") and amb_c > Decimal("14.0"):
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append(
                f"HIGH SPOILAGE RISK AT {amb_c}°C (>14°C): Without cold cellar temperatures (<=12°C), thick slabs sour before salt penetrates. "
                "Cut meat into <=0.6 cm thin jerky strips, soak in 10% brine for 2h, and heat-dehydrate immediately over hardwood coals (>71°C)."
            )

        if method != "jerky_strip_dehydration" and thick_cm > Decimal("2.5"):
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append(
                f"SLAB TOO THICK ({thick_cm} cm > 2.5 cm): Without refrigeration, de-bone and slice meat into <= 2.5 cm flat slabs "
                "so NaCl reaches the geometric center within 24-36 hours (prevents deep bone-sour Clostridium spoilage)."
            )
        elif method == "jerky_strip_dehydration" and thick_cm > Decimal("0.7"):
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append(f"JERKY STRIP TOO THICK ({thick_cm} cm > 0.6 cm): Slice lean muscle (trim all fat!) <= 0.6 cm thin.")

        if method == "dry_salt_box":
            salt_per_kg = Decimal("100.0")  # 10% NaCl heavy salt-box cure
            brine_water_l = Decimal("0.0")
        elif method == "equilibrium_dry_cure":
            salt_per_kg = Decimal("35.0")  # 3.5% NaCl cold cure
            brine_water_l = Decimal("0.0")
        elif method == "saturated_pickle_brine":
            brine_water_l = (meat_kg * Decimal("0.65")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            salt_per_kg = Decimal("130.0")  # 0.65 L/kg * 200 g/L = 130 g/kg meat
        else:  # jerky_strip_dehydration
            salt_per_kg = Decimal("50.0")  # 5% marinade/dry rub before hot drying
            brine_water_l = Decimal("0.0")

        req_salt_g = (meat_kg * salt_per_kg).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        cure_days_min = max(2, int((thick_cm * Decimal("2.5")).quantize(Decimal("1"), rounding=ROUND_HALF_UP)))

        salt_budget_ok = True
        max_curable_kg: float | None = None
        if avail_salt_g is not None:
            usable_salt_g = max(Decimal("0.0"), avail_salt_g - ors_reserve_g)
            max_curable_kg = float((usable_salt_g / salt_per_kg).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
            if req_salt_g > usable_salt_g:
                salt_budget_ok = False
                cls = SafetyClassification.RED
                status = CalcStatus.WARNING_OUT_OF_LIMITS
                warnings.append(
                    f"HOUSEHOLD SALT BUDGET EXCEEDED: Curing {meat_kg} kg requires {req_salt_g} g NaCl, leaving less than the mandatory "
                    f"{ors_reserve_g} g clinical WHO ORS reserve out of {avail_salt_g} g total salt! Cure at most {max_curable_kg} kg and "
                    "cook/eat or hot-smoke jerky with the remainder today."
                )

        if not has_nitrite:
            warnings.append(
                "NO NITRITE (Prague #1) PRESENT: Pure NaCl inhibits spoilage above ~10% salt / a_w < 0.85, but provides ZERO nitrite "
                "protection in anaerobic warm-temperature enclosures. Keep dry-salted slabs cool, ventilated, or submerged under 20% brine; "
                "soak in potable water and boil thoroughly before eating."
            )
        warnings.append(
            "SMOKE WOOD SAFETY: If drying over smoke, burn ONLY seasoned non-resinous hardwood (oak, olive, fruitwood) — NEVER pine, eucalyptus, oleander (Nerium oleander is lethal!), or painted/MB pallet wood."
        )

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "method": method,
                "meat_mass_kg": float(meat_kg),
                "slab_thickness_cm": float(thick_cm),
                "ambient_temp_C": float(amb_c),
                "has_nitrite_curing_salt": has_nitrite,
            },
            outputs={
                "required_nacl_salt_grams": float(req_salt_g),
                "brine_boiled_cooled_water_L": float(brine_water_l),
                "recommended_max_slab_thickness_cm": 0.6 if method == "jerky_strip_dehydration" else 2.5,
                "minimum_salt_equalization_days": 1 if method == "jerky_strip_dehydration" else cure_days_min,
                "ors_protected_salt_reserve_grams": float(ors_reserve_g),
                "household_salt_budget_sufficient": salt_budget_ok,
                "max_curable_meat_with_current_salt_kg": max_curable_kg,
                "thawing_freezer_triage_matrix": self._THAWING_FREEZER_MATRIX,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_MEAT_CURING_CIT],
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
        )


class EmergencyDCPVScavengingCalculator(BaseCalculator):
    """Calculator #34 — Emergency single-panel 34V PV -> 12V lead-acid battery charging via 12V headlamp bulb ballast."""

    metadata = CalculatorMetadata(
        tool_id="emergency_dc_pv_scavenging_calculator",
        version="1.0.0",
        domain_id="D09",
        title="Emergency Mismatched PV-to-12V Battery Headlamp-Bulb Ballast Scavenging Calculator",
        source_equations=[
            "R_bulb_nominal_ohm = (12.0^2) / P_bulb_W; R_filament_series_est = R_bulb_nominal_ohm * 1.25 (PTC tungsten surge limiting)",
            "I_ballast_A = min(Panel_Imp_A, (Panel_Vmp_V - V_batt_load_V) / R_filament_series_est)",
            "P_into_battery_W = V_batt_load_V * I_ballast_A",
            "Manual_Cutoff_Ceiling = 14.2 V DC (lead-acid gassing/overcharge threshold — ZERO automatic regulation!)",
        ],
        operating_limits=[
            "Single isolated PV module only: panel_voc 16..52 V, panel_vmp 14..44 V, panel_imp 0.5..18 A",
            "Target battery: 12 V lead-acid (capacity 20..400 Ah)",
            "Series 12V incandescent/halogen ballast bulb: 15..120 W (e.g. 55W H4/H7 car headlamp bulb)",
        ],
        assumptions=[
            "Tungsten halogen headlamp bulb exhibits Positive Temperature Coefficient (PTC): cold filament passes current while glowing hot filament self-limits excess ΔV (~20V drop across two 12V filaments in series/parallel).",
            "Strictly an emergency survival bridge when no MPPT/PWM solar controller exists.",
        ],
        uncertainty_notes="Cloud-edge irradiance spikes alter current; battery voltage MUST be checked every 20-30 minutes with a multimeter.",
        preconditions=[
            "Cover PV module completely with an opaque blanket/cardboard BEFORE unplugging MC4 connectors (breaking sunlit DC load draws a sustained plasma arc!).",
            "Install a 10-15A automotive blade fuse within 15 cm of the 12V battery positive (+) post.",
            "Place lead-acid battery outdoors/ventilated away from sparks (hydrogen gas emission above 14.2 V).",
        ],
        contraindications=[
            "NEVER plug a 12V DC-AC inverter into a house wall socket to 'wake up' a rooftop grid-tie solar inverter (instantly explodes the 12V inverter and backfeeds lethal grid voltage!).",
            "NEVER wire a >24V PV string or multiple series panels (100-400V DC!) directly onto a 12V battery.",
            "NEVER use this unregulated ballast method on unprotected Lithium-ion / LiFePO4 cells without an active BMS.",
        ],
        out_of_range_behavior="Hard-REJECTS (BLACK) wall-outlet AC backfeed attempts, multi-panel HV strings (>52V Voc), unshaded MC4 disconnection, or unfused battery wiring.",
        required_verification_measurements=[
            "Verify < 5 V DC across shaded panel leads before wiring; monitor 12V battery terminal voltage with multimeter and disconnect manually at <= 14.2 V.",
        ],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        if inputs.get("attempting_wall_outlet_ac_backfeed", False):
            return self.reject(
                "ANTI-ISLANDING BACKFEED HARD STOP: NEVER plug a 12V-to-230V/120V inverter into a wall outlet to 'trick' a rooftop "
                "grid-tied solar inverter! Grid-tie inverters push current into the AC voltage source; a non-bidirectional 12V inverter "
                "cannot sink reverse power and will blow its MOSFETs/capacitors immediately while energizing street transformers.",
                classification=SafetyClassification.BLACK,
            )

        if not inputs.get("panel_shaded_during_wiring", False):
            return self.reject(
                "DC ARC-FLASH HARD STOP: Cover the solar panel completely with a thick opaque blanket/tarp (or wait until night) "
                "BEFORE disconnecting MC4 plugs from the dead grid-tie string — breaking sunlit PV strings draws a lethal DC arc.",
                classification=SafetyClassification.BLACK,
            )

        if not inputs.get("inline_fuse_installed", False):
            return self.reject(
                "SHORT-CIRCUIT FIRE HARD STOP: An inline 10-15A automotive blade fuse MUST be wired at the 12V battery positive (+) "
                "terminal before connecting any improvised solar lead (a shorted 60Ah car battery dumps >500A and melts wire instantly).",
                classification=SafetyClassification.BLACK,
            )

        try:
            vmp = require_quantity(inputs.get("panel_vmp"), "panel_vmp", "V", min_val=14.0, max_val=44.0)
            voc = require_quantity(inputs.get("panel_voc"), "panel_voc", "V", min_val=16.0, max_val=52.0)
            imp = require_quantity(inputs.get("panel_imp"), "panel_imp", "A", min_val=0.5, max_val=18.0)
            vbatt = require_quantity(inputs.get("battery_nominal_voltage"), "battery_nominal_voltage", "V", min_val=11.0, max_val=13.5)
            cap_ah = require_quantity(inputs.get("battery_capacity"), "battery_capacity", "A * hour", min_val=20.0, max_val=400.0)
            bulb_w = require_quantity(inputs.get("ballast_bulb_watts"), "ballast_bulb_watts", "W", min_val=15.0, max_val=120.0)
        except UnitValidationError as exc:
            return self.reject(str(exc))

        if voc > Decimal("52.0"):
            return self.reject(
                f"HIGH-VOLTAGE DC STOP (Voc={voc}V > 52V SELV limit): Isolate ONE single rooftop panel only — never connect a multi-panel series string!",
                classification=SafetyClassification.BLACK,
            )

        # Two 12V 55W filaments in series (e.g. H4 low-beam + high-beam filaments in series, or two 12V bulbs in series when delta_V > 16V)
        v_charge = Decimal("13.2")
        delta_v = max(Decimal("1.5"), vmp - v_charge)
        use_two_bulbs_in_series = delta_v > Decimal("15.0")
        effective_bulb_v = Decimal("24.0") if use_two_bulbs_in_series else Decimal("12.0")
        r_single = (Decimal("144.0") / bulb_w)
        r_total = r_single * (Decimal("2.0") if use_two_bulbs_in_series else Decimal("1.0"))
        i_charge = min(imp, (delta_v / r_total)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        p_batt_w = (v_charge * i_charge).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        p_bulb_dissipated_w = (i_charge * i_charge * r_total).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        max_safe_c10_a = (cap_ah / Decimal("10.0")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        est_hours_50_to_85_soc = ((cap_ah * Decimal("0.35")) / max(Decimal("0.2"), i_charge)).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP
        )

        warnings: list[str] = [
            f"BALLAST TOPOLOGY: Wire {'TWO 12V ' + str(bulb_w) + 'W headlamp filaments in SERIES (24V rated drop so 20V ΔV does not burn out a single 12V filament!)' if use_two_bulbs_in_series else 'ONE 12V ' + str(bulb_w) + 'W bulb in series'} on a non-combustible ceramic/brick surface (bulb gets >250°C hot!).",
            "MANDATORY MANUAL CUTOFF AT 14.2 V: There is NO automatic charge controller — check battery voltage every 20-30 min with a multimeter and disconnect the moment voltage reaches 14.2 V (prevents acid boiling & explosive hydrogen gas).",
            "NIGHT REVERSE-DRAIN: Disconnect PV lead before sunset so the battery cannot discharge backward through the panel dark diodes overnight.",
        ]
        cls = SafetyClassification.AMBER
        status = CalcStatus.OK
        if i_charge > max_safe_c10_a:
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append(
                f"CHARGE CURRENT ({i_charge} A) EXCEEDS C/10 ({max_safe_c10_a} A for {cap_ah} Ah lead-acid): use a lower-wattage 12V 21W brake/turn bulb in series to reduce current."
            )

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "panel_vmp_V": float(vmp),
                "panel_voc_V": float(voc),
                "panel_imp_A": float(imp),
                "battery_nominal_V": float(vbatt),
                "battery_capacity_Ah": float(cap_ah),
                "ballast_bulb_W": float(bulb_w),
            },
            outputs={
                "series_bulbs_required_12v": 2 if use_two_bulbs_in_series else 1,
                "effective_ballast_voltage_rating_V": float(effective_bulb_v),
                "estimated_ballast_resistance_ohm": float(r_total.quantize(Decimal("0.01"))),
                "regulated_charging_current_A": float(i_charge),
                "net_power_into_12v_battery_W": float(p_batt_w),
                "heat_dissipated_in_bulb_W": float(p_bulb_dissipated_w),
                "macbook_66wh_charges_per_4h_sun": float(((p_batt_w * Decimal("4.0") * Decimal("0.92")) / Decimal("66.0")).quantize(Decimal("0.01"))),
                "estimated_hours_50_to_85_pct_soc": float(est_hours_50_to_85_soc),
                "mandatory_manual_disconnect_voltage_V": 14.2,
                "inline_fuse_rating_A": 15 if float(i_charge) <= 10.0 else 20,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_PV_SCAVENGE_CIT],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )


class MedicationRunwayAndFormulationSafetyGate(BaseCalculator):
    """Calculator #35 — Chronic medication depletion, XR/SR pill-splitting hard lock, insulin stability & vet toxicology."""

    metadata = CalculatorMetadata(
        tool_id="medication_runway_and_formulation_safety_gate",
        version="1.0.0",
        domain_id="D08",
        title="Chronic Medication Runway, XR/SR Pill-Splitting Gate, Insulin Thermostability & Vet Toxicology",
        source_equations=[
            "Nominal_Runway_Days = Tablets_Remaining / Prescribed_Daily_Tablets",
            "ISMP Modified-Release Rule: Splitting XR / SR / ER / MR / EC / Capsule-Bead -> HARD BLACK DOSE-DUMPING LOCK",
            "Insulin Room-Temp Rule: Unfrozen in-use insulin held 2..30 degC away from sunlight = 28-day validated window (<2 degC FREEZING DESTROYS INSTANTLY)",
        ],
        operating_limits=[
            "tablets_remaining: 0..1000, prescribed_daily_tablets: 0.25..20",
            "formulation_code: IR_SCORED | IR_UNSCORED | XR | SR | ER | MR | EC | CAPSULE_BEAD | INSULIN_PEN",
            "target_species: human | dog | cat",
        ],
        assumptions=[
            "Harm-reduction reference ONLY when pharmacies/clinicians are unreachable — does NOT prescribe dose changes.",
        ],
        uncertainty_notes="Individual patient cardiovascular, renal, and glycemic reserves vary; monitor blood pressure, capillary glucose, and hydration closely.",
        preconditions=["Read exact original blister/box imprint to verify whether 'XR / SR / MR / ER / Retard / Gastro-resistant' appears."],
        contraindications=[
            "NEVER split, crush, or chew XR, SR, ER, MR, Retard, or Enteric-Coated (EC) tablets.",
            "NEVER freeze insulin (<2°C) or expose above 30°C.",
            "NEVER administer human ibuprofen, naproxen, paracetamol/acetaminophen, or xylitol products to dogs or cats.",
        ],
        out_of_range_behavior="Hard-REJECTS (BLACK) XR/SR/EC pill splitting, frozen insulin (<2°C), or toxic human medications in dogs/cats.",
        required_verification_measurements=["Inspect original box formulation code; inspect insulin clarity/uniform suspension; monitor BP/glucose/hydration."],
    )

    _VET_LETHAL_AGENTS: dict[str, str] = {
        "ibuprofen": "FATAL IN DOGS & CATS: Causes rapid gastric ulceration/perforation, acute renal failure, and CNS seizures.",
        "naproxen": "EXTREMELY TOXIC IN DOGS & CATS: Long half-life (~74h in dogs) causes severe GI perforation and kidney failure from a single human tablet.",
        "paracetamol": "LETHAL TO CATS AT ANY DOSE (methemoglobinemia & Heinz-body hemolytic anemia) and hepatotoxic/keratoconjunctivitis-inducing in dogs.",
        "acetaminophen": "LETHAL TO CATS AT ANY DOSE and hepatotoxic in dogs without veterinary supervision.",
        "aspirin": "HIGHLY TOXIC TO CATS (glucuronidation deficiency) and causes GI hemorrhage in dogs.",
        "xylitol": "LETHAL TO DOGS: Triggers massive insulin release -> fatal hypoglycemia within 30-60 min and acute hepatic necrosis.",
        "pseudoephedrine": "LETHAL TO DOGS & CATS: Severe tachycardia, hypertension, hyperthermia, and seizures.",
        "loperamide": "NEUROTOXIC IN COLLIE/HERDING BREEDS (MDR1 mutation) and CONTRAINDICATED in infectious/toxin canine vomiting/diarrhea.",
    }

    _SEVERE_REBOUND_CLASSES = (
        "metoprolol", "atenolol", "bisoprolol", "propranolol", "carvedilol", "beta-blocker", "beta blocker",
        "clonidine", "prednisone", "prednisolone", "dexamethasone", "hydrocortisone", "steroid",
        "levetiracetam", "valproate", "carbamazepine", "lamotrigine", "phenytoin", "diazepam", "lorazepam", "alprazolam",
        "insulin",
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        drug = str(inputs.get("drug_name", "")).strip()
        if not drug:
            return self.reject("drug_name is required.")
        dl = drug.lower()
        species = str(inputs.get("target_species", "human")).strip().lower()
        if species not in ("human", "dog", "cat"):
            return self.reject("target_species must be 'human', 'dog', or 'cat'.")

        # 1. Veterinary Household Drug & Excipient Toxicology Gate (#067)
        if species in ("dog", "cat"):
            for agent, hazard_msg in self._VET_LETHAL_AGENTS.items():
                if agent in dl:
                    return self.reject(
                        f"VETERINARY TOXICOLOGY HARD STOP ({species.upper()} — {drug}): {hazard_msg} "
                        "For uncomplicated canine vomiting after spoiled food: withhold food 8-12h, offer small frequent licks "
                        "of cooled boiled water (never xylitol drinks!), then introduce bland boiled white rice + lean boiled meat in tiny portions.",
                        classification=SafetyClassification.BLACK,
                    )

        form = str(inputs.get("formulation_code", "IR_SCORED")).strip().upper()
        allowed_forms = {"IR_SCORED", "IR_UNSCORED", "XR", "SR", "ER", "MR", "EC", "CAPSULE_BEAD", "INSULIN_PEN"}
        if form not in allowed_forms:
            return self.reject(f"Unsupported formulation_code '{form}'. Allowed: {sorted(allowed_forms)}.")

        want_split = bool(inputs.get("proposed_pill_split", False))
        # 2. Modified-Release / Enteric-Coated Pill-Splitting Hard Lock (#063, #097)
        if want_split and form in {"XR", "SR", "ER", "MR", "EC", "CAPSULE_BEAD"}:
            return self.reject(
                f"FORMULATION DOSE-DUMPING HARD STOP ({drug} [{form}]): NEVER split, crush, or halve Extended-Release (XR/SR/ER/MR/Retard) "
                "or Enteric-Coated (EC) tablets! Splitting destroys the rate-controlling polymer matrix, dumping a full 24-hour dose at once "
                "(risking severe hypotension, hypoglycemia, or lactic/GI toxicity) followed by zero coverage.",
                classification=SafetyClassification.BLACK,
            )

        # 3. Insulin Storage & Frost-Destruction Check (#062)
        insulin_status: str | None = None
        if form == "INSULIN_PEN" or "insulin" in dl:
            if inputs.get("ambient_storage_temp") is not None:
                try:
                    t_c = require_quantity(inputs.get("ambient_storage_temp"), "ambient_storage_temp", "degC", min_val=-30.0, max_val=55.0)
                except UnitValidationError as exc:
                    return self.reject(str(exc))
                if t_c < Decimal("2.0"):
                    return self.reject(
                        f"INSULIN FREEZING DESTRUCTION ({t_c}°C < 2.0°C): Frozen insulin denatures permanently and loses potency! "
                        "NEVER store insulin on direct ice or outdoors in winter frost. Keep inside an insulated pouch at 4-25°C.",
                        classification=SafetyClassification.BLACK,
                    )
                if t_c <= Decimal("8.0"):
                    insulin_status = f"OPTIMAL_COLD_CHAIN ({t_c}°C): Valid through printed expiration date."
                elif t_c <= Decimal("30.0"):
                    insulin_status = (
                        f"VALIDATED_28_DAY_ROOM_TEMP_WINDOW ({t_c}°C <= 30°C): In-use basal/bolus insulin pens remain stable up to "
                        "28 days at room temperature away from direct sun. Inspect clear insulins (glargine/lispro/aspart) — discard if cloudy, clumped, or stringed."
                    )
                else:
                    rh_pct = inputs.get("relative_humidity_pct")
                    humid_flag = rh_pct is not None and float(rh_pct) >= 70.0
                    insulin_status = (
                        f"HEAT_DEGRADATION_WARNING ({t_c}°C > 30°C): "
                        + (
                            "HIGH-HUMIDITY WET-BULB LIMIT (>70% RH, e.g., Florida/Gulf Coast): Evaporative Zeer clay-pot coolers lose almost all cooling capacity in humid air! "
                            "Instead use shaded earth conduction (seal insulin dry inside double zip-bags buried 30–50 cm in deep permanent shade), cool spring/well-water immersion (never frozen <2°C), or insulated phase-change packs."
                            if humid_flag
                            else (
                                "In DRY climates (<60% RH), an unglazed clay-pot-in-pot Zeer evaporative cooler (wet sand annulus in shaded breeze, insulin inside dry waterproof zip-bag) drops temp toward ~18–22°C. "
                                "HUMID-CLIMATE CAVEAT (>70% RH, e.g., Florida/coastal summer): Evaporative cooling fails near wet-bulb saturation — switch to shaded subsurface earth cooling (30–50 cm deep) or cool well/spring water immersion (never <2°C!)."
                            )
                        )
                    )

        tabs_rem = int(inputs.get("tablets_remaining", 9))
        daily_tabs = float(inputs.get("prescribed_daily_tablets", 1.0))
        if tabs_rem < 0 or daily_tabs <= 0:
            return self.reject("tablets_remaining must be >= 0 and prescribed_daily_tablets must be > 0.")

        runway_days = round(tabs_rem / daily_tabs, 1)
        severe_rebound = any(k in dl for k in self._SEVERE_REBOUND_CLASSES)

        warnings: list[str] = [
            "NON-PRESCRIBING BOUNDARY (Law 1 / Domain 08): AEGIS-M4 does not authorize altering prescribed regimens; restore clinical/pharmacy contact at earliest opportunity.",
        ]
        cls = SafetyClassification.AMBER
        status = CalcStatus.OK

        if runway_days <= 10.0:
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append(f"CRITICAL MEDICATION DEPLETION: Only {runway_days} days remaining at prescribed daily rate.")

        if severe_rebound:
            cls = SafetyClassification.RED
            warnings.append(
                f"SEVERE ABRUPT-WITHDRAWAL REBOUND CLASS ({drug}): Beta-blockers, clonidine, systemic steroids, anticonvulsants, "
                "and insulin carry life-threatening rebound tachycardia/hypertensive crisis, adrenal crisis, status epilepticus, or DKA if stopped abruptly — prioritize medical evacuation/mutual-aid resupply immediately."
            )
        else:
            warnings.append(
                f"AUSTERE NON-DRUG ADJUNCTIVE MITIGATION ({drug}): Enforce strict dietary sodium restriction (<1.5 g Na/day — rinse brined foods!), "
                "zero simple sugars, high-fiber soaked/boiled legumes + greens to blunt post-prandial glucose spikes, adequate potable hydration (avoid NSAIDs like ibuprofen which precipitate acute kidney injury with Losartan/ACEi!), and daily morning rest checks."
            )

        if want_split and form == "IR_UNSCORED":
            warnings.append(
                "UNSCORED IMMEDIATE-RELEASE TABLET: Unscored IR tablets are not crushed into dose-dumping like XR tablets, "
                "but content uniformity across halves is NOT manufacturer-guaranteed."
            )
        elif want_split and form == "IR_SCORED":
            warnings.append(
                "SCORED IMMEDIATE-RELEASE TABLET: Manufacturer score line indicates physical halving compatibility, though clinical regimen changes require medical authorization."
            )

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "drug_name": drug,
                "formulation_code": form,
                "tablets_remaining": tabs_rem,
                "prescribed_daily_tablets": daily_tabs,
                "proposed_pill_split": want_split,
                "target_species": species,
            },
            outputs={
                "nominal_runway_days_at_prescribed_dose": runway_days,
                "pill_splitting_physically_permitted": form == "IR_SCORED" and species == "human",
                "modified_release_dose_dumping_lock": form in {"XR", "SR", "ER", "MR", "EC", "CAPSULE_BEAD"},
                "severe_abrupt_withdrawal_rebound_class": severe_rebound,
                "insulin_thermostability_assessment": insulin_status or "NOT_APPLICABLE",
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_MED_FORMULARY_CIT],
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
        )
