"""Hardware Telemetry & Kernel/Runtime Network Egress Auditor for Apple Silicon (Section 13)."""

from __future__ import annotations

import gc
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from typing import Any

import psutil


@dataclass(frozen=True)
class HardwareSnapshot:
    rss_mb: float
    vms_mb: float
    system_used_mb: float
    system_available_mb: float
    compressed_vm_mb: float
    wired_vm_mb: float
    swap_used_mb: float
    metal_active_mb: float
    metal_peak_mb: float
    metal_cache_mb: float
    thermal_pressure: str
    battery_pct: int | None
    on_ac_power: bool | None


def _read_vm_stat_mb() -> tuple[float, float]:
    """Return (compressed_mb, wired_mb) from macOS `vm_stat`."""
    try:
        out = subprocess.check_output(["vm_stat"], text=True, timeout=2.0)
        ps_m = re.search(r"page size of (\d+) bytes", out)
        page_bytes = int(ps_m.group(1)) if ps_m else 16384
        comp_m = re.search(r"Pages occupied by compressor:\s+(\d+)", out)
        wired_m = re.search(r"Pages wired down:\s+(\d+)", out)
        comp_pages = int(comp_m.group(1)) if comp_m else 0
        wired_pages = int(wired_m.group(1)) if wired_m else 0
        return (
            round(comp_pages * page_bytes / (1024**2), 2),
            round(wired_pages * page_bytes / (1024**2), 2),
        )
    except Exception:
        return 0.0, 0.0


def _read_thermal_and_battery() -> tuple[str, int | None, bool | None]:
    thermal = "nominal"
    batt_pct: int | None = None
    on_ac: bool | None = None
    try:
        th_out = subprocess.check_output(["pmset", "-g", "therm"], text=True, timeout=2.0)
        if "CPU_Speed_Limit" in th_out:
            m = re.search(r"CPU_Speed_Limit\s*=\s*(\d+)", th_out)
            if m and int(m.group(1)) < 100:
                thermal = f"throttled_{m.group(1)}pct"
        elif "No thermal warning" in th_out or "No performance warning" in th_out:
            thermal = "nominal"
    except Exception:
        pass
    try:
        b_out = subprocess.check_output(["pmset", "-g", "batt"], text=True, timeout=2.0)
        pm = re.search(r"(\d+)%", b_out)
        if pm:
            batt_pct = int(pm.group(1))
        on_ac = "AC Power" in b_out
    except Exception:
        pass
    return thermal, batt_pct, on_ac


def capture_hardware_snapshot() -> HardwareSnapshot:
    proc = psutil.Process(os.getpid())
    mi = proc.memory_info()
    vm = psutil.virtual_memory()
    sw = psutil.swap_memory()
    comp_mb, wired_mb = _read_vm_stat_mb()
    thermal, batt_pct, on_ac = _read_thermal_and_battery()

    metal_active = 0.0
    metal_peak = 0.0
    metal_cache = 0.0
    try:
        import mlx.core as mx

        metal_active = round(mx.get_active_memory() / (1024**2), 2)
        metal_peak = round(mx.get_peak_memory() / (1024**2), 2)
        metal_cache = round(mx.get_cache_memory() / (1024**2), 2)
    except Exception:
        pass

    return HardwareSnapshot(
        rss_mb=round(mi.rss / (1024**2), 2),
        vms_mb=round(mi.vms / (1024**2), 2),
        system_used_mb=round(vm.used / (1024**2), 2),
        system_available_mb=round(vm.available / (1024**2), 2),
        compressed_vm_mb=comp_mb,
        wired_vm_mb=wired_mb,
        swap_used_mb=round(sw.used / (1024**2), 2),
        metal_active_mb=metal_active,
        metal_peak_mb=metal_peak,
        metal_cache_mb=metal_cache,
        thermal_pressure=thermal,
        battery_pct=batt_pct,
        on_ac_power=on_ac,
    )


def reset_metal_peak_and_cache() -> None:
    gc.collect()
    try:
        import mlx.core as mx

        mx.clear_cache()
        mx.reset_peak_memory()
    except Exception:
        pass


@dataclass
class NetworkEgressAuditor:
    """Runtime Python sys.addaudithook monitor that logs any external socket/DNS attempt."""

    active: bool = False
    events: list[dict[str, Any]] = field(default_factory=list)
    _installed: bool = False

    def install(self) -> None:
        if self._installed:
            self.active = True
            return

        def _hook(event: str, args: tuple[Any, ...]) -> None:
            if not self.active:
                return
            if event in ("socket.connect", "socket.getaddrinfo", "socket.sendto", "urllib.Request"):
                target_repr = repr(args)
                # Ignore local AF_UNIX IPC sockets
                if "127.0.0.1" not in target_repr and "::1" not in target_repr and "'.sock'" not in target_repr:
                    self.events.append({"event": event, "args": target_repr[:240]})

        sys.addaudithook(_hook)
        self._installed = True
        self.active = True

    def clear(self) -> None:
        self.events.clear()
