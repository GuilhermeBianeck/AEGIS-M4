#!/usr/bin/env python3
"""Build-time Offline GIS & SRTM/ETOPO Digital Elevation Pack Builder for AEGIS-M4.

Downloads open public-domain cartographic & elevation data during packaging/setup and
compiles two compact, 100% air-gapped local files under `dist/maps/`:
  1. `aegis_world_gis_10m.json.gz` — Natural Earth CC0 1:10m / 1:50m coastlines, countries,
     rivers, lakes, major road corridors, populated cities/towns, and mountain peaks.
  2. `aegis_dem_tiles.sqlite` — Signed int16 meter-resolution Digital Elevation Model (DEM)
     patches derived from AWS Open Data Terrarium (SRTM + GMTED + ETOPO1), covering the entire
     world at z=3..4 plus high-resolution z=6..9 regional terrain across Portugal (Continental,
     Madeira, Azores at z=9 ~300 m/px), Europe, Brazil, North America, UK, Australia, and Japan.

At runtime, AEGIS-M4 makes ZERO network requests and renders seamless 3D hillshaded topographic
tiles, contours, elevation-at-cursor, and route cross-section profiles strictly from disk.
"""

from __future__ import annotations

import concurrent.futures
import gzip
import io
import json
import math
import sqlite3
import urllib.request
import zlib
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MAPS_DIR = ROOT / "dist" / "maps"

NE_BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson"
TERRARIUM_BASE = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium"


def _fetch_bytes(url: str, timeout: int = 25) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "AEGIS-M4-Offline-GIS-Packager/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _round_coords(coords: Any, decimals: int = 4, step: int = 1) -> Any:
    """Quantize and lightly decimate dense coordinate rings while keeping valid topology."""
    if not isinstance(coords, list) or not coords:
        return coords
    if isinstance(coords[0], (int, float)):
        return [round(float(coords[0]), decimals), round(float(coords[1]), decimals)]
    if isinstance(coords[0], list) and coords[0] and isinstance(coords[0][0], (int, float)):
        n = len(coords)
        if step > 1 and n > 12:
            sampled = [coords[i] for i in range(0, n - 1, step)]
            if sampled[-1] != coords[-1]:
                sampled.append(coords[-1])
            if len(sampled) < 4 and coords[0] == coords[-1]:
                sampled = coords
        else:
            sampled = coords
        out = [[round(float(pt[0]), decimals), round(float(pt[1]), decimals)] for pt in sampled]
        # Remove consecutive duplicates
        dedup = [out[0]]
        for pt in out[1:]:
            if pt != dedup[-1]:
                dedup.append(pt)
        if coords[0] == coords[-1] and len(dedup) < 4:
            return [[round(float(pt[0]), decimals), round(float(pt[1]), decimals)] for pt in coords]
        return dedup
    return [_round_coords(c, decimals=decimals, step=step) for c in coords]


def _latlon_to_tile(lat: float, lon: float, z: int) -> tuple[int, int]:
    lat_c = max(-85.05, min(85.05, lat))
    n = 1 << z
    xtile = int((lon + 180.0) / 360.0 * n)
    lat_rad = math.radians(lat_c)
    ytile = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    return max(0, min(n - 1, xtile)), max(0, min(n - 1, ytile))


def _bbox_tiles(min_lat: float, max_lat: float, min_lon: float, max_lon: float, z: int) -> list[tuple[int, int, int]]:
    x0, y1 = _latlon_to_tile(min_lat, min_lon, z)
    x1, y0 = _latlon_to_tile(max_lat, max_lon, z)
    out: list[tuple[int, int, int]] = []
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            out.append((z, x, y))
    return out


