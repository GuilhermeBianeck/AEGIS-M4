"""Section 6.2 & 6.3 — Configurable Offline MLX Model Registry & Operating Profiles."""

from __future__ import annotations

import json
import os
import re
import struct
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
    specialist_domains: tuple[str, ...] = ()
    license_id: str = "Apache-2.0"

    @property
    def is_locally_cached(self) -> bool:
        return self.local_snapshot_path is not None and self.local_snapshot_path.exists()


def _checkpoint_has_vision_tower(snapshot_path: Path | None, default: bool = False) -> bool:
    """Inspect local safetensors index or header (ZERO tensor load, <1 ms) to verify vision_tower presence."""
    if snapshot_path is None or not snapshot_path.exists():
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
        aegis_12b_snap = _resolve_local_dist_model("aegis-12b-mlx-4bit", "aegis-gemma-3-12b-mlx-4bit") or _resolve_local_hf_snapshot(
            "Ggabc/AEGIS-12B-MLX-4bit"
        )
        aegis_e4b_snap = _resolve_local_dist_model("aegis-e4b-mlx-4bit", "aegis-gemma-4-e4b-mlx-4bit") or _resolve_local_hf_snapshot(
            "Ggabc/AEGIS-E4B-MLX-4bit"
        )
        medgemma2_snap = _resolve_local_dist_model("medgemma-2-e4b-mlx-4bit") or _resolve_local_hf_snapshot(
            "nativ-community/medgemma-2-E4B-it-4bit"
        )
        gemma4_ud_snap = _resolve_local_hf_snapshot("unsloth/gemma-4-E4B-it-UD-MLX-4bit")
        gemma3_12b_snap = _resolve_local_hf_snapshot("mlx-community/gemma-3-12b-it-4bit")
        qwen4b_snap = _resolve_local_hf_snapshot("mlx-community/Qwen3.5-4B-4bit")
        qwen2b_snap = _resolve_local_hf_snapshot("mlx-community/Qwen3.5-2B-4bit")

        self._specs: list[ModelSpec] = [
            ModelSpec(
                model_id="aegis-12b-mlx-4bit",
                hf_repo_id="Ggabc/AEGIS-12B",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=6.3,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(aegis_12b_snap, default=False),
                notes="AEGIS-12B (Gemma 4 12B Apache-2.0 derivative) fine-tuned via v6.0 SFT+DPO & quantized to 4-bit MLX.",
                local_snapshot_path=aegis_12b_snap,
                license_id="Gemma-Terms / Apache-2.0",
            ),
            ModelSpec(
                model_id="aegis-e4b-mlx-4bit",
                hf_repo_id="Ggabc/AEGIS-E4B",
                profile=OperatingProfile.ECONOMY,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=4.0,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(aegis_e4b_snap, default=False),
                notes="AEGIS-E4B (Gemma 4 E4B derivative) fine-tuned via v6.0 SFT+DPO & quantized to 4-bit MLX.",
                local_snapshot_path=aegis_e4b_snap,
                license_id="Gemma-Terms / Apache-2.0",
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
            ),
            ModelSpec(
                model_id="aegis-gemma-3-12b-mlx-4bit",
                hf_repo_id="local/AEGIS-12B-MLX-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX (Cloud SFT+DPO Fine-Tuned)",
                estimated_weights_gb=6.3,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(
                    _resolve_local_dist_model("aegis-gemma-3-12b-mlx-4bit", "aegis-12b-mlx-4bit"), default=False
                ),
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
                supports_vision=_checkpoint_has_vision_tower(
                    _resolve_local_dist_model("aegis-gemma-4-e4b-mlx-4bit", "aegis-e4b-mlx-4bit"), default=False
                ),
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
                supports_vision=_checkpoint_has_vision_tower(gemma4_ud_snap, default=True),
                notes="Official Gemma 4 E4B (multimodal) 4-bit MLX checkpoint when provisioned onto offline SSD.",
                local_snapshot_path=gemma4_ud_snap,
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
            ),
            ModelSpec(
                model_id="qwen3.5-4b-mlx-4bit",
                hf_repo_id="mlx-community/Qwen3.5-4B-4bit",
                profile=OperatingProfile.FULL,
                quantization="4-bit MLX",
                estimated_weights_gb=2.6,
                max_context_tokens=24576,
                supports_vision=_checkpoint_has_vision_tower(qwen4b_snap, default=True),
                notes="Verified locally cached multimodal MLX 4-bit checkpoint for 16 GB Apple Silicon.",
                local_snapshot_path=qwen4b_snap,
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
        """Select the best locally cached general model for the given operating profile (never downloads)."""
        if profile in (OperatingProfile.REFERENCE, OperatingProfile.EMERGENCY):
            return None
        preferred_general = [
            s for s in self._specs if s.profile == profile and s.is_locally_cached and not s.specialist_domains
        ]
        if preferred_general:
            return preferred_general[0]
        # Fallback to any cached general MLX model before specialist checkpoints
        any_general = sorted(
            (s for s in self._specs if s.is_locally_cached and not s.specialist_domains),
            key=lambda x: x.estimated_weights_gb if profile == OperatingProfile.ECONOMY else -x.estimated_weights_gb,
        )
        if any_general:
            return any_general[0]
        any_cached = sorted(
            (s for s in self._specs if s.is_locally_cached),
            key=lambda x: x.estimated_weights_gb if profile == OperatingProfile.ECONOMY else -x.estimated_weights_gb,
        )
        return any_cached[0] if any_cached else None

    def select_clinical_specialist(self) -> ModelSpec | None:
        """Return the locally cached clinical specialist checkpoint (e.g. MedGemma 2 E4B) if provisioned."""
        for s in self._specs:
            if ("D07" in s.specialist_domains or "D08" in s.specialist_domains) and s.is_locally_cached:
                return s
        return None

    def select_vision_model(self, *, prefer_clinical: bool = True) -> ModelSpec | None:
        """Return the best locally cached checkpoint with intact multimodal vision_tower weights."""
        vision_ready = [s for s in self._specs if s.is_locally_cached and s.supports_vision]
        if not vision_ready:
            return None
        if prefer_clinical:
            for s in vision_ready:
                if "D07" in s.specialist_domains or "D08" in s.specialist_domains:
                    return s
        return vision_ready[0]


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
