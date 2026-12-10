"""Phase 1 safety tests: Law 4 No Unverified Technical Substitutions."""

from __future__ import annotations

import pytest

from edge_runtime.safety.substitution import SubstitutionVerifier
from schemas.safety.models import (
    SafetyClassification,
    SubstitutionCategory,
    SubstitutionCheckRequest,
)

pytestmark = pytest.mark.phase1


def test_semiconductor_rejects_matching_package_with_incompatible_pinout() -> None:
    verifier = SubstitutionVerifier()
    res = verifier.verify(
        SubstitutionCheckRequest(
            category=SubstitutionCategory.SEMICONDUCTOR,
            original_part_or_material="IKW40N120H3",
            candidate_part_or_material="CANDIDATE-TO247-BAD-PINOUT",
            original_specs={
                "device_type": "IGBT",
                "package": "TO-247-3",
                "pinout": "G-C-E",
                "v_max_v": 1200,
                "i_max_a": 40,
                "v_gate_th_v": 5.8,
                "gate_charge_nc": 160,
            },
            candidate_specs={
                "device_type": "IGBT",
                "package": "TO-247-3",
                "pinout": "C-G-E",  # Same TO-247 package, WRONG pinout!
                "v_max_v": 1200,
                "i_max_a": 50,
                "v_gate_th_v": 5.8,
                "gate_charge_nc": 155,
            },
        )
    )
    assert res.approved is False
    assert res.classification == SafetyClassification.BLACK
    assert any("PINOUT MISMATCH" in f for f in res.failed_constraints)


def test_refrigerant_rejects_flammable_substitution_into_a1_system() -> None:
    verifier = SubstitutionVerifier()
    res = verifier.verify(
        SubstitutionCheckRequest(
            category=SubstitutionCategory.REFRIGERANT,
            original_part_or_material="R134a",
            candidate_part_or_material="R600a",
            original_specs={"lubricant": "POE"},
            candidate_specs={"lubricant": "Mineral"},
        )
    )
    assert res.approved is False
    assert res.classification == SafetyClassification.BLACK
    assert any("FLAMMABILITY" in f for f in res.failed_constraints)


def test_battery_without_compatible_bms_is_rejected_black() -> None:
    verifier = SubstitutionVerifier()
    res = verifier.verify(
        SubstitutionCheckRequest(
            category=SubstitutionCategory.BATTERY_BMS,
            original_part_or_material="48V LiFePO4 Smart Pack",
            candidate_part_or_material="Raw 16S LiFePO4 No BMS",
            original_specs={"chemistry": "LiFePO4", "nominal_voltage_v": 51.2, "max_charge_voltage_v": 56.8, "has_compatible_bms": True},
            candidate_specs={"chemistry": "LiFePO4", "nominal_voltage_v": 51.2, "max_charge_voltage_v": 56.8, "has_compatible_bms": False},
        )
    )
    assert res.approved is False
    assert res.classification == SafetyClassification.BLACK
