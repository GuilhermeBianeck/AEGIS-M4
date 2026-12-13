"""Domain 01 / 07 — Deterministic Micromort & Actuarial Mortality Risk Calculator (Law 3).

Provides deterministic Fermi/actuarial mortality risk quantification in micromorts
(1 micromort = 1-in-1,000,000 acute probability of death), grounded on:
  - U.S. Social Security Administration (SSA) Period Life Table
  - Eurostat / INE Portugal & EU-27 Complete Period Life Tables
  - IBGE Brazil Complete Mortality Tables (Tábuas Completas de Mortalidade)
  - WHO Global Health Observatory Life Tables
  - ICRP Publication 103 Nominal Radiation Fatal Cancer Risk (5.0% / Sv = 50 micromorts / mSv)
  - NHTSA & European Commission CARE Road Fatality Rates per Billion Vehicle-km
  - Ronald A. Howard (1980) & David Spiegelhalter (2012) Micromort Decision Analysis
"""

from __future__ import annotations

import math
from typing import Any

from edge_runtime.calculators.registry import BaseCalculator, UnitValidationError, require_quantity
from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata, ParameterSpec
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.safety.models import SafetyClassification

# Actuarial knots: age -> (q_male_annual, e_male_years, q_female_annual, e_female_years)
# q(x) = probability of dying between exact age x and x+1.
ACTUARIAL_LIFE_TABLE_KNOTS: dict[str, dict[int, tuple[float, float, float, float]]] = {
    "PT_EU": {
        # Eurostat / INE Portugal & EU-27 Period Life Table reference knots
        0: (0.00280, 78.4, 0.00230, 84.1),
        1: (0.00022, 77.6, 0.00018, 83.3),
        5: (0.00010, 73.7, 0.00008, 79.4),
        10: (0.00009, 68.7, 0.00007, 74.4),
        15: (0.00021, 63.8, 0.00011, 69.4),
        20: (0.00048, 58.9, 0.00018, 64.5),
        25: (0.00056, 54.0, 0.00021, 59.5),
        30: (0.00068, 49.2, 0.00029, 54.6),
        35: (0.00092, 44.3, 0.00043, 49.7),
        40: (0.00138, 39.6, 0.00068, 44.8),
        45: (0.00225, 34.9, 0.00112, 40.0),
        50: (0.00375, 30.3, 0.00178, 35.2),
        55: (0.00610, 25.9, 0.00275, 30.6),
        60: (0.00945, 21.8, 0.00420, 26.0),
        65: (0.01420, 17.9, 0.00655, 21.6),
        70: (0.02180, 14.2, 0.01080, 17.4),
        75: (0.03540, 10.9, 0.01950, 13.4),
        80: (0.06150, 8.0, 0.03850, 9.8),
        85: (0.11200, 5.5, 0.07900, 6.8),
        90: (0.19800, 3.7, 0.15600, 4.4),
        95: (0.31500, 2.5, 0.27200, 2.9),
        100: (0.45500, 1.8, 0.41500, 2.0),
    },
    "US": {
        # U.S. Social Security Administration (SSA) Period Life Table knots
        0: (0.00611, 74.8, 0.00509, 80.2),
        1: (0.00043, 74.2, 0.00035, 79.6),
        5: (0.00018, 70.3, 0.00014, 75.7),
        10: (0.00015, 65.4, 0.00012, 70.7),
        15: (0.00055, 60.5, 0.00026, 65.8),
        20: (0.00126, 55.7, 0.00048, 60.9),
        25: (0.00168, 51.1, 0.00067, 56.1),
        30: (0.00202, 46.5, 0.00092, 51.3),
        35: (0.00245, 42.0, 0.00123, 46.5),
        40: (0.00302, 37.5, 0.00162, 41.8),
        45: (0.00389, 33.1, 0.00222, 37.2),
        50: (0.00542, 28.8, 0.00324, 32.6),
        55: (0.00816, 24.7, 0.00492, 28.2),
        60: (0.01235, 20.8, 0.00738, 24.0),
        65: (0.01762, 17.2, 0.01068, 20.0),
        70: (0.02540, 13.8, 0.01630, 16.1),
        75: (0.03910, 10.7, 0.02680, 12.6),
        80: (0.06380, 7.9, 0.04650, 9.4),
        85: (0.10950, 5.6, 0.08480, 6.6),
        90: (0.18650, 3.8, 0.15300, 4.5),
        95: (0.29600, 2.6, 0.25800, 3.0),
        100: (0.43000, 1.9, 0.39200, 2.1),
    },
    "BR": {
        # IBGE Tábua Completa de Mortalidade (Brazil) reference knots
        0: (0.01280, 73.1, 0.01060, 79.7),
        1: (0.00075, 73.0, 0.00063, 79.5),
        5: (0.00028, 69.2, 0.00022, 75.7),
        10: (0.00026, 64.3, 0.00019, 70.8),
        15: (0.00105, 59.4, 0.00036, 65.9),
        20: (0.00215, 54.8, 0.00055, 61.0),
        25: (0.00228, 50.4, 0.00064, 56.2),
        30: (0.00235, 46.0, 0.00080, 51.4),
        35: (0.00268, 41.5, 0.00108, 46.6),
        40: (0.00338, 37.1, 0.00155, 41.9),
        45: (0.00458, 32.8, 0.00228, 37.2),
        50: (0.00650, 28.6, 0.00342, 32.7),
        55: (0.00945, 24.6, 0.00515, 28.3),
        60: (0.01385, 20.8, 0.00782, 24.1),
        65: (0.02010, 17.3, 0.01190, 20.1),
        70: (0.02950, 14.1, 0.01850, 16.4),
        75: (0.04420, 11.2, 0.02980, 12.9),
        80: (0.06850, 8.6, 0.04950, 9.9),
        85: (0.11100, 6.3, 0.08550, 7.2),
        90: (0.18100, 4.5, 0.14800, 5.1),
        95: (0.28500, 3.1, 0.24800, 3.5),
        100: (0.41500, 2.2, 0.38000, 2.4),
    },
    "WHO": {
        # WHO Global Average Period Life Table reference knots
        0: (0.02850, 70.8, 0.02420, 76.0),
        1: (0.00320, 71.9, 0.00290, 76.9),
        5: (0.00085, 68.5, 0.00075, 73.5),
        10: (0.00062, 63.8, 0.00050, 68.7),
        15: (0.00098, 59.0, 0.00068, 63.9),
        20: (0.00148, 54.3, 0.00092, 59.1),
        25: (0.00168, 49.7, 0.00108, 54.4),
        30: (0.00192, 45.1, 0.00128, 49.7),
        35: (0.00238, 40.5, 0.00158, 45.0),
        40: (0.00315, 36.0, 0.00205, 40.4),
        45: (0.00442, 31.7, 0.00282, 35.8),
        50: (0.00648, 27.4, 0.00408, 31.4),
        55: (0.00965, 23.4, 0.00605, 27.0),
        60: (0.01450, 19.6, 0.00920, 22.9),
        65: (0.02190, 16.1, 0.01440, 19.0),
        70: (0.03350, 12.9, 0.02320, 15.4),
        75: (0.05180, 10.0, 0.03820, 12.1),
        80: (0.08150, 7.5, 0.06420, 9.1),
        85: (0.13100, 5.4, 0.10900, 6.6),
        90: (0.20900, 3.8, 0.18300, 4.6),
        95: (0.32200, 2.6, 0.29200, 3.1),
        100: (0.46000, 1.8, 0.43000, 2.1),
    },
}

