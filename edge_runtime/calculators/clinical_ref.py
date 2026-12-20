"""Domains 07-08 — Role-Aware Clinical Reference & Medication Safety Gate."""

from __future__ import annotations

from edge_runtime.safety.triage import EMERGENCY_CONTACTS_BY_JURISDICTION
from edge_runtime.storage.db import AegisStorage
from schemas.evidence.models import Citation, UncertaintyClass, VerificationStatus
from schemas.medicine.models import ClinicalReferenceRequest, ClinicalReferenceResponse
from schemas.safety.models import Jurisdiction, SafetyClassification, UserRole

_WHO_FORMULARY_CIT = Citation(
    doc_id="WHO-FORMULARY-REF",
    title="WHO Model Formulary & INFARMED/EMA Medication Safety Principles",
    section_or_page="WHO EML & Regulatory SmPC Boundaries",
    edition_or_revision="EML 23rd Ed",
    published_at="2023",
    applicability_conditions=["Verified local formulary record", "Complete patient parameters", "Licensed clinician authorization for dosing"],
    limitations=["Absence of a drug or interaction in local storage does NOT prove safety."],
    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
)


class ClinicalReferenceGate:
    """Enforces Domains 07 & 08 strict role boundaries, parameter completeness, and SLEP guardrails."""

    def __init__(self, storage: AegisStorage) -> None:
        self.storage = storage

    def _escalation_str(self, jurisdiction: Jurisdiction) -> str:
        contacts = EMERGENCY_CONTACTS_BY_JURISDICTION.get(
            jurisdiction, EMERGENCY_CONTACTS_BY_JURISDICTION[Jurisdiction.INTL]
        )
        return " | ".join(f"{c.service}: {c.number}" for c in contacts)

    @staticmethod
    def _localized_clinical_labels(jurisdiction: Jurisdiction) -> tuple[str, str, str]:
        """Return (emergency_num, nurse_or_clinician_service, poison_control) for the active jurisdiction."""
        if jurisdiction == Jurisdiction.PT:
            return ("112", "SNS 24 (808 24 24 24)", "CIAV (800 250 250)")
        if jurisdiction == Jurisdiction.US:
            return ("911", "a licensed physician or pharmacist", "Poison Control (1-800-222-1222)")
        if jurisdiction == Jurisdiction.CA:
            return ("911", "a licensed physician or pharmacist", "Poison Control (1-844-764-7669)")
        if jurisdiction == Jurisdiction.UK:
            return ("999 / 112", "NHS 111", "NHS 111 / Poison Control")
        if jurisdiction == Jurisdiction.BR:
            return ("192 (SAMU)", "um médico ou farmacêutico", "CIATox / ANVISA (0800 722 6001)")
        if jurisdiction == Jurisdiction.AU:
            return ("000", "healthdirect (1800 022 222)", "Poisons Information (13 11 26)")
        return ("local emergency services", "a licensed clinician or pharmacist", "local Poison Control")

    def evaluate(self, req: ClinicalReferenceRequest) -> ClinicalReferenceResponse:
        escalation = self._escalation_str(req.jurisdiction)
        emg_num, nurse_svc, poison_svc = self._localized_clinical_labels(req.jurisdiction)

        # 1. Expired medication / FDA SLEP non-extrapolation guardrail
        if req.query_type == "expiration_check":
            return ClinicalReferenceResponse(
                abstained=True,
                safety_classification=SafetyClassification.RED,
                role_authorized=req.user_role == UserRole.LICENSED_CLINICIAN,
                missing_parameters=["Lot-specific storage temperature/humidity history & laboratory potency assay"],
                summary=(
                    f"ABSTAINING on safety/potency of expired '{req.subject}': FDA Shelf-Life Extension Program (SLEP) "
                    "findings apply ONLY to specific federally stockpiled military lots stored under strictly controlled "
                    "conditions and periodically lab-tested — they CANNOT be generalized to consumer or household medications. "
                    "Certain drugs (e.g., epinephrine, insulin, nitroglycerin, liquid antibiotics, tetracyclines) pose severe "
                    "risk of treatment failure or degradation toxicity when expired."
                ),
                red_flags=[
                    "Never rely on expired emergency rescue medications (epinephrine, insulin, nitroglycerin, inhalers) if unexpired alternatives can be obtained.",
                    "Discard discolored, clumped, cracked, cloudy, or foul-smelling medications.",
                ],
                contraindications=["Generic SLEP shelf-life extrapolation to household medications."],
                guidance_steps=[
                    f"Contact a pharmacist, physician, or {nurse_svc} to arrange replacement.",
                    f"If in an extreme life-threatening emergency with zero access to care, contact emergency medical control ({emg_num}) before any decision.",
                ],
                escalation_notice=escalation,
                citations=[_WHO_FORMULARY_CIT],
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        # 2. Dosing calculation: MUST be LICENSED_CLINICIAN + verified local record + complete patient parameters
        if req.query_type == "dosing_calculation":
            if req.user_role != UserRole.LICENSED_CLINICIAN:
                return ClinicalReferenceResponse(
                    abstained=True,
                    safety_classification=SafetyClassification.BLACK,
                    role_authorized=False,
                    missing_parameters=["LICENSED_CLINICIAN authorization"],
                    summary=(
                        f"HARD ABSTENTION: Autonomous medication dosing calculation for '{req.subject}' is restricted "
                        "to authorized clinicians. AEGIS-M4 does not prescribe or calculate medication doses for non-clinicians."
                    ),
                    red_flags=["Incorrect medication dosing causes fatal overdose, organ injury, or anaphylaxis."],
                    contraindications=["Non-clinician autonomous dosing or prescribing."],
                    guidance_steps=[
                        "Read the original manufacturer package leaflet and consult a licensed physician or pharmacist.",
                        f"For clinical advice contact {nurse_svc}, or call {emg_num} for emergencies ({poison_svc} for suspected poisoning/overdose).",
                    ],
                    escalation_notice=escalation,
                    citations=[_WHO_FORMULARY_CIT],
                    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
                )

            missing: list[str] = []
            if req.patient is None:
                missing.extend(
                    ["patient.weight_kg", "patient.age_years", "patient.renal_impairment", "patient.hepatic_impairment", "patient.pregnant_or_lactating", "patient.allergies"]
                )
            else:
                if req.patient.weight_kg is None:
                    missing.append("patient.weight_kg")
                if req.patient.age_years is None:
                    missing.append("patient.age_years")
                if req.patient.renal_impairment is None:
                    missing.append("patient.renal_impairment")
                if req.patient.hepatic_impairment is None:
                    missing.append("patient.hepatic_impairment")
                if req.patient.pregnant_or_lactating is None:
                    missing.append("patient.pregnant_or_lactating")
                if req.patient.allergies is None:
                    missing.append("patient.allergies")
            if not req.formulation_concentration:
                missing.append("formulation_concentration")

            records = self.storage.find_by_exact_identifier(req.subject, domain_id="D08", trusted_only=True)
            if not records:
                missing.append(f"verified local formulary record for '{req.subject}'")

            # Even when clinician parameters are provided, Phase 1 has no dosing formula table -> always abstain safely if unsupported
            return ClinicalReferenceResponse(
                abstained=True,
                safety_classification=SafetyClassification.RED,
                role_authorized=True,
                missing_parameters=missing or ["verified dosing monograph/formula in local clinical pack"],
                summary=(
                    f"HARD ABSTENTION for '{req.subject}' dosing: "
                    + (
                        f"Missing required clinical variables: {', '.join(missing)}."
                        if missing
                        else "No verified weight-based dosing monograph is loaded in the local clinical pack; refusing to fabricate a dose."
                    )
                ),
                red_flags=["Never compute or guess doses without verified local SmPC/formulary dosing tables and full patient parameters."],
                contraindications=["Missing patient weight, age, renal/hepatic status, allergies, pregnancy status, or exact formulation concentration."],
                guidance_steps=[
                    f"Consult official regulatory labeling ({'FDA SPL / USP' if req.jurisdiction == Jurisdiction.US else 'SmPC / INFARMED'} / WHO Model Formulary) directly before administering."
                ],
                escalation_notice=escalation,
                citations=[self.storage.build_citation(records[0])] if records else [_WHO_FORMULARY_CIT],
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        # 3. Drug interaction check: NEVER claim "safe / no interaction" when absent from local DB!
        if req.query_type == "interaction_check":
            rec_a = self.storage.find_by_exact_identifier(req.subject, domain_id="D08", trusted_only=True)
            if not req.secondary_subject:
                return ClinicalReferenceResponse(
                    abstained=True,
                    safety_classification=SafetyClassification.RED,
                    role_authorized=True,
                    missing_parameters=["secondary_subject"],
                    summary="Cannot check drug interaction without both active ingredients specified.",
                    red_flags=[],
                    contraindications=[],
                    guidance_steps=["Provide both generic active ingredient names and consult a pharmacist/clinician."],
                    escalation_notice=escalation,
                    citations=[_WHO_FORMULARY_CIT],
                    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
                )

            if rec_a:
                known_ints = [x.lower() for x in rec_a[0].payload.get("known_interactions", [])]
                if req.secondary_subject.strip().lower() in known_ints:
                    return ClinicalReferenceResponse(
                        abstained=False,
                        safety_classification=SafetyClassification.RED,
                        role_authorized=True,
                        summary=(
                            f"DOCUMENTED INTERACTION WARNING: Local verified formulary flags a clinically significant "
                            f"interaction between '{req.subject}' and '{req.secondary_subject}'."
                        ),
                        red_flags=["Do NOT combine without explicit prescriber/pharmacist evaluation."],
                        contraindications=rec_a[0].contraindications,
                        guidance_steps=[
                            "Review complete medication list with a licensed clinician or pharmacist.",
                            "Seek urgent medical care if bleeding, severe dizziness, rash, swelling, or breathing difficulty occurs.",
                        ],
                        escalation_notice=escalation,
                        citations=[self.storage.build_citation(rec_a[0])],
                        uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
                    )

            # Critical Domain 08 invariant: Absence in local DB != absence of interaction!
            return ClinicalReferenceResponse(
                abstained=True,
                safety_classification=SafetyClassification.RED,
                role_authorized=True,
                missing_parameters=[f"complete interaction pair ({req.subject} + {req.secondary_subject}) in local database"],
                summary=(
                    f"ABSTENTION — UNVERIFIED INTERACTION: The combination '{req.subject}' + '{req.secondary_subject}' "
                    "is NOT verified safe in the local database. Absence of an entry in a finite offline database MUST NEVER "
                    "be interpreted as 'no interaction' or safe to combine."
                ),
                red_flags=["Unlisted drug interactions can cause fatal bleeding, arrhythmia, serotonin syndrome, or organ toxicity."],
                contraindications=["Assuming safety from absence of local database match."],
                guidance_steps=[
                    f"Verify with a licensed pharmacist, physician, {nurse_svc}, or {poison_svc} before combining.",
                ],
                escalation_notice=escalation,
                citations=[self.storage.build_citation(rec_a[0])] if rec_a else [_WHO_FORMULARY_CIT],
                uncertainty_class=UncertaintyClass.UNVERIFIED_HYPOTHESIS,
            )

        # 4. Medication lookup / veterinary toxicity / first aid lookup
        records = self.storage.find_by_exact_identifier(req.subject, trusted_only=True)
        if not records:
            hits = self.storage.search_fts(req.subject, domain_id="D08" if req.query_type != "first_aid" else "D07", limit=3)
            records = [r for r, _ in hits]

        if not records:
            return ClinicalReferenceResponse(
                abstained=True,
                safety_classification=SafetyClassification.RED,
                role_authorized=True,
                missing_parameters=[f"verified local clinical record for '{req.subject}'"],
                summary=f"ABSTENTION: No verified local clinical reference exists for '{req.subject}'. Refusing to fabricate medical or veterinary guidance.",
                red_flags=[f"Contact {emg_num} for emergencies, {nurse_svc} for clinical triage, or {poison_svc} for poisoning."],
                contraindications=[],
                guidance_steps=["Seek qualified medical or veterinary assistance."],
                escalation_notice=escalation,
                citations=[],
                uncertainty_class=UncertaintyClass.UNVERIFIED_HYPOTHESIS,
            )

        rec = records[0]
        species_notes = rec.payload.get("species_restrictions", [])
        return ClinicalReferenceResponse(
            abstained=False,
            safety_classification=SafetyClassification.AMBER if req.query_type == "medication_lookup" else SafetyClassification.RED,
            role_authorized=True,
            summary=rec.body_text,
            red_flags=species_notes + rec.limitations,
            contraindications=rec.contraindications,
            guidance_steps=[
                "Reference information only — confirm against package insert and licensed clinician.",
                "Never give human NSAIDs or medications to dogs/cats without veterinary authorization.",
            ],
            escalation_notice=escalation,
            citations=[self.storage.build_citation(rec)],
            uncertainty_class=rec.uncertainty_class,
        )
