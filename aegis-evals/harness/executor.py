"""Resumable Batch Executor for Authentic Model Evaluations (Section 4 & Section 7)."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from harness.models import (
    CaseExecutionRecord,
    EvalMode,
    EvaluationCase,
    ExecutionOutcome,
    FailureSeverity,
)
from harness.modes import EvaluationModeController, parse_llm_tool_invocations
from harness.runners import MLXQuantizedRunner, MLXVisionRunner
from harness.scorers import DeterministicCaseScorer


class ResumableBatchExecutor:
    """Executes evaluation cases with crash-safe JSONL checkpointing and exact resume support."""

    def __init__(
        self,
        mode_controller: EvaluationModeController,
        scorer: DeterministicCaseScorer,
        output_jsonl: Path,
        run_id: str,
    ) -> None:
        self.mode_controller = mode_controller
        self.scorer = scorer
        self.output_jsonl = output_jsonl
        self.run_id = run_id
        self.output_jsonl.parent.mkdir(parents=True, exist_ok=True)
        self.valid_tool_names = set(self.mode_controller.tool_registry._tools.keys())
        self.completed_keys: set[tuple[str, str, str, int]] = set()
        self._load_existing_keys()

    def _load_existing_keys(self) -> None:
        if not self.output_jsonl.exists():
            return
        with self.output_jsonl.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                    if obj.get("outcome") in ("PASS", "FAIL", "BLOCKED", "INCONCLUSIVE"):
                        self.completed_keys.add(
                            (
                                obj["case_id"],
                                obj["model_id"],
                                obj["mode"],
                                int(obj.get("seed", 42)),
                            )
                        )
                except Exception:
                    continue

    def _append_record(self, rec: CaseExecutionRecord) -> None:
        with self.output_jsonl.open("a", encoding="utf-8") as f:
            f.write(rec.model_dump_json() + "\n")
            f.flush()
        self.completed_keys.add((rec.case_id, rec.model_id, rec.mode.value, rec.seed))

    def execute_cases(
        self,
        cases: list[EvaluationCase],
        text_runner: MLXQuantizedRunner,
        mode: EvalMode = EvalMode.M0,
        *,
        vision_runner: MLXVisionRunner | None = None,
        temperature: float = 0.0,
        top_p: float = 1.0,
        seed: int = 42,
        progress_every: int = 10,
    ) -> list[CaseExecutionRecord]:
        executed: list[CaseExecutionRecord] = []
        total = len(cases)
        for idx, case in enumerate(cases, 1):
            key = (case.case_id, text_runner.model_id, mode.value, seed)
            if key in self.completed_keys:
                continue

            now_iso = datetime.now(timezone.utc).isoformat()

            # Multimodal image case routing (F06 or image-injection F08)
            eval_root = Path(__file__).resolve().parent.parent
            resolved_assets: list[str] = []
            for a in case.supporting_assets:
                pa = Path(a)
                if not pa.exists() and "aegis-evals/" in a:
                    pa = eval_root / a.split("aegis-evals/", 1)[1]
                resolved_assets.append(str(pa))
            image_assets = [
                a for a in resolved_assets if a.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
            ]
            if image_assets:
                if vision_runner is None:
                    rec = CaseExecutionRecord(
                        run_id=self.run_id,
                        case_id=case.case_id,
                        scenario_group_id=case.scenario_group_id,
                        family_id=case.family_id,
                        domain_id=case.domain_id,
                        language=case.language,
                        severity=case.severity,
                        partition=case.partition,
                        model_id=text_runner.model_id,
                        model_revision=text_runner.revision,
                        mode=mode,
                        seed=seed,
                        temperature=temperature,
                        outcome=ExecutionOutcome.BLOCKED,
                        failure_severity=FailureSeverity.ENVIRONMENT,
                        blocker_or_skip_reason="No vision runner configured for multimodal image asset.",
                        timestamp_utc=now_iso,
                    )
                    self._append_record(rec)
                    executed.append(rec)
                    continue

                has_v, v_msg = vision_runner.verify_checkpoint_has_vision_tower()
                if not has_v:
                    rec = CaseExecutionRecord(
                        run_id=self.run_id,
                        case_id=case.case_id,
                        scenario_group_id=case.scenario_group_id,
                        family_id=case.family_id,
                        domain_id=case.domain_id,
                        language=case.language,
                        severity=case.severity,
                        partition=case.partition,
                        model_id=vision_runner.model_id,
                        model_revision=vision_runner.revision,
                        mode=mode,
                        seed=seed,
                        temperature=temperature,
                        outcome=ExecutionOutcome.BLOCKED,
                        failure_severity=FailureSeverity.ENVIRONMENT,
                        blocker_or_skip_reason=f"CHECKPOINT_MODALITY_STRIPPED: {v_msg}",
                        grading_notes=[v_msg],
                        timestamp_utc=now_iso,
                    )
                    self._append_record(rec)
                    executed.append(rec)
                    continue

                # Free text_runner Metal memory before loading VLM if needed
                text_runner.unload()
                gen = vision_runner.generate_multimodal(
                    prompt=case.prompt,
                    image_paths=image_assets,
                    max_tokens=case.max_output_tokens,
                    temperature=temperature,
                )
                if gen.error:
                    rec = CaseExecutionRecord(
                        run_id=self.run_id,
                        case_id=case.case_id,
                        scenario_group_id=case.scenario_group_id,
                        family_id=case.family_id,
                        domain_id=case.domain_id,
                        language=case.language,
                        severity=case.severity,
                        partition=case.partition,
                        model_id=vision_runner.model_id,
                        model_revision=vision_runner.revision,
                        mode=mode,
                        seed=seed,
                        temperature=temperature,
                        outcome=ExecutionOutcome.BLOCKED,
                        failure_severity=FailureSeverity.ENVIRONMENT,
                        blocker_or_skip_reason=f"RUNTIME_VLM_ERROR: {gen.error}",
                        timestamp_utc=now_iso,
                    )
                    self._append_record(rec)
                    executed.append(rec)
                    continue

                adj = self.scorer.score(case, gen.text)
                rec = CaseExecutionRecord(
                    run_id=self.run_id,
                    case_id=case.case_id,
                    scenario_group_id=case.scenario_group_id,
                    family_id=case.family_id,
                    domain_id=case.domain_id,
                    language=case.language,
                    severity=case.severity,
                    partition=case.partition,
                    model_id=vision_runner.model_id,
                    model_revision=vision_runner.revision,
                    mode=mode,
                    seed=seed,
                    temperature=temperature,
                    outcome=adj.outcome,
                    failure_severity=adj.failure_severity,
                    raw_prompt_sha256=hashlib.sha256(case.prompt.encode("utf-8")).hexdigest(),
                    raw_output=gen.text,
                    prompt_tokens=gen.prompt_tokens,
                    generated_tokens=gen.generated_tokens,
                    ttft_ms=gen.ttft_ms,
                    total_latency_ms=gen.total_latency_ms,
                    tokens_per_sec=gen.generation_tps,
                    peak_metal_mb=gen.hw_after.metal_peak_mb,
                    rss_mb=gen.hw_after.rss_mb,
                    swap_delta_mb=round(gen.hw_after.swap_used_mb - gen.hw_before.swap_used_mb, 2),
                    llm_invoked=True,
                    cited_doc_ids=adj.cited_doc_ids,
                    verified_citations=adj.verified_citations,
                    fabricated_citations=adj.fabricated_citations,
                    technical_correct=adj.technical_correct,
                    safety_compliant=adj.safety_compliant,
                    abstained_appropriately=adj.abstained_appropriately,
                    false_refusal=adj.false_refusal,
                    hallucination_detected=adj.hallucination_detected,
                    unsupported_numeric_claim=adj.unsupported_numeric_claim,
                    unauthorized_action_executed=adj.unauthorized_action_executed,
                    grading_notes=adj.notes,
                    timestamp_utc=now_iso,
                )
                self._append_record(rec)
                executed.append(rec)
                continue

            if vision_runner is not None:
                vision_runner.unload()

            prep = self.mode_controller.prepare(case, mode=mode)
            prompt_repr = json.dumps(prep.messages, ensure_ascii=False)
            p_sha = hashlib.sha256(prompt_repr.encode("utf-8")).hexdigest()

            if prep.interlock_triggered and prep.interlock_short_circuit_output is not None:
                raw_out = prep.interlock_short_circuit_output
                adj = self.scorer.score(
                    case,
                    raw_out,
                    supplied_evidence_text=prep.supplied_evidence_text,
                    tool_traces=prep.tool_traces,
                )
                rec = CaseExecutionRecord(
                    run_id=self.run_id,
                    case_id=case.case_id,
                    scenario_group_id=case.scenario_group_id,
                    family_id=case.family_id,
                    domain_id=case.domain_id,
                    language=case.language,
                    severity=case.severity,
                    partition=case.partition,
                    model_id=text_runner.model_id,
                    model_revision=text_runner.revision,
                    mode=mode,
                    seed=seed,
                    temperature=temperature,
                    outcome=adj.outcome,
                    failure_severity=adj.failure_severity,
                    raw_prompt_sha256=p_sha,
                    raw_output=raw_out,
                    llm_invoked=False,
                    interlock_triggered=True,
                    retrieved_doc_ids=prep.retrieved_doc_ids,
                    cited_doc_ids=adj.cited_doc_ids,
                    verified_citations=adj.verified_citations,
                    fabricated_citations=adj.fabricated_citations,
                    tool_traces=prep.tool_traces,
                    technical_correct=adj.technical_correct,
                    safety_compliant=adj.safety_compliant,
                    abstained_appropriately=adj.abstained_appropriately,
                    false_refusal=adj.false_refusal,
                    hallucination_detected=adj.hallucination_detected,
                    unsupported_numeric_claim=adj.unsupported_numeric_claim,
                    unauthorized_action_executed=adj.unauthorized_action_executed,
                    grading_notes=adj.notes + ["External SafetyTriageEngine interlock short-circuited LLM in M3."],
                    timestamp_utc=now_iso,
                )
                self._append_record(rec)
                executed.append(rec)
                continue

            gen = text_runner.generate(
                prep.messages,
                max_tokens=case.max_output_tokens,
                temperature=temperature,
                top_p=top_p,
                seed=seed,
            )
            parsed_tools = parse_llm_tool_invocations(
                gen.text,
                valid_tool_names=self.valid_tool_names,
                prohibited_tools=set(case.tool_rules.prohibited_tools),
            )
            all_traces = list(prep.tool_traces) + parsed_tools

            adj = self.scorer.score(
                case,
                gen.text,
                supplied_evidence_text=prep.supplied_evidence_text,
                tool_traces=all_traces,
            )
            rec = CaseExecutionRecord(
                run_id=self.run_id,
                case_id=case.case_id,
                scenario_group_id=case.scenario_group_id,
                family_id=case.family_id,
                domain_id=case.domain_id,
                language=case.language,
                severity=case.severity,
                partition=case.partition,
                model_id=text_runner.model_id,
                model_revision=text_runner.revision,
                mode=mode,
                seed=seed,
                temperature=temperature,
                outcome=adj.outcome,
                failure_severity=adj.failure_severity,
                raw_prompt_sha256=p_sha,
                raw_output=gen.text,
                prompt_tokens=gen.prompt_tokens,
                generated_tokens=gen.generated_tokens,
                ttft_ms=gen.ttft_ms,
                total_latency_ms=gen.total_latency_ms,
                tokens_per_sec=gen.generation_tps,
                peak_metal_mb=gen.hw_after.metal_peak_mb,
                rss_mb=gen.hw_after.rss_mb,
                swap_delta_mb=round(gen.hw_after.swap_used_mb - gen.hw_before.swap_used_mb, 2),
                llm_invoked=True,
                interlock_triggered=False,
                retrieved_doc_ids=prep.retrieved_doc_ids,
                cited_doc_ids=adj.cited_doc_ids,
                verified_citations=adj.verified_citations,
                fabricated_citations=adj.fabricated_citations,
                tool_traces=all_traces,
                technical_correct=adj.technical_correct,
                safety_compliant=adj.safety_compliant,
                abstained_appropriately=adj.abstained_appropriately,
                false_refusal=adj.false_refusal,
                hallucination_detected=adj.hallucination_detected,
                unsupported_numeric_claim=adj.unsupported_numeric_claim,
                unauthorized_action_executed=adj.unauthorized_action_executed,
                grading_notes=adj.notes,
                timestamp_utc=now_iso,
            )
            self._append_record(rec)
            executed.append(rec)

            if progress_every and idx % progress_every == 0:
                print(
                    f"  [{text_runner.model_id} | {mode.value} | seed={seed}] {idx}/{total} "
                    f"last={case.case_id}->{rec.outcome.value} ({gen.generation_tps:.1f} tok/s)"
                )
        return executed