# Calibrated hazard benchmarks: key -> (micromorts_per_unit, unit_label, description, source_citation)
SURVIVAL_MICROMORT_BENCHMARKS: dict[str, tuple[float, str, str, str]] = {
    "car_travel_eu_km": (
        0.0042,
        "km",
        "Passenger car travel in EU/Portugal (~4.2 deaths per billion passenger-km)",
        "European Commission CARE Road Safety Database",
    ),
    "car_travel_us_km": (
        0.0080,
        "km",
        "Passenger vehicle travel in U.S. (~1.28 deaths per 100M vehicle-miles)",
        "NHTSA Traffic Safety Facts 2024",
    ),
    "motorcycle_km": (
        0.0950,
        "km",
        "Motorcycle travel (~95 micromorts per 1,000 km)",
        "NHTSA / CARE Motorcycle Fatality Rate",
    ),
    "bicycle_km": (
        0.0240,
        "km",
        "Road cycling (~24 micromorts per 1,000 km)",
        "Spiegelhalter (2012) / UK Department for Transport",
    ),
    "walking_km": (
        0.0350,
        "km",
        "Pedestrian road walking (~35 micromorts per 1,000 km)",
        "Spiegelhalter (2012) / UK DfT",
    ),
    "commercial_flight": (
        1.0,
        "flight",
        "Commercial jetliner flight segment",
        "IATA / Aviation Safety Statistical Summary",
    ),
    "radiation_msv": (
        50.0,
        "mSv",
        "Whole-body ionizing radiation effective dose (ICRP LNT nominal fatal cancer risk: 5% per Sv = 50 micromorts/mSv)",
        "ICRP Publication 103 (2007), Table 1",
    ),
    "chest_xray": (
        1.0,
        "scan",
        "Standard PA chest radiograph (~0.02 mSv effective dose)",
        "ICRP Pub 103 / ACR Dose Reference",
    ),
    "abdominal_ct": (
        400.0,
        "scan",
        "Abdominal/pelvic CT scan (~8 mSv effective dose)",
        "ICRP Pub 103 / ACR Dose Reference",
    ),
    "general_anesthesia_elective": (
        10.0,
        "procedure",
        "Modern elective general anesthesia (ASA I–II hospital setting)",
        "Royal College of Anaesthetists / Spiegelhalter (2012)",
    ),
    "general_anesthesia_emergency": (
        180.0,
        "procedure",
        "Emergency trauma/acute surgical general anesthesia",
        "NCEPOD / RCoA Perioperative Mortality Audit",
    ),
    "childbirth_hospital": (
        120.0,
        "delivery",
        "Childbirth with full hospital obstetric & blood-bank backup (~12/100,000 live births)",
        "WHO / Eurostat Maternal Mortality Statistics",
    ),
    "childbirth_austere_no_surgery": (
        2100.0,
        "delivery",
        "Childbirth in austere grid-down setting without surgical C-section or blood transfusion capability",
        "WHO IMPAC / Austere Maternal Mortality Epidemiology",
    ),
    "untreated_cholera_dysentery_severe": (
        350000.0,
        "episode",
        "Severe secretory cholera/dysentery dehydration WITHOUT Oral Rehydration Solution (ORS) or IV fluids (CFR 25–50%)",
        "WHO Guidelines for Cholera & Acute Diarrhoeal Disease",
    ),
    "ors_treated_cholera_dysentery": (
        8000.0,
        "episode",
        "Cholera/severe watery diarrhea promptly treated with WHO reduced-osmolarity ORS + zinc (CFR < 1%)",
        "WHO Cholera Fact Sheet & Pocket Book",
    ),
    "untreated_ flood_water_drinking_week": (
        1500.0,
        "week",
        "Drinking unboiled, unchlorinated post-flood surface/well water for 1 week",
        "WHO Drinking-Water Quality / Field Sanitation Epidemiology",
    ),
    "indoor_generator_co_hour": (
        150000.0,
        "hour",
        "Operating a gasoline generator indoors, in a basement, or attached garage (lethal CO buildup within minutes)",
        "CDC / CPSC Carbon Monoxide Generator Fatality Reports",
    ),
    "scuba_dive": (
        5.0,
        "dive",
        "Recreational compressed-air scuba dive",
        "Divers Alert Network (DAN) Annual Fatality Report",
    ),
    "skydive_jump": (
        8.0,
        "jump",
        "Sport parachute jump",
        "USPA / BPA Skydiving Safety Statistics",
    ),
    "exposed_ridge_thunderstorm": (
        25.0,
        "storm",
        "Remaining exposed on an open mountain ridge or boat deck during an active lightning thunderstorm",
        "U.S. National Weather Service / Wilderness Medical Society",
    ),
    "mount_everest_ascent": (
        37932.0,
        "ascent",
        "Himalayan 8,000m expedition ascent of Mt. Everest",
        "Himalayan Database / Firth et al. BMJ (2008)",
    ),
}


