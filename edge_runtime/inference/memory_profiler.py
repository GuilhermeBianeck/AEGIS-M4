"""Section 6.4 — Apple Silicon Unified Memory, Metal Allocation & Swap Telemetry."""

from __future__ import annotations

import gc
import platform
import re
import subprocess
from dataclasses import dataclass

import psutil

MEMORY_BUDGET_CEILING_GB = 12.5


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


def _read_sysctl(key: str) -> str:
    try:
        out = subprocess.run(["sysctl", "-n", key], capture_output=True, text=True, timeout=2, check=False)
        return out.stdout.strip()
    except Exception:
        return "unknown"


def _read_swap_used_mb() -> float:
    raw = _read_sysctl("vm.swapusage")
    m = re.search(r"used\s*=\s*([\d.]+)([MG])", raw)
    if not m:
        return 0.0
    val = float(m.group(1))
    return round(val * 1024.0 if m.group(2) == "G" else val, 2)


def _read_vm_pageouts() -> int:
    try:
        out = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=2, check=False).stdout
        m = re.search(r"Pageouts:\s+(\d+)", out)
        return int(m.group(1)) if m else 0
    except Exception:
        return 0


def capture_memory_snapshot() -> MemorySnapshot:
    """Measure process RSS, Metal GPU unified memory, swap usage, and macOS pageouts."""
    proc = psutil.Process()
    vm = psutil.virtual_memory()
    rss_mb = round(proc.memory_info().rss / (1024 * 1024), 2)

    metal_active_mb = 0.0
    metal_peak_mb = 0.0
    metal_cache_mb = 0.0
    try:
        import mlx.core as mx

        metal_active_mb = round(mx.get_active_memory() / (1024 * 1024), 2)
        metal_peak_mb = round(mx.get_peak_memory() / (1024 * 1024), 2)
        metal_cache_mb = round(mx.get_cache_memory() / (1024 * 1024), 2)
    except Exception:
        pass

    # Unified memory footprint estimate: max(RSS, Metal Peak) + non-overlapping overhead,
    # explicitly kept separate rather than naively double-counting shared buffers.
    estimated_app_gb = max(rss_mb, metal_peak_mb) / 1024.0
    return MemorySnapshot(
        host_cpu=_read_sysctl("machdep.cpu.brand_string"),
        macos_version=platform.mac_ver()[0] or platform.platform(),
        total_ram_gb=round(vm.total / (1024**3), 2),
        available_ram_gb=round(vm.available / (1024**3), 2),
        process_rss_mb=rss_mb,
        metal_active_mb=metal_active_mb,
        metal_peak_mb=metal_peak_mb,
        metal_cache_mb=metal_cache_mb,
        swap_used_mb=_read_swap_used_mb(),
        vm_pageouts=_read_vm_pageouts(),
        within_budget_ceiling=estimated_app_gb <= MEMORY_BUDGET_CEILING_GB,
    )


def release_mlx_memory() -> None:
    """Force garbage collection and clear MLX Metal cache when unloading models."""
    gc.collect()
    try:
        import mlx.core as mx

        mx.clear_cache()
        mx.reset_peak_memory()
    except Exception:
        pass
