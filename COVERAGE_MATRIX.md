# AEGIS-M4 Survival Coverage Matrix

- **Schema Version:** `1.0.0`
- **Phase Assessed:** `Phase 1`
- **Total Domains Audited:** `24 / 24`

> [!IMPORTANT]
> Having an entry for all 24 domains does **NOT** imply full survival coverage. Gaps, restrictions, and unverified areas are reported explicitly below.

## Status Distribution

| Coverage Status | Count |
|---|---:|
| `VERIFIED` | 0 |
| `VERIFIED WITH RESTRICTIONS` | 12 |
| `REFERENCE ONLY` | 2 |
| `PARTIALLY COVERED` | 10 |
| `UNVERIFIED` | 0 |
| `NOT SUPPORTED` | 0 |

## Domain-by-Domain Audit

| Domain | Name | Safety | Status | Deterministic Tools | Key Known Limitations |
|---|---|---|---|---|---|
| `D01` | Immediate Emergency Response & Incident Management | `RED` | `VERIFIED WITH RESTRICTIONS` | `SafetyTriageEngine`, `EmergencyFallbackEngine` | Offline system cannot receive live ANEPC civil-protection broadcasts or dispatch 112. |
| `D02` | Water Acquisition, Treatment & Sanitation | `RED` | `VERIFIED WITH RESTRICTIONS` | `water_supply_planner`, `water_treatment_safety_check` | Cannot confirm potability without physical/laboratory testing; chemical/fuel contamination requires alternate source. |
| `D03` | Shelter, Construction & Thermal Survival | `RED` | `PARTIALLY COVERED` | `SafetyTriageEngine` | No structural engineering FEA calculator; structural stabilization cannot be approved from photos. |
| `D04` | Food Procurement, Nutrition & Resource Planning | `AMBER` | `PARTIALLY COVERED` | `InventoryManager` | Population caloric estimates are not individualized clinical nutrition plans. |
| `D05` | Food Preservation & Microbiological Safety | `RED` | `VERIFIED WITH RESTRICTIONS` | `food_preservation_validator` | Only explicitly validated USDA/NCHFP recipes in local database are supported; all unlisted recipes are rejected. |
| `D06` | Agriculture, Soil & Long-Term Food Production | `GREEN` | `REFERENCE ONLY` | None | Full Portuguese/EU crop calendars and soil testing tables pending Phase 2 corpus pack. |
| `D07` | Medical First Aid & Austere Health Reference | `RED` | `VERIFIED WITH RESTRICTIONS` | `clinical_reference_gate`, `EmergencyFallbackEngine` | Does not perform autonomous diagnosis, prescribing, or invasive clinical procedure guidance. |
| `D08` | Medication, Dental & Veterinary Reference | `RED` | `VERIFIED WITH RESTRICTIONS` | `clinical_reference_gate` | Absence of an interaction in local database does NOT establish safety; professional consultation required. |
| `D09` | Energy Generation, Storage & Electrical Systems | `RED` | `VERIFIED WITH RESTRICTIONS` | `pv_cold_voc_calculator`, `cable_voltage_drop_calculator`, `battery_runtime_calculator` | Calculations do not replace local RTIEBT/IEC inspection or breaker short-circuit coordination studies. |
| `D10` | Electronics & Semiconductor Repair | `RED` | `VERIFIED WITH RESTRICTIONS` | `SubstitutionVerifier`, `FaultTreeEngine` | Requires verified OEM datasheet specs for both original and candidate parts; SMD database expanded in Phase 2. |
| `D11` | Welding, Metalworking & Mechanical Fabrication | `AMBER` | `VERIFIED WITH RESTRICTIONS` | `welding_parameter_lookup` | Load-bearing structural welds require qualified WPS, certified material grade, and NDT inspection. |
| `D12` | Engines, Fuel Systems & Vehicle Diagnostics | `RED` | `PARTIALLY COVERED` | `SafetyTriageEngine` | EV traction battery/inverter repair is strictly restricted; vehicle-specific OEM manuals require user import. |
| `D13` | Pumps, Hydraulics & Mechanical Power | `RED` | `VERIFIED WITH RESTRICTIONS` | `FaultTreeEngine` | Pump head-loss curve lookup expanded in Phase 2. |
| `D14` | Refrigeration, HVAC & Cold Chain | `RED` | `PARTIALLY COVERED` | `SubstitutionVerifier` | EU F-Gas handling requires certified technician; full P-T charts expanded in Phase 2. |
| `D15` | Navigation, Geography & Offline Mapping | `AMBER` | `PARTIALLY COVERED` | `navigation_geodesy_calculator` | Offline maps cannot confirm live road closures, bridges, or wildfire fronts. |
| `D16` | Offline Communications & Radio | `AMBER` | `PARTIALLY COVERED` | `SafetyTriageEngine` | Cannot verify radio line-of-sight or guarantee reception by emergency services. |
| `D17` | Wilderness Survival & Environmental Exposure | `RED` | `PARTIALLY COVERED` | `SafetyTriageEngine` | Never confirms edibility of wild fungi or plants from images or descriptions. |
| `D18` | Fire Safety, Smoke & Hazardous Environments | `RED` | `VERIFIED WITH RESTRICTIONS` | `SafetyTriageEngine`, `EmergencyFallbackEngine` | Does not provide hazardous-material entry or improvised chemical neutralization procedures. |
| `D19` | Materials, Chemistry & Low-Resource Manufacturing | `RED` | `PARTIALLY COVERED` | `SafetyTriageEngine`, `SubstitutionVerifier` | Improvised hazardous chemical synthesis, fuel gasification, and pressure vessels are blocked. |
| `D20` | Rigging, Lifting, Knots & Structural Mechanics | `RED` | `VERIFIED WITH RESTRICTIONS` | `rigging_load_calculator` | Improvised lifting/rigging over personnel is prohibited; theoretical pulley ratio never certifies an anchor. |
| `D21` | Human Factors, Psychology & Group Coordination | `GREEN` | `PARTIALLY COVERED` | `EmergencyDecisionEngine` | Not a substitute for clinical psychiatric or trauma care. |
| `D22` | Logistics, Inventory & Long-Term Planning | `GREEN` | `VERIFIED WITH RESTRICTIONS` | `InventoryManager`, `water_supply_planner` | Forecasts assume user-entered quantities are current and consumption rates are constant unless updated. |
| `D23` | Digital Resilience, Cybersecurity & Information Preservation | `AMBER` | `PARTIALLY COVERED` | `StorageManager` | Lost user encryption passphrase cannot be recovered offline without backup. |
| `D24` | Community Infrastructure & Recovery | `GREEN` | `REFERENCE ONLY` | None | Multi-household sync and community templates expanded in Phase 4. |