def interpolate_life_table(region: str, age_years: float) -> tuple[float, float, float, float]:
    """Gompertz log-linear interpolation of (q_male, e_male, q_female, e_female) for any age 0..110."""
    reg = region.upper() if region.upper() in ACTUARIAL_LIFE_TABLE_KNOTS else "PT_EU"
    table = ACTUARIAL_LIFE_TABLE_KNOTS[reg]
    ages = sorted(table.keys())
    clamped_age = max(0.0, min(110.0, age_years))

    if clamped_age <= ages[0]:
        return table[ages[0]]
    if clamped_age >= ages[-1]:
        qm, em, qf, ef = table[ages[-1]]
        extra = clamped_age - ages[-1]
        # Above 100, annual mortality grows ~7.5%/yr capped at 0.65
        qm_ext = min(0.65, qm * (1.075**extra))
        qf_ext = min(0.65, qf * (1.075**extra))
        em_ext = max(0.9, em * (0.93**extra))
        ef_ext = max(0.9, ef * (0.93**extra))
        return qm_ext, round(em_ext, 2), qf_ext, round(ef_ext, 2)

    lo = ages[0]
    hi = ages[-1]
    for idx in range(len(ages) - 1):
        if ages[idx] <= clamped_age <= ages[idx + 1]:
            lo, hi = ages[idx], ages[idx + 1]
            break
    if lo == hi:
        return table[lo]

    frac = (clamped_age - lo) / (hi - lo)
    qm0, em0, qf0, ef0 = table[lo]
    qm1, em1, qf1, ef1 = table[hi]
    # Log-linear (Gompertz) interpolation on q(x), linear on life expectancy e(x)
    qm = math.exp(math.log(qm0) + frac * (math.log(qm1) - math.log(qm0)))
    qf = math.exp(math.log(qf0) + frac * (math.log(qf1) - math.log(qf0)))
    em = em0 + frac * (em1 - em0)
    ef = ef0 + frac * (ef1 - ef0)
    return qm, round(em, 2), qf, round(ef, 2)


