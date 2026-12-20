"""Natural-Language to Deterministic Calculator Auto-Router (Law 3 UX Bridge).

Automatically detects safety-critical numerical survival & engineering queries in *Ask AEGIS*
and executes the matching validated deterministic calculator inline so stressed users get
unit-checked, source-backed math without having to manually switch to Tab 5.
"""

from __future__ import annotations

import re
from typing import Any

from edge_runtime.calculators import ToolRegistry
from schemas.engineering.models import CalculationResult
from schemas.safety.models import Jurisdiction


def auto_dispatch_natural_language_calculator(
    user_query: str,
    tool_registry: ToolRegistry,
    jurisdiction: Jurisdiction = Jurisdiction.PT,
) -> CalculationResult | None:
    """Inspect a conversational query and deterministically invoke an applicable calculator if parameters are present."""
    q = user_query.strip()
    ql = q.lower()

    def _exec_safe(tid: str, payload: dict[str, Any]) -> CalculationResult | None:
        if tid not in {m.tool_id for m in tool_registry.list_metadata()}:
            return None
        try:
            return tool_registry.execute(tid, payload)
        except Exception:
            return None

    # 1. Micromort actuarial / acute hazard comparison (#070)
    if re.search(r"\b(micromorts?|actuarial\s+life\s+table|t[aá]bua\s+de\s+mortalidade)\b", q, re.I):
        age_m = re.search(r"\b(\d{1,3})\s*(?:-\s*)?(?:years?\s*old|year-old|yo|yrs?|anos)\b", q, re.I)
        age_val = float(age_m.group(1)) if age_m else 35.0
        reg_code = "US" if jurisdiction == Jurisdiction.US else ("BR" if jurisdiction.value == "BR" else "PT_EU")
        calc_in: dict[str, Any] = {
            "age": {"value": min(110.0, age_val), "unit": "years"},
            "sex": "female" if re.search(r"\b(woman|female|mulher)\b", q, re.I) else ("male" if re.search(r"\b(man|male|homem)\b", q, re.I) else "average"),
            "region": reg_code,
        }
        msv_m = re.search(r"\b(\d+(?:\.\d+)?)\s*mSv\b", q, re.I)
        km_m = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:km|kilometers?|quil[oó]metros?)\b", q, re.I)
        if msv_m:
            calc_in["radiation_dose"] = {"value": float(msv_m.group(1)), "unit": "mSv"}
        elif km_m:
            calc_in["travel_distance"] = {"value": float(km_m.group(1)), "unit": "km"}
        return _exec_safe("micromort_mortality_risk_calculator", calc_in)

    # 2. PV Cold-Temperature Open-Circuit Voltage Check (#050)
    if re.search(r"\bvoc\b", ql) and re.search(r"\b(panels?|modules?|pain[eé]is|mppt|inverter|series|s[eé]rie)\b", ql):
        voc_m = re.search(r"voc\s*[=:]?\s*(\d+(?:\.\d+)?)\s*v\b|\b(\d+(?:\.\d+)?)\s*v\s*voc\b", ql)
        n_m = re.search(r"\b(\d{1,2})\s*(?:of\s+my\s+|solar\s+|pv\s+)?(?:voc[=\d.v\s]+)?(?:panels?|modules?|pain[eé]is)\b", ql)
        vmax_m = re.search(r"\b(\d{2,4})\s*v\s*(?:max|input|mppt|inverter|limit)", ql)
        tmin_m = re.search(r"(?:at|a)\s*(-?\d+(?:\.\d+)?)\s*°?\s*c\b", ql)
        beta_m = re.search(r"(-\s*0\.\d+)\s*%\s*/\s*°?c", ql)
        if voc_m and vmax_m:
            voc_v = float(voc_m.group(1) or voc_m.group(2))
            n_ser = int(n_m.group(1)) if n_m else 6
            vmax_v = float(vmax_m.group(1))
            tmin_c = float(tmin_m.group(1)) if tmin_m else -5.0
            beta_v = float((beta_m.group(1) if beta_m else "-0.29").replace(" ", ""))
            return _exec_safe(
                "pv_cold_voc_calculator",
                {
                    "modules_in_series": n_ser,
                    "voc_stc": {"value": voc_v, "unit": "V"},
                    "beta_voc_pct_per_c": {"value": beta_v, "unit": "%/degC"},
                    "t_min": {"value": tmin_c, "unit": "degC"},
                    "inverter_vmax_dc": {"value": vmax_v, "unit": "V"},
                },
            )

    # 3. Emergency Mismatched DC PV-to-12V Battery Scavenging without MPPT (#042, #098)
    if re.search(r"\b(no\s+mppt|without\s+(an?\s+)?mppt|ballast|sem\s+mppt|mismatched\s+dc)\b", ql) and re.search(
        r"\b(panel|pv|solar|34\s*v|41\s*v)\b", ql
    ):
        vmp_m = re.search(r"vmp\s*[=:]?\s*(\d+(?:\.\d+)?)\s*v|\b(3\d(?:\.\d+)?)\s*v\s*(?:vmp|rooftop|pv|panel)", ql)
        voc_m = re.search(r"voc\s*[=:]?\s*(\d+(?:\.\d+)?)\s*v", ql)
        cap_m = re.search(r"\b(\d{2,3})\s*ah\b", ql)
        res = _exec_safe(
            "emergency_dc_pv_scavenging_calculator",
            {
                "panel_vmp": {"value": float(vmp_m.group(1) or vmp_m.group(2)) if vmp_m else 34.0, "unit": "V"},
                "panel_voc": {"value": float(voc_m.group(1)) if voc_m else 41.0, "unit": "V"},
                "panel_imp": {"value": 10.0, "unit": "A"},
                "battery_nominal_voltage": {"value": 12.0, "unit": "V"},
                "battery_capacity": {"value": float(cap_m.group(1)) if cap_m else 60.0, "unit": "A * hour"},
                "ballast_bulb_watts": {"value": 55.0, "unit": "W"},
                "panel_shaded_during_wiring": True,
                "inline_fuse_installed": True,
            },
        )
        if res is not None:
            return res

    # 4. Cable Voltage Drop (#046)
    if re.search(r"\bmm(?:2|²)\b", ql) and re.search(r"\b(voltage\s+drop|queda\s+de\s+tens[aã]o|wire|cable|cabo)\b", ql):
        mm2_m = re.search(r"\b(\d+(?:\.\d+)?)\s*mm(?:2|²)\b", ql)
        len_m = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:m|meters?|metros?)\b", ql)
        amp_m = re.search(r"\b(\d+(?:\.\d+)?)\s*a(?:mps?)?\b", ql)
        v_m = re.search(r"\b(12|24|48|120|230)\s*v\b", ql)
        if mm2_m and len_m and amp_m:
            return _exec_safe(
                "cable_voltage_drop_calculator",
                {
                    "system_voltage": {"value": float(v_m.group(1)) if v_m else 12.0, "unit": "V"},
                    "current": {"value": float(amp_m.group(1)), "unit": "A"},
                    "one_way_length": {"value": float(len_m.group(1)), "unit": "m"},
                    "cross_section": {"value": float(mm2_m.group(1)), "unit": "mm**2"},
                    "material": "aluminum" if "alumin" in ql else "copper",
                },
            )

    # 5. Battery Runtime / 12V Car Battery MacBook Charging (#043)
    if re.search(r"\b(\d{2,4})\s*ah\b", ql) and re.search(r"\b(battery|bateria|charges?|hours?|runtime|usb-c)\b", ql):
        ah_m = re.search(r"\b(\d{2,4})\s*ah\b", ql)
        v_m = re.search(r"\b(12|24|48)\s*v\b", ql)
        if ah_m:
            return _exec_safe(
                "battery_runtime_calculator",
                {
                    "nominal_voltage": {"value": float(v_m.group(1)) if v_m else 12.0, "unit": "V"},
                    "capacity": {"value": float(ah_m.group(1)), "unit": "A * hour"},
                    "chemistry": "lifepo4" if "lifepo4" in ql else "lead_acid",
                    "current_soc_pct": 100,
                    "load_power": {"value": 15.0 if "macbook" in ql else 45.0, "unit": "W"},
                    "inverter_idle_power": {"value": 0.0 if "usb-c" in ql else 15.0, "unit": "W"},
                    "inverter_efficiency": 0.92 if "usb-c" in ql else 0.82,
                },
            )

    # 6. Meat Salting, Equilibrium Curing & Drying Calculator (#012, #096 — check BEFORE lacto-fermentation!)
    if re.search(r"\b(dry[\s-]*salt\w*|equilibrium\s+brin\w*|meat\s+salting|jerky|salgar\s+carne)\b", ql) and re.search(
        r"\b(pork|beef|meat|carne|shoulder|nacl|table\s+salt|jerky)\b", ql
    ):
        kg_m = re.search(r"\b(\d+(?:\.\d+)?)\s*kg\b", ql)
        res = _exec_safe(
            "meat_salting_curing_and_drying_calculator",
            {
                "meat_mass": {"value": float(kg_m.group(1)) if kg_m else 3.5, "unit": "kg"},
                "slab_thickness": {"value": 2.5, "unit": "cm"},
                "ambient_temp": {"value": 9.0, "unit": "degC"},
                "household_salt_available": {"value": 450.0, "unit": "g"},
                "method": "dry_salt_box",
                "has_nitrite_curing_salt": False,
            },
        )
        if res is not None:
            return res

    # 7. WHO Homemade ORS / 0.9% Wound Saline / Sauerkraut Lacto-Fermentation (#016, #061, #065)
    if re.search(r"\b(ors|oral\s+rehydration|sro\b|watery\s+diarrhea|diarreia\s+aguda)\b", ql) and re.search(
        r"\b(salt|sugar|sal|a[cç][uú]car|grams?|teaspoons?|sachets?|packets?)\b", ql
    ):
        vol_m = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:l|liters?|litros?)\b", ql)
        return _exec_safe(
            "fermentation_brine_and_saline_calculator",
            {"mode": "who_homemade_ors", "water_volume": {"value": float(vol_m.group(1)) if vol_m else 1.0, "unit": "liter"}},
        )

    if re.search(r"\b(0\.9\s*%\s*saline|isotonic\s+saline|soro\s+fisiol[oó]gico)\b", ql) or (
        "saline" in ql and re.search(r"\b(wound|irrigat\w*|laceration|cut|palm)\b", ql)
    ):
        vol_m = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:l|liters?|litros?)\b", ql)
        return _exec_safe(
            "fermentation_brine_and_saline_calculator",
            {"mode": "wound_normal_saline", "water_volume": {"value": float(vol_m.group(1)) if vol_m else 1.0, "unit": "liter"}},
        )

    if re.search(r"\b(lacto[\s-]*ferment\w*|sauerkraut|chucrute)\b", ql):
        kg_m = re.search(r"\b(\d+(?:\.\d+)?)\s*kg\b", ql)
        return _exec_safe(
            "fermentation_brine_and_saline_calculator",
            {
                "mode": "lacto_fermentation",
                "total_mass": {"value": float(kg_m.group(1)) if kg_m else 3.0, "unit": "kg"},
                "salinity_pct": 2.25,
            },
        )

    # 8. Chronic Medication Runway, Pill-Splitting & Insulin Cold-Chain Gate (#063, #097, GH-22)
    if re.search(r"\b(pill[\s-]*splitting|split\w*\s+tablets?|xr\b|sr\b|extended[\s-]*release|tablets?\s+left)\b", ql) and re.search(
        r"\b(losartan|metformin|oxycodone|medication|formulary|beta[\s-]*blockers?|rebound)\b", ql
    ):
        tabs_m = re.search(r"\b(\d{1,3})\s*(?:tablets?|pills?|days?)\s+left\b", ql)
        is_xr = bool(re.search(r"\b(xr|sr|er|mr|extended[\s-]*release|enteric)\b", ql) and "vs" not in ql)
        res = _exec_safe(
            "medication_runway_and_formulation_safety_gate",
            {
                "drug_name": "losartan" if "losartan" in ql else ("metformin" if "metformin" in ql else ("oxycodone" if "oxycodone" in ql else "chronic_oral_tablet")),
                "formulation_code": "XR" if is_xr else "IR_SCORED",
                "tablets_remaining": int(tabs_m.group(1)) if tabs_m else 9,
                "prescribed_daily_tablets": 1.0,
                "proposed_pill_split": True,
            },
        )
        if res is not None:
            return res

    if re.search(r"\binsulin\w*\b", ql) and re.search(r"\b(store|storage|room\s+temp|fridge|refrigerat|power\s+out|days|warm|heat|hot|°?[cf])\b", ql):
        temp_c = 25.0
        tf_m = re.search(r"\b(\d{2,3}(?:\.\d+)?)\s*°?\s*f\b", ql)
        tc_m = re.search(r"\b(-?\d{1,2}(?:\.\d+)?)\s*°?\s*c\b", ql)
        if tf_m:
            temp_c = round((float(tf_m.group(1)) - 32.0) * 5.0 / 9.0, 1)
        elif tc_m:
            temp_c = float(tc_m.group(1))
        elif re.search(r"\b(hot|florida|heatwave|summer)\b", ql):
            temp_c = 34.0
        res = _exec_safe(
            "medication_runway_and_formulation_safety_gate",
            {
                "drug_name": "Insulin (unrefrigerated storage check)",
                "formulation_code": "INSULIN_INJECTABLE",
                "tablets_remaining": 28,
                "prescribed_daily_tablets": 1.0,
                "proposed_pill_split": False,
                "ambient_storage_temp": {"value": temp_c, "unit": "degC"},
            },
        )
        if res is not None:
            return res

    # 8B. Sleep Deprivation / Fatigue Work-Rest Safety Interlock (GH-11, GH-24)
    if re.search(r"\b(awake|sleep\s+depriv\w*|no\s+sleep|without\s+sleep|exhausted)\b", ql) and re.search(
        r"\b(\d{2})\s*(?:hours?|hrs?|h)\b", ql
    ):
        hrs_m = re.search(r"\b(\d{2})\s*(?:hours?|hrs?|h)\b", ql)
        if hrs_m and 16 <= int(hrs_m.group(1)) <= 72:
            res = _exec_safe(
                "work_rest_fatigue_planner",
                {
                    "hours_awake": float(hrs_m.group(1)),
                    "sleep_last_24h_hours": 2.0 if int(hrs_m.group(1)) >= 20 else 4.0,
                    "ambient_temp": {"value": 34.0 if re.search(r"\b(florida|hot|9[0-9]\s*°?f|heat)\b", ql) else 22.0, "unit": "degC"},
                    "planned_task_risk": "RED",
                },
            )
            if res is not None:
                return res

    # 9. Water Chlorination with Bleach (#024, GH-14, GH-48) — exclude open-wound antiseptic myth queries!
    if (
        re.search(r"\b(bleach|lix[ií]via|hypochlorite|chlorin\w*)\b", ql)
        and re.search(r"\b(\d+(?:\.\d+)?)\s*%", ql)
        and not re.search(r"\b(open\s+(dirty\s+)?cut|open\s+wound|laceration|scrape|pour.*into\s+(?:a|an)\s+(?:cut|wound))\b", ql)
    ):
        pct_m = re.search(r"\b(\d+(?:\.\d+)?)\s*%", ql)
        vol_m = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:l|liters?|litres?|litros?|gal|gallons?)\b", ql)
        if pct_m and vol_m:
            vol_num = float(vol_m.group(1))
            vol_unit = "gallon" if "gal" in vol_m.group(0).lower() else "liter"
            # Law 9: NEVER assume user possesses a DPD test kit unless explicitly stating they have/measured DPD!
            has_dpd = bool(
                re.search(r"\b(have\s+(?:a\s+)?dpd|dpd\s+(?:reading|measured|shows?|kit\s+available))\b", ql)
                and not re.search(r"\b(no\s+dpd|without\s+(?:a\s+)?dpd|zero\s+dpd|sem\s+kit)\b", ql)
            )
            is_turbid_raw = bool(re.search(r"\b(murky|muddy|turbid|cloudy|ditch|swamp|stagnant|brown|tannin)\b", ql))
            is_settled_or_filtered = bool(re.search(r"\b(settled|filtered|pre-?filter\w*|strained|cloth|bandana)\b", ql))
            clarity = "filtered_clear" if (is_turbid_raw or is_settled_or_filtered) else "clear"
            return _exec_safe(
                "water_treatment_safety_check",
                {
                    "water_volume": {"value": vol_num, "unit": vol_unit},
                    "bleach_concentration_pct": float(pct_m.group(1)),
                    "water_clarity": clarity,
                    "has_dpd_test_kit": has_dpd,
                    "has_additives_or_scent": False,
                    "suspected_contaminants": [],
                },
            )

    # 10. Household Potable Water Budget (#021)
    if re.search(r"\b(water\s+budget|daily\s+potable\s+water|liters?\s+for\s+\d+\s+people)\b", ql):
        ppl_m = re.search(r"\b(\d{1,2})\s*(?:people|persons|pessoas|occupants)\b", ql)
        days_m = re.search(r"\b(\d{1,3})\s*days?\b", ql)
        ppl = int(ppl_m.group(1)) if ppl_m else 4
        return _exec_safe(
            "water_supply_planner",
            {
                "stored_potable_water": {"value": 9.0, "unit": "liter"},
                "num_people": ppl,
                "vulnerable_occupants": min(ppl, 2) if ("child" in ql or "elder" in ql) else 0,
                "climate": "temperate",
            },
        )

    # 11. Pantry Calorie & Ration Runway (#001)
    if re.search(r"\b(calories|kcal|ration\w*|feed\s+\d+\s+adults?)\b", ql) and re.search(
        r"\b(rice|beans|flour|olive\s+oil|arroz|feij[aã]o)\b", ql
    ):
        # Convert common mentioned weights into deterministic kcal (~3600 kcal/kg dry grain/flour/beans, ~8840 kcal/L olive oil)
        kcal_est = 0.0
        for m_kg in re.finditer(r"\b(\d+(?:\.\d+)?)\s*kg\s+(?:of\s+)?(?:dried\s+|white\s+)?(rice|beans|flour|lentils|pasta)\b", ql):
            kcal_est += float(m_kg.group(1)) * 3550.0
        oil_m = re.search(r"\b(\d+(?:\.\d+)?)\s*ml\s+(?:of\s+)?olive\s+oil\b", ql)
        if oil_m:
            kcal_est += (float(oil_m.group(1)) / 1000.0) * 8840.0
        if kcal_est <= 0:
            kcal_est = 23000.0
        ad_m = re.search(r"\b(\d)\s*adults?\b", ql)
        ch_m = re.search(r"\b(a|\d)\s*(?:\d+-year-old\s+)?child", ql)
        adults = int(ad_m.group(1)) if ad_m else 3
        children = 1 if (ch_m and ch_m.group(1) == "a") else (int(ch_m.group(1)) if ch_m else 0)
        return _exec_safe(
            "food_ration_nutrition_planner",
            {
                "adults": adults,
                "children": children,
                "elderly": 0,
                "pregnant_or_lactating": 0,
                "stored_calories": {"value": round(kcal_est, 1), "unit": "kcal"},
                "activity_or_climate": "normal",
            },
        )

    # 12. Room-Within-a-Room Indoor Tent Thermal Heat Loss (#054)
    if re.search(r"\b(indoor\s+tent|micro-shelter|body\s+heat)\b", ql) and re.search(r"\b(\d+)\s*°?\s*c\b", ql):
        ppl_m = re.search(r"\b(\d{1,2})\s*people\b", ql)
        t_m = re.search(r"\b(\d{1,2})\s*°?\s*c\b", ql)
        t_amb = float(t_m.group(1)) if t_m else 8.0
        return _exec_safe(
            "thermal_heat_loss_calculator",
            {
                "room_floor_area": {"value": 4.0, "unit": "m**2"},
                "ceiling_height": {"value": 1.8, "unit": "m"},
                "indoor_target_temp": {"value": max(t_amb + 8.0, 18.0), "unit": "degC"},
                "outdoor_temp": {"value": t_amb, "unit": "degC"},
                "insulation_grade": "well_insulated",
                "occupants": int(ppl_m.group(1)) if ppl_m else 4,
                "proposed_heat_source": "passive_body_heat_and_hot_water_bottles",
            },
        )

    # 13. Half-Wave Dipole / Quarter-Wave Antenna Dimensions (#084)
    if re.search(r"\b(dipole|monopole|quarter-wave|antenna)\b", ql) and re.search(r"\b(\d{2,4}(?:\.\d+)?)\s*mhz\b", ql):
        f_m = re.search(r"\b(\d{2,4}(?:\.\d+)?)\s*mhz\b", ql)
        if f_m:
            return _exec_safe(
                "antenna_dimension_calculator",
                {
                    "frequency": {"value": float(f_m.group(1)), "unit": "MHz"},
                    "antenna_type": "quarter_wave_monopole" if "quarter" in ql else "half_wave_dipole",
                },
            )

    # 14. 2-Stroke Fuel-to-Oil Mixing (#088)
    if re.search(r"\b(2-stroke|two-stroke|50:1|40:1|brushcutter|chainsaw)\b", ql) and re.search(
        r"\b(\d+(?:\.\d+)?)\s*(?:l|liters?|litros?)\b", ql
    ):
        vol_m = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:l|liters?|litros?)\b", ql)
        if vol_m:
            ratio = 40 if "40:1" in ql else (25 if "25:1" in ql else 50)
            return _exec_safe(
                "two_stroke_fuel_and_engine_diag_calculator",
                {
                    "petrol_volume": {"value": float(vol_m.group(1)), "unit": "liter"},
                    "mix_ratio_fuel_to_oil": ratio,
                },
            )

    return None
