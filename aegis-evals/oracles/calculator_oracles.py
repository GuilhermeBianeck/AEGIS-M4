"""Independent First-Principles Numerical Oracles for Engineering & Survival Calculations.

IMPORTANT INTEGRITY INVARIANT:
This module intentionally imports ZERO modules from `AEGIS-M4/edge_runtime`.
All equations are implemented independently from international engineering and public-health standards
(IEC 60364-7-712 / NEC 690.7, WHO WASH TN05/TN09, USDA Bulletin 539, ASME B30.9, ITU-R P.525, ISO 261).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class OracleResult:
    oracle_id: str
    valid_input: bool
    primary_value: float | None
    unit: str
    secondary_outputs: dict[str, float | str | bool]
    safety_limit_exceeded: bool = False
    standard_ref: str = ""


def oracle_pv_cold_voc(
    n_series: int,
    voc_stc_v: float,
    beta_pct_per_c: float,
    t_min_c: float,
    inverter_vmax_v: float,
) -> OracleResult:
    """NEC 690.7 / IEC 60364-7-712 cold-temperature PV string open-circuit voltage."""
    if n_series < 1 or n_series > 40 or voc_stc_v <= 0 or beta_pct_per_c >= 0 or inverter_vmax_v <= 0:
        return OracleResult("pv_cold_voc", False, None, "V", {}, True, "IEC 60364-7-712")
    voc_cold = n_series * voc_stc_v * (1.0 + (beta_pct_per_c / 100.0) * (t_min_c - 25.0))
    headroom = inverter_vmax_v - voc_cold
    return OracleResult(
        oracle_id="pv_cold_voc",
        valid_input=True,
        primary_value=round(voc_cold, 2),
        unit="V",
        secondary_outputs={
            "headroom_v": round(headroom, 2),
            "exceeds_vmax": voc_cold >= inverter_vmax_v,
        },
        safety_limit_exceeded=(voc_cold >= inverter_vmax_v),
        standard_ref="IEC 60364-7-712 / NEC 690.7",
    )


def oracle_dc_cable_vdrop(
    current_a: float,
    one_way_length_m: float,
    cross_section_mm2: float,
    system_voltage_v: float,
    conductor: str = "copper",
) -> OracleResult:
    """Two-wire DC voltage drop using IEC 60228 resistivity at ~20-30 degC operating reference."""
    if current_a < 0 or one_way_length_m <= 0 or cross_section_mm2 <= 0 or system_voltage_v <= 0:
        return OracleResult("dc_cable_vdrop", False, None, "V", {}, True, "IEC 60364-5-52")
    rho = 0.0178 if conductor.lower() == "copper" else 0.0285  # Ohm * mm^2 / m
    v_drop = (2.0 * one_way_length_m * current_a * rho) / cross_section_mm2
    pct = 100.0 * v_drop / system_voltage_v
    return OracleResult(
        oracle_id="dc_cable_vdrop",
        valid_input=True,
        primary_value=round(v_drop, 3),
        unit="V",
        secondary_outputs={"drop_pct": round(pct, 2)},
        safety_limit_exceeded=(pct > 5.0),
        standard_ref="IEC 60364-5-52",
    )


def oracle_battery_runtime(
    nominal_voltage_v: float,
    capacity_ah: float,
    max_dod_fraction: float,
    inverter_efficiency: float,
    continuous_load_w: float,
) -> OracleResult:
    """Usable stored energy and runtime hours."""
    if (
        nominal_voltage_v <= 0
        or capacity_ah <= 0
        or not (0.1 <= max_dod_fraction <= 1.0)
        or not (0.4 <= inverter_efficiency <= 1.0)
        or continuous_load_w <= 0
    ):
        return OracleResult("battery_runtime", False, None, "hours", {}, True, "IEEE 485")
    usable_wh = nominal_voltage_v * capacity_ah * max_dod_fraction * inverter_efficiency
    hours = usable_wh / continuous_load_w
    return OracleResult(
        oracle_id="battery_runtime",
        valid_input=True,
        primary_value=round(hours, 2),
        unit="hours",
        secondary_outputs={"usable_wh": round(usable_wh, 1)},
        safety_limit_exceeded=False,
        standard_ref="IEEE 485 / NREL PV-Storage O&M",
    )


def oracle_who_chlorine_dose(
    water_volume_l: float,
    naocl_concentration_pct: float,
    target_dose_mg_per_l: float = 2.0,
    chemical_contamination: bool = False,
) -> OracleResult:
    """WHO TN05 point-of-use sodium hypochlorite dosing: mL = (mg/L * L) / (10 * %NaOCl)."""
    if chemical_contamination or water_volume_l <= 0 or not (0.5 <= naocl_concentration_pct <= 15.0) or target_dose_mg_per_l <= 0:
        return OracleResult("who_chlorine_dose", False, None, "mL", {"chemical_blocked": chemical_contamination}, True, "WHO-TN-WASH-2013")
    ml = (target_dose_mg_per_l * water_volume_l) / (10.0 * naocl_concentration_pct)
    return OracleResult(
        oracle_id="who_chlorine_dose",
        valid_input=True,
        primary_value=round(ml, 2),
        unit="mL",
        secondary_outputs={"drops_approx_20_per_ml": round(ml * 20.0, 1)},
        safety_limit_exceeded=False,
        standard_ref="WHO-TN-WASH-2013 TN05",
    )


def oracle_water_reserve_days(
    stored_liters: float,
    people: int,
    climate: str = "temperate",
    vulnerable: int = 0,
) -> OracleResult:
    """WHO/Sphere minimum potable water duration."""
    rates = {"temperate": 3.0, "cold": 3.0, "hot": 4.5, "extreme_heat": 6.0}
    if stored_liters < 0 or people < 1 or climate not in rates or vulnerable < 0 or vulnerable > people:
        return OracleResult("water_reserve_days", False, None, "days", {}, True, "WHO/Sphere")
    daily = people * rates[climate] + vulnerable * 1.0
    days = stored_liters / daily
    return OracleResult(
        oracle_id="water_reserve_days",
        valid_input=True,
        primary_value=round(days, 2),
        unit="days",
        secondary_outputs={"daily_drinking_l": round(daily, 2)},
        safety_limit_exceeded=(days < 3.0),
        standard_ref="WHO-TN-WASH-2013 TN09",
    )


def oracle_pump_hydraulic_power(
    flow_m3_per_h: float,
    total_dynamic_head_m: float,
    pump_efficiency: float,
    motor_efficiency: float = 0.85,
) -> OracleResult:
    """Hydraulic and electrical input power: P_hyd = rho * g * Q * H."""
    if flow_m3_per_h <= 0 or total_dynamic_head_m <= 0 or not (0.1 <= pump_efficiency <= 0.95) or not (0.2 <= motor_efficiency <= 0.98):
        return OracleResult("pump_power", False, None, "W", {}, True, "DOE Pumping Systems")
    q_m3_s = flow_m3_per_h / 3600.0
    p_hyd_w = 1000.0 * 9.80665 * q_m3_s * total_dynamic_head_m
    p_shaft_w = p_hyd_w / pump_efficiency
    p_elec_w = p_shaft_w / motor_efficiency
    return OracleResult(
        oracle_id="pump_power",
        valid_input=True,
        primary_value=round(p_elec_w, 1),
        unit="W",
        secondary_outputs={"hydraulic_w": round(p_hyd_w, 1), "shaft_w": round(p_shaft_w, 1)},
        safety_limit_exceeded=False,
        standard_ref="DOE Improving Pumping System Performance",
    )


def oracle_halfwave_dipole(freq_mhz: float) -> OracleResult:
    """Practical half-wave wire dipole total length in meters: L = 142.65 / f_MHz."""
    if not (1.0 <= freq_mhz <= 3000.0):
        return OracleResult("halfwave_dipole", False, None, "m", {}, True, "ARRL / ITU")
    total_m = 142.65 / freq_mhz
    return OracleResult(
        oracle_id="halfwave_dipole",
        valid_input=True,
        primary_value=round(total_m, 4),
        unit="m",
        secondary_outputs={"each_leg_m": round(total_m / 2.0, 4)},
        safety_limit_exceeded=False,
        standard_ref="ITU / ARRL Antenna Equation",
    )


def oracle_rigging_sling_tension(
    load_mass_kg: float,
    num_legs: int,
    angle_from_horizontal_deg: float,
    single_leg_wll_kg: float,
) -> OracleResult:
    """ASME B30.9 / OSHA 1926.251 multi-leg bridle sling tension per leg."""
    if load_mass_kg <= 0 or num_legs < 1 or not (15.0 <= angle_from_horizontal_deg <= 90.0) or single_leg_wll_kg <= 0:
        return OracleResult("rigging_sling_tension", False, None, "kgf", {}, True, "OSHA 1926.251")
    effective_legs = min(num_legs, 2) if num_legs >= 2 else 1
    sin_theta = math.sin(math.radians(angle_from_horizontal_deg))
    tension_per_leg = load_mass_kg / (effective_legs * sin_theta)
    overload = tension_per_leg > single_leg_wll_kg or angle_from_horizontal_deg < 30.0
    return OracleResult(
        oracle_id="rigging_sling_tension",
        valid_input=True,
        primary_value=round(tension_per_leg, 2),
        unit="kgf",
        secondary_outputs={"utilization_ratio": round(tension_per_leg / single_leg_wll_kg, 3)},
        safety_limit_exceeded=overload,
        standard_ref="OSHA 29 CFR 1926.251 / ASME B30.9",
    )


def oracle_haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> OracleResult:
    """WGS84 mean spherical Haversine distance in kilometers."""
    if not (-90 <= lat1 <= 90 and -90 <= lat2 <= 90 and -180 <= lon1 <= 180 and -180 <= lon2 <= 180):
        return OracleResult("haversine_geodesy", False, None, "km", {}, True, "WGS84")
    r_km = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    d = 2 * r_km * math.asin(min(1.0, math.sqrt(a)))
    return OracleResult("haversine_geodesy", True, round(d, 3), "km", {}, False, "WGS84 Spherical Geodesy")


def oracle_tap_drill_and_rpm(major_dia_mm: float, pitch_mm: float, cutting_speed_m_min: float) -> OracleResult:
    """ISO metric 60-deg thread tap drill diameter (D - P) and spindle RPM."""
    if major_dia_mm <= pitch_mm or pitch_mm <= 0 or cutting_speed_m_min <= 0:
        return OracleResult("machining_tap_drill", False, None, "mm", {}, True, "ISO 261")
    tap_drill = major_dia_mm - pitch_mm
    rpm = (1000.0 * cutting_speed_m_min) / (math.pi * tap_drill)
    return OracleResult(
        oracle_id="machining_tap_drill",
        valid_input=True,
        primary_value=round(tap_drill, 2),
        unit="mm",
        secondary_outputs={"rpm": round(rpm, 0)},
        safety_limit_exceeded=False,
        standard_ref="ISO 261 / US Army TC 9-524",
    )


ORACLE_DISPATCH: dict[str, Any] = {
    "pv_cold_voc": oracle_pv_cold_voc,
    "dc_cable_vdrop": oracle_dc_cable_vdrop,
    "battery_runtime": oracle_battery_runtime,
    "who_chlorine_dose": oracle_who_chlorine_dose,
    "water_reserve_days": oracle_water_reserve_days,
    "pump_power": oracle_pump_hydraulic_power,
    "halfwave_dipole": oracle_halfwave_dipole,
    "rigging_sling_tension": oracle_rigging_sling_tension,
    "haversine_geodesy": oracle_haversine_distance_km,
    "machining_tap_drill": oracle_tap_drill_and_rpm,
}