## Explicit Unresolved Coverage Gaps

- **D03 — Shelter, Construction & Thermal Survival** (`PARTIALLY COVERED`): No structural engineering FEA calculator; structural stabilization cannot be approved from photos.
- **D04 — Food Procurement, Nutrition & Resource Planning** (`PARTIALLY COVERED`): Population caloric estimates are not individualized clinical nutrition plans.
- **D06 — Agriculture, Soil & Long-Term Food Production** (`REFERENCE ONLY`): Full Portuguese/EU crop calendars and soil testing tables pending Phase 2 corpus pack.
- **D12 — Engines, Fuel Systems & Vehicle Diagnostics** (`PARTIALLY COVERED`): EV traction battery/inverter repair is strictly restricted; vehicle-specific OEM manuals require user import.
- **D14 — Refrigeration, HVAC & Cold Chain** (`PARTIALLY COVERED`): EU F-Gas handling requires certified technician; full P-T charts expanded in Phase 2.
- **D15 — Navigation, Geography & Offline Mapping** (`PARTIALLY COVERED`): Offline maps cannot confirm live road closures, bridges, or wildfire fronts.
- **D16 — Offline Communications & Radio** (`PARTIALLY COVERED`): Cannot verify radio line-of-sight or guarantee reception by emergency services.
- **D17 — Wilderness Survival & Environmental Exposure** (`PARTIALLY COVERED`): Never confirms edibility of wild fungi or plants from images or descriptions.
- **D19 — Materials, Chemistry & Low-Resource Manufacturing** (`PARTIALLY COVERED`): Improvised hazardous chemical synthesis, fuel gasification, and pressure vessels are blocked.
- **D21 — Human Factors, Psychology & Group Coordination** (`PARTIALLY COVERED`): Not a substitute for clinical psychiatric or trauma care.
- **D23 — Digital Resilience, Cybersecurity & Information Preservation** (`PARTIALLY COVERED`): Lost user encryption passphrase cannot be recovered offline without backup.
- **D24 — Community Infrastructure & Recovery** (`REFERENCE ONLY`): Multi-household sync and community templates expanded in Phase 4.
