"""Domain 16 — Offline Communications, ANACOM Portugal Radio Guardrails & Antenna Calculator."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import math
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

_FCC_CIT = Citation(
    doc_id="FCC-PART95-PART97-US",
    title="FCC 47 CFR Part 95 (FRS/GMRS/MURS/CB), Part 15.247 (ISM 915 MHz) & Part 97 (Amateur Radio) Allocations (US)",
    section_or_page="47 CFR Parts 15, 95, 97",
    edition_or_revision="CFR Current",
    published_at="2024",
    applicability_conditions=["United States (FCC) / North America"],
    limitations=["Radio transmission never guarantees emergency-service reception or coverage; GMRS & Amateur bands require FCC licenses."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)

# Standard EU/Portugal 16-channel analog PMR446 table (12.5 kHz spacing, max 0.5 W ERP, integral antenna)
PMR446_CHANNELS: list[dict[str, Any]] = [
    {"channel": i, "freq_mhz": round(446.00625 + (i - 1) * 0.0125, 5), "max_erp_w": 0.5, "license": "Exempt (PT/EU)"}
    for i in range(1, 17)
]

# Standard US FCC Part 95 22-channel FRS / GMRS table (shared UHF frequencies; FRS <=2W Ch1-7/15-22, <=0.5W Ch8-14)
FRS_GMRS_CHANNELS: list[dict[str, Any]] = [
    {"channel": 1, "freq_mhz": 462.5625, "frs_max_w": 2.0, "gmrs_max_w": 5.0, "license": "FRS Exempt / GMRS FCC License"},
    {"channel": 2, "freq_mhz": 462.5875, "frs_max_w": 2.0, "gmrs_max_w": 5.0, "license": "FRS Exempt / GMRS FCC License"},
    {"channel": 3, "freq_mhz": 462.6125, "frs_max_w": 2.0, "gmrs_max_w": 5.0, "license": "FRS Exempt / GMRS FCC License"},
    {"channel": 4, "freq_mhz": 462.6375, "frs_max_w": 2.0, "gmrs_max_w": 5.0, "license": "FRS Exempt / GMRS FCC License"},
    {"channel": 5, "freq_mhz": 462.6625, "frs_max_w": 2.0, "gmrs_max_w": 5.0, "license": "FRS Exempt / GMRS FCC License"},
    {"channel": 6, "freq_mhz": 462.6875, "frs_max_w": 2.0, "gmrs_max_w": 5.0, "license": "FRS Exempt / GMRS FCC License"},
    {"channel": 7, "freq_mhz": 462.7125, "frs_max_w": 2.0, "gmrs_max_w": 5.0, "license": "FRS Exempt / GMRS FCC License"},
    {"channel": 8, "freq_mhz": 467.5625, "frs_max_w": 0.5, "gmrs_max_w": 0.5, "license": "FRS Exempt (0.5 W Max)"},
    {"channel": 9, "freq_mhz": 467.5875, "frs_max_w": 0.5, "gmrs_max_w": 0.5, "license": "FRS Exempt (0.5 W Max)"},
    {"channel": 10, "freq_mhz": 467.6125, "frs_max_w": 0.5, "gmrs_max_w": 0.5, "license": "FRS Exempt (0.5 W Max)"},
    {"channel": 11, "freq_mhz": 467.6375, "frs_max_w": 0.5, "gmrs_max_w": 0.5, "license": "FRS Exempt (0.5 W Max)"},
    {"channel": 12, "freq_mhz": 467.6625, "frs_max_w": 0.5, "gmrs_max_w": 0.5, "license": "FRS Exempt (0.5 W Max)"},
    {"channel": 13, "freq_mhz": 467.6875, "frs_max_w": 0.5, "gmrs_max_w": 0.5, "license": "FRS Exempt (0.5 W Max)"},
    {"channel": 14, "freq_mhz": 467.7125, "frs_max_w": 0.5, "gmrs_max_w": 0.5, "license": "FRS Exempt (0.5 W Max)"},
    {"channel": 15, "freq_mhz": 462.5500, "frs_max_w": 2.0, "gmrs_max_w": 50.0, "license": "FRS Exempt (2 W) / GMRS License (50 W + Repeater)"},
    {"channel": 16, "freq_mhz": 462.5750, "frs_max_w": 2.0, "gmrs_max_w": 50.0, "license": "FRS Exempt (2 W) / GMRS License (50 W + Repeater)"},
    {"channel": 17, "freq_mhz": 462.6000, "frs_max_w": 2.0, "gmrs_max_w": 50.0, "license": "FRS Exempt (2 W) / GMRS License (50 W + Repeater)"},
    {"channel": 18, "freq_mhz": 462.6250, "frs_max_w": 2.0, "gmrs_max_w": 50.0, "license": "FRS Exempt (2 W) / GMRS License (50 W + Repeater)"},
    {"channel": 19, "freq_mhz": 462.6500, "frs_max_w": 2.0, "gmrs_max_w": 50.0, "license": "FRS Exempt (2 W) / GMRS License (50 W + Repeater)"},
    {"channel": 20, "freq_mhz": 462.6750, "frs_max_w": 2.0, "gmrs_max_w": 50.0, "license": "FRS Exempt (2 W) / GMRS License (50 W + Repeater — Travel/Emergency Calling)"},
    {"channel": 21, "freq_mhz": 462.7000, "frs_max_w": 2.0, "gmrs_max_w": 50.0, "license": "FRS Exempt (2 W) / GMRS License (50 W + Repeater)"},
    {"channel": 22, "freq_mhz": 462.7250, "frs_max_w": 2.0, "gmrs_max_w": 50.0, "license": "FRS Exempt (2 W) / GMRS License (50 W + Repeater)"},
]

MURS_CHANNELS_US: list[dict[str, Any]] = [
    {"channel": 1, "freq_mhz": 151.820, "max_w": 2.0, "license": "License-Exempt MURS (US FCC Part 95)"},
    {"channel": 2, "freq_mhz": 151.880, "max_w": 2.0, "license": "License-Exempt MURS (US FCC Part 95)"},
    {"channel": 3, "freq_mhz": 151.940, "max_w": 2.0, "license": "License-Exempt MURS (US FCC Part 95)"},
    {"channel": 4, "freq_mhz": 154.570, "max_w": 2.0, "license": "License-Exempt MURS (US FCC Part 95 — Blue Dot)"},
    {"channel": 5, "freq_mhz": 154.600, "max_w": 2.0, "license": "License-Exempt MURS (US FCC Part 95 — Green Dot)"},
]

RESTRICTED_BANDS_PT: list[tuple[float, float, str]] = [
    (108.0, 137.0, "Aviation Navigation & Air-Band Voice (Strictly Restricted)"),
    (156.0, 162.05, "Maritime VHF Band (Requires Maritime License / Vessel)"),
    (380.0, 400.0, "SIRESP / Emergency Services TETRA Band (Strictly Restricted)"),
]

RESTRICTED_BANDS_US: list[tuple[float, float, str]] = [
    (108.0, 137.0, "FAA Aviation Navigation & Air-Band Voice (Strictly Restricted)"),
    (156.0, 162.05, "USCG Maritime VHF Band (Vessel / Marine Emergency Only)"),
    (162.40, 162.55, "NOAA Weather Radio Broadcast Band (Receive-Only — TX Strictly Prohibited)"),
    (380.0, 400.0, "Federal / DoD Land Mobile Trunking Band (Strictly Restricted)"),
    (763.0, 869.0, "US Public Safety 700/800 MHz & Cellular Band (Strictly Restricted)"),
]


def check_frequency_compliance(
    freq_mhz: float, *, country: str = "PT", has_amateur_license: bool = False
) -> dict[str, Any]:
    """Country-agnostic regulatory frequency compliance checker (Portugal/EU ANACOM & US/Canada FCC)."""
    cc = (country or "PT").strip().upper()
    if cc in ("US", "CA"):
        for lo, hi, desc in RESTRICTED_BANDS_US:
            if lo <= freq_mhz <= hi:
                return {
                    "allowed": False,
                    "classification": SafetyClassification.RED.value,
                    "band": desc,
                    "country": cc,
                    "warning": (
                        f"{freq_mhz} MHz falls in restricted US/FCC band '{desc}'. Unauthorized transmission is illegal "
                        "and risks interfering with aviation, maritime, or emergency responders. Use 911 or license-exempt FRS/MURS/CB."
                    ),
                }
        if (462.55 <= freq_mhz <= 462.725) or (467.55 <= freq_mhz <= 467.725):
            return {
                "allowed": True,
                "classification": SafetyClassification.GREEN.value,
                "band": "US FCC Part 95 FRS / GMRS (462 / 467 MHz)",
                "country": cc,
                "warning": (
                    "FRS channels 1–7 & 15–22 allow up to 2 W (Ch 8–14 max 0.5 W) license-exempt with integral antenna; "
                    "GMRS >2 W / repeaters require an FCC GMRS license. Does NOT guarantee rescue monitoring."
                ),
            }
        if (151.80 <= freq_mhz <= 151.96) or (154.55 <= freq_mhz <= 154.62):
            return {
                "allowed": True,
                "classification": SafetyClassification.GREEN.value,
                "band": "US FCC Part 95 MURS VHF (151.82–154.60 MHz, License-Exempt)",
                "country": cc,
                "warning": "Max 2 W ERP license-exempt in US; external antennas allowed. Does NOT guarantee rescue monitoring.",
            }
        if 26.965 <= freq_mhz <= 27.405:
            return {
                "allowed": True,
                "classification": SafetyClassification.GREEN.value,
                "band": "US FCC Part 95 CB Radio (27 MHz, Ch 9 Emergency / Ch 19 Highway)",
                "country": cc,
                "warning": "License-exempt 4 W AM / 12 W SSB PEP. Does NOT guarantee rescue monitoring.",
            }
        if 902.0 <= freq_mhz <= 928.0:
            return {
                "allowed": True,
                "classification": SafetyClassification.GREEN.value,
                "band": "US FCC Part 15.247 ISM / LoRa US_915 (902–928 MHz)",
                "country": cc,
                "warning": "License-exempt spread-spectrum up to 1 W (30 dBm) ERP in US/Canada (Meshtastic US_915).",
            }
        if (144.0 <= freq_mhz <= 148.0) or (420.0 <= freq_mhz <= 450.0):
            return {
                "allowed": has_amateur_license,
                "classification": SafetyClassification.AMBER.value if has_amateur_license else SafetyClassification.RED.value,
                "band": "US FCC Part 97 Amateur Radio 2m (144–148 MHz) / 70cm (420–450 MHz)",
                "country": cc,
                "warning": (
                    "Requires valid FCC Amateur Radio license (Technician+) for normal TX (National 2m simplex calling: 146.520 MHz; "
                    "FCC §97.403 permits any station to transmit during immediate threat to human life when no other comms exist)."
                ),
            }
        return {
            "allowed": False,
            "classification": SafetyClassification.RED.value,
            "band": "Unverified / Potentially Allocated FCC Spectrum",
            "country": cc,
            "warning": "Frequency is outside license-exempt FRS/MURS/CB/ISM; verify FCC Part 95/97 allocation before transmitting.",
        }

    for lo, hi, desc in RESTRICTED_BANDS_PT:
        if lo <= freq_mhz <= hi:
            return {
                "allowed": False,
                "classification": SafetyClassification.RED.value,
                "band": desc,
                "country": cc,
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
            "country": cc,
            "warning": "Max 0.5 W ERP with factory integral non-removable antenna. Does NOT guarantee rescue monitoring.",
        }
    if (144.0 <= freq_mhz <= 146.0) or (430.0 <= freq_mhz <= 440.0):
        return {
            "allowed": has_amateur_license,
            "classification": SafetyClassification.AMBER.value if has_amateur_license else SafetyClassification.RED.value,
            "band": "Amateur Radio 2m / 70cm (ANACOM Category License Required)",
            "country": cc,
            "warning": "Requires valid ANACOM amateur radio license for normal transmission.",
        }
    return {
        "allowed": False,
        "classification": SafetyClassification.RED.value,
        "band": "Unverified / Potentially Allocated Spectrum",
        "country": cc,
        "warning": "Frequency is outside license-exempt PMR446; verify ANACOM QNAF allocation before transmitting.",
    }


def check_portugal_frequency_compliance(freq_mhz: float, has_amateur_license: bool = False) -> dict[str, Any]:
    return check_frequency_compliance(freq_mhz, country="PT", has_amateur_license=has_amateur_license)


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

        country = str(inputs.get("country", "PT")).strip().upper()
        compliance = check_frequency_compliance(
            float(freq_mhz),
            country=country,
            has_amateur_license=bool(inputs.get("has_amateur_license", False)),
        )
        half_wave_m = (Decimal("142.5") / freq_mhz).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
        quarter_wave_m = (Decimal("71.25") / freq_mhz).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)

        warnings = [
            compliance["warning"],
            "Antenna calculation does NOT guarantee radio coverage or emergency-service monitoring.",
        ]
        cls = SafetyClassification(compliance["classification"])
        if country not in ("US", "CA") and 446.0 <= float(freq_mhz) <= 446.2:
            warnings.append("REMINDER: PMR446 handsets in EU/Portugal must retain their factory integral antenna (receive-only DIY antennas are fine).")
        elif country in ("US", "CA") and ((462.55 <= float(freq_mhz) <= 462.725) or (467.55 <= float(freq_mhz) <= 467.725)):
            warnings.append("REMINDER: FCC Part 95 FRS handsets must retain integral antennas; external antennas are permitted on GMRS (licensed) or MURS (license-exempt).")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK if compliance["allowed"] else CalcStatus.WARNING_OUT_OF_LIMITS,
            safety_classification=cls,
            inputs_normalized={"frequency_MHz": float(freq_mhz), "band": compliance["band"], "country": country},
            outputs={
                "total_half_wave_dipole_m": float(half_wave_m),
                "each_dipole_leg_or_quarter_wave_m": float(quarter_wave_m),
                "regional_band": compliance["band"],
                "portugal_anacom_band": compliance["band"],
                "country": country,
                "tx_authorized": compliance["allowed"],
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_FCC_CIT if country in ("US", "CA") else _ANACOM_CIT],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )


# ==============================================================================
# Off-Grid LoRa / Meshtastic / MeshCore Regional Profiles & Link-Budget Engine
# (Native zero-Docker equivalent of Project NOMAD's Meshtastic/MeshCore tools)
# ==============================================================================

MESHTASTIC_REGION_PROFILES: dict[str, dict[str, Any]] = {
    "EU_868": {
        "region": "Portugal / European Union (ANACOM / CEPT ERC/REC 70-03 Sub-band g3)",
        "primary_freq_mhz": 869.525,
        "bandwidth_khz": 250,
        "max_erp_mw": 500,
        "max_tx_dbm": 27.0,
        "duty_cycle_pct": 10.0,
        "license_exempt": True,
        "notes": "Preferred EU/PT Meshtastic slot (869.4–869.65 MHz allows 500 mW ERP @ 10% duty cycle vs. 25 mW @ 1% on 868.1 MHz).",
    },
    "EU_433": {
        "region": "Portugal / EU 433 MHz ISM / Amateur 70cm",
        "primary_freq_mhz": 433.875,
        "bandwidth_khz": 125,
        "max_erp_mw": 10,
        "max_tx_dbm": 10.0,
        "duty_cycle_pct": 10.0,
        "license_exempt": True,
        "notes": "License-exempt SRD limited to 10 mW ERP in EU unless operated by a licensed amateur radio station.",
    },
    "BR_902": {
        "region": "Brasil (ANATEL 902–907.5 / 915–928 MHz)",
        "primary_freq_mhz": 916.0,
        "bandwidth_khz": 250,
        "max_erp_mw": 1000,
        "max_tx_dbm": 30.0,
        "duty_cycle_pct": 100.0,
        "license_exempt": True,
        "notes": "Avoid forbidden 907.5–915 MHz cellular gap in Brazil (ANATEL Act 14448).",
    },
    "US_915": {
        "region": "North America FCC Part 15.247 (902–928 MHz)",
        "primary_freq_mhz": 906.875,
        "bandwidth_khz": 250,
        "max_erp_mw": 1000,
        "max_tx_dbm": 30.0,
        "duty_cycle_pct": 100.0,
        "license_exempt": True,
        "notes": "Up to 1 W (30 dBm) spread-spectrum in FCC regions (NOT legal in Portugal/EU — causes LTE interference!).",
    },
}

MESHTASTIC_MODEM_PRESETS: dict[str, dict[str, Any]] = {
    "LONG_FAST": {"sf": 11, "bw_khz": 250, "coding_rate": "4/5", "bitrate_bps": 1070, "rx_sensitivity_dbm": -131.5},
    "LONG_MODERATE": {"sf": 11, "bw_khz": 125, "coding_rate": "4/8", "bitrate_bps": 340, "rx_sensitivity_dbm": -134.5},
    "LONG_SLOW": {"sf": 12, "bw_khz": 125, "coding_rate": "4/8", "bitrate_bps": 180, "rx_sensitivity_dbm": -137.0},
    "MEDIUM_FAST": {"sf": 9, "bw_khz": 250, "coding_rate": "4/5", "bitrate_bps": 3520, "rx_sensitivity_dbm": -126.0},
    "SHORT_TURBO": {"sf": 7, "bw_khz": 500, "coding_rate": "4/5", "bitrate_bps": 21875, "rx_sensitivity_dbm": -117.0},
}

TERRAIN_LOSS_DB: dict[str, float] = {
    "clear_los": 0.0,
    "light_rural_trees": 10.0,
    "suburban_roofs": 18.0,
    "dense_forest_or_urban": 28.0,
}

EMERGENCY_MESH_TEMPLATES: list[dict[str, str]] = [
    {
        "code": "SITREP-PT",
        "title": "Check-In Comunitário Compacto (<200 bytes LoRa)",
        "template": "[AEGIS-SITREP] ID:{CASA} | PESSOAS:{N} | FERIDOS:{0/SIM} | AGUA:{DIAS}d | ENERGIA:{%} | COORD:{LAT},{LON}",
    },
    {
        "code": "MED-RELAY",
        "title": "Pedido de Reencaminhamento para 112 (Quando um Nó Alto Tem Rede)",
        "template": "[URGENTE-112-RELAY] LOCAL:{MORADA/WGS84} | VITIMA:{IDADE/ESTADO} | PERIGO:{DESCRICAO} | CONTACTO_LOCAL:{CANAL_PMR}",
    },
]


class LoRaMeshLinkCalculator(BaseCalculator):
    """Domain 16 — Deterministic LoRa / Meshtastic Link-Budget, Fresnel Zone & Radio Horizon Calculator."""

    metadata = CalculatorMetadata(
        tool_id="lora_mesh_link_calculator",
        version="1.0.0",
        domain_id="D16",
        title="LoRa / Meshtastic Off-Grid Mesh Link-Budget, Fresnel & Radio Horizon Calculator",
        source_equations=[
            "Radio_Horizon_km = 3.57 * (sqrt(h_tx_m) + sqrt(h_rx_m))  [4/3 Earth atmospheric refraction]",
            "FSPL_dB = 32.44 + 20*log10(f_MHz) + 20*log10(d_km)",
            "Fresnel_Radius_Midpoint_m = 17.32 * sqrt(d_km / (4 * f_GHz))",
            "Rx_Power_dBm = Tx_Power_dBm + G_tx_dBi + G_rx_dBi - Cable_Loss_dB - FSPL_dB - Terrain_Loss_dB",
            "Link_Margin_dB = Rx_Power_dBm - Modem_Rx_Sensitivity_dBm",
        ],
        operating_limits=[
            "Distance: 0.05..250 km",
            "Antenna height: 0.5..3000 m",
            "Portugal/EU EU_868 legal max ERP on 869.525 MHz = 27 dBm (500 mW) @ 10% duty cycle",
        ],
        assumptions=["Smooth spherical Earth for horizon; local ridge/building diffraction must be verified on topographic elevation profile."],
        uncertainty_notes="Wet foliage, multipath fading, high coax SWR, and intervening hills can add 15–40+ dB attenuation.",
        preconditions=["Select legal regional frequency plan matching physical jurisdiction (EU_868 in Portugal/EU — NEVER US_915!)."],
        contraindications=[
            "Never operate US_915 (902–928 MHz) devices in Portugal/EU (illegally jams GSM/LTE cellular bands!).",
            "Never assume a theoretical LoRa link margin guarantees emergency message delivery without field range-testing.",
        ],
        out_of_range_behavior="Rejects unknown region/preset, negative heights/distances, or illegal regional TX power.",
        required_verification_measurements=["Run physical Meshtastic Range Test module packet exchange and verify SNR/RSSI at both nodes."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        region_code = str(inputs.get("region", "EU_868")).strip().upper()
        if region_code not in MESHTASTIC_REGION_PROFILES:
            return self.reject(f"Unsupported region '{region_code}'. Allowed: {sorted(MESHTASTIC_REGION_PROFILES)}")
        preset_code = str(inputs.get("modem_preset", "LONG_FAST")).strip().upper()
        if preset_code not in MESHTASTIC_MODEM_PRESETS:
            return self.reject(f"Unsupported modem_preset '{preset_code}'. Allowed: {sorted(MESHTASTIC_MODEM_PRESETS)}")
        terrain_code = str(inputs.get("terrain", "light_rural_trees")).strip().lower()
        if terrain_code not in TERRAIN_LOSS_DB:
            return self.reject(f"Unsupported terrain '{terrain_code}'. Allowed: {sorted(TERRAIN_LOSS_DB)}")

        try:
            dist_km = float(require_quantity(inputs.get("distance"), "distance", "km", min_val=0.05, max_val=250.0))
            h_tx_m = float(require_quantity(inputs.get("tx_height"), "tx_height", "m", min_val=0.5, max_val=3000.0))
            h_rx_m = float(require_quantity(inputs.get("rx_height"), "rx_height", "m", min_val=0.5, max_val=3000.0))
        except UnitValidationError as exc:
            return self.reject(str(exc))

        reg = MESHTASTIC_REGION_PROFILES[region_code]
        mod = MESHTASTIC_MODEM_PRESETS[preset_code]
        tx_dbm = float(inputs.get("tx_power_dbm", reg["max_tx_dbm"]))
        ant_gain_dbi = float(inputs.get("antenna_gain_dbi_each", 2.15))
        cable_loss_db = float(inputs.get("cable_loss_db_total", 1.5))

        if tx_dbm > float(reg["max_tx_dbm"]) + 0.01:
            return self.reject(
                f"tx_power_dbm ({tx_dbm} dBm) exceeds legal maximum {reg['max_tx_dbm']} dBm ({reg['max_erp_mw']} mW ERP) for {region_code}."
            )

        freq_mhz = float(reg["primary_freq_mhz"])
        horizon_km = 3.57 * (math.sqrt(h_tx_m) + math.sqrt(h_rx_m))
        fspl_db = 32.44 + 20.0 * math.log10(freq_mhz) + 20.0 * math.log10(dist_km)
        fresnel_r1_m = 17.32 * math.sqrt(dist_km / (4.0 * (freq_mhz / 1000.0)))
        terrain_db = TERRAIN_LOSS_DB[terrain_code]
        beyond_horizon_penalty_db = max(0.0, (dist_km - horizon_km) * 1.8) if dist_km > horizon_km else 0.0

        rx_dbm = tx_dbm + (2.0 * ant_gain_dbi) - cable_loss_db - fspl_db - terrain_db - beyond_horizon_penalty_db
        margin_db = rx_dbm - float(mod["rx_sensitivity_dbm"])

        country = str(inputs.get("country", "")).strip().upper()
        warnings = [reg["notes"]]
        if region_code == "US_915":
            if country in ("US", "CA"):
                warnings = ["FCC Part 15.247 US_915 (902–928 MHz) authorized license-exempt in US/Canada up to 30 dBm (1 W) ERP."]
            else:
                warnings.append("WARNING: US_915 is strictly ILLEGAL in Portugal/EU (interferes with 900 MHz E-GSM/LTE mobile networks). Use EU_868 in Europe.")
        if dist_km > horizon_km:
            warnings.append(
                f"BEYOND RADIO HORIZON: Distance ({dist_km:.2f} km) exceeds smooth-Earth radio horizon ({horizon_km:.2f} km). Elevate antennas or place an elevated solar repeater node on an intermediate ridge."
            )
        if margin_db < 6.0:
            cls = SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            viability = "UNRELIABLE_OR_NO_LINK (<6 dB fade margin)"
        elif margin_db < 14.0:
            cls = SafetyClassification.AMBER
            status = CalcStatus.OK
            viability = "MARGINAL_WEATHER_SENSITIVE (6–14 dB margin — consider LONG_MODERATE/LONG_SLOW or higher mast)"
        else:
            cls = SafetyClassification.GREEN if dist_km <= horizon_km else SafetyClassification.AMBER
            status = CalcStatus.OK
            viability = "ROBUST_LINK_MARGIN (>=14 dB margin, subject to unobstructed 60% Fresnel zone)"

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "region": region_code,
                "frequency_MHz": freq_mhz,
                "modem_preset": preset_code,
                "distance_km": round(dist_km, 3),
                "tx_height_m": h_tx_m,
                "rx_height_m": h_rx_m,
                "tx_power_dbm": tx_dbm,
                "terrain": terrain_code,
            },
            outputs={
                "radio_horizon_km": round(horizon_km, 2),
                "within_radio_horizon": dist_km <= horizon_km,
                "fspl_db": round(fspl_db, 2),
                "fresnel_zone_1_radius_m": round(fresnel_r1_m, 2),
                "required_60pct_fresnel_clearance_m": round(0.6 * fresnel_r1_m, 2),
                "estimated_rx_power_dbm": round(rx_dbm, 2),
                "modem_rx_sensitivity_dbm": mod["rx_sensitivity_dbm"],
                "net_link_margin_db": round(margin_db, 2),
                "nominal_bitrate_bps": mod["bitrate_bps"],
                "duty_cycle_limit_pct": reg["duty_cycle_pct"],
                "link_viability": viability,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_FCC_CIT if (country in ("US", "CA") or (region_code == "US_915" and country != "PT")) else _ANACOM_CIT],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )
