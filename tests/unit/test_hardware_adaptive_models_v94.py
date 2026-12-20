"""AEGIS-M4 v9.4.0 — Computer-Agnostic Hardware-Adaptive Model Provisioning & Multi-Backend Tests.

Verifies:
1. Accurate model-tier & backend selection across 12 distinct computer archetypes:
   - Raspberry Pi 4 (4 GB RAM) -> ZERO_LLM Deterministic Reference Mode
   - Raspberry Pi 5 / Linux laptop (8 GB RAM, CPU-only) -> Qwen 2.5 3B GGUF
   - Windows / Linux 16 GB laptop (CPU-only) -> Qwen 2.5 7B GGUF + 3B economy
   - Linux 32 GB 8-core server (CPU-only) -> Qwen 2.5 14B GGUF (pragmatic CPU cap, never 70B crawl)
   - Windows RTX 4060 8 GB VRAM -> Qwen 2.5 7B GGUF (full GPU offload)
   - Windows RTX 4070 12 GB VRAM -> Qwen 2.5 14B GGUF (full GPU offload)
   - Windows RTX 4090 24 GB VRAM -> Qwen 2.5 32B GGUF + 7B/12B economy
   - Linux Dual RTX 3090 48 GB VRAM -> Llama 3.3 70B GGUF
   - Linux A100 80 GB VRAM -> Qwen 2.5 72B GGUF
   - Apple Silicon 8 GB M1/M2 Air -> AEGIS-E4B MLX (never 12B swap!)
   - Apple Silicon 16 GB M4/M5 Pro -> AEGIS-12B + AEGIS-E4B + MedGemma 2 E4B MLX
   - Apple Silicon 36 GB M3/M4 Max -> Qwen 2.5 32B MLX + AEGIS-12B + MedGemma 2 E4B
   - Apple Silicon 128 GB Mac Studio Ultra -> Qwen 2.5 72B MLX + AEGIS-12B + MedGemma 2 E4B
2. Disk-space safety guard (automatic step-down & clear warning when disk is tight).
3. Commercial-only filter (excludes HAI-DEF MedGemma).
4. Local `.gguf` discovery (named + custom user-dropped `.gguf`) & `hardware_model_plan.json` routing.
5. Native `llama_cpp` dispatch + Loopback-only `127.0.0.1` auto-model discovery + Law 7 external URL block.
6. Cross-platform memory ceiling scaling (`dynamic_memory_budget_gb`) & AC-desktop battery telemetry.
7. CLI `scripts/auto_provision_models.py --inspect --json` & FastAPI `/api/system/hardware-profile`, `/api/health`, LAN 403 guard.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import types
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from edge_runtime.inference.hardware_profiler import (
    GPUDevice,
    HardwareProfile,
    HardwareTier,
    InferenceBackend,
    detect_host_hardware,
    recommend_models_for_hardware,
)
from edge_runtime.inference.memory_profiler import (
    MEMORY_BUDGET_CEILING_GB,
    capture_memory_snapshot,
    dynamic_memory_budget_gb,
)
from edge_runtime.inference.mlx_engine import MLXLocalEngine, _validate_loopback_url
from edge_runtime.inference.model_registry import MLXModelRegistry, OperatingProfile, read_battery_status
from edge_runtime.provisioning.pack_manager import PackProvisioningManager
from edge_runtime.ui.app import create_app

ROOT_DIR = Path(__file__).resolve().parent.parent.parent


def _make_hw(
    *,
    os_name: str = "Linux",
    arch: str = "x86_64",
    cpu_model: str = "Generic x86_64 CPU",
    cores: int = 8,
    ram_gb: float = 16.0,
    free_disk_gb: float = 200.0,
    apple_silicon: bool = False,
    gpus: tuple[GPUDevice, ...] = (),
    has_mlx: bool = False,
    has_llama_cpp: bool = True,
    has_ollama: bool = False,
) -> HardwareProfile:
    total_vram = round(sum(g.vram_gb for g in gpus), 2)
    max_vram = round(max((g.vram_gb for g in gpus), default=0.0), 2)
    if apple_silicon:
        accel = "metal_unified"
        eff = round(ram_gb * 0.72, 2)
        rec = InferenceBackend.MLX.value
    elif gpus:
        accel = gpus[0].acceleration_api
        eff = round(total_vram * 0.88, 2)
        rec = InferenceBackend.LLAMA_CPP.value if (has_llama_cpp or not has_ollama) else InferenceBackend.OLLAMA.value
    else:
        accel = "cpu"
        eff = round(ram_gb * 0.58, 2)
        rec = (
            InferenceBackend.ZERO_LLM.value
            if ram_gb < 6.5
            else (InferenceBackend.LLAMA_CPP.value if (has_llama_cpp or not has_ollama) else InferenceBackend.OLLAMA.value)
        )
    return HardwareProfile(
        os_name=os_name,
        os_version=f"{os_name}-test",
        arch=arch,
        cpu_model=cpu_model,
        cpu_cores_physical=cores,
        cpu_cores_logical=cores * 2,
        total_ram_gb=ram_gb,
        available_ram_gb=round(ram_gb * 0.75, 2),
        free_disk_gb=free_disk_gb,
        is_apple_silicon=apple_silicon,
        gpus=gpus,
        total_gpu_vram_gb=total_vram,
        max_single_gpu_vram_gb=max_vram,
        effective_model_memory_gb=eff,
        acceleration=accel,
        has_mlx=has_mlx,
        has_llama_cpp=has_llama_cpp,
        has_ollama_cli=has_ollama,
        recommended_backend=rec,
    )


# ---------------------------------------------------------------------------
# 1. Diverse Computer Archetypes -> Best Compatible Model Selection
# ---------------------------------------------------------------------------

def test_raspberry_pi_4gb_uses_zero_llm_deterministic_mode() -> None:
    hw = _make_hw(os_name="Linux", arch="aarch64", cpu_model="Raspberry Pi 4", cores=4, ram_gb=4.0, free_disk_gb=32.0)
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.ZERO_LLM
    assert plan.selected_backend == InferenceBackend.ZERO_LLM.value
    assert plan.primary_model is None
    assert plan.install_queue == ()


def test_linux_8gb_cpu_selects_qwen_3b_gguf() -> None:
    hw = _make_hw(os_name="Linux", arch="aarch64", cpu_model="Raspberry Pi 5", cores=4, ram_gb=8.0, free_disk_gb=64.0)
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.EDGE_ULTRA_COMPACT
    assert plan.selected_backend == InferenceBackend.LLAMA_CPP.value
    assert plan.primary_model is not None
    assert plan.primary_model.model_id in ("gemma-3-4b-gguf-q4", "qwen2.5-3b-gguf-q4")
    assert plan.primary_model.backend == "gguf"


def test_windows_16gb_cpu_only_selects_7b_gguf_not_70b() -> None:
    hw = _make_hw(os_name="Windows", arch="amd64", cpu_model="Intel Core i7-1365U", cores=10, ram_gb=16.0, free_disk_gb=120.0)
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.STANDARD_16GB
    assert plan.execution_mode == "cpu_only"
    assert plan.primary_model is not None
    assert plan.primary_model.model_id == "qwen2.5-7b-gguf-q4"
    assert plan.economy_model is not None
    assert plan.economy_model.weights_gb < plan.primary_model.weights_gb


def test_linux_32gb_cpu_only_caps_at_interactive_14b_gguf() -> None:
    hw = _make_hw(os_name="Linux", arch="x86_64", cpu_model="AMD Ryzen 9 7950X", cores=16, ram_gb=32.0, free_disk_gb=250.0)
    plan = recommend_models_for_hardware(hw)
    assert plan.execution_mode == "cpu_only"
    assert plan.primary_model is not None
    assert plan.primary_model.model_id == "qwen2.5-14b-gguf-q4"


def test_windows_rtx_4060_8gb_gpu_selects_7b_gguf_full_gpu_offload() -> None:
    gpu = GPUDevice(name="NVIDIA GeForce RTX 4060", vendor="nvidia", vram_gb=8.0, acceleration_api="cuda")
    hw = _make_hw(os_name="Windows", arch="amd64", ram_gb=16.0, gpus=(gpu,))
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.STANDARD_16GB
    assert plan.execution_mode == "full_gpu_vram"
    assert plan.primary_model is not None
    assert plan.primary_model.model_id == "qwen2.5-7b-gguf-q4"


def test_windows_rtx_4070_12gb_gpu_selects_14b_gguf() -> None:
    gpu = GPUDevice(name="NVIDIA GeForce RTX 4070", vendor="nvidia", vram_gb=12.0, acceleration_api="cuda")
    hw = _make_hw(os_name="Windows", arch="amd64", ram_gb=32.0, gpus=(gpu,))
    plan = recommend_models_for_hardware(hw)
    assert plan.primary_model is not None
    assert plan.primary_model.model_id == "qwen2.5-14b-gguf-q4"


def test_windows_rtx_4090_24gb_gpu_unlocks_32b_gguf() -> None:
    gpu = GPUDevice(name="NVIDIA GeForce RTX 4090", vendor="nvidia", vram_gb=24.0, acceleration_api="cuda")
    hw = _make_hw(os_name="Windows", arch="amd64", ram_gb=64.0, gpus=(gpu,))
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.WORKSTATION_32GB
    assert plan.primary_model is not None
    assert plan.primary_model.model_id == "qwen2.5-32b-gguf-q4"
    assert plan.economy_model is not None


def test_linux_dual_rtx_3090_48gb_unlocks_70b_gguf() -> None:
    gpus = (
        GPUDevice(name="NVIDIA RTX 3090", vendor="nvidia", vram_gb=24.0, acceleration_api="cuda"),
        GPUDevice(name="NVIDIA RTX 3090", vendor="nvidia", vram_gb=24.0, acceleration_api="cuda"),
    )
    hw = _make_hw(os_name="Linux", arch="x86_64", ram_gb=128.0, free_disk_gb=500.0, gpus=gpus)
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.SUPERSTATION_64GB_PLUS
    assert plan.primary_model is not None
    assert plan.primary_model.model_id == "llama-3.3-70b-gguf-q4"


def test_linux_a100_80gb_unlocks_72b_gguf() -> None:
    gpu = GPUDevice(name="NVIDIA A100-SXM4-80GB", vendor="nvidia", vram_gb=80.0, acceleration_api="cuda")
    hw = _make_hw(os_name="Linux", arch="x86_64", ram_gb=256.0, free_disk_gb=500.0, gpus=(gpu,))
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.SUPERSTATION_64GB_PLUS
    assert plan.primary_model is not None
    assert plan.primary_model.model_id == "qwen2.5-72b-gguf-q4"


def test_apple_silicon_8gb_selects_aegis_e4b_never_12b() -> None:
    gpu = GPUDevice(name="Apple M2 Metal", vendor="apple", vram_gb=5.76, unified_memory=True, acceleration_api="metal")
    hw = _make_hw(os_name="Darwin", arch="arm64", cpu_model="Apple M2", ram_gb=8.0, apple_silicon=True, gpus=(gpu,), has_mlx=True)
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.EDGE_ULTRA_COMPACT
    assert plan.selected_backend == InferenceBackend.MLX.value
    assert plan.primary_model is not None
    assert plan.primary_model.model_id == "aegis-e4b-mlx-4bit"
    assert all(m.model_id != "aegis-12b-mlx-4bit" for m in plan.install_queue)


def test_apple_silicon_16gb_selects_aegis_12b_plus_e4b_plus_medgemma() -> None:
    gpu = GPUDevice(name="Apple M4 Metal", vendor="apple", vram_gb=11.52, unified_memory=True, acceleration_api="metal")
    hw = _make_hw(os_name="Darwin", arch="arm64", cpu_model="Apple M4", ram_gb=16.0, apple_silicon=True, gpus=(gpu,), has_mlx=True)
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.STANDARD_16GB
    assert plan.primary_model is not None and plan.primary_model.model_id == "aegis-12b-mlx-4bit"
    assert plan.economy_model is not None and plan.economy_model.model_id == "aegis-e4b-mlx-4bit"
    assert plan.clinical_vision_model is not None and plan.clinical_vision_model.model_id == "medgemma-2-e4b-mlx-4bit"


def test_apple_silicon_36gb_max_unlocks_32b_mlx_plus_aegis_12b() -> None:
    gpu = GPUDevice(name="Apple M3 Max Metal", vendor="apple", vram_gb=25.92, unified_memory=True, acceleration_api="metal")
    hw = _make_hw(os_name="Darwin", arch="arm64", cpu_model="Apple M3 Max", ram_gb=36.0, apple_silicon=True, gpus=(gpu,), has_mlx=True)
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.WORKSTATION_32GB
    assert plan.primary_model is not None and plan.primary_model.model_id == "qwen2.5-32b-mlx-4bit"
    assert plan.economy_model is not None and plan.economy_model.model_id == "aegis-12b-mlx-4bit"


def test_apple_silicon_128gb_ultra_unlocks_72b_mlx_plus_aegis_12b() -> None:
    gpu = GPUDevice(name="Apple M4 Ultra Metal", vendor="apple", vram_gb=92.16, unified_memory=True, acceleration_api="metal")
    hw = _make_hw(os_name="Darwin", arch="arm64", cpu_model="Apple M4 Ultra", ram_gb=128.0, free_disk_gb=500.0, apple_silicon=True, gpus=(gpu,), has_mlx=True)
    plan = recommend_models_for_hardware(hw)
    assert plan.tier == HardwareTier.SUPERSTATION_64GB_PLUS
    assert plan.primary_model is not None and plan.primary_model.model_id == "qwen2.5-72b-mlx-4bit"
    assert plan.economy_model is not None and plan.economy_model.model_id == "aegis-12b-mlx-4bit"


def test_disk_constraint_safely_downgrades_with_explicit_warning() -> None:
    gpu = GPUDevice(name="Apple M4 Ultra Metal", vendor="apple", vram_gb=92.16, unified_memory=True, acceleration_api="metal")
    hw = _make_hw(os_name="Darwin", arch="arm64", cpu_model="Apple M4 Ultra", ram_gb=128.0, free_disk_gb=12.0, apple_silicon=True, gpus=(gpu,), has_mlx=True)
    plan = recommend_models_for_hardware(hw)
    assert plan.disk_constrained_downgrade is True
    assert plan.primary_model is not None
    assert plan.primary_model.weights_gb <= 8.0
    assert any("Disk space constraint" in w for w in plan.warnings)


def test_commercial_only_excludes_medgemma_hai_def() -> None:
    gpu = GPUDevice(name="Apple M4 Metal", vendor="apple", vram_gb=11.52, unified_memory=True, acceleration_api="metal")
    hw = _make_hw(os_name="Darwin", arch="arm64", cpu_model="Apple M4", ram_gb=16.0, apple_silicon=True, gpus=(gpu,), has_mlx=True)
    plan = recommend_models_for_hardware(hw, commercial_only=True)
    assert plan.clinical_vision_model is None
    assert all("HAI-DEF" not in m.license_id for m in plan.install_queue)


# ---------------------------------------------------------------------------
# 2. Local GGUF Auto-Discovery, Native llama_cpp Dispatch & Air-Gap Enforcement
# ---------------------------------------------------------------------------

def test_registry_discovers_local_and_custom_gguf_on_linux_host(tmp_path: Path) -> None:
    models_dir = tmp_path / "dist" / "models"
    (models_dir / "qwen2.5-32b-gguf-q4").mkdir(parents=True)
    gguf_32b = models_dir / "qwen2.5-32b-gguf-q4" / "Qwen2.5-32B-Instruct-Q4_K_M.gguf"
    gguf_32b.write_bytes(b"GGUF" + b"\x00" * 1024)

    custom_gguf = models_dir / "my-field-survival-8b.gguf"
    custom_gguf.write_bytes(b"GGUF" + b"\x00" * 1024)

    gpu = GPUDevice(name="NVIDIA RTX 4090", vendor="nvidia", vram_gb=24.0, acceleration_api="cuda")
    linux_hw = _make_hw(os_name="Linux", arch="x86_64", ram_gb=64.0, gpus=(gpu,))

    reg = MLXModelRegistry(models_dir=models_dir, hardware_profile=linux_hw)
    assert not reg.is_backend_supported_on_host("mlx")
    assert reg.is_backend_supported_on_host("gguf")

    chosen_full = reg.select_for_profile(OperatingProfile.FULL)
    assert chosen_full is not None
    assert chosen_full.model_id == "qwen2.5-32b-gguf-q4"
    assert chosen_full.backend == "gguf"
    assert chosen_full.is_locally_cached

    custom = reg.get_by_id("custom-gguf-my-field-survival-8b")
    assert custom is not None and custom.is_locally_cached


def test_engine_executes_native_llama_cpp_on_local_gguf(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    models_dir = tmp_path / "dist" / "models"
    (models_dir / "qwen2.5-7b-gguf-q4").mkdir(parents=True)
    gguf_path = models_dir / "qwen2.5-7b-gguf-q4" / "Qwen2.5-7B-Instruct-Q4_K_M.gguf"
    gguf_path.write_bytes(b"GGUF" + b"\x00" * 2048)

    gpu = GPUDevice(name="NVIDIA RTX 4060", vendor="nvidia", vram_gb=8.0, acceleration_api="cuda")
    win_hw = _make_hw(os_name="Windows", arch="amd64", ram_gb=16.0, gpus=(gpu,))
    reg = MLXModelRegistry(models_dir=models_dir, hardware_profile=win_hw)

    captured_kwargs: dict = {}

    class _FakeLlama:
        def __init__(self, **kwargs):
            captured_kwargs.update(kwargs)

        def create_chat_completion(self, **kwargs):
            yield {"choices": [{"delta": {"content": "Boil water for "}}]}
            yield {"choices": [{"delta": {"content": "1 minute at rolling boil."}}]}

        def close(self):
            pass

    fake_mod = types.SimpleNamespace(Llama=_FakeLlama)
    monkeypatch.setitem(sys.modules, "llama_cpp", fake_mod)
    monkeypatch.delenv("AEGIS_LOCAL_LLM_URL", raising=False)

    engine = MLXLocalEngine(registry=reg)
    metrics = engine.generate(
        system_prompt="You are AEGIS.",
        user_prompt="How long to boil water?",
        profile=OperatingProfile.FULL,
    )
    assert metrics.backend_used == "llama_cpp"
    assert metrics.model_id == "qwen2.5-7b-gguf-q4"
    assert "1 minute" in metrics.text
    assert captured_kwargs["n_gpu_layers"] == -1  # CUDA GPU detected -> full GPU offload!
    assert captured_kwargs["model_path"] == str(gguf_path)


def test_law7_loopback_validator_blocks_external_hosts() -> None:
    assert _validate_loopback_url("http://127.0.0.1:11434/") == "http://127.0.0.1:11434"
    assert _validate_loopback_url("http://localhost:8080") == "http://localhost:8080"
    with pytest.raises(PermissionError):
        _validate_loopback_url("https://api.openai.com/v1")
    with pytest.raises(PermissionError):
        _validate_loopback_url("http://192.168.1.50:11434")


# ---------------------------------------------------------------------------
# 3. Cross-Platform Memory Scaling, Battery Telemetry, CLI & FastAPI Endpoints
# ---------------------------------------------------------------------------

def test_dynamic_memory_budget_scales_with_ram() -> None:
    assert dynamic_memory_budget_gb(16.0) == MEMORY_BUDGET_CEILING_GB
    assert dynamic_memory_budget_gb(8.0) == pytest.approx(6.24, abs=0.05)
    assert dynamic_memory_budget_gb(64.0) > 45.0
    snap = capture_memory_snapshot()
    assert snap.total_ram_gb > 0
    assert snap.budget_ceiling_gb > 0


def test_battery_desktop_without_battery_recommends_full() -> None:
    with patch("edge_runtime.inference.model_registry.platform.system", return_value="Linux"):
        with patch("edge_runtime.inference.model_registry.psutil.sensors_battery", return_value=None):
            st = read_battery_status()
            assert st["on_ac_power"] is True
            assert st["recommended_profile"] == "FULL"
            assert st["power_source"] == "AC_DESKTOP"


def test_cli_auto_provision_models_inspect_json() -> None:
    proc = subprocess.run(
        [sys.executable, str(ROOT_DIR / "scripts" / "auto_provision_models.py"), "--inspect", "--json"],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    data = json.loads(proc.stdout)
    assert data["tier"] in {t.value for t in HardwareTier}
    assert data["hardware"]["total_ram_gb"] > 0
    assert data["selected_backend"] in {b.value for b in InferenceBackend}
    assert isinstance(data["rationale"], list) and len(data["rationale"]) >= 1


def test_pack_manager_exposes_hardware_plan_and_recommended_packs(tmp_path: Path) -> None:
    mgr = PackProvisioningManager(root_dir=ROOT_DIR, maps_dir=tmp_path / "maps")
    cat = mgr.get_catalog(country="US", lang="en")
    assert "hardware_plan" in cat
    assert cat["hardware_plan"]["tier"] in {t.value for t in HardwareTier}
    ai_packs = [p for p in cat["general_packs"] if p["kind"] in ("mlx_model", "gguf_model")]
    assert len(ai_packs) >= 10
    rec_ids = mgr.get_recommended_model_pack_ids()
    if cat["hardware_plan"]["tier"] != "ZERO_LLM":
        assert len(rec_ids) >= 1


def test_fastapi_hardware_profile_health_and_lan_guard() -> None:
    app = create_app(disable_llm=True, allow_lan=True, lan_token="test-lan-secret-94")
    with TestClient(app) as client:
        # Localhost access succeeds
        r_hw = client.get("/api/system/hardware-profile")
        assert r_hw.status_code == 200
        hwp = r_hw.json()
        assert hwp["tier"] in {t.value for t in HardwareTier}
        assert hwp["hardware"]["total_ram_gb"] > 0
        assert isinstance(hwp["recommended_pack_ids"], list)

        r_health = client.get("/api/health")
        assert r_health.status_code == 200
        hd = r_health.json()
        assert "hardware_profile" in hd
        assert hd["hardware_profile"]["tier"] == hwp["tier"]
        assert all("backend" in m and "fits_current_host" in m for m in hd["models"])

        # Non-admin LAN client must be blocked (403) from triggering host model downloads!
        r_lan_post = client.post(
            "/api/system/models/install-recommended",
            headers={
                "X-AEGIS-Simulated-Client": "192.168.1.42",
                "Authorization": "Bearer test-lan-secret-94",
            },
        )
        assert r_lan_post.status_code == 403


def test_apple_silicon_24gb_and_48gb_tiers() -> None:
    gpu24 = GPUDevice(name="Apple M4 Pro Metal", vendor="apple", vram_gb=17.28, unified_memory=True, acceleration_api="metal")
    hw24 = _make_hw(os_name="Darwin", arch="arm64", cpu_model="Apple M4 Pro", ram_gb=24.0, apple_silicon=True, gpus=(gpu24,), has_mlx=True)
    plan24 = recommend_models_for_hardware(hw24)
    assert plan24.tier == HardwareTier.WORKSTATION_32GB
    assert plan24.primary_model is not None and plan24.primary_model.model_id == "gemma-3-27b-mlx-4bit"

    gpu48 = GPUDevice(name="Apple M4 Max Metal", vendor="apple", vram_gb=34.56, unified_memory=True, acceleration_api="metal")
    hw48 = _make_hw(os_name="Darwin", arch="arm64", cpu_model="Apple M4 Max", ram_gb=48.0, apple_silicon=True, gpus=(gpu48,), has_mlx=True)
    plan48 = recommend_models_for_hardware(hw48)
    assert plan48.tier == HardwareTier.SUPERSTATION_64GB_PLUS
    assert plan48.primary_model is not None and plan48.primary_model.model_id == "gemma-3-27b-mlx-8bit"


def test_saved_hardware_model_plan_drives_registry_selection(tmp_path: Path) -> None:
    models_dir = tmp_path / "dist" / "models"
    (models_dir / "gemma-3-27b-gguf-q4").mkdir(parents=True)
    (models_dir / "gemma-3-27b-gguf-q4" / "google_gemma-3-27b-it-Q4_K_M.gguf").write_bytes(b"GGUF" + b"\x00" * 512)
    (models_dir / "qwen2.5-7b-gguf-q4").mkdir(parents=True)
    (models_dir / "qwen2.5-7b-gguf-q4" / "Qwen2.5-7B-Instruct-Q4_K_M.gguf").write_bytes(b"GGUF" + b"\x00" * 512)

    (models_dir / "hardware_model_plan.json").write_text(
        json.dumps(
            {
                "primary_model": {"model_id": "gemma-3-27b-gguf-q4"},
                "economy_model": {"model_id": "qwen2.5-7b-gguf-q4"},
            }
        ),
        encoding="utf-8",
    )
    gpu = GPUDevice(name="NVIDIA RTX 4090", vendor="nvidia", vram_gb=24.0, acceleration_api="cuda")
    hw = _make_hw(os_name="Linux", arch="x86_64", ram_gb=64.0, gpus=(gpu,))
    reg = MLXModelRegistry(models_dir=models_dir, hardware_profile=hw)
    assert reg.select_for_profile(OperatingProfile.FULL).model_id == "gemma-3-27b-gguf-q4"
    assert reg.select_for_profile(OperatingProfile.ECONOMY).model_id == "qwen2.5-7b-gguf-q4"


def test_loopback_ollama_auto_discovers_highest_capability_model(monkeypatch: pytest.MonkeyPatch) -> None:
    from edge_runtime.inference.mlx_engine import _discover_best_loopback_model

    class _FakeResp:
        def __init__(self, payload: dict):
            self._raw = json.dumps(payload).encode("utf-8")

        def read(self) -> bytes:
            return self._raw

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def _fake_urlopen(req, timeout=3.0):
        assert "127.0.0.1:11434/api/tags" in req.full_url
        return _FakeResp(
            {
                "models": [
                    {"name": "qwen2.5:3b", "size": 2_000_000_000},
                    {"name": "qwen2.5:32b", "size": 19_900_000_000},
                    {"name": "gemma3:4b", "size": 2_600_000_000},
                ]
            }
        )

    monkeypatch.setattr("edge_runtime.inference.mlx_engine._urlreq.urlopen", _fake_urlopen)
    best = _discover_best_loopback_model("http://127.0.0.1:11434")
    assert best == "qwen2.5:32b"
    preferred = _discover_best_loopback_model("http://127.0.0.1:11434", preferred_tag="gemma3:4b")
    assert preferred == "gemma3:4b"

