"""Section 6.2 & 6.3 — Configurable Offline MLX Model Registry & Operating Profiles."""

from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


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

    @property
    def is_locally_cached(self) -> bool:
        return self.local_snapshot_path is not None and self.local_snapshot_path.exists()


def _resolve_local_hf_snapshot(hf_repo_id: str) -> Path | None:
    """Resolve an already-cached local HuggingFace snapshot directory with ZERO network access."""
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


def _resolve_local_dist_model(*model_dir_names: str) -> Path | None:
    """Resolve a locally imported cloud-fine-tuned MLX model under dist/models/<name> (ZERO network)."""
    base_dist = Path(__file__).resolve().parent.parent.parent / "dist" / "models"
    for name in model_dir_names:
        candidate = base_dist / name
        if candidate.is_dir() and (candidate / "config.json").exists():
            return candidate
    return None


class MLXModelRegistry:
    """Local-only model registry supporting Cloud-Fine-Tuned AEGIS-<Size> (Gemma 4 / Gemma 3) + cached MLX 4-bit checkpoints."""

    def __init__(self) -> None:
        self._specs: list[ModelSpec] = [
            ModelSpec(
                model_id="aegis-12b-mlx-4bit",
                hf_repo_id="Ggabc/AEGIS-12B",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=6.3,
                max_context_tokens=24576,
                supports_vision=True,
                notes="AEGIS-12B (Gemma 4 12B Apache-2.0 derivative) fine-tuned via v6.0 SFT+DPO & quantized to 4-bit MLX.",
                local_snapshot_path=_resolve_local_dist_model("aegis-12b-mlx-4bit", "aegis-gemma-3-12b-mlx-4bit")
                or _resolve_local_hf_snapshot("Ggabc/AEGIS-12B-MLX-4bit"),
            ),
            ModelSpec(
                model_id="aegis-e4b-mlx-4bit",
                hf_repo_id="Ggabc/AEGIS-E4B",
                profile=OperatingProfile.ECONOMY,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=4.0,
                max_context_tokens=24576,
                supports_vision=True,
                notes="AEGIS-E4B (Gemma 4 E4B Apache-2.0 multimodal derivative) fine-tuned via v6.0 SFT+DPO & quantized to 4-bit MLX.",
                local_snapshot_path=_resolve_local_dist_model("aegis-e4b-mlx-4bit", "aegis-gemma-4-e4b-mlx-4bit")
                or _resolve_local_hf_snapshot("Ggabc/AEGIS-E4B-MLX-4bit"),
            ),
            ModelSpec(
                model_id="aegis-gemma-3-12b-mlx-4bit",
                hf_repo_id="local/AEGIS-12B-MLX-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=6.3,
                max_context_tokens=24576,
                supports_vision=True,
                notes="Legacy alias for AEGIS-12B (Gemma 3 12B SFT+DPO 4-bit MLX).",
                local_snapshot_path=_resolve_local_dist_model("aegis-gemma-3-12b-mlx-4bit", "aegis-12b-mlx-4bit"),
            ),
            ModelSpec(
                model_id="aegis-gemma-4-e4b-mlx-4bit",
                hf_repo_id="local/AEGIS-E4B-MLX-4bit",
                profile=OperatingProfile.ECONOMY,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=4.0,
                max_context_tokens=24576,
                supports_vision=True,
                notes="Legacy alias for AEGIS-E4B (Gemma 4 E4B SFT+DPO 4-bit MLX).",
                local_snapshot_path=_resolve_local_dist_model("aegis-gemma-4-e4b-mlx-4bit", "aegis-e4b-mlx-4bit"),
            ),
            ModelSpec(
                model_id="gemma-4-e4b-mlx-4bit",
                hf_repo_id="unsloth/gemma-4-E4B-it-UD-MLX-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX",
                estimated_weights_gb=5.0,
                max_context_tokens=24576,
                supports_vision=True,
                notes="Official Gemma 4 E4B (multimodal) 4-bit MLX checkpoint when provisioned onto offline SSD.",
                local_snapshot_path=_resolve_local_hf_snapshot("unsloth/gemma-4-E4B-it-UD-MLX-4bit"),
            ),
            ModelSpec(
                model_id="gemma-3-12b-mlx-4bit",
                hf_repo_id="mlx-community/gemma-3-12b-it-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX",
                estimated_weights_gb=7.5,
                max_context_tokens=24576,
                supports_vision=True,
                notes="Official Gemma 3 12B 4-bit MLX checkpoint when provisioned onto offline SSD.",
                local_snapshot_path=_resolve_local_hf_snapshot("mlx-community/gemma-3-12b-it-4bit"),
            ),
            ModelSpec(
                model_id="qwen3.5-4b-mlx-4bit",
                hf_repo_id="mlx-community/Qwen3.5-4B-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX",
                estimated_weights_gb=2.6,
                max_context_tokens=24576,
                supports_vision=True,
                notes="Verified locally cached multimodal MLX 4-bit checkpoint for 16 GB Apple Silicon.",
                local_snapshot_path=_resolve_local_hf_snapshot("mlx-community/Qwen3.5-4B-4bit"),
            ),
            ModelSpec(
                model_id="qwen3.5-2b-mlx-4bit",
                hf_repo_id="mlx-community/Qwen3.5-2B-4bit",
                profile=OperatingProfile.ECONOMY,
                quantization="4-bit MLX",
                estimated_weights_gb=1.5,
                max_context_tokens=24576,
                supports_vision=True,
                notes="Verified locally cached compact multimodal MLX 4-bit checkpoint.",
                local_snapshot_path=_resolve_local_hf_snapshot("mlx-community/Qwen3.5-2B-4bit"),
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
                local_snapshot_path=_resolve_local_hf_snapshot("LiquidAI/LFM2.5-1.2B-Instruct-MLX-4bit"),
            ),
        ]

    def list_models(self) -> list[ModelSpec]:
        return list(self._specs)

    def get_by_id(self, model_id: str) -> ModelSpec | None:
        for s in self._specs:
            if s.model_id == model_id:
                return s
        return None

    def select_for_profile(self, profile: OperatingProfile) -> ModelSpec | None:
        """Select the best locally cached model for the given operating profile (never downloads)."""
        if profile in (OperatingProfile.REFERENCE, OperatingProfile.EMERGENCY):
            return None
        preferred = [s for s in self._specs if s.profile == profile and s.is_locally_cached]
        if preferred:
            return preferred[0]
        # Fallback to any cached MLX model (ECONOMY prefers smallest footprint -> AEGIS-E4B; FULL prefers largest -> AEGIS-12B)
        any_cached = sorted(
            (s for s in self._specs if s.is_locally_cached),
            key=lambda x: x.estimated_weights_gb if profile == OperatingProfile.ECONOMY else -x.estimated_weights_gb,
        )
        return any_cached[0] if any_cached else None


def read_battery_status() -> dict[str, object]:
    """Read macOS battery level & AC power state via `pmset -g batt` (zero network)."""
    try:
        proc = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, timeout=3, check=False)
        out = proc.stdout
        pct_match = re.search(r"(\d+)%", out)
        pct = int(pct_match.group(1)) if pct_match else None
        on_ac = "AC Power" in out
        if pct is not None and not on_ac:
            if pct <= 10:
                recommended = OperatingProfile.EMERGENCY
            elif pct <= 25:
                recommended = OperatingProfile.ECONOMY
            else:
                recommended = OperatingProfile.FULL
        else:
            recommended = OperatingProfile.FULL
        return {
            "battery_pct": pct,
            "on_ac_power": on_ac,
            "recommended_profile": recommended.value,
        }
    except Exception:
        return {"battery_pct": None, "on_ac_power": None, "recommended_profile": OperatingProfile.REFERENCE.value}
