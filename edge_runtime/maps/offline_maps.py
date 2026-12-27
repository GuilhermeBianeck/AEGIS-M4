"""Domain 15 — Fully Offline Mapping, GPX 1.1, GeoJSON, MBTiles & Native ProtoMaps PMTiles v3 Reader."""

from __future__ import annotations

from collections import OrderedDict
import gzip
import json
import math
import struct
import threading
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from edge_runtime.calculators.welding_rigging_nav import NavigationGeodesyCalculator
from schemas.geospatial.models import OfflineMapMetadata, OfflineWaypoint

DEFAULT_PORTUGAL_WAYPOINTS: list[OfflineWaypoint] = [
    OfflineWaypoint(
        waypoint_id="WP-PT-LIS-01",
        name="Lisboa — Civil Protection Assembly Reference (Parque Eduardo VII)",
        category="rally_point",
        lat=38.7294,
        lon=-9.1526,
        elevation_m=95.0,
        notes="Open elevated urban assembly space; verify local ANEPC instructions.",
    ),
    OfflineWaypoint(
        waypoint_id="WP-PT-LIS-HOSP",
        name="Hospital de Santa Maria (Lisboa)",
        category="medical",
        lat=38.7484,
        lon=-9.1604,
        elevation_m=88.0,
        notes="Major tertiary trauma center; verify route accessibility offline.",
    ),
    OfflineWaypoint(
        waypoint_id="WP-PT-OPO-01",
        name="Porto — Hospital de São João",
        category="medical",
        lat=41.1818,
        lon=-8.6003,
        elevation_m=124.0,
        notes="Major northern referral hospital.",
    ),
    OfflineWaypoint(
        waypoint_id="WP-PT-COI-01",
        name="Coimbra — CHUC / Central Rally Reference",
        category="medical",
        lat=40.2206,
        lon=-8.4133,
        elevation_m=92.0,
        notes="Central Portugal regional medical hub.",
    ),
]


