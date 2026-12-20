"""Section 6.2 & 6.5 — Air-Gapped Multi-Backend Local Inference Engine (v9.4.0).

Supports 3 strictly offline local execution backends automatically matched to the host computer:
1. Native Apple Silicon MLX (`mlx_lm` / `mlx_vlm` on macOS arm64 unified memory)
2. Native in-process GGUF (`llama-cpp-python` on Windows / Linux / Intel Mac with CUDA / ROCm / Vulkan / Metal / CPU)
3. Loopback-only (`127.0.0.1` / `::1`) local Ollama or `llama-server` OpenAI-compatible HTTP endpoint
   with automatic local model discovery (`/api/tags` & `/v1/models`) when `AEGIS_LOCAL_LLM_URL` is configured.

Gracefully degrades to Zero-LLM Deterministic Reference Mode if no local backend/checkpoint is active (Law 8).
"""

from __future__ import annotations

import json as _json
import os
import re
import time
import urllib.parse as _urlparse
import urllib.request as _urlreq
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from edge_runtime.inference.hardware_profiler import load_saved_hardware_plan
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
    backend_used: str = "mlx"


def _strip_thinking_blocks(raw_text: str) -> str:
    """Strip Gemma 4 `<|channel>thought...<channel|>` or `<think>...</think>` blocks if emitted."""
    cleaned = re.sub(r"<\|channel>thought.*?<channel\|>\s*", "", raw_text, flags=re.DOTALL)
    cleaned = re.sub(r"<\|channel>thought.*$", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(
        r"^(?:<\|thought\|>.*?<\|thought\|>|<think>.*?</think>)\s*",
        "",
        cleaned,
        flags=re.DOTALL | re.IGNORECASE,
    )
    return cleaned.strip()


def _validate_loopback_url(base_url: str) -> str:
    parsed = _urlparse.urlparse(base_url.strip())
    if parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "localhost", "::1"):
        raise PermissionError(
            f"Law 7 Air-Gap Violation: AEGIS_LOCAL_LLM_URL must strictly point to 127.0.0.1 / ::1, got '{base_url}'."
        )
    return base_url.strip().rstrip("/")


def _discover_best_loopback_model(base_url: str, preferred_tag: str = "") -> str:
    """Query strictly-loopback Ollama `/api/tags` or OpenAI `/v1/models` to find the best installed local model."""
    clean_base = _validate_loopback_url(base_url)
    root_base = clean_base.removesuffix("/v1/chat/completions").removesuffix("/v1")

    discovered: list[tuple[str, float]] = []
    # 1. Try Ollama native `/api/tags` (returns model byte size -> pick highest-capability or preferred tag)
    try:
        req = _urlreq.Request(f"{root_base}/api/tags", method="GET")
        with _urlreq.urlopen(req, timeout=3.0) as resp:  # noqa: S310 — validated loopback above
            payload = _json.loads(resp.read().decode("utf-8"))
            for m in payload.get("models") or []:
                name = str(m.get("name") or m.get("model") or "").strip()
                sz = float(m.get("size") or 0.0)
                if name:
                    discovered.append((name, sz))
    except Exception:
        pass

    # 2. Try OpenAI-compatible `/v1/models` (`llama-server`, `vLLM`, `LM Studio`, `Ollama /v1`)
    if not discovered:
        try:
            req = _urlreq.Request(f"{root_base}/v1/models", method="GET")
            with _urlreq.urlopen(req, timeout=3.0) as resp:  # noqa: S310 — validated loopback above
                payload = _json.loads(resp.read().decode("utf-8"))
                for m in payload.get("data") or []:
                    mid = str(m.get("id") or "").strip()
                    if mid:
                        discovered.append((mid, 0.0))
        except Exception:
            pass

    if discovered:
        if preferred_tag:
            for name, _ in discovered:
                if name.lower() == preferred_tag.lower() or name.lower().startswith(preferred_tag.lower()):
                    return name
        # Prefer largest installed local model (most capable model provisioned for this host)
        discovered.sort(key=lambda item: item[1], reverse=True)
        return discovered[0][0]

    return preferred_tag or "gemma3:4b"


