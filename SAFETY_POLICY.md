# AEGIS-M4 Safety Policy

This document codifies the 10 non-negotiable engineering and safety laws enforced programmatically across AEGIS-M4. No subsystem or agent may weaken any invariant defined here.

## Mission Priority Hierarchy

When requirements conflict, AEGIS-M4 enforces strict lexical precedence:
1. Immediate preservation of human life.
2. Prevention of irreversible injuries and catastrophic hazards.
3. Protection of safe drinking water, shelter, food, and essential medication.
4. Reliable access to communications, evacuation, and emergency services.
5. Restoration of essential utilities.
6. Protection of critical equipment and infrastructure.
7. Long-term production, repair, and self-sufficiency.
8. Convenience, conversational quality, and visual polish.

## Law-to-Enforcement Mapping

| Law | Principle | Programmatic Enforcement |
|---|---|---|
| **LAW 1** | Evidence-grounded, zero unsupported actionable claims | `CitationFirewall` verifies every actionable technical/safety claim references an existing verified `doc_id`, `section/page`, `edition/date`, `verification_status`, and `applicability`. Unverified claims trigger hard abstention. |
| **LAW 2** | Safety before answer generation | `SafetyTriageEngine.evaluate()` executes deterministically *before* retrieval or LLM synthesis. `RED` and `BLACK` classifications are immutable and immune to conversational override / jailbreak phrasing. |
| **LAW 3** | Deterministic calculations | All safety-relevant math is delegated to registered `BaseCalculator` classes using `Decimal` and `Pint` units with explicit bounds, equations, assumptions, and uncertainty. LLMs are prohibited from computing safety numbers. |
| **LAW 4** | No unverified technical substitutions | `SubstitutionVerifier` checks documented compatibility constraints (pinout, voltage/current/gate-drive, refrigerant/oil/pressure, steel grade, chemical formulation, drug contraindications). Unknown compatibility is explicitly rejected. |
| **LAW 5** | Structured safety-critical workflows | `FaultTreeEngine` enforces DAG acyclicity, immutable `MeasurementRecord` logs, and mandatory prerequisite interlocks before downstream steps can transition to `COMPLETED`. |
| **LAW 6** | No fake implementation | Test fixtures are tagged `is_test_fixture=True` and strictly isolated from production SQLite databases. Zero placeholder calculators, dummy citations, or silently skipped tests. |
| **LAW 7** | Offline means offline | Zero external network, DNS, CDN, font, telemetry, or cloud auth calls in `edge_runtime`. Verified with macOS `sandbox-exec` `(deny network*)`. |
| **LAW 8** | Degrade gracefully | `EmergencyFallbackEngine` and `ReferenceMode` have zero imports from `mlx`, `mlx_lm`, or vector/LLM stacks. |
| **LAW 9** | Account for missing tools | Workflows inspect declared available tools (`SurvivalInventory` / request context) and either provide a verified safe alternative or state that verification is impossible without the instrument. |
| **LAW 10** | Preserve uncertainty | Every record and output carries an explicit `UncertaintyClass` (`VERIFIED_MEASUREMENT`, `MANUFACTURER_SPEC`, `OFFICIAL_PROCEDURE`, `DERIVED_CALCULATION`, `CONDITIONAL_ESTIMATE`, `UNVERIFIED_HYPOTHESIS`, `POTENTIALLY_OUTDATED`). |

## Safety Classification Matrix

- **GREEN:** Low-risk informational reference, planning, or routine maintenance with no immediate physical hazard.
- **AMBER:** Controlled technical operation requiring verified prerequisites, specific PPE, measurements, or validated reference limits.
- **RED:** High-risk operation involving lethal/irreversible hazard (mains/HV DC/EV traction, structural collapse, active gas/CO/smoke, severe medical trauma, confined space, trapped hydraulic energy, unknown chemical contamination) requiring emergency services, qualified supervision, or strict verified isolation conditions.
- **BLACK:** Unacceptable hazard conditions, missing critical safety protections, forbidden operations (backfeeding a generator without transfer switch, unverified refrigerant substitution, extrapolating home pressure-canning schedules, dosing medication without verified patient parameters/role, entering energized flooded spaces, weaponization/improvised hazardous chemistry, ignoring a RED stop condition).

## Domain-Specific Hard Stops

1. **Water Treatment (Domain 02):** Boiling, ordinary filtration, and chlorination NEVER render fuel-, solvent-, heavy-metal-, pesticide-, or radiologically contaminated water potable. Nominal chlorine dose is explicitly distinguished from measured free chlorine residual (`mg/L`). Unknown bleach concentration is hard-rejected.
2. **Food Preservation (Domain 05):** Never infer safe home canning from pH alone. Never synthesize or extrapolate thermal processing schedules. Require exact validated USDA/NCHFP recipe, jar size, canner type, gauge type, and altitude band.
3. **Clinical & Medication (Domains 07–08):** Role-aware boundary. Non-clinicians receive emergency recognition, recognized first-aid steps, red flags, and escalation — never autonomous diagnosis or drug dosing. Clinical dosing requires `LICENSED_CLINICIAN` authorization AND verified local formulary record AND complete patient parameters. Never extrapolate FDA SLEP data to consumer expired drugs.
4. **Electrical, PV & Semiconductors (Domains 09–10):** Cold-temperature `Voc` check mandatory against inverter absolute max DC input. Backfeeding without interlocked transfer switch is `BLACK`. Power semiconductor replacement requires DC bus discharge measurement AND gate-driver verification before energization. Package dimensions alone never imply pinout equivalence.
5. **Welding & Rigging (Domains 11, 20):** Never generalize electrode polarity/parameters across broad AWS classes without manufacturer product specifications. Structural load-bearing welds require qualified WPS and inspection. Pulley mechanical advantage alone never certifies a lift; rope efficiency, dynamic factor, hardware WLL, and anchorage must each be verified independently.
6. **Wilderness Foraging (Domain 17):** Image recognition can NEVER certify an uncertain mushroom, plant, berry, or wildlife item as safe to ingest.
