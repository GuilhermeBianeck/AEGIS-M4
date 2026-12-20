"""Section 6.4 — Cross-Platform Unified Memory, GPU VRAM & Swap Telemetry (v9.4.0).

Supports macOS (Apple Silicon Metal + Intel), Linux (NVIDIA CUDA / AMD ROCm / CPU),
and Windows 10/11 (CUDA / CPU) 100% offline with dynamic memory-budget scaling.
"""

from __future__ import annotations

import gc
import platform
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import psutil

# Historical baseline ceiling on 16 GB Apple Silicon M4 (preserved for compatibility)
MEMORY_BUDGET_CEILING_GB = 12.5


def dynamic_memory_budget_gb(total_ram_gb: float) -> float:
    """Scale safe application memory ceiling proportionally to host RAM (12.5 GB on 16 GB hosts)."""
    if total_ram_gb <= 0:
        return MEMORY_BUDGET_CEILING_GB
    if 15.0 <= total_ram_gb <= 17.5:
        return MEMORY_BUDGET_CEILING_GB
    return round(max(4.0, total_ram_gb * 0.78), 2)


@dataclass(frozen=True)
class MemorySnapshot:
    host_cpu: str
    macos_version: str
    total_ram_gb: float
    available_ram_gb: float
    process_rss_mb: float
    metal_active_mb: float
    metal_peak_mb: float
    metal_cache_mb: float
    swap_used_mb: float
    vm_pageouts: int
    within_budget_ceiling: bool
    os_name: str = ""
    budget_ceiling_gb: float = MEMORY_BUDGET_CEILING_GB
    gpu_vram_allocated_mb: float = 0.0


def _read_sysctl(key: str) -> str:
    if platform.system() != "Darwin":
        return ""
    try:
        out = subprocess.run(["sysctl", "-n", key], capture_output=True, text=True, timeout=2, check=False)
        return out.stdout.strip()
    except Exception:
        return ""


def _read_host_cpu() -> str:
    sys_name = platform.system()
    if sys_name == "Darwin":
        val = _read_sysctl("machdep.cpu.brand_string")
        if val:
            return val
    elif sys_name == "Linux":
        try:
            txt = Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="ignore")
            for key in ("model name", "Model", "Hardware"):
                m = re.search(rf"^{key}\s*:\s*(.+)$", txt, flags=re.MULTILINE)
                if m:
                    return m.group(1).strip()
        except Exception:
            pass
    return platform.processor() or platform.machine() or "unknown"


def _read_swap_used_mb() -> float:
    if platform.system() == "Darwin":
        raw = _read_sysctl("vm.swapusage")
        m = re.search(r"used\s*=\s*([\d.]+)([MG])", raw)
        if m:
            val = float(m.group(1))
            return round(val * 1024.0 if m.group(2) == "G" else val, 2)
    try:
        sw = psutil.swap_memory()
        return round(sw.used / (1024 * 1024), 2)
    except Exception:
        return 0.0


def _read_vm_pageouts() -> int:
    if platform.system() == "Darwin":
        try:
            out = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=2, check=False).stdout
            m = re.search(r"Pageouts:\s+(\d+)", out)
            return int(m.group(1)) if m else 0
        except Exception:
            return 0
    try:
        sw = psutil.swap_memory()
        return int(getattr(sw, "sout", 0) // 4096)
    except Exception:
        return 0


def capture_memory_snapshot() -> MemorySnapshot:
    """Measure process RSS, GPU/Metal allocation, swap usage, and OS pageouts cross-platform."""
    proc = psutil.Process()
    vm = psutil.virtual_memory()
    rss_mb = round(proc.memory_info().rss / (1024 * 1024), 2)
    total_ram_gb = round(vm.total / (1024**3), 2)
    available_ram_gb = round(vm.available / (1024**3), 2)
    budget_ceiling_gb = dynamic_memory_budget_gb(total_ram_gb)

    metal_active_mb = 0.0
    metal_peak_mb = 0.0
    metal_cache_mb = 0.0
    gpu_vram_allocated_mb = 0.0

    try:
        import mlx.core as mx

        metal_active_mb = round(mx.get_active_memory() / (1024 * 1024), 2)
        metal_peak_mb = round(mx.get_peak_memory() / (1024 * 1024), 2)
        metal_cache_mb = round(mx.get_cache_memory() / (1024 * 1024), 2)
        gpu_vram_allocated_mb = metal_active_mb
    except Exception:
        try:
            import torch

            if torch.cuda.is_available():
                gpu_vram_allocated_mb = round(torch.cuda.memory_allocated() / (1024 * 1024), 2)
        except Exception:
            pass

    # Unified memory footprint estimate: max(RSS, Metal Peak) rather than double-counting shared buffers
    estimated_app_gb = max(rss_mb, metal_peak_mb) / 1024.0
    os_name = platform.system()
    os_ver = platform.mac_ver()[0] if os_name == "Darwin" else platform.platform()

    return MemorySnapshot(
        host_cpu=_read_host_cpu(),
        macos_version=os_ver or platform.platform(),
        total_ram_gb=total_ram_gb,
        available_ram_gb=available_ram_gb,
        process_rss_mb=rss_mb,
        metal_active_mb=metal_active_mb,
        metal_peak_mb=metal_peak_mb,
        metal_cache_mb=metal_cache_mb,
        swap_used_mb=_read_swap_used_mb(),
        vm_pageouts=_read_vm_pageouts(),
        within_budget_ceiling=estimated_app_gb <= budget_ceiling_gb,
        os_name=os_name,
        budget_ceiling_gb=budget_ceiling_gb,
        gpu_vram_allocated_mb=gpu_vram_allocated_mb,
    )


def release_mlx_memory() -> None:
    """Force garbage collection and clear MLX Metal or CUDA allocator cache when unloading models."""
    gc.collect()
    try:
        import mlx.core as mx

        mx.clear_cache()
        mx.reset_peak_memory()
    except Exception:
        pass
    try:
        import torch

        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except Exception:
        pass
