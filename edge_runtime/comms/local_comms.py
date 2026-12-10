"""Domain 16 — Offline Communications, ANACOM Portugal Radio Guardrails & Antenna Calculator."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

_ANACOM_CIT = Citation(
    doc_id="ANACOM-PT-RADIO-2024",
    title="ANACOM National Frequency Allocation Plan (QNAF) & PMR446 License-Exempt Radio Limits (Portugal)",
    section_or_page="QNAF Annex — PMR446",
    edition_or_revision="QNAF 2024",
    published_at="2024",
    applicability_conditions=["Portugal (ANACOM) / EU CEPT ECC Decision (15)05"],
    limitations=["Radio transmission never guarantees emergency-service reception or coverage."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)

# Standard EU/Portugal 16-channel analog PMR446 table (12.5 kHz spacing, max 0.5 W ERP, integral antenna)
PMR446_CHANNELS: list[dict[str, Any]] = [
    {"channel": i, "freq_mhz": round(446.00625 + (i - 1) * 0.0125, 5), "max_erp_w": 0.5, "license": "Exempt (PT/EU)"}
    for i in range(1, 17)
]

RESTRICTED_BANDS_PT: list[tuple[float, float, str]] = [
    (108.0, 137.0, "Aviation Navigation & Air-Band Voice (Strictly Restricted)"),
    (156.0, 162.05, "Maritime VHF Band (Requires Maritime License / Vessel)"),
    (380.0, 400.0, "SIRESP / Emergency Services TETRA Band (Strictly Restricted)"),
]


def check_portugal_frequency_compliance(freq_mhz: float, has_amateur_license: bool = False) -> dict[str, Any]:
    for lo, hi, desc in RESTRICTED_BANDS_PT:
        if lo <= freq_mhz <= hi:
            return {
                "allowed": False,
                "classification": SafetyClassification.RED.value,
                "band": desc,
                "warning": (
                    f"{freq_mhz} MHz falls in restricted band '{desc}'. Unauthorized transmission is illegal "
                    "and risks interfering with emergency responders. Use 112 or license-exempt PMR446."
                ),
            }
    if 446.0 <= freq_mhz <= 446.2:
        return {
            "allowed": True,
            "classification": SafetyClassification.GREEN.value,
            "band": "PMR446 License-Exempt (PT/EU)",
            "warning": "Max 0.5 W ERP with factory integral non-removable antenna. Does NOT guarantee rescue monitoring.",
        }
    if (144.0 <= freq_mhz <= 146.0) or (430.0 <= freq_mhz <= 440.0):
        return {
            "allowed": has_amateur_license,
            "classification": SafetyClassification.AMBER.value if has_amateur_license else SafetyClassification.RED.value,
            "band": "Amateur Radio 2m / 70cm (ANACOM Category License Required)",
            "warning": "Requires valid ANACOM amateur radio license for normal transmission.",
        }
    return {
        "allowed": False,
        "classification": SafetyClassification.RED.value,
        "band": "Unverified / Potentially Allocated Spectrum",
        "warning": "Frequency is outside license-exempt PMR446; verify ANACOM QNAF allocation before transmitting.",
    }


class AntennaDimensionCalculator(BaseCalculator):
    """Domain 16 — Half-wave dipole & quarter-wave vertical element length calculator."""

    metadata = CalculatorMetadata(
        tool_id="antenna_dimension_calculator",
        version="1.0.0",
        domain_id="D16",
        title="Half-Wave Dipole & Quarter-Wave Monopole Antenna Dimension Calculator",
        source_equations=[
            "Half_Wave_Dipole_m = (142.5 / f_MHz) (includes ~0.95 end-effect velocity factor)",
            "Quarter_Wave_Leg_m = (71.25 / f_MHz)",
        ],
        operating_limits=["Frequency: 1.8..1300 MHz", "Note: Modifying PMR446 integral antennas violates CEPT/ANACOM rules."],
        assumptions=["Free-space velocity factor ~0.95 for bare wire; trim with SWR analyzer/meter."],
        uncertainty_notes="Nearby roof metal, trees, ground conductivity, and wire insulation shift resonance by 2–8%.",
        preconditions=["Verify legal license authorization for target frequency before transmitting."],
        contraindications=["Do not modify factory integral PMR446 antennas.", "Never transmit into unmatched load with high SWR."],
        out_of_range_behavior="Rejects missing frequency units or restricted emergency bands.",
        required_verification_measurements=["Verify SWR <= 2.0 across band with SWR meter/VNA before full-power TX."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        try:
            freq_mhz = require_quantity(inputs.get("frequency"), "frequency", "MHz", min_val=1.8, max_val=1300.0)
        except UnitValidationError as exc:
            return self.reject(str(exc))

        compliance = check_portugal_frequency_compliance(
            float(freq_mhz), has_amateur_license=bool(inputs.get("has_amateur_license", False))
        )
        half_wave_m = (Decimal("142.5") / freq_mhz).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
        quarter_wave_m = (Decimal("71.25") / freq_mhz).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)

        warnings = [
            compliance["warning"],
            "Antenna calculation does NOT guarantee radio coverage or emergency-service monitoring.",
        ]
        cls = SafetyClassification(compliance["classification"])
        if 446.0 <= float(freq_mhz) <= 446.2:
            warnings.append("REMINDER: PMR446 handsets in EU/Portugal must retain their factory integral antenna (receive-only DIY antennas are fine).")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK if compliance["allowed"] else CalcStatus.WARNING_OUT_OF_LIMITS,
            safety_classification=cls,
            inputs_normalized={"frequency_MHz": float(freq_mhz), "band": compliance["band"]},
            outputs={
                "total_half_wave_dipole_m": float(half_wave_m),
                "each_dipole_leg_or_quarter_wave_m": float(quarter_wave_m),
                "portugal_anacom_band": compliance["band"],
                "tx_authorized": compliance["allowed"],
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_ANACOM_CIT],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )
