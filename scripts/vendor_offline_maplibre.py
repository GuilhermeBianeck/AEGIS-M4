#!/usr/bin/env python3
"""Vendor 100% local air-gapped MapLibre GL JS + Noto Sans PBF Font Glyphs.

Ensures AEGIS-M4 renders OpenStreetMap/Protomaps vector streets, neighborhood labels,
building footprints, and survival POIs completely offline with zero CDN or external
font requests (Law 7 strict air-gap compliance).
"""

from __future__ import annotations

import io
import tarfile
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT / "edge_runtime" / "ui" / "static"
VENDOR_DIR = STATIC_DIR / "vendor" / "maplibre"
GLYPHS_DIR = STATIC_DIR / "glyphs"

MAPLIBRE_VERSION = "5.3.0"
MAPLIBRE_TGZ_URL = f"https://registry.npmjs.org/maplibre-gl/-/maplibre-gl-{MAPLIBRE_VERSION}.tgz"

GLYPH_FONTS = ["Noto Sans Regular", "Noto Sans Medium", "Noto Sans Italic"]
GLYPH_RANGES = [
    "0-255",
    "256-511",
    "512-767",
    "768-1023",
    "1024-1279",
    "8192-8447",
    "8448-8703",
    "9472-9727",
    "65280-65535",
]
GLYPH_BASE_URL = "https://raw.githubusercontent.com/protomaps/basemaps-assets/main/fonts"


def _fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "AEGIS-M4-Vendor/8.1"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.read()


def vendor_maplibre() -> None:
    VENDOR_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[1/2] Downloading maplibre-gl v{MAPLIBRE_VERSION} from {MAPLIBRE_TGZ_URL} ...")
    raw_tgz = _fetch(MAPLIBRE_TGZ_URL)
    extracted: list[str] = []
    with tarfile.open(fileobj=io.BytesIO(raw_tgz), mode="r:gz") as tf:
        for target_rel, out_name in (
            ("package/dist/maplibre-gl.js", "maplibre-gl.js"),
            ("package/dist/maplibre-gl.css", "maplibre-gl.css"),
            ("package/LICENSE.txt", "LICENSE.txt"),
        ):
            try:
                member = tf.getmember(target_rel)
            except KeyError:
                continue
            fobj = tf.extractfile(member)
            if fobj is not None:
                data = fobj.read()
                (VENDOR_DIR / out_name).write_bytes(data)
                extracted.append(f"{out_name} ({len(data) / 1024:.1f} KiB)")
    if not (VENDOR_DIR / "maplibre-gl.js").exists():
        raise RuntimeError("Failed to extract maplibre-gl.js from tarball")
    print("  Extracted:", ", ".join(extracted))


def vendor_glyphs() -> None:
    print("[2/2] Downloading open-license Noto Sans PBF font glyph ranges ...")
    total_bytes = 0
    count = 0
    for font in GLYPH_FONTS:
        fdir = GLYPHS_DIR / font
        fdir.mkdir(parents=True, exist_ok=True)
        enc_font = urllib.parse.quote(font)
        for rng in GLYPH_RANGES:
            out_p = fdir / f"{rng}.pbf"
            url = f"{GLYPH_BASE_URL}/{enc_font}/{rng}.pbf"
            try:
                blob = _fetch(url)
                out_p.write_bytes(blob)
                total_bytes += len(blob)
                count += 1
            except Exception as exc:
                print(f"  [WARN] Optional range {font}/{rng}.pbf skipped: {exc}")
    print(f"  Vendored {count} PBF glyph files ({total_bytes / 1024:.1f} KiB total) in {GLYPHS_DIR}")


def main() -> int:
    vendor_maplibre()
    vendor_glyphs()
    print("[DONE] 100% offline MapLibre GL + Noto Sans PBF glyphs ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
