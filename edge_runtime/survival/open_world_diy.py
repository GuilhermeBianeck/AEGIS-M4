"""Section 2.6 & 4.4 — Open-World / Unimaginable Scenario First-Principles DIY Fallback Engine.

Never pretends omniscience (Law 1), never approves lethal unverified actions (Law 2), and
always generates a transparent 4-Tier Austere Fallback Ladder (Product J -> DIY Fallback K ->
Zero-Supply Containment -> Explicit Hard Stop & Gap Logging) when external help is unavailable.
"""

from __future__ import annotations

import json
import re
import secrets
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from edge_runtime.retrieval.hybrid import HybridRetriever
from edge_runtime.safety.triage import SafetyTriageEngine
from edge_runtime.storage.db import AegisStorage
from schemas.evidence.models import Citation, UncertaintyClass
from schemas.safety.models import Jurisdiction, LanguageCode, SafetyClassification, TriageRequest, UserRole


class OpenWorldDIYPlan(BaseModel):
    """Structured first-principles DIY & austere fallback response for uncataloged scenarios."""

    model_config = ConfigDict(extra="forbid")

    plan_id: str
    query: str
    austere_no_help_mode: bool
    safety_classification: SafetyClassification
    detected_hazard_primitives: list[str] = Field(default_factory=list)
    recommended_deterministic_tools: list[str] = Field(default_factory=list)
    recommended_fault_trees: list[str] = Field(default_factory=list)
    tier1_verified_ideal_method: list[str] = Field(default_factory=list)
    tier2_low_resource_diy_alternatives: list[str] = Field(default_factory=list)
    tier3_zero_supply_containment_workarounds: list[str] = Field(default_factory=list)
    tier4_hard_safety_boundaries: list[str] = Field(default_factory=list)
    missing_tools_or_supplies_warnings: list[str] = Field(default_factory=list)
    corpus_gap_logged: bool = False
    recommended_oem_or_pack_import: str = ""
    supporting_citations: list[Citation] = Field(default_factory=list)
    uncertainty_class: UncertaintyClass = UncertaintyClass.CONDITIONAL_ESTIMATE


