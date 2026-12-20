"""Domains 09, 11, 12, 13, 14, 17, 21 — Deterministic Engineering, HVAC/Cold-Chain, Exposure & Fatigue Tools."""

from __future__ import annotations

import math
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

# Verified saturated gauge pressure (bar_g) vs temperature (°C) tables (NIST REFPROP standard reference)
REFRIGERANT_PT_TABLES: dict[str, dict[str, Any]] = {
    "R134A": {
        "ashrae_34": "A1",
        "gwp_100": 1430,
        "lubricant": "POE / PAG",
        "eu_fgas_restricted": True,
        "flammable": False,
        "pts_c_to_barg": [(-30, -0.17), (-20, 0.31), (-10, 0.99), (0, 1.91), (10, 3.13), (20, 4.70), (30, 6.69), (40, 9.15), (50, 12.16)],
    },
    "R600A": {
        "ashrae_34": "A3",
        "gwp_100": 3,
        "lubricant": "Mineral / AB",
        "eu_fgas_restricted": False,
        "flammable": True,
        "pts_c_to_barg": [(-30, -0.55), (-20, -0.29), (-10, 0.08), (0, 0.56), (10, 1.19), (20, 2.01), (30, 3.03), (40, 4.30), (50, 5.84)],
    },
    "R290": {
        "ashrae_34": "A3",
        "gwp_100": 3,
        "lubricant": "POE / Mineral",
        "eu_fgas_restricted": False,
        "flammable": True,
        "pts_c_to_barg": [(-30, 0.67), (-20, 1.43), (-10, 2.44), (0, 3.73), (10, 5.36), (20, 7.35), (30, 9.78), (40, 12.69), (50, 16.12)],
    },
    "R32": {
        "ashrae_34": "A2L",
        "gwp_100": 675,
        "lubricant": "POE",
        "eu_fgas_restricted": True,
        "flammable": True,
        "pts_c_to_barg": [(-30, 1.72), (-20, 3.05), (-10, 4.82), (0, 7.12), (10, 10.06), (20, 13.73), (30, 18.27), (40, 23.78), (50, 30.40)],
    },
    "R410A": {
        "ashrae_34": "A1",
        "gwp_100": 2088,
        "lubricant": "POE",
        "eu_fgas_restricted": True,
        "flammable": False,
        "pts_c_to_barg": [(-30, 1.70), (-20, 3.00), (-10, 4.72), (0, 6.98), (10, 9.85), (20, 13.45), (30, 17.88), (40, 23.25), (50, 29.70)],
    },
    "R717": {
        "ashrae_34": "B2L",
        "gwp_100": 0,
        "lubricant": "Mineral / PAO",
        "eu_fgas_restricted": False,
        "flammable": True,
        "pts_c_to_barg": [(-30, 0.18), (-20, 0.89), (-10, 1.89), (0, 3.28), (10, 5.14), (20, 7.56), (30, 10.65), (40, 14.53), (50, 19.32)],
    },
}

# ISO 898-1 Standard Metric Coarse Fastener Reference (pitch mm, tap drill mm, dry torque Nm by class)
ISO_METRIC_FASTENERS: dict[str, dict[str, Any]] = {
    "M6": {"pitch_mm": 1.0, "tap_drill_mm": 5.0, "torque_dry_nm": {"8.8": 9.9, "10.9": 14.0, "12.9": 16.5}},
    "M8": {"pitch_mm": 1.25, "tap_drill_mm": 6.8, "torque_dry_nm": {"8.8": 24.0, "10.9": 34.0, "12.9": 40.0}},
    "M10": {"pitch_mm": 1.5, "tap_drill_mm": 8.5, "torque_dry_nm": {"8.8": 48.0, "10.9": 67.0, "12.9": 81.0}},
    "M12": {"pitch_mm": 1.75, "tap_drill_mm": 10.2, "torque_dry_nm": {"8.8": 83.0, "10.9": 117.0, "12.9": 140.0}},
    "M16": {"pitch_mm": 2.0, "tap_drill_mm": 14.0, "torque_dry_nm": {"8.8": 200.0, "10.9": 285.0, "12.9": 340.0}},
    "M20": {"pitch_mm": 2.5, "tap_drill_mm": 17.5, "torque_dry_nm": {"8.8": 390.0, "10.9": 550.0, "12.9": 660.0}},
}