class OfflineMapEngine:
    """Manages local WGS84 waypoints, GPX import/export, GeoJSON, and printable route sheets."""

    def __init__(self, store_path: Path | None = None) -> None:
        self.store_path = store_path
        self.metadata = OfflineMapMetadata(
            pack_name="AEGIS-PT-EU-Base-Offline",
            region="Portugal / Iberian Peninsula",
            datum="WGS84",
            map_vintage_date="2026-01-01",
            source_attribution="OpenStreetMap / WGS84 Geodetic Base Reference (Static Offline Pack)",
            is_live_hazard_feed=False,
        )
        self._geo_calc = NavigationGeodesyCalculator()
        self._waypoints: dict[str, OfflineWaypoint] = {}
        self._load_initial()

    def _load_initial(self) -> None:
        if self.store_path and self.store_path.exists():
            data = json.loads(self.store_path.read_text(encoding="utf-8"))
            for item in data:
                wp = OfflineWaypoint.model_validate(item)
                self._waypoints[wp.waypoint_id] = wp
        else:
            for wp in DEFAULT_PORTUGAL_WAYPOINTS:
                self._waypoints[wp.waypoint_id] = wp

    def _persist(self) -> None:
        if self.store_path:
            self.store_path.parent.mkdir(parents=True, exist_ok=True)
            self.store_path.write_text(
                json.dumps([w.model_dump(mode="json") for w in self._waypoints.values()], indent=2),
                encoding="utf-8",
            )

    def list_waypoints(self, country: str | None = None) -> list[OfflineWaypoint]:
        if not country:
            return list(self._waypoints.values())
        from edge_runtime.localization.country_profiles import get_country_profile

        prof = get_country_profile(country)
        by_id: dict[str, OfflineWaypoint] = {}
        for item in prof.default_waypoints:
            wp = OfflineWaypoint.model_validate(item)
            by_id[wp.waypoint_id] = wp
        for wid, wp in self._waypoints.items():
            # Include all user-created/GPX waypoints plus waypoints belonging to this country
            if wid.startswith(("WP-USR-", "WP-GPX-")) or wid.startswith(f"WP-{prof.code}-"):
                by_id[wid] = wp
            elif prof.code == "INTL":
                by_id[wid] = wp
        return list(by_id.values())

    def upsert_waypoint(self, wp: OfflineWaypoint) -> OfflineWaypoint:
        self._waypoints[wp.waypoint_id] = wp
        self._persist()
        return wp

    def delete_waypoint(self, waypoint_id: str) -> bool:
        if waypoint_id in self._waypoints:
            del self._waypoints[waypoint_id]
            self._persist()
            return True
        return False

    def to_geojson(self, country: str | None = None) -> dict[str, Any]:
        meta = self.metadata.model_dump()
        if country:
            from edge_runtime.localization.country_profiles import get_country_profile

            prof = get_country_profile(country)
            meta["pack_name"] = f"AEGIS-{prof.code}-10m-SRTM-Offline"
            meta["region"] = f"{prof.flag} {prof.name_en} ({prof.code})"
            meta["source_attribution"] = (
                "Natural Earth 1:10m CC0 Vector GIS + SRTM/ETOPO Offline Shaded-Relief DEM (Zero External Network)"
            )
        wps = self.list_waypoints(country=country)
        return {
            "type": "FeatureCollection",
            "metadata": meta,
            "features": [
                {
                    "type": "Feature",
                    "id": w.waypoint_id,
                    "geometry": {"type": "Point", "coordinates": [w.lon, w.lat]},
                    "properties": {
                        "waypoint_id": w.waypoint_id,
                        "name": w.name,
                        "category": w.category,
                        "elevation_m": w.elevation_m,
                        "datum": w.datum,
                        "utm": self._geo_calc.latlon_to_utm_wgs84(w.lat, w.lon),
                        "notes": w.notes,
                    },
                }
                for w in wps
            ],
        }

    def export_gpx(self) -> str:
        gpx = ET.Element("gpx", version="1.1", creator="AEGIS-M4-Offline")
        meta = ET.SubElement(gpx, "metadata")
        ET.SubElement(meta, "name").text = self.metadata.pack_name
        ET.SubElement(meta, "desc").text = self.metadata.currency_warning
        for w in self._waypoints.values():
            wpt = ET.SubElement(gpx, "wpt", lat=f"{w.lat:.6f}", lon=f"{w.lon:.6f}")
            ET.SubElement(wpt, "name").text = w.name
            ET.SubElement(wpt, "type").text = w.category
            if w.elevation_m is not None:
                ET.SubElement(wpt, "ele").text = f"{w.elevation_m:.1f}"
            if w.notes:
                ET.SubElement(wpt, "desc").text = w.notes
        return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(gpx, encoding="unicode")

    MAX_GPX_XML_CHARS = 5_000_000
    MAX_GPX_WAYPOINTS = 5000

    def import_gpx(self, gpx_xml: str) -> list[OfflineWaypoint]:
        """Parse GPX 1.1 `<wpt>` entries safely (blocks DTD/ENTITY bombs & external entities)."""
        if len(gpx_xml) > self.MAX_GPX_XML_CHARS:
            raise ValueError(f"GPX XML payload exceeds {self.MAX_GPX_XML_CHARS} character safety limit.")
        upper_head = gpx_xml[:65536].upper()
        if "<!DOCTYPE" in upper_head or "<!ENTITY" in upper_head:
            raise ValueError("Unsafe XML DTD/ENTITY declarations are forbidden in GPX imports.")
        root = ET.fromstring(gpx_xml)
        imported: list[OfflineWaypoint] = []
        idx = len(self._waypoints) + 1
        for elem in root.iter():
            if elem.tag.endswith("wpt"):
                if len(imported) >= self.MAX_GPX_WAYPOINTS:
                    break
                lat = float(elem.attrib["lat"])
                lon = float(elem.attrib["lon"])
                name = "Imported Waypoint"
                cat = "custom"
                ele = None
                notes = ""
                for child in elem:
                    tag = child.tag.split("}")[-1]
                    if tag == "name" and child.text:
                        name = child.text.strip()
                    elif tag == "type" and child.text and child.text.strip() in (
                        "shelter", "water", "medical", "evacuation", "hazard", "comms", "rally_point", "custom"
                    ):
                        cat = child.text.strip()
                    elif tag == "ele" and child.text:
                        ele = float(child.text.strip())
                    elif tag == "desc" and child.text:
                        notes = child.text.strip()
                wp = OfflineWaypoint(
                    waypoint_id=f"WP-GPX-{idx:03d}",
                    name=name,
                    category=cat,
                    lat=lat,
                    lon=lon,
                    elevation_m=ele,
                    notes=notes,
                )
                self._waypoints[wp.waypoint_id] = wp
                imported.append(wp)
                idx += 1
        self._persist()
        return imported

    def _resolve_waypoint(self, waypoint_id: str) -> OfflineWaypoint:
        if waypoint_id in self._waypoints:
            return self._waypoints[waypoint_id]
        from edge_runtime.localization.country_profiles import COUNTRY_PROFILES

        for prof in COUNTRY_PROFILES.values():
            for item in prof.default_waypoints:
                if item.get("waypoint_id") == waypoint_id:
                    return OfflineWaypoint.model_validate(item)
        raise KeyError(waypoint_id)

    def compute_route_sheet(self, origin_id: str, dest_id: str) -> dict[str, Any]:
        orig = self._resolve_waypoint(origin_id)
        dest = self._resolve_waypoint(dest_id)
        elev_gain = max(0.0, (dest.elevation_m or 0.0) - (orig.elevation_m or 0.0))
        calc = self._geo_calc.calculate(
            {
                "datum_origin": orig.datum,
                "datum_destination": dest.datum,
                "lat1": orig.lat,
                "lon1": orig.lon,
                "lat2": dest.lat,
                "lon2": dest.lon,
                "elevation_gain_m": elev_gain,
            }
        )
        return {
            "origin": orig.model_dump(mode="json"),
            "destination": dest.model_dump(mode="json"),
            "map_vintage_date": self.metadata.map_vintage_date,
            "currency_warning": self.metadata.currency_warning,
            "geodesy": calc.outputs,
            "warnings": calc.warnings,
        }