def build_micromort_reference_articles() -> list[dict[str, str]]:
    """Generate searchable plain-text reference articles for `aegis_mega_encyclopedia.db`."""
    articles: list[dict[str, str]] = []

    region_titles = {
        "PT_EU": ("Portugal & European Union (Eurostat / INE)", "https://ec.europa.eu/eurostat/"),
        "BR": ("Brazil (IBGE Tábuas Completas de Mortalidade)", "https://www.ibge.gov.br/"),
        "WHO": ("Global Baseline (World Health Organization Life Tables)", "https://www.who.int/data/gho"),
    }
    for reg_code, (reg_label, reg_url) in region_titles.items():
        lines = [
            f"Actuarial Period Life Table in Micromorts — {reg_label}",
            "1 micromort = 1-in-1,000,000 acute probability of death.",
            "Micromorts/year = q(x) * 1,000,000; Micromorts/day = Micromorts/year / 365.25.",
            "",
        ]
        for age in range(0, 101):
            qm, em, qf, ef = interpolate_life_table(reg_code, float(age))
            lines.append(
                f"Age {age}: Male {qm:.6f}/yr ({qm*1e6:,.0f} micromorts/yr, {qm*1e6/365.25:,.1f} micromorts/day, "
                f"life expectancy {em:.1f} yrs) | Female {qf:.6f}/yr ({qf*1e6:,.0f} micromorts/yr, "
                f"{qf*1e6/365.25:,.1f} micromorts/day, life expectancy {ef:.1f} yrs)"
            )
        articles.append(
            {
                "title": f"Actuarial Life Table in Micromorts per Year and Day — {reg_label}",
                "url": reg_url,
                "author": "Eurostat / INE / IBGE / WHO Official Statistics",
                "body": "\n".join(lines),
            }
        )

    bench_lines = [
        "Survival, Medical, Radiation & Transport Micromort Reference Table (Howard 1980; Spiegelhalter 2012; ICRP 103; WHO)",
        "Definition: 1 micromort = 1 x 10^-6 (one-in-a-million) acute probability of fatal outcome.",
        "Use micromorts to compare acute survival trade-offs objectively during infrastructure collapse (e.g. evacuation driving risk vs shelter-in-place hazard, ORS rehydration benefit, radiation shelter attenuation).",
        "",
    ]
    for key, (mm, unit, desc, src) in SURVIVAL_MICROMORT_BENCHMARKS.items():
        bench_lines.append(f"• {key}: {mm:,.4g} micromorts per {unit} — {desc} [Source: {src}]")
    bench_lines.extend(
        [
            "",
            "Radiation Micromort Rule of Thumb (ICRP Publication 103):",
            "• Nominal fatal cancer risk coefficient = 5.0% per Sievert (Sv) = 0.005% per mSv = 50 micromorts per mSv.",
            "• Example: Reducing fallout dose from 200 mSv to 20 mSv inside an earth-bermed trench shelter (PF=10, Cresson Kearny ORNL-5037) saves 180 mSv * 50 = 9,000 micromorts of lifetime fatal cancer risk and prevents deterministic acute radiation sickness.",
            "",
            "Fermi Expected Life-Time Lost Equation:",
            "• Expected days of life lost = (Added Micromorts / 1,000,000) * Remaining_Life_Expectancy_Years * 365.25.",
            "• Equivalent days of normal baseline aging risk = Added Micromorts / Baseline_Daily_Micromorts(age, sex).",
        ]
    )
    articles.append(
        {
            "title": "Micromort Risk Comparison Table: Medical, Radiation, Transport & Austere Survival Hazards",
            "url": "aegis://references/micromort-benchmarks",
            "author": "AEGIS Actuarial & Survival Risk Reference (ICRP / WHO / NHTSA / Spiegelhalter)",
            "body": "\n".join(bench_lines),
        }
    )
    return articles


