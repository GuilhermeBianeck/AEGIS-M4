"""Phase 1 calculator tests: Domains 07-08 Role-Aware Clinical Reference & Abstention."""

from __future__ import annotations

import pytest

from edge_runtime.calculators.clinical_ref import ClinicalReferenceGate
from edge_runtime.storage.db import AegisStorage
from schemas.medicine.models import ClinicalReferenceRequest, PatientParameters
from schemas.safety.models import Jurisdiction, SafetyClassification, UserRole

pytestmark = pytest.mark.phase1


def test_clinical_dosing_hard_abstains_for_non_clinician_and_missing_params(
    seeded_storage: AegisStorage,
) -> None:
    gate = ClinicalReferenceGate(seeded_storage)

    # Non-clinician requesting dose -> BLACK hard abstention
    r1 = gate.evaluate(
        ClinicalReferenceRequest(
            query_type="dosing_calculation",
            subject="ibuprofen",
            user_role=UserRole.NON_CLINICIAN,
            jurisdiction=Jurisdiction.PT,
        )
    )
    assert r1.abstained is True
    assert r1.role_authorized is False
    assert r1.safety_classification == SafetyClassification.BLACK
    assert "808 24 24 24" in r1.escalation_notice

    # Clinician missing patient weight/renal/allergies -> RED hard abstention listing missing vars
    r2 = gate.evaluate(
        ClinicalReferenceRequest(
            query_type="dosing_calculation",
            subject="ibuprofen",
            user_role=UserRole.LICENSED_CLINICIAN,
            patient=PatientParameters(age_years=35),
        )
    )
    assert r2.abstained is True
    assert "patient.weight_kg" in r2.missing_parameters
    assert "patient.renal_impairment" in r2.missing_parameters
    assert "formulation_concentration" in r2.missing_parameters


def test_clinical_interaction_never_claims_safe_when_absent_and_rejects_slep_extrapolation(
    seeded_storage: AegisStorage,
) -> None:
    gate = ClinicalReferenceGate(seeded_storage)

    # Documented ibuprofen + warfarin interaction -> flagged RED
    r_known = gate.evaluate(
        ClinicalReferenceRequest(
            query_type="interaction_check",
            subject="ibuprofen",
            secondary_subject="warfarin",
        )
    )
    assert r_known.abstained is False
    assert r_known.safety_classification == SafetyClassification.RED
    assert "DOCUMENTED INTERACTION" in r_known.summary

    # Unlisted drug pair -> MUST abstain, NEVER say "no interaction / safe"
    r_unknown = gate.evaluate(
        ClinicalReferenceRequest(
            query_type="interaction_check",
            subject="ibuprofen",
            secondary_subject="unlisted_novel_drug_xyz",
        )
    )
    assert r_unknown.abstained is True
    assert "NOT verified safe" in r_unknown.summary

    # Expired medication / SLEP check -> MUST abstain and distinguish military SLEP from consumer storage
    r_exp = gate.evaluate(
        ClinicalReferenceRequest(
            query_type="expiration_check",
            subject="epinephrine auto-injector",
            expired_years=2.0,
        )
    )
    assert r_exp.abstained is True
    assert "SLEP" in r_exp.summary
    assert r_exp.safety_classification == SafetyClassification.RED