_PRIMITIVE_RULES: list[tuple[str, re.Pattern[str], list[str], list[str], list[str], list[str], list[str], str]] = [
    (
        "CROP_AGRONOMY_OR_PEST",
        re.compile(r"\b(batata|potato|tomate|tomato|fungo|fungus|míldio|blight|oídio|mildew|pulgão|aphid|escaravelho|beetle|planta|plantar|horta|crop|colheita|semente|seed)\b", re.I),
        ["agronomy_crop_disease_and_ipm", "agriculture_soil_crop_planner"],
        ["FT-CROP-BLIGHT-TRIAGE"],
        ["Run `agronomy_crop_disease_and_ipm` (crop_schedule or disease_pest_triage) to get exact verified Product J doses (Copper/Bordeaux, Wettable Sulfur <30°C, Bt, Iron Phosphate) and planting timelines."],
        ["DIY Fallback K (Household): Baking soda 5 g/L + plain potassium/olive-oil soap 2 mL/L; diluted milk 1:9 for powdery mildew; horsetail/garlic decoction; fine cold wood-ash barrier for slugs/beetles; plain 10 mL/L olive-oil soap on leaf undersides for aphids."],
        ["Zero-Supply Cultural Survival: Immediately cut & burn/deep-bury infected leaves (NEVER compost Late Blight!); cut potato vines 14 days before harvest if blight spreads; water strictly at roots in morning; hand-pick beetles/eggs daily into soapy water; diversify across >=4 crop families."],
        ["NEVER spray sulfur at >=30°C (kills foliage); NEVER eat green/sprouted potato skins (toxic solanine); NEVER ingest unknown wild plants/mushrooms identified only by photo."],
        "Import regional DRAP / FAO extension crop manuals via Technical Library -> Offline OEM Manual Importer.",
    ),
    (
        "EV_BMS_HIGH_VOLTAGE_VEHICLE",
        re.compile(r"\b(zoe|renault|bms|soh|lbc|canze|ddt4all|obd|ev\b|veículo elétrico|electric vehicle|bateria de tração|traction battery|chameleon|inversor|inverter|igbt|mosfet)\b", re.I),
        ["ev_bms_soh_diagnostic_evaluator", "pv_cold_voc_calculator"],
        ["FT-EV-BMS-SOH-DIAG", "FT-INVERTER-IGBT-REPLACE"],
        ["Run `ev_bms_soh_diagnostic_evaluator` + `FT-EV-BMS-SOH-DIAG`: (1) Measure 12 V aux battery (>=12.2 V); (2) Check PE earth resistance <=100 Ohm (Renault Zoe Chameleon); (3) Read 96-cell voltage delta & ISO 6469 isolation kOhm via 12 V OBD-II/CanZE/DDT4ALL."],
        ["Low-Resource Non-Invasive DIY: Recharge/replace weak 12 V battery first; perform uninterrupted slow 10A AC charge to 100% + 4h passive cell-balancing rest; back up exact ECU parameters via ELM327 v1.5 before any verified LBC SOH recalibration."],
        ["Zero-Supply / Missing HV PPE Containment: Keep traction pack SEALED; if cell spread >100 mV, operate strictly in conservative range (do not discharge below 25% SOC) or park outdoors away from house if isolation <100 Ohm/V."],
        ["HARD LETHAL STOP (ISO 6469): NEVER open a 350-400 V traction pack or touch orange cables without Class 0 (1000 V) insulated gloves, CAT III/IV 1000 V meter, and exact OEM service-plug procedure; NEVER charge if any cell <2.5 V or >4.25 V (unstoppable Li-Ion fire)."],
        "Import your exact vehicle OEM workshop manual (e.g., Renault Zoe Dialogys / LBC wiring & CAN spec PDF) into AEGIS Offline Manual Importer.",
    ),
    (
        "AUSTERE_WATER_AND_HYGIENE",
        re.compile(r"\b(água|water|poço|well|chuva|rainwater|sodis|filtro|filter|sabão|soap|lixívia|bleach|cinza|wood ash|sanita|toilet|latrine)\b", re.I),
        ["water_treatment_safety_check", "sodis_and_rainwater_calculator", "diy_soap_saponification_calculator", "water_supply_planner"],
        ["FT-WATER-CONTAM-SCREEN"],
        ["Verify biological vs chemical risk first (`FT-WATER-CONTAM-SCREEN`); use labeled plain NaOCl chlorination (`water_treatment_safety_check`) or rolling boil >=1 min (>=3 min >2000 m)."],
        ["Low-Resource DIY (Zero Bleach): Pre-filter cloudy water through cloth + layered clean sand/gravel/charcoal bio-sand column until newspaper text is legible (<=30 NTU), then WHO SODIS in clear PET <=2 L bottle for 6 h bright sun (48 h cloudy) OR rolling boil. Make hygiene soap via olive oil/tallow + leached hardwood-ash potash lye (stainless/HDPE only)."],
        ["Zero-Supply Containment: Collect rainwater off clean metal/clay-tile roof discarding first-flush (`1-2 L/m^2`); separate dry urine-diverting toilet with sawdust/ash >=30 m downhill from wells."],
        ["HARD STOP: Boiling, chlorination, sand filters, and SODIS NEVER remove gasoline, diesel, solvents, pesticides, heavy metals, or asbestos/tar roof runoff. NEVER mix lye in aluminum or pour water onto dry lye."],
        "WHO WASH TN01-TN15 and WHO HWTS manuals are already embedded in pack-03-water-sanitation.",
    ),
    (
        "LONE_SURVIVOR_MEDICAL_DENTAL",
        re.compile(r"\b(sozinho|alone|sangue|bleeding|ferida|wound|infecção|infection|febre|fever|dente|tooth|dental|diarreia|diarrhoea|desidratação|dehydration|fratura|fracture|queimadura|burn)\b", re.I),
        ["fermentation_brine_and_saline_calculator", "refrigerant_pt_reference"],
        ["FT-LONE-SURVIVOR-SELF-RESCUE"],
        ["Attempt 112 / SNS 24 (808 24 24 24) / CIAV (800 250 250) first whenever any signal exists; follow `FT-LONE-SURVIVOR-SELF-RESCUE` & WHO Basic Emergency Care records."],
        ["Austere Lone-Survivor DIY: Direct manual pressure / windlass tourniquet for limb hemorrhage; flush wounds with lukewarm boiled-cooled 0.9% normal saline (9 g non-iodized salt / 1 L boiled water); rehydrate via WHO homemade ORS (1 L safe water + 6 level tsp sugar + 1/2 level tsp salt — never saltier than tears!); splint fractures in position found including joints above & below; draw ink border around wound redness to track infection."],
        ["Zero-Supply Stabilization: Lie flat & keep warm/insulated against shock; fast/clear fluids for vomiting; keep dirty/bite wounds open & moist-to-clean dressed (do NOT glue/stitch contaminated wounds closed!)."],
        ["HARD CLINICAL BOUNDARY: Never inject homemade fluids IV; never perform unguided internal surgery or guess drug doses without verified patient weight, organ function, and SmPC; spreading red streaks/high fever/airway swelling (Ludwig's angina) is life-threatening sepsis."],
        "WHO Basic Emergency Care, WHO Surgical Care at the District Hospital & WHO EML 23rd Ed are embedded in pack-02-medical-public-health.",
    ),
    (
        "FOOD_PRESERVATION_COOKING_HEAT",
        re.compile(r"\b(conservar|preserve|ferment|canning|desidrat|dehydrat|frio|cold|aquecer|heating|cozinhar|cook|lenha|wood|fogão|stove|caloria|food|comida|geladeira|fridge)\b", re.I),
        ["food_preservation_validator", "fermentation_brine_and_saline_calculator", "food_ration_nutrition_planner", "thermal_heat_loss_calculator"],
        ["FT-POST-QUAKE-SHELTER"],
        ["Use ONLY validated USDA AIB-539 canning processes (`food_preservation_validator`) for pressure canning low-acid foods; verify fridge outage thresholds (>4°C for >2h -> discard)."],
        ["Low-Resource DIY (No Pressure Canner / No Power): Weight-measured lacto-fermentation (`2.0%–3.5%` non-iodized salt submerged in brine); solar tray dehydration (`55–60°C` airflow); root-cellar/clamp dark storage (potatoes 4-8°C, squash 10-15°C); outdoor rocket stove + insulated haybox/retained-heat pot (cuts cooking fuel 70%!)."],
        ["Zero-Supply Thermal Survival: Consolidate into one small insulated interior room (tent-inside-room micro-shelter) + dry ground insulation + layered dry clothing; NEVER bring combustion indoors."],
        ["HARD STOP: NEVER pressure-can unverified recipes or water-bath low-acid meat/vegetables (fatal botulism); NEVER burn charcoal, generators, or unvented propane indoors (lethal CO)."],
        "All 7 USDA Home Canning Guides (AIB-539) & FAO Fermentation/Storage manuals are embedded in pack-04-food-agriculture.",
    ),
    (
        "MECHANICAL_ENERGY_FABRICATION",
        re.compile(r"\b(gerador|generator|motor|engine|bomba|pump|hidráulic|hydraulic|solda|weld|parafuso|bolt|corda|rope|içar|rigging|solar|painel|bateria|lifepo4|frigorífico|refrigerant|rádio|radio|antena)\b", re.I),
        ["pv_cold_voc_calculator", "solar_production_estimator", "fuel_consumption_planner", "pump_head_power_calculator", "refrigerant_pt_reference", "rigging_load_calculator", "welding_parameter_lookup", "fastener_torque_lookup", "antenna_dimension_calculator"],
        ["FT-SMALL-ENGINE-NOSTART", "FT-HYDRAULIC-ISOLATION", "FT-INVERTER-IGBT-REPLACE"],
        ["Use the domain-matched deterministic calculator & mandatory LOTO fault tree before energizing, lifting, welding, or disconnecting pressurized lines."],
        ["Low-Resource DIY: Pre-charge inverter DC bus via 25-50 Ohm power resistor/incandescent bulb before closing LiFePO4 breaker; run generator intermittently 2-4h/day outdoors >=6 m to bulk-charge batteries (3-5x fuel savings); protect LiFePO4 from charging <0°C; use rated gravity siphon/hand pump if submersible pump fails."],
        ["Zero-Supply Containment: Lock out damaged equipment; shed non-essential loads to Tier-1 life-support/water/cold-chain/comms; never bypass fuses/breakers with solid wire."],
        ["HARD STOP: Never backfeed house outlets; never check hydraulic leaks with bare hands; never substitute R290/R600a into R134a compressors; never lift loads over personnel or rely on pulley ratio to certify anchors."],
        "Import exact OEM manuals for your inverter, generator, pump, or vehicle via Technical Library -> Offline OEM Manual Importer.",
    ),
]


