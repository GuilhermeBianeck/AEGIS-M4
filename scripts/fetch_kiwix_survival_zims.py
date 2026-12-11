#!/usr/bin/env python3
"""Optional Online Prep Utility — Download Curated 6-Category x 3-Tier Kiwix Survival ZIMs.

Run ONLY while online during initial Mac provisioning. Once downloaded into `dist/kiwix_zims/`,
AEGIS-M4 searches and reads all `.zim` archives 100% air-gapped offline via `libzim` (Tier 4-7
Encyclopedic Layer subordinate to Tier 1-2 safety rules).

Examples:
  .venv/bin/python scripts/fetch_kiwix_survival_zims.py --tier essential --dry-run
  .venv/bin/python scripts/fetch_kiwix_survival_zims.py --category medicine --tier standard
  .venv/bin/python scripts/fetch_kiwix_survival_zims.py --preset full_apocalypse --dry-run
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from edge_runtime.references.kiwix_catalog import (
    KIWIX_CATEGORIES_META,
    TIER_ORDER,
    KiwixResourceSpec,
    select_catalog_resources,
)

ZIM_DIR = ROOT / "dist" / "kiwix_zims"
UA = {"User-Agent": "AEGIS-M4-KiwixProvisioner/2.0"}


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
    cat_slugs = [c["slug"] for c in KIWIX_CATEGORIES_META]
    ap = argparse.ArgumentParser(description="Provision offline 6-category x 3-tier Kiwix ZIM libraries into dist/kiwix_zims/")
    ap.add_argument("--preset", choices=["compact", "full_apocalypse"], default=None, help="Legacy preset alias (compact=essential, full_apocalypse=comprehensive)")
    ap.add_argument("--tier", choices=list(TIER_ORDER), default="essential", help="Cumulative tier: essential, standard, or comprehensive")
    ap.add_argument("--category", choices=cat_slugs, default=None, help="Optional single category filter (medicine, survival, diy, agriculture, education, computing)")
    ap.add_argument("--language", choices=["en", "pt"], default=None, help="Optional language filter")
    ap.add_argument("--list-catalog", action="store_true", help="Print offline catalog & estimated MB without making network requests")
    ap.add_argument("--dry-run", action="store_true", help="Resolve live Kiwix mirror filenames and sizes without downloading")
    args = ap.parse_args()

    effective_tier = args.tier
    if args.preset == "compact":
        effective_tier = "essential"
    elif args.preset == "full_apocalypse":
        effective_tier = "comprehensive"

    targets: list[KiwixResourceSpec] = select_catalog_resources(
        category=args.category,
        max_tier=effective_tier,
        language=args.language,
    )

    est_total_mb = sum(t.est_size_mb for t in targets)
    print(f"[AEGIS KIWIX CATALOG] Selected {len(targets)} archives (tier<={effective_tier}, category={args.category or 'ALL'}) | Est. ~{est_total_mb / 1024:.2f} GB")

    if args.list_catalog:
        for t in targets:
            print(f"  - [{t.category}/{t.tier}] {t.resource_id} ({t.language}, ~{t.est_size_mb} MB): {t.title} [{t.license}]")
        return 0

    ZIM_DIR.mkdir(parents=True, exist_ok=True)
    for spec in targets:
        try:
            res = resolve_latest_zim(spec.subdir, spec.filename_pattern)
        except Exception as exc:
            print(f"[SKIP] {spec.title}: {exc}")
            continue
        if not res:
            print(f"[MISS] {spec.title} (pattern={spec.filename_pattern} in /{spec.subdir}/)")
            continue
        fname, dl_url, size = res
        dst = ZIM_DIR / fname
        print(f"[FOUND] [{spec.category}/{spec.tier}] {fname} ({size / 1e6:.1f} MB) — {spec.title}")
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
