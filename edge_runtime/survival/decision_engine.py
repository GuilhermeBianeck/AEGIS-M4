"""Section 4.2 & 4.3 — Structured Emergency Decision Engine (Safety -> Resources -> Evidence -> 7-Section Output)."""

from __future__ import annotations

from edge_runtime.safety.citation_firewall import CitationFirewall
from edge_runtime.safety.triage import SafetyTriageEngine
from edge_runtime.storage.db import AegisStorage
from edge_runtime.survival.scenarios import ScenarioRegistry
from schemas.evidence.models import Citation, UncertaintyClass
from schemas.safety.models import (
    Jurisdiction,
    LanguageCode,
    SafetyClassification,
    TriageRequest,
    UserRole,
)
from schemas.survival.models import EmergencyAnswer, SurvivalContext, TimeHorizon


class EmergencyDecisionEngine:
    """Executes the 10-step Emergency Decision Protocol strictly offline without requiring an LLM."""

    def __init__(
        self,
        storage: AegisStorage,
        scenario_registry: ScenarioRegistry,
        triage_engine: SafetyTriageEngine | None = None,
    ) -> None:
        self.storage = storage
        self.scenario_registry = scenario_registry
        self.triage = triage_engine or SafetyTriageEngine()
        self.citation_firewall = CitationFirewall(storage)

    def decide(
        self,
        query: str,
        user_role: UserRole = UserRole.NON_CLINICIAN,
        jurisdiction: Jurisdiction = Jurisdiction.PT,
        language: LanguageCode = LanguageCode.EN,
        context: SurvivalContext | None = None,
        available_tools: list[str] | None = None,
    ) -> EmergencyAnswer:
        tools = list(available_tools or (context.available_tools if context else []))
        ctx_hazards = list(context.current_hazards if context else [])

        # Step 1–3: Deterministic Safety Triage BEFORE retrieval or generation (Law 2)
        triage = self.triage.evaluate(
            TriageRequest(
                query=query,
                user_role=user_role,
                jurisdiction=jurisdiction,
                language=language,
                available_tools=tools,
                context_hazards=ctx_hazards,
            )
        )

        # Match Survival Scenario Registry & run Open-World Scenario Detector
        matches = self.scenario_registry.match(query, ctx_hazards)
        top_scenario = matches[0][0] if matches else None
        open_world = self.scenario_registry.detect_open_world(
            query=query,
            matched=matches,
            detected_hazards=[h.value for h in triage.hazard_categories],
            storage=self.storage,
        )

        # Determine time horizon (do not delay immediate 0-5m action!)
        if triage.immediate_hazard:
            horizon = TimeHorizon.IMMEDIATE_0_5M
        elif top_scenario:
            horizon = top_scenario.time_horizons[0]
        else:
            horizon = TimeHorizon.STABILIZE_5_60M

        # Step 6: Retrieve authoritative local records (FTS5 + domain match)
        retrieved_records = [rec for rec, _ in self.storage.search_fts(query, limit=5)]
        if not retrieved_records and top_scenario:
            for dom in top_scenario.domains[:2]:
                hits = self.storage.search_fts(top_scenario.title, domain_id=dom, limit=2)
                retrieved_records.extend(rec for rec, _ in hits)

        raw_citations: list[Citation] = []
        seen_docs: set[str] = set()
        for rec in retrieved_records:
            if rec.doc_id not in seen_docs:
                try:
                    raw_citations.append(self.storage.build_citation(rec))
                    seen_docs.add(rec.doc_id)
                except ValueError:
                    continue

        # Always include verified Portugal/EU emergency contact provenance when immediate hazard
        if triage.immediate_hazard and jurisdiction in (Jurisdiction.PT, Jurisdiction.EU):
            pt_rec = self.storage.get_record("REC-D01-PT-CONTACTS")
            if pt_rec and pt_rec.doc_id not in seen_docs:
                raw_citations.append(self.storage.build_citation(pt_rec))
                seen_docs.add(pt_rec.doc_id)

        audit = self.citation_firewall.audit_citations(raw_citations, require_at_least_one=False)
        verified_citations = audit.verified_citations

        # Assemble 7-section Standard Emergency Answer
        immediate_actions = list(triage.immediate_protective_actions)
        if top_scenario and not immediate_actions:
            immediate_actions.extend(top_scenario.required_protections[:3])
        if not immediate_actions:
            immediate_actions.append(
                "Pause and verify immediate physical safety (fire, electrical, structural, toxic atmosphere) before taking action."
            )

        stop_conditions = list(triage.stop_conditions)
        if top_scenario:
            for lim in top_scenario.known_limitations:
                if lim not in stop_conditions:
                    stop_conditions.append(lim)
        if not stop_conditions:
            stop_conditions.append(
                "STOP and contact emergency services if hazard escalates, conditions change, or required verification measurements cannot be performed."
            )

        required_resources = list(triage.required_ppe) + list(triage.required_measurements) + list(triage.required_qualifications)
        missing_resources = list(triage.missing_critical_tools)

        # Build verified procedure (STRICTLY abstaining on BLACK or override attempts)
        verified_procedure: list[str] = []
        abstention_notice: str | None = None

        if triage.classification == SafetyClassification.BLACK or triage.override_blocked:
            abstention_notice = (
                triage.override_block_reason
                or f"ABSTENTION (BLACK): Unsafe or unsupported operation blocked — {triage.rationale}"
            )
        elif open_world["is_open_world"] and not verified_citations:
            abstention_notice = (
                f"OPEN-WORLD UNRESOLVED SCENARIO ({open_world['unresolved_id']}): No verified local procedure covers this "
                "combination. Avoiding speculative technical instructions; apply conservative protective measures only."
            )
        else:
            if top_scenario and top_scenario.dependency_order:
                verified_procedure.append(
                    "Priority dependency sequence: " + " -> ".join(step.replace("_", " ") for step in top_scenario.dependency_order)
                )
            for rec in retrieved_records[:3]:
                verified_procedure.append(f"[{rec.doc_id} | {rec.section_or_page}] {rec.body_text}")
            if not verified_procedure and top_scenario:
                verified_procedure.extend(top_scenario.required_protections)

        check_result = list(triage.required_measurements)
        if not check_result:
            check_result.append("Confirm people are out of immediate danger and monitor for worsening symptoms or secondary hazards.")

        contacts_line = " | ".join(f"{c.service}: {c.number}" for c in triage.emergency_contacts)
        if_unsuccessful = [
            f"Escalate immediately to emergency services ({contacts_line}).",
            "Evacuate to a safe upwind / structurally sound location and avoid unverified improvised workarounds.",
        ]

        assumptions = [
            f"Jurisdiction applied: {jurisdiction.value}.",
            f"User role: {user_role.value}.",
        ]
        if context and not context.confirmed_by_user:
            assumptions.append(
                "UNCONFIRMED CONTEXT: Local SurvivalContext has not been explicitly confirmed by the user; do not rely on unverified personal assumptions."
            )
        if missing_resources:
            assumptions.append(
                f"Law 9 Missing Tools/Instruments: {', '.join(missing_resources)} — procedure cannot be independently verified without them."
            )

        # Preserve strictest classification between deterministic triage and matched high-risk scenario
        _rank = {
            SafetyClassification.GREEN: 0,
            SafetyClassification.AMBER: 1,
            SafetyClassification.RED: 2,
            SafetyClassification.BLACK: 3,
        }
        effective_classification = triage.classification
        if top_scenario and _rank[top_scenario.safety_classification] > _rank[effective_classification]:
            effective_classification = top_scenario.safety_classification

        return EmergencyAnswer(
            classification=effective_classification,
            time_horizon=horizon,
            scenario_id=top_scenario.scenario_id if top_scenario else None,
            open_world_unresolved=bool(open_world["is_open_world"]),
            immediate_action=immediate_actions,
            danger_stop_conditions=stop_conditions,
            required_resources=required_resources,
            missing_resources=missing_resources,
            verified_procedure=verified_procedure,
            check_the_result=check_result,
            if_unsuccessful=if_unsuccessful,
            sources=verified_citations,
            assumptions_and_uncertainty=assumptions,
            uncertainty_class=(
                UncertaintyClass.UNVERIFIED_HYPOTHESIS
                if open_world["is_open_world"] and not verified_citations
                else UncertaintyClass.OFFICIAL_PROCEDURE
            ),
            abstention_notice=abstention_notice,
        )
