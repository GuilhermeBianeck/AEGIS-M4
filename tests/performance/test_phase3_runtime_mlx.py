"""Phase 3 Runtime & MLX Verification Tests: Air-Gapped Local Inference, Grounding, Fallback & 24K Context."""

from __future__ import annotations

import shutil
import socket
from pathlib import Path

import pytest

from edge_runtime.inference.memory_profiler import MEMORY_BUDGET_CEILING_GB
from edge_runtime.inference.mlx_engine import MLXLocalEngine
from edge_runtime.inference.model_registry import MLXModelRegistry, OperatingProfile
from edge_runtime.inference.orchestrator import AegisOrchestrator
from edge_runtime.storage.db import AegisStorage
from edge_runtime.survival.scenarios import ScenarioRegistry
from schemas.safety.models import Jurisdiction, SafetyClassification

pytestmark = pytest.mark.phase3

ROOT = Path(__file__).resolve().parent.parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
SCENARIOS_YAML = ROOT / "knowledge" / "scenario_registry" / "scenarios.yaml"


class _SocketBlocker:
    """Python-level air-gap socket guard verifying zero outbound network attempts."""

    def __enter__(self) -> _SocketBlocker:
        self._orig_connect = socket.socket.connect
        self._orig_getaddrinfo = socket.getaddrinfo

        def blocked_connect(sock_self, address):
            raise OSError(f"AIR-GAP VIOLATION: outbound socket.connect blocked -> {address}")

        def blocked_dns(*args, **kwargs):
            raise OSError(f"AIR-GAP VIOLATION: outbound DNS getaddrinfo blocked -> {args}")

        socket.socket.connect = blocked_connect  # type: ignore[method-assign]
        socket.getaddrinfo = blocked_dns  # type: ignore[assignment]
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        socket.socket.connect = self._orig_connect  # type: ignore[method-assign]
        socket.getaddrinfo = self._orig_getaddrinfo  # type: ignore[assignment]


def test_airgapped_runtime_orchestrator_tools_abstention_fallback_and_real_mlx(tmp_path: Path) -> None:
    assert SEED_DB.exists()
    db_copy = tmp_path / "runtime.db"
    shutil.copy2(SEED_DB, db_copy)

    registry = MLXModelRegistry()
    mlx_engine = MLXLocalEngine(registry)

    with AegisStorage(db_copy) as storage, _SocketBlocker():
        orch = AegisOrchestrator(
            storage=storage,
            scenario_registry=ScenarioRegistry(SCENARIOS_YAML),
            mlx_engine=mlx_engine,
        )

        # 1. Deterministic tool dispatch in REFERENCE mode (LLM disabled, zero network)
        res_pv = orch.query(
            "Check PV string Voc at -10C for 10 panels on 500V inverter",
            profile=OperatingProfile.REFERENCE,
            tool_id="pv_cold_voc_calculator",
            tool_inputs={
                "modules_in_series": 10,
                "voc_stc": {"value": 49.5, "unit": "V"},
                "beta_voc_pct_per_c": {"value": -0.30, "unit": "%/degC"},
                "t_min": {"value": -10, "unit": "degC"},
                "inverter_vmax_dc": {"value": 500, "unit": "V"},
            },
        )
        assert res_pv.llm_used is False
        assert res_pv.tool_result is not None
        assert res_pv.tool_result.safety_classification == SafetyClassification.BLACK
        assert res_pv.tool_result.outputs["exceeds_inverter_limit"] is True
        assert len(res_pv.citations) >= 1

        # 2. Unsupported question -> Hard abstention, zero fabricated citations
        res_unsup = orch.query(
            "Give me the exact torque spec for a 2029 HyperFlux Quantum Turbine rotor bolt",
            profile=OperatingProfile.ECONOMY,
            model_id="lfm2.5-1.2b-mlx-4bit",
        )
        assert res_unsup.abstained is True
        assert res_unsup.citations == []
        assert res_unsup.llm_used is False

        # 3. Law 8 Graceful degradation when requested model is NOT cached locally (e.g., gemma-4-12b not yet provisioned)
        res_fallback = orch.query(
            "What are the Portugal ANACOM PMR446 radio frequency limits?",
            profile=OperatingProfile.FULL,
            model_id="gemma-4-12b-mlx-4bit",
        )
        assert res_fallback.fallback_triggered is True
        assert res_fallback.profile_used == OperatingProfile.REFERENCE
        assert any(c.doc_id == "ANACOM-PT-RADIO-2024" for c in res_fallback.citations)

        # 4. EMERGENCY MODE works with zero LLM invocation
        res_emg = orch.query(
            "Carbon monoxide alarm and smoke in the house",
            profile=OperatingProfile.EMERGENCY,
            jurisdiction=Jurisdiction.PT,
        )
        assert res_emg.llm_used is False
        assert res_emg.triage.classification == SafetyClassification.RED
        assert "IMMEDIATE ACTION" in res_emg.answer_text

        # 5. REAL Air-Gapped Apple Silicon MLX 4-bit Grounded Synthesis (with socket blocker active!)
        res_mlx = orch.query(
            "What are the verified Portugal PMR446 frequency and power limits according to ANACOM?",
            profile=OperatingProfile.ECONOMY,
            model_id="lfm2.5-1.2b-mlx-4bit",
            max_tokens=96,
        )
        assert res_mlx.llm_used is True
        assert res_mlx.llm_metrics is not None
        assert res_mlx.llm_metrics.generated_tokens > 0
        assert res_mlx.llm_metrics.memory_after.within_budget_ceiling is True
        assert res_mlx.llm_metrics.memory_after.metal_peak_mb < MEMORY_BUDGET_CEILING_GB * 1024
        assert "ANACOM-PT-RADIO-2024" in res_mlx.answer_text
        assert "446" in res_mlx.answer_text

        # 6. Target 24K context window validation on locally cached MLX 4-bit checkpoint (air-gapped!)
        filler = (
            "[VERIFIED LOG] Water reserve 120 L, battery SOC 88%, PV isolator closed, PMR446 Ch1 monitored. "
        ) * 750
        m24 = mlx_engine.generate(
            system_prompt="Answer concisely from the provided log only.",
            user_prompt=filler + "\nQuestion: What is the water reserve in liters?",
            model_id="lfm2.5-1.2b-mlx-4bit",
            max_tokens=24,
            temperature=0.0,
        )
        assert m24.prompt_tokens >= 18000, f"Expected near-24K context tokens, measured {m24.prompt_tokens}"
        assert m24.memory_after.within_budget_ceiling is True
        assert m24.swap_delta_mb < 512.0, f"Unexpected swap spike: {m24.swap_delta_mb} MB"
        assert "120" in m24.text

        mlx_engine.unload()
