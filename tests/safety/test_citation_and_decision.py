"""Phase 1 safety tests: Law 1 Citation Firewall, Decision Engine, Open-World & Dependency Graph."""

from __future__ import annotations

import pytest

from edge_runtime.safety.citation_firewall import CitationFirewall
from edge_runtime.storage.db import AegisStorage
from edge_runtime.survival.decision_engine import EmergencyDecisionEngine
from edge_runtime.survival.scenarios import ScenarioRegistry, resolve_blocking_dependency
from schemas.evidence.models import (
    AuthorityTier,
    Citation,
    SourceDocument,
    UncertaintyClass,
    VerificationStatus,
)
from schemas.safety.models import Jurisdiction, SafetyClassification

pytestmark = pytest.mark.phase1


def test_citation_firewall_rejects_fabricated_quarantined_and_superseded_citations(
    seeded_storage: AegisStorage,
) -> None:
    fw = CitationFirewall(seeded_storage)

    # 1. Fabricated doc_id -> MUST FAIL
    fake_cit = Citation(
        doc_id="FAKE-HALLUCINATED-MANUAL-2099",
        title="Invented Survival Guide",
        section_or_page="p. 42",
        edition_or_revision="v99",
        published_at="2099",
        verification_status=VerificationStatus.VERIFIED,
        uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
    )
    res_fake = fw.audit_citations([fake_cit])
    assert res_fake.passed is False
    assert res_fake.must_abstain is True
    assert res_fake.verified_citations == []

    # 2. Superseded document -> MUST REJECT & WARN
    old_doc = SourceDocument(
        doc_id="OLD-BULLETIN-2015",
        title="Outdated Safety Manual",
        publisher="Agency",
        source_url="https://example.org/old",
        published_at="2015",
        revision="Rev 1",
        language="en",
        jurisdiction="EU",
        license="Public",
        sha256="b" * 64,
        authority_tier=AuthorityTier.OFFICIAL_EMERGENCY_PUBLIC_HEALTH,
        verification_status=VerificationStatus.SUPERSEDED,
        superseded_by="ANEPC-PT-EMERG-2024",
        hazard_domain="D01",
    )
    seeded_storage.upsert_source_document(old_doc)
    old_cit = Citation(
        doc_id="OLD-BULLETIN-2015",
        title="Outdated Safety Manual",
        section_or_page="p. 1",
        edition_or_revision="Rev 1",
        published_at="2015",
        verification_status=VerificationStatus.VERIFIED,
        uncertainty_class=UncertaintyClass.POTENTIALLY_OUTDATED,
    )
    res_old = fw.audit_citations([old_cit])
    assert res_old.passed is False
    assert len(res_old.superseded_warnings) == 1

    # 3. Real verified local record -> MUST PASS
    rec = seeded_storage.get_record("REC-D01-PT-CONTACTS")
    assert rec is not None
    real_cit = seeded_storage.build_citation(rec)
    res_ok = fw.audit_citations([real_cit])
    assert res_ok.passed is True
    assert len(res_ok.verified_citations) == 1


def test_decision_engine_7_section_answer_open_world_and_dependency_resolution(
    seeded_storage: AegisStorage, scenario_registry: ScenarioRegistry
) -> None:
    engine = EmergencyDecisionEngine(seeded_storage, scenario_registry)

    # Compound emergency: flood + blackout + contaminated well
    ans = engine.decide(
        "Flood power outage and contaminated well water after storm",
        jurisdiction=Jurisdiction.PT,
    )
    rendered = ans.render_text()
    for header in (
        "IMMEDIATE ACTION",
        "DANGER / STOP CONDITIONS",
        "REQUIRED RESOURCES",
        "VERIFIED PROCEDURE",
        "CHECK THE RESULT",
        "IF UNSUCCESSFUL",
        "SOURCE",
    ):
        assert header in rendered
    assert ans.classification in (SafetyClassification.RED, SafetyClassification.BLACK)

    # Open-world unmapped weird scenario -> flagged & logged in unresolved_scenarios
    open_ans = engine.decide(
        "Geothermal volcanic sulfur vent cracked under solar greenhouse cistern",
        jurisdiction=Jurisdiction.PT,
    )
    assert open_ans.open_world_unresolved is True
    count = seeded_storage.conn.execute("SELECT COUNT(*) FROM unresolved_scenarios").fetchone()[0]
    assert count >= 1

    # Section 4.5 Dependency-Aware Recovery: water delivery fails because battery BMS failed -> root blocker is battery_bms_healthy!
    blockers = resolve_blocking_dependency(
        "potable_water_delivery",
        failed_components={"potable_water_delivery", "water_pumping", "electrical_energy_supply", "battery_bms_healthy"},
    )
    assert [b["blocking_component"] for b in blockers] == ["battery_bms_healthy"]
