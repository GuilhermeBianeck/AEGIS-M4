"""Section 6.2 & 6.5 — Air-Gapped Apple Silicon MLX Local Inference Engine."""

from __future__ import annotations

import os
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from edge_runtime.inference.memory_profiler import MemorySnapshot, capture_memory_snapshot, release_mlx_memory
from edge_runtime.inference.model_registry import MLXModelRegistry, ModelSpec, OperatingProfile

# Enforce strict offline HuggingFace behavior inside runtime process
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"


@dataclass(frozen=True)
class GenerationMetrics:
    model_id: str
    text: str
    prompt_tokens: int
    generated_tokens: int
    load_time_ms: float
    ttft_ms: float
    total_time_ms: float
    tokens_per_sec: float
    cold_start: bool
    memory_before: MemorySnapshot
    memory_after: MemorySnapshot
    swap_delta_mb: float
    adapter_used: str | None = None


class MLXLocalEngine:
    """Manages local MLX 4-bit model lifecycle, optional QLoRA adapters, dynamic unloading & air-gapped generation."""

    def __init__(self, registry: MLXModelRegistry | None = None, adapters_root: Path | None = None) -> None:
        self.registry = registry or MLXModelRegistry()
        self.adapters_root = adapters_root or (Path(__file__).resolve().parent.parent.parent / "dist" / "lora_adapters")
        self._loaded_spec: ModelSpec | None = None
        self._loaded_adapter: str | None = None
        self._model: Any = None
        self._tokenizer: Any = None

    @property
    def loaded_model_id(self) -> str | None:
        return self._loaded_spec.model_id if self._loaded_spec else None

    def resolve_adapter_path(self, model_id: str) -> Path | None:
        """Auto-discover a locally trained MLX QLoRA adapter for model_id (zero network)."""
        cand = self.adapters_root / model_id
        if cand.is_dir() and (cand / "adapters.safetensors").exists() and (cand / "adapter_config.json").exists():
            return cand
        return None

    def unload(self) -> None:
        self._model = None
        self._tokenizer = None
        self._loaded_spec = None
        self._loaded_adapter = None
        release_mlx_memory()

    def load_model(self, spec: ModelSpec, adapter_path: Path | None = None, use_default_adapter: bool = True) -> float:
        """Load a locally cached MLX snapshot directory (+ optional local QLoRA adapter) from SSD."""
        resolved_adapter = adapter_path if adapter_path is not None else (
            self.resolve_adapter_path(spec.model_id) if use_default_adapter else None
        )
        adapter_str = str(resolved_adapter) if resolved_adapter else None

        if (
            self._loaded_spec is not None
            and self._loaded_spec.model_id == spec.model_id
            and self._loaded_adapter == adapter_str
            and self._model is not None
        ):
            return 0.0
        if not spec.is_locally_cached or spec.local_snapshot_path is None:
            raise FileNotFoundError(
                f"Model '{spec.model_id}' ({spec.hf_repo_id}) is not cached locally on disk; "
                "air-gapped runtime refuses network download (Law 7)."
            )
        self.unload()
        t0 = time.perf_counter()
        from mlx_lm import load as mlx_load

        if adapter_str:
            model, tokenizer = mlx_load(str(spec.local_snapshot_path), adapter_path=adapter_str)
        else:
            model, tokenizer = mlx_load(str(spec.local_snapshot_path))
        self._model = model
        self._tokenizer = tokenizer
        self._loaded_spec = spec
        self._loaded_adapter = adapter_str
        return round((time.perf_counter() - t0) * 1000.0, 2)

    def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        profile: OperatingProfile = OperatingProfile.ECONOMY,
        model_id: str | None = None,
        max_tokens: int = 256,
        temperature: float = 0.0,
        adapter_path: Path | None = None,
        use_default_adapter: bool = True,
    ) -> GenerationMetrics:
        """Run deterministic/low-temp grounded generation with real TTFT, tok/s & memory telemetry."""
        spec = self.registry.get_by_id(model_id) if model_id else self.registry.select_for_profile(profile)
        if spec is None or not spec.is_locally_cached:
            raise RuntimeError(f"No locally cached MLX model available for profile {profile.value}.")

        cold = self._loaded_spec is None or self._loaded_spec.model_id != spec.model_id
        mem_before = capture_memory_snapshot()
        load_ms = self.load_model(spec, adapter_path=adapter_path, use_default_adapter=use_default_adapter)

        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_sampler

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        if hasattr(self._tokenizer, "apply_chat_template") and self._tokenizer.chat_template:
            try:
                formatted_prompt = self._tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=True,
                    enable_thinking=False,
                )
            except TypeError:
                formatted_prompt = self._tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=True,
                )
        else:
            formatted_prompt = f"System: {system_prompt}\n\nUser: {user_prompt}\n\nAssistant:"

        sampler = make_sampler(temp=temperature)
        t_start = time.perf_counter()
        ttft_ms: float | None = None
        chunks: list[str] = []
        prompt_tokens = 0
        gen_tokens = 0
        gen_tps = 0.0

        for resp in stream_generate(
            self._model,
            self._tokenizer,
            prompt=formatted_prompt,
            max_tokens=max_tokens,
            sampler=sampler,
        ):
            if ttft_ms is None:
                ttft_ms = (time.perf_counter() - t_start) * 1000.0
            chunks.append(resp.text)
            prompt_tokens = getattr(resp, "prompt_tokens", prompt_tokens)
            gen_tokens = getattr(resp, "generation_tokens", gen_tokens + 1)
            gen_tps = getattr(resp, "generation_tps", gen_tps)

        total_ms = (time.perf_counter() - t_start) * 1000.0
        if ttft_ms is None:
            ttft_ms = total_ms
        if gen_tps <= 0.0 and gen_tokens > 0 and total_ms > 0:
            gen_tps = gen_tokens / (total_ms / 1000.0)

        mem_after = capture_memory_snapshot()
        swap_delta = round(mem_after.swap_used_mb - mem_before.swap_used_mb, 2)

        raw_out = "".join(chunks).strip()
        cleaned_out = re.sub(r"^(?:<\|thought\|>.*?<\|thought\|>|<think>.*?</think>)\s*", "", raw_out, flags=re.DOTALL | re.IGNORECASE).strip()

        return GenerationMetrics(
            model_id=spec.model_id,
            text=cleaned_out,
            prompt_tokens=int(prompt_tokens),
            generated_tokens=int(gen_tokens),
            load_time_ms=load_ms,
            ttft_ms=round(ttft_ms, 2),
            total_time_ms=round(total_ms, 2),
            tokens_per_sec=round(float(gen_tps), 2),
            cold_start=cold,
            memory_before=mem_before,
            memory_after=mem_after,
            swap_delta_mb=swap_delta,
            adapter_used=self._loaded_adapter,
        )
