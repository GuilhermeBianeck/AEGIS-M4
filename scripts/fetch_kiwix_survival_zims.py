#!/usr/bin/env python3
"""Optional Online Prep Utility — Download Official Kiwix Survival ZIM Archives into dist/kiwix_zims/.

Run ONLY while online during initial Mac provisioning. Once downloaded, AEGIS-M4 reads all `.zim`
archives 100% air-gapped offline via `libzim` (Tier 4-7 Encyclopedic Layer subordinate to Tier 1-2 safety rules).
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIM_DIR = ROOT / "dist" / "kiwix_zims"
UA = {"User-Agent": "AEGIS-M4-KiwixProvisioner/1.0"}

# Official Kiwix Mirror Catalogs (publicly licensed CC BY-SA / Public Domain / OGL)
KIWIX_PRESETS: dict[str, list[tuple[str, str, str]]] = {
    "compact": [
        ("other", r"wikem_en_all_nopic_[\d\-]+\.zim", "Emergency Medicine (WikEM — CC BY-SA)"),
        ("other", r"appropedia_en_all_nopic_[\d\-]+\.zim", "Appropriate Tech & Off-Grid DIY (Appropedia — CC BY-SA)"),
        ("other", r"energypedia_en_all_nopic_[\d\-]+\.zim", "Solar, Batteries & Cookstoves (Energypedia — CC BY-SA)"),
        ("other", r"ready\.gov_en_all_[\d\-]+\.zim", "FEMA Ready.gov Preparedness (Public Domain)"),
    ],
    "full_apocalypse": [
        ("wikipedia", r"wikipedia_en_medicine_nopic_[\d\-]+\.zim", "WikiMed Medical Encyclopedia (CC BY-SA)"),
        ("wikipedia", r"wikipedia_pt_all_nopic_[\d\-]+\.zim", "Wikipedia Português Completa sem imagens (CC BY-SA)"),
        ("wikipedia", r"wikipedia_en_top_nopic_[\d\-]+\.zim", "Wikipedia English Top Articles (CC BY-SA)"),
        ("ifixit", r"ifixit_en_all_nopic_[\d\-]+\.zim", "iFixit Hardware Repair Guides (CC BY-NC-SA)"),
        ("stack_exchange", r"gardening\.stackexchange\.com_en_all_[\d\-]+\.zim", "Gardening Stack Exchange (CC BY-SA)"),
        ("stack_exchange", r"diy\.stackexchange\.com_en_all_[\d\-]+\.zim", "Home Improvement DIY Stack Exchange (CC BY-SA)"),
        ("stack_exchange", r"mechanics\.stackexchange\.com_en_all_[\d\-]+\.zim", "Motor Vehicle Repair Stack Exchange (CC BY-SA)"),
        ("stack_exchange", r"ham\.stackexchange\.com_en_all_[\d\-]+\.zim", "Amateur Radio Stack Exchange (CC BY-SA)"),
    ],
}


def resolve_latest_zim(subdir: str, pattern: str) -> tuple[str, str, int] | None:
    idx_url = f"https://download.kiwix.org/zim/{subdir}/"
    html = urllib.request.urlopen(urllib.request.Request(idx_url, headers=UA), timeout=20).read().decode("utf-8", errors="ignore")
    matches = sorted(set(re.findall(pattern, html)))
    if not matches:
        return None
    fname = matches[-1]
    dl_url = idx_url + fname
    resp = urllib.request.urlopen(urllib.request.Request(dl_url, headers=UA, method="HEAD"), timeout=15)
    size = int(resp.headers.get("Content-Length", "0"))
    return fname, dl_url, size


def main() -> int:
    ap = argparse.ArgumentParser(description="Provision offline Kiwix survival ZIM libraries into dist/kiwix_zims/")
    ap.add_argument("--preset", choices=["compact", "full_apocalypse"], default="compact")
    ap.add_argument("--dry-run", action="store_true", help="List available archives and sizes without downloading")
    args = ap.parse_args()

    ZIM_DIR.mkdir(parents=True, exist_ok=True)
    targets = KIWIX_PRESETS["compact"] + (KIWIX_PRESETS["full_apocalypse"] if args.preset == "full_apocalypse" else [])

    for subdir, pattern, desc in targets:
        try:
            res = resolve_latest_zim(subdir, pattern)
        except Exception as exc:
            print(f"[SKIP] {desc}: {exc}")
            continue
        if not res:
            print(f"[MISS] {desc} (pattern={pattern} in /{subdir}/)")
            continue
        fname, dl_url, size = res
        dst = ZIM_DIR / fname
        print(f"[FOUND] {fname} ({size / 1e6:.1f} MB) — {desc}")
        if args.dry_run:
            continue
        if dst.exists() and dst.stat().st_size == size:
            print(f"  -> already cached at {dst}")
            continue
        print(f"  -> downloading to {dst} ...")
        urllib.request.urlretrieve(dl_url, dst)
        print(f"  -> OK ({dst.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
