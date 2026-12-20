"""Cross-Platform Offline Hardware Profiler & Adaptive Model Tier Planner (v9.4.0).

Accurately inspects ANY host computer 100% offline (zero external network calls — Law 7):
- macOS Apple Silicon (M1 / M2 / M3 / M4 / Pro / Max / Ultra unified memory -> MLX backend)
- macOS Intel (x86_64 -> GGUF via llama-cpp-python / llama-server / Ollama)
- Linux (x86_64 / aarch64 / Raspberry Pi / NVIDIA CUDA / AMD ROCm / Vulkan / CPU -> GGUF)
- Windows 10/11 (AMD64 / ARM64 / NVIDIA CUDA / AMD Vulkan / CPU -> GGUF)

Selects the highest-capability local model(s) that safely fit within the host's real
unified memory / discrete VRAM / system RAM AND free disk space, without swap thrashing
or OOM crashes (Law 8 Graceful Degradation).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
from typing import Any

import psutil


class HardwareTier(str, Enum):
    ZERO_LLM = "ZERO_LLM"
    EDGE_ULTRA_COMPACT = "EDGE_ULTRA_COMPACT"
    STANDARD_16GB = "STANDARD_16GB"
    WORKSTATION_32GB = "WORKSTATION_32GB"
    SUPERSTATION_64GB_PLUS = "SUPERSTATION_64GB_PLUS"


class InferenceBackend(str, Enum):
    MLX = "mlx"
    LLAMA_CPP = "llama_cpp"
    OLLAMA = "ollama"
    LOOPBACK_HTTP = "loopback_http"
    ZERO_LLM = "zero_llm"


@dataclass(frozen=True)
class GPUDevice:
    name: str
    vendor: str  # "apple" | "nvidia" | "amd" | "intel" | "unknown"
    vram_gb: float
    unified_memory: bool = False
    acceleration_api: str = "cpu"  # "metal" | "cuda" | "rocm" | "vulkan" | "directml" | "cpu"


@dataclass(frozen=True)
class HardwareProfile:
    os_name: str  # "Darwin" | "Linux" | "Windows"
    os_version: str
    arch: str  # "arm64" | "x86_64" | "aarch64" | "amd64"
    cpu_model: str
    cpu_cores_physical: int
    cpu_cores_logical: int
    total_ram_gb: float
    available_ram_gb: float
    free_disk_gb: float
    is_apple_silicon: bool
    gpus: tuple[GPUDevice, ...] = ()
    total_gpu_vram_gb: float = 0.0
    max_single_gpu_vram_gb: float = 0.0
    effective_model_memory_gb: float = 0.0
    acceleration: str = "cpu"  # "metal_unified" | "cuda" | "rocm" | "vulkan" | "cpu"
    has_mlx: bool = False
    has_mlx_vlm: bool = False
    has_llama_cpp: bool = False
    has_ollama_cli: bool = False
    has_llama_server_cli: bool = False
    has_torch_cuda: bool = False
    recommended_backend: str = InferenceBackend.ZERO_LLM.value

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["gpus"] = [asdict(g) for g in self.gpus]
        return d


@dataclass(frozen=True)
class AdaptiveModelCandidate:
    model_id: str
    display_name: str
    backend: str  # "mlx" | "gguf"
    hf_repo_id: str
    gguf_filename: str = ""
    ollama_tag: str = ""
    local_dir_name: str = ""
    weights_gb: float = 0.0
    min_memory_gb: float = 0.0
    min_disk_gb: float = 0.0
    tier: HardwareTier = HardwareTier.STANDARD_16GB
    role: str = "primary"  # "primary" | "economy" | "clinical_vision"
    supports_vision: bool = False
    commercial_friendly: bool = True
    is_aegis_finetuned: bool = False
    license_id: str = "Apache-2.0"
    parameter_class: str = "4B"
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["tier"] = self.tier.value
        return d


@dataclass(frozen=True)
class HardwareModelPlan:
    hardware: HardwareProfile
    tier: HardwareTier
    selected_backend: str
    execution_mode: str  # "metal_unified" | "full_gpu_vram" | "hybrid_gpu_cpu" | "cpu_only" | "zero_llm_deterministic"
    primary_model: AdaptiveModelCandidate | None
    economy_model: AdaptiveModelCandidate | None
    clinical_vision_model: AdaptiveModelCandidate | None
    all_fitting_models: tuple[AdaptiveModelCandidate, ...] = ()
    install_queue: tuple[AdaptiveModelCandidate, ...] = ()
    total_download_gb: float = 0.0
    disk_constrained_downgrade: bool = False
    commercial_only: bool = False
    rationale: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "hardware": self.hardware.to_dict(),
            "tier": self.tier.value,
            "selected_backend": self.selected_backend,
            "execution_mode": self.execution_mode,
            "primary_model": self.primary_model.to_dict() if self.primary_model else None,
            "economy_model": self.economy_model.to_dict() if self.economy_model else None,
            "clinical_vision_model": (
                self.clinical_vision_model.to_dict() if self.clinical_vision_model else None
            ),
            "install_queue": [m.to_dict() for m in self.install_queue],
            "all_fitting_models": [m.to_dict() for m in self.all_fitting_models],
            "total_download_gb": round(self.total_download_gb, 2),
            "disk_constrained_downgrade": self.disk_constrained_downgrade,
            "commercial_only": self.commercial_only,
            "rationale": list(self.rationale),
            "warnings": list(self.warnings),
        }


# ---------------------------------------------------------------------------
# Verified Live-Checked Model Catalog (Law 6 — Zero Hallucinated Repo IDs)
# Every repository & GGUF filename below was verified live against Hugging Face
# as ungated (`gated=False`) public weights.
# ---------------------------------------------------------------------------

MLX_ADAPTIVE_CATALOG: tuple[AdaptiveModelCandidate, ...] = (
    AdaptiveModelCandidate(
        model_id="qwen2.5-72b-mlx-4bit",
        display_name="Qwen 2.5 72B Instruct (4-bit MLX · Flagship Workstation)",
        backend="mlx",
        hf_repo_id="mlx-community/Qwen2.5-72B-Instruct-4bit",
        local_dir_name="qwen2.5-72b-mlx-4bit",
        weights_gb=41.0,
        min_memory_gb=45.0,  # >= 64 GB unified RAM (64 * 0.72 = 46.08 GB)
        min_disk_gb=46.0,
        tier=HardwareTier.SUPERSTATION_64GB_PLUS,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Qwen-License / Apache-2.0",
        parameter_class="72B",
        notes="Flagship 72B general/engineering reasoning for 64 GB–192 GB Apple Silicon Max/Ultra workstations.",
    ),
    AdaptiveModelCandidate(
        model_id="llama-3.3-70b-mlx-4bit",
        display_name="Llama 3.3 70B Instruct (4-bit MLX · Flagship Workstation)",
        backend="mlx",
        hf_repo_id="mlx-community/Llama-3.3-70B-Instruct-4bit",
        local_dir_name="llama-3.3-70b-mlx-4bit",
        weights_gb=39.5,
        min_memory_gb=44.0,  # >= 64 GB unified RAM
        min_disk_gb=44.5,
        tier=HardwareTier.SUPERSTATION_64GB_PLUS,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Llama-3.3-Community",
        parameter_class="70B",
        notes="Flagship 70B multilingual reasoning checkpoint for 64 GB+ Apple Silicon Macs.",
    ),
    AdaptiveModelCandidate(
        model_id="gemma-3-27b-mlx-8bit",
        display_name="Gemma 3 27B IT (8-bit MLX · High-Precision Vision + Reasoning)",
        backend="mlx",
        hf_repo_id="mlx-community/gemma-3-27b-it-8bit",
        local_dir_name="gemma-3-27b-mlx-8bit",
        weights_gb=29.0,
        min_memory_gb=33.0,  # >= 48 GB unified RAM (48 * 0.72 = 34.56 GB)
        min_disk_gb=33.0,
        tier=HardwareTier.SUPERSTATION_64GB_PLUS,
        role="primary",
        supports_vision=True,
        commercial_friendly=True,
        license_id="Gemma-Terms",
        parameter_class="27B-8bit",
        notes="Near-lossless 8-bit 27B multimodal model ideal for 48 GB Apple Silicon Pro/Max systems.",
    ),
    AdaptiveModelCandidate(
        model_id="qwen2.5-32b-mlx-4bit",
        display_name="Qwen 2.5 32B Instruct (4-bit MLX · Workstation Deep Reasoning)",
        backend="mlx",
        hf_repo_id="mlx-community/Qwen2.5-32B-Instruct-4bit",
        local_dir_name="qwen2.5-32b-mlx-4bit",
        weights_gb=18.5,
        min_memory_gb=22.0,  # >= 32 GB unified RAM (32 * 0.72 = 23.04 GB)
        min_disk_gb=22.5,
        tier=HardwareTier.WORKSTATION_32GB,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Apache-2.0",
        parameter_class="32B",
        notes="Apache-2.0 32B engineering, coding & technical troubleshooting flagship for 32 GB–48 GB Macs.",
    ),
    AdaptiveModelCandidate(
        model_id="gemma-3-27b-mlx-4bit",
        display_name="Gemma 3 27B IT (4-bit MLX · Multimodal Vision + Reasoning)",
        backend="mlx",
        hf_repo_id="mlx-community/gemma-3-27b-it-4bit",
        local_dir_name="gemma-3-27b-mlx-4bit",
        weights_gb=15.5,
        min_memory_gb=17.0,  # >= 24 GB unified RAM (24 * 0.72 = 17.28 GB)
        min_disk_gb=19.5,
        tier=HardwareTier.WORKSTATION_32GB,
        role="primary",
        supports_vision=True,
        commercial_friendly=True,
        license_id="Gemma-Terms",
        parameter_class="27B",
        notes="27B multimodal text+vision checkpoint fitting smoothly on 24 GB–36 GB Apple Silicon Macs.",
    ),
    AdaptiveModelCandidate(
        model_id="qwen2.5-14b-mlx-4bit",
        display_name="Qwen 2.5 14B Instruct (4-bit MLX · Apache-2.0)",
        backend="mlx",
        hf_repo_id="mlx-community/Qwen2.5-14B-Instruct-4bit",
        local_dir_name="qwen2.5-14b-mlx-4bit",
        weights_gb=8.5,
        min_memory_gb=11.0,  # >= 16 GB unified RAM (16 * 0.72 = 11.52 GB)
        min_disk_gb=12.0,
        tier=HardwareTier.STANDARD_16GB,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Apache-2.0",
        parameter_class="14B",
        notes="Permissive Apache-2.0 14B alternative for 16 GB–24 GB Apple Silicon systems.",
    ),
    AdaptiveModelCandidate(
        model_id="aegis-12b-mlx-4bit",
        display_name="AEGIS-12B Survival Fine-Tune (Gemma 4 12B · 4-bit MLX)",
        backend="mlx",
        hf_repo_id="Ggabc/AEGIS-12B-MLX-4bit",
        local_dir_name="aegis-12b-mlx-4bit",
        weights_gb=6.3,
        min_memory_gb=9.5,  # >= 16 GB unified RAM (16 * 0.72 = 11.52 GB)
        min_disk_gb=9.5,
        tier=HardwareTier.STANDARD_16GB,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        is_aegis_finetuned=True,
        license_id="Gemma-Terms / Apache-2.0",
        parameter_class="12B",
        notes="Domain-specific AEGIS v6.0 SFT+DPO fine-tuned 12B survival model (gold standard for 16 GB Apple Silicon).",
    ),
    AdaptiveModelCandidate(
        model_id="medgemma-2-e4b-mlx-4bit",
        display_name="MedGemma 2 E4B Clinical & Medical Vision (4-bit MLX)",
        backend="mlx",
        hf_repo_id="nativ-community/medgemma-2-E4B-it-4bit",
        local_dir_name="medgemma-2-e4b-mlx-4bit",
        weights_gb=4.8,
        min_memory_gb=8.0,
        min_disk_gb=8.5,
        tier=HardwareTier.STANDARD_16GB,
        role="clinical_vision",
        supports_vision=True,
        commercial_friendly=False,  # HAI-DEF research/clinical terms
        license_id="HAI-DEF",
        parameter_class="4B-Med",
        notes="Google MedGemma 2 E4B specialist for D07/D08 austere clinical triage & medication/injury photo inspection.",
    ),
    AdaptiveModelCandidate(
        model_id="aegis-e4b-mlx-4bit",
        display_name="AEGIS-E4B Fast Survival Fine-Tune (Gemma 4 E4B · 4-bit MLX)",
        backend="mlx",
        hf_repo_id="Ggabc/AEGIS-E4B-MLX-4bit",
        local_dir_name="aegis-e4b-mlx-4bit",
        weights_gb=4.0,
        min_memory_gb=5.4,  # fits 8 GB+ Apple Silicon (8 * 0.72 = 5.76 GB)
        min_disk_gb=7.0,
        tier=HardwareTier.EDGE_ULTRA_COMPACT,
        role="economy",
        supports_vision=False,
        commercial_friendly=True,
        is_aegis_finetuned=True,
        license_id="Gemma-Terms / Apache-2.0",
        parameter_class="4B",
        notes="Fast domain-tuned AEGIS survival model (~35 tok/s on M4); ideal primary on 8 GB Macs and economy tier on 16–32 GB Macs.",
    ),
    AdaptiveModelCandidate(
        model_id="qwen3.5-4b-mlx-4bit",
        display_name="Qwen 3.5 4B (4-bit MLX · Compact Apache-2.0)",
        backend="mlx",
        hf_repo_id="mlx-community/Qwen3.5-4B-4bit",
        local_dir_name="qwen3.5-4b-mlx-4bit",
        weights_gb=2.6,
        min_memory_gb=4.2,
        min_disk_gb=5.5,
        tier=HardwareTier.EDGE_ULTRA_COMPACT,
        role="economy",
        supports_vision=True,
        commercial_friendly=True,
        license_id="Apache-2.0",
        parameter_class="4B",
        notes="Compact multimodal Apache-2.0 fallback for low-memory or tight-disk Apple Silicon systems.",
    ),
    AdaptiveModelCandidate(
        model_id="qwen3.5-2b-mlx-4bit",
        display_name="Qwen 3.5 2B (4-bit MLX · Ultra-Compact)",
        backend="mlx",
        hf_repo_id="mlx-community/Qwen3.5-2B-4bit",
        local_dir_name="qwen3.5-2b-mlx-4bit",
        weights_gb=1.5,
        min_memory_gb=3.0,
        min_disk_gb=4.5,
        tier=HardwareTier.EDGE_ULTRA_COMPACT,
        role="economy",
        supports_vision=True,
        commercial_friendly=True,
        license_id="Apache-2.0",
        parameter_class="2B",
        notes="Ultra-compact 2B checkpoint for severely constrained disk or low-power Apple Silicon.",
    ),
    AdaptiveModelCandidate(
        model_id="lfm2.5-1.2b-mlx-4bit",
        display_name="LiquidAI LFM2.5 1.2B (4-bit MLX · Emergency Battery Saver)",
        backend="mlx",
        hf_repo_id="LiquidAI/LFM2.5-1.2B-Instruct-MLX-4bit",
        local_dir_name="lfm2.5-1.2b-mlx-4bit",
        weights_gb=0.8,
        min_memory_gb=2.0,
        min_disk_gb=3.5,
        tier=HardwareTier.EDGE_ULTRA_COMPACT,
        role="economy",
        supports_vision=False,
        commercial_friendly=True,
        license_id="LFM-Open-1.0",
        parameter_class="1.2B",
        notes="Minimal 0.8 GB emergency battery-saver MLX checkpoint.",
    ),
)

GGUF_ADAPTIVE_CATALOG: tuple[AdaptiveModelCandidate, ...] = (
    AdaptiveModelCandidate(
        model_id="qwen2.5-72b-gguf-q4",
        display_name="Qwen 2.5 72B Instruct (GGUF Q4_K_M · Multi-GPU / 64GB+ VRAM)",
        backend="gguf",
        hf_repo_id="bartowski/Qwen2.5-72B-Instruct-GGUF",
        gguf_filename="Qwen2.5-72B-Instruct-Q4_K_M.gguf",
        ollama_tag="qwen2.5:72b",
        local_dir_name="qwen2.5-72b-gguf-q4",
        weights_gb=47.4,
        min_memory_gb=50.0,  # >= 60 GB VRAM (e.g. A100/H100 80GB or 3x 24GB)
        min_disk_gb=52.0,
        tier=HardwareTier.SUPERSTATION_64GB_PLUS,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Qwen-License / Apache-2.0",
        parameter_class="72B",
        notes="Flagship 72B GGUF Q4_K_M checkpoint for 64–80 GB+ CUDA/ROCm GPU workstations.",
    ),
    AdaptiveModelCandidate(
        model_id="llama-3.3-70b-gguf-q4",
        display_name="Llama 3.3 70B Instruct (GGUF Q4_K_M · 48GB+ VRAM)",
        backend="gguf",
        hf_repo_id="bartowski/Llama-3.3-70B-Instruct-GGUF",
        gguf_filename="Llama-3.3-70B-Instruct-Q4_K_M.gguf",
        ollama_tag="llama3.3:70b",
        local_dir_name="llama-3.3-70b-gguf-q4",
        weights_gb=42.5,
        min_memory_gb=42.0,  # >= 48 GB VRAM (48 * 0.88 = 42.24 GB, e.g. Dual RTX 3090/4090 or RTX 6000 Ada)
        min_disk_gb=47.0,
        tier=HardwareTier.SUPERSTATION_64GB_PLUS,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Llama-3.3-Community",
        parameter_class="70B",
        notes="Flagship 70B GGUF Q4_K_M for 48 GB+ discrete VRAM (Dual RTX 3090/4090, RTX 6000 Ada, A6000).",
    ),
    AdaptiveModelCandidate(
        model_id="qwen2.5-32b-gguf-q4",
        display_name="Qwen 2.5 32B Instruct (GGUF Q4_K_M · 24GB+ VRAM)",
        backend="gguf",
        hf_repo_id="bartowski/Qwen2.5-32B-Instruct-GGUF",
        gguf_filename="Qwen2.5-32B-Instruct-Q4_K_M.gguf",
        ollama_tag="qwen2.5:32b",
        local_dir_name="qwen2.5-32b-gguf-q4",
        weights_gb=19.9,
        min_memory_gb=20.5,  # >= 24 GB VRAM (24 * 0.88 = 21.12 GB, e.g. RTX 3090/4090/5090, RX 7900 XTX)
        min_disk_gb=24.0,
        tier=HardwareTier.WORKSTATION_32GB,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Apache-2.0",
        parameter_class="32B",
        notes="Apache-2.0 32B engineering & reasoning flagship fitting 100% inside 24 GB–32 GB GPUs.",
    ),
    AdaptiveModelCandidate(
        model_id="gemma-3-27b-gguf-q4",
        display_name="Gemma 3 27B IT (GGUF Q4_K_M · 20GB+ VRAM)",
        backend="gguf",
        hf_repo_id="bartowski/google_gemma-3-27b-it-GGUF",
        gguf_filename="google_gemma-3-27b-it-Q4_K_M.gguf",
        ollama_tag="gemma3:27b",
        local_dir_name="gemma-3-27b-gguf-q4",
        weights_gb=16.6,
        min_memory_gb=17.5,  # >= 20 GB VRAM (e.g. RTX 4000 Ada / RX 7900 XT 20GB)
        min_disk_gb=21.0,
        tier=HardwareTier.WORKSTATION_32GB,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Gemma-Terms",
        parameter_class="27B",
        notes="27B Google Gemma 3 GGUF Q4_K_M for 20–24 GB VRAM GPUs.",
    ),
    AdaptiveModelCandidate(
        model_id="qwen2.5-14b-gguf-q4",
        display_name="Qwen 2.5 14B Instruct (GGUF Q4_K_M · 12GB–16GB VRAM / 32GB CPU)",
        backend="gguf",
        hf_repo_id="bartowski/Qwen2.5-14B-Instruct-GGUF",
        gguf_filename="Qwen2.5-14B-Instruct-Q4_K_M.gguf",
        ollama_tag="qwen2.5:14b",
        local_dir_name="qwen2.5-14b-gguf-q4",
        weights_gb=9.0,
        min_memory_gb=10.2,  # >= 12 GB VRAM (12 * 0.88 = 10.56 GB, e.g. RTX 3060/4070/4080) or 32 GB CPU
        min_disk_gb=13.0,
        tier=HardwareTier.STANDARD_16GB,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Apache-2.0",
        parameter_class="14B",
        notes="Apache-2.0 14B powerhouse for 12–16 GB GPUs (RTX 3060 12GB, RTX 4070/4080, RX 7800 XT).",
    ),
    AdaptiveModelCandidate(
        model_id="gemma-3-12b-gguf-q4",
        display_name="Gemma 3 12B IT (GGUF Q4_K_M · 10GB–16GB VRAM / 32GB CPU)",
        backend="gguf",
        hf_repo_id="bartowski/google_gemma-3-12b-it-GGUF",
        gguf_filename="google_gemma-3-12b-it-Q4_K_M.gguf",
        ollama_tag="gemma3:12b",
        local_dir_name="gemma-3-12b-gguf-q4",
        weights_gb=7.3,
        min_memory_gb=8.5,  # >= 10 GB VRAM (RTX 3080 10GB, RTX 3060 12GB, RTX 4070) or 32 GB CPU
        min_disk_gb=11.0,
        tier=HardwareTier.STANDARD_16GB,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Gemma-Terms",
        parameter_class="12B",
        notes="12B Gemma 3 GGUF Q4_K_M matching AEGIS-12B parameter class on Windows/Linux GPUs or 32 GB CPUs.",
    ),
    AdaptiveModelCandidate(
        model_id="qwen2.5-7b-gguf-q4",
        display_name="Qwen 2.5 7B Instruct (GGUF Q4_K_M · 8GB VRAM / 16GB CPU)",
        backend="gguf",
        hf_repo_id="bartowski/Qwen2.5-7B-Instruct-GGUF",
        gguf_filename="Qwen2.5-7B-Instruct-Q4_K_M.gguf",
        ollama_tag="qwen2.5:7b",
        local_dir_name="qwen2.5-7b-gguf-q4",
        weights_gb=4.7,
        min_memory_gb=6.2,  # >= 8 GB VRAM (8 * 0.88 = 7.04 GB, e.g. RTX 4060/3070) or 16 GB CPU
        min_disk_gb=8.5,
        tier=HardwareTier.STANDARD_16GB,
        role="primary",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Apache-2.0",
        parameter_class="7B",
        notes="Fast Apache-2.0 7B GGUF fitting 100% inside 8 GB VRAM GPUs (RTX 4060/3070) and 16 GB laptops.",
    ),
    AdaptiveModelCandidate(
        model_id="gemma-3-4b-gguf-q4",
        display_name="Gemma 3 4B IT (GGUF Q4_K_M · 6GB VRAM / 8–16GB CPU)",
        backend="gguf",
        hf_repo_id="bartowski/google_gemma-3-4b-it-GGUF",
        gguf_filename="google_gemma-3-4b-it-Q4_K_M.gguf",
        ollama_tag="gemma3:4b",
        local_dir_name="gemma-3-4b-gguf-q4",
        weights_gb=2.6,
        min_memory_gb=4.0,  # >= 6 GB VRAM or 8 GB RAM
        min_disk_gb=6.0,
        tier=HardwareTier.EDGE_ULTRA_COMPACT,
        role="economy",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Gemma-Terms",
        parameter_class="4B",
        notes="Compact 4B Gemma 3 GGUF for 6–8 GB GPUs, 8–16 GB laptops, and fast economy mode.",
    ),
    AdaptiveModelCandidate(
        model_id="qwen2.5-3b-gguf-q4",
        display_name="Qwen 2.5 3B Instruct (GGUF Q4_K_M · 8GB Laptop / RPi 5)",
        backend="gguf",
        hf_repo_id="Qwen/Qwen2.5-3B-Instruct-GGUF",
        gguf_filename="qwen2.5-3b-instruct-q4_k_m.gguf",
        ollama_tag="qwen2.5:3b",
        local_dir_name="qwen2.5-3b-gguf-q4",
        weights_gb=2.0,
        min_memory_gb=3.5,  # fits 8 GB RAM CPU-only (8 * 0.58 = 4.64 GB)
        min_disk_gb=5.0,
        tier=HardwareTier.EDGE_ULTRA_COMPACT,
        role="economy",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Apache-2.0",
        parameter_class="3B",
        notes="Fast Apache-2.0 3B GGUF running smoothly on 8 GB CPU-only laptops and Raspberry Pi 5 8 GB.",
    ),
    AdaptiveModelCandidate(
        model_id="qwen2.5-1.5b-gguf-q4",
        display_name="Qwen 2.5 1.5B Instruct (GGUF Q4_K_M · Ultra-Low RAM/Disk)",
        backend="gguf",
        hf_repo_id="Qwen/Qwen2.5-1.5B-Instruct-GGUF",
        gguf_filename="qwen2.5-1.5b-instruct-q4_k_m.gguf",
        ollama_tag="qwen2.5:1.5b",
        local_dir_name="qwen2.5-1.5b-gguf-q4",
        weights_gb=1.1,
        min_memory_gb=2.4,
        min_disk_gb=4.0,
        tier=HardwareTier.EDGE_ULTRA_COMPACT,
        role="economy",
        supports_vision=False,
        commercial_friendly=True,
        license_id="Apache-2.0",
        parameter_class="1.5B",
        notes="Ultra-compact 1.5B fallback for low-RAM or low-disk x86_64/ARM64 machines.",
    ),
)

ALL_ADAPTIVE_CANDIDATES: tuple[AdaptiveModelCandidate, ...] = MLX_ADAPTIVE_CATALOG + GGUF_ADAPTIVE_CATALOG


# ---------------------------------------------------------------------------
# Offline Hardware Detection Helpers (macOS / Linux / Windows)
# ---------------------------------------------------------------------------

def _module_available(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def _detect_cpu_model(os_name: str) -> str:
    if os_name == "Darwin":
        try:
            out = subprocess.run(
                ["sysctl", "-n", "machdep.cpu.brand_string"],
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            ).stdout.strip()
            if out:
                return out
        except Exception:
            pass
    elif os_name == "Linux":
        try:
            cpuinfo = Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="ignore")
            for key in ("model name", "Model", "Hardware"):
                m = re.search(rf"^{key}\s*:\s*(.+)$", cpuinfo, flags=re.MULTILINE)
                if m:
                    return m.group(1).strip()
        except Exception:
            pass
    elif os_name == "Windows":
        try:
            out = subprocess.run(
                ["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name)"],
                capture_output=True,
                text=True,
                timeout=3,
                check=False,
            ).stdout.strip()
            if out:
                return out
        except Exception:
            pass
    return platform.processor() or platform.machine() or "unknown"


def _detect_nvidia_gpus() -> list[GPUDevice]:
    if not shutil.which("nvidia-smi"):
        return []
    try:
        proc = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
        )
        if proc.returncode != 0:
            return []
        devices: list[GPUDevice] = []
        for line in proc.stdout.splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) >= 2:
                try:
                    vram_mb = float(parts[1])
                except ValueError:
                    continue
                devices.append(
                    GPUDevice(
                        name=parts[0],
                        vendor="nvidia",
                        vram_gb=round(vram_mb / 1024.0, 2),
                        unified_memory=False,
                        acceleration_api="cuda",
                    )
                )
        return devices
    except Exception:
        return []


def _detect_amd_rocm_gpus() -> list[GPUDevice]:
    if not shutil.which("rocm-smi"):
        return []
    try:
        proc = subprocess.run(
            ["rocm-smi", "--showmeminfo", "vram", "--json"],
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
        )
        if proc.returncode != 0 or not proc.stdout.strip():
            return []
        data = json.loads(proc.stdout)
        devices: list[GPUDevice] = []
        if isinstance(data, dict):
            for card_id, info in data.items():
                if not isinstance(info, dict):
                    continue
                raw_bytes = (
                    info.get("VRAM Total Memory (B)")
                    or info.get("vram_total")
                    or 0
                )
                try:
                    vram_gb = round(float(raw_bytes) / (1024**3), 2)
                except (ValueError, TypeError):
                    vram_gb = 0.0
                if vram_gb > 0:
                    devices.append(
                        GPUDevice(
                            name=f"AMD Radeon GPU ({card_id})",
                            vendor="amd",
                            vram_gb=vram_gb,
                            unified_memory=False,
                            acceleration_api="rocm",
                        )
                    )
        return devices
    except Exception:
        return []


def _detect_windows_discrete_gpus() -> list[GPUDevice]:
    if platform.system() != "Windows":
        return []
    try:
        ps_cmd = (
            "Get-CimInstance Win32_VideoController | "
            "Select-Object Name,AdapterRAM | ConvertTo-Json -Compress"
        )
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
        )
        if proc.returncode != 0 or not proc.stdout.strip():
            return []
        raw = json.loads(proc.stdout)
        rows = raw if isinstance(raw, list) else [raw]
        devices: list[GPUDevice] = []
        for row in rows:
            if not isinstance(row, dict):
                continue
            name = str(row.get("Name") or "").strip()
            ram_b = row.get("AdapterRAM") or 0
            try:
                vram_gb = round(float(ram_b) / (1024**3), 2)
            except (ValueError, TypeError):
                vram_gb = 0.0
            low = name.lower()
            if "nvidia" in low:
                vendor, api = "nvidia", "cuda"
            elif "amd" in low or "radeon" in low:
                vendor, api = "amd", "vulkan"
            elif "intel" in low and "arc" in low:
                vendor, api = "intel", "vulkan"
            else:
                continue
            if vram_gb >= 2.0:
                devices.append(
                    GPUDevice(
                        name=name,
                        vendor=vendor,
                        vram_gb=vram_gb,
                        unified_memory=False,
                        acceleration_api=api,
                    )
                )
        return devices
    except Exception:
        return []


def detect_host_hardware(root_dir: Path | None = None) -> HardwareProfile:
    """Inspect host OS, CPU, RAM, GPU/VRAM, free disk & installed AI backends 100% offline."""
    os_name = platform.system()
    arch = platform.machine().lower()
    is_apple_silicon = os_name == "Darwin" and arch in ("arm64", "aarch64")

    if os_name == "Darwin":
        os_version = f"macOS {platform.mac_ver()[0] or platform.release()}"
    else:
        os_version = platform.platform()

    cpu_model = _detect_cpu_model(os_name)
    phys_cores = psutil.cpu_count(logical=False) or psutil.cpu_count(logical=True) or 1
    log_cores = psutil.cpu_count(logical=True) or phys_cores

    vm = psutil.virtual_memory()
    total_ram_gb = round(vm.total / (1024**3), 2)
    available_ram_gb = round(vm.available / (1024**3), 2)

    disk_target = root_dir or Path(__file__).resolve().parent.parent.parent
    try:
        du = shutil.disk_usage(disk_target)
        free_disk_gb = round(du.free / (1024**3), 2)
    except Exception:
        free_disk_gb = 0.0

    gpus: list[GPUDevice] = []
    if is_apple_silicon:
        # Apple Silicon shares unified RAM with Metal GPU; ~72% is safe allocatable ceiling
        gpus.append(
            GPUDevice(
                name=f"{cpu_model} Integrated Metal GPU (Unified Memory)",
                vendor="apple",
                vram_gb=round(total_ram_gb * 0.72, 2),
                unified_memory=True,
                acceleration_api="metal",
            )
        )
    else:
        gpus.extend(_detect_nvidia_gpus())
        if not gpus:
            gpus.extend(_detect_amd_rocm_gpus())
        if not gpus and os_name == "Windows":
            gpus.extend(_detect_windows_discrete_gpus())

    total_vram_gb = round(sum(g.vram_gb for g in gpus), 2)
    max_single_vram_gb = round(max((g.vram_gb for g in gpus), default=0.0), 2)

    has_mlx = is_apple_silicon and _module_available("mlx") and _module_available("mlx_lm")
    has_mlx_vlm = is_apple_silicon and _module_available("mlx_vlm")
    has_llama_cpp = _module_available("llama_cpp")
    has_ollama_cli = shutil.which("ollama") is not None
    has_llama_server_cli = shutil.which("llama-server") is not None or shutil.which("llama-cli") is not None

    has_torch_cuda = False
    if not is_apple_silicon and _module_available("torch"):
        try:
            import torch

            has_torch_cuda = bool(torch.cuda.is_available())
        except Exception:
            has_torch_cuda = False

    if is_apple_silicon:
        acceleration = "metal_unified"
        effective_mem_gb = round(total_ram_gb * 0.72, 2)
        rec_backend = InferenceBackend.MLX.value
    elif any(g.acceleration_api == "cuda" for g in gpus):
        acceleration = "cuda"
        effective_mem_gb = round(total_vram_gb * 0.88, 2)
        rec_backend = (
            InferenceBackend.LLAMA_CPP.value
            if (has_llama_cpp or not has_ollama_cli)
            else InferenceBackend.OLLAMA.value
        )
    elif any(g.acceleration_api in ("rocm", "vulkan") for g in gpus):
        acceleration = gpus[0].acceleration_api
        effective_mem_gb = round(total_vram_gb * 0.85, 2)
        rec_backend = (
            InferenceBackend.LLAMA_CPP.value
            if (has_llama_cpp or not has_ollama_cli)
            else InferenceBackend.OLLAMA.value
        )
    else:
        acceleration = "cpu"
        effective_mem_gb = round(total_ram_gb * 0.58, 2)
        if total_ram_gb < 6.5:
            rec_backend = InferenceBackend.ZERO_LLM.value
        elif has_llama_cpp or not has_ollama_cli:
            rec_backend = InferenceBackend.LLAMA_CPP.value
        else:
            rec_backend = InferenceBackend.OLLAMA.value

    return HardwareProfile(
        os_name=os_name,
        os_version=os_version,
        arch=arch,
        cpu_model=cpu_model,
        cpu_cores_physical=phys_cores,
        cpu_cores_logical=log_cores,
        total_ram_gb=total_ram_gb,
        available_ram_gb=available_ram_gb,
        free_disk_gb=free_disk_gb,
        is_apple_silicon=is_apple_silicon,
        gpus=tuple(gpus),
        total_gpu_vram_gb=total_vram_gb,
        max_single_gpu_vram_gb=max_single_vram_gb,
        effective_model_memory_gb=effective_mem_gb,
        acceleration=acceleration,
        has_mlx=has_mlx,
        has_mlx_vlm=has_mlx_vlm,
        has_llama_cpp=has_llama_cpp,
        has_ollama_cli=has_ollama_cli,
        has_llama_server_cli=has_llama_server_cli,
        has_torch_cuda=has_torch_cuda,
        recommended_backend=rec_backend,
    )


# ---------------------------------------------------------------------------
# Hardware-Adaptive Model Planner
# ---------------------------------------------------------------------------

def _classify_tier(hw: HardwareProfile) -> tuple[HardwareTier, str]:
    """Return (HardwareTier, execution_mode) based on host memory/GPU class."""
    if hw.is_apple_silicon:
        if hw.total_ram_gb < 6.5:
            return HardwareTier.ZERO_LLM, "zero_llm_deterministic"
        if hw.total_ram_gb < 13.5:
            return HardwareTier.EDGE_ULTRA_COMPACT, "metal_unified"
        if hw.total_ram_gb < 23.5:
            return HardwareTier.STANDARD_16GB, "metal_unified"
        if hw.total_ram_gb < 47.5:
            return HardwareTier.WORKSTATION_32GB, "metal_unified"
        return HardwareTier.SUPERSTATION_64GB_PLUS, "metal_unified"

    # Discrete GPU host (NVIDIA CUDA / AMD ROCm / Vulkan)
    has_discrete_gpu = any(not g.unified_memory and g.vram_gb >= 5.5 for g in hw.gpus)
    if has_discrete_gpu:
        vram = hw.total_gpu_vram_gb
        if vram >= 44.0:
            return HardwareTier.SUPERSTATION_64GB_PLUS, "full_gpu_vram"
        if vram >= 19.5:
            return HardwareTier.WORKSTATION_32GB, "full_gpu_vram"
        if vram >= 7.5:
            return HardwareTier.STANDARD_16GB, "full_gpu_vram"
        return HardwareTier.EDGE_ULTRA_COMPACT, "full_gpu_vram"

    # CPU-only host (x86_64 / ARM64 / Intel Mac / Raspberry Pi)
    if hw.total_ram_gb < 6.5:
        return HardwareTier.ZERO_LLM, "zero_llm_deterministic"
    if hw.total_ram_gb < 13.5:
        return HardwareTier.EDGE_ULTRA_COMPACT, "cpu_only"
    if hw.total_ram_gb < 27.5:
        return HardwareTier.STANDARD_16GB, "cpu_only"
    return HardwareTier.WORKSTATION_32GB, "cpu_only"


def recommend_models_for_hardware(
    hw: HardwareProfile,
    *,
    profile: str = "auto",
    commercial_only: bool = False,
    with_clinical_specialist: bool = True,
    backend_override: str | None = None,
    tier_override: str | None = None,
) -> HardwareModelPlan:
    """Deterministically select the best local AI model(s) for ANY computer configuration.

    Rules:
    - Never exceeds the host's safe unified memory / VRAM / CPU RAM envelope.
    - Never exceeds available free disk space (retains >= 4.0 GB safety margin for OS/WAL).
    - Preserves AEGIS fine-tuned survival models (`AEGIS-12B`, `AEGIS-E4B`) as first-class
      citizens on Apple Silicon while unlocking 27B/32B/70B/72B flagship models on 24–192 GB
      workstations & high-VRAM NVIDIA/AMD rigs!
    - On CPU-only hosts, caps automatic primary selection at pragmatic interactive sizes
      (3B on 8 GB, 7B on 16 GB, 12B–14B on 32+ GB with >=8 cores) so emergency answers don't
      crawl at <1 tok/s.
    """
    rationale: list[str] = []
    warnings: list[str] = []

    tier, exec_mode = _classify_tier(hw)
    if tier_override:
        try:
            tier = HardwareTier(tier_override.upper())
            rationale.append(f"Hardware tier manually overridden to {tier.value}.")
        except ValueError:
            warnings.append(f"Ignoring unknown tier override '{tier_override}'.")

    # Select backend family
    if backend_override and backend_override.lower() != "auto":
        sel_backend = backend_override.lower()
    elif tier == HardwareTier.ZERO_LLM or profile.lower() == "core":
        sel_backend = InferenceBackend.ZERO_LLM.value
    elif hw.is_apple_silicon:
        sel_backend = InferenceBackend.MLX.value
    else:
        sel_backend = hw.recommended_backend if hw.recommended_backend != InferenceBackend.ZERO_LLM.value else InferenceBackend.LLAMA_CPP.value

    if profile.lower() == "core" or tier == HardwareTier.ZERO_LLM or sel_backend == InferenceBackend.ZERO_LLM.value:
        rationale.append(
            f"Detected {hw.total_ram_gb:.1f} GB RAM on {hw.os_name}/{hw.arch} ({hw.cpu_model}). "
            "Selected Zero-LLM Deterministic Reference Mode (all 35 calculators, 78 field manuals, 15 fault trees, "
            "offline maps, and full encyclopedia run instantly with zero LLM overhead)."
        )
        return HardwareModelPlan(
            hardware=hw,
            tier=HardwareTier.ZERO_LLM,
            selected_backend=InferenceBackend.ZERO_LLM.value,
            execution_mode="zero_llm_deterministic",
            primary_model=None,
            economy_model=None,
            clinical_vision_model=None,
            all_fitting_models=(),
            install_queue=(),
            total_download_gb=0.0,
            disk_constrained_downgrade=False,
            commercial_only=commercial_only,
            rationale=tuple(rationale),
            warnings=tuple(warnings),
        )

    catalog = MLX_ADAPTIVE_CATALOG if sel_backend == InferenceBackend.MLX.value else GGUF_ADAPTIVE_CATALOG

    # Compute effective memory ceiling for model weights + KV cache
    if hw.is_apple_silicon and sel_backend == InferenceBackend.MLX.value:
        mem_budget = hw.effective_model_memory_gb or round(hw.total_ram_gb * 0.72, 2)
    elif exec_mode == "full_gpu_vram":
        mem_budget = hw.effective_model_memory_gb or round(hw.total_gpu_vram_gb * 0.88, 2)
    else:
        # CPU-only pragmatic cap: avoid 32B/70B crawling at 0.5 tok/s on CPU unless tier overridden
        raw_cpu_mem = hw.effective_model_memory_gb or round(hw.total_ram_gb * 0.58, 2)
        if not tier_override:
            cpu_cap = 10.5 if (hw.total_ram_gb >= 27.5 and hw.cpu_cores_physical >= 8) else (
                8.8 if hw.total_ram_gb >= 27.5 else (6.5 if (hw.total_ram_gb >= 13.5 and hw.cpu_cores_physical >= 6) else 4.5)
            )
            mem_budget = min(raw_cpu_mem, cpu_cap)
        else:
            mem_budget = raw_cpu_mem

    # Disk space budget (retain >= 4.0 GB free for macOS/Linux/Windows & SQLite WAL)
    disk_reserve_gb = 4.0
    usable_disk_gb = max(0.0, hw.free_disk_gb - disk_reserve_gb)

    def _license_ok(c: AdaptiveModelCandidate) -> bool:
        if not commercial_only:
            return True
        return c.commercial_friendly and "HAI-DEF" not in c.license_id

    # Filter models fitting memory (before disk check) so we can detect disk-constrained downgrades
    mem_fitting = [
        c for c in catalog
        if c.min_memory_gb <= mem_budget and _license_ok(c)
    ]
    disk_and_mem_fitting = [
        c for c in mem_fitting
        if c.weights_gb <= usable_disk_gb
    ]

    if not disk_and_mem_fitting:
        if mem_fitting:
            smallest = min(mem_fitting, key=lambda x: x.weights_gb)
            warnings.append(
                f"Insufficient free disk space ({hw.free_disk_gb:.1f} GB free; need >= {smallest.weights_gb + disk_reserve_gb:.1f} GB "
                f"for {smallest.model_id}). Falling back to Zero-LLM Deterministic Reference Mode."
            )
        else:
            warnings.append(
                f"Usable model memory ({mem_budget:.1f} GB) is below minimum local LLM threshold. "
                "Falling back to Zero-LLM Deterministic Reference Mode."
            )
        return HardwareModelPlan(
            hardware=hw,
            tier=HardwareTier.ZERO_LLM,
            selected_backend=InferenceBackend.ZERO_LLM.value,
            execution_mode="zero_llm_deterministic",
            primary_model=None,
            economy_model=None,
            clinical_vision_model=None,
            all_fitting_models=(),
            install_queue=(),
            total_download_gb=0.0,
            disk_constrained_downgrade=bool(mem_fitting),
            commercial_only=commercial_only,
            rationale=tuple(rationale),
            warnings=tuple(warnings),
        )

    # Identify best general primary model
    general_mem_fitting = [c for c in mem_fitting if c.role != "clinical_vision"]
    general_fitting = [c for c in disk_and_mem_fitting if c.role != "clinical_vision"]
    if not general_fitting:
        general_fitting = list(disk_and_mem_fitting)

    def _primary_score(c: AdaptiveModelCandidate) -> tuple[int, float]:
        """Rank candidate quality for this computer:
        - On STANDARD_16GB Apple Silicon, prefer AEGIS-12B fine-tuned survival model over untuned 14B!
        - On EDGE_ULTRA_COMPACT Apple Silicon (8 GB), prefer AEGIS-E4B fine-tuned survival model!
        - On WORKSTATION_32GB / SUPERSTATION_64GB_PLUS, unlock higher-tier 27B/32B/70B/72B primary models
          while pairing them with AEGIS-12B as the fast fine-tuned economy model!
        """
        if sel_backend == InferenceBackend.MLX.value:
            if tier == HardwareTier.STANDARD_16GB and c.model_id == "aegis-12b-mlx-4bit":
                return (100, c.weights_gb)
            if tier == HardwareTier.EDGE_ULTRA_COMPACT and c.model_id == "aegis-e4b-mlx-4bit":
                return (100, c.weights_gb)
            if tier == HardwareTier.WORKSTATION_32GB:
                # 32+ GB -> prefer 32B Qwen or 27B Gemma 3 multimodal (give 27B multimodal slight edge on 24GB, 32B on 32GB+)
                if c.model_id == "qwen2.5-32b-mlx-4bit" and hw.total_ram_gb >= 31.5:
                    return (95, c.weights_gb)
                if c.model_id == "gemma-3-27b-mlx-4bit":
                    return (92, c.weights_gb)
            if tier == HardwareTier.SUPERSTATION_64GB_PLUS:
                if c.model_id == "qwen2.5-72b-mlx-4bit":
                    return (98, c.weights_gb)
                if c.model_id == "llama-3.3-70b-mlx-4bit":
                    return (96, c.weights_gb)
                if c.model_id == "gemma-3-27b-mlx-8bit":
                    return (94, c.weights_gb)
        # Default: highest capability / weight class that fits cleanly
        return (50 + (10 if c.is_aegis_finetuned else 0), c.weights_gb)

    ideal_primary = max(general_mem_fitting, key=_primary_score) if general_mem_fitting else None
    primary = max(general_fitting, key=_primary_score)
    disk_downgraded = ideal_primary is not None and ideal_primary.model_id != primary.model_id
    if disk_downgraded and ideal_primary is not None:
        warnings.append(
            f"Disk space constraint ({hw.free_disk_gb:.1f} GB free): stepped down primary model from "
            f"{ideal_primary.display_name} ({ideal_primary.weights_gb:.1f} GB) to {primary.display_name} ({primary.weights_gb:.1f} GB). "
            f"Free >= {ideal_primary.weights_gb + disk_reserve_gb:.1f} GB to unlock the full {tier.value} model."
        )

    # Select Economy model (fast, lower-memory companion for battery-saving / quick lookups)
    economy: AdaptiveModelCandidate | None = None
    remaining_disk_gb = usable_disk_gb - primary.weights_gb
    if profile.lower() != "compact":
        economy_candidates = [
            c for c in general_fitting
            if c.model_id != primary.model_id
            and c.weights_gb < primary.weights_gb
            and c.weights_gb <= remaining_disk_gb
        ]
        if economy_candidates:
            # On 32GB/64GB+ Apple Silicon, pair flagship 27B/32B/72B with fine-tuned AEGIS-12B or AEGIS-E4B!
            aegis_econ = [c for c in economy_candidates if c.is_aegis_finetuned]
            if aegis_econ:
                # Prefer AEGIS-12B on 32GB+ workstations, AEGIS-E4B on 16GB Macs
                if tier in (HardwareTier.WORKSTATION_32GB, HardwareTier.SUPERSTATION_64GB_PLUS):
                    economy = max(aegis_econ, key=lambda x: x.weights_gb)
                else:
                    economy = min(aegis_econ, key=lambda x: x.weights_gb)
            else:
                # Pick a snappy 3B–7B economy companion
                mid_econ = [c for c in economy_candidates if 2.0 <= c.weights_gb <= 8.0]
                economy = max(mid_econ, key=lambda x: x.weights_gb) if mid_econ else max(economy_candidates, key=lambda x: x.weights_gb)

    if economy is not None:
        remaining_disk_gb -= economy.weights_gb

    # Select Clinical + Medical Vision Specialist (MedGemma 2 E4B on Apple Silicon when permitted & disk permits)
    clinical_vision: AdaptiveModelCandidate | None = None
    if with_clinical_specialist and not commercial_only and profile.lower() != "compact":
        clin_cands = [
            c for c in disk_and_mem_fitting
            if c.role == "clinical_vision" and c.weights_gb <= remaining_disk_gb
        ]
        if clin_cands:
            clinical_vision = clin_cands[0]
            remaining_disk_gb -= clinical_vision.weights_gb

    # Compact profile: only queue the single best compact/economy model (or primary if already compact)
    queue: list[AdaptiveModelCandidate] = []
    if profile.lower() == "compact":
        compact_cands = [c for c in general_fitting if c.weights_gb <= 4.8]
        chosen = (
            next((c for c in compact_cands if c.is_aegis_finetuned), None)
            or (max(compact_cands, key=lambda x: x.weights_gb) if compact_cands else primary)
        )
        primary = chosen
        economy = None
        clinical_vision = None
        queue = [chosen]
    else:
        queue.append(primary)
        if economy is not None:
            queue.append(economy)
        if clinical_vision is not None:
            queue.append(clinical_vision)

    # Human-readable engineering rationale
    if hw.is_apple_silicon:
        rationale.append(
            f"Apple Silicon unified memory detected: {hw.cpu_model} ({hw.total_ram_gb:.0f} GB unified RAM, "
            f"~{mem_budget:.1f} GB safe MLX model budget) -> tier {tier.value} using native Metal MLX."
        )
    elif exec_mode == "full_gpu_vram":
        gpu_names = ", ".join(f"{g.name} ({g.vram_gb:.0f} GB)" for g in hw.gpus)
        rationale.append(
            f"Discrete GPU detected: {gpu_names} ({hw.total_gpu_vram_gb:.1f} GB total VRAM, "
            f"{hw.acceleration.upper()}) -> tier {tier.value} using GGUF ({sel_backend}) with full GPU offload."
        )
    else:
        rationale.append(
            f"CPU-only host detected: {hw.cpu_model} ({hw.cpu_cores_physical} physical cores, "
            f"{hw.total_ram_gb:.1f} GB RAM) -> tier {tier.value} using GGUF ({sel_backend}) sized for responsive CPU speed."
        )

    rationale.append(
        f"Best primary model for this computer: {primary.display_name} ({primary.weights_gb:.1f} GB)."
    )
    if economy is not None:
        rationale.append(
            f"Paired fast/economy model: {economy.display_name} ({economy.weights_gb:.1f} GB)."
        )
    if clinical_vision is not None:
        rationale.append(
            f"Clinical & medical vision specialist: {clinical_vision.display_name} ({clinical_vision.weights_gb:.1f} GB)."
        )

    total_dl_gb = round(sum(m.weights_gb for m in queue), 2)
    return HardwareModelPlan(
        hardware=hw,
        tier=tier,
        selected_backend=sel_backend,
        execution_mode=exec_mode,
        primary_model=primary,
        economy_model=economy,
        clinical_vision_model=clinical_vision,
        all_fitting_models=tuple(disk_and_mem_fitting),
        install_queue=tuple(queue),
        total_download_gb=total_dl_gb,
        disk_constrained_downgrade=disk_downgraded,
        commercial_only=commercial_only,
        rationale=tuple(rationale),
        warnings=tuple(warnings),
    )


def load_saved_hardware_plan(root_dir: Path | None = None) -> dict[str, Any] | None:
    """Read `dist/models/hardware_model_plan.json` persisted during installation (zero network)."""
    base = root_dir or Path(__file__).resolve().parent.parent.parent
    plan_path = base / "dist" / "models" / "hardware_model_plan.json"
    if not plan_path.exists():
        return None
    try:
        data = json.loads(plan_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None
