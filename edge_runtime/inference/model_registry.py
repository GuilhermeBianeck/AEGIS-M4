"""Section 6.2 & 6.3 — Computer-Agnostic Offline Model Registry & Operating Profiles (v9.4.0).

Supports BOTH:
- Apple Silicon Unified Memory (`mlx` 4-bit / 8-bit safetensors snapshots, 1.2B -> 72B)
- Cross-Platform Windows / Linux / Intel Mac (`gguf` Q4_K_M weights via native `llama-cpp-python`
  or loopback-only `127.0.0.1` Ollama / `llama-server`, 1.5B -> 72B)
- User-dropped custom `.gguf` models placed in `dist/models/`

100% air-gapped (Law 7): ZERO network or socket calls occur anywhere in this module.
"""

from __future__ import annotations

import json
import os
import platform
import re
import struct
import subprocess
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

import psutil

from edge_runtime.inference.hardware_profiler import (
    HardwareProfile,
    detect_host_hardware,
    load_saved_hardware_plan,
)


class OperatingProfile(str, Enum):
    FULL = "FULL"
    ECONOMY = "ECONOMY"
    REFERENCE = "REFERENCE"
    EMERGENCY = "EMERGENCY"


@dataclass(frozen=True)
class ModelSpec:
    model_id: str
    hf_repo_id: str
    profile: OperatingProfile
    quantization: str
    estimated_weights_gb: float
    max_context_tokens: int
    supports_vision: bool
    notes: str
    local_snapshot_path: Path | None = None
    specialist_domains: tuple[str, ...] = ()
    license_id: str = "Apache-2.0"
    backend: str = "mlx"  # "mlx" | "gguf"
    min_memory_gb: float = 4.0
    recommended_tier: str = "STANDARD_16GB"
    gguf_filename: str = ""
    ollama_tag: str = ""
    is_aegis_finetuned: bool = False

    @property
    def is_locally_cached(self) -> bool:
        return self.local_snapshot_path is not None and self.local_snapshot_path.exists()


def _checkpoint_has_vision_tower(snapshot_path: Path | None, default: bool = False) -> bool:
    """Inspect local safetensors index or header (ZERO tensor load, <1 ms) to verify vision_tower presence."""
    if snapshot_path is None or not snapshot_path.exists() or not snapshot_path.is_dir():
        return default
    idx_path = snapshot_path / "model.safetensors.index.json"
    if idx_path.exists():
        try:
            wm = json.loads(idx_path.read_text(encoding="utf-8")).get("weight_map", {})
            if isinstance(wm, dict) and wm:
                return any("vision" in k.lower() for k in wm)
        except Exception:
            return default
    single_sf = snapshot_path / "model.safetensors"
    if single_sf.exists():
        try:
            with single_sf.open("rb") as f:
                raw_len = f.read(8)
                if len(raw_len) == 8:
                    hdr_len = struct.unpack("<Q", raw_len)[0]
                    if 0 < hdr_len <= 32 * 1024 * 1024:
                        hdr_bytes = f.read(hdr_len)
                        return b"vision_tower" in hdr_bytes or b"vision_model" in hdr_bytes
        except Exception:
            return default
    return default