class MBTilesReader:
    """Offline SQLite MBTiles vector/raster tile reader (zero external map CDN)."""

    def __init__(self, maps_dir: Path | None = None) -> None:
        self.maps_dir = maps_dir

    def list_mbtiles(self) -> list[dict[str, Any]]:
        if not self.maps_dir or not self.maps_dir.exists():
            return []
        import sqlite3

        out: list[dict[str, Any]] = []
        for p in sorted(self.maps_dir.glob("*.mbtiles")):
            meta: dict[str, str] = {}
            try:
                conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
                for k, v in conn.execute("SELECT name, value FROM metadata").fetchall():
                    meta[str(k)] = str(v)
                conn.close()
            except Exception:
                pass
            out.append({"filename": p.name, "size_mb": round(p.stat().st_size / 1e6, 2), "metadata": meta})
        return out

    def get_tile(self, z: int, x: int, y: int, filename: str | None = None) -> tuple[bytes, str] | None:
        """Fetch raw tile bytes (PNG/JPG/WebP/PBF) using standard XYZ -> TMS Y-flip."""
        if not self.maps_dir or not self.maps_dir.exists():
            return None
        import sqlite3

        base_dir = self.maps_dir.resolve()
        if filename:
            safe_name = Path(filename).name
            if safe_name != filename or ".." in Path(filename).parts:
                return None
            cand_p = (self.maps_dir / safe_name).resolve()
            if not cand_p.is_relative_to(base_dir):
                return None
            candidates = [cand_p]
        else:
            candidates = sorted(self.maps_dir.glob("*.mbtiles"))
        tms_y = (1 << z) - 1 - y
        for p in candidates:
            if not p.exists():
                continue
            try:
                conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
                row = conn.execute(
                    "SELECT tile_data FROM tiles WHERE zoom_level = ? AND tile_column = ? AND tile_row = ?",
                    (z, x, tms_y),
                ).fetchone()
                fmt_row = conn.execute("SELECT value FROM metadata WHERE name = 'format'").fetchone()
                conn.close()
                if row and row[0]:
                    fmt = (fmt_row[0] if fmt_row else "png").lower()
                    mime = {
                        "png": "image/png",
                        "jpg": "image/jpeg",
                        "jpeg": "image/jpeg",
                        "webp": "image/webp",
                        "pbf": "application/x-protobuf",
                    }.get(fmt, "application/octet-stream")
                    return bytes(row[0]), mime
            except Exception:
                continue
        return None


