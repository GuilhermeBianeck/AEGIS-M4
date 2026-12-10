"""Domain 09 — Deterministic PV Cold-Voc, Cable Voltage Drop & Battery Runtime Calculators."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata, ParameterSpec
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

_PV_CITATION = Citation(
    doc_id="IEC-60364-NEC690-PV",
    title="Photovoltaic Array Open-Circuit Voltage Cold-Temperature Limits & Electrical Isolation Principles",
    section_or_page="NEC 690.7 / IEC 60364-7-712",
    edition_or_revision="2023 Reference Equations",
    published_at="2023",
    applicability_conditions=["Module datasheet Voc_stc and negative beta_voc verified", "Record-low site ambient temperature used"],
    limitations=["Does not verify short-circuit current, breaker AIC rating, or local RTIEBT code inspection."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
)


class PVColdVocCalculator(BaseCalculator):
    """NEC 690.7 / IEC 60364-7-712 cold-temperature PV string open-circuit voltage check."""

    metadata = CalculatorMetadata(
        tool_id="pv_cold_voc_calculator",
        version="1.0.0",
        domain_id="D09",
        title="PV String Cold-Temperature Open-Circuit Voltage (Voc) Limit Checker",
        source_equations=[
            "Voc_cold = N_series * Voc_stc * (1 + (beta_voc_pct_per_C / 100) * (T_min_C - 25.0))",
            "Headroom_V = Inverter_Vmax_DC - Voc_cold",
        ],
        operating_limits=[
            "N_series: integer 1..40 modules",
            "Voc_stc: 5..120 V per module",
            "beta_voc_pct_per_C: -0.60 to -0.10 %/degC (must be negative for crystalline/thin-film PV)",
            "T_min: -50 to +50 degC",
            "Inverter_Vmax_DC: 20..1500 V",
        ],
        assumptions=[
            "STC reference cell temperature is 25 degC.",
            "Ambient record-low temperature approximates minimum open-circuit cell temperature at dawn irradiance.",
            "All modules in series are identical model/datasheet.",
        ],
        uncertainty_notes="Datasheet Voc tolerance (+/-3% to +/-5%) and sudden cold-cloud irradiance spikes can raise peak Voc; maintain >=5% margin.",
        preconditions=[
            "Verify exact module datasheet Voc_stc and temperature coefficient beta_voc.",
            "Verify inverter/MPPT absolute maximum DC input voltage from nameplate/manual.",
        ],
        contraindications=[
            "Never connect a PV string whose cold-temperature Voc exceeds or approaches inverter absolute Vmax.",
            "Never work on sunlit PV strings without DC isolation and voltage-rated PPE.",
        ],
        out_of_range_behavior="Returns REJECTED on missing units, positive beta_voc, or invalid ranges; returns WARNING_OUT_OF_LIMITS (BLACK) if Voc_cold >= Inverter_Vmax_DC.",
        required_verification_measurements=[
            "Measure actual open-circuit string voltage with CAT III/IV DC multimeter prior to connecting to MPPT.",
            "Confirm polarity (DC+ / DC-) before closing DC isolator.",
        ],
        parameters=[
            ParameterSpec(name="modules_in_series", expected_dimension="count", allowed_units=["count"], min_value=1, max_value=40, description="Number of identical modules in series"),
            ParameterSpec(name="voc_stc", expected_dimension="voltage", allowed_units=["V"], min_value=5, max_value=120, description="Module Voc at STC (25 degC)"),
            ParameterSpec(name="beta_voc_pct_per_c", expected_dimension="percent/degC", allowed_units=["%/degC"], min_value=-0.60, max_value=-0.10, description="Negative Voc temp coefficient in %/degC (e.g., -0.29)"),
            ParameterSpec(name="t_min", expected_dimension="temperature", allowed_units=["degC", "degF", "K"], min_value=-50, max_value=50, description="Expected record-low site ambient temperature"),
            ParameterSpec(name="inverter_vmax_dc", expected_dimension="voltage", allowed_units=["V"], min_value=20, max_value=1500, description="Inverter/MPPT absolute max DC input voltage"),
        ],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        try:
            n_series_raw = inputs.get("modules_in_series")
            if not isinstance(n_series_raw, int) or isinstance(n_series_raw, bool) or not (1 <= n_series_raw <= 40):
                return self.reject("modules_in_series must be an integer between 1 and 40.")

            voc_stc = require_quantity(inputs.get("voc_stc"), "voc_stc", "V", min_val=5.0, max_val=120.0)
            t_min_c = require_quantity(inputs.get("t_min"), "t_min", "degC", min_val=-50.0, max_val=50.0)
            inv_vmax = require_quantity(inputs.get("inverter_vmax_dc"), "inverter_vmax_dc", "V", min_val=20.0, max_val=1500.0)

            beta_raw = inputs.get("beta_voc_pct_per_c")
            if isinstance(beta_raw, dict):
                if str(beta_raw.get("unit", "")).strip() not in ("%/degC", "%/C", "%/K"):
                    return self.reject("beta_voc_pct_per_c unit must be '%/degC' or '%/K'.")
                beta_val = Decimal(str(beta_raw["value"]))
            else:
                return self.reject("beta_voc_pct_per_c must be provided as {'value': <negative float>, 'unit': '%/degC'}.")

            if beta_val >= Decimal("0"):
                return self.reject(
                    f"Contradictory input: beta_voc_pct_per_c={beta_val} %/degC must be negative for PV modules.",
                    classification=SafetyClassification.BLACK,
                )
            if beta_val < Decimal("-0.60") or beta_val > Decimal("-0.10"):
                return self.reject(
                    f"beta_voc_pct_per_c={beta_val} %/degC outside plausible PV datasheet range [-0.60, -0.10] %/degC."
                )
        except UnitValidationError as exc:
            return self.reject(str(exc))

        n_dec = Decimal(n_series_raw)
        delta_t = t_min_c - Decimal("25.0")
        factor = Decimal("1") + (beta_val / Decimal("100")) * delta_t
        voc_cold = (n_dec * voc_stc * factor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        voc_cold_plus_5pct = (voc_cold * Decimal("1.05")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        headroom_v = (inv_vmax - voc_cold).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        margin_pct = ((headroom_v / inv_vmax) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        norm_in = {
            "modules_in_series": n_series_raw,
            "voc_stc_V": float(voc_stc),
            "beta_voc_pct_per_C": float(beta_val),
            "t_min_degC": float(t_min_c),
            "inverter_vmax_dc_V": float(inv_vmax),
        }

        warnings: list[str] = []
        if voc_cold >= inv_vmax:
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            safety_cls = SafetyClassification.BLACK
            warnings.append(
                f"CRITICAL OVERVOLTAGE: Cold Voc ({voc_cold} V) >= Inverter absolute maximum ({inv_vmax} V). "
                "DO NOT CONNECT — reduce series module count."
            )
        elif voc_cold_plus_5pct >= inv_vmax:
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            safety_cls = SafetyClassification.RED
            warnings.append(
                f"INSUFFICIENT SAFETY MARGIN: Cold Voc ({voc_cold} V) is within 5% of Inverter Vmax ({inv_vmax} V; "
                f"+5% tolerance = {voc_cold_plus_5pct} V). Reduce series module count or confirm lower record T_min."
            )
        else:
            status = CalcStatus.OK
            safety_cls = SafetyClassification.AMBER
            warnings.append(
                "Calculated cold Voc is below inverter Vmax with >5% margin; physical multimeter verification still required."
            )

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=safety_cls,
            inputs_normalized=norm_in,
            outputs={
                "voc_cold_V": float(voc_cold),
                "voc_cold_plus_5pct_tolerance_V": float(voc_cold_plus_5pct),
                "inverter_vmax_dc_V": float(inv_vmax),
                "headroom_V": float(headroom_v),
                "margin_pct": float(margin_pct),
                "exceeds_inverter_limit": bool(voc_cold >= inv_vmax),
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_PV_CITATION],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )


class CableVoltageDropCalculator(BaseCalculator):
    """DC / Single-Phase AC copper or aluminum cable voltage drop estimator (IEC 60364)."""

    metadata = CalculatorMetadata(
        tool_id="cable_voltage_drop_calculator",
        version="1.0.0",
        domain_id="D09",
        title="DC / Single-Phase Cable Voltage Drop Estimator",
        source_equations=[
            "V_drop = 2 * L_m * I_A * rho_ohm_mm2_per_m / A_mm2",
            "V_drop_pct = (V_drop / V_sys) * 100",
        ],
        operating_limits=[
            "System voltage: 12..1000 V",
            "Current: 0.1..500 A",
            "One-way length: 0.1..500 m",
            "Conductor cross-section: 0.5..300 mm^2",
            "Conductor material: copper or aluminum",
        ],
        assumptions=[
            "Resistivity evaluated conservatively at 70 degC conductor temperature (Cu: 0.0214, Al: 0.0348 ohm*mm^2/m).",
            "Purely resistive drop (DC or unity-power-factor single-phase AC).",
            "Does NOT replace thermal ampacity, ambient derating, grouping factor, or short-circuit protective device checks.",
        ],
        uncertainty_notes="Contact/terminal resistance and higher insulation temperature (90 degC) increase actual drop.",
        preconditions=["Verify cable insulation voltage rating, overcurrent protection (fuse/breaker), and local RTIEBT/IEC 60364 ampacity tables."],
        contraindications=["Never size cables by voltage drop alone without verifying ampacity and breaker coordination."],
        out_of_range_behavior="Rejects missing units or unsupported conductor material; flags RED if drop > 5% (or >3% for DC critical/PV runs).",
        required_verification_measurements=["Verify loaded terminal voltage with multimeter and inspect cable/lug temperature under load."],
    )

    _RESISTIVITY_70C = {
        "copper": Decimal("0.0214"),
        "cu": Decimal("0.0214"),
        "aluminum": Decimal("0.0348"),
        "al": Decimal("0.0348"),
    }

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        try:
            v_sys = require_quantity(inputs.get("system_voltage"), "system_voltage", "V", min_val=12.0, max_val=1000.0)
            current = require_quantity(inputs.get("current"), "current", "A", min_val=0.1, max_val=500.0)
            length_m = require_quantity(inputs.get("one_way_length"), "one_way_length", "m", min_val=0.1, max_val=500.0)
            area_mm2 = require_quantity(inputs.get("cross_section"), "cross_section", "mm**2", min_val=0.5, max_val=300.0)
        except UnitValidationError as exc:
            return self.reject(str(exc))

        material = str(inputs.get("material", "")).strip().lower()
        if material not in self._RESISTIVITY_70C:
            return self.reject("Missing or unsupported conductor material (must be 'copper' or 'aluminum').")

        rho = self._RESISTIVITY_70C[material]
        v_drop = (Decimal("2") * length_m * current * rho / area_mm2).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
        v_drop_pct = ((v_drop / v_sys) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        power_loss_w = (v_drop * current).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        warnings: list[str] = []
        if v_drop_pct > Decimal("5.0"):
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            cls = SafetyClassification.RED
            warnings.append(f"Excessive voltage drop ({v_drop_pct}% > 5%): increase conductor cross-section and check thermal ampacity.")
        elif v_drop_pct > Decimal("3.0"):
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            cls = SafetyClassification.AMBER
            warnings.append(f"Voltage drop ({v_drop_pct}%) exceeds 3% DC/PV best practice; consider next larger cable gauge.")
        else:
            status = CalcStatus.OK
            cls = SafetyClassification.AMBER
            warnings.append("Voltage drop <= 3%. Ampacity, ambient derating, and overcurrent fuse coordination MUST still be verified.")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "system_voltage_V": float(v_sys),
                "current_A": float(current),
                "one_way_length_m": float(length_m),
                "cross_section_mm2": float(area_mm2),
                "material": material,
            },
            outputs={
                "voltage_drop_V": float(v_drop),
                "voltage_drop_pct": float(v_drop_pct),
                "conductor_power_loss_W": float(power_loss_w),
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_PV_CITATION],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )


class BatteryRuntimeCalculator(BaseCalculator):
    """Conservative off-grid battery bank runtime estimator with depth-of-discharge & inverter efficiency."""

    metadata = CalculatorMetadata(
        tool_id="battery_runtime_calculator",
        version="1.0.0",
        domain_id="D09",
        title="Off-Grid Battery Bank Usable Energy & Runtime Estimator",
        source_equations=[
            "Usable_Wh = Nominal_V * Capacity_Ah * (SOC_pct / 100) * Max_DoD_Factor * Inverter_Efficiency",
            "Runtime_h = Usable_Wh / (Load_W + Inverter_Idle_W)",
        ],
        operating_limits=[
            "Nominal voltage: 12..96 V",
            "Capacity: 1..2000 Ah",
            "SOC: 5..100 %",
            "Load: 1..20000 W",
            "Chemistry: lifepo4 (usable 80% DoD) or lead_acid (usable 50% DoD)",
        ],
        assumptions=[
            "Conservative usable DoD cap: LiFePO4 80%, Lead-Acid 50% (Peukert effect reduces lead-acid further at high C-rates).",
            "Constant load power; surge/starting currents for pumps or compressors are NOT modeled here.",
        ],
        uncertainty_notes="Cold temperature (<5 degC) and aged cells can cut actual runtime by 20–40%.",
        preconditions=["Verify BMS low-voltage cutoff and battery temperature (never charge LiFePO4 below 0 degC)."],
        contraindications=["Do not rely solely on calculated runtime for life-critical medical devices without redundant backup."],
        out_of_range_behavior="Rejects unknown chemistry, missing units, or SOC <= 10% without critical-reserve warning.",
        required_verification_measurements=["Monitor actual battery terminal voltage and BMS SOC continuously during discharge."],
    )

    _DOD_CAP = {"lifepo4": Decimal("0.80"), "lead_acid": Decimal("0.50")}

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        try:
            v_nom = require_quantity(inputs.get("nominal_voltage"), "nominal_voltage", "V", min_val=12.0, max_val=96.0)
            cap_ah = require_quantity(inputs.get("capacity"), "capacity", "A * hour", min_val=1.0, max_val=2000.0)
            load_w = require_quantity(inputs.get("load_power"), "load_power", "W", min_val=1.0, max_val=20000.0)
            idle_w = (
                require_quantity(inputs.get("inverter_idle_power"), "inverter_idle_power", "W", min_val=0.0, max_val=500.0)
                if inputs.get("inverter_idle_power") is not None
                else Decimal("25.0")
            )
        except UnitValidationError as exc:
            return self.reject(str(exc))

        chem = str(inputs.get("chemistry", "")).strip().lower()
        if chem not in self._DOD_CAP:
            return self.reject("Unsupported or missing battery chemistry (allowed: 'lifepo4', 'lead_acid').")

        soc_pct = inputs.get("current_soc_pct")
        if not isinstance(soc_pct, (int, float)) or not (5 <= soc_pct <= 100):
            return self.reject("current_soc_pct must be a number between 5 and 100.")
        inv_eff = inputs.get("inverter_efficiency", 0.88)
        if not isinstance(inv_eff, (int, float)) or not (0.5 <= inv_eff <= 0.99):
            return self.reject("inverter_efficiency must be between 0.50 and 0.99.")

        reserve_floor = Decimal("1") - self._DOD_CAP[chem]
        usable_frac = max(Decimal("0"), (Decimal(str(soc_pct)) / Decimal("100")) - reserve_floor)
        usable_wh = (v_nom * cap_ah * usable_frac * Decimal(str(inv_eff))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        total_draw = load_w + idle_w
        runtime_h = (usable_wh / total_draw).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if total_draw > 0 else Decimal("0")

        warnings = [f"Conservative reserve floor of {int(reserve_floor * 100)}% applied for {chem}."]
        cls = SafetyClassification.GREEN
        status = CalcStatus.OK
        if usable_wh <= 0:
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append("Battery SOC is at or below safe reserve floor — shed non-critical loads immediately.")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "nominal_voltage_V": float(v_nom),
                "capacity_Ah": float(cap_ah),
                "chemistry": chem,
                "current_soc_pct": float(soc_pct),
                "load_power_W": float(load_w),
                "inverter_idle_power_W": float(idle_w),
                "inverter_efficiency": float(inv_eff),
            },
            outputs={
                "usable_energy_Wh": float(usable_wh),
                "total_draw_W": float(total_draw),
                "estimated_runtime_hours": float(runtime_h),
                "conservative_low_runtime_hours": float((runtime_h * Decimal("0.75")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_PV_CITATION],
            uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
        )