def build_vector_pack(out_gz: Path) -> dict[str, int]:
    print("[1/2] Downloading & compiling Natural Earth CC0 high-detail vector GIS layers...")
    countries_raw = json.loads(_fetch_bytes(f"{NE_BASE}/ne_10m_admin_0_countries.geojson").decode("utf-8"))
    states_raw = json.loads(_fetch_bytes(f"{NE_BASE}/ne_50m_admin_1_states_provinces_lines.geojson").decode("utf-8"))
    rivers_raw = json.loads(_fetch_bytes(f"{NE_BASE}/ne_10m_rivers_lake_centerlines.geojson").decode("utf-8"))
    lakes_raw = json.loads(_fetch_bytes(f"{NE_BASE}/ne_10m_lakes.geojson").decode("utf-8"))
    roads_raw = json.loads(_fetch_bytes(f"{NE_BASE}/ne_10m_roads.geojson").decode("utf-8"))
    places_raw = json.loads(_fetch_bytes(f"{NE_BASE}/ne_10m_populated_places_simple.geojson").decode("utf-8"))
    peaks_raw = json.loads(_fetch_bytes(f"{NE_BASE}/ne_10m_geography_regions_elevation_points.geojson").decode("utf-8"))

    countries = []
    for f in countries_raw.get("features", []):
        props = f.get("properties") or {}
        geom = f.get("geometry")
        if not geom:
            continue
        iso2 = props.get("ISO_A2_EH") or props.get("ISO_A2") or ""
        name = props.get("NAME_EN") or props.get("NAME") or ""
        # Preserve full 1:10m vertex density for priority countries, light step=2 elsewhere
        priority = iso2 in {"PT", "ES", "FR", "GB", "DE", "IT", "BR", "US", "CA", "AU", "JP", "CH", "IE", "NL", "BE"}
        countries.append(
            {
                "iso2": iso2,
                "name": name,
                "type": geom["type"],
                "coords": _round_coords(geom["coordinates"], decimals=4 if priority else 3, step=1 if priority else 2),
            }
        )

    admin1_lines = []
    for f in states_raw.get("features", []):
        geom = f.get("geometry")
        if geom:
            admin1_lines.append({"type": geom["type"], "coords": _round_coords(geom["coordinates"], decimals=3, step=1)})

    rivers = []
    for f in rivers_raw.get("features", []):
        props = f.get("properties") or {}
        geom = f.get("geometry")
        scalerank = float(props.get("scalerank") or 9)
        if not geom or scalerank > 9:
            continue
        rivers.append(
            {
                "name": props.get("name") or props.get("name_en") or "",
                "rank": round(scalerank, 1),
                "type": geom["type"],
                "coords": _round_coords(geom["coordinates"], decimals=4 if scalerank <= 6 else 3, step=1),
            }
        )

    lakes = []
    for f in lakes_raw.get("features", []):
        props = f.get("properties") or {}
        geom = f.get("geometry")
        scalerank = float(props.get("scalerank") or 9)
        if not geom or scalerank > 7:
            continue
        lakes.append(
            {
                "name": props.get("name") or "",
                "rank": round(scalerank, 1),
                "type": geom["type"],
                "coords": _round_coords(geom["coordinates"], decimals=3, step=1),
            }
        )

    roads = []
    for f in roads_raw.get("features", []):
        props = f.get("properties") or {}
        geom = f.get("geometry")
        scalerank = float(props.get("scalerank") or 9)
        rtype = str(props.get("type") or "")
        # Keep Major Highways & Secondary Highways globally, plus denser roads in Iberia/Europe/Brazil
        sov = str(props.get("sov_a3") or "")
        keep = (scalerank <= 6) or (sov in {"PRT", "ESP", "BRA", "GBR", "FRA", "DEU", "ITA", "JPN"} and scalerank <= 8)
        if not geom or not keep:
            continue
        roads.append(
            {
                "ref": props.get("name") or "",
                "kind": "major" if ("Major" in rtype or scalerank <= 5) else "secondary",
                "rank": round(scalerank, 1),
                "type": geom["type"],
                "coords": _round_coords(geom["coordinates"], decimals=3, step=2),
            }
        )

    places = []
    for f in places_raw.get("features", []):
        props = f.get("properties") or {}
        geom = f.get("geometry")
        if not geom or geom.get("type") != "Point":
            continue
        lon, lat = geom["coordinates"][:2]
        pop = int(props.get("pop_max") or 0)
        scalerank = int(props.get("scalerank") or 8)
        capital = int(props.get("adm0cap") or 0) == 1
        iso2 = str(props.get("iso_a2") or "")
        if pop >= 15000 or scalerank <= 6 or capital or iso2 in {"PT", "BR"}:
            places.append(
                {
                    "name": props.get("name") or "",
                    "country": iso2,
                    "adm1": props.get("adm1name") or "",
                    "pop": pop,
                    "rank": scalerank,
                    "capital": capital,
                    "lat": round(float(lat), 4),
                    "lon": round(float(lon), 4),
                }
            )

    peaks = []
    for f in peaks_raw.get("features", []):
        props = f.get("properties") or {}
        geom = f.get("geometry")
        if not geom or geom.get("type") != "Point":
            continue
        lon, lat = geom["coordinates"][:2]
        elev = props.get("elevation")
        name = props.get("name") or ""
        if name and elev is not None:
            try:
                peaks.append(
                    {
                        "name": name,
                        "elev_m": int(round(float(elev))),
                        "lat": round(float(lat), 4),
                        "lon": round(float(lon), 4),
                    }
                )
            except (TypeError, ValueError):
                pass

    bundle = {
        "schema": "aegis-offline-gis-10m-v2",
        "license": "CC0-1.0 Public Domain (Natural Earth 1:10m / 1:50m)",
        "vintage": "2026-01",
        "countries": countries,
        "admin1_lines": admin1_lines,
        "rivers": rivers,
        "lakes": lakes,
        "roads": roads,
        "places": places,
        "peaks": peaks,
    }
    raw_json = json.dumps(bundle, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    out_gz.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(out_gz, "wb", compresslevel=9) as gz:
        gz.write(raw_json)

    counts = {k: len(bundle[k]) for k in ("countries", "admin1_lines", "rivers", "lakes", "roads", "places", "peaks")}
    print(f"  -> Wrote {out_gz} ({out_gz.stat().st_size / 1e6:.2f} MB) | {counts}")
    return counts


def build_dem_sqlite(out_db: Path) -> int:
    print("[2/2] Downloading & compressing SRTM/ETOPO global + high-res regional DEM patches...")
    tiles_needed: set[tuple[int, int, int]] = set()
    # Global coverage z=2, z=3, z=4
    for z in (2, 3, 4):
        n = 1 << z
        for x in range(n):
            for y in range(n):
                tiles_needed.add((z, x, y))

    # Regional medium-high resolution (z=6, z=7)
    regional_bboxes = [
        # Europe (Iberia, France, UK, Germany, Italy, Alps)
        (35.5, 59.0, -10.5, 19.0, (6, 7)),
        # Portugal Continental high-detail z=8 & z=9 (~300 m/px!)
        (36.8, 42.3, -9.7, -6.0, (8, 9)),
        # Madeira & Azores z=8
        (32.5, 33.2, -17.4, -16.2, (7, 8)),
        (36.8, 39.8, -31.4, -24.9, (7, 8)),
        # Brazil key regions (SE, South, DF, NE coast, Manaus)
        (-33.8, -3.0, -61.0, -34.7, (6,)),
        (-30.5, -19.0, -52.0, -40.0, (7,)),
        # North America (US + Southern Canada)
        (25.0, 52.0, -125.0, -66.5, (5, 6)),
        # Australia SE/East & Japan
        (-39.5, -26.5, 143.5, 154.0, (6, 7)),
        (31.0, 44.0, 129.5, 145.5, (6, 7)),
    ]
    for min_la, max_la, min_lo, max_lo, zooms in regional_bboxes:
        for z in zooms:
            for t in _bbox_tiles(min_la, max_la, min_lo, max_lo, z):
                tiles_needed.add(t)

    ordered = sorted(tiles_needed)
    print(f"  -> Fetching {len(ordered)} SRTM/ETOPO Terrarium elevation tiles in parallel...")

    def _dl_one(zxy: tuple[int, int, int]) -> tuple[int, int, int, bytes] | None:
        z, x, y = zxy
        url = f"{TERRARIUM_BASE}/{z}/{x}/{y}.png"
        try:
            raw = _fetch_bytes(url, timeout=20)
            with Image.open(io.BytesIO(raw)) as im:
                rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
            elev = np.round((rgb[:, :, 0] * 256.0 + rgb[:, :, 1] + rgb[:, :, 2] / 256.0) - 32768.0)
            elev_i16 = np.clip(elev, -11000, 9000).astype("<i2")
            # Delta-filter along rows before zlib for ~2.2x smaller lossless storage
            delta = np.empty_like(elev_i16)
            delta[:, 0] = elev_i16[:, 0]
            delta[:, 1:] = elev_i16[:, 1:] - elev_i16[:, :-1]
            blob = zlib.compress(delta.tobytes(), level=9)
            return (z, x, y, blob)
        except Exception:
            return None

    if out_db.exists():
        out_db.unlink()
    out_db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(out_db))
    conn.execute("CREATE TABLE metadata (name TEXT PRIMARY KEY, value TEXT)")
    conn.execute(
        "CREATE TABLE dem_tiles (z INTEGER, x INTEGER, y INTEGER, delta_zlib BLOB, PRIMARY KEY (z, x, y))"
    )
    conn.executemany(
        "INSERT INTO metadata VALUES (?, ?)",
        [
            ("schema", "aegis-dem-int16-delta-v1"),
            ("source", "Mapzen/AWS Open Data Terrarium (SRTM + GMTED + ETOPO1)"),
            ("tile_size", "256"),
        ],
    )

    saved = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=24) as pool:
        batch = []
        for res in pool.map(_dl_one, ordered):
            if res is not None:
                batch.append(res)
                saved += 1
                if len(batch) >= 200:
                    conn.executemany("INSERT OR REPLACE INTO dem_tiles VALUES (?, ?, ?, ?)", batch)
                    conn.commit()
                    batch.clear()
        if batch:
            conn.executemany("INSERT OR REPLACE INTO dem_tiles VALUES (?, ?, ?, ?)", batch)
            conn.commit()
    conn.execute("VACUUM")
    conn.close()
    print(f"  -> Wrote {out_db} ({out_db.stat().st_size / 1e6:.2f} MB) | {saved}/{len(ordered)} DEM tiles")
    return saved


def main() -> int:
    MAPS_DIR.mkdir(parents=True, exist_ok=True)
    build_vector_pack(MAPS_DIR / "aegis_world_gis_10m.json.gz")
    build_dem_sqlite(MAPS_DIR / "aegis_dem_tiles.sqlite")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
