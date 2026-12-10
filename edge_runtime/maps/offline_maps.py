"""Domain 15 — Fully Offline Mapping, GPX 1.1 Import/Export, GeoJSON & Printable Route Sheets."""

from __future__ import annotations

import json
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

    def list_waypoints(self) -> list[OfflineWaypoint]:
        return list(self._waypoints.values())

    def upsert_waypoint(self, wp: OfflineWaypoint) -> OfflineWaypoint:
        self._waypoints[wp.waypoint_id] = wp
        self._persist()
        return wp

    def to_geojson(self) -> dict[str, Any]:
        return {
            "type": "FeatureCollection",
            "metadata": self.metadata.model_dump(),
            "features": [
                {
                    "type": "Feature",
                    "id": w.waypoint_id,
                    "geometry": {"type": "Point", "coordinates": [w.lon, w.lat]},
                    "properties": {
                        "name": w.name,
                        "category": w.category,
                        "elevation_m": w.elevation_m,
                        "datum": w.datum,
                        "utm": self._geo_calc.latlon_to_utm_wgs84(w.lat, w.lon),
                        "notes": w.notes,
                    },
                }
                for w in self._waypoints.values()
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

    def import_gpx(self, gpx_xml: str) -> list[OfflineWaypoint]:
        """Parse GPX 1.1 `<wpt>` entries safely (disables external entities via stdlib ElementTree)."""
        root = ET.fromstring(gpx_xml)
        imported: list[OfflineWaypoint] = []
        idx = len(self._waypoints) + 1
        for elem in root.iter():
            if elem.tag.endswith("wpt"):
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

    def compute_route_sheet(self, origin_id: str, dest_id: str) -> dict[str, Any]:
        orig = self._waypoints[origin_id]
        dest = self._waypoints[dest_id]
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

        candidates = [self.maps_dir / filename] if filename else sorted(self.maps_dir.glob("*.mbtiles"))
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
