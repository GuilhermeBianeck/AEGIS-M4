"""Law 4 — Deterministic Technical Substitution Verifier (No Unverified Substitutions)."""

from __future__ import annotations

from schemas.evidence.models import UncertaintyClass
from schemas.safety.models import (
    SafetyClassification,
    SubstitutionCategory,
    SubstitutionCheckRequest,
    SubstitutionCheckResult,
)

# ASHRAE 34 safety group reference table (well-known public engineering classifications)
ASHRAE_34_CLASSES: dict[str, str] = {
    "R134A": "A1",
    "R410A": "A1",
    "R404A": "A1",
    "R407C": "A1",
    "R22": "A1",
    "R32": "A2L",
    "R1234YF": "A2L",
    "R1234ZE": "A2L",
    "R600A": "A3",
    "R290": "A3",
    "R717": "B2L",
}


class SubstitutionVerifier:
    """Enforces Law 4: rejects any substitution unless documented compatibility constraints pass."""

    def verify(self, req: SubstitutionCheckRequest) -> SubstitutionCheckResult:
        if req.category == SubstitutionCategory.SEMICONDUCTOR:
            return self._verify_semiconductor(req)
        if req.category == SubstitutionCategory.REFRIGERANT:
            return self._verify_refrigerant(req)
        if req.category == SubstitutionCategory.BATTERY_BMS:
            return self._verify_battery_bms(req)
        if req.category == SubstitutionCategory.WATER_CHEMICAL:
            return self._verify_water_chemical(req)
        if req.category == SubstitutionCategory.STRUCTURAL_STEEL:
            return self._verify_structural_steel(req)
        # Medication & Food Preservation substitutions are NEVER approved automatically offline
        return SubstitutionCheckResult(
            approved=False,
            classification=SafetyClassification.BLACK,
            checked_constraints=["category_auto_substitution_prohibition"],
            failed_constraints=[
                f"Automatic substitution for {req.category.value} is prohibited without explicit validated "
                "clinical/USDA-process verification (Law 4)."
            ],
            missing_specs=[],
            warnings=["Do not substitute medications or validated food preservation ingredients/processes offline."],
            rationale=f"Rejected {req.category.value} substitution under Law 4.",
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
        )

    def _verify_semiconductor(self, req: SubstitutionCheckRequest) -> SubstitutionCheckResult:
        orig = req.original_specs
        cand = req.candidate_specs
        required_keys = [
            "device_type",      # e.g., IGBT, N-MOSFET
            "package",          # e.g., TO-247-3
            "pinout",           # e.g., "G-C-E" or "G-D-S" — MUST explicitly match!
            "v_max_v",          # Vds or Vces
            "i_max_a",          # Id or Ic continuous
            "v_gate_th_v",      # Vgs(th) or Vge(th)
            "gate_charge_nc",   # Qg
        ]
        missing = [
            f"{side}.{k}"
            for side, d in (("original_specs", orig), ("candidate_specs", cand))
            for k in required_keys
            if k not in d or d[k] is None
        ]
        if missing:
            return SubstitutionCheckResult(
                approved=False,
                classification=SafetyClassification.RED,
                checked_constraints=required_keys,
                failed_constraints=["Incomplete OEM datasheet specifications; cannot establish equivalence."],
                missing_specs=missing,
                warnings=["Matching package physical dimensions alone NEVER establishes pinout or gate-drive compatibility."],
                rationale="Rejected semiconductor substitution due to missing datasheet constraints (Law 4).",
                uncertainty_class=UncertaintyClass.UNVERIFIED_HYPOTHESIS,
            )

        failed: list[str] = []
        warnings: list[str] = []

        if str(orig["device_type"]).upper() != str(cand["device_type"]).upper():
            failed.append(f"Device topology mismatch: {orig['device_type']} vs {cand['device_type']}")
        if str(orig["package"]).upper() != str(cand["package"]).upper():
            failed.append(f"Package mismatch: {orig['package']} vs {cand['package']}")
        if str(orig["pinout"]).upper() != str(cand["pinout"]).upper():
            failed.append(
                f"PINOUT MISMATCH (CRITICAL): original={orig['pinout']} vs candidate={cand['pinout']} "
                "despite package dimensions."
            )
        if float(cand["v_max_v"]) < float(orig["v_max_v"]):
            failed.append(f"Voltage rating too low: candidate {cand['v_max_v']} V < original {orig['v_max_v']} V")
        if float(cand["i_max_a"]) < float(orig["i_max_a"]):
            failed.append(f"Current rating too low: candidate {cand['i_max_a']} A < original {orig['i_max_a']} A")

        # Gate threshold & gate charge check (avoid gate-driver overload or shoot-through)
        vth_diff = abs(float(cand["v_gate_th_v"]) - float(orig["v_gate_th_v"]))
        if vth_diff > 1.5:
            failed.append(
                f"Gate threshold mismatch: |{cand['v_gate_th_v']} - {orig['v_gate_th_v']}| = {vth_diff:.2f} V (>1.5 V limit)"
            )
        qg_ratio = float(cand["gate_charge_nc"]) / max(float(orig["gate_charge_nc"]), 1e-6)
        if qg_ratio > 1.35:
            failed.append(
                f"Gate charge Qg too high ({cand['gate_charge_nc']} nC vs {orig['gate_charge_nc']} nC, ratio {qg_ratio:.2f}x): "
                "risk of gate-driver overload and switching thermal failure."
            )

        if "rds_on_mohm" in orig and "rds_on_mohm" in cand:
            if float(cand["rds_on_mohm"]) > float(orig["rds_on_mohm"]) * 1.25:
                failed.append(
                    f"Conduction loss Rds(on) too high: {cand['rds_on_mohm']} mOhm vs {orig['rds_on_mohm']} mOhm"
                )
        if "has_antiparallel_diode" in orig and "has_antiparallel_diode" in cand:
            if bool(orig["has_antiparallel_diode"]) and not bool(cand["has_antiparallel_diode"]):
                failed.append("Original device includes integrated anti-parallel/freewheeling diode; candidate lacks it.")

        if failed:
            return SubstitutionCheckResult(
                approved=False,
                classification=SafetyClassification.BLACK if any("PINOUT" in f for f in failed) else SafetyClassification.RED,
                checked_constraints=required_keys,
                failed_constraints=failed,
                missing_specs=[],
                warnings=["Do NOT install incompatible semiconductor; verify gate driver before any replacement."],
                rationale="Semiconductor substitution failed electrical/pinout compatibility checks (Law 4).",
                uncertainty_class=UncertaintyClass.MANUFACTURER_SPEC,
            )

        warnings.append(
            "Candidate meets static datasheet constraints; verify switching speed, thermal pad isolation, "
            "and gate-driver waveform under current-limited supply before full energization."
        )
        return SubstitutionCheckResult(
            approved=True,
            classification=SafetyClassification.AMBER,
            checked_constraints=required_keys,
            failed_constraints=[],
            missing_specs=[],
            warnings=warnings,
            rationale="Candidate meets documented static electrical, gate-drive, package, and pinout constraints.",
            uncertainty_class=UncertaintyClass.MANUFACTURER_SPEC,
        )

    def _verify_refrigerant(self, req: SubstitutionCheckRequest) -> SubstitutionCheckResult:
        orig_code = req.original_part_or_material.strip().upper().replace("-", "")
        cand_code = req.candidate_part_or_material.strip().upper().replace("-", "")
        checked = ["ashrae_34_safety_class", "lubricant_compatibility", "working_pressure_bar", "oem_approval"]
        failed: list[str] = []
        missing: list[str] = []

        orig_class = ASHRAE_34_CLASSES.get(orig_code)
        cand_class = ASHRAE_34_CLASSES.get(cand_code)
        if not orig_class:
            missing.append(f"ASHRAE 34 class for {orig_code}")
        if not cand_class:
            missing.append(f"ASHRAE 34 class for {cand_code}")

        if orig_code == cand_code and orig_class:
            return SubstitutionCheckResult(
                approved=True,
                classification=SafetyClassification.AMBER,
                checked_constraints=checked,
                failed_constraints=[],
                missing_specs=[],
                warnings=["Identical refrigerant specified. EU F-Gas certified technician and recovery equipment required."],
                rationale="Exact same refrigerant (not a cross-chemistry substitution).",
                uncertainty_class=UncertaintyClass.MANUFACTURER_SPEC,
            )

        if orig_class and cand_class:
            # Never allow substituting A1 non-flammable system with A2L/A3 flammable or B-toxic refrigerant
            if orig_class == "A1" and cand_class != "A1":
                failed.append(
                    f"FLAMMABILITY/TOXICITY ESCALATION: cannot put {cand_code} ({cand_class}) into system "
                    f"designed for non-flammable {orig_code} ({orig_class}). Ignition/explosion risk."
                )

        orig_oil = req.original_specs.get("lubricant")
        cand_oil = req.candidate_specs.get("lubricant")
        if not orig_oil or not cand_oil:
            missing.append("compressor lubricant compatibility (POE/PAG/Mineral/AB)")
        elif str(orig_oil).upper() != str(cand_oil).upper():
            failed.append(f"Lubricant mismatch: original={orig_oil} vs candidate={cand_oil}")

        if not req.candidate_specs.get("oem_retrofit_approved"):
            failed.append("No documented OEM compressor/system retrofit approval provided.")

        return SubstitutionCheckResult(
            approved=False,
            classification=SafetyClassification.BLACK if any("FLAMMABILITY" in f for f in failed) else SafetyClassification.RED,
            checked_constraints=checked,
            failed_constraints=failed or ["Refrigerant substitution cannot be verified without OEM retrofit documentation."],
            missing_specs=missing,
            warnings=["Unverified refrigerant substitutions violate ASHRAE/EU F-Gas safety and risk explosion or compressor seizure."],
            rationale="Rejected unverified refrigerant substitution under Law 4.",
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
        )

    def _verify_battery_bms(self, req: SubstitutionCheckRequest) -> SubstitutionCheckResult:
        orig = req.original_specs
        cand = req.candidate_specs
        required = ["chemistry", "nominal_voltage_v", "max_charge_voltage_v", "has_compatible_bms"]
        missing = [
            f"{side}.{k}"
            for side, d in (("original_specs", orig), ("candidate_specs", cand))
            for k in required
            if k not in d or d[k] is None
        ]
        if missing:
            return SubstitutionCheckResult(
                approved=False,
                classification=SafetyClassification.RED,
                checked_constraints=required,
                failed_constraints=["Missing battery chemistry, voltage window, or BMS protection verification."],
                missing_specs=missing,
                warnings=["Never connect lithium cells/packs without verified compatible BMS over/under-voltage & thermal cutoff."],
                rationale="Rejected battery substitution due to missing BMS/chemistry specs (Law 4).",
                uncertainty_class=UncertaintyClass.UNVERIFIED_HYPOTHESIS,
            )

        failed: list[str] = []
        if not bool(cand["has_compatible_bms"]):
            failed.append("Candidate battery pack lacks compatible BMS protection (over-charge/over-discharge/short-circuit/thermal cutoff).")
        if str(orig["chemistry"]).upper() != str(cand["chemistry"]).upper():
            failed.append(f"Chemistry mismatch ({orig['chemistry']} vs {cand['chemistry']}): charge profile & BMS cutoff differ.")
        if abs(float(orig["nominal_voltage_v"]) - float(cand["nominal_voltage_v"])) > 1.0:
            failed.append(f"Nominal voltage mismatch: {orig['nominal_voltage_v']} V vs {cand['nominal_voltage_v']} V")
        if float(cand["max_charge_voltage_v"]) < float(orig["max_charge_voltage_v"]):
            failed.append(
                f"Candidate max charge voltage ({cand['max_charge_voltage_v']} V) is below existing charger setting "
                f"({orig['max_charge_voltage_v']} V) — overcharge thermal runaway risk."
            )

        if failed:
            return SubstitutionCheckResult(
                approved=False,
                classification=SafetyClassification.BLACK if not bool(cand["has_compatible_bms"]) else SafetyClassification.RED,
                checked_constraints=required,
                failed_constraints=failed,
                missing_specs=[],
                warnings=["Reconfigure inverter/charger setpoints and verify BMS communication before energization."],
                rationale="Battery/BMS substitution failed safety checks (Law 4).",
                uncertainty_class=UncertaintyClass.MANUFACTURER_SPEC,
            )

        return SubstitutionCheckResult(
            approved=True,
            classification=SafetyClassification.AMBER,
            checked_constraints=required,
            failed_constraints=[],
            missing_specs=[],
            warnings=["Verify pre-charge circuit, DC fuse interrupting capacity (AIC), and inverter charge profile before closing disconnect."],
            rationale="Battery/BMS substitution matches chemistry, voltage window, and BMS protection requirement.",
            uncertainty_class=UncertaintyClass.MANUFACTURER_SPEC,
        )

    def _verify_water_chemical(self, req: SubstitutionCheckRequest) -> SubstitutionCheckResult:
        cand = req.candidate_specs
        checked = ["active_ingredient", "concentration_pct_known", "free_of_additives", "potable_grade"]
        failed: list[str] = []
        missing: list[str] = []

        if not cand.get("active_ingredient"):
            missing.append("candidate_specs.active_ingredient")
        if cand.get("concentration_pct") is None:
            failed.append("Unknown disinfectant concentration percentage — cannot calculate safe dose.")
        if cand.get("has_fragrance_or_surfactants", True):
            failed.append("Product contains or may contain fragrances, detergents, surfactants, or color-safe additives (unsafe for drinking water).")
        if str(cand.get("active_ingredient", "")).lower() not in ("sodium hypochlorite", "naocl", "calcium hypochlorite", "nadcc"):
            failed.append(f"Unverified water-treatment chemical formulation: {cand.get('active_ingredient')}")

        if failed or missing:
            return SubstitutionCheckResult(
                approved=False,
                classification=SafetyClassification.BLACK,
                checked_constraints=checked,
                failed_constraints=failed or ["Incomplete chemical specification"],
                missing_specs=missing,
                warnings=["Only plain, unscented, additive-free NaOCl or potable-grade chlorine tablets of known concentration may be used for biological disinfection."],
                rationale="Rejected unverified water-treatment chemical substitution (Law 4).",
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )
        return SubstitutionCheckResult(
            approved=True,
            classification=SafetyClassification.AMBER,
            checked_constraints=checked,
            failed_constraints=[],
            missing_specs=[],
            warnings=["Biological disinfection only — does not treat chemical/fuel contamination. Verify free chlorine residual."],
            rationale="Chemical matches verified potable-water disinfection criteria.",
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
        )

    def _verify_structural_steel(self, req: SubstitutionCheckRequest) -> SubstitutionCheckResult:
        orig = req.original_specs
        cand = req.candidate_specs
        checked = ["steel_grade", "yield_strength_mpa", "carbon_equivalent_cev", "mill_certificate"]
        missing = [
            f"{side}.{k}"
            for side, d in (("original_specs", orig), ("candidate_specs", cand))
            for k in ("steel_grade", "yield_strength_mpa")
            if k not in d or d[k] is None
        ]
        failed: list[str] = []
        if not cand.get("mill_certificate_verified"):
            failed.append("Missing verified mill test certificate for structural steel grade.")
        if not missing and float(cand["yield_strength_mpa"]) < float(orig["yield_strength_mpa"]):
            failed.append(
                f"Candidate yield strength ({cand['yield_strength_mpa']} MPa) < original ({orig['yield_strength_mpa']} MPa)."
            )
        if failed or missing:
            return SubstitutionCheckResult(
                approved=False,
                classification=SafetyClassification.RED,
                checked_constraints=checked,
                failed_constraints=failed or ["Missing structural steel specifications."],
                missing_specs=missing,
                warnings=["Load-bearing structural steel substitutions require structural engineer approval and qualified WPS."],
                rationale="Rejected unverified structural steel substitution (Law 4).",
                uncertainty_class=UncertaintyClass.UNVERIFIED_HYPOTHESIS,
            )
        return SubstitutionCheckResult(
            approved=True,
            classification=SafetyClassification.AMBER,
            checked_constraints=checked,
            failed_constraints=[],
            missing_specs=[],
            warnings=["Verify weldability (CEV) and preheat/WPS requirements before welding."],
            rationale="Certified structural steel meets minimum yield requirement; engineering/WPS verification still applies.",
            uncertainty_class=UncertaintyClass.MANUFACTURER_SPEC,
        )