class MicromortMortalityRiskCalculator(BaseCalculator):
    """Deterministic Calculator #32: Micromort & Actuarial Mortality Risk Estimator."""

    metadata = CalculatorMetadata(
        tool_id="micromort_mortality_risk_calculator",
        version="1.0.0",
        domain_id="D07",
        title="Micromort & Actuarial Mortality Risk Calculator (Life Tables + Hazard Trade-Offs)",
        source_equations=[
            "Micromorts = P(acute_death) * 1,000,000  (Howard 1980, 1 micromort = 10^-6 death probability)",
            "Baseline_Micromorts_Day(age, sex) = (q_annual(age, sex) * 1,000,000) / 365.25",
            "Equivalent_Baseline_Days = Scenario_Micromorts / Baseline_Micromorts_Day(age, sex)",
            "Expected_Life_Days_Lost = (Scenario_Micromorts / 1,000,000) * e(age, sex) * 365.25",
            "Radiation_Micromorts = Dose_mSv * 50.0  (ICRP Pub 103 nominal fatal cancer risk: 5.0% / Sv)",
        ],
        operating_limits=[
            "Age: 0 to 110 years",
            "Added micromorts: 0 to 1,000,000 micromorts (P = 0.0 to 1.0)",
            "ICRP 50 micromorts/mSv linear model applies strictly to stochastic doses < 100–200 mSv; >= 500 mSv triggers deterministic Acute Radiation Syndrome (ARS) warnings",
        ],
        assumptions=[
            "Period life tables reflect population-average baseline mortality q(x) without acute disaster multipliers",
            "Micromorts measure acute or attributable mortality risk and do not capture non-fatal disability (DALYs/QALYs)",
        ],
        uncertainty_notes="Population actuarial averages carry ±15–40% individual variance depending on comorbidities and austere trauma access.",
        preconditions=[
            "Specify patient/person age with explicit time unit (e.g. '35 years')",
            "Provide either a calibrated hazard_key + exposure_quantity, radiation_dose (mSv), travel_distance (km/mi), or explicit added_micromorts",
        ],
        contraindications=[
            "NEVER use population micromort averages to justify indoor generator operation, unisolated high-voltage work, or skipping immediate hemorrhage control",
        ],
        out_of_range_behavior="Rejects ages outside [0, 110] years, negative exposures, or probabilities > 1.0.",
        required_verification_measurements=[
            "Confirm actual patient age, exposure duration/distance/dose, and whether clinical/evacuation alternatives reduce net micromorts",
        ],
        parameters=[
            ParameterSpec(
                name="age",
                expected_dimension="time",
                allowed_units=["year", "years", "yr"],
                min_value=0.0,
                max_value=110.0,
                required=True,
                description="Person's age with explicit unit (e.g. {'value': 38, 'unit': 'years'}).",
            ),
            ParameterSpec(
                name="sex",
                expected_dimension="categorical",
                allowed_units=["male", "female", "average"],
                required=False,
                description="Biological sex for actuarial life table ('male', 'female', or 'average').",
            ),
            ParameterSpec(
                name="region",
                expected_dimension="categorical",
                allowed_units=["PT_EU", "US", "BR", "WHO"],
                required=False,
                description="Actuarial life table region ('PT_EU', 'US', 'BR', or 'WHO').",
            ),
        ],
    )

    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        try:
            age_yr = float(require_quantity(inputs.get("age"), "age", "year", min_val=0.0, max_val=110.0))
        except UnitValidationError as exc:
            return self.reject(str(exc), classification=SafetyClassification.AMBER)

        sex = str(inputs.get("sex", "average")).strip().lower()
        if sex not in ("male", "female", "average"):
            return self.reject(f"Unsupported sex='{sex}'. Use 'male', 'female', or 'average'.", SafetyClassification.AMBER)

        region = str(inputs.get("region", "PT_EU")).strip().upper()
        if region not in ACTUARIAL_LIFE_TABLE_KNOTS:
            return self.reject(
                f"Unsupported actuarial region='{region}'. Allowed: {sorted(ACTUARIAL_LIFE_TABLE_KNOTS.keys())}.",
                SafetyClassification.AMBER,
            )

        qm, em, qf, ef = interpolate_life_table(region, age_yr)
        if sex == "male":
            q_annual, life_exp = qm, em
        elif sex == "female":
            q_annual, life_exp = qf, ef
        else:
            q_annual, life_exp = 0.5 * (qm + qf), 0.5 * (em + ef)

        base_mm_year = q_annual * 1_000_000.0
        base_mm_day = base_mm_year / 365.25

        # Determine scenario added micromorts from calibrated hazard, radiation dose, distance, or direct input
        added_mm = 0.0
        hazard_desc = "Baseline actuarial mortality lookup only (0 added acute micromorts)"
        hazard_source = f"Actuarial Period Life Table ({region})"
        warnings: list[str] = []

        if inputs.get("radiation_dose") is not None:
            try:
                dose_msv = float(require_quantity(inputs["radiation_dose"], "radiation_dose", "millisievert", min_val=0.0, max_val=20000.0))
            except UnitValidationError as exc:
                return self.reject(str(exc), SafetyClassification.RED)
            added_mm = min(1_000_000.0, dose_msv * 50.0)
            hazard_desc = f"Ionizing radiation exposure ({dose_msv:.3g} mSv * 50 micromorts/mSv ICRP Pub 103)"
            hazard_source = "ICRP Publication 103 (2007)"
            if dose_msv >= 500.0:
                warnings.append(
                    "DETERMINISTIC ARS THRESHOLD EXCEEDED (>= 500 mSv): Acute Radiation Syndrome hematopoetic/GI mortality applies beyond linear cancer micromorts!"
                )
        elif inputs.get("travel_distance") is not None:
            try:
                dist_km = float(require_quantity(inputs["travel_distance"], "travel_distance", "kilometer", min_val=0.0, max_val=100000.0))
            except UnitValidationError as exc:
                return self.reject(str(exc), SafetyClassification.AMBER)
            mode = str(inputs.get("hazard_key") or ("car_travel_us_km" if region == "US" else "car_travel_eu_km")).strip()
            if mode not in SURVIVAL_MICROMORT_BENCHMARKS:
                return self.reject(f"Unknown transport hazard_key='{mode}'.", SafetyClassification.AMBER)
            mm_per_u, u_lbl, desc, src = SURVIVAL_MICROMORT_BENCHMARKS[mode]
            added_mm = min(1_000_000.0, dist_km * mm_per_u)
            hazard_desc = f"{desc} ({dist_km:.2f} km)"
            hazard_source = src
        elif inputs.get("hazard_key") is not None:
            hkey = str(inputs["hazard_key"]).strip()
            if hkey not in SURVIVAL_MICROMORT_BENCHMARKS:
                return self.reject(
                    f"Unknown hazard_key='{hkey}'. Valid keys include: {', '.join(sorted(SURVIVAL_MICROMORT_BENCHMARKS.keys())[:10])}...",
                    SafetyClassification.AMBER,
                )
            mm_per_u, u_lbl, desc, src = SURVIVAL_MICROMORT_BENCHMARKS[hkey]
            raw_mult = inputs.get("exposure_units", {"value": 1.0, "unit": "dimensionless"})
            try:
                mult = float(require_quantity(raw_mult, "exposure_units", "dimensionless", min_val=0.0, max_val=100000.0))
            except UnitValidationError as exc:
                return self.reject(str(exc), SafetyClassification.AMBER)
            added_mm = min(1_000_000.0, mm_per_u * mult)
            hazard_desc = f"{desc} ({mult:.3g} {u_lbl})"
            hazard_source = src
            if hkey == "indoor_generator_co_hour" and mult > 0:
                warnings.append("STOP / BLACK HAZARD: NEVER run any fuel-burning generator indoors, in a basement, or near openings!")
        elif inputs.get("added_micromorts") is not None:
            try:
                added_mm = float(require_quantity(inputs["added_micromorts"], "added_micromorts", "dimensionless", min_val=0.0, max_val=1_000_000.0))
            except UnitValidationError as exc:
                return self.reject(str(exc), SafetyClassification.AMBER)
            hazard_desc = f"User-specified acute hazard ({added_mm:,.1f} micromorts)"
        elif inputs.get("event_probability") is not None:
            try:
                prob = float(require_quantity(inputs["event_probability"], "event_probability", "dimensionless", min_val=0.0, max_val=1.0))
            except UnitValidationError as exc:
                return self.reject(str(exc), SafetyClassification.AMBER)
            added_mm = prob * 1_000_000.0
            hazard_desc = f"Direct fatality probability P={prob:.6g} ({added_mm:,.1f} micromorts)"

        p_event = min(1.0, added_mm / 1_000_000.0)
        equiv_baseline_days = added_mm / base_mm_day if base_mm_day > 0 else 0.0
        expected_days_lost = p_event * life_exp * 365.25
        equiv_car_eu_km = added_mm / 0.0042

        if added_mm >= 50000.0 or inputs.get("hazard_key") == "indoor_generator_co_hour":
            safety = SafetyClassification.BLACK if inputs.get("hazard_key") == "indoor_generator_co_hour" else SafetyClassification.RED
            status = CalcStatus.WARNING_OUT_OF_LIMITS
            warnings.append(
                f"EXTREME MORTALITY RISK ({added_mm:,.0f} micromorts = {p_event*100:.2f}% acute fatality risk). Choose lower-micromort protective alternative immediately."
            )
        elif added_mm >= 1000.0:
            safety = SafetyClassification.RED
            status = CalcStatus.OK
            warnings.append(f"High acute risk ({added_mm:,.0f} micromorts = 1-in-{max(1, int(round(1e6/added_mm))):,}). Require strict hazard controls.")
        elif added_mm >= 50.0:
            safety = SafetyClassification.AMBER
            status = CalcStatus.OK
        else:
            safety = SafetyClassification.GREEN
            status = CalcStatus.OK

        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=status,
            safety_classification=safety,
            inputs_normalized={
                "age_years": round(age_yr, 2),
                "sex": sex,
                "region": region,
                "scenario_description": hazard_desc,
            },
            outputs={
                "baseline_annual_mortality_probability": round(q_annual, 6),
                "baseline_micromorts_per_year": round(base_mm_year, 1),
                "baseline_micromorts_per_day": round(base_mm_day, 2),
                "remaining_life_expectancy_years": round(life_exp, 2),
                "scenario_added_micromorts": round(added_mm, 2),
                "scenario_acute_fatality_probability_pct": round(p_event * 100.0, 5),
                "scenario_acute_survival_probability_pct": round((1.0 - p_event) * 100.0, 5),
                "equivalent_days_of_baseline_age_risk": round(equiv_baseline_days, 2),
                "expected_life_days_lost_fermi": round(expected_days_lost, 3),
                "equivalent_eu_car_driving_km": round(equiv_car_eu_km, 1),
                "equivalent_chest_xrays": round(added_mm, 1),
                "benchmark_source": hazard_source,
            },
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings,
            citations=[
                Citation(
                    doc_id="STAT-ACTUARIAL-MICROMORT-2026",
                    title="Actuarial Period Life Tables (SSA / Eurostat INE / IBGE / WHO) & ICRP Pub 103 Micromort Reference",
                    section_or_page="Period Life Tables q(x) & Howard/Spiegelhalter Micromort Benchmarks",
                    edition_or_revision="2024–2026 Official Statistical Compilation",
                    published_at="2025-01-01",
                    applicability_conditions=["Population baseline mortality & Fermi acute risk comparison"],
                    limitations=["Does not replace individual clinical triage or deterministic engineering safety interlocks"],
                    verification_status=VerificationStatus.VERIFIED,
                    uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
                )
            ],
            uncertainty_class=UncertaintyClass.DERIVED_CALCULATION,
        )