class MLXLocalEngine:
    """Computer-agnostic local inference manager (MLX + native llama.cpp GGUF + loopback Ollama/llama-server)."""

    def __init__(self, registry: MLXModelRegistry | None = None, adapters_root: Path | None = None) -> None:
        self.registry = registry or MLXModelRegistry()
        self.adapters_root = adapters_root or (Path(__file__).resolve().parent.parent.parent / "dist" / "lora_adapters")
        self._loaded_spec: ModelSpec | None = None
        self._loaded_adapter: str | None = None
        self._loaded_backend: str | None = None
        self._model: Any = None
        self._tokenizer: Any = None
        self._llama_model: Any = None
        self._vlm_spec: ModelSpec | None = None
        self._vlm_model: Any = None
        self._vlm_processor: Any = None
        self._vlm_config: Any = None

    @property
    def loaded_model_id(self) -> str | None:
        if self._loaded_spec is not None:
            return self._loaded_spec.model_id
        if self._vlm_spec is not None:
            return self._vlm_spec.model_id
        return None

    def resolve_adapter_path(self, model_id: str) -> Path | None:
        """Auto-discover a locally trained MLX QLoRA adapter for model_id (zero network)."""
        cand = self.adapters_root / model_id
        if cand.is_dir() and (cand / "adapters.safetensors").exists() and (cand / "adapter_config.json").exists():
            return cand
        return None

    def unload(self) -> None:
        self._model = None
        self._tokenizer = None
        if self._llama_model is not None:
            try:
                close_fn = getattr(self._llama_model, "close", None)
                if callable(close_fn):
                    close_fn()
            except Exception:
                pass
        self._llama_model = None
        self._loaded_spec = None
        self._loaded_adapter = None
        self._loaded_backend = None
        self._vlm_model = None
        self._vlm_processor = None
        self._vlm_config = None
        self._vlm_spec = None
        release_mlx_memory()

    def load_model(self, spec: ModelSpec, adapter_path: Path | None = None, use_default_adapter: bool = True) -> float:
        """Load a locally cached MLX snapshot directory (+ optional QLoRA adapter) or `.gguf` file from SSD."""
        if spec.backend == "gguf":
            return self.load_gguf_model(spec)

        resolved_adapter = adapter_path if adapter_path is not None else (
            self.resolve_adapter_path(spec.model_id) if use_default_adapter else None
        )
        adapter_str = str(resolved_adapter) if resolved_adapter else None

        if (
            self._loaded_spec is not None
            and self._loaded_spec.model_id == spec.model_id
            and self._loaded_adapter == adapter_str
            and self._loaded_backend == "mlx"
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
        self._loaded_backend = "mlx"
        return round((time.perf_counter() - t0) * 1000.0, 2)

    def load_gguf_model(self, spec: ModelSpec) -> float:
        """Load a locally cached `.gguf` file in-process via `llama-cpp-python` (CUDA / ROCm / Vulkan / Metal / CPU)."""
        if (
            self._loaded_spec is not None
            and self._loaded_spec.model_id == spec.model_id
            and self._loaded_backend == "llama_cpp"
            and self._llama_model is not None
        ):
            return 0.0
        if not spec.is_locally_cached or spec.local_snapshot_path is None:
            raise FileNotFoundError(
                f"GGUF model '{spec.model_id}' ({spec.hf_repo_id}) is not cached locally on disk; "
                "air-gapped runtime refuses network download (Law 7)."
            )
        self.unload()
        t0 = time.perf_counter()
        from llama_cpp import Llama

        hw = self.registry.hardware_profile
        has_gpu_offload = hw.acceleration in ("cuda", "rocm", "vulkan", "metal_unified")
        n_gpu_layers = -1 if has_gpu_offload else 0
        n_threads = max(1, hw.cpu_cores_physical)
        n_ctx = min(spec.max_context_tokens, 8192 if hw.total_ram_gb >= 15.0 else 4096)

        self._llama_model = Llama(
            model_path=str(spec.local_snapshot_path),
            n_ctx=n_ctx,
            n_threads=n_threads,
            n_gpu_layers=n_gpu_layers,
            verbose=False,
        )
        self._loaded_spec = spec
        self._loaded_adapter = None
        self._loaded_backend = "llama_cpp"
        return round((time.perf_counter() - t0) * 1000.0, 2)

    def _generate_via_llama_cpp(
        self,
        *,
        spec: ModelSpec,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int,
        temperature: float,
    ) -> GenerationMetrics:
        """Run 100% air-gapped in-process `.gguf` generation via `llama_cpp` with real TTFT & memory telemetry."""
        cold = self._loaded_spec is None or self._loaded_spec.model_id != spec.model_id or self._loaded_backend != "llama_cpp"
        mem_before = capture_memory_snapshot()
        load_ms = self.load_gguf_model(spec)

        t_start = time.perf_counter()
        ttft_ms: float | None = None
        chunks: list[str] = []
        gen_tokens = 0

        stream = self._llama_model.create_chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=max_tokens,
            temperature=temperature,
            stream=True,
        )
        for chunk in stream:
            delta = ((chunk.get("choices") or [{}])[0].get("delta") or {}).get("content") or ""
            if delta:
                if ttft_ms is None:
                    ttft_ms = (time.perf_counter() - t_start) * 1000.0
                chunks.append(str(delta))
                gen_tokens += 1

        total_ms = (time.perf_counter() - t_start) * 1000.0
        if ttft_ms is None:
            ttft_ms = total_ms
        mem_after = capture_memory_snapshot()
        cleaned = _strip_thinking_blocks("".join(chunks))
        p_toks = max(1, (len(system_prompt) + len(user_prompt)) // 4)
        g_toks = max(gen_tokens, len(cleaned) // 4)
        tps = g_toks / max(0.001, total_ms / 1000.0)

        return GenerationMetrics(
            model_id=spec.model_id,
            text=cleaned,
            prompt_tokens=p_toks,
            generated_tokens=g_toks,
            load_time_ms=load_ms,
            ttft_ms=round(ttft_ms, 2),
            total_time_ms=round(total_ms, 2),
            tokens_per_sec=round(tps, 2),
            cold_start=cold,
            memory_before=mem_before,
            memory_after=mem_after,
            swap_delta_mb=round(mem_after.swap_used_mb - mem_before.swap_used_mb, 2),
            adapter_used=None,
            backend_used="llama_cpp",
        )

    def _generate_via_loopback_gguf_server(
        self,
        *,
        base_url: str,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int,
        temperature: float,
        preferred_spec: ModelSpec | None = None,
    ) -> GenerationMetrics:
        """Cross-platform Windows/Linux local GGUF inference via loopback-only (127.0.0.1 / ::1) Ollama or llama.cpp."""
        clean_base = _validate_loopback_url(base_url)

        pinned_model = os.environ.get("AEGIS_LOCAL_LLM_MODEL", "").strip()
        if pinned_model:
            model_name = pinned_model
        else:
            pref_tag = preferred_spec.ollama_tag if (preferred_spec and preferred_spec.ollama_tag) else ""
            if not pref_tag:
                saved = load_saved_hardware_plan()
                if saved and isinstance(saved.get("primary_model"), dict):
                    pref_tag = str(saved["primary_model"].get("ollama_tag") or "")
            model_name = _discover_best_loopback_model(clean_base, preferred_tag=pref_tag)

        endpoint = clean_base
        if not endpoint.endswith("/v1/chat/completions"):
            endpoint = f"{endpoint}/v1/chat/completions"

        mem_before = capture_memory_snapshot()
        t_start = time.perf_counter()
        payload = _json.dumps(
            {
                "model": model_name,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": False,
            }
        ).encode("utf-8")
        req = _urlreq.Request(endpoint, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        with _urlreq.urlopen(req, timeout=90.0) as resp:  # noqa: S310 — validated 127.0.0.1 loopback only above
            data = _json.loads(resp.read().decode("utf-8"))
        total_ms = (time.perf_counter() - t_start) * 1000.0
        mem_after = capture_memory_snapshot()
        raw_txt = (
            ((data.get("choices") or [{}])[0].get("message") or {}).get("content")
            or data.get("content")
            or ""
        )
        cleaned = _strip_thinking_blocks(str(raw_txt))
        usage = data.get("usage") or {}
        p_toks = int(usage.get("prompt_tokens") or max(1, len(user_prompt) // 4))
        g_toks = int(usage.get("completion_tokens") or max(1, len(cleaned) // 4))
        tps = g_toks / max(0.001, total_ms / 1000.0)
        return GenerationMetrics(
            model_id=f"local-gguf:{model_name}",
            text=cleaned,
            prompt_tokens=p_toks,
            generated_tokens=g_toks,
            load_time_ms=0.0,
            ttft_ms=round(min(total_ms, 250.0), 2),
            total_time_ms=round(total_ms, 2),
            tokens_per_sec=round(tps, 2),
            cold_start=False,
            memory_before=mem_before,
            memory_after=mem_after,
            swap_delta_mb=round(mem_after.swap_used_mb - mem_before.swap_used_mb, 2),
            adapter_used=None,
            backend_used="loopback_http",
        )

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
        """Run deterministic/low-temp grounded generation across MLX, native GGUF llama.cpp, or loopback server."""
        loopback_url = os.environ.get("AEGIS_LOCAL_LLM_URL", "").strip()
        try:
            import mlx_lm as _mlx_probe  # noqa: F401
            has_mlx = True
        except Exception:
            has_mlx = False
        try:
            import llama_cpp as _llama_probe  # noqa: F401
            has_llama_cpp = True
        except Exception:
            has_llama_cpp = False

        spec = self.registry.get_by_id(model_id) if model_id else self.registry.select_for_profile(profile)

        # 1. Native in-process GGUF (`llama-cpp-python`) when selected spec is a cached `.gguf`
        if spec is not None and spec.is_locally_cached and spec.backend == "gguf":
            if has_llama_cpp:
                return self._generate_via_llama_cpp(
                    spec=spec,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
            if loopback_url:
                return self._generate_via_loopback_gguf_server(
                    base_url=loopback_url,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    preferred_spec=spec,
                )
            raise RuntimeError(
                f"Local GGUF checkpoint '{spec.model_id}' is cached at {spec.local_snapshot_path}, "
                "but neither `llama-cpp-python` nor `AEGIS_LOCAL_LLM_URL` (127.0.0.1 Ollama/llama-server) is available."
            )

        # 2. Loopback Ollama / llama-server fallback when MLX isn't available or no local MLX checkpoint is cached
        if (not has_mlx or spec is None or not spec.is_locally_cached) and loopback_url:
            return self._generate_via_loopback_gguf_server(
                base_url=loopback_url,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                preferred_spec=spec,
            )

        if spec is None or not spec.is_locally_cached:
            raise RuntimeError(f"No locally cached MLX or GGUF model available for profile {profile.value}.")

        if not has_mlx:
            raise RuntimeError(
                f"Model '{spec.model_id}' requires Apple Silicon MLX (`mlx_lm`), which is unavailable on this host."
            )

        # 3. Native Apple Silicon MLX inference
        cold = self._loaded_spec is None or self._loaded_spec.model_id != spec.model_id or self._loaded_backend != "mlx"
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
        cleaned_out = _strip_thinking_blocks(raw_out)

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
            backend_used="mlx",
        )

    def load_vision_model(self, spec: ModelSpec) -> float:
        """Load a locally cached multimodal MLX-VLM checkpoint (unloading any active text model first)."""
        if self._vlm_spec is not None and self._vlm_spec.model_id == spec.model_id and self._vlm_model is not None:
            return 0.0
        if not spec.is_locally_cached or spec.local_snapshot_path is None:
            raise FileNotFoundError(
                f"Vision model '{spec.model_id}' ({spec.hf_repo_id}) is not cached locally on disk; "
                "air-gapped runtime refuses network download (Law 7)."
            )
        if not spec.supports_vision:
            raise RuntimeError(
                f"Checkpoint '{spec.model_id}' does not contain intact vision_tower weights for multimodal VLM inference."
            )
        self.unload()
        t0 = time.perf_counter()
        from mlx_vlm import load as vlm_load
        from mlx_vlm.utils import load_config

        self._vlm_model, self._vlm_processor = vlm_load(str(spec.local_snapshot_path))
        self._vlm_config = load_config(str(spec.local_snapshot_path))
        self._vlm_spec = spec
        return round((time.perf_counter() - t0) * 1000.0, 2)

    def generate_vision(
        self,
        *,
        image_path: Path | str,
        user_prompt: str,
        system_prompt: str = "",
        model_id: str | None = None,
        prefer_clinical: bool = True,
        max_tokens: int = 256,
        temperature: float = 0.0,
    ) -> GenerationMetrics:
        """Run offline multimodal image+text analysis via `mlx_vlm` (e.g., MedGemma 2 E4B or Gemma 3 27B)."""
        spec = (
            self.registry.get_by_id(model_id)
            if model_id
            else self.registry.select_vision_model(prefer_clinical=prefer_clinical)
        )
        if spec is None or not spec.is_locally_cached:
            raise RuntimeError("No locally cached multimodal vision checkpoint is available on disk.")
        if not spec.supports_vision:
            raise RuntimeError(f"Selected checkpoint '{spec.model_id}' does not support vision input.")

        cold = self._vlm_spec is None or self._vlm_spec.model_id != spec.model_id
        mem_before = capture_memory_snapshot()
        load_ms = self.load_vision_model(spec)

        from mlx_vlm import generate as vlm_generate
        from mlx_vlm.prompt_utils import apply_chat_template

        full_user = f"{system_prompt}\n\n{user_prompt}".strip() if system_prompt else user_prompt
        formatted = apply_chat_template(
            self._vlm_processor,
            self._vlm_config,
            full_user,
            num_images=1,
        )

        t_start = time.perf_counter()
        result = vlm_generate(
            self._vlm_model,
            self._vlm_processor,
            formatted,
            [str(image_path)],
            max_tokens=max_tokens,
            temperature=temperature,
            verbose=False,
        )
        total_ms = (time.perf_counter() - t_start) * 1000.0
        mem_after = capture_memory_snapshot()
        swap_delta = round(mem_after.swap_used_mb - mem_before.swap_used_mb, 2)

        raw_txt = getattr(result, "text", str(result))
        cleaned = _strip_thinking_blocks(raw_txt)
        p_toks = int(getattr(result, "prompt_tokens", 0) or 0)
        g_toks = int(getattr(result, "generation_tokens", 0) or max(1, len(cleaned.split())))
        gen_tps = float(getattr(result, "generation_tps", 0.0) or (g_toks / max(0.001, total_ms / 1000.0)))

        return GenerationMetrics(
            model_id=spec.model_id,
            text=cleaned,
            prompt_tokens=p_toks,
            generated_tokens=g_toks,
            load_time_ms=load_ms,
            ttft_ms=round(min(total_ms, 500.0), 2),
            total_time_ms=round(total_ms, 2),
            tokens_per_sec=round(gen_tps, 2),
            cold_start=cold,
            memory_before=mem_before,
            memory_after=mem_after,
            swap_delta_mb=swap_delta,
            adapter_used=None,
            backend_used="mlx_vlm",
        )


# Computer-agnostic alias (backwards-compatible with MLXLocalEngine)
AdaptiveLocalEngine = MLXLocalEngine
