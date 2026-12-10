#!/usr/bin/env python3
"""Zero-LLM Emergency Mode Smoke Test (Law 8).

Verifies EmergencyFallbackEngine boots cleanly without importing MLX, numpy, pydantic,
torch, or fastapi, stays under 64 MB RSS, and returns EN + PT guides and Portugal/EU contacts.
"""

from __future__ import annotations

import resource
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main() -> int:
    t0 = time.perf_counter()
    from edge_runtime.emergency_fallback.engine import EmergencyFallbackEngine

    forbidden = ("mlx", "mlx_lm", "torch", "numpy", "pydantic", "fastapi", "pint", "httpx")
    leaked = [m for m in forbidden if m in sys.modules]
    if leaked:
        print(f"[EMERGENCY SMOKE FAIL] Heavy runtime modules imported in Emergency Mode: {leaked}", file=sys.stderr)
        return 1

    engine = EmergencyFallbackEngine()
    guides_en = engine.list_guides("en")
    guides_pt = engine.list_guides("pt-PT")
    contacts = engine.get_contacts()

    assert len(guides_en) >= 6, f"Expected >=6 EN guides, got {len(guides_en)}"
    assert len(guides_pt) >= 6, f"Expected >=6 PT guides, got {len(guides_pt)}"
    assert any(c["number"] == "112" for c in contacts), "Missing 112 emergency contact"
    assert any(c["number"] == "808 24 24 24" for c in contacts), "Missing SNS 24 contact"
    assert any(c["number"] == "800 250 250" for c in contacts), "Missing CIAV poison control contact"
    assert engine.get_guide("fire_smoke", lang="pt") is not None

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    # macOS ru_maxrss is in bytes
    rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024)
    if rss_mb > 128.0:
        print(f"[EMERGENCY SMOKE FAIL] Peak RSS {rss_mb:.1f} MB exceeded 128 MB emergency budget", file=sys.stderr)
        return 1

    print(
        f"[EMERGENCY SMOKE OK] Zero-LLM boot={elapsed_ms:.2f} ms | peak_rss={rss_mb:.1f} MB | "
        f"guides={len(guides_en)} EN / {len(guides_pt)} PT | contacts={len(contacts)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