# ==============================================================================
# Native Pure-Python ProtoMaps PMTiles v3 Specification Reader & Archive Builder
# (Zero external C binaries, zero Docker, zero external CDN/network!)
# ==============================================================================

_PMTILES_MAGIC = b"PMTiles\x03"
_PMTILES_HEADER_BYTES = 127
_PMTILES_MIME_BY_TYPE: dict[int, str] = {
    1: "application/vnd.mapbox-vector-tile",
    2: "image/png",
    3: "image/jpeg",
    4: "image/webp",
    5: "image/avif",
}


def _hilbert_rot(n: int, x: int, y: int, rx: int, ry: int) -> tuple[int, int]:
    if ry == 0:
        if rx == 1:
            x = n - 1 - x
            y = n - 1 - y
        x, y = y, x
    return x, y


def zxy_to_pmtiles_id(z: int, x: int, y: int) -> int:
    """Convert standard Web Mercator (z, x, y) to PMTiles v3 pyramidal Hilbert TileID."""
    if z < 0 or z > 26:
        raise ValueError(f"Zoom level {z} out of PMTiles v3 bounds (0..26)")
    n = 1 << z
    if not (0 <= x < n and 0 <= y < n):
        raise ValueError(f"Tile ({x}, {y}) out of bounds for zoom {z}")
    base = ((1 << (2 * z)) - 1) // 3
    if z == 0:
        return 0
    tx, ty = x, y
    d = 0
    s = n >> 1
    while s > 0:
        rx = 1 if (tx & s) > 0 else 0
        ry = 1 if (ty & s) > 0 else 0
        d += s * s * ((3 * rx) ^ ry)
        tx, ty = _hilbert_rot(s, tx, ty, rx, ry)
        s >>= 1
    return base + d


def _encode_uvarint(val: int) -> bytes:
    out = bytearray()
    while val >= 0x80:
        out.append((val & 0x7F) | 0x80)
        val >>= 7
    out.append(val & 0x7F)
    return bytes(out)