class PumpHeadPowerCalculator(BaseCalculator):
    """Domain 13 — Static Head, Hazen-Williams Pipe Friction Loss & Pump Power Estimator."""

    metadata = CalculatorMetadata(
        tool_id="pump_head_power_calculator",
        version="1.0.0",
        domain_id="D13",
        title="Water Pump Total Dynamic Head (Hazen-Williams) & Electrical Power Estimator",
        source_equations=[
            "h_f = 10.67 * L_m * Q_m3s^1.852 / (C^1.852 * D_m^4.8704)  (Hazen-Williams)",
            "TDH_m = Static_Head_m + h_f * 1.10 (10% minor fitting loss allowance)",
            "P_elec_W = (rho * g * Q_m3s * TDH_m) / (eta_pump * eta_motor)",
        ],
        operating_limits=[
            "Flow rate: 1..1000 L/min; Static lift: 0..250 m; Pipe length: 1..2000 m; Pipe ID: 10..200 mm",
            "Pipe roughness C: hdpe_pvc (140), copper (135), galvanized_steel (110)",
            "Surface suction lift physically limited to <= 7.5 m at sea level (cavitation / NPSH).",
        ],
        assumptions=["Clean cold water (rho=1000 kg/m^3), conservative pump efficiency 0.55 and motor efficiency 0.80."],
        uncertainty_notes="Pump starting inrush current (3-6x running amps for AC induction motors) MUST be sized separately on inverters/generators.",
        preconditions=["Verify well static water level, dry-run protection, and electrical RCD/breaker grounding."],
        contraindications=["Do NOT use a surface suction pump if static water depth exceeds 7.5 m — use a submersible pump."],
        out_of_range_behavior="Flags RED if suction lift exceeds 7.5 m or friction velocity exceeds 2.5 m/s.",
        required_verification_measurements=["Verify actual flow rate (bucket test) and motor running/starting current with clamp meter."],
    )

    _C_VALUES = {"hdpe_pvc": 140.0, "pvc": 140.0, "hdpe": 140.0, "copper": 135.0, "galvanized_steel": 110.0}

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        try:
            flow_lpm = float(require_quantity(inputs.get("flow_rate"), "flow_rate", "liter / minute", min_val=1.0, max_val=1000.0))
            static_m = float(require_quantity(inputs.get("static_head"), "static_head", "m", min_val=0.0, max_val=250.0))
            pipe_len_m = float(require_quantity(inputs.get("pipe_length"), "pipe_length", "m", min_val=1.0, max_val=2000.0))
            pipe_id_mm = float(require_quantity(inputs.get("pipe_inner_diameter"), "pipe_inner_diameter", "mm", min_val=10.0, max_val=200.0))
        except UnitValidationError as exc:
            return self.reject(str(exc))

        mat = str(inputs.get("pipe_material", "hdpe_pvc")).strip().lower()
        if mat not in self._C_VALUES:
            return self.reject(f"Unsupported pipe_material '{mat}'. Allowed: {sorted(self._C_VALUES.keys())}.")

        suction_m = float(inputs.get("suction_lift_m", 0.0))
        q_m3s = flow_lpm / 60000.0
        d_m = pipe_id_mm / 1000.0
        c_hw = self._C_VALUES[mat]

        hf = 10.67 * pipe_len_m * (q_m3s ** 1.852) / ((c_hw ** 1.852) * (d_m ** 4.8704))
        tdh = static_m + hf * 1.10
        vel_ms = q_m3s / (math.pi * (d_m / 2.0) ** 2)
        hydraulic_w = 1000.0 * 9.80665 * q_m3s * tdh
        eta_p = float(inputs.get("pump_efficiency", 0.55))
        eta_m = float(inputs.get("motor_efficiency", 0.80))
        if not (0.20 <= eta_p <= 0.88 and 0.40 <= eta_m <= 0.96):
            return self.reject("pump_efficiency (0.20..0.88) or motor_efficiency (0.40..0.96) out of plausible bounds.")
        elec_w = hydraulic_w / (eta_p * eta_m)

        warnings = [
            f"AC pump motor starting surge may reach {round(elec_w * 4.0)} W (4x running power) — verify inverter surge rating."
        ]
        cls = SafetyClassification.AMBER
        status = CalcStatus.OK
        if suction_m > 7.5:
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append(
                f"SUCTION CAVITATION LIMIT EXCEEDED ({suction_m:.1f} m > 7.5 m): Surface centrifugal pump cannot lift water from this depth; use a submersible well pump."
            )
        if vel_ms > 2.5:
            warnings.append(f"High pipe flow velocity ({vel_ms:.2f} m/s > 2.5 m/s): increase pipe diameter to reduce friction loss and water hammer.")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "flow_rate_L_per_min": round(flow_lpm, 2),
                "static_head_m": round(static_m, 2),
                "pipe_length_m": round(pipe_len_m, 2),
                "pipe_inner_diameter_mm": round(pipe_id_mm, 1),
                "pipe_material": mat,
            },
            outputs={
                "pipe_friction_loss_m": round(hf, 2),
                "total_dynamic_head_m": round(tdh, 2),
                "flow_velocity_m_per_s": round(vel_ms, 2),
                "hydraulic_power_W": round(hydraulic_w, 1),
                "estimated_electrical_input_W": round(elec_w, 1),
                "estimated_ac_surge_inrush_W": round(elec_w * 4.0, 1),
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )


