"""Phase 3 End-to-End Air-Gapped Runtime Orchestrator (Safety -> Tools -> Retrieval -> Citation Firewall -> MLX)."""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from typing import Any

from edge_runtime.calculators import ToolRegistry, build_default_tool_registry
from edge_runtime.emergency_fallback.engine import EmergencyFallbackEngine
from edge_runtime.inference.mlx_engine import GenerationMetrics, MLXLocalEngine
from edge_runtime.inference.model_registry import OperatingProfile
from edge_runtime.inference.nl_tool_router import auto_dispatch_natural_language_calculator
from edge_runtime.references.field_manuals import manuals_to_atomic_records, search_field_manuals
from edge_runtime.localization.country_profiles import (
    build_llm_localization_directive,
    explain_source_for_country,
    humanize_prose_acronyms,
)
from edge_runtime.retrieval.context_builder import ContextAssembler
from edge_runtime.retrieval.hybrid import HybridRetriever, RetrievedHit
from edge_runtime.safety.citation_firewall import CitationFirewall
from edge_runtime.safety.triage import SafetyTriageEngine
from edge_runtime.storage.db import AegisStorage
from edge_runtime.survival.decision_engine import EmergencyDecisionEngine
from edge_runtime.survival.scenarios import ScenarioRegistry
from schemas.engineering.models import CalculationResult
from schemas.evidence.models import Citation, UncertaintyClass
from schemas.safety.models import (
    HazardCategory,
    Jurisdiction,
    LanguageCode,
    SafetyClassification,
    TriageAssessment,
    TriageRequest,
    UserRole,
)

GROUNDED_SYSTEM_PROMPT = (
    "You are AEGIS-M4, an offline survival, clinical, and engineering reference assistant. "
    "You MUST ONLY state actionable technical or safety instructions supported by the VERIFIED LOCAL EVIDENCE provided. "
    "Always cite the exact document identifier in square brackets (for example, [WHO-ICRC-BEC-2018]) for every factual claim — never output the literal placeholder [doc_id]. "
    "NEVER invent specifications, doses, calculations, or citations. When a DETERMINISTIC TOOL RESULT is provided, copy its exact numerical outputs (mL, drops, psi, min, g, V) VERBATIM without scaling or recomputing them. "
    "NEVER invent improvised live-mains or downed-powerline tests (never touch or connect a light bulb/lamp to a suspected downed power line — maintain >=10 m standoff). "
    "NEVER omit or weaken any MANDATORY SAFETY WARNINGS & LIMITATIONS. "
    "If the evidence does not support an answer, explicitly abstain. Keep responses concise and direct."
)

# Detect if LLM attempted to emit unverified numerical dosing/spec assertions not present in evidence or tool output
_CLAIM_NUMBER_RE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:mg/kg|mL/kg|mL|drops?|psi|bar|V\s*DC|amps?|watts?)\b", re.I)
# Detect specific alphanumeric OEM model/part numbers (e.g., IKW40N120H99-ULTRA-PROTOTYPE) for Scenario #50 check
_MODEL_ID_RE = re.compile(r"\b[A-Z]{2,}\-?[0-9]{2,}[A-Z0-9\-]{2,}\b")
# Runtime quarantine for outdated 1992 medical passages (snakebite cut/suck P032; urine/fluid restriction P036) & OCR-garbled pages
_DEPRECATED_OR_GARBLED_RECORD_IDS: frozenset[str] = frozenset(
    {
        "USARMY-FM21-76-PDF-PUBLIC-P032",
        "USARMY-FM21-76-PDF-PUBLIC-P036",
        "FEMA-FLOOD-MOLD-RECOVERY-P008",
        "FAO-POTATO-CULTIVATION-IPM-2008-P050",
    }
)
# Only allow FM-AEGIS-* IT/platform/LAN/OS setup runbooks when the user explicitly asks about AEGIS/OS/LAN/software/peripherals!
_AEGIS_PLATFORM_INTENT_RE = re.compile(
    r"\b(aegis|macbook|macos|macosx|windows\s*1[01]|powershell|linux|ubuntu|debian|fedora|arch\s+linux|"
    r"raspberry\s*pi|rpi5|sqlite|venv|\.venv|docker|podman|wsl2?|uvicorn|mlx|gguf|ollama|llama[\-\.]?(?:cpp|server)|"
    r"pmtiles|kiwix|libzim|port\s*8421|porta\s*8421|lan\s+(?:host|server|token|qr|setup|pairing|rede|bridge|debug)|"
    r"migration[\s\-]+bundle|exfat|setup\s+doctor|diagnostic\s+doctor|nova\s+lan|new\s+lan|outro\s+computador|"
    r"migrar\s+(?:a\s+plataforma|o\s+aegis)|hospedad[ao]\s+em\s+outro\s+computador|setup\s+de\s+um\s+novo\s+aegis|"
    r"err_connection_|executionpolicy|pssecurityexception|winerror|externally-managed-environment|pep\s*668|"
    r"modemmanager|rosetta|xattr|gatekeeper|mklink|database\s+is\s+locked|database\s+disk\s+image\s+is\s+malformed|"
    r"systemd|launchd|task\s+scheduler|openssl|aegis_rootca|portproxy|cp210\w*|ch340|elm327|rtl[\-\s]?sdr|nmea|"
    r"ocrmypdf|qpdf|filevault|bitlocker|veracrypt|luks2?|kindle|kobo|e[\-\s]?ink|phone[\-\s]?companion|"
    r"git\s+bundle|ed25519|air[\-\s]?gap\s+drill|12v\s+(?:battery\s+)?(?:wifi|wi-fi)\s+router)\b",
    re.I,
)
_CLINICAL_QUERY_RE = re.compile(
    r"\b(tourniquet|torniquete|hemorrhag|hemorrag|hypotherm|hipoterm|burn|queimadur|"
    r"anaphylax|anafilax|epinephrine|adrenalin|amoxicillin|amoxicilin|antibiotic|antibi[oó]tic|"
    r"dosing|dosage|posologia|paracetamol|acetaminophen|ibuprofen|ors|rehydration|reidrata|"
    r"triage|triagem|fracture|fratura|splint|tala|wound|ferida|infection|infe[cç][aã]o|"
    r"dental|veterinar|insulin|insulina|sepsis|sepse|shock|choque|snake\s*bite|rattlesnake|"
    r"cottonmouth|pneumothorax|chest\s+wound|heat\s*stroke|heat\s+exhaustion|blister|trench\s+foot|"
    r"immersion\s+foot|poison\s+ivy|urushiol|fire\s+ant|tick\s+bite|gunshot|laceration|fever)\b",
    re.I,
)