def _decode_uvarint(buf: bytes, pos: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while True:
        if pos >= len(buf):
            raise ValueError("Truncated PMTiles varint directory")
        b = buf[pos]
        pos += 1
        result |= (b & 0x7F) << shift
        if (b & 0x80) == 0:
            return result, pos
        shift += 7


def _decompress_pmtiles_buf(raw: bytes, compression: int) -> bytes:
    if compression == 1:  # none
        return raw
    if compression == 2:  # gzip
        return gzip.decompress(raw)
    raise ValueError(f"Unsupported PMTiles compression code: {compression}")


def _deserialize_pmtiles_dir(buf: bytes) -> list[tuple[int, int, int, int]]:
    """Return list of (tile_id, offset, length, run_length) sorted by tile_id."""
    n, pos = _decode_uvarint(buf, 0)
    tile_ids: list[int] = []
    last_id = 0
    for _ in range(n):
        delta, pos = _decode_uvarint(buf, pos)
        last_id += delta
        tile_ids.append(last_id)
    run_lengths: list[int] = []
    for _ in range(n):
        rl, pos = _decode_uvarint(buf, pos)
        run_lengths.append(rl)
    lengths: list[int] = []
    for _ in range(n):
        ln, pos = _decode_uvarint(buf, pos)
        lengths.append(ln)
    offsets: list[int] = []
    for i in range(n):
        raw_off, pos = _decode_uvarint(buf, pos)
        if raw_off == 0 and i > 0:
            offsets.append(offsets[i - 1] + lengths[i - 1])
        else:
            offsets.append(max(0, raw_off - 1))
    return [(tile_ids[i], offsets[i], lengths[i], run_lengths[i]) for i in range(n)]


def build_pmtiles_v3_bytes(
    tiles: dict[tuple[int, int, int], bytes],
    *,
    tile_type: int = 2,  # 1=MVT, 2=PNG, 3=JPEG, 4=WebP
    compress_tiles_gzip: bool = False,
    metadata: dict[str, Any] | None = None,
    bounds_lonlat: tuple[float, float, float, float] = (-9.6, 36.8, -6.1, 42.2),
) -> bytes:
    """Create a valid, spec-compliant ProtoMaps PMTiles v3 single-file archive in pure Python."""
    ordered = sorted((zxy_to_pmtiles_id(z, x, y), z, raw) for (z, x, y), raw in tiles.items())
    zooms = [z for _, z, _ in ordered] or [0]
    min_z, max_z = min(zooms), max(zooms)

    tile_blobs = bytearray()
    entries: list[tuple[int, int, int, int]] = []
    for tid, _, raw in ordered:
        payload = gzip.compress(raw) if compress_tiles_gzip else raw
        off = len(tile_blobs)
        tile_blobs.extend(payload)
        entries.append((tid, off, len(payload), 1))

    # Serialize root directory (LEB128 delta + run_lengths + lengths + offsets)
    dir_raw = bytearray(_encode_uvarint(len(entries)))
    prev_tid = 0
    for tid, _, _, _ in entries:
        dir_raw.extend(_encode_uvarint(tid - prev_tid))
        prev_tid = tid
    for _, _, _, rl in entries:
        dir_raw.extend(_encode_uvarint(rl))
    for _, _, ln, _ in entries:
        dir_raw.extend(_encode_uvarint(ln))
    for i, (_, off, ln, _) in enumerate(entries):
        if i > 0 and off == entries[i - 1][1] + entries[i - 1][2]:
            dir_raw.extend(_encode_uvarint(0))
        else:
            dir_raw.extend(_encode_uvarint(off + 1))

    root_dir_gz = gzip.compress(bytes(dir_raw))
    meta_gz = gzip.compress(json.dumps(metadata or {"name": "AEGIS-M4 Offline PMTiles Pack"}).encode("utf-8"))

    root_off = _PMTILES_HEADER_BYTES
    root_len = len(root_dir_gz)
    meta_off = root_off + root_len
    meta_len = len(meta_gz)
    leaf_off = meta_off + meta_len
    leaf_len = 0
    data_off = leaf_off
    data_len = len(tile_blobs)

    min_lon, min_lat, max_lon, max_lat = bounds_lonlat
    c_lon = (min_lon + max_lon) / 2.0
    c_lat = (min_lat + max_lat) / 2.0

    header = bytearray(_PMTILES_MAGIC)
    header.extend(
        struct.pack(
            "<11Q6B4iB2i",
            root_off,
            root_len,
            meta_off,
            meta_len,
            leaf_off,
            leaf_len,
            data_off,
            data_len,
            len(entries),
            len(entries),
            len(entries),
            1,  # clustered
            2,  # internal_compression = gzip
            2 if compress_tiles_gzip else 1,  # tile_compression
            tile_type,
            min_z,
            max_z,
            int(round(min_lon * 1e7)),
            int(round(min_lat * 1e7)),
            int(round(max_lon * 1e7)),
            int(round(max_lat * 1e7)),
            min_z,
            int(round(c_lon * 1e7)),
            int(round(c_lat * 1e7)),
        )
    )
    assert len(header) == _PMTILES_HEADER_BYTES
    return bytes(header) + root_dir_gz + meta_gz + bytes(tile_blobs)


def _tile_zxy_bbox_wgs84(z: int, x: int, y: int) -> tuple[float, float, float, float]:
    """Return Web Mercator tile bounding box (min_lon, min_lat, max_lon, max_lat) in WGS84 degrees."""
    n = float(1 << max(0, z))
    min_lon = (x / n) * 360.0 - 180.0
    max_lon = ((x + 1) / n) * 360.0 - 180.0
    max_lat = math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * y / n))))
    min_lat = math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * (y + 1) / n))))
    return (min_lon, min_lat, max_lon, max_lat)


