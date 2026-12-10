"""Phase 6 OS-Level Air-Gap Enforcement Test (macOS Seatbelt sandbox-exec deny network*)."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = [pytest.mark.phase6, pytest.mark.airgap]

ROOT = Path(__file__).resolve().parent.parent.parent
SANDBOX_PROFILE = ROOT / "security" / "airgap_deny_network.sb"


def test_macos_seatbelt_blocks_network_while_aegis_runs_cleanly() -> None:
    sandbox_bin = shutil.which("sandbox-exec") or "/usr/bin/sandbox-exec"
    assert Path(sandbox_bin).exists(), "macOS sandbox-exec required for OS-level airgap test"
    assert SANDBOX_PROFILE.exists()

    # 1. Confirm outbound TCP is kernel-blocked inside sandbox
    p_net = subprocess.run(
        [
            sandbox_bin,
            "-f",
            str(SANDBOX_PROFILE),
            sys.executable,
            "-c",
            "import socket; socket.create_connection(('1.1.1.1', 443), timeout=1)",
        ],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert p_net.returncode != 0, "Expected kernel Seatbelt sandbox to block outbound TCP"

    # 2. Confirm AEGIS Emergency Mode & Pack Integrity pass inside identical kernel-denied sandbox
    p_emg = subprocess.run(
        [sandbox_bin, "-f", str(SANDBOX_PROFILE), sys.executable, str(ROOT / "scripts" / "emergency_smoke_test.py")],
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert p_emg.returncode == 0, f"Emergency Mode failed under OS airgap: {p_emg.stderr}"

    p_int = subprocess.run(
        [sandbox_bin, "-f", str(SANDBOX_PROFILE), sys.executable, str(ROOT / "scripts" / "verify_pack_integrity.py")],
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert p_int.returncode == 0, f"Integrity verification failed under OS airgap: {p_int.stderr}"