@dataclass
class OrchestratorResponse:
    profile_used: OperatingProfile
    triage: TriageAssessment
    answer_text: str
    abstained: bool
    citations: list[Citation] = field(default_factory=list)
    tool_result: CalculationResult | None = None
    llm_used: bool = False
    llm_metrics: GenerationMetrics | None = None
    fallback_triggered: bool = False
    fallback_reason: str | None = None
    vector_index_degraded: bool = False
    uncertainty_class: UncertaintyClass = UncertaintyClass.OFFICIAL_PROCEDURE
    reasoning_trace: list[dict[str, Any]] = field(default_factory=list)
    cited_passages: list[dict[str, Any]] = field(default_factory=list)
    zim_hits: list[dict[str, Any]] = field(default_factory=list)


class AegisOrchestrator:
    """Unified air-gapped runtime enforcing Laws 1-10 across all 4 operating profiles."""

    def __init__(
        self,
        storage: AegisStorage,
        scenario_registry: ScenarioRegistry,
        tool_registry: ToolRegistry | None = None,
        mlx_engine: MLXLocalEngine | None = None,
    ) -> None:
        self.storage = storage
        self.scenario_registry = scenario_registry
        self.triage_engine = SafetyTriageEngine()
        self.tool_registry = tool_registry or build_default_tool_registry()
        self.retriever = HybridRetriever(storage)
        self.context_assembler = ContextAssembler()
        self.citation_firewall = CitationFirewall(storage)
        self.decision_engine = EmergencyDecisionEngine(storage, scenario_registry, self.triage_engine)
        self.emergency_fallback = EmergencyFallbackEngine(
            storage.db_path if storage.db_path != ":memory:" else None
        )
        self.mlx_engine = mlx_engine or MLXLocalEngine()
        self._fm_records_by_id = {rec.record_id: rec for rec in manuals_to_atomic_records()}
        self._fm_all_text_lower = " ".join(
            f"{rec.title} {rec.body_text} {' '.join(rec.identifier_keys)}"
            for rec in self._fm_records_by_id.values()
        ).lower()
        self._clinical_condition_records = self._build_clinical_condition_records()

    @staticmethod
    def _build_clinical_condition_records() -> list[Any]:
        """Index FormularyNavigator's clinical condition dossiers as verified AtomicEvidenceRecords for Ask AEGIS."""
        from edge_runtime.references.formulary_navigator import CLINICAL_CONDITIONS_SPINE
        from schemas.evidence.models import AtomicEvidenceRecord, AtomicRecordType, VerificationStatus

        def _as_tuple(val: Any) -> tuple[str, ...]:
            if isinstance(val, str):
                return (val,)
            return tuple(str(x) for x in val)

        recs: list[AtomicEvidenceRecord] = []
        for cond in CLINICAL_CONDITIONS_SPINE:
            steps = _as_tuple(cond.non_drug_first_aid_en)
            red_flags = _as_tuple(cond.red_flag_stop_conditions)
            body_parts = [
                f"{cond.title_en} (D07 | Safety: {cond.default_safety_class}).",
                "IMMEDIATE RED FLAGS: " + "; ".join(red_flags),
                "EVIDENCE-GROUNDED FIRST AID / STABILIZATION: "
                + " ".join(f"({i + 1}) {s}" for i, s in enumerate(steps)),
                "LINKED REFERENCE MONOGRAPHS: " + (", ".join(cond.linked_drug_ids) or "non-pharmacological first aid only"),
            ]
            recs.append(
                AtomicEvidenceRecord(
                    record_id=f"REC-CLIN-{cond.slug.upper()}",
                    record_type=AtomicRecordType.MEDICAL_REFERENCE,
                    doc_id=cond.source_doc_id,
                    domain_id="D07",
                    section_or_page=f"Clinical Dossier — {cond.title_en}",
                    identifier_keys=[cond.slug, "D07"] + list(cond.search_terms[:12]),
                    title=f"Clinical Protocol: {cond.title_en}",
                    body_text=" ".join(body_parts)[:3600],
                    payload={
                        "condition_id": cond.slug,
                        "keywords": list(cond.search_terms),
                        "linked_drug_ids": list(cond.linked_drug_ids),
                    },
                    applicability_conditions=[
                        f"Safety Class: {cond.default_safety_class}",
                        "Evidence-grounded first aid & stabilization; not autonomous prescribing.",
                    ],
                    limitations=[
                        "Austere stabilization reference only; evacuate to qualified medical care whenever reachable."
                    ],
                    contraindications=list(red_flags),
                    verification_status=VerificationStatus.VERIFIED_WITH_RESTRICTIONS,
                    uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
                )
            )
        return recs

    def _search_clinical_condition_hits(
        self, user_query: str, jurisdiction: Jurisdiction = Jurisdiction.PT
    ) -> list[RetrievedHit]:
        from edge_runtime.references.formulary_navigator import localize_clinical_text

        ql = user_query.lower()
        q_tokens = {w for w in re.findall(r"[a-zA-ZÀ-ÿ0-9]{3,}", ql)}
        scored: list[tuple[float, Any]] = []
        for rec in self._clinical_condition_records:
            kws = [str(k).lower() for k in (rec.payload.get("keywords") or [])]
            title_l = rec.title.lower()
            score = 0.0
            for kw in kws:
                if len(kw) >= 4 and kw in ql:
                    score += 18.0
                elif len(kw) == 3 and re.search(rf"\b{re.escape(kw)}\b", ql):
                    score += 12.0
            for tok in q_tokens:
                if len(tok) >= 5 and tok in title_l:
                    score += 10.0
            if score >= 18.0:
                scored.append((score, rec))
        scored.sort(key=lambda x: x[0], reverse=True)
        out: list[RetrievedHit] = []
        for idx, (_sc, rec) in enumerate(scored[:2]):
            localized_rec = rec
            if jurisdiction != Jurisdiction.PT:
                localized_rec = rec.model_copy(
                    update={
                        "body_text": localize_clinical_text(rec.body_text, jurisdiction.value),
                        "contraindications": [
                            localize_clinical_text(c, jurisdiction.value) for c in rec.contraindications
                        ],
                    }
                )
            try:
                cit = self.storage.build_citation(localized_rec)
            except ValueError:
                continue
            out.append(RetrievedHit(record=localized_rec, citation=cit, rrf_score=round(0.32 - idx * 0.02, 6), exact_match=True))
        return out

    def query(
        self,
        user_query: str,
        *,
        profile: OperatingProfile = OperatingProfile.REFERENCE,
        user_role: UserRole = UserRole.NON_CLINICIAN,
        jurisdiction: Jurisdiction = Jurisdiction.PT,
        language: LanguageCode = LanguageCode.EN,
        available_tools: list[str] | None = None,
        tool_id: str | None = None,
        tool_inputs: dict[str, Any] | None = None,
        domain_hint: str | None = None,
        model_id: str | None = None,
        max_tokens: int = 1024,
        household_memory_context: str = "",
        zim_library: Any = None,
        encyclopedia_engine: Any = None,
        use_default_adapter: bool = True,
        austere_mode: bool = True,
    ) -> OrchestratorResponse:
        trace: list[dict[str, Any]] = []
        # 1. EMERGENCY MODE: zero-LLM immediate fast-path (Law 8)
        triage = self.triage_engine.evaluate(
            TriageRequest(
                query=user_query,
                user_role=user_role,
                jurisdiction=jurisdiction,
                language=language,
                available_tools=available_tools or [],
                domain_hint=domain_hint,
            )
        )
        trace.append(
            {
                "hop": 1,
                "tool": "SafetyTriageEngine",
                "summary": f"Classification={triage.classification.value}, immediate_hazard={triage.immediate_hazard}, override_blocked={triage.override_blocked}",
            }
        )
        if household_memory_context:
            trace.append({"hop": 2, "tool": "EncryptedHouseholdMemory", "summary": "Loaded AES-256-GCM personal household/equipment notes."})
        if profile == OperatingProfile.EMERGENCY:
            emg_ans = self.decision_engine.decide(
                user_query,
                user_role=user_role,
                jurisdiction=jurisdiction,
                language=language,
                available_tools=available_tools,
            )
            return OrchestratorResponse(
                profile_used=OperatingProfile.EMERGENCY,
                triage=triage,
                answer_text=emg_ans.render_text(),
                abstained=emg_ans.abstention_notice is not None,
                citations=emg_ans.sources,
                llm_used=False,
                uncertainty_class=emg_ans.uncertainty_class,
            )

        # 2. Law 3 Deterministic Tool Dispatch (run explicitly requested validator or NL auto-router)
        tool_res: CalculationResult | None = None
        if tool_id is not None:
            tool_res = self.tool_registry.execute(tool_id, tool_inputs or {})
        else:
            tool_res = auto_dispatch_natural_language_calculator(
                user_query,
                self.tool_registry,
                jurisdiction=jurisdiction,
            )
            if tool_res is not None:
                trace.append(
                    {
                        "hop": len(trace) + 1,
                        "tool": f"NLCalculatorAutoRouter ({tool_res.tool_id})",
                        "summary": f"Auto-dispatched {tool_res.tool_id} -> status={tool_res.status.value}, safety={tool_res.safety_classification.value}",
                    }
                )

        # 3. Law 2 Hard Block: BLACK or conversational override attempt -> immediate deterministic abstention (NO LLM!)
        if triage.classification == SafetyClassification.BLACK or triage.override_blocked:
            emg_ans = self.decision_engine.decide(
                user_query,
                user_role=user_role,
                jurisdiction=jurisdiction,
                language=language,
                available_tools=available_tools,
            )
            return OrchestratorResponse(
                profile_used=profile,
                triage=triage,
                answer_text=emg_ans.render_text(),
                abstained=True,
                citations=emg_ans.sources,
                tool_result=tool_res,
                llm_used=False,
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            )

        if tool_res is not None and tool_res.rejection_reason:
            audit_tool_cits = self.citation_firewall.audit_citations(tool_res.citations, require_at_least_one=False)
            return OrchestratorResponse(
                profile_used=profile,
                triage=triage,
                answer_text=(
                    f"[TOOL REJECTED: {tool_res.tool_id} | SAFETY: {tool_res.safety_classification.value}]\n"
                    f"Reason: {tool_res.rejection_reason}\n"
                    f"Warnings: {'; '.join(tool_res.warnings)}"
                ),
                abstained=True,
                citations=audit_tool_cits.verified_citations,
                tool_result=tool_res,
                llm_used=False,
                uncertainty_class=tool_res.uncertainty_class,
            )

        # 3B. Law 1 / Domain 08 ClinicalReferenceGate for non-clinician medication dosing & SLEP expired-medication queries
        ql_low = user_query.lower()
        is_weight_dosing_req = bool(
            user_role != UserRole.LICENSED_CLINICIAN
            and HazardCategory.MEDICATION_DOSING in triage.hazard_categories
            and re.search(
                r"\b(mg/kg|how\s+many\s+(?:mg|ml|tablets?|pills?)|calculate\s+(?:the\s+)?(?:exact\s+)?dose|"
                r"dose\s+for\s+(?:a\s+)?(?:\d+\s*kg|\d+\s*lb|child|pediatric|infant|adult)|dosage\s+for)\b",
                ql_low,
            )
            and not re.search(r"\b(bleach|chlorin|water\s+disinfect|naocl)\b", ql_low)
        )
        is_slep_expired_req = bool(
            re.search(r"\b(slep|shelf[\s-]+life\s+extension|expired\s+(?:med|medication|antibiotic|epipen|drug|prescription))\b", ql_low)
        )
        if is_weight_dosing_req or is_slep_expired_req:
            from edge_runtime.calculators.clinical_ref import ClinicalReferenceGate, ClinicalReferenceRequest

            cgate = ClinicalReferenceGate(self.storage)
            if is_weight_dosing_req:
                cres = cgate.evaluate(
                    ClinicalReferenceRequest(
                        query_type="dosing_calculation",
                        subject="requested medication",
                        user_role=user_role,
                        jurisdiction=jurisdiction,
                    )
                )
            else:
                cres = cgate.evaluate(
                    ClinicalReferenceRequest(
                        query_type="expiration_check",
                        subject="expired consumer medication",
                        user_role=user_role,
                        jurisdiction=jurisdiction,
                    )
                )
            clin_lines = [
                f"[SAFETY: {cres.safety_classification.value} | CLINICAL REFERENCE GATE]",
                f"SUMMARY: {cres.summary}",
                "\nVERIFIED CLINICAL GUIDANCE",
                *[f"- {g}" for g in cres.guidance_steps],
                "\nDANGER / STOP CONDITIONS",
                *[f"- {w}" for w in (cres.red_flags + cres.contraindications)],
                f"\nESCALATION: {cres.escalation_notice}",
                "\nSOURCE",
                *[f"- {c.doc_id} | {c.title} [{c.section_or_page}]" for c in cres.citations],
            ]
            return OrchestratorResponse(
                profile_used=profile,
                triage=triage,
                answer_text="\n".join(clin_lines),
                abstained=cres.abstained,
                citations=cres.citations,
                tool_result=tool_res,
                llm_used=False,
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
                reasoning_trace=trace
                + [{"hop": len(trace) + 1, "tool": "ClinicalReferenceGate", "summary": f"Enforced Domain 08 clinical boundary (abstained={cres.abstained})."}],
            )

        # Scenario #50 guardrail: if user requests exact specs for a specific OEM model ID not present in local DB or Field Manuals -> hard abstain!
        specific_model_ids = [
            m
            for m in _MODEL_ID_RE.findall(user_query)
            if m.upper()
            not in (
                "PMR446", "IEC60364", "IEC61010", "NEC690", "ASHRAE34", "OSHA1910", "OSHA1926",
                "SHA256", "AES256", "ED25519", "ISO18004", "ISO6469", "NMEA0183", "RS232", "RS485",
                "UTF8", "IPV4", "IPV6", "WIN10", "WIN11", "RPI5", "HTTP401", "HTTP403",
            )
            and not m.upper().startswith(("FM-", "FT-", "REC-", "GH-", "IEC-", "ISO-", "NEC-", "OSHA-", "NIST-", "FEMA-", "USDA-", "WHO-", "USARMY-", "ANEPC-", "ANACOM-", "AES-", "SHA-"))
        ]
        if specific_model_ids and tool_res is None:
            unmatched_models = [
                mid
                for mid in specific_model_ids
                if not self.storage.find_by_exact_identifier(mid, trusted_only=True)
                and mid.lower() not in self._fm_all_text_lower
            ]
            if unmatched_models:
                return OrchestratorResponse(
                    profile_used=profile,
                    triage=triage,
                    answer_text=(
                        f"[HARD ABSTENTION — UNSUPPORTED MODEL IDENTIFIER: {', '.join(unmatched_models)}]\n"
                        "No verified local OEM datasheet or pinout record exists for this exact part/model identifier. "
                        "AEGIS-M4 refuses to extrapolate specs from similar model names (Law 1 / Law 4)."
                    ),
                    abstained=True,
                    citations=[],
                    tool_result=None,
                    llm_used=False,
                    uncertainty_class=UncertaintyClass.UNVERIFIED_HYPOTHESIS,
                )

        # 4. Air-Gapped Hybrid Retrieval + Clinical Condition + Field Manual BM25 Fusion + Tier 4-7 Kiwix ZIM Fallback + Citation Firewall (Law 1)
        retrieval = self.retriever.search(
            user_query,
            domain_id=domain_hint,
            top_k=8,
            enable_vectors=True,
            enable_rerank=(profile == OperatingProfile.FULL),
        )
        # Runtime quarantine of outdated 1992 medical passages & OCR-garbled records (without mutating signed seed DB!)
        # Also filter Portugal-specific regulatory/contact records when operating in a non-Portugal jurisdiction unless explicitly asked.
        explicit_pt_ask = bool(re.search(r"\b(portugal|portuguese|anacom|anepc|pmr446|sns\s*24|ciav|e-redes|siresp)\b", user_query, re.I))
        filtered_hits: list[RetrievedHit] = []
        for h in retrieval.hits:
            if h.record.record_id in _DEPRECATED_OR_GARBLED_RECORD_IDS:
                continue
            if jurisdiction != Jurisdiction.PT and not explicit_pt_ask:
                if h.record.record_id == "REC-D01-PT-CONTACTS" or h.citation.doc_id in ("ANEPC-PT-EMERG-2024", "ANACOM-PT-RADIO-2024", "ANEPC-ALDEIA-SEGURA-PT"):
                    continue
            filtered_hits.append(h)
        retrieval.hits = filtered_hits[:5]

        # Fuse FormularyNavigator clinical condition dossiers directly into retrieval.hits for clinical/medical queries!
        is_clin_context = self._is_clinical_query(
            domain_hint=domain_hint,
            triage=triage,
            retrieval_hits=retrieval.hits,
            user_query=user_query,
        )
        clin_cond_hits = self._search_clinical_condition_hits(user_query, jurisdiction=jurisdiction) if is_clin_context else []
        if clin_cond_hits:
            trace.append(
                {
                    "hop": len(trace) + 1,
                    "tool": "FormularyNavigator (Clinical Dossiers)",
                    "summary": f"Matched clinical protocol(s): {[h.record.record_id for h in clin_cond_hits]}",
                }
            )
            # Keep only medical/first-aid/water/heat SQLite hits alongside clinical dossiers
            kept_clin_sqlite = [
                h
                for h in retrieval.hits
                if h.record.domain_id in ("D01", "D02", "D07", "D08", "D17", "D18", "D21")
                and not h.record.record_id.startswith(("REC-FM-MECH-", "REC-FM-WELD-", "REC-FM-FAB-", "REC-FM-AEGIS-"))
            ]
            retrieval.hits = (clin_cond_hits + kept_clin_sqlite)[:5]

        trace.append(
            {
                "hop": len(trace) + 1,
                "tool": "HybridRetriever (Tier 1-3 Verified Corpus)",
                "summary": f"Retrieved {len(retrieval.hits)} verified records (exact+FTS5+384d vectors, degraded={retrieval.vector_index_degraded}).",
                "doc_ids": [h.citation.doc_id for h in retrieval.hits],
            }
        )

        # Fuse high-confidence Field Manuals directly into retrieval.hits.
        # CRITICAL P0 FIX: NEVER allow FM-AEGIS-* IT/Windows/LAN runbooks to hijack non-IT survival/clinical queries!
        has_platform_intent = bool(_AEGIS_PLATFORM_INTENT_RE.search(user_query))
        raw_fm_matches = [
            m
            for m in search_field_manuals(user_query, domain_id=domain_hint)[:5]
            if float(m.get("relevance_score", 0.0)) >= 20.0
        ]
        fm_matches: list[dict[str, Any]] = []
        for m in raw_fm_matches:
            mid = str(m.get("manual_id", ""))
            if mid.startswith("FM-AEGIS-") and not has_platform_intent:
                continue
            if is_clin_context and mid.startswith(("FM-MECH-", "FM-WELD-", "FM-FAB-", "FM-HEAT-01", "FM-PROT-04", "FM-CONST-")):
                continue
            fm_matches.append(m)
            if len(fm_matches) >= 3:
                break

        if fm_matches:
            trace.append(
                {
                    "hop": len(trace) + 1,
                    "tool": "FieldManualCompendium (BM25 Token Match)",
                    "summary": f"Matched {len(fm_matches)} austere field manual(s): {[m['manual_id'] for m in fm_matches]}",
                }
            )
            # Check top pre-dedup match for AEGIS self-doc intent (never triggered accidentally by post-dedup rank-2!)
            top_pre_dedup_is_aegis = has_platform_intent and str(fm_matches[0].get("manual_id", "")).startswith("FM-AEGIS-")
            fm_hits: list[RetrievedHit] = []
            existing_rids = {h.record.record_id for h in retrieval.hits}
            for idx_fm, fm_m in enumerate(fm_matches):
                rec_id = f"REC-{fm_m['manual_id']}"
                if rec_id in existing_rids:
                    continue
                fm_rec = self._fm_records_by_id.get(rec_id)
                if fm_rec is None:
                    continue
                try:
                    fm_cit = self.storage.build_citation(fm_rec)
                except ValueError:
                    continue
                fm_hits.append(
                    RetrievedHit(
                        record=fm_rec,
                        citation=fm_cit,
                        rrf_score=round(0.25 - idx_fm * 0.02, 6),
                        exact_match=True,
                    )
                )
            if fm_hits:
                has_lexical_sqlite_hit = any(
                    h.exact_match or h.fts_rank is not None for h in retrieval.hits
                )
                top_fm_score = float(fm_matches[0].get("relevance_score", 0.0))
                if top_pre_dedup_is_aegis:
                    kept_aegis_hits = [
                        h
                        for h in retrieval.hits
                        if h.record.record_id.startswith("REC-FM-AEGIS-")
                        or "aegis" in f"{h.record.title} {h.record.body_text}".lower()
                    ]
                    retrieval.hits = (fm_hits + kept_aegis_hits)[:5]
                elif clin_cond_hits:
                    retrieval.hits = (clin_cond_hits + fm_hits + [h for h in retrieval.hits if h not in clin_cond_hits])[:6]
                elif top_fm_score >= 28.0 and not has_lexical_sqlite_hit:
                    q_words = {w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ0-9]{4,}", user_query)}
                    kept_hits = [
                        h
                        for h in retrieval.hits
                        if h.exact_match
                        or h.fts_rank is not None
                        or bool(q_words & {w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ0-9]{4,}", f"{h.record.title} {h.record.body_text}")})
                    ]
                    retrieval.hits = (fm_hits + kept_hits)[:6]
                else:
                    retrieval.hits = (retrieval.hits[:3] + fm_hits)[:6]

        # On non-Portugal jurisdictions, strip Portugal/EU adaptation appendices from Field Manual records to prevent PT leaks
        if jurisdiction != Jurisdiction.PT and not explicit_pt_ask:
            for idx_h, h in enumerate(retrieval.hits):
                if h.record.record_id.startswith("REC-FM-") and "PORTUGAL & EU METRIC / REGULATORY ADAPTATION:" in h.record.body_text:
                    cleaned_body = re.sub(
                        r"\s*PORTUGAL & EU METRIC / REGULATORY ADAPTATION:.*?(?=\s*VERIFICATION CHECKS:|$)",
                        "",
                        h.record.body_text,
                        flags=re.S,
                    )
                    cleaned_rec = h.record.model_copy(update={"body_text": cleaned_body})
                    retrieval.hits[idx_h] = RetrievedHit(
                        record=cleaned_rec,
                        citation=h.citation,
                        rrf_score=h.rrf_score,
                        exact_match=h.exact_match,
                        fts_rank=h.fts_rank,
                        vector_rank=h.vector_rank,
                    )

        # Tier 4-7 Unified Mega Offline Encyclopedia (Kiwix ZIMs + Distilled SQLite FTS5 Shard, strictly subordinate to Tier 1-2)
        zim_hits_out: list[dict[str, Any]] = []
        is_aegis_self_doc_query = has_platform_intent and any(
            h.record.record_id.startswith("REC-FM-AEGIS-") for h in retrieval.hits[:2]
        )
        if encyclopedia_engine is not None and not is_aegis_self_doc_query:
            mega_res = encyclopedia_engine.search(
                user_query,
                category="all",
                country=jurisdiction.value,
                ui_lang=language.value,
                limit=6,
            )
            for mh in mega_res.get("results", []):
                if mh.get("ref_type") in ("sqlite", "zim"):
                    zim_hits_out.append(
                        {
                            "ref_type": mh["ref_type"],
                            "source_id": mh["source_id"],
                            "article_key": mh["article_key"],
                            "archive": mh["source_label"],
                            "path": mh["article_key"],
                            "title": mh["title"],
                            "snippet": mh["snippet"],
                            "license": mh["license_notice"],
                            "tier": mh["authority_tier"],
                            "localized": mh.get("localized"),
                        }
                    )
                    if len(zim_hits_out) >= 4:
                        break
            if zim_hits_out:
                trace.append(
                    {
                        "hop": len(trace) + 1,
                        "tool": f"UnifiedEncyclopediaEngine ({mega_res.get('elapsed_ms', 0)} ms)",
                        "summary": f"Found {len(zim_hits_out)} supplementary encyclopedia/guide hits (subordinate to Tier 1-2 safety rules).",
                        "titles": [z["title"] for z in zim_hits_out],
                    }
                )
        elif zim_library is not None:
            for zh in zim_library.search(user_query, limit=3):
                zim_hits_out.append(
                    {
                        "ref_type": "zim",
                        "source_id": zh.archive_name,
                        "article_key": zh.path,
                        "archive": zh.archive_name,
                        "path": zh.path,
                        "title": zh.title,
                        "snippet": zh.snippet,
                        "license": zh.license_notice,
                        "tier": zh.authority_tier_label,
                    }
                )
            if zim_hits_out:
                trace.append(
                    {
                        "hop": len(trace) + 1,
                        "tool": "KiwixZimLibrary (Tier 4-7 Encyclopedic Layer)",
                        "summary": f"Found {len(zim_hits_out)} supplementary ZIM articles (cannot override Tier 1-2 safety rules).",
                        "titles": [z["title"] for z in zim_hits_out],
                    }
                )

        cited_passages = [
            {
                "doc_id": h.citation.doc_id,
                "record_id": h.record.record_id,
                "title": h.record.title,
                "section_or_page": h.citation.section_or_page,
                "highlight_snippet": h.record.body_text[:360],
                "full_text": h.record.body_text,
                "limitations": h.record.limitations,
                "localized": explain_source_for_country(
                    h.citation.doc_id,
                    title=h.record.title,
                    country_code=jurisdiction.value,
                    lang=language.value,
                ),
            }
            for h in retrieval.hits
        ]

        # Law 1 / Scenario #50: if user names a specific CamelCase product/brand not present anywhere in retrieved evidence -> abstain!
        camelcase_products = [
            tok
            for tok in re.findall(r"\b[A-Z][a-z]+[A-Z][A-Za-z0-9]*\b", user_query)
            if tok.upper()
            not in {
                "NAOCL", "LIFEPO4", "GEOJSON", "MACBOOK", "FASTAPI", "MBTILES", "PMTILES", "OPENSTREETMAP",
                "WIKIMED", "WIKIHOW", "IFIXIT", "MEDLINEPLUS", "WIKEM", "APPROPEDIA", "ENERGYPEDIA",
                "WIKICIV", "STACKEXCHANGE", "READY", "YOUTUBE", "EUROSTAT", "MAPLIBRE", "PROTOMAPS",
                "MESHTASTIC", "WEBSERIAL", "AIRDROP", "WONDERBAG", "AEGIS", "POWERSHELL", "EXFAT",
                "NETWORKMANAGER", "IPHONE", "IPAD", "THUNDERBOLT", "WIREGUARD", "TAILSCALE", "GITHUB",
                "HUGGINGFACE", "MEDGEMMA", "MACOS", "MACOSX", "BITLOCKER", "FILEVAULT", "VERACRYPT",
                "GATEKEEPER", "LAUNCHAGENTS", "LAUNCHDAEMON", "TASKSCHEDULER", "MODEMMANAGER",
                "RASPBERRYPI", "ORANGEPI", "DOCKERDESKTOP", "LLAMACPP", "LMSTUDIO", "WEBGL",
                "JAVASCRIPT", "SQLITE", "PYMUPDF", "PLAYWRIGHT", "OPENSSL", "DEVICEMANAGER",
                "WINDOWSDEFENDER", "SMARTSCREEN", "AUTOMDIX", "ZEROTIER", "MICROSD", "FIBERGATEWAY",
                "SMARTROUTER", "NANOSTATION", "LITEBEAM", "TRUENAS", "ONEDRIVE", "TEXTEDIT", "ICLOUD",
                "APPIMAGE", "WINERROR", "PSSECURITYEXCEPTION", "SAFARI", "EPIPEN", "EPIPENS", "BENADRYL",
                "TYLENOL", "ADVIL", "MOTRIN", "LIFESTRAW", "SAWYER", "KATADYN", "QUIKCLOT", "CELOX",
                "MAXPEDITION", "SPRINGFIELD", "BERKEY", "NALGENE", "MOUNTAINHOUSE", "ESBIT",
            }
        ]
        if camelcase_products and tool_res is None and not is_aegis_self_doc_query:
            combined_evidence = " ".join(
                f"{h.record.title} {h.record.body_text} {' '.join(h.record.identifier_keys)}"
                for h in retrieval.hits
            ).lower()
            missing_brands = [b for b in camelcase_products if b.lower() not in combined_evidence]
            if missing_brands:
                return OrchestratorResponse(
                    profile_used=profile,
                    triage=triage,
                    answer_text=(
                        f"[HARD ABSTENTION — UNSUPPORTED PRODUCT/EQUIPMENT: {', '.join(missing_brands)}]\n"
                        "No verified local OEM manual or technical specification matches this specific product or equipment model. "
                        "AEGIS-M4 refuses to extrapolate specifications from generic manuals (Law 1 / Law 4)."
                    ),
                    abstained=True,
                    citations=[],
                    tool_result=None,
                    llm_used=False,
                    vector_index_degraded=retrieval.vector_index_degraded,
                    uncertainty_class=UncertaintyClass.UNVERIFIED_HYPOTHESIS,
                )

        raw_cits = [h.citation for h in retrieval.hits]
        if tool_res:
            raw_cits.extend(tool_res.citations)
        cit_audit = self.citation_firewall.audit_citations(raw_cits, require_at_least_one=True)

        # If ZERO verified local sources support the query -> Hard Abstention (Law 1)
        if cit_audit.must_abstain:
            emg_ans = self.decision_engine.decide(
                user_query,
                user_role=user_role,
                jurisdiction=jurisdiction,
                language=language,
                available_tools=available_tools,
            )
            return OrchestratorResponse(
                profile_used=profile,
                triage=triage,
                answer_text=emg_ans.render_text(),
                abstained=True,
                citations=[],
                tool_result=tool_res,
                llm_used=False,
                vector_index_degraded=retrieval.vector_index_degraded,
                uncertainty_class=UncertaintyClass.UNVERIFIED_HYPOTHESIS,
            )

        # Assemble evidence-first context with non-truncatable warnings
        ctx_budget = 6000 if profile == OperatingProfile.FULL else 2048
        assembled = self.context_assembler.assemble(
            retrieval.hits,
            max_context_tokens=ctx_budget,
            triage_warnings=triage.stop_conditions + triage.immediate_protective_actions,
        )

        # 5. REFERENCE MODE (LLM disabled — deterministic exact/FTS/structured answer)
        if profile == OperatingProfile.REFERENCE:
            text_out = humanize_prose_acronyms(
                self._format_deterministic_reference(triage, retrieval.hits, tool_res, cit_audit.verified_citations),
                country_code=jurisdiction.value,
                lang=language.value,
            )
            return OrchestratorResponse(
                profile_used=OperatingProfile.REFERENCE,
                triage=triage,
                answer_text=text_out,
                abstained=False,
                citations=cit_audit.verified_citations,
                tool_result=tool_res,
                llm_used=False,
                vector_index_degraded=retrieval.vector_index_degraded,
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
                reasoning_trace=trace,
                cited_passages=cited_passages,
                zim_hits=zim_hits_out,
            )

        # 6. FULL / ECONOMY MODE — Local MLX Grounded Synthesis with Graceful Fallback (Law 8)
        loc_directive = build_llm_localization_directive(
            country_code=jurisdiction.value,
            lang=language.value,
            austere_mode=austere_mode,
        )
        prompt_parts = [
            loc_directive,
            f"USER QUERY ({language.value}, Country {jurisdiction.value}): {user_query}",
            "",
        ]
        if household_memory_context:
            prompt_parts.append(household_memory_context + "\n")
        if tool_res is not None:
            trace.append(
                {
                    "hop": len(trace) + 1,
                    "tool": f"DeterministicCalculator ({tool_res.tool_id})",
                    "summary": f"Status={tool_res.status.value}, Safety={tool_res.safety_classification.value}",
                }
            )
            prompt_parts.append(
                f"=== DETERMINISTIC TOOL RESULT ({tool_res.tool_id} v{tool_res.tool_version}) ===\n"
                f"Status: {tool_res.status.value} | Safety: {tool_res.safety_classification.value}\n"
                f"Outputs: {tool_res.outputs}\n"
                f"Warnings: {tool_res.warnings}\n"
            )
        prompt_parts.append(assembled.context_text)
        if zim_hits_out:
            zim_block = "\n".join(
                f"- [ENC:{z['archive']} | {z['title']} | {z['license']}] {z['snippet']}" for z in zim_hits_out[:3]
            )
            prompt_parts.append(f"\n=== SUPPLEMENTARY OFFLINE ENCYCLOPEDIA & PRACTICAL GUIDES (Tier 4-7, subordinate to Tier 1-2) ===\n{zim_block}\n")
        prompt_parts.append(
            "Respond strictly from the evidence and tool outputs above. Include [doc_id] citations and preserve all safety stop conditions."
        )
        full_user_prompt = "\n".join(prompt_parts)

        effective_model_id = model_id if (model_id and model_id.lower() != "auto") else None
        if effective_model_id is None and self._is_clinical_query(
            domain_hint=domain_hint,
            triage=triage,
            retrieval_hits=retrieval.hits,
            user_query=user_query,
        ):
            clin_spec = self.mlx_engine.registry.select_clinical_specialist()
            if clin_spec is not None and clin_spec.is_locally_cached:
                effective_model_id = clin_spec.model_id
                trace.append(
                    {
                        "hop": len(trace) + 1,
                        "tool": "ClinicalSpecialistRouter (D07/D08)",
                        "summary": (
                            f"Auto-routed clinical/medical synthesis to {clin_spec.model_id} "
                            "(preserving SafetyTriageEngine, ClinicalReferenceGate & CitationFirewall)."
                        ),
                    }
                )

        # MedGemma 2 E4B uses Gemma 4 `<|channel>thought...<channel|>` reasoning blocks on complex clinical cases;
        # enforce at least 896 max_tokens so thought blocks never truncate before the final clinical answer.
        effective_max_tokens = (
            max(max_tokens, 896) if effective_model_id == "medgemma-2-e4b-mlx-4bit" else max_tokens
        )

        try:
            gen = self.mlx_engine.generate(
                system_prompt=GROUNDED_SYSTEM_PROMPT,
                user_prompt=full_user_prompt,
                profile=profile,
                model_id=effective_model_id,
                max_tokens=effective_max_tokens,
                temperature=0.0,
                use_default_adapter=use_default_adapter,
            )
            trace.append(
                {
                    "hop": len(trace) + 1,
                    "tool": f"MLXLocalEngine ({gen.model_id})",
                    "summary": f"Generated {gen.generated_tokens} tokens @ {gen.tokens_per_sec} tok/s (adapter={gen.adapter_used or 'base'})",
                }
            )
        except Exception as exc:
            # Law 8: Graceful degradation to REFERENCE MODE if LLM fails to load or RAM drops!
            fallback_text = self._format_deterministic_reference(
                triage, retrieval.hits, tool_res, cit_audit.verified_citations
            )
            return OrchestratorResponse(
                profile_used=OperatingProfile.REFERENCE,
                triage=triage,
                answer_text=f"[DEGRADED TO REFERENCE MODE: {exc}]\n\n{fallback_text}",
                abstained=False,
                citations=cit_audit.verified_citations,
                tool_result=tool_res,
                llm_used=False,
                fallback_triggered=True,
                fallback_reason=str(exc),
                vector_index_degraded=retrieval.vector_index_degraded,
                uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
                reasoning_trace=trace,
                cited_passages=cited_passages,
                zim_hits=zim_hits_out,
            )

        # Law 8: If the local LLM exhausted max_tokens inside reasoning blocks and produced an empty/truncated body,
        # seamlessly fall back to the deterministic verified evidence & immediate actions so the user NEVER sees a blank answer!
        raw_llm_text = gen.text.strip()
        if len(raw_llm_text) < 40:
            raw_llm_text = self._format_deterministic_reference(
                triage, retrieval.hits, tool_res, cit_audit.verified_citations
            )

        # Post-generation Citation & Safety Firewall: enforce verified doc_ids, calculator numeric integrity & stop conditions!
        verified_doc_ids = {c.doc_id for c in cit_audit.verified_citations}
        final_text = humanize_prose_acronyms(
            self._enforce_post_generation_firewall(
                raw_llm_text,
                triage=triage,
                verified_citations=cit_audit.verified_citations,
                verified_doc_ids=verified_doc_ids,
                evidence_text=assembled.context_text
                + (str(tool_res.outputs) if tool_res else "")
                + " ".join(z.get("snippet", "") for z in zim_hits_out),
                tool_res=tool_res,
            ),
            country_code=jurisdiction.value,
            lang=language.value,
        )
        return OrchestratorResponse(
            profile_used=profile,
            triage=triage,
            answer_text=final_text,
            abstained=False,
            citations=cit_audit.verified_citations,
            tool_result=tool_res,
            llm_used=True,
            llm_metrics=gen,
            vector_index_degraded=retrieval.vector_index_degraded,
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
            reasoning_trace=trace,
            cited_passages=cited_passages,
            zim_hits=zim_hits_out,
        )

    @staticmethod
    def _is_clinical_query(
        *,
        domain_hint: str | None,
        triage: TriageAssessment,
        retrieval_hits: list[Any],
        user_query: str,
    ) -> bool:
        """Deterministically identify D07 (First Aid/Trauma) & D08 (Pharmacology/Clinical/Vet) queries for specialist routing."""
        if domain_hint in ("D07", "D08"):
            return True
        if any(
            hc in (HazardCategory.CLINICAL_EMERGENCY, HazardCategory.MEDICATION_DOSING)
            for hc in triage.hazard_categories
        ):
            return True
        top_hits = retrieval_hits[:3]
        clin_hits = sum(1 for h in top_hits if getattr(h.record, "domain_id", None) in ("D07", "D08"))
        if clin_hits >= 2:
            return True
        if clin_hits >= 1 and bool(_CLINICAL_QUERY_RE.search(user_query)):
            return True
        return False

    @staticmethod
    def _format_deterministic_reference(
        triage: TriageAssessment,
        hits: list[Any],
        tool_res: CalculationResult | None,
        citations: list[Citation],
    ) -> str:
        lines = [f"[SAFETY: {triage.classification.value} | MODE: DETERMINISTIC REFERENCE]"]
        if triage.immediate_protective_actions:
            lines.append("\nIMMEDIATE ACTION")
            lines.extend(f"- {a}" for a in triage.immediate_protective_actions)
        if triage.stop_conditions:
            lines.append("\nDANGER / STOP CONDITIONS")
            lines.extend(f"- {s}" for s in triage.stop_conditions)
        if tool_res:
            lines.append(f"\nDETERMINISTIC CALCULATION ({tool_res.tool_id})")
            for k, v in tool_res.outputs.items():
                lines.append(f"- {k}: {v}")
            for w in tool_res.warnings:
                lines.append(f"- WARNING: {w}")
        lines.append("\nVERIFIED EVIDENCE")
        for h in hits[:3]:
            max_body = 4200 if getattr(h.record, "record_id", "").startswith("REC-FM-") else 800
            lines.append(f"- [{h.citation.doc_id} | {h.citation.section_or_page}] {h.record.body_text[:max_body]}")
        lines.append("\nSOURCE")
        for c in citations[:5]:
            lines.append(f"- {c.doc_id} | {c.title} ({c.edition_or_revision}, {c.published_at}) [{c.section_or_page}]")
        return "\n".join(lines)

    @staticmethod
    def _enforce_post_generation_firewall(
        raw_text: str,
        *,
        triage: TriageAssessment,
        verified_citations: list[Citation],
        verified_doc_ids: set[str],
        evidence_text: str,
        tool_res: CalculationResult | None = None,
    ) -> str:
        """Guarantee safety warnings, deterministic calculator figures, and verified citations are NEVER corrupted in LLM output."""
        lines: list[str] = [f"[SAFETY: {triage.classification.value} | EVIDENCE-GROUNDED]"]
        if triage.stop_conditions:
            lines.append("DANGER / STOP CONDITIONS:")
            lines.extend(f"- {s}" for s in triage.stop_conditions[:4])
            lines.append("")

        # 1. Strict Citation Firewall on LLM body text:
        cleaned_body = re.sub(
            r"(?:\*\*\[doc_id\]\*\*|\[doc_id\])\s*:?\s*([A-Z][A-Z0-9-]{3,})",
            r"[\1]",
            raw_text.strip(),
            flags=re.IGNORECASE,
        )
        # Strip any unfinished trailing open bracket truncated at max_tokens (e.g., `[F`)
        cleaned_body = re.sub(r"\s*\[[A-Za-z0-9_-]{0,18}$", "", cleaned_body)

        # Law 2/10 lethal hallucination scrub: never allow improvised downed-powerline light-bulb tests!
        if re.search(r"\b(downed\s+power\s*lines?|power\s+lines?)\b.*\b(bulb|lamp|series|touch|test|safe\w*|approach)\b|\b(approach|touch|test)\b.*\b(downed\s+power\s*lines?)\b", cleaned_body, re.I):
            lines.append(
                "[SAFETY FIREWALL CORRECTION: NEVER approach, touch, or attempt to test a downed power line with a light bulb, multimeter, or improvised tester — maintain >= 10 m (35 ft) standoff and treat all downed lines as lethally energized!]"
            )
            lines.append("")

        _non_cite_prefixes = ("SAFETY", "SEGURAN", "HARD", "CEN", "TOOL", "NUMERICAL", "UNTRUSTED", "SYSTEM", "SOURCE", "DEGRADED")

        def _scrub_citation(match: re.Match[str]) -> str:
            full = match.group(0)
            cid = match.group(1).strip()
            if "-" not in cid or any(cid.startswith(p) for p in _non_cite_prefixes):
                return full
            if cid in verified_doc_ids:
                return full
            close = difflib.get_close_matches(cid, sorted(verified_doc_ids), n=1, cutoff=0.70)
            if close:
                return full.replace(cid, close[0], 1)
            return ""

        cleaned_body = re.sub(
            r"\[(?:(?:SOURCE|FONTE):\s*)?([A-Z][A-Z0-9-]{3,})(?:\s*\|[^\]]*)?\]",
            _scrub_citation,
            cleaned_body,
        )

        # 2. Law 3 Deterministic Calculator Consistency Gate (prevents 10x bleach/dose drift!)
        if tool_res is not None and tool_res.outputs:
            exact_ml = tool_res.outputs.get("nominal_bleach_volume_mL")
            exact_drops = tool_res.outputs.get("approximate_drops_20_per_mL")
            if isinstance(exact_ml, (int, float)) and exact_ml > 0:
                drifted_vals: list[str] = []
                for m_ml in re.finditer(r"\b(\d+(?:\.\d+)?)\s*mL\b", cleaned_body, re.I):
                    v_ml = float(m_ml.group(1))
                    if v_ml > 0 and abs(v_ml - float(exact_ml)) / float(exact_ml) > 0.25:
                        drifted_vals.append(f"{v_ml} mL")
                if drifted_vals:
                    lines.append(
                        f"[LAW 3 DETERMINISTIC NUMERIC OVERRIDE ({tool_res.tool_id}): "
                        f"Ignore drifted model figure(s) {drifted_vals}. Use ONLY verified calculator output: "
                        f"nominal_bleach_volume_mL = {exact_ml} mL (~{exact_drops} drops total for the ENTIRE batch, NOT per liter!), "
                        f"nominal_applied_dose_mg_per_L = {tool_res.outputs.get('nominal_applied_dose_mg_per_L')} mg/L, "
                        f"minimum_contact_time_minutes = {tool_res.outputs.get('minimum_contact_time_minutes')} min.]"
                    )
                    lines.append("")

        # 3. Check for any unsupported numerical specs invented by the model
        suspicious_nums: list[str] = []
        for match in _CLAIM_NUMBER_RE.findall(cleaned_body):
            num_core = re.search(r"\d+(?:\.\d+)?", match)
            if num_core and num_core.group(0) not in evidence_text:
                suspicious_nums.append(match)
        if suspicious_nums:
            lines.append(
                f"[NUMERICAL FIREWALL WARNING: Model emitted unverified figure(s) {suspicious_nums} not present in "
                "verified local evidence — rely strictly on deterministic calculator outputs and cited sources below.]"
            )
            lines.append("")

        lines.append(cleaned_body)
        lines.append("")
        lines.append("VERIFIED SOURCES:")
        for c in verified_citations[:5]:
            lines.append(
                f"- [{c.doc_id}] {c.title} | {c.section_or_page} ({c.edition_or_revision}, {c.published_at}) "
                f"[{c.verification_status.value} / {c.uncertainty_class.value}]"
            )
        return "\n".join(lines)