class PMTilesReader:
    """Pure-Python offline ProtoMaps `.pmtiles` v3 single-file & multi-region vector/raster reader."""

    _MAX_LEAF_CACHE = 512

    def __init__(self, maps_dir: Path | None = None) -> None:
        self.maps_dir = maps_dir
        self._lock = threading.Lock()
        # filename -> (mtime_ns, size_bytes, hdr, root_entries, metadata)
        self._archive_cache: dict[
            str,
            tuple[int, int, dict[str, Any], list[tuple[int, int, int, int]], dict[str, Any]],
        ] = {}
        # (filename, mtime_ns, dir_off, dir_len) -> leaf_entries
        self._leaf_cache: OrderedDict[
            tuple[str, int, int, int],
            list[tuple[int, int, int, int]],
        ] = OrderedDict()

    @staticmethod
    def parse_header(header_bytes: bytes) -> dict[str, Any]:
        if len(header_bytes) < _PMTILES_HEADER_BYTES or header_bytes[:8] != _PMTILES_MAGIC:
            raise ValueError("Invalid PMTiles v3 header magic")
        vals = struct.unpack("<11Q6B4iB2i", header_bytes[8:_PMTILES_HEADER_BYTES])
        return {
            "root_dir_offset": vals[0],
            "root_dir_bytes": vals[1],
            "json_metadata_offset": vals[2],
            "json_metadata_bytes": vals[3],
            "leaf_dirs_offset": vals[4],
            "leaf_dirs_bytes": vals[5],
            "tile_data_offset": vals[6],
            "tile_data_bytes": vals[7],
            "addressed_tiles_count": vals[8],
            "tile_entries_count": vals[9],
            "tile_contents_count": vals[10],
            "clustered": bool(vals[11]),
            "internal_compression": vals[12],
            "tile_compression": vals[13],
            "tile_type": vals[14],
            "min_zoom": vals[15],
            "max_zoom": vals[16],
            "bounds": [vals[17] / 1e7, vals[18] / 1e7, vals[19] / 1e7, vals[20] / 1e7],
            "center": [vals[22] / 1e7, vals[23] / 1e7, vals[21]],
        }

    def _get_cached_archive(
        self, p: Path
    ) -> tuple[int, int, dict[str, Any], list[tuple[int, int, int, int]], dict[str, Any]] | None:
        try:
            st = p.stat()
        except OSError:
            return None
        mtime_ns = st.st_mtime_ns
        size_b = st.st_size
        with self._lock:
            cached = self._archive_cache.get(p.name)
            if cached and cached[0] == mtime_ns and cached[1] == size_b:
                return cached

        try:
            with p.open("rb") as f:
                hdr = self.parse_header(f.read(_PMTILES_HEADER_BYTES))
                meta: dict[str, Any] = {}
                if hdr["json_metadata_bytes"] > 0:
                    f.seek(hdr["json_metadata_offset"])
                    raw_m = _decompress_pmtiles_buf(f.read(hdr["json_metadata_bytes"]), hdr["internal_compression"])
                    meta = json.loads(raw_m.decode("utf-8", errors="replace"))
                f.seek(hdr["root_dir_offset"])
                root_buf = _decompress_pmtiles_buf(f.read(hdr["root_dir_bytes"]), hdr["internal_compression"])
                root_entries = _deserialize_pmtiles_dir(root_buf)
        except Exception:
            return None

        record = (mtime_ns, size_b, hdr, root_entries, meta)
        with self._lock:
            self._archive_cache[p.name] = record
        return record

    def _get_cached_leaf(
        self, f: Any, fname: str, mtime_ns: int, hdr: dict[str, Any], dir_off: int, dir_len: int
    ) -> list[tuple[int, int, int, int]]:
        key = (fname, mtime_ns, dir_off, dir_len)
        with self._lock:
            hit = self._leaf_cache.get(key)
            if hit is not None:
                self._leaf_cache.move_to_end(key)
                return hit
        f.seek(dir_off)
        dir_buf = _decompress_pmtiles_buf(f.read(dir_len), hdr["internal_compression"])
        entries = _deserialize_pmtiles_dir(dir_buf)
        with self._lock:
            self._leaf_cache[key] = entries
            self._leaf_cache.move_to_end(key)
            while len(self._leaf_cache) > self._MAX_LEAF_CACHE:
                self._leaf_cache.popitem(last=False)
        return entries

    def list_pmtiles(self) -> list[dict[str, Any]]:
        if not self.maps_dir or not self.maps_dir.exists():
            return []
        out: list[dict[str, Any]] = []
        for p in sorted(self.maps_dir.glob("*.pmtiles")):
            rec = self._get_cached_archive(p)
            if rec is None:
                continue
            _, size_b, hdr, _, meta = rec
            out.append(
                {
                    "filename": p.name,
                    "format": "pmtiles_v3",
                    "size_mb": round(size_b / 1e6, 3),
                    "min_zoom": hdr["min_zoom"],
                    "max_zoom": hdr["max_zoom"],
                    "bounds": hdr["bounds"],
                    "center": hdr["center"],
                    "tiles_count": hdr["addressed_tiles_count"],
                    "tile_type": hdr["tile_type"],
                    "mime_type": _PMTILES_MIME_BY_TYPE.get(hdr["tile_type"], "application/octet-stream"),
                    "metadata": meta,
                }
            )
        out.sort(key=lambda d: (-int(d["max_zoom"]), float(d["size_mb"])))
        return out

    @staticmethod
    def _find_entry(entries: list[tuple[int, int, int, int]], target_id: int) -> tuple[int, int, int, int] | None:
        # Binary search greatest entry with tile_id <= target_id
        lo, hi = 0, len(entries) - 1
        cand_idx = -1
        while lo <= hi:
            mid = (lo + hi) >> 1
            if entries[mid][0] <= target_id:
                cand_idx = mid
                lo = mid + 1
            else:
                hi = mid - 1
        if cand_idx < 0:
            return None
        tid, off, ln, rl = entries[cand_idx]
        if rl == 0:
            return (tid, off, ln, 0)  # leaf directory candidate
        if target_id < tid + rl:
            return (tid, off, ln, rl)
        return None

    @staticmethod
    def _bounds_intersect(bounds: list[float], tile_bbox: tuple[float, float, float, float]) -> bool:
        if len(bounds) != 4:
            return True
        b_min_lon, b_min_lat, b_max_lon, b_max_lat = bounds
        if b_max_lon <= b_min_lon or b_max_lat <= b_min_lat:
            return True
        t_min_lon, t_min_lat, t_max_lon, t_max_lat = tile_bbox
        return not (
            t_max_lon < b_min_lon
            or t_min_lon > b_max_lon
            or t_max_lat < b_min_lat
            or t_min_lat > b_max_lat
        )

    @staticmethod
    def _tile_coverage_ratio(bounds: list[float], tile_bbox: tuple[float, float, float, float]) -> float:
        """Fraction [0.0, 1.0] of tile_bbox area covered by archive bounds (prevents city extracts clipping macro tiles)."""
        if len(bounds) != 4:
            return 1.0
        b_min_lon, b_min_lat, b_max_lon, b_max_lat = bounds
        if b_max_lon <= b_min_lon or b_max_lat <= b_min_lat:
            return 1.0
        t_min_lon, t_min_lat, t_max_lon, t_max_lat = tile_bbox
        tile_area = max(1e-12, (t_max_lon - t_min_lon) * (t_max_lat - t_min_lat))
        ix_w = max(0.0, min(b_max_lon, t_max_lon) - max(b_min_lon, t_min_lon))
        ix_h = max(0.0, min(b_max_lat, t_max_lat) - max(b_min_lat, t_min_lat))
        if ix_w <= 0.0 or ix_h <= 0.0:
            return 0.0
        return min(1.0, (ix_w * ix_h) / tile_area)

    def get_tile_fast(
        self,
        z: int,
        x: int,
        y: int,
        filename: str | None = None,
        allow_gzip_passthrough: bool = False,
        only_vector: bool = False,
        min_archive_max_zoom: int | None = None,
        max_archive_max_zoom: int | None = None,
    ) -> tuple[bytes, str, bool] | None:
        """Fast multi-region PMTiles lookup returning (payload_bytes, mime_type, is_gzipped)."""
        if not self.maps_dir or not self.maps_dir.exists():
            return None
        try:
            target_id = zxy_to_pmtiles_id(z, x, y)
            tile_bbox = _tile_zxy_bbox_wgs84(z, x, y)
        except ValueError:
            return None

        base_dir = self.maps_dir.resolve()
        if filename:
            safe_name = Path(filename).name
            if safe_name != filename or ".." in Path(filename).parts:
                return None
            cand_p = (self.maps_dir / safe_name).resolve()
            if not cand_p.is_relative_to(base_dir):
                return None
            raw_paths = [cand_p]
        else:
            raw_paths = list(self.maps_dir.glob("*.pmtiles"))
        loaded: list[tuple[float, Path, int, int, dict[str, Any], list[tuple[int, int, int, int]]]] = []
        for p in raw_paths:
            if not p.exists():
                continue
            rec = self._get_cached_archive(p)
            if rec is None:
                continue
            mtime_ns, size_b, hdr, root_entries, _ = rec
            if only_vector and hdr["tile_type"] != 1:
                continue
            hdr_max_z = int(hdr["max_zoom"])
            if min_archive_max_zoom is not None and hdr_max_z < min_archive_max_zoom:
                continue
            if max_archive_max_zoom is not None and hdr_max_z > max_archive_max_zoom:
                continue
            if not (hdr["min_zoom"] <= z <= hdr_max_z):
                continue
            if not self._bounds_intersect(hdr["bounds"], tile_bbox):
                continue
            cov = self._tile_coverage_ratio(hdr["bounds"], tile_bbox)
            loaded.append((cov, p, mtime_ns, size_b, hdr, root_entries))

        # Prioritize archives covering the full tile bbox first (so tiny metro extracts never clip macro country tiles),
        # then highest max_zoom detail, then specific regional pack size.
        loaded.sort(key=lambda item: (-round(item[0], 2), -int(item[4]["max_zoom"]), int(item[3])))

        for _, p, mtime_ns, _, hdr, root_entries in loaded:
            try:
                hit = self._find_entry(root_entries, target_id)
                if hit is None:
                    continue
                _, off, ln, rl = hit
                with p.open("rb") as f:
                    for _depth in range(5):
                        if rl > 0:
                            f.seek(hdr["tile_data_offset"] + off)
                            tile_raw = f.read(ln)
                            mime = _PMTILES_MIME_BY_TYPE.get(hdr["tile_type"], "application/octet-stream")
                            if hdr["tile_compression"] == 2:
                                if allow_gzip_passthrough:
                                    return tile_raw, mime, True
                                tile_raw = gzip.decompress(tile_raw)
                            return tile_raw, mime, False
                        dir_off = hdr["leaf_dirs_offset"] + off
                        leaf_entries = self._get_cached_leaf(f, p.name, mtime_ns, hdr, dir_off, ln)
                        leaf_hit = self._find_entry(leaf_entries, target_id)
                        if leaf_hit is None:
                            break
                        _, off, ln, rl = leaf_hit
            except Exception:
                continue
        return None

    def get_tile(self, z: int, x: int, y: int, filename: str | None = None) -> tuple[bytes, str] | None:
        """Read tile (z, x, y) directly from local `.pmtiles` v3 file (handles root + nested leaf directories)."""
        res = self.get_tile_fast(z, x, y, filename=filename, allow_gzip_passthrough=False)
        if res is None:
            return None
        raw, mime, _ = res
        return raw, mime
