#!/usr/bin/env python3
"""Optional Online Prep Utility — Provision Regional ProtoMaps `.pmtiles` Packs (Portugal, Iberia, Europe, World).

Surpasses Project NOMAD's US-only `collections/maps.json` by providing first-class offline map
regions for Portugal (Continental + Azores + Madeira), Iberian Peninsula, Western Europe, Brazil,
and Global Low-Zoom Basemap. Once placed in `dist/maps/`, AEGIS-M4 serves every `.pmtiles` and
`.mbtiles` file 100% air-gapped via its pure-Python `PMTilesReader` (zero external binaries/Docker).

Examples:
  .venv/bin/python scripts/fetch_offline_maps.py --list-regions
  .venv/bin/python scripts/fetch_offline_maps.py --region portugal_continental --print-extract-cmd
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAPS_DIR = ROOT / "dist" / "maps"

# Regional bounding boxes (min_lon, min_lat, max_lon, max_lat) + recommended max zoom
MAP_REGIONS_CATALOG: dict[str, dict[str, object]] = {
    "world_basemap": {
        "title": "Global Low-Zoom Reference Basemap (Zoom 0–6)",
        "bbox": (-180.0, -85.0, 180.0, 85.0),
        "max_zoom": 6,
        "est_size_mb": 45,
        "priority": "ESSENTIAL",
    },
    "portugal_continental": {
        "title": "Portugal Continental — Street & Topo Vector Pack (Zoom 0–15)",
        "bbox": (-9.56, 36.95, -6.18, 42.16),
        "max_zoom": 15,
        "est_size_mb": 420,
        "priority": "ESSENTIAL (Primary Localization)",
    },
    "portugal_azores_madeira": {
        "title": "Portugal Insular — Açores & Madeira Archipelagos (Zoom 0–15)",
        "bbox": (-31.35, 32.35, -16.20, 39.78),
        "max_zoom": 15,
        "est_size_mb": 95,
        "priority": "STANDARD",
    },
    "iberian_peninsula": {
        "title": "Iberian Peninsula (Portugal, Spain, Andorra — Zoom 0–14)",
        "bbox": (-9.60, 35.95, 3.35, 43.85),
        "max_zoom": 14,
        "est_size_mb": 1650,
        "priority": "STANDARD",
    },
    "western_europe": {
        "title": "Western Europe Corridor (PT, ES, FR, BE, NL, CH, IT-North — Zoom 0–13)",
        "bbox": (-10.0, 36.0, 15.0, 54.0),
        "max_zoom": 13,
        "est_size_mb": 3400,
        "priority": "COMPREHENSIVE",
    },
    "brazil_southeast_south": {
        "title": "Brasil Sudeste & Sul Reference Pack (Zoom 0–13)",
        "bbox": (-58.0, -33.8, -39.5, -14.0),
        "max_zoom": 13,
        "est_size_mb": 1900,
        "priority": "OPTIONAL (PT-BR)",
    },
    "us_southeast_florida": {
        "title": "United States — Florida & Southeast Corridor (Tallahassee, Orlando, Miami, GA — Zoom 0–15)",
        "bbox": (-87.7, 24.4, -79.8, 33.8),
        "max_zoom": 15,
        "est_size_mb": 1450,
        "priority": "ESSENTIAL (US-SE)",
    },
    "us_northeast": {
        "title": "United States — Northeast Corridor (DC, NYC, Boston, PA — Zoom 0–14)",
        "bbox": (-80.6, 38.4, -69.8, 45.1),
        "max_zoom": 14,
        "est_size_mb": 2100,
        "priority": "STANDARD (US-NE)",
    },
    "us_texas_south": {
        "title": "United States — Texas & Gulf South Corridor (Zoom 0–14)",
        "bbox": (-106.7, 25.8, -88.8, 36.6),
        "max_zoom": 14,
        "est_size_mb": 1950,
        "priority": "STANDARD (US-SOUTH)",
    },
    "us_west_california": {
        "title": "United States — California & Pacific West Coast (Zoom 0–14)",
        "bbox": (-124.8, 32.4, -114.0, 46.3),
        "max_zoom": 14,
        "est_size_mb": 2250,
        "priority": "STANDARD (US-WEST)",
    },
}


def build_pmtiles_cli_command(region_slug: str, build_date: str = "20260101") -> str:
    spec = MAP_REGIONS_CATALOG[region_slug]
    bbox = ",".join(str(x) for x in spec["bbox"])  # type: ignore[index]
    max_z = spec["max_zoom"]
    out_file = MAPS_DIR / f"{region_slug}_{build_date}.pmtiles"
    src_url = f"https://build.protomaps.com/{build_date}.pmtiles"
    return f"pmtiles extract {src_url} {out_file} --bbox={bbox} --maxzoom={max_z}"


def main() -> int:
    ap = argparse.ArgumentParser(description="List and provision offline ProtoMaps .pmtiles packs into dist/maps/")
    ap.add_argument("--region", choices=list(MAP_REGIONS_CATALOG.keys()), default="portugal_continental")
    ap.add_argument("--build-date", default="20260101", help="ProtoMaps daily planet build date YYYYMMDD")
    ap.add_argument("--list-regions", action="store_true", help="Print curated Portugal/EU/World offline map catalog")
    ap.add_argument("--print-extract-cmd", action="store_true", help="Print exact pmtiles extract CLI command")
    args = ap.parse_args()

    MAPS_DIR.mkdir(parents=True, exist_ok=True)
    if args.list_regions:
        print(json.dumps(MAP_REGIONS_CATALOG, indent=2, ensure_ascii=False))
        return 0

    cmd = build_pmtiles_cli_command(args.region, build_date=args.build_date)
    if args.print_extract_cmd:
        print(cmd)
        return 0

    print(f"[AEGIS OFFLINE MAPS] Target directory: {MAPS_DIR}")
    print("To extract a verified OpenStreetMap/ProtoMaps .pmtiles archive while online, run:")
    print(f"  {cmd}")
    print("Once placed in dist/maps/, AEGIS-M4 serves all tiles 100% offline via PMTilesReader.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