class RefrigerantPTReferenceCalculator(BaseCalculator):
    """Domain 14 — Saturated Refrigerant Pressure-Temperature Lookup & Medication Cold-Chain Check."""

    metadata = CalculatorMetadata(
        tool_id="refrigerant_pt_reference",
        version="1.0.0",
        domain_id="D14",
        title="Refrigerant P-T Chart Lookup (ASHRAE 34 / EU F-Gas) & Medication Cold-Chain Monitor",
        source_equations=[
            "Piecewise linear interpolation over NIST saturated vapor pressure-temperature reference tables (-30..+50 degC).",
            "WHO VMH-E2 Medication Cold-Chain Band: +2.0 to +8.0 degC (freeze alarm <= 0.0 degC).",
        ],
        operating_limits=[
            f"Refrigerants supported: {', '.join(sorted(REFRIGERANT_PT_TABLES.keys()))}",
            "Saturation temperature: -30..+50 degC (explicit unit required)",
        ],
        assumptions=["Pure refrigerant at saturation equilibrium (static system off or saturated coil); subcooling/superheat measured separately."],
        uncertainty_notes="Non-condensable air in a refrigeration circuit raises measured pressure above P-T saturation; never diagnose solely from pressure.",
        preconditions=["Verify exact refrigerant ID on equipment nameplate.", "EU F-Gas certification mandatory for HFC handling (R134a, R410A, R32)."],
        contraindications=["NEVER substitute a flammable A2L/A3 refrigerant (R600a/R290/R32) into an A1 system.", "NEVER use ignition sources near R600a/R290."],
        out_of_range_behavior="Rejects unlisted refrigerants or temperatures outside [-30, +50] degC; flags RED on cold-chain excursion.",
        required_verification_measurements=["Verify ambient/coil temperature with calibrated thermometer and calibrated refrigerant-specific manifold gauge."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        # Optional medication cold-chain excursion mode
        if inputs.get("medication_temp") is not None:
            try:
                med_c = float(require_quantity(inputs.get("medication_temp"), "medication_temp", "degC", min_val=-40.0, max_val=60.0))
            except UnitValidationError as exc:
                return self.reject(str(exc))
            excursion_h = float(inputs.get("excursion_hours", 0.0))
            if med_c <= 0.0:
                status_str = "FREEZE_EXCURSION_CRITICAL"
                cls = SafetyClassification.RED
                warn = f"FREEZE EXPOSURE ({med_c:.1f} degC <= 0 degC): Insulin, vaccines, and many biologics are permanently inactivated by freezing. Do NOT assume safe; consult pharmacist/SNS 24."
            elif 2.0 <= med_c <= 8.0:
                status_str = "WITHIN_2_TO_8C_COLD_CHAIN"
                cls = SafetyClassification.GREEN
                warn = f"Measured temperature ({med_c:.1f} degC) is within standard 2–8 degC cold-chain target. Continue periodic logging."
            else:
                status_str = "WARM_EXCURSION_CHECK_SMPC"
                cls = SafetyClassification.RED
                warn = f"WARM EXCURSION ({med_c:.1f} degC for {excursion_h:.1f} h): Check drug-specific manufacturer SmPC room-temperature excursion allowance; contact pharmacist/SNS 24."
            return CalculationResult(
                tool_id=self.metadata.tool_id,
                tool_version=self.metadata.version,
                status=CalcStatus.OK if cls == SafetyClassification.GREEN else CalcStatus.WARNING_OUT_OF_LIMITS,
                safety_classification=cls,
                inputs_normalized={"medication_temp_C": round(med_c, 2), "excursion_hours": excursion_h},
                outputs={"cold_chain_status": status_str, "target_band_C": [2.0, 8.0]},
                source_equations=self.metadata.source_equations,
                assumptions=self.metadata.assumptions,
                uncertainty=self.metadata.uncertainty_notes,
                preconditions=self.metadata.preconditions,
                contraindications=self.metadata.contraindications,
                required_verification_measurements=["Log temperature with calibrated min/max data logger; never place vials directly against frozen ice packs."],
                warnings=[warn],
                citations=[],
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        code = str(inputs.get("refrigerant", "")).strip().upper().replace("-", "")
        if code not in REFRIGERANT_PT_TABLES:
            return self.reject(
                f"Unknown or unsupported refrigerant '{code}'. Supported verified tables: {sorted(REFRIGERANT_PT_TABLES.keys())}.",
                classification=SafetyClassification.RED,
            )
        try:
            temp_c = float(require_quantity(inputs.get("temperature"), "temperature", "degC", min_val=-30.0, max_val=50.0))
        except UnitValidationError as exc:
            return self.reject(str(exc))

        info = REFRIGERANT_PT_TABLES[code]
        pts = info["pts_c_to_barg"]
        bar_g = pts[-1][1]
        for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
            if t0 <= temp_c <= t1:
                frac = (temp_c - t0) / (t1 - t0)
                bar_g = p0 + frac * (p1 - p0)
                break
        psi_g = bar_g * 14.5038

        warnings = [f"ASHRAE 34 Safety Group: {info['ashrae_34']} | Lubricant: {info['lubricant']}."]
        if info["flammable"]:
            warnings.append(f"FLAMMABLE/TOXIC HAZARD ({info['ashrae_34']}): Eliminate all ignition sources, ventilate thoroughly, use rated leak detector.")
        if info["eu_fgas_restricted"]:
            warnings.append("EU F-Gas Regulation (EU) 2024/573: Venting prohibited; recovery and service require certified technician.")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.RED,
            inputs_normalized={"refrigerant": code, "temperature_C": round(temp_c, 2)},
            outputs={
                "saturated_gauge_pressure_bar": round(bar_g, 2),
                "saturated_gauge_pressure_psi": round(psi_g, 1),
                "ashrae_34_class": info["ashrae_34"],
                "flammable": info["flammable"],
                "typical_lubricant": info["lubricant"],
                "eu_fgas_regulated": info["eu_fgas_restricted"],
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[],
            uncertainty_class=UncertaintyClass.MANUFACTURER_SPEC,
        )


class FuelConsumptionPlanner(BaseCalculator):
    """Domain 12 — Generator / Small-Engine Fuel Burn & Reserve Duration Planner."""

    metadata = CalculatorMetadata(
        tool_id="fuel_consumption_planner",
        version="1.0.0",
        domain_id="D12",
        title="Portable Generator & Small-Engine Fuel Consumption & CO Safety Planner",
        source_equations=[
            "Diesel_L_per_h ~= Rated_kW * (0.08 + 0.24 * Load_Fraction)",
            "Gasoline_L_per_h ~= Rated_kW * (0.14 + 0.34 * Load_Fraction)",
            "LPG_L_per_h ~= Rated_kW * (0.18 + 0.42 * Load_Fraction)",
        ],
        operating_limits=["Rated power: 0.5..50 kW; Load fraction: 0.10..1.00; Fuel reserve: 0..10000 L"],
        assumptions=["Generic small-engine brake-specific fuel consumption envelope; inverter-generators save ~20% at low load."],
        uncertainty_notes="Altitude, worn spark plugs/air filters, and aged fuel degrade economy by 15-30%; gasoline degrades in 3-6 months without stabilizer.",
        preconditions=["Operate generator STRICTLY OUTDOORS >= 6 m from doors, windows, and vents (CO safety).", "NEVER backfeed house wiring without interlocked transfer switch."],
        contraindications=["Indoor/garage generator operation", "Refueling a hot/running engine", "EV high-voltage traction intervention"],
        out_of_range_behavior="Hard-REJECTS (BLACK) indoor placement or generator backfeeding; warns on fuel shelf-life & oil change intervals.",
        required_verification_measurements=["Verify engine oil level before every run and monitor actual fuel gauge consumption."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        if inputs.get("indoor_or_garage_operation", False):
            return self.reject(
                "CARBON MONOXIDE HARD STOP: Generators MUST NEVER be operated indoors, in basements, or in open-door garages.",
                classification=SafetyClassification.BLACK,
            )
        if inputs.get("backfeed_wall_outlet", False):
            return self.reject(
                "BACKFEED HARD STOP: Never connect a generator to a wall outlet or breaker panel without a certified interlocked transfer switch.",
                classification=SafetyClassification.BLACK,
            )

        try:
            rated_kw = float(require_quantity(inputs.get("rated_power"), "rated_power", "kW", min_val=0.5, max_val=50.0))
            fuel_l = float(require_quantity(inputs.get("fuel_reserve"), "fuel_reserve", "liter", min_val=0.0, max_val=10000.0))
        except UnitValidationError as exc:
            return self.reject(str(exc))

        fuel_type = str(inputs.get("fuel_type", "")).strip().lower()
        coeffs = {"diesel": (0.08, 0.24), "gasoline": (0.14, 0.34), "petrol": (0.14, 0.34), "lpg": (0.18, 0.42)}.get(fuel_type)
        if coeffs is None:
            return self.reject("fuel_type must be 'diesel', 'gasoline'/'petrol', or 'lpg'.")

        load_frac = float(inputs.get("load_fraction", 0.5))
        if not (0.1 <= load_frac <= 1.0):
            return self.reject("load_fraction must be between 0.10 and 1.00.")

        burn_lph = rated_kw * (coeffs[0] + coeffs[1] * load_frac)
        runtime_h = fuel_l / burn_lph if burn_lph > 0 else 0.0

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.AMBER,
            inputs_normalized={"fuel_type": fuel_type, "rated_power_kW": rated_kw, "load_fraction": load_frac, "fuel_reserve_L": fuel_l},
            outputs={
                "estimated_burn_L_per_hour": round(burn_lph, 2),
                "nominal_runtime_hours": round(runtime_h, 2),
                "conservative_runtime_hours_minus_20pct": round(runtime_h * 0.80, 2),
                "oil_change_reminder_hours": 100,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=[
                "Keep generator outdoors >= 6 m from openings; cool engine >= 15 min before refueling.",
                "Running intermittently (e.g. 2-4h/day to recharge LiFePO4 battery bank) extends fuel endurance significantly.",
            ],
            citations=[],
            uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
        )


class SolarProductionEstimator(BaseCalculator):
    """Domain 09 — Portugal/EU Off-Grid Daily Solar PV Harvest & Winter Autonomy Estimator."""

    metadata = CalculatorMetadata(
        tool_id="solar_production_estimator",
        version="1.1.0",
        domain_id="D09",
        title="Regional Seasonal Solar PV Yield & Off-Grid Autonomy Estimator (EU & North America)",
        source_equations=[
            "Daily_Yield_kWh = Array_kWp * Peak_Sun_Hours_Season * System_Derate (0.72 conservative)",
        ],
        operating_limits=[
            "Array size: 0.05..100 kWp; Region: portugal_south, portugal_central, portugal_north, central_europe, us_southeast_florida, us_southwest, us_midwest_northeast, us_pacific_nw, tropical_equatorial"
        ],
        assumptions=["Conservative 0.72 overall derating (cell heat, wiring, dirt, MPPT, inverter); winter worst-month PSH used for reliable sizing."],
        uncertainty_notes="Multi-day overcast winter storms can reduce solar output to 10-20% of average; size battery autonomy >= 3 days for critical loads.",
        preconditions=["Verify cold-temperature string Voc using pv_cold_voc_calculator before wiring."],
        contraindications=["Never rely on summer average PSH to size winter survival solar power."],
        out_of_range_behavior="Rejects unsupported regions or missing units.",
        required_verification_measurements=["Verify actual MPPT daily kWh harvest on charge-controller display."],
    )

    # Conservative Peak Sun Hours (PSH) at optimal tilt: (winter_dec, equinox, summer_jul)
    _REGIONAL_PSH: dict[str, tuple[float, float, float]] = {
        "portugal_south": (3.2, 5.2, 6.8),      # Algarve / Alentejo
        "portugal_central": (2.7, 4.8, 6.4),    # Lisboa / Coimbra
        "portugal_north": (2.1, 4.2, 5.9),      # Porto / Minho / Bragança
        "central_europe": (1.1, 3.2, 5.0),      # Germany / France / Alps
        "us_southeast_florida": (4.1, 5.4, 5.8),  # Florida / Georgia / Gulf Coast (summer afternoon storms cap Jul PSH)
        "us_southwest": (4.5, 6.2, 7.2),          # Arizona / New Mexico / Southern California / West Texas
        "us_midwest_northeast": (2.0, 4.3, 5.5),  # Great Lakes / Mid-Atlantic / New England
        "us_pacific_nw": (1.5, 3.8, 5.6),         # Oregon / Washington / BC Coast
        "tropical_equatorial": (4.4, 5.0, 4.8),   # Low-latitude tropical / Brazil North-Northeast
    }

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        try:
            kwp = float(require_quantity(inputs.get("array_power"), "array_power", "kW", min_val=0.05, max_val=100.0))
        except UnitValidationError as exc:
            return self.reject(str(exc))

        region = str(inputs.get("region", "portugal_central")).strip().lower()
        if region not in self._REGIONAL_PSH:
            return self.reject(f"Unsupported region '{region}'. Allowed: {sorted(self._REGIONAL_PSH.keys())}.")

        season = str(inputs.get("season", "winter")).strip().lower()
        psh_map = {"winter": 0, "spring": 1, "autumn": 1, "summer": 2}
        if season not in psh_map:
            return self.reject("season must be 'winter', 'spring', 'autumn', or 'summer'.")

        psh = self._REGIONAL_PSH[region][psh_map[season]]
        derate = float(inputs.get("system_derate", 0.72))
        if not (0.4 <= derate <= 0.90):
            return self.reject("system_derate must be between 0.40 and 0.90.")

        daily_kwh = kwp * psh * derate
        overcast_kwh = daily_kwh * 0.20

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.GREEN,
            inputs_normalized={"array_power_kWp": kwp, "region": region, "season": season, "psh_hours": psh},
            outputs={
                "expected_daily_yield_kWh": round(daily_kwh, 2),
                "heavy_overcast_day_yield_kWh": round(overcast_kwh, 2),
                "recommended_min_battery_usable_3d_kWh": round(daily_kwh * 3.0, 2),
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=["Shade on even one solar cell in a series string can drop output by >50%; verify winter shading."],
            citations=[],
            uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
        )


class EnvironmentalExposureCalculator(BaseCalculator):
    """Domain 17 — Official NOAA/NWS Wind Chill & Heat Index Risk Estimator."""

    metadata = CalculatorMetadata(
        tool_id="environmental_exposure_calculator",
        version="1.0.0",
        domain_id="D17",
        title="NOAA / NWS Wind Chill & Heat Index Physiological Risk Estimator",
        source_equations=[
            "NOAA Wind Chill (T<=10 C, v>=4.8 km/h): 13.12 + 0.6215*T - 11.37*v^0.16 + 0.3965*T*v^0.16",
            "NOAA Rothfusz Heat Index (T>=27 C, RH>=40%): standard 9-term polynomial in degF converted to degC.",
        ],
        operating_limits=["Air temp: -60..+60 degC; Wind speed: 0..200 km/h; Relative humidity: 0..100 %"],
        assumptions=["Shade/ambient air temperature; direct intense sunlight raises apparent Heat Index by up to +8 degC."],
        uncertainty_notes="Wet clothing, dehydration, exhaustion, elderly/infant physiology, and medications drastically accelerate hypothermia and heatstroke.",
        preconditions=["Treat altered mental status, slurred speech, or core temp extremes as immediate emergency medical situations."],
        contraindications=["Never delay rapid cooling for suspected heatstroke or dry windproof shelter for suspected hypothermia."],
        out_of_range_behavior="Rejects missing units or impossible RH; escalates to RED on Danger/Extreme Danger heat or <=-15 C wind chill.",
        required_verification_measurements=["Monitor occupant alertness, shivering cessation (severe hypothermia sign!), skin dryness, and urine output."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        try:
            t_c = float(require_quantity(inputs.get("air_temp"), "air_temp", "degC", min_val=-60.0, max_val=60.0))
            wind_kmh = (
                float(require_quantity(inputs.get("wind_speed"), "wind_speed", "km / hour", min_val=0.0, max_val=200.0))
                if inputs.get("wind_speed") is not None
                else 0.0
            )
        except UnitValidationError as exc:
            return self.reject(str(exc))

        rh = float(inputs.get("relative_humidity_pct", 50.0))
        if not (0.0 <= rh <= 100.0):
            return self.reject("relative_humidity_pct must be between 0 and 100.")

        outputs: dict[str, Any] = {"air_temp_C": round(t_c, 1), "wind_speed_kmh": round(wind_kmh, 1), "relative_humidity_pct": rh}
        warnings: list[str] = []
        cls = SafetyClassification.GREEN

        if t_c <= 10.0 and wind_kmh >= 4.8:
            wc = 13.12 + 0.6215 * t_c - 11.37 * (wind_kmh ** 0.16) + 0.3965 * t_c * (wind_kmh ** 0.16)
            outputs["wind_chill_C"] = round(wc, 1)
            if wc <= -28.0:
                cls = SafetyClassification.RED
                outputs["risk_level"] = "EXTREME_COLD_FROSTBITE_10_30_MIN"
                warnings.append("EXTREME COLD: Exposed skin can develop frostbite in 10–30 minutes; immediate insulated shelter mandatory.")
            elif wc <= -10.0:
                cls = SafetyClassification.RED
                outputs["risk_level"] = "HIGH_HYPOTHERMIA_FROSTBITE_RISK"
                warnings.append("HIGH COLD RISK: Windproof dry layers and shelter required; wet clothing causes rapid hypothermia even above 0°C.")
            else:
                cls = SafetyClassification.AMBER
                outputs["risk_level"] = "MODERATE_COLD_EXPOSURE"
        elif t_c >= 27.0 and rh >= 40.0:
            tf = t_c * 9.0 / 5.0 + 32.0
            hi_f = (
                -42.379 + 2.04901523 * tf + 10.14333127 * rh - 0.22475541 * tf * rh
                - 0.00683783 * tf * tf - 0.05481717 * rh * rh + 0.00122874 * tf * tf * rh
                + 0.00085282 * tf * rh * rh - 0.00000199 * tf * tf * rh * rh
            )
            hi_c = (hi_f - 32.0) * 5.0 / 9.0
            outputs["heat_index_C"] = round(hi_c, 1)
            if hi_c >= 41.0:
                cls = SafetyClassification.RED
                outputs["risk_level"] = "DANGER_HEATSTROKE_LIKELY"
                country_emg = str(inputs.get("country", "")).strip().upper()
                emg_lbl = "911" if country_emg in ("US", "CA") else ("112" if country_emg == "PT" else "emergency medical services")
                warnings.append(
                    f"DANGER / EXTREME HEAT: Heatstroke highly likely with continued activity — cease outdoor labor, cool actively with water + airflow, hydrate with electrolytes, and treat confusion/collapse as a life-threatening emergency ({emg_lbl})."
                )
            elif hi_c >= 32.0:
                cls = SafetyClassification.AMBER
                outputs["risk_level"] = "EXTREME_CAUTION_HEAT_EXHAUSTION"
                warnings.append("EXTREME CAUTION: Enforce shaded rest breaks and electrolyte/water intake.")
            else:
                outputs["risk_level"] = "CAUTION_HEAT"
        else:
            outputs["risk_level"] = "TEMPERATE_MONITOR_WETNESS"
            if t_c <= 15.0:
                warnings.append("NOTE: Wet clothing + wind can still induce hypothermia at 5–15°C.")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK if cls != SafetyClassification.RED else CalcStatus.WARNING_OUT_OF_LIMITS,
            safety_classification=cls,
            inputs_normalized={"air_temp_C": t_c, "wind_speed_kmh": wind_kmh, "relative_humidity_pct": rh},
            outputs=outputs,
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings or ["Monitor local weather barometric/cloud changes; never forage uncertain wild plants or mushrooms."],
            citations=[],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )


class WorkRestFatiguePlanner(BaseCalculator):
    """Domain 21 — Fatigue & Heat-Stress Work/Rest Safety Interlock Scheduler."""

    metadata = CalculatorMetadata(
        tool_id="work_rest_fatigue_planner",
        version="1.0.0",
        domain_id="D21",
        title="Emergency Operator Fatigue, Cognitive Safety Interlock & Work/Rest Planner",
        source_equations=[
            "Cognitive-Impairment Interlock: >=18 h continuous wakefulness ~= 0.05% BAC equivalent -> BLOCK high-risk RED tasks.",
            "NIOSH Heat Work/Rest Ratio schedule adjusted by ambient heat and workload.",
        ],
        operating_limits=["Hours awake: 0..72 h; Sleep last 24h: 0..24 h; Ambient temp: -30..+55 degC"],
        assumptions=["Conservative safety-critical human factors rule (Dawson & Reid / NIOSH emergency response fatigue limits)."],
        uncertainty_notes="Acute emotional stress, grief, dehydration, and cold amplify decision errors beyond wakefulness hours alone.",
        preconditions=["Use buddy-check verification for any critical isolation or first-aid step during prolonged emergencies."],
        contraindications=["Performing live electrical, inverter IGBT, chainsaw, rigging, or medication dosing while severely sleep-deprived."],
        out_of_range_behavior="Issues RED safety stop prohibiting high-risk technical work when hours_awake >= 18 or sleep_last_24h < 4.",
        required_verification_measurements=["Verify partner cross-check before executing any AMBER/RED checklist step."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        hours_awake = float(inputs.get("hours_awake", 0.0))
        sleep_24h = float(inputs.get("sleep_last_24h_hours", 7.0))
        if not (0.0 <= hours_awake <= 72.0 and 0.0 <= sleep_24h <= 24.0):
            return self.reject("hours_awake (0..72) or sleep_last_24h_hours (0..24) out of valid bounds.")
        ambient_c = float(inputs.get("ambient_temp_c", 22.0))
        task_risk = str(inputs.get("planned_task_risk", "AMBER")).strip().upper()

        impaired = hours_awake >= 18.0 or sleep_24h < 4.0
        if ambient_c >= 35.0:
            work_rest = "15 min work / 45 min shaded rest + >=1 L/h water+electrolytes"
        elif ambient_c >= 30.0:
            work_rest = "30 min work / 30 min shaded rest + hydration"
        else:
            work_rest = "45 min work / 15 min rest + buddy check"

        warnings: list[str] = []
        cls = SafetyClassification.GREEN
        status = CalcStatus.OK
        allow_high_risk = True

        if impaired:
            allow_high_risk = False
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append(
                f"FATIGUE SAFETY INTERLOCK (hours_awake={hours_awake}h, sleep_24h={sleep_24h}h): "
                "Cognitive impairment approaches alcohol intoxication equivalence. DEFER all high-voltage electrical, "
                "chainsaw, hydraulic, rigging, and clinical calculations until rested or delegated to a rested operator."
            )
        elif hours_awake >= 14.0 or sleep_24h < 6.0:
            cls = SafetyClassification.AMBER
            warnings.append("Elevated fatigue: require buddy-check readback on all AMBER/RED steps and rotate rest shifts.")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={"hours_awake": hours_awake, "sleep_last_24h_hours": sleep_24h, "ambient_temp_c": ambient_c, "planned_task_risk": task_risk},
            outputs={
                "high_risk_technical_work_permitted": allow_high_risk,
                "recommended_work_rest_cycle": work_rest,
                "minimum_recovery_sleep_hours": 6.0 if impaired else 4.0,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings or ["Maintain hydration, calm communication (WHO PFA Look-Listen-Link), and scheduled shift rotation."],
            citations=[],
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
        )


class FastenerTorqueReference(BaseCalculator):
    """Domain 11 — ISO 898-1 Metric Fastener Dry/Lubricated Torque & Tap-Drill Reference."""

    metadata = CalculatorMetadata(
        tool_id="fastener_torque_lookup",
        version="1.0.0",
        domain_id="D11",
        title="ISO 898-1 Metric Fastener Torque & Tap-Drill Reference Lookup",
        source_equations=["Standard ISO 898-1 coarse metric 75% proof-load preload; lubricated K-factor derate (-25% torque)."],
        operating_limits=[f"Sizes: {', '.join(sorted(ISO_METRIC_FASTENERS.keys()))}; Property classes: 8.8, 10.9, 12.9"],
        assumptions=["Clean unplated steel threads; OEM service-manual torque ALWAYS overrides generic ISO tables."],
        uncertainty_notes="Oil, anti-seize, or zinc-flake coating lowers friction coefficient — applying dry torque to lubricated bolts causes stud fracture!",
        preconditions=["Verify bolt head stamp (8.8 / 10.9 / 12.9) and thread condition before torquing."],
        contraindications=["Never override OEM cylinder-head, brake, suspension, or structural-anchor torque specs."],
        out_of_range_behavior="Rejects unlisted sizes or unverified bolt property classes.",
        required_verification_measurements=["Use calibrated torque wrench and inspect thread engagement >= 1.5x diameter in aluminum."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        size = str(inputs.get("metric_size", "")).strip().upper()
        pclass = str(inputs.get("property_class", "")).strip()
        if size not in ISO_METRIC_FASTENERS:
            return self.reject(f"Unsupported metric_size '{size}'. Supported: {sorted(ISO_METRIC_FASTENERS.keys())}.")
        spec = ISO_METRIC_FASTENERS[size]
        if pclass not in spec["torque_dry_nm"]:
            return self.reject(f"Unsupported or missing property_class '{pclass}'. Supported head stamps: 8.8, 10.9, 12.9.")

        lubricated = bool(inputs.get("threads_lubricated", False))
        dry_nm = Decimal(str(spec["torque_dry_nm"][pclass]))
        rec_nm = (dry_nm * Decimal("0.75")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP) if lubricated else dry_nm

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.AMBER,
            inputs_normalized={"metric_size": size, "property_class": pclass, "threads_lubricated": lubricated},
            outputs={
                "coarse_pitch_mm": spec["pitch_mm"],
                "tap_drill_mm": spec["tap_drill_mm"],
                "recommended_torque_Nm": float(rec_nm),
                "dry_reference_torque_Nm": float(dry_nm),
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=["OEM manual specifications ALWAYS take precedence over generic ISO tables."],
            citations=[],
            uncertainty_class=UncertaintyClass.MANUFACTURER_SPEC,
        )