def _resolve_local_hf_snapshot(hf_repo_id: str) -> Path | None:
    """Resolve an already-cached local HuggingFace MLX snapshot directory with ZERO network access."""
    hub_dir = Path(os.environ.get("HF_HUB_CACHE", Path.home() / ".cache" / "huggingface" / "hub"))
    folder_name = "models--" + hf_repo_id.replace("/", "--")
    snapshots_dir = hub_dir / folder_name / "snapshots"
    if not snapshots_dir.exists():
        return None
    candidates = sorted(
        (p for p in snapshots_dir.iterdir() if p.is_dir() and (p / "config.json").exists()),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return candidates[0] if candidates else None


def _resolve_local_hf_gguf(hf_repo_id: str, gguf_filename: str) -> Path | None:
    """Resolve an already-cached local HuggingFace `.gguf` file with ZERO network access."""
    if not hf_repo_id or not gguf_filename:
        return None
    hub_dir = Path(os.environ.get("HF_HUB_CACHE", Path.home() / ".cache" / "huggingface" / "hub"))
    folder_name = "models--" + hf_repo_id.replace("/", "--")
    snapshots_dir = hub_dir / folder_name / "snapshots"
    if not snapshots_dir.exists():
        return None
    snaps = sorted(
        (p for p in snapshots_dir.iterdir() if p.is_dir()),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    for snap in snaps:
        cand = snap / gguf_filename
        if cand.exists() and cand.is_file():
            return cand
        for gf in snap.glob("*.gguf"):
            if gguf_filename.lower() in gf.name.lower():
                return gf
    return None


def _resolve_local_dist_model(*model_dir_names: str, models_dir: Path | None = None) -> Path | None:
    """Resolve a locally provisioned MLX model under `dist/models/<name>` (ZERO network)."""
    base_dist = models_dir or (Path(__file__).resolve().parent.parent.parent / "dist" / "models")
    for name in model_dir_names:
        candidate = base_dist / name
        if candidate.is_dir() and (candidate / "config.json").exists():
            return candidate
    return None


def _resolve_local_dist_gguf(
    gguf_filename: str,
    model_dir_name: str = "",
    hf_repo_id: str = "",
    models_dir: Path | None = None,
) -> Path | None:
    """Resolve a locally provisioned `.gguf` checkpoint under `dist/models/` or HF cache (ZERO network)."""
    base_dist = models_dir or (Path(__file__).resolve().parent.parent.parent / "dist" / "models")
    if model_dir_name:
        sub = base_dist / model_dir_name
        if sub.is_dir():
            exact = sub / gguf_filename
            if exact.is_file():
                return exact
            for gf in sorted(sub.glob("*.gguf")):
                return gf
    if gguf_filename:
        direct = base_dist / gguf_filename
        if direct.is_file():
            return direct
    # Only fall back to shared user HF cache when using the default repo dist/models directory
    default_dist = Path(__file__).resolve().parent.parent.parent / "dist" / "models"
    if hf_repo_id and (models_dir is None or models_dir.resolve() == default_dist.resolve()):
        return _resolve_local_hf_gguf(hf_repo_id, gguf_filename)
    return None


class MLXModelRegistry:
    """Computer-agnostic local-only model registry (MLX on Apple Silicon + GGUF on Windows/Linux/Intel Mac)."""

    def __init__(
        self,
        models_dir: Path | None = None,
        hardware_profile: HardwareProfile | None = None,
    ) -> None:
        self._models_dir = models_dir or (Path(__file__).resolve().parent.parent.parent / "dist" / "models")
        self._root_dir = self._models_dir.parent.parent if self._models_dir.name == "models" else Path(__file__).resolve().parent.parent.parent
        self._hw: HardwareProfile = hardware_profile or detect_host_hardware(self._root_dir)

        use_hf_cache = self._models_dir.resolve() == (Path(__file__).resolve().parent.parent.parent / "dist" / "models").resolve()

        def _mlx_path(dir_names: tuple[str, ...], hf_repo: str) -> Path | None:
            local = _resolve_local_dist_model(*dir_names, models_dir=self._models_dir)
            if local is not None:
                return local
            return _resolve_local_hf_snapshot(hf_repo) if use_hf_cache else None

        def _gguf_path(fname: str, dir_name: str, hf_repo: str) -> Path | None:
            return _resolve_local_dist_gguf(fname, dir_name, hf_repo, models_dir=self._models_dir)

        # Resolve local MLX checkpoints (1.2B -> 72B)
        qwen72_mlx = _mlx_path(("qwen2.5-72b-mlx-4bit",), "mlx-community/Qwen2.5-72B-Instruct-4bit")
        llama70_mlx = _mlx_path(("llama-3.3-70b-mlx-4bit",), "mlx-community/Llama-3.3-70B-Instruct-4bit")
        gemma27_8b_mlx = _mlx_path(("gemma-3-27b-mlx-8bit",), "mlx-community/gemma-3-27b-it-8bit")
        qwen32_mlx = _mlx_path(("qwen2.5-32b-mlx-4bit",), "mlx-community/Qwen2.5-32B-Instruct-4bit")
        gemma27_4b_mlx = _mlx_path(("gemma-3-27b-mlx-4bit",), "mlx-community/gemma-3-27b-it-4bit")
        qwen14_mlx = _mlx_path(("qwen2.5-14b-mlx-4bit",), "mlx-community/Qwen2.5-14B-Instruct-4bit")
        aegis_12b_snap = _mlx_path(("aegis-12b-mlx-4bit", "aegis-gemma-3-12b-mlx-4bit"), "Ggabc/AEGIS-12B-MLX-4bit")
        aegis_e4b_snap = _mlx_path(("aegis-e4b-mlx-4bit", "aegis-gemma-4-e4b-mlx-4bit"), "Ggabc/AEGIS-E4B-MLX-4bit")
        medgemma2_snap = _mlx_path(("medgemma-2-e4b-mlx-4bit",), "nativ-community/medgemma-2-E4B-it-4bit")
        gemma4_ud_snap = _mlx_path(("gemma-4-e4b-mlx-4bit",), "unsloth/gemma-4-E4B-it-UD-MLX-4bit")
        gemma3_12b_snap = _mlx_path(("gemma-3-12b-mlx-4bit",), "mlx-community/gemma-3-12b-it-4bit")
        qwen4b_snap = _mlx_path(("qwen3.5-4b-mlx-4bit",), "mlx-community/Qwen3.5-4B-4bit")
        qwen2b_snap = _mlx_path(("qwen3.5-2b-mlx-4bit",), "mlx-community/Qwen3.5-2B-4bit")
        lfm1b_snap = _mlx_path(("lfm2.5-1.2b-mlx-4bit",), "LiquidAI/LFM2.5-1.2B-Instruct-MLX-4bit")

        self._specs: list[ModelSpec] = [
            # --- FLAGSHIP APPLE SILICON MLX TIERS (32 GB / 48 GB / 64 GB–192 GB) ---
            ModelSpec(
                model_id="qwen2.5-72b-mlx-4bit",
                hf_repo_id="mlx-community/Qwen2.5-72B-Instruct-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (72B Superstation)",
                estimated_weights_gb=41.0,
                max_context_tokens=32768,
                supports_vision=False,
                notes="Flagship 72B general/engineering model for 64–192 GB Apple Silicon Max/Ultra systems.",
                local_snapshot_path=qwen72_mlx,
                license_id="Qwen-License / Apache-2.0",
                backend="mlx",
                min_memory_gb=45.0,
                recommended_tier="SUPERSTATION_64GB_PLUS",
            ),
            ModelSpec(
                model_id="llama-3.3-70b-mlx-4bit",
                hf_repo_id="mlx-community/Llama-3.3-70B-Instruct-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (70B Superstation)",
                estimated_weights_gb=39.5,
                max_context_tokens=32768,
                supports_vision=False,
                notes="Flagship 70B multilingual reasoning model for 64+ GB Apple Silicon workstations.",
                local_snapshot_path=llama70_mlx,
                license_id="Llama-3.3-Community",
                backend="mlx",
                min_memory_gb=44.0,
                recommended_tier="SUPERSTATION_64GB_PLUS",
            ),
            ModelSpec(
                model_id="gemma-3-27b-mlx-8bit",
                hf_repo_id="mlx-community/gemma-3-27b-it-8bit",
                profile=OperatingProfile.FULL,
                quantization="8-bit MLX (High-Precision Multimodal)",
                estimated_weights_gb=29.0,
                max_context_tokens=32768,
                supports_vision=_checkpoint_has_vision_tower(gemma27_8b_mlx, default=True),
                notes="Near-lossless 8-bit 27B multimodal model for 48+ GB Apple Silicon systems.",
                local_snapshot_path=gemma27_8b_mlx,
                license_id="Gemma-Terms",
                backend="mlx",
                min_memory_gb=33.0,
                recommended_tier="SUPERSTATION_64GB_PLUS",
            ),
            ModelSpec(
                model_id="qwen2.5-32b-mlx-4bit",
                hf_repo_id="mlx-community/Qwen2.5-32B-Instruct-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (32B Workstation)",
                estimated_weights_gb=18.5,
                max_context_tokens=32768,
                supports_vision=False,
                notes="Apache-2.0 32B engineering & reasoning flagship for 32–48 GB Apple Silicon workstations.",
                local_snapshot_path=qwen32_mlx,
                license_id="Apache-2.0",
                backend="mlx",
                min_memory_gb=22.0,
                recommended_tier="WORKSTATION_32GB",
            ),
            ModelSpec(
                model_id="gemma-3-27b-mlx-4bit",
                hf_repo_id="mlx-community/gemma-3-27b-it-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (27B Multimodal)",
                estimated_weights_gb=15.5,
                max_context_tokens=32768,
                supports_vision=_checkpoint_has_vision_tower(gemma27_4b_mlx, default=True),
                notes="27B multimodal text+vision model for 24–36 GB Apple Silicon Macs.",
                local_snapshot_path=gemma27_4b_mlx,
                license_id="Gemma-Terms",
                backend="mlx",
                min_memory_gb=17.0,
                recommended_tier="WORKSTATION_32GB",
            ),
            # --- AEGIS FINE-TUNED & STANDARD 16 GB APPLE SILICON TIER ---
            ModelSpec(
                model_id="aegis-12b-mlx-4bit",
                hf_repo_id="Ggabc/AEGIS-12B-MLX-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=6.3,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(aegis_12b_snap, default=False),
                notes="AEGIS-12B (Gemma 4 12B Apache-2.0 derivative) fine-tuned via v6.0 SFT+DPO & quantized to 4-bit MLX.",
                local_snapshot_path=aegis_12b_snap,
                license_id="Gemma-Terms / Apache-2.0",
                backend="mlx",
                min_memory_gb=9.5,
                recommended_tier="STANDARD_16GB",
                is_aegis_finetuned=True,
            ),
            ModelSpec(
                model_id="qwen2.5-14b-mlx-4bit",
                hf_repo_id="mlx-community/Qwen2.5-14B-Instruct-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (14B Apache-2.0)",
                estimated_weights_gb=8.5,
                max_context_tokens=32768,
                supports_vision=False,
                notes="Apache-2.0 14B model for 16–24 GB Apple Silicon systems.",
                local_snapshot_path=qwen14_mlx,
                license_id="Apache-2.0",
                backend="mlx",
                min_memory_gb=11.0,
                recommended_tier="STANDARD_16GB",
            ),
            ModelSpec(
                model_id="aegis-e4b-mlx-4bit",
                hf_repo_id="Ggabc/AEGIS-E4B-MLX-4bit",
                profile=OperatingProfile.ECONOMY,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=4.0,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(aegis_e4b_snap, default=False),
                notes="AEGIS-E4B (Gemma 4 E4B derivative) fine-tuned via v6.0 SFT+DPO & quantized to 4-bit MLX.",
                local_snapshot_path=aegis_e4b_snap,
                license_id="Gemma-Terms / Apache-2.0",
                backend="mlx",
                min_memory_gb=5.4,
                recommended_tier="EDGE_ULTRA_COMPACT",
                is_aegis_finetuned=True,
            ),
            ModelSpec(
                model_id="medgemma-2-e4b-mlx-4bit",
                hf_repo_id="nativ-community/medgemma-2-E4B-it-4bit",
                profile=OperatingProfile.ECONOMY,
                quantization="4-bit MLX (Google MedGemma 2 Clinical & Multimodal Specialist)",
                estimated_weights_gb=4.8,
                max_context_tokens=32768,
                supports_vision=_checkpoint_has_vision_tower(medgemma2_snap, default=True),
                notes=(
                    "Google MedGemma 2 E4B (gemma4 architecture) 4-bit MLX clinical & medical vision specialist "
                    "(vision_tower + audio_tower intact). Governed by Google Health AI Developer Foundations (HAI-DEF) Terms."
                ),
                local_snapshot_path=medgemma2_snap,
                specialist_domains=("D07", "D08"),
                license_id="HAI-DEF",
                backend="mlx",
                min_memory_gb=8.0,
                recommended_tier="STANDARD_16GB",
            ),
            ModelSpec(
                model_id="aegis-gemma-3-12b-mlx-4bit",
                hf_repo_id="local/AEGIS-12B-MLX-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=6.3,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(
                    _resolve_local_dist_model("aegis-gemma-3-12b-mlx-4bit", "aegis-12b-mlx-4bit", models_dir=self._models_dir),
                    default=False,
                ),
                notes="Legacy alias for AEGIS-12B (Gemma 3 12B SFT+DPO 4-bit MLX).",
                local_snapshot_path=_resolve_local_dist_model(
                    "aegis-gemma-3-12b-mlx-4bit", "aegis-12b-mlx-4bit", models_dir=self._models_dir
                ),
                backend="mlx",
                min_memory_gb=9.5,
                recommended_tier="STANDARD_16GB",
                is_aegis_finetuned=True,
            ),
            ModelSpec(
                model_id="aegis-gemma-4-e4b-mlx-4bit",
                hf_repo_id="local/AEGIS-E4B-MLX-4bit",
                profile=OperatingProfile.ECONOMY,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=4.0,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(
                    _resolve_local_dist_model("aegis-gemma-4-e4b-mlx-4bit", "aegis-e4b-mlx-4bit", models_dir=self._models_dir),
                    default=False,
                ),
                notes="Legacy alias for AEGIS-E4B (Gemma 4 E4B SFT+DPO 4-bit MLX).",
                local_snapshot_path=_resolve_local_dist_model(
                    "aegis-gemma-4-e4b-mlx-4bit", "aegis-e4b-mlx-4bit", models_dir=self._models_dir
                ),
                backend="mlx",
                min_memory_gb=5.4,
                recommended_tier="EDGE_ULTRA_COMPACT",
                is_aegis_finetuned=True,
            ),
            ModelSpec(
                model_id="gemma-4-e4b-mlx-4bit",
                hf_repo_id="unsloth/gemma-4-E4B-it-UD-MLX-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX",
                estimated_weights_gb=5.0,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(gemma4_ud_snap, default=True),
                notes="Official Gemma 4 E4B (multimodal) 4-bit MLX checkpoint when provisioned onto offline SSD.",
                local_snapshot_path=gemma4_ud_snap,
                backend="mlx",
                min_memory_gb=6.5,
                recommended_tier="STANDARD_16GB",
            ),
            ModelSpec(
                model_id="gemma-3-12b-mlx-4bit",
                hf_repo_id="mlx-community/gemma-3-12b-it-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX",
                estimated_weights_gb=7.5,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(gemma3_12b_snap, default=True),
                notes="Official Gemma 3 12B 4-bit MLX checkpoint when provisioned onto offline SSD.",
                local_snapshot_path=gemma3_12b_snap,
                backend="mlx",
                min_memory_gb=10.5,
                recommended_tier="STANDARD_16GB",
            ),
            ModelSpec(
                model_id="qwen3.5-4b-mlx-4bit",
                hf_repo_id="mlx-community/Qwen3.5-4B-4bit",
                profile=OperatingProfile.ECONOMY,
                quantization="4-bit MLX",
                estimated_weights_gb=2.6,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(qwen4b_snap, default=True),
                notes="Verified locally cached multimodal MLX 4-bit checkpoint for 8–16 GB Apple Silicon.",
                local_snapshot_path=qwen4b_snap,
                backend="mlx",
                min_memory_gb=4.2,
                recommended_tier="EDGE_ULTRA_COMPACT",
            ),
            ModelSpec(
                model_id="qwen3.5-2b-mlx-4bit",
                hf_repo_id="mlx-community/Qwen3.5-2B-4bit",
                profile=OperatingProfile.ECONOMY,
                quantization="4-bit MLX",
                estimated_weights_gb=1.5,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(qwen2b_snap, default=True),
                notes="Verified locally cached compact multimodal MLX 4-bit checkpoint.",
                local_snapshot_path=qwen2b_snap,
                backend="mlx",
                min_memory_gb=3.0,
                recommended_tier="EDGE_ULTRA_COMPACT",
            ),
            ModelSpec(
                model_id="lfm2.5-1.2b-mlx-4bit",
                hf_repo_id="LiquidAI/LFM2.5-1.2B-Instruct-MLX-4bit",
                profile=OperatingProfile.ECONOMY,
                quantization="4-bit MLX",
                estimated_weights_gb=0.8,
                max_context_tokens=24576,
                supports_vision=False,
                notes="Ultra-fast, ultra-low-memory verified local MLX 4-bit fallback checkpoint.",
                local_snapshot_path=lfm1b_snap,
                license_id="LFM-Open-1.0",
                backend="mlx",
                min_memory_gb=2.0,
                recommended_tier="EDGE_ULTRA_COMPACT",
            ),
            # --- CROSS-PLATFORM GGUF TIERS (Windows / Linux / Intel Mac — CUDA / ROCm / Vulkan / CPU) ---
            ModelSpec(
                model_id="qwen2.5-72b-gguf-q4",
                hf_repo_id="bartowski/Qwen2.5-72B-Instruct-GGUF",
                profile=OperatingProfile.FULL,
                quantization="GGUF Q4_K_M (72B Multi-GPU/64GB+)",
                estimated_weights_gb=47.4,
                max_context_tokens=32768,
                supports_vision=False,
                notes="Cross-platform 72B GGUF Q4_K_M for 64–80 GB+ CUDA/ROCm workstations.",
                local_snapshot_path=_gguf_path("Qwen2.5-72B-Instruct-Q4_K_M.gguf", "qwen2.5-72b-gguf-q4", "bartowski/Qwen2.5-72B-Instruct-GGUF"),
                license_id="Qwen-License / Apache-2.0",
                backend="gguf",
                min_memory_gb=50.0,
                recommended_tier="SUPERSTATION_64GB_PLUS",
                gguf_filename="Qwen2.5-72B-Instruct-Q4_K_M.gguf",
                ollama_tag="qwen2.5:72b",
            ),
            ModelSpec(
                model_id="llama-3.3-70b-gguf-q4",
                hf_repo_id="bartowski/Llama-3.3-70B-Instruct-GGUF",
                profile=OperatingProfile.FULL,
                quantization="GGUF Q4_K_M (70B 48GB+ VRAM)",
                estimated_weights_gb=42.5,
                max_context_tokens=32768,
                supports_vision=False,
                notes="Cross-platform 70B GGUF Q4_K_M for 48 GB+ GPU workstations (Dual RTX 3090/4090, RTX 6000 Ada).",
                local_snapshot_path=_gguf_path("Llama-3.3-70B-Instruct-Q4_K_M.gguf", "llama-3.3-70b-gguf-q4", "bartowski/Llama-3.3-70B-Instruct-GGUF"),
                license_id="Llama-3.3-Community",
                backend="gguf",
                min_memory_gb=42.0,
                recommended_tier="SUPERSTATION_64GB_PLUS",
                gguf_filename="Llama-3.3-70B-Instruct-Q4_K_M.gguf",
                ollama_tag="llama3.3:70b",
            ),
            ModelSpec(
                model_id="qwen2.5-32b-gguf-q4",
                hf_repo_id="bartowski/Qwen2.5-32B-Instruct-GGUF",
                profile=OperatingProfile.FULL,
                quantization="GGUF Q4_K_M (32B 24GB+ VRAM)",
                estimated_weights_gb=19.9,
                max_context_tokens=32768,
                supports_vision=False,
                notes="Apache-2.0 32B GGUF Q4_K_M fitting inside 24–32 GB GPUs (RTX 3090/4090/5090, RX 7900 XTX).",
                local_snapshot_path=_gguf_path("Qwen2.5-32B-Instruct-Q4_K_M.gguf", "qwen2.5-32b-gguf-q4", "bartowski/Qwen2.5-32B-Instruct-GGUF"),
                license_id="Apache-2.0",
                backend="gguf",
                min_memory_gb=20.5,
                recommended_tier="WORKSTATION_32GB",
                gguf_filename="Qwen2.5-32B-Instruct-Q4_K_M.gguf",
                ollama_tag="qwen2.5:32b",
            ),
            ModelSpec(
                model_id="gemma-3-27b-gguf-q4",
                hf_repo_id="bartowski/google_gemma-3-27b-it-GGUF",
                profile=OperatingProfile.FULL,
                quantization="GGUF Q4_K_M (27B 20GB+ VRAM)",
                estimated_weights_gb=16.6,
                max_context_tokens=32768,
                supports_vision=False,
                notes="27B Gemma 3 GGUF Q4_K_M for 20–24 GB VRAM workstations.",
                local_snapshot_path=_gguf_path("google_gemma-3-27b-it-Q4_K_M.gguf", "gemma-3-27b-gguf-q4", "bartowski/google_gemma-3-27b-it-GGUF"),
                license_id="Gemma-Terms",
                backend="gguf",
                min_memory_gb=17.5,
                recommended_tier="WORKSTATION_32GB",
                gguf_filename="google_gemma-3-27b-it-Q4_K_M.gguf",
                ollama_tag="gemma3:27b",
            ),
            ModelSpec(
                model_id="qwen2.5-14b-gguf-q4",
                hf_repo_id="bartowski/Qwen2.5-14B-Instruct-GGUF",
                profile=OperatingProfile.FULL,
                quantization="GGUF Q4_K_M (14B 12GB+ VRAM)",
                estimated_weights_gb=9.0,
                max_context_tokens=32768,
                supports_vision=False,
                notes="Apache-2.0 14B GGUF Q4_K_M for 12–16 GB GPUs or 32 GB CPU workstations.",
                local_snapshot_path=_gguf_path("Qwen2.5-14B-Instruct-Q4_K_M.gguf", "qwen2.5-14b-gguf-q4", "bartowski/Qwen2.5-14B-Instruct-GGUF"),
                license_id="Apache-2.0",
                backend="gguf",
                min_memory_gb=10.2,
                recommended_tier="STANDARD_16GB",
                gguf_filename="Qwen2.5-14B-Instruct-Q4_K_M.gguf",
                ollama_tag="qwen2.5:14b",
            ),
            ModelSpec(
                model_id="gemma-3-12b-gguf-q4",
                hf_repo_id="bartowski/google_gemma-3-12b-it-GGUF",
                profile=OperatingProfile.FULL,
                quantization="GGUF Q4_K_M (12B 10GB+ VRAM)",
                estimated_weights_gb=7.3,
                max_context_tokens=32768,
                supports_vision=False,
                notes="12B Gemma 3 GGUF Q4_K_M for 10–16 GB GPUs or 32 GB CPU hosts.",
                local_snapshot_path=_gguf_path("google_gemma-3-12b-it-Q4_K_M.gguf", "gemma-3-12b-gguf-q4", "bartowski/google_gemma-3-12b-it-GGUF"),
                license_id="Gemma-Terms",
                backend="gguf",
                min_memory_gb=8.5,
                recommended_tier="STANDARD_16GB",
                gguf_filename="google_gemma-3-12b-it-Q4_K_M.gguf",
                ollama_tag="gemma3:12b",
            ),
            ModelSpec(
                model_id="qwen2.5-7b-gguf-q4",
                hf_repo_id="bartowski/Qwen2.5-7B-Instruct-GGUF",
                profile=OperatingProfile.FULL,
                quantization="GGUF Q4_K_M (7B 8GB VRAM / 16GB CPU)",
                estimated_weights_gb=4.7,
                max_context_tokens=32768,
                supports_vision=False,
                notes="Apache-2.0 7B GGUF Q4_K_M fitting inside 8 GB GPUs (RTX 4060/3070) or 16 GB laptops.",
                local_snapshot_path=_gguf_path("Qwen2.5-7B-Instruct-Q4_K_M.gguf", "qwen2.5-7b-gguf-q4", "bartowski/Qwen2.5-7B-Instruct-GGUF"),
                license_id="Apache-2.0",
                backend="gguf",
                min_memory_gb=6.2,
                recommended_tier="STANDARD_16GB",
                gguf_filename="Qwen2.5-7B-Instruct-Q4_K_M.gguf",
                ollama_tag="qwen2.5:7b",
            ),
            ModelSpec(
                model_id="gemma-3-4b-gguf-q4",
                hf_repo_id="bartowski/google_gemma-3-4b-it-GGUF",
                profile=OperatingProfile.ECONOMY,
                quantization="GGUF Q4_K_M (4B 6GB VRAM / 8-16GB CPU)",
                estimated_weights_gb=2.6,
                max_context_tokens=24576,
                supports_vision=False,
                notes="Compact 4B Gemma 3 GGUF Q4_K_M for 6–8 GB GPUs and 8–16 GB laptops.",
                local_snapshot_path=_gguf_path("google_gemma-3-4b-it-Q4_K_M.gguf", "gemma-3-4b-gguf-q4", "bartowski/google_gemma-3-4b-it-GGUF"),
                license_id="Gemma-Terms",
                backend="gguf",
                min_memory_gb=4.0,
                recommended_tier="EDGE_ULTRA_COMPACT",
                gguf_filename="google_gemma-3-4b-it-Q4_K_M.gguf",
                ollama_tag="gemma3:4b",
            ),
            ModelSpec(
                model_id="qwen2.5-3b-gguf-q4",
                hf_repo_id="Qwen/Qwen2.5-3B-Instruct-GGUF",
                profile=OperatingProfile.ECONOMY,
                quantization="GGUF Q4_K_M (3B 8GB Laptop / RPi 5)",
                estimated_weights_gb=2.0,
                max_context_tokens=24576,
                supports_vision=False,
                notes="Fast Apache-2.0 3B GGUF Q4_K_M for 8 GB laptops and Raspberry Pi 5 8 GB.",
                local_snapshot_path=_gguf_path("qwen2.5-3b-instruct-q4_k_m.gguf", "qwen2.5-3b-gguf-q4", "Qwen/Qwen2.5-3B-Instruct-GGUF"),
                license_id="Apache-2.0",
                backend="gguf",
                min_memory_gb=3.5,
                recommended_tier="EDGE_ULTRA_COMPACT",
                gguf_filename="qwen2.5-3b-instruct-q4_k_m.gguf",
                ollama_tag="qwen2.5:3b",
            ),
            ModelSpec(
                model_id="qwen2.5-1.5b-gguf-q4",
                hf_repo_id="Qwen/Qwen2.5-1.5B-Instruct-GGUF",
                profile=OperatingProfile.ECONOMY,
                quantization="GGUF Q4_K_M (1.5B Ultra-Compact)",
                estimated_weights_gb=1.1,
                max_context_tokens=16384,
                supports_vision=False,
                notes="Ultra-compact 1.5B Apache-2.0 GGUF fallback for low-RAM or low-disk PCs.",
                local_snapshot_path=_gguf_path("qwen2.5-1.5b-instruct-q4_k_m.gguf", "qwen2.5-1.5b-gguf-q4", "Qwen/Qwen2.5-1.5B-Instruct-GGUF"),
                license_id="Apache-2.0",
                backend="gguf",
                min_memory_gb=2.4,
                recommended_tier="EDGE_ULTRA_COMPACT",
                gguf_filename="qwen2.5-1.5b-instruct-q4_k_m.gguf",
                ollama_tag="qwen2.5:1.5b",
            ),
        ]

        # Auto-discover any user-dropped custom `.gguf` files directly under `dist/models/`
        self._discover_custom_gguf_files()

    def _discover_custom_gguf_files(self) -> None:
        if not self._models_dir.exists():
            return
        known_paths = {
            s.local_snapshot_path.resolve()
            for s in self._specs
            if s.local_snapshot_path is not None and s.local_snapshot_path.exists()
        }
        for gf in sorted(self._models_dir.glob("*.gguf")):
            if gf.resolve() in known_paths:
                continue
            size_gb = round(max(0.1, gf.stat().st_size / (1024**3)), 2)
            slug = re.sub(r"[^a-z0-9._-]+", "-", gf.stem.lower()).strip("-") or "local"
            self._specs.append(
                ModelSpec(
                    model_id=f"custom-gguf-{slug}",
                    hf_repo_id=f"local/{gf.name}",
                    profile=OperatingProfile.FULL if size_gb >= 5.0 else OperatingProfile.ECONOMY,
                    quantization="Local User GGUF",
                    estimated_weights_gb=size_gb,
                    max_context_tokens=16384,
                    supports_vision=False,
                    notes=f"Auto-discovered local GGUF checkpoint: {gf.name} ({size_gb:.2f} GB).",
                    local_snapshot_path=gf,
                    license_id="User-Provided",
                    backend="gguf",
                    min_memory_gb=round(size_gb * 1.25, 2),
                    recommended_tier="STANDARD_16GB",
                    gguf_filename=gf.name,
                )
            )

    @property
    def hardware_profile(self) -> HardwareProfile:
        return self._hw

    def is_backend_supported_on_host(self, backend: str) -> bool:
        if backend == "mlx":
            return self._hw.is_apple_silicon
        if backend == "gguf":
            return True
        return False

    def fits_current_host(self, spec: ModelSpec) -> bool:
        if not self.is_backend_supported_on_host(spec.backend):
            return False
        budget = self._hw.effective_model_memory_gb
        if budget <= 0:
            return False
        return spec.min_memory_gb <= budget

    def list_models(self) -> list[ModelSpec]:
        return list(self._specs)

    def list_compatible_models(self) -> list[ModelSpec]:
        return [s for s in self._specs if self.is_backend_supported_on_host(s.backend)]

    def get_by_id(self, model_id: str) -> ModelSpec | None:
        for s in self._specs:
            if s.model_id == model_id:
                return s
        return None

    def select_for_profile(self, profile: OperatingProfile) -> ModelSpec | None:
        """Select the highest-capability locally cached model compatible with this host & profile (never downloads)."""
        if profile in (OperatingProfile.REFERENCE, OperatingProfile.EMERGENCY):
            return None

        # 1. Honor saved hardware-adaptive model plan (`dist/models/hardware_model_plan.json`) if cached & compatible
        saved_plan = load_saved_hardware_plan(self._root_dir)
        if saved_plan:
            key = "primary_model" if profile == OperatingProfile.FULL else "economy_model"
            planned = saved_plan.get(key) or (saved_plan.get("primary_model") if profile == OperatingProfile.ECONOMY else None)
            if isinstance(planned, dict) and planned.get("model_id"):
                cand = self.get_by_id(str(planned["model_id"]))
                if cand is not None and cand.is_locally_cached and self.is_backend_supported_on_host(cand.backend):
                    return cand

        # 2. Filter to host-compatible locally cached general models
        compatible_cached = [
            s for s in self._specs
            if s.is_locally_cached
            and not s.specialist_domains
            and self.is_backend_supported_on_host(s.backend)
        ]
        if not compatible_cached:
            # Last resort: any compatible cached checkpoint (including specialist)
            any_compat = sorted(
                (s for s in self._specs if s.is_locally_cached and self.is_backend_supported_on_host(s.backend)),
                key=lambda x: x.estimated_weights_gb if profile == OperatingProfile.ECONOMY else -x.estimated_weights_gb,
            )
            return any_compat[0] if any_compat else None

        # Prefer models that fit within host memory budget (unless user explicitly cached only one)
        fitting = [s for s in compatible_cached if self.fits_current_host(s)]
        pool = fitting if fitting else compatible_cached

        # On Apple Silicon prefer native MLX over GGUF when both are cached
        if self._hw.is_apple_silicon and any(s.backend == "mlx" for s in pool):
            pool = [s for s in pool if s.backend == "mlx"]

        preferred_profile = [s for s in pool if s.profile == profile]
        if preferred_profile:
            if profile == OperatingProfile.FULL:
                # On 16 GB Apple Silicon prefer AEGIS-12B fine-tuned; on 24–192 GB unlock larger 27B/32B/70B/72B cached checkpoints!
                return max(
                    preferred_profile,
                    key=lambda x: (
                        1 if (self._hw.total_ram_gb < 23.5 and x.is_aegis_finetuned) else 0,
                        x.estimated_weights_gb,
                    ),
                )
            # ECONOMY: prefer AEGIS-E4B fine-tuned if cached, else snappy compact checkpoint
            aegis_e = [s for s in preferred_profile if s.is_aegis_finetuned]
            if aegis_e:
                return aegis_e[0]
            return preferred_profile[0]

        ordered = sorted(
            pool,
            key=lambda x: x.estimated_weights_gb if profile == OperatingProfile.ECONOMY else -x.estimated_weights_gb,
        )
        return ordered[0]

    def select_clinical_specialist(self) -> ModelSpec | None:
        """Return the locally cached clinical specialist checkpoint (e.g. MedGemma 2 E4B) if compatible & provisioned."""
        for s in self._specs:
            if (
                ("D07" in s.specialist_domains or "D08" in s.specialist_domains)
                and s.is_locally_cached
                and self.is_backend_supported_on_host(s.backend)
            ):
                return s
        return None

    def select_vision_model(self, *, prefer_clinical: bool = True) -> ModelSpec | None:
        """Return the best locally cached checkpoint with intact multimodal vision_tower weights."""
        vision_ready = [
            s for s in self._specs
            if s.is_locally_cached and s.supports_vision and self.is_backend_supported_on_host(s.backend)
        ]
        if not vision_ready:
            return None
        if prefer_clinical:
            for s in vision_ready:
                if "D07" in s.specialist_domains or "D08" in s.specialist_domains:
                    return s
        return vision_ready[0]


# Computer-agnostic alias (backwards-compatible with MLXModelRegistry)
LocalModelRegistry = MLXModelRegistry


def _profile_from_battery(pct: int | None, on_ac: bool | None) -> OperatingProfile:
    if pct is not None and on_ac is False:
        if pct <= 10:
            return OperatingProfile.EMERGENCY
        if pct <= 25:
            return OperatingProfile.ECONOMY
        return OperatingProfile.FULL
    return OperatingProfile.FULL


def read_battery_status() -> dict[str, Any]:
    """Cross-platform battery & AC power probe (macOS `pmset`, Linux/Windows `psutil` + `/sys/class/power_supply`, zero network)."""
    sys_name = platform.system()

    # 1. macOS: preserve exact `pmset -g batt` fidelity on MacBooks
    if sys_name == "Darwin":
        try:
            proc = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, timeout=3, check=False)
            out = proc.stdout
            if out.strip():
                pct_match = re.search(r"(\d+)%", out)
                pct = int(pct_match.group(1)) if pct_match else None
                on_ac = "AC Power" in out or pct is None
                rec = _profile_from_battery(pct, on_ac)
                return {
                    "battery_pct": pct,
                    "on_ac_power": on_ac,
                    "recommended_profile": rec.value,
                    "power_source": "AC_DESKTOP" if pct is None else ("AC_POWER" if on_ac else "BATTERY"),
                }
        except Exception:
            pass

    # 2. Cross-platform `psutil.sensors_battery()` (Linux, Windows, macOS fallback)
    try:
        batt = psutil.sensors_battery()
        if batt is None:
            # Desktop workstation / server without battery -> mains AC power
            return {
                "battery_pct": None,
                "on_ac_power": True,
                "recommended_profile": OperatingProfile.FULL.value,
                "power_source": "AC_DESKTOP",
            }
        pct = int(round(batt.percent))
        on_ac = bool(batt.power_plugged)
        rec = _profile_from_battery(pct, on_ac)
        return {
            "battery_pct": pct,
            "on_ac_power": on_ac,
            "recommended_profile": rec.value,
            "power_source": "AC_POWER" if on_ac else "BATTERY",
        }
    except Exception:
        pass

    # 3. Linux `/sys/class/power_supply` direct read fallback
    if sys_name == "Linux":
        try:
            ps_root = Path("/sys/class/power_supply")
            if ps_root.exists():
                for bat_dir in sorted(ps_root.glob("BAT*")):
                    cap_f = bat_dir / "capacity"
                    st_f = bat_dir / "status"
                    if cap_f.exists():
                        pct = int(cap_f.read_text(encoding="utf-8").strip())
                        st = st_f.read_text(encoding="utf-8").strip().lower() if st_f.exists() else ""
                        on_ac = st in ("charging", "full", "not charging")
                        rec = _profile_from_battery(pct, on_ac)
                        return {
                            "battery_pct": pct,
                            "on_ac_power": on_ac,
                            "recommended_profile": rec.value,
                            "power_source": "AC_POWER" if on_ac else "BATTERY",
                        }
        except Exception:
            pass

    return {
        "battery_pct": None,
        "on_ac_power": None,
        "recommended_profile": OperatingProfile.REFERENCE.value,
        "power_source": "UNKNOWN",
    }
