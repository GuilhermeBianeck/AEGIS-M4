"""Domains 11, 15, 20 — Welding Consumable Lookup, Rigging Load Check & WGS84 Geodesy."""

from __future__ import annotations

import math
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

_WELD_CITATION = Citation(
    doc_id="AWS-ISO-WELD-SAFETY",
    title="Welding Consumable Manufacturer-Specification & Structural Weld Qualification Boundaries",
    section_or_page="Section 2 — Manufacturer Datasheet Polarity Rule",
    edition_or_revision="2020 Reference",
    published_at="2020",
    applicability_conditions=["Exact consumable manufacturer SKU matches physical spool/box"],
    limitations=["Non-structural field repair only; load-bearing structural welds require qualified WPS and certified material."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.MANUFACTURER_SPEC,
)

_RIGGING_CITATION = Citation(
    doc_id="OSHA-1926-251-RIGGING",
    title="Rigging Equipment for Material Handling, Sling Angles & Working Load Limits",
    section_or_page="29 CFR 1926.251 / ASME B30.9",
    edition_or_revision="29 CFR 1926.251",
    published_at="2023",
    applicability_conditions=["Certified hardware with legible WLL tags", "Known load mass", "Verified structural anchor"],
    limitations=["Pulley ratio alone NEVER approves a lift; lifting over personnel is prohibited."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
)

_VERIFIED_WELD_SKUS: dict[str, dict[str, Any]] = {
    "LINCOLN-NR211-MP-0.9MM": {
        "manufacturer": "Lincoln Electric",
        "product": "Innershield NR-211-MP (0.9 mm / 0.035 in)",
        "aws_class": "E71T-11",
        "process": "FCAW-S (Self-Shielded Flux-Cored)",
        "polarity": "DCEN (Electrode Negative)",
        "amperage_range_a": [70, 140],
        "voltage_range_v": [15, 19],
        "max_plate_thickness_mm": 12.7,
        "structural_certified": False,
        "notes": "Requires DCEN + 12-19 mm CTWD stick-out. Not for heavy structural seismic code joints.",
    },
    "ESAB-CORESHIELD-15-0.8MM": {
        "manufacturer": "ESAB",
        "product": "Coreshield 15 (0.8 mm / 0.030 in)",
        "aws_class": "E71T-GS",
        "process": "FCAW-S (Self-Shielded Flux-Cored)",
        "polarity": "DCEN (Electrode Negative)",
        "amperage_range_a": [40, 110],
        "voltage_range_v": [14, 17],
        "max_plate_thickness_mm": 4.8,
        "structural_certified": False,
        "notes": "Single-pass thin sheet/non-structural repair ONLY. NEVER use for multi-pass or structural welds.",
    },
    "LINCOLN-FLEETWELD-5P-3.2MM": {
        "manufacturer": "Lincoln Electric",
        "product": "Fleetweld 5P+ (3.2 mm / 1/8 in)",
        "aws_class": "E6010",
        "process": "SMAW (Cellulosic Stick)",
        "polarity": "DCEP ONLY (Electrode Positive — will NOT run on AC)",
        "amperage_range_a": [75, 130],
        "voltage_range_v": [22, 28],
        "max_plate_thickness_mm": 19.0,
        "structural_certified": False,
        "notes": "Deep digging open-root & rusty/oily farm steel repair using whip-and-pause; requires true DC machine with high arc force.",
    },
    "LINCOLN-FLEETWELD-180-2.5MM": {
        "manufacturer": "Lincoln Electric",
        "product": "Fleetweld 180 (2.5 mm / 3/32 in)",
        "aws_class": "E6011",
        "process": "SMAW (Cellulosic AC/DC Stick)",
        "polarity": "AC or DCEP",
        "amperage_range_a": [50, 85],
        "voltage_range_v": [20, 26],
        "max_plate_thickness_mm": 12.0,
        "structural_certified": False,
        "notes": "Penetrates light rust/mill scale on small transformer AC or inverter DC welders.",
    },
    "ESAB-OK-46.00-2.5MM": {
        "manufacturer": "ESAB",
        "product": "OK 46.00 (2.5 mm)",
        "aws_class": "E6013",
        "process": "SMAW (Rutile All-Position Stick)",
        "polarity": "AC, DCEP, or DCEN (DCEN minimizes burn-through on 1.5-2.0 mm thin sheet!)",
        "amperage_range_a": [60, 100],
        "voltage_range_v": [20, 25],
        "max_plate_thickness_mm": 8.0,
        "structural_certified": False,
        "notes": "Easy restart soft arc for thin sheet/gates; keep tight arc so fluid rutile slag does not roll ahead of weld pool.",
    },
    "ESAB-OK-46.00-3.2MM": {
        "manufacturer": "ESAB",
        "product": "OK 46.00 (3.2 mm)",
        "aws_class": "E6013",
        "process": "SMAW (Rutile Stick)",
        "polarity": "AC or DC (+/-)",
        "amperage_range_a": [80, 130],
        "voltage_range_v": [21, 26],
        "max_plate_thickness_mm": 12.0,
        "structural_certified": False,
        "notes": "General mild-steel fabrication & non-structural equipment repair.",
    },
    "LINCOLN-EXCALIBUR-7018-3.2MM": {
        "manufacturer": "Lincoln Electric",
        "product": "Excalibur 7018 MR (3.2 mm / 1/8 in)",
        "aws_class": "E7018 H4R",
        "process": "SMAW (Basic Low-Hydrogen Stick)",
        "polarity": "DCEP (or AC >=70V OCV)",
        "amperage_range_a": [90, 160],
        "voltage_range_v": [21, 27],
        "max_plate_thickness_mm": 25.0,
        "structural_certified": False,
        "notes": "CRITICAL: Must stay hermetically sealed or stored in 120-150°C rod oven (re-bake damp rods at 370°C 1h per OEM spec); damp E7018 causes delayed hydrogen underbead cracking!",
    },
    "ESAB-OK-48.00-3.2MM": {
        "manufacturer": "ESAB",
        "product": "OK 48.00 (3.2 mm)",
        "aws_class": "E7018",
        "process": "SMAW (Basic Low-Hydrogen Stick)",
        "polarity": "DCEP",
        "amperage_range_a": [90, 150],
        "voltage_range_v": [21, 26],
        "max_plate_thickness_mm": 25.0,
        "structural_certified": False,
        "notes": "European tough low-hydrogen electrode; maintain short arc (never whip E7018!).",
    },
    "ESAB-OK-AUTROD-12.51-0.8MM": {
        "manufacturer": "ESAB",
        "product": "OK Autrod 12.51 (0.8 mm)",
        "aws_class": "ER70S-6",
        "process": "GMAW / MIG (Gas-Shielded Solid Wire: 80% Ar / 20% CO2 or 100% CO2)",
        "polarity": "DCEP (Electrode Positive)",
        "amperage_range_a": [60, 185],
        "voltage_range_v": [15, 24],
        "max_plate_thickness_mm": 12.0,
        "structural_certified": False,
        "notes": "Requires 8-12 L/min shielding gas indoors/wind-screened (wind >8 km/h blows gas away causing porosity).",
    },
    "LINCOLN-ER70S2-TIG-2.4MM": {
        "manufacturer": "Lincoln Electric",
        "product": "SuperGlaze / TIG ER70S-2 Cut Length (2.4 mm)",
        "aws_class": "ER70S-2",
        "process": "GTAW / TIG (100% Pure Argon 6-8 L/min)",
        "polarity": "DCEN (Torch Negative, Work Clamp Positive)",
        "amperage_range_a": [75, 160],
        "voltage_range_v": [10, 15],
        "max_plate_thickness_mm": 10.0,
        "structural_certified": False,
        "notes": "Triple-deoxidized mild steel TIG filler; grind base metal bright shiny >=20 mm from joint.",
    },
    "ESAB-OK-61.30-2.5MM": {
        "manufacturer": "ESAB",
        "product": "OK 61.30 (2.5 mm)",
        "aws_class": "E308L-16",
        "process": "SMAW (Austenitic Stainless 304/304L Stick)",
        "polarity": "DCEP or AC",
        "amperage_range_a": [45, 80],
        "voltage_range_v": [20, 25],
        "max_plate_thickness_mm": 8.0,
        "structural_certified": False,
        "notes": "TOXIC FUME ALERT: Stainless welding emits Hexavalent Chromium Cr(VI) — use P3 respirator & forced exhaust; use lower amps than mild steel & stainless-only wire brush.",
    },
    "LINCOLN-SOFTWELD-99NI-2.5MM": {
        "manufacturer": "Lincoln Electric",
        "product": "Softweld 99Ni (2.5 mm)",
        "aws_class": "ENi-CI",
        "process": "SMAW (99% Pure Nickel Cast-Iron Repair)",
        "polarity": "DCEP or AC",
        "amperage_range_a": [55, 80],
        "voltage_range_v": [19, 24],
        "max_plate_thickness_mm": 15.0,
        "structural_certified": False,
        "notes": "Cast-iron housing crack repair: drill 3 mm crack-arrest holes at BOTH ends of crack first, lay short 25 mm stitches, and immediately peen hot bead lightly with ball-peen hammer to relieve shrinkage tension!",
    },
}


class WeldingParameterLookup(BaseCalculator):
    """Domain 11 — Manufacturer SKU-specific welding lookup (never generalizes across generic AWS classes)."""

    metadata = CalculatorMetadata(
        tool_id="welding_parameter_lookup",
        version="1.0.0",
        domain_id="D11",
        title="Consumable-Specific Welding Parameter & Structural Safety Gate",
        source_equations=["Exact manufacturer consumable datasheet lookup (zero cross-brand polarity inference)."],
        operating_limits=[f"Verified SKUs in local catalog: {', '.join(sorted(_VERIFIED_WELD_SKUS.keys()))}"],
        assumptions=["Spool label physically verified against SKU.", "Non-structural field repair only."],
        uncertainty_notes="Voltage and wire-feed speed vary with contact-tip-to-work distance (CTWD) and machine inductance.",
        preconditions=["Verify base metal cleanliness, fire watch, ventilation/P3 respirator, and welding helmet shade."],
        contraindications=["Load-bearing structural welds without certified base steel, WPS, and NDT inspection.", "Assuming polarity from broad AWS designation alone."],
        out_of_range_behavior="Rejects generic AWS class without manufacturer SKU and rejects structural load-bearing weld requests.",
        required_verification_measurements=["Test bead on matching scrap material before welding workpiece."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        if inputs.get("is_load_bearing_structural", False):
            return self.reject(
                "STRUCTURAL WELD HARD STOP: Load-bearing structural welds cannot be approved offline without "
                "certified base metal mill certificates, qualified Welding Procedure Specification (WPS), "
                "certified welder qualification (EN ISO 9606 / AWS D1.1), and non-destructive inspection.",
                classification=SafetyClassification.RED,
            )

        sku = str(inputs.get("consumable_sku", "")).strip().upper()
        if not sku:
            return self.reject(
                "Missing manufacturer consumable_sku. Never assume all electrodes within a broad AWS class "
                "(e.g., E71T-GS / E71T-11 / E6013) share identical polarity or operating limits — verify the spool datasheet.",
                classification=SafetyClassification.RED,
            )
        if sku not in _VERIFIED_WELD_SKUS:
            return self.reject(
                f"UNKNOWN CONSUMABLE SKU '{sku}': Not found in verified local OEM datasheet registry. "
                "Refusing to guess polarity or amperage. Import or inspect the manufacturer's product datasheet.",
                classification=SafetyClassification.RED,
            )

        spec = _VERIFIED_WELD_SKUS[sku]
        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.AMBER,
            inputs_normalized={"consumable_sku": sku, "is_load_bearing_structural": False},
            outputs=dict(spec),
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=[spec["notes"], "Non-structural repair reference ONLY."],
            citations=[_WELD_CITATION],
            uncertainty_class=UncertaintyClass.MANUFACTURER_SPEC,
        )


class RiggingLoadCalculator(BaseCalculator):
    """Domain 20 — Conservative rigging WLL, sling-angle & pulley check.

    Explicitly separates rope efficiency, dynamic load factor, hardware WLL, and anchorage rating.
    NEVER approves an improvised lift based solely on theoretical pulley mechanical advantage!
    """

    metadata = CalculatorMetadata(
        tool_id="rigging_load_calculator",
        version="1.0.0",
        domain_id="D20",
        title="Conservative Rigging Load, Sling-Angle & Anchor Rating Checker",
        source_equations=[
            "Effective_Load_kg = Load_Mass_kg * Dynamic_Factor",
            "Per_Leg_Tension_kg = (Effective_Load_kg / N_Active_Legs) / sin(Sling_Angle_deg)",
            "Actual_Pull_Force_kg = Effective_Load_kg / (Theoretical_MA * Pulley_Efficiency^N_Sheaves)",
            "Anchor_Load_kg = Effective_Load_kg + Actual_Pull_Force_kg (conservative worst-case redirect)",
        ],
        operating_limits=[
            "Load mass: 1..50000 kg",
            "Sling horizontal angle: 30..90 deg (<30 deg strictly rejected due to extreme tension multiplication)",
            "Dynamic load factor: >= 1.25 (manual slow lift) to 2.0 (shock/snatch)",
            "Requires explicit rated hardware WLL AND verified anchor WLL",
        ],
        assumptions=[
            "Per-sheave friction efficiency conservatively defaults to 0.85 for plain bearing pulleys.",
            "Theoretical mechanical advantage reduces pull force ONLY — it does NOT reduce anchor load!",
        ],
        uncertainty_notes="Knots reduce rope breaking strength by 20–50%; shock loading, sharp edges, UV/chemical rope wear further derate capacity.",
        preconditions=["Verify legible WLL stamp on all shackles/slings/pulleys and inspect rope for cuts/glazing/core damage."],
        contraindications=["Lifting over personnel", "Sling angle < 30 degrees", "Approving a lift from pulley ratio without verified anchor and hardware WLL."],
        out_of_range_behavior="Hard-REJECTS missing anchor/hardware WLL, sling angle < 30 deg, or any tension exceeding WLL.",
        required_verification_measurements=["Verify actual load mass and perform low-height (<10 cm) test lift while clear of fall zone."],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        # Must explicitly provide BOTH hardware WLL and verified anchor WLL (never approve from pulley ratio alone!)
        if inputs.get("hardware_wll") is None or inputs.get("anchor_wll") is None:
            return self.reject(
                "RIGGING HARD STOP: Cannot evaluate or approve a lift from theoretical pulley ratio alone. "
                "Verified hardware_wll AND verified structural anchor_wll (with explicit units) are mandatory (Domain 20).",
                classification=SafetyClassification.BLACK,
            )

        try:
            load_kg = float(require_quantity(inputs.get("load_mass"), "load_mass", "kg", min_val=1.0, max_val=50000.0))
            hw_wll_kg = float(require_quantity(inputs.get("hardware_wll"), "hardware_wll", "kg", min_val=10.0, max_val=200000.0))
            anchor_wll_kg = float(require_quantity(inputs.get("anchor_wll"), "anchor_wll", "kg", min_val=10.0, max_val=200000.0))
        except UnitValidationError as exc:
            return self.reject(str(exc), classification=SafetyClassification.RED)

        sling_angle_deg = float(inputs.get("sling_angle_deg", 90.0))
        if sling_angle_deg < 30.0 or sling_angle_deg > 90.0:
            return self.reject(
                f"UNSAFE SLING ANGLE ({sling_angle_deg} deg): Angles below 30 deg from horizontal cause extreme sling tension "
                "multiplication and are prohibited under OSHA/ASME rigging safety rules.",
                classification=SafetyClassification.BLACK,
            )

        num_legs = int(inputs.get("num_sling_legs", 1))
        if num_legs not in (1, 2):
            return self.reject("num_sling_legs must be 1 or 2 (3+ leg slings are conservatively treated as 2 load-bearing legs).")

        dynamic_factor = float(inputs.get("dynamic_factor", 1.25))
        if dynamic_factor < 1.25 or dynamic_factor > 3.0:
            return self.reject("dynamic_factor must be between 1.25 (slow steady) and 3.0 (high shock).")

        pulley_ma = int(inputs.get("theoretical_pulley_ma", 1))
        sheaves = int(inputs.get("num_sheaves", max(0, pulley_ma - 1)))
        sheave_eff = float(inputs.get("sheave_efficiency", 0.85))
        if not (1 <= pulley_ma <= 12) or not (0.5 <= sheave_eff <= 0.98):
            return self.reject("Invalid pulley_ma (1..12) or sheave_efficiency (0.50..0.98).")

        effective_load = load_kg * dynamic_factor
        per_leg_tension = (effective_load / num_legs) / math.sin(math.radians(sling_angle_deg))
        effective_ma = pulley_ma * (sheave_eff ** sheaves)
        pull_force = effective_load / max(effective_ma, 1e-6)
        worst_case_anchor_load = effective_load + pull_force

        warnings = [
            f"Theoretical pulley MA={pulley_ma}:1 reduces to effective MA={effective_ma:.2f}:1 after sheave friction ({sheave_eff}^{sheaves}).",
            "NOTE: Mechanical advantage reduces pull force ONLY — anchor load can EXCEED static load mass (load + pull tension).",
        ]
        failed = []
        if per_leg_tension > hw_wll_kg:
            failed.append(f"Per-leg tension ({per_leg_tension:.1f} kg) EXCEEDS hardware WLL ({hw_wll_kg:.1f} kg).")
        if worst_case_anchor_load > anchor_wll_kg:
            failed.append(f"Worst-case anchor load ({worst_case_anchor_load:.1f} kg) EXCEEDS anchor WLL ({anchor_wll_kg:.1f} kg).")

        if failed:
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            cls = SafetyClassification.BLACK
            warnings.extend(failed)
        else:
            status = CalcStatus.OK
            cls = SafetyClassification.RED  # Lifting remains high-risk RED requiring physical inspection
            warnings.append("Static/dynamic check within stated WLLs; knot derating, rope condition, and edge protection still require physical inspection.")

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=cls,
            inputs_normalized={
                "load_mass_kg": load_kg,
                "dynamic_factor": dynamic_factor,
                "sling_angle_deg": sling_angle_deg,
                "num_sling_legs": num_legs,
                "hardware_wll_kg": hw_wll_kg,
                "anchor_wll_kg": anchor_wll_kg,
                "theoretical_pulley_ma": pulley_ma,
                "sheave_efficiency": sheave_eff,
            },
            outputs={
                "effective_load_kg": round(effective_load, 2),
                "per_leg_sling_tension_kg": round(per_leg_tension, 2),
                "effective_mechanical_advantage": round(effective_ma, 2),
                "estimated_pull_force_kg": round(pull_force, 2),
                "worst_case_anchor_load_kg": round(worst_case_anchor_load, 2),
                "within_stated_wll": len(failed) == 0,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[_RIGGING_CITATION],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )


class NavigationGeodesyCalculator(BaseCalculator):
    """Domain 15 — WGS84 Haversine distance, bearing, elevation travel estimate & UTM conversion."""

    metadata = CalculatorMetadata(
        tool_id="navigation_geodesy_calculator",
        version="1.0.0",
        domain_id="D15",
        title="Offline WGS84 Geodesy, Bearing, UTM Conversion & Naismith Travel Estimator",
        source_equations=[
            "Haversine great-circle distance on WGS84 mean radius R=6371.0088 km",
            "Forward initial azimuth bearing theta = atan2(sin(dLon)*cos(lat2), cos(lat1)*sin(lat2)-sin(lat1)*cos(lat2)*cos(dLon))",
            "Naismith conservative walking time: (distance_km / speed_kmh) + (elevation_gain_m / 600)",
        ],
        operating_limits=["Latitude: -80..84 deg (UTM valid band)", "Longitude: -180..180 deg", "Datum MUST be explicitly WGS84 or ETRS89"],
        assumptions=["Straight-line distance underestimates real trail/road distance by 20–60%.", "Terrain obstacles, weather, fatigue, and road closures are NOT modeled."],
        uncertainty_notes="Mixing incompatible datums (e.g., ED50 or Lisbon Datum 73 vs WGS84) causes 100–300 m horizontal positioning error in Portugal.",
        preconditions=["Confirm all input coordinates share WGS84 / ETRS89 datum."],
        contraindications=["Treating offline route estimates as proof of open/passable roads during wildfire or flood."],
        out_of_range_behavior="Rejects mixed or unsupported coordinate datums and out-of-range lat/lon.",
        required_verification_measurements=["Cross-check bearing against physical magnetic compass (applying local magnetic declination)."],
    )

    @staticmethod
    def latlon_to_utm_wgs84(lat: float, lon: float) -> dict[str, Any]:
        """Standard Transverse Mercator WGS84 -> UTM projection."""
        a = 6378137.0
        f = 1 / 298.257223563
        k0 = 0.9996
        e2 = f * (2 - f)
        ep2 = e2 / (1 - e2)

        zone = int((lon + 180) / 6) + 1
        lon0 = math.radians((zone - 1) * 6 - 180 + 3)
        lat_r = math.radians(lat)
        lon_r = math.radians(lon)

        n = a / math.sqrt(1 - e2 * math.sin(lat_r) ** 2)
        t = math.tan(lat_r) ** 2
        c = ep2 * math.cos(lat_r) ** 2
        A = math.cos(lat_r) * (lon_r - lon0)
        M = a * (
            (1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256) * lat_r
            - (3 * e2 / 8 + 3 * e2**2 / 32 + 45 * e2**3 / 1024) * math.sin(2 * lat_r)
            + (15 * e2**2 / 256 + 45 * e2**3 / 1024) * math.sin(4 * lat_r)
            - (35 * e2**3 / 3072) * math.sin(6 * lat_r)
        )

        easting = k0 * n * (A + (1 - t + c) * A**3 / 6 + (5 - 18 * t + t**2 + 72 * c - 58 * ep2) * A**5 / 120) + 500000.0
        northing = k0 * (
            M
            + n
            * math.tan(lat_r)
            * (A**2 / 2 + (5 - t + 9 * c + 4 * c**2) * A**4 / 24 + (61 - 58 * t + t**2 + 600 * c - 330 * ep2) * A**6 / 720)
        )
        hemisphere = "N" if lat >= 0 else "S"
        if lat < 0:
            northing += 10000000.0
        return {
            "utm_zone": f"{zone}{hemisphere}",
            "easting_m": round(easting, 2),
            "northing_m": round(northing, 2),
            "datum": "WGS84",
        }

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        datum_a = str(inputs.get("datum_origin", "")).strip().upper()
        datum_b = str(inputs.get("datum_destination", datum_a)).strip().upper()
        if datum_a not in ("WGS84", "ETRS89") or datum_b not in ("WGS84", "ETRS89"):
            return self.reject(
                f"DATUM MISMATCH OR UNSUPPORTED CRS (origin='{datum_a}', destination='{datum_b}'): "
                "Only WGS84 / ETRS89 coordinates are supported directly; never mix ED50, Datum 73, or unknown datums without transformation.",
                classification=SafetyClassification.RED,
            )
        if datum_a != datum_b:
            return self.reject(
                f"Incompatible coordinate systems between origin ({datum_a}) and destination ({datum_b}). Convert both to WGS84 first.",
                classification=SafetyClassification.RED,
            )

        try:
            lat1 = float(inputs["lat1"])
            lon1 = float(inputs["lon1"])
            lat2 = float(inputs["lat2"])
            lon2 = float(inputs["lon2"])
        except (KeyError, TypeError, ValueError):
            return self.reject("Must supply numeric lat1, lon1, lat2, lon2 in decimal degrees.")

        if not (-80.0 <= lat1 <= 84.0 and -80.0 <= lat2 <= 84.0 and -180.0 <= lon1 <= 180.0 and -180.0 <= lon2 <= 180.0):
            return self.reject("Coordinates out of valid WGS84/UTM bounds (lat -80..84, lon -180..180).")

        elev_gain_m = float(inputs.get("elevation_gain_m", 0.0))
        if elev_gain_m < 0.0 or elev_gain_m > 10000.0:
            return self.reject("elevation_gain_m must be between 0 and 10000 m.")

        terrain_speed_kmh = float(inputs.get("terrain_walking_speed_kmh", 3.5))
        if not (0.5 <= terrain_speed_kmh <= 8.0):
            return self.reject("terrain_walking_speed_kmh must be between 0.5 and 8.0 km/h.")

        r_km = 6371.0088
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlam = math.radians(lon2 - lon1)

        a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
        dist_km = 2 * r_km * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        y = math.sin(dlam) * math.cos(phi2)
        x = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(dlam)
        bearing_deg = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0

        est_hours = (dist_km / terrain_speed_kmh) + (elev_gain_m / 600.0)

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.OK,
            safety_classification=SafetyClassification.AMBER,
            inputs_normalized={
                "datum": datum_a,
                "origin": [lat1, lon1],
                "destination": [lat2, lon2],
                "elevation_gain_m": elev_gain_m,
                "terrain_walking_speed_kmh": terrain_speed_kmh,
            },
            outputs={
                "straight_line_distance_km": float(Decimal(str(dist_km)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)),
                "initial_true_bearing_deg": float(Decimal(str(bearing_deg)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)),
                "estimated_walking_hours_naismith": float(Decimal(str(est_hours)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
                "origin_utm": self.latlon_to_utm_wgs84(lat1, lon1),
                "destination_utm": self.latlon_to_utm_wgs84(lat2, lon2),
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=[
                "Straight-line geodesic distance ONLY — actual route distance, road passability, and wildfire/flood closures must be verified independently."
            ],
            citations=[],
            uncertainty_class=UncertaintyClass.CONDITIONAL_ESTIMATE,
        )
