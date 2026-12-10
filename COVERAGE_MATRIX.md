# AEGIS-M4 Survival Coverage Matrix

- **Schema Version:** `3.1.0`
- **Phase Assessed:** `Full 24-Domain Corpus, Austere Lone-Survivor DIY & 12 Signed Packs`
- **Total Domains Audited:** `24 / 24`

> [!IMPORTANT]
> Having an entry for all 24 domains does **NOT** imply full survival coverage. Gaps, restrictions, and unverified areas are reported explicitly below.

## Status Distribution

| Coverage Status | Count |
|---|---:|
| `VERIFIED` | 0 |
| `VERIFIED WITH RESTRICTIONS` | 24 |
| `REFERENCE ONLY` | 0 |
| `PARTIALLY COVERED` | 0 |
| `UNVERIFIED` | 0 |
| `NOT SUPPORTED` | 0 |

## Domain-by-Domain Audit

| Domain | Name | Safety | Status | Deterministic Tools | Key Known Limitations |
|---|---|---|---|---|---|
| `D01` | Immediate Emergency Response & Incident Management | `RED` | `VERIFIED WITH RESTRICTIONS` | `SafetyTriageEngine`, `EmergencyFallbackEngine`, `EmergencyDecisionEngine` | Offline system cannot receive live ANEPC civil-protection broadcasts or dispatch 112. |
| `D02` | Water Acquisition, Treatment & Sanitation | `RED` | `VERIFIED WITH RESTRICTIONS` | `water_supply_planner`, `water_treatment_safety_check`, `sodis_and_rainwater_calculator` | Cannot confirm potability without physical/laboratory testing; chemical/fuel contamination requires alternate source. |
| `D03` | Shelter, Construction & Thermal Survival | `RED` | `VERIFIED WITH RESTRICTIONS` | `thermal_heat_loss_calculator`, `SafetyTriageEngine`, `FaultTreeEngine` | No structural engineering FEA solver; remote photographs or AI visual inspection CANNOT declare a damaged building safe or certify improvised shoring. |
| `D04` | Food Procurement, Nutrition & Resource Planning | `AMBER` | `VERIFIED WITH RESTRICTIONS` | `food_ration_nutrition_planner`, `InventoryManager` | Population caloric estimates are NOT individualized clinical dietary or infant-formula medical plans. |
| `D05` | Food Preservation & Microbiological Safety | `RED` | `VERIFIED WITH RESTRICTIONS` | `food_preservation_validator`, `fermentation_brine_and_saline_calculator` | Only explicitly validated USDA/NCHFP recipes in the local deterministic table are approved; unlisted recipes and electric multi-cookers are strictly rejected. |
| `D06` | Agriculture, Soil & Long-Term Food Production | `GREEN` | `VERIFIED WITH RESTRICTIONS` | `agriculture_soil_crop_planner`, `agronomy_crop_disease_and_ipm` | Visual plant yellowing/spotting overlaps across pests, fungi, drought, and nutrient deficiency; differential inspection required; mountain microclimates shift frost dates. |
| `D07` | Medical First Aid & Austere Health Reference | `RED` | `VERIFIED WITH RESTRICTIONS` | `clinical_reference_gate`, `fermentation_brine_and_saline_calculator`, `EmergencyFallbackEngine` | Does not perform autonomous diagnosis, prescribing, or invasive clinical procedure guidance. |
| `D08` | Medication, Dental & Veterinary Reference | `RED` | `VERIFIED WITH RESTRICTIONS` | `clinical_reference_gate` | Absence of an interaction in local database does NOT establish safety; clinician verification required for dosing. |
| `D09` | Energy Generation, Storage & Electrical Systems | `RED` | `VERIFIED WITH RESTRICTIONS` | `pv_cold_voc_calculator`, `cable_voltage_drop_calculator`, `battery_runtime_calculator`, `solar_production_estimator` | Calculations do not replace local RTIEBT/IEC inspection or short-circuit fault-current coordination studies. |
| `D10` | Electronics & Semiconductor Repair | `RED` | `VERIFIED WITH RESTRICTIONS` | `SubstitutionVerifier`, `FaultTreeEngine` | Requires verified OEM datasheet specifications for both original and candidate components; never substitute on package outline alone. |
| `D11` | Welding, Metalworking & Mechanical Fabrication | `AMBER` | `VERIFIED WITH RESTRICTIONS` | `welding_parameter_lookup`, `fastener_torque_lookup` | Load-bearing structural welds require qualified WPS, certified base material, and NDT inspection; OEM fastener torques override generic ISO tables. |
| `D12` | Engines, Fuel Systems & Vehicle Diagnostics | `RED` | `VERIFIED WITH RESTRICTIONS` | `fuel_consumption_planner`, `ev_bms_soh_diagnostic_evaluator`, `FaultTreeEngine`, `OfflineOEMManualImporter` | EV/hybrid orange traction high-voltage systems are strictly restricted; vehicle-specific OEM repair procedures require local manual import. |
| `D13` | Pumps, Hydraulics & Mechanical Power | `RED` | `VERIFIED WITH RESTRICTIONS` | `pump_head_power_calculator`, `FaultTreeEngine` | Nitrogen accumulators require OEM bleed procedures; AC induction pump starting surge must be verified against inverter surge ratings. |
| `D14` | Refrigeration, HVAC & Cold Chain | `RED` | `VERIFIED WITH RESTRICTIONS` | `refrigerant_pt_reference`, `SubstitutionVerifier` | Opening EU F-Gas circuits legally requires certified technicians; drop-in substitution with flammable A3/A2L refrigerants is strictly blocked. |
| `D15` | Navigation, Geography & Offline Mapping | `AMBER` | `VERIFIED WITH RESTRICTIONS` | `OfflineMapEngine`, `navigation_geodesy_calculator` | Offline maps (WGS84/GPX/GeoJSON) are static snapshots and CANNOT confirm live road closures, washed-out bridges, or wildfire fronts. |
| `D16` | Offline Communications & Radio | `AMBER` | `VERIFIED WITH RESTRICTIONS` | `antenna_dimension_calculator`, `SafetyTriageEngine` | Cannot verify radio line-of-sight or guarantee reception by 112/ANEPC emergency services. |
| `D17` | Wilderness Survival & Environmental Exposure | `RED` | `VERIFIED WITH RESTRICTIONS` | `environmental_exposure_calculator`, `SafetyTriageEngine` | Never confirms edibility of wild fungi, berries, or plants from photographs or descriptions; wet clothing accelerates hypothermia above 0°C. |
| `D18` | Fire Safety, Smoke & Hazardous Environments | `RED` | `VERIFIED WITH RESTRICTIONS` | `SafetyTriageEngine`, `EmergencyFallbackEngine` | Does not provide hazardous-material hot-zone entry or improvised chemical neutralization procedures. |
| `D19` | Materials, Chemistry & Low-Resource Manufacturing | `RED` | `VERIFIED WITH RESTRICTIONS` | `material_mix_and_compatibility_checker`, `diy_soap_saponification_calculator`, `SafetyTriageEngine`, `SubstitutionVerifier` | Improvised hazardous chemical synthesis, fuel refining/gasification, pressure vessels, and load-bearing structural concrete design are strictly blocked. |
| `D20` | Rigging, Lifting, Knots & Structural Mechanics | `RED` | `VERIFIED WITH RESTRICTIONS` | `rigging_load_calculator` | Improvised lifting/rigging over personnel is prohibited; theoretical pulley ratio never certifies an anchor or degraded rope. |
| `D21` | Human Factors, Psychology & Group Coordination | `AMBER` | `VERIFIED WITH RESTRICTIONS` | `work_rest_fatigue_planner`, `EmergencyDecisionEngine` | PFA is not professional psychiatric or trauma clinical care; acute self-harm or severe psychiatric crisis requires 112/SNS 24 escalation. |
| `D22` | Logistics, Inventory & Long-Term Planning | `GREEN` | `VERIFIED WITH RESTRICTIONS` | `InventoryManager`, `water_supply_planner`, `food_ration_nutrition_planner` | Forecasts assume user-entered quantities are current and consumption rates are constant unless updated. |
| `D23` | Digital Resilience, Cybersecurity & Information Preservation | `AMBER` | `VERIFIED WITH RESTRICTIONS` | `StorageManager`, `pack_verifier`, `backup_recovery` | Lost user encryption passphrase cannot be recovered offline without backup. |
| `D24` | Community Infrastructure & Recovery | `GREEN` | `VERIFIED WITH RESTRICTIONS` | `CommunityCoordinator` | Community coordination supplements but never replaces official ANEPC/112 emergency services; explicit resident consent is mandatory before recording personal data. |

## Explicit Unresolved Coverage Gaps

- None without restrictions; inspect domain-specific restrictions above.
