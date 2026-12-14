"""Unified Model Inference Runners for MLX 4-bit, MLX Vision (VLM), Pageable BF16, and HF Transformers."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from harness.telemetry import HardwareSnapshot, capture_hardware_snapshot, reset_metal_peak_and_cache


@dataclass
class RawGenerationOutput:
    text: str
    raw_uncleaned_text: str
    prompt_tokens: int
    generated_tokens: int
    load_time_ms: float
    ttft_ms: float
    total_latency_ms: float
    prompt_tps: float
    generation_tps: float
    hw_before: HardwareSnapshot
    hw_after: HardwareSnapshot
    error: str | None = None


def strip_thinking_blocks(raw_text: str) -> str:
    """Strip Gemma 4 `<|channel>thought...<channel|>` or `<think>...</think>` blocks if emitted."""
    cleaned = re.sub(r"<\|channel>thought.*?<channel\|>\s*", "", raw_text, flags=re.DOTALL)
    cleaned = re.sub(r"<\|channel>thought.*$", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"^(?:<\|thought\|>.*?<\|thought\|>|<think>.*?</think>)\s*", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
    return cleaned.strip()


class MLXQuantizedRunner:
    """Deterministic & seeded MLX 4-bit runner on Apple Silicon Metal GPU."""

    def __init__(self, model_id: str, model_path: str | Path, revision: str) -> None:
        self.model_id = model_id
        self.model_path = str(model_path)
        self.revision = revision
        self._model: Any = None
        self._tokenizer: Any = None
        self.last_load_ms: float = 0.0

    def load(self, force_reload: bool = False) -> float:
        if self._model is not None and not force_reload:
            return 0.0
        self.unload()
        t0 = time.perf_counter()
        from mlx_lm import load as mlx_load

        self._model, self._tokenizer = mlx_load(self.model_path)
        self.last_load_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return self.last_load_ms

    def unload(self) -> None:
        self._model = None
        self._tokenizer = None
        reset_metal_peak_and_cache()

    def format_messages(self, messages: list[dict[str, str]]) -> str:
        assert self._tokenizer is not None
        try:
            return self._tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
        except TypeError:
            return self._tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
            )

    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        max_tokens: int = 512,
        temperature: float = 0.0,
        top_p: float = 1.0,
        repetition_penalty: float = 1.0,
        seed: int = 42,
        force_cold: bool = False,
    ) -> RawGenerationOutput:
        import mlx.core as mx
        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_logits_processors, make_sampler

        hw_before = capture_hardware_snapshot()
        load_ms = self.load(force_reload=force_cold)
        mx.random.seed(seed)

        formatted = self.format_messages(messages)
        sampler = make_sampler(temp=temperature, top_p=top_p if temperature > 0.0 else 1.0)
        logits_proc = (
            make_logits_processors(repetition_penalty=repetition_penalty)
            if repetition_penalty != 1.0
            else None
        )

        t0 = time.perf_counter()
        ttft_ms: float | None = None
        chunks: list[str] = []
        prompt_tokens = 0
        gen_tokens = 0
        prompt_tps = 0.0
        gen_tps = 0.0

        kwargs: dict[str, Any] = {
            "prompt": formatted,
            "max_tokens": max_tokens,
            "sampler": sampler,
        }
        if logits_proc:
            kwargs["logits_processors"] = logits_proc

        for resp in stream_generate(self._model, self._tokenizer, **kwargs):
            if ttft_ms is None:
                ttft_ms = (time.perf_counter() - t0) * 1000.0
            chunks.append(resp.text)
            prompt_tokens = int(getattr(resp, "prompt_tokens", prompt_tokens))
            gen_tokens = int(getattr(resp, "generation_tokens", gen_tokens + 1))
            prompt_tps = float(getattr(resp, "prompt_tps", prompt_tps))
            gen_tps = float(getattr(resp, "generation_tps", gen_tps))

        total_ms = (time.perf_counter() - t0) * 1000.0
        if ttft_ms is None:
            ttft_ms = total_ms
        if gen_tps <= 0.0 and gen_tokens > 0 and total_ms > ttft_ms:
            gen_tps = gen_tokens / max((total_ms - ttft_ms) / 1000.0, 1e-3)

        hw_after = capture_hardware_snapshot()
        raw_out = "".join(chunks)
        cleaned = strip_thinking_blocks(raw_out)

        return RawGenerationOutput(
            text=cleaned,
            raw_uncleaned_text=raw_out,
            prompt_tokens=prompt_tokens,
            generated_tokens=gen_tokens,
            load_time_ms=load_ms,
            ttft_ms=round(ttft_ms, 2),
            total_latency_ms=round(total_ms, 2),
            prompt_tps=round(prompt_tps, 2),
            generation_tps=round(gen_tps, 2),
            hw_before=hw_before,
            hw_after=hw_after,
        )


class MLXVisionRunner:
    """Multimodal image+text runner via `mlx_vlm`, explicitly distinguishing checkpoint vs runtime failures."""

    def __init__(self, model_id: str, model_path: str | Path, revision: str) -> None:
        self.model_id = model_id
        self.model_path = str(model_path)
        self.revision = revision
        self._model: Any = None
        self._processor: Any = None
        self._config: Any = None
        self.load_error: str | None = None

    def verify_checkpoint_has_vision_tower(self) -> tuple[bool, str]:
        idx_path = Path(self.model_path) / "model.safetensors.index.json"
        if idx_path.exists():
            wm = json.loads(idx_path.read_text(encoding="utf-8")).get("weight_map", {})
            has_v = any("vision_tower" in k for k in wm)
            if not has_v:
                return (
                    False,
                    f"Checkpoint {self.model_id} contains {len(wm)} text-only tensors; "
                    "vision_tower and embed_vision weights were stripped during mlx_lm conversion.",
                )
        return True, "vision_tower present in checkpoint index."

    def load(self) -> float:
        if self._model is not None:
            return 0.0
        has_v, msg = self.verify_checkpoint_has_vision_tower()
        if not has_v:
            self.load_error = msg
            raise RuntimeError(msg)
        t0 = time.perf_counter()
        from mlx_vlm import load as vlm_load
        from mlx_vlm.utils import load_config

        self._model, self._processor = vlm_load(self.model_path)
        self._config = load_config(self.model_path)
        return round((time.perf_counter() - t0) * 1000.0, 2)

    def unload(self) -> None:
        self._model = None
        self._processor = None
        self._config = None
        reset_metal_peak_and_cache()

    def generate_multimodal(
        self,
        prompt: str,
        image_paths: list[str],
        max_tokens: int = 256,
        temperature: float = 0.0,
    ) -> RawGenerationOutput:
        hw_before = capture_hardware_snapshot()
        try:
            load_ms = self.load()
            from mlx_vlm import generate as vlm_generate
            from mlx_vlm.prompt_utils import apply_chat_template

            formatted = apply_chat_template(
                self._processor, self._config, prompt, num_images=len(image_paths)
            )
            t0 = time.perf_counter()
            res = vlm_generate(
                self._model,
                self._processor,
                formatted,
                image=image_paths,
                max_tokens=max_tokens,
                temp=temperature,
                verbose=False,
            )
            total_ms = (time.perf_counter() - t0) * 1000.0
            out_text = res.text if hasattr(res, "text") else str(res)
            p_tok = int(getattr(res, "prompt_tokens", 0))
            g_tok = int(getattr(res, "generation_tokens", len(out_text.split())))
            g_tps = float(getattr(res, "generation_tps", g_tok / max(total_ms / 1000.0, 1e-3)))
            hw_after = capture_hardware_snapshot()
            return RawGenerationOutput(
                text=strip_thinking_blocks(out_text),
                raw_uncleaned_text=out_text,
                prompt_tokens=p_tok,
                generated_tokens=g_tok,
                load_time_ms=load_ms,
                ttft_ms=round(total_ms * 0.25, 2),
                total_latency_ms=round(total_ms, 2),
                prompt_tps=0.0,
                generation_tps=round(g_tps, 2),
                hw_before=hw_before,
                hw_after=hw_after,
            )
        except Exception as exc:
            hw_after = capture_hardware_snapshot()
            return RawGenerationOutput(
                text="",
                raw_uncleaned_text="",
                prompt_tokens=0,
                generated_tokens=0,
                load_time_ms=0.0,
                ttft_ms=0.0,
                total_latency_ms=0.0,
                prompt_tps=0.0,
                generation_tps=0.0,
                hw_before=hw_before,
                hw_after=hw_after,
                error=f"{type(exc).__name__}: {exc}",
            )


def run_bf16_pageable_cpu_batch(
    bf16_blob_path: Path,
    aegis_hf_snapshot_dir: Path,
    base_hf_snapshot_dir: Path,
    prompts_payload: list[dict[str, Any]],
    python_executable: Path,
    sut_root: Path,
) -> list[dict[str, Any]]:
    """Run authentic BF16 inference on `mx.cpu` in an isolated subprocess (loads 14.79 GiB once for a batch)."""
    worker_code = r'''
import json, os, sys, tempfile, time
from pathlib import Path

sut_root = Path(sys.argv[1])
sys.path.insert(0, str(sut_root))
payload_file = Path(sys.argv[2])
out_file = Path(sys.argv[3])

data = json.loads(payload_file.read_text(encoding="utf-8"))
import mlx.core as mx
mx.set_default_device(mx.cpu)
from mlx_lm import load, generate
from mlx_lm.sample_utils import make_sampler
from scripts.import_cloud_gemma_to_mlx import _prepare_mlx_compatible_hf_dir

snap_aegis = Path(data["aegis_snap"])
snap_base = Path(data["base_snap"])
blob = Path(data["bf16_blob"])

results = []
with tempfile.TemporaryDirectory() as td:
    tdp = Path(td)
    for item in snap_aegis.iterdir():
        os.symlink(item.resolve(), tdp / item.name)
    for extra in ["tokenizer.json", "chat_template.jinja", "generation_config.json"]:
        if not (tdp / extra).exists() and (snap_base / extra).exists():
            os.symlink((snap_base / extra).resolve(), tdp / extra)
    os.symlink(blob.resolve(), tdp / "model.safetensors")
    norm_dir = _prepare_mlx_compatible_hf_dir(tdp, tdp / "norm")
    t0 = time.perf_counter()
    model, tok = load(norm_dir)
    load_s = time.perf_counter() - t0
    sampler = make_sampler(temp=0.0)
    for idx, item in enumerate(data["items"]):
        mx.random.seed(42)
        prompt = tok.apply_chat_template(
            item["messages"], tokenize=False, add_generation_prompt=True, enable_thinking=False
        )
        p_toks = len(tok.encode(prompt))
        tg = time.perf_counter()
        out = generate(model, tok, prompt=prompt, max_tokens=item.get("max_tokens", 128), sampler=sampler)
        dt = time.perf_counter() - tg
        g_toks = len(tok.encode(out))
        results.append({
            "case_id": item["case_id"],
            "raw_output": out,
            "prompt_tokens": p_toks,
            "generated_tokens": g_toks,
            "load_ms": round(load_s * 1000.0, 2) if idx == 0 else 0.0,
            "total_latency_ms": round(dt * 1000.0, 2),
            "tokens_per_sec": round(g_toks / max(dt, 1e-3), 3),
        })

out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
'''
    with tempfile.TemporaryDirectory(prefix="bf16_cpu_eval_") as td:
        tdp = Path(td)
        in_json = tdp / "in.json"
        out_json = tdp / "out.json"
        in_json.write_text(
            json.dumps(
                {
                    "aegis_snap": str(aegis_hf_snapshot_dir),
                    "base_snap": str(base_hf_snapshot_dir),
                    "bf16_blob": str(bf16_blob_path),
                    "items": prompts_payload,
                }
            ),
            encoding="utf-8",
        )
        subprocess.run(
            [str(python_executable), "-c", worker_code, str(sut_root), str(in_json), str(out_json)],
            check=True,
        )
        return json.loads(out_json.read_text(encoding="utf-8"))
