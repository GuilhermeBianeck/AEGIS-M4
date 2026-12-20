#!/usr/bin/env python3
"""AEGIS-M4 v9.4.0 — Computer-Agnostic Hardware Profiler & Adaptive Model Installer.

Inspects the host computer (OS, CPU, unified RAM, NVIDIA/AMD/Apple GPU VRAM, free disk,
installed backends) and automatically selects & installs the highest-capability local AI
model(s) that fit safely without OOM or swap thrashing.

Examples:
  python scripts/auto_provision_models.py --inspect
  python scripts/auto_provision_models.py --dry-run --json
  python scripts/auto_provision_models.py --install --profile full
  python scripts/auto_provision_models.py --install --profile compact --commercial-only
  python scripts/auto_provision_models.py --summary
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from edge_runtime.inference.hardware_profiler import (  # noqa: E402
    AdaptiveModelCandidate,
    HardwareModelPlan,
    InferenceBackend,
    detect_host_hardware,
    recommend_models_for_hardware,
)


def _is_candidate_installed(cand: AdaptiveModelCandidate, models_dir: Path) -> tuple[bool, str]:
    target_dir = models_dir / cand.local_dir_name
    if cand.backend == "mlx":
        if (target_dir / "config.json").exists() and any(target_dir.resolve().glob("*.safetensors")):
            return True, str(target_dir)
        # Check legacy AEGIS directory aliases
        aliases = {
            "aegis-e4b-mlx-4bit": "aegis-gemma-4-e4b-mlx-4bit",
            "aegis-12b-mlx-4bit": "aegis-gemma-3-12b-mlx-4bit",
        }
        alt = aliases.get(cand.local_dir_name)
        if alt:
            alt_dir = models_dir / alt
            if (alt_dir / "config.json").exists() and any(alt_dir.resolve().glob("*.safetensors")):
                return True, str(alt_dir)
        return False, str(target_dir)

    if cand.backend == "gguf":
        if cand.gguf_filename:
            f1 = target_dir / cand.gguf_filename
            if f1.is_file() and f1.stat().st_size > 10_000_000:
                return True, str(f1)
            f2 = models_dir / cand.gguf_filename
            if f2.is_file() and f2.stat().st_size > 10_000_000:
                return True, str(f2)
        if target_dir.is_dir():
            for gf in target_dir.glob("*.gguf"):
                if gf.stat().st_size > 10_000_000:
                    return True, str(gf)
        return False, str(target_dir / (cand.gguf_filename or "model.gguf"))

    return False, ""


def _install_candidate(
    cand: AdaptiveModelCandidate,
    *,
    models_dir: Path,
    selected_backend: str,
) -> dict[str, Any]:
    installed, existing_path = _is_candidate_installed(cand, models_dir)
    if installed:
        print(f"  [SKIP] {cand.display_name} already installed at {existing_path}", flush=True)
        return {"model_id": cand.model_id, "status": "already_installed", "path": existing_path}

    # Explicit online provisioning phase (distinct from air-gapped runtime — Law 7)
    os.environ["HF_HUB_OFFLINE"] = "0"
    os.environ["TRANSFORMERS_OFFLINE"] = "0"

    # Optional native Ollama pull when user/host runs Ollama as backend
    if selected_backend == InferenceBackend.OLLAMA.value and cand.ollama_tag and shutil.which("ollama"):
        print(f"  [OLLAMA] Pulling {cand.ollama_tag} ({cand.weights_gb:.1f} GB) ...", flush=True)
        proc = subprocess.run(["ollama", "pull", cand.ollama_tag], check=False)
        if proc.returncode == 0:
            print(f"  [OK] Ollama model {cand.ollama_tag} ready offline on 127.0.0.1:11434.", flush=True)
            return {"model_id": cand.model_id, "status": "installed_ollama", "ollama_tag": cand.ollama_tag}
        print(
            f"  [WARN] `ollama pull {cand.ollama_tag}` failed (daemon stopped?); falling back to direct GGUF download ...",
            flush=True,
        )

    target_dir = models_dir / cand.local_dir_name
    target_dir.mkdir(parents=True, exist_ok=True)

    if cand.backend == "mlx":
        from huggingface_hub import snapshot_download

        print(f"  [HF MLX] Downloading {cand.hf_repo_id} ({cand.weights_gb:.1f} GB) -> {target_dir} ...", flush=True)
        snapshot_download(repo_id=cand.hf_repo_id, local_dir=str(target_dir))
        print(f"  [OK] {cand.model_id} ready for air-gapped Apple Silicon MLX inference.", flush=True)
        return {"model_id": cand.model_id, "status": "installed_mlx", "path": str(target_dir)}

    if cand.backend == "gguf":
        from huggingface_hub import hf_hub_download

        fname = cand.gguf_filename
        if not fname:
            raise RuntimeError(f"GGUF candidate {cand.model_id} missing gguf_filename.")
        print(
            f"  [HF GGUF] Downloading {cand.hf_repo_id}/{fname} ({cand.weights_gb:.1f} GB) -> {target_dir} ...",
            flush=True,
        )
        out_path = hf_hub_download(
            repo_id=cand.hf_repo_id,
            filename=fname,
            local_dir=str(target_dir),
        )
        print(f"  [OK] {cand.model_id} ready for air-gapped GGUF (llama.cpp / Ollama) inference.", flush=True)
        return {"model_id": cand.model_id, "status": "installed_gguf", "path": str(out_path)}

    return {"model_id": cand.model_id, "status": "skipped", "reason": f"Unsupported backend {cand.backend}"}


def save_hardware_plan(plan: HardwareModelPlan, models_dir: Path, install_results: list[dict[str, Any]] | None = None) -> Path:
    models_dir.mkdir(parents=True, exist_ok=True)
    out_path = models_dir / "hardware_model_plan.json"
    payload = plan.to_dict()
    payload["generated_at"] = datetime.now(timezone.utc).isoformat()
    if install_results is not None:
        payload["install_results"] = install_results
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_path


def print_human_plan(plan: HardwareModelPlan, models_dir: Path) -> None:
    hw = plan.hardware
    print("============================================================================")
    print(" AEGIS-M4 — Computer-Agnostic Hardware Profiler & Adaptive Model Planner")
    print("============================================================================")
    print(f" OS / Arch        : {hw.os_name} ({hw.os_version}) / {hw.arch}")
    print(f" CPU              : {hw.cpu_model} ({hw.cpu_cores_physical}P / {hw.cpu_cores_logical}L cores)")
    print(f" Memory (RAM)     : {hw.total_ram_gb:.1f} GB total ({hw.available_ram_gb:.1f} GB available)")
    if hw.gpus:
        gpu_str = ", ".join(f"{g.name} [{g.vram_gb:.1f} GB {g.acceleration_api.upper()}]" for g in hw.gpus)
    else:
        gpu_str = "None detected (CPU-only execution)"
    print(f" GPU / VRAM       : {gpu_str}")
    print(f" Free Disk Space  : {hw.free_disk_gb:.1f} GB")
    print(f" Hardware Tier    : {plan.tier.value}")
    print(f" Selected Backend : {plan.selected_backend} ({plan.execution_mode})")
    print("----------------------------------------------------------------------------")
    for line in plan.rationale:
        print(f"  * {line}")
    for w in plan.warnings:
        print(f"  [!] {w}")
    if plan.install_queue:
        print("----------------------------------------------------------------------------")
        print(f" Recommended Model Stack (Total ~{plan.total_download_gb:.1f} GB):")
        for idx, m in enumerate(plan.install_queue, start=1):
            inst, loc = _is_candidate_installed(m, models_dir)
            badge = "INSTALLED" if inst else "TO INSTALL"
            print(f"   {idx}. [{badge}] {m.display_name}")
            print(f"      id={m.model_id} | repo={m.hf_repo_id} | weights={m.weights_gb:.1f} GB | role={m.role}")
    else:
        print(" Recommended Mode : Zero-LLM Deterministic Reference Mode (0 GB AI download)")
    print("============================================================================")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Profile host computer and automatically select/install the best compatible local AI model(s)."
    )
    parser.add_argument("--inspect", action="store_true", help="Inspect hardware and print recommended model plan.")
    parser.add_argument("--dry-run", action="store_true", help="Alias for --inspect (zero downloads).")
    parser.add_argument("--summary", action="store_true", help="Print a concise 1-line hardware/model summary.")
    parser.add_argument("--install", action="store_true", help="Download and provision recommended models onto disk.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")
    parser.add_argument("--profile", default="auto", choices=["auto", "full", "compact", "core"])
    parser.add_argument("--commercial-only", action="store_true", help="Exclude HAI-DEF / non-commercial checkpoints.")
    parser.add_argument("--no-medgemma", action="store_true", help="Skip optional MedGemma 2 clinical/vision specialist.")
    parser.add_argument("--with-medgemma", action="store_true", help="Include MedGemma 2 clinical/vision specialist when supported.")
    parser.add_argument("--backend", default="auto", choices=["auto", "mlx", "llama_cpp", "ollama", "zero_llm"])
    parser.add_argument("--tier", default="", help="Optional manual HardwareTier override.")
    parser.add_argument("--models-dir", default=str(ROOT_DIR / "dist" / "models"), help="Target models directory.")
    args = parser.parse_args(argv)

    models_dir = Path(args.models_dir).resolve()
    hw = detect_host_hardware(ROOT_DIR)
    include_med = not args.no_medgemma and not args.commercial_only
    if args.with_medgemma and not args.commercial_only:
        include_med = True

    plan = recommend_models_for_hardware(
        hw,
        profile=args.profile,
        commercial_only=args.commercial_only,
        with_clinical_specialist=include_med,
        backend_override=None if args.backend == "auto" else args.backend,
        tier_override=args.tier or None,
    )

    if args.summary:
        prim = plan.primary_model.model_id if plan.primary_model else "Zero-LLM Reference Mode"
        gpu_txt = f"{hw.total_gpu_vram_gb:.0f}GB {hw.acceleration.upper()}" if hw.gpus else "CPU-only"
        print(
            f"[AEGIS HARDWARE] {hw.os_name}/{hw.arch} | {hw.total_ram_gb:.0f}GB RAM | {gpu_txt} | "
            f"Tier={plan.tier.value} | Backend={plan.selected_backend} | Best Model={prim}"
        )
        return 0

    if not args.install or args.inspect or args.dry_run:
        if args.json:
            print(json.dumps(plan.to_dict(), indent=2, ensure_ascii=False))
        else:
            print_human_plan(plan, models_dir)
        return 0

    # Execute hardware-adaptive installation
    print_human_plan(plan, models_dir)
    results: list[dict[str, Any]] = []
    for cand in plan.install_queue:
        res = _install_candidate(cand, models_dir=models_dir, selected_backend=plan.selected_backend)
        results.append(res)

    plan_file = save_hardware_plan(plan, models_dir, install_results=results)
    print(f"  [SAVED] Hardware-adaptive model plan written to {plan_file}", flush=True)
    if args.json:
        print(json.dumps({"plan": plan.to_dict(), "install_results": results}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