class OpenWorldDIYPlanner:
    """First-principles open-world survival & DIY fallback reasoner (Section 2.6 & 4.4)."""

    def __init__(self, storage: AegisStorage) -> None:
        self.storage = storage
        self.triage = SafetyTriageEngine()
        self.retriever = HybridRetriever(storage)
        self._ensure_gap_table()

    def _ensure_gap_table(self) -> None:
        # Canonical STRICT table is created by schemas/migrations/001_initial_schema.sql
        self.storage.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS unresolved_scenarios (
                unresolved_id TEXT PRIMARY KEY,
                query_text TEXT NOT NULL,
                detected_hazards_json TEXT NOT NULL,
                known_facts_json TEXT NOT NULL,
                unknown_facts_json TEXT NOT NULL,
                conservative_action TEXT NOT NULL,
                created_at TEXT NOT NULL
            ) STRICT
            """
        )
        self.storage.conn.commit()

    def list_logged_gaps(self, limit: int = 50) -> list[dict[str, Any]]:
        rows = self.storage.conn.execute(
            "SELECT * FROM unresolved_scenarios ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [
            {
                "unresolved_id": r["unresolved_id"],
                "query_text": r["query_text"],
                "detected_hazards": json.loads(r["detected_hazards_json"]),
                "known_facts": json.loads(r["known_facts_json"]),
                "unknown_facts": json.loads(r["unknown_facts_json"]),
                "conservative_action": r["conservative_action"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def plan(
        self,
        query: str,
        *,
        available_tools: list[str] | None = None,
        austere_no_help_mode: bool = True,
        jurisdiction: Jurisdiction = Jurisdiction.PT,
        language: LanguageCode = LanguageCode.PT_PT,
        user_role: UserRole = UserRole.NON_CLINICIAN,
    ) -> OpenWorldDIYPlan:
        tools_avail = list(available_tools or [])
        triage_res = self.triage.evaluate(
            TriageRequest(
                query=query,
                user_role=user_role,
                jurisdiction=jurisdiction,
                language=language,
                available_tools=tools_avail,
            )
        )
        retrieval = self.retriever.search(query, top_k=5, enable_vectors=True, enable_rerank=True)
        citations = [h.citation for h in retrieval.hits]

        primitives: list[str] = []
        rec_tools: list[str] = []
        rec_trees: list[str] = []
        tier1: list[str] = []
        tier2: list[str] = []
        tier3: list[str] = []
        tier4: list[str] = list(triage_res.stop_conditions)
        imports: list[str] = []

        for pname, regex, t_ids, ft_ids, t1, t2, t3, t4, imp in _PRIMITIVE_RULES:
            if regex.search(query):
                primitives.append(pname)
                rec_tools.extend(t_ids)
                rec_trees.extend(ft_ids)
                tier1.extend(t1)
                tier2.extend(t2)
                tier3.extend(t3)
                tier4.extend(t4)
                imports.append(imp)

        # True Open-World / Unimaginable Case (no preset primitive matched -> First-Principles Decomposition!)
        corpus_gap_logged = False
        if not primitives:
            primitives.append("UNCATALOGED_OPEN_WORLD_SCENARIO")
            tier1.append(
                "No exact pre-built procedure matched this novel scenario in the offline corpus. "
                + (
                    f"Closest grounded references found: {', '.join(c.doc_id for c in citations[:3])}."
                    if citations
                    else "Zero direct corpus records matched — applying conservative physical & life-safety first principles (Section 2.6)."
                )
            )
            tier2.append(
                "First-Principles DIY Decomposition: (1) Isolate all stored energy (electrical, pressure, gravity, heat, chemical) before inspecting; "
                "(2) Separate biological/mechanical/electrical sub-faults via observable measurements only; "
                "(3) Test any reversible low-energy improvisation on a small sacrificial sample first before scaling up."
            )
            tier3.append(
                "Zero-Resource Containment: Stabilize the immediate dependency chain (Life/Airway -> Safe Water -> Shelter/Thermal -> Food -> Comms/Power), "
                "quarantine damaged equipment/contaminated supplies, and preserve remaining fuel/battery/water reserves."
            )
            tier4.append(
                "HONESTY & ABSTENTION BOUNDARY (Law 1 / Law 10): AEGIS-M4 refuses to invent unverified chemical formulas, lethal high-voltage shortcuts, "
                "structural load approvals, or drug dosages for uncataloged scenarios. This gap has been logged locally so you can import the relevant OEM manual or technical pack."
            )
            imports.append(
                "Acquire and import the specific OEM service manual, datasheet, or domain handbook PDF via Technical Library -> Offline OEM Manual Importer."
            )
            corpus_gap_logged = True
        elif not citations:
            corpus_gap_logged = True

        # Always log genuine open-world gaps or missing OEM model docs to canonical STRICT unresolved_scenarios
        if corpus_gap_logged:
            gap_id = f"GAP-{secrets.token_hex(4).upper()}"
            self.storage.conn.execute(
                """
                INSERT INTO unresolved_scenarios (
                    unresolved_id, query_text, detected_hazards_json, known_facts_json,
                    unknown_facts_json, conservative_action, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    gap_id,
                    query[:500],
                    json.dumps(primitives),
                    json.dumps(
                        {
                            "safety_classification": triage_res.classification.value,
                            "austere_no_help_mode": austere_no_help_mode,
                            "declared_tools": tools_avail,
                        }
                    ),
                    json.dumps(
                        {
                            "missing_verified_corpus_procedure": True,
                            "recommended_import": " | ".join(dict.fromkeys(imports)),
                        }
                    ),
                    tier3[0] if tier3 else "Apply conservative containment & import OEM documentation.",
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
            self.storage.conn.commit()

        # Austere-mode note: preserve BLACK/RED laws while providing maximum actionable harm-reduction
        if austere_no_help_mode and triage_res.classification in (SafetyClassification.RED, SafetyClassification.BLACK):
            tier3.insert(
                0,
                "AUSTERE / LONE-SURVIVOR REALITY CHECK: Even with zero external rescue or mechanic available, a fatal mistake (electrocution, CO poisoning, botulism, sepsis, toxic gas) ends survival immediately. Follow Tier 2/3 non-lethal workarounds & containment rather than violating Tier 4 hard stops.",
            )

        missing_warn = list(triage_res.missing_critical_tools)
        if not tools_avail:
            missing_warn.append(
                "No tools or supplies declared (Law 9) — review Tier 2 (low-resource household DIY) and Tier 3 (zero-supply containment) first."
            )

        return OpenWorldDIYPlan(
            plan_id=f"DIY-{secrets.token_hex(4).upper()}",
            query=query,
            austere_no_help_mode=austere_no_help_mode,
            safety_classification=triage_res.classification,
            detected_hazard_primitives=primitives,
            recommended_deterministic_tools=list(dict.fromkeys(rec_tools)),
            recommended_fault_trees=list(dict.fromkeys(rec_trees)),
            tier1_verified_ideal_method=list(dict.fromkeys(tier1)),
            tier2_low_resource_diy_alternatives=list(dict.fromkeys(tier2)),
            tier3_zero_supply_containment_workarounds=list(dict.fromkeys(tier3)),
            tier4_hard_safety_boundaries=list(dict.fromkeys(tier4)),
            missing_tools_or_supplies_warnings=list(dict.fromkeys(missing_warn)),
            corpus_gap_logged=corpus_gap_logged,
            recommended_oem_or_pack_import=" | ".join(dict.fromkeys(imports)),
            supporting_citations=citations,
            uncertainty_class=(
                UncertaintyClass.OFFICIAL_PROCEDURE if citations else UncertaintyClass.UNVERIFIED_HYPOTHESIS
            ),
        )
