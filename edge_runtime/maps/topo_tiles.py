"""Offline 3D Shaded-Relief Hypsometric Topographic Tile & Elevation Profile Engine.

Renders seamless 256x256 Web-Mercator (EPSG:3857) PNG terrain tiles, contour lines,
point elevations, and multi-point route cross-sections 100% offline from
`dist/maps/aegis_dem_tiles.sqlite` (zero external network / zero map CDN).
"""

from __future__ import annotations

import functools
import io
import math
import sqlite3
import zlib
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image


def _latlon_to_global_px(lat: float, lon: float, z: int) -> tuple[float, float]:
    lat_c = max(-85.05112878, min(85.05112878, float(lat)))
    lon_c = ((float(lon) + 180.0) % 360.0) - 180.0
    scale = 256.0 * (1 << z)
    px = (lon_c + 180.0) / 360.0 * scale
    lat_rad = math.radians(lat_c)
    py = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * scale
    return px, py


def _tile_center_lat(z: int, y: int) -> float:
    n = math.pi - 2.0 * math.pi * (y + 0.5) / (1 << z)
    return math.degrees(math.atan(math.sinh(n)))


# Color ramps: (elevation_m, R, G, B)
_TOPO_LAND_STOPS = np.array(
    [
        [0.0, 168.0, 206.0, 156.0],
        [80.0, 185.0, 216.0, 162.0],
        [220.0, 214.0, 226.0, 172.0],
        [480.0, 234.0, 220.0, 168.0],
        [850.0, 224.0, 194.0, 146.0],
        [1350.0, 204.0, 166.0, 126.0],
        [1950.0, 184.0, 152.0, 128.0],
        [2700.0, 210.0, 206.0, 204.0],
        [4200.0, 246.0, 248.0, 252.0],
    ],
    dtype=np.float32,
)

_TOPO_SEA_STOPS = np.array(
    [
        [-6500.0, 126.0, 168.0, 206.0],
        [-3000.0, 148.0, 188.0, 222.0],
        [-800.0, 170.0, 206.0, 235.0],
        [-120.0, 190.0, 221.0, 244.0],
        [-1.0, 204.0, 230.0, 248.0],
    ],
    dtype=np.float32,
)

_PHYSICAL_LAND_STOPS = np.array(
    [
        [0.0, 94.0, 152.0, 98.0],
        [150.0, 122.0, 168.0, 104.0],
        [450.0, 168.0, 182.0, 118.0],
        [950.0, 192.0, 168.0, 120.0],
        [1650.0, 168.0, 142.0, 112.0],
        [2500.0, 186.0, 182.0, 180.0],
        [3800.0, 244.0, 246.0, 250.0],
    ],
    dtype=np.float32,
)

_PHYSICAL_SEA_STOPS = np.array(
    [
        [-6500.0, 34.0, 76.0, 122.0],
        [-2500.0, 48.0, 98.0, 148.0],
        [-400.0, 70.0, 128.0, 174.0],
        [-1.0, 92.0, 150.0, 192.0],
    ],
    dtype=np.float32,
)

_TACTICAL_LAND_STOPS = np.array(
    [
        [0.0, 30.0, 42.0, 38.0],
        [250.0, 40.0, 52.0, 46.0],
        [750.0, 56.0, 62.0, 52.0],
        [1500.0, 76.0, 74.0, 64.0],
        [2600.0, 108.0, 106.0, 104.0],
        [4000.0, 156.0, 160.0, 168.0],
    ],
    dtype=np.float32,
)

_TACTICAL_SEA_STOPS = np.array(
    [
        [-6500.0, 11.0, 20.0, 34.0],
        [-1500.0, 15.0, 27.0, 44.0],
        [-1.0, 20.0, 35.0, 56.0],
    ],
    dtype=np.float32,
)


def _interp_color_ramp(elev: np.ndarray, stops: np.ndarray) -> np.ndarray:
    xs = stops[:, 0]
    r = np.interp(elev, xs, stops[:, 1])
    g = np.interp(elev, xs, stops[:, 2])
    b = np.interp(elev, xs, stops[:, 3])
    return np.stack([r, g, b], axis=-1).astype(np.float32)


class OfflineTopoTileEngine:
    """Air-gapped multi-resolution DEM shaded-relief rasterizer & elevation profiler."""

    def __init__(self, dem_db_path: Path | None = None) -> None:
        self.dem_db_path = dem_db_path
        self._available = bool(dem_db_path and dem_db_path.exists())

    @property
    def is_available(self) -> bool:
        return bool(self.dem_db_path and self.dem_db_path.exists())

    @functools.lru_cache(maxsize=512)
    def _read_raw_dem_tile(self, z: int, x: int, y: int) -> np.ndarray | None:
        if not self.is_available or self.dem_db_path is None:
            return None
        n = 1 << z
        wx = x % n
        if y < 0 or y >= n:
            return None
        try:
            conn = sqlite3.connect(f"file:{self.dem_db_path}?mode=ro", uri=True)
            row = conn.execute(
                "SELECT delta_zlib FROM dem_tiles WHERE z = ? AND x = ? AND y = ?",
                (z, wx, y),
            ).fetchone()
            conn.close()
            if not row or not row[0]:
                return None
            raw = zlib.decompress(row[0])
            delta = np.frombuffer(raw, dtype="<i2").reshape((256, 256)).astype(np.int32)
            elev = np.cumsum(delta, axis=1).astype(np.float32)
            return elev
        except Exception:
            return None

    def _resolve_best_ancestor(self, z: int, x: int, y: int) -> tuple[int, int, int] | None:
        max_check = min(z, 9)
        for cand_z in range(max_check, 1, -1):
            shift = z - cand_z
            cx = x >> shift if shift >= 0 else x
            cy = y >> shift if shift >= 0 else y
            if self._read_raw_dem_tile(cand_z, cx, cy) is not None:
                return (cand_z, cx, cy)
        return None

    def _extract_padded_elevation_grid(self, z: int, x: int, y: int) -> tuple[np.ndarray, int]:
        """Return a (258, 258) float32 meter elevation grid (1-px border for seamless gradients/contours)."""
        if z <= 3:
            raw = self._read_raw_dem_tile(z, x, y)
            if raw is not None:
                padded = np.pad(raw, 1, mode="edge")
                return padded, z

        anc = self._resolve_best_ancestor(z, x, y)
        if anc is None:
            return np.zeros((258, 258), dtype=np.float32), 0

        az, ax, ay = anc
        if az == z:
            center = self._read_raw_dem_tile(z, x, y)
            assert center is not None
            out = np.pad(center, 1, mode="edge")
            left = self._read_raw_dem_tile(z, x - 1, y)
            right = self._read_raw_dem_tile(z, x + 1, y)
            top = self._read_raw_dem_tile(z, x, y - 1)
            bot = self._read_raw_dem_tile(z, x, y + 1)
            if left is not None:
                out[1:-1, 0] = left[:, -1]
            if right is not None:
                out[1:-1, -1] = right[:, 0]
            if top is not None:
                out[0, 1:-1] = top[-1, :]
            if bot is not None:
                out[-1, 1:-1] = bot[0, :]
            return out, az

        # Assemble 3x3 ancestor neighborhood so bicubic upsampling across ancestor tile edges has zero seams!
        mosaic = np.zeros((768, 768), dtype=np.float32)
        center_tile = self._read_raw_dem_tile(az, ax, ay)
        assert center_tile is not None
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                nb = self._read_raw_dem_tile(az, ax + dx, ay + dy)
                if nb is None:
                    nb = center_tile
                mosaic[(dy + 1) * 256 : (dy + 2) * 256, (dx + 1) * 256 : (dx + 2) * 256] = nb

        scale = 1 << (z - az)
        sub_size = 256.0 / scale
        rel_x = x - (ax << (z - az))
        rel_y = y - (ay << (z - az))

        # Target 258x258 covers [-1, 257] in target-tile pixel coords
        pad_src = sub_size / 256.0
        x0 = 256.0 + rel_x * sub_size - pad_src
        y0 = 256.0 + rel_y * sub_size - pad_src
        x1 = x0 + sub_size + 2.0 * pad_src
        y1 = y0 + sub_size + 2.0 * pad_src

        pil_f = Image.fromarray(mosaic, mode="F")
        cropped = pil_f.transform(
            (258, 258),
            Image.Transform.EXTENT,
            (x0, y0, x1, y1),
            resample=Image.Resampling.BICUBIC,
        )
        return np.asarray(cropped, dtype=np.float32), az

    @functools.lru_cache(maxsize=1024)
    def render_tile_png(self, style: str, z: int, x: int, y: int) -> bytes:
        style_key = style if style in ("topo", "physical", "tactical") else "topo"
        z_clamped = max(1, min(16, int(z)))
        n = 1 << z_clamped
        wx = int(x) % n
        wy = max(0, min(n - 1, int(y)))

        elev_pad, _ = self._extract_padded_elevation_grid(z_clamped, wx, wy)
        elev = elev_pad[1:-1, 1:-1]

        lat_c = _tile_center_lat(z_clamped, wy)
        mpp = max(5.0, (156543.03 * math.cos(math.radians(lat_c))) / (1 << z_clamped))
        # Subtle vertical exaggeration at regional zooms so plains & foothills read naturally in 3D
        z_exag = 2.6 if z_clamped <= 5 else (1.9 if z_clamped <= 8 else 1.35)

        land_pad = np.maximum(elev_pad, 0.0)
        dz_dy = (land_pad[2:, 1:-1] - land_pad[:-2, 1:-1]) / (2.0 * mpp) * z_exag
        dz_dx = (land_pad[1:-1, 2:] - land_pad[1:-1, :-2]) / (2.0 * mpp) * z_exag

        slope = np.arctan(np.hypot(dz_dx, dz_dy))
        aspect = np.arctan2(-dz_dx, dz_dy)  # azimuth clockwise from North

        # Primary NW sun (315 deg, alt 44 deg) + soft WSW cross-light (255 deg, alt 55 deg)
        alt1 = math.radians(44.0)
        az1 = math.radians(315.0)
        shade1 = math.sin(alt1) * np.cos(slope) + math.cos(alt1) * np.sin(slope) * np.cos(az1 - aspect)

        alt2 = math.radians(55.0)
        az2 = math.radians(255.0)
        shade2 = math.sin(alt2) * np.cos(slope) + math.cos(alt2) * np.sin(slope) * np.cos(az2 - aspect)

        shade = np.clip(0.72 * shade1 + 0.28 * shade2, 0.0, 1.0)
        neutral = 0.72 * math.sin(alt1) + 0.28 * math.sin(alt2)

        if style_key == "physical":
            land_rgb = _interp_color_ramp(elev, _PHYSICAL_LAND_STOPS)
            sea_rgb = _interp_color_ramp(elev, _PHYSICAL_SEA_STOPS)
        elif style_key == "tactical":
            land_rgb = _interp_color_ramp(elev, _TACTICAL_LAND_STOPS)
            sea_rgb = _interp_color_ramp(elev, _TACTICAL_SEA_STOPS)
        else:
            land_rgb = _interp_color_ramp(elev, _TOPO_LAND_STOPS)
            sea_rgb = _interp_color_ramp(elev, _TOPO_SEA_STOPS)

        is_land = elev >= 0.5
        rgb = np.where(is_land[..., None], land_rgb, sea_rgb)

        # Apply relief lighting & slope shading on land
        light_factor = 1.0 + (shade - neutral) * (0.95 if style_key != "tactical" else 1.25) - 0.14 * np.sin(slope)
        light_factor = np.clip(light_factor, 0.48, 1.32)
        rgb = np.where(is_land[..., None], rgb * light_factor[..., None], rgb)

        # Subtle bathymetric hillshade under oceans
        sea_dy = (elev_pad[2:, 1:-1] - elev_pad[:-2, 1:-1]) / (2.0 * max(mpp, 400.0))
        sea_dx = (elev_pad[1:-1, 2:] - elev_pad[1:-1, :-2]) / (2.0 * max(mpp, 400.0))
        sea_relief = np.clip(1.0 + (-0.08 * sea_dx - 0.08 * sea_dy), 0.90, 1.10)
        rgb = np.where(~is_land[..., None], rgb * sea_relief[..., None], rgb)

        # Topographic contour lines for z >= 6
        if z_clamped >= 6:
            if z_clamped <= 7:
                minor_step, major_step = 200.0, 1000.0
            elif z_clamped <= 9:
                minor_step, major_step = 100.0, 500.0
            elif z_clamped <= 11:
                minor_step, major_step = 50.0, 250.0
            else:
                minor_step, major_step = 25.0, 100.0

            pos_pad = np.where(elev_pad >= 2.0, elev_pad, -99999.0)
            q_min = np.floor(pos_pad / minor_step)
            c_min = (
                (q_min[1:-1, 1:-1] != q_min[1:-1, 2:])
                | (q_min[1:-1, 1:-1] != q_min[2:, 1:-1])
            ) & (elev >= minor_step * 0.5)

            q_maj = np.floor(pos_pad / major_step)
            c_maj = (
                (q_maj[1:-1, 1:-1] != q_maj[1:-1, 2:])
                | (q_maj[1:-1, 1:-1] != q_maj[2:, 1:-1])
                | (q_maj[1:-1, 1:-1] != q_maj[1:-1, :-2])
                | (q_maj[1:-1, 1:-1] != q_maj[:-2, 1:-1])
            ) & (elev >= major_step * 0.5)

            if style_key == "tactical":
                min_col = np.array([78.0, 146.0, 168.0], dtype=np.float32)
                maj_col = np.array([218.0, 168.0, 84.0], dtype=np.float32)
                min_a, maj_a = 0.24, 0.50
            elif style_key == "physical":
                min_col = np.array([82.0, 66.0, 48.0], dtype=np.float32)
                maj_col = np.array([62.0, 46.0, 32.0], dtype=np.float32)
                min_a, maj_a = 0.14, 0.30
            else:
                min_col = np.array([138.0, 104.0, 74.0], dtype=np.float32)
                maj_col = np.array([112.0, 76.0, 48.0], dtype=np.float32)
                min_a, maj_a = 0.24, 0.48

            rgb = np.where(c_min[..., None], rgb * (1.0 - min_a) + min_col * min_a, rgb)
            rgb = np.where(c_maj[..., None], rgb * (1.0 - maj_a) + maj_col * maj_a, rgb)

        out_u8 = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
        buf = io.BytesIO()
        Image.fromarray(out_u8, mode="RGB").save(buf, format="PNG", compress_level=3)
        return buf.getvalue()

    def sample_elevation(self, lat: float, lon: float) -> float:
        """Sample bilinear elevation in meters at any WGS84 (lat, lon) strictly offline."""
        if not self.is_available:
            return 0.0
        for cand_z in (9, 8, 7, 6, 5, 4, 3):
            gx, gy = _latlon_to_global_px(lat, lon, cand_z)
            tx, ty = int(gx // 256.0), int(gy // 256.0)
            tile = self._read_raw_dem_tile(cand_z, tx, ty)
            if tile is not None:
                lx = gx - tx * 256.0
                ly = gy - ty * 256.0
                x0 = max(0, min(255, int(math.floor(lx))))
                y0 = max(0, min(255, int(math.floor(ly))))
                x1 = min(255, x0 + 1)
                y1 = min(255, y0 + 1)
                fx = lx - x0
                fy = ly - y0
                v00 = float(tile[y0, x0])
                v10 = float(tile[y0, x1])
                v01 = float(tile[y1, x0])
                v11 = float(tile[y1, x1])
                val = (1 - fx) * (1 - fy) * v00 + fx * (1 - fy) * v10 + (1 - fx) * fy * v01 + fx * fy * v11
                return round(val, 1)
        return 0.0

    def compute_elevation_profile(self, coordinates: list[list[float]], samples: int = 72) -> dict[str, Any]:
        """Compute a real terrain cross-section profile along a list of [lat, lon] points."""
        if len(coordinates) < 2:
            return {"samples": [], "total_distance_km": 0.0, "ascent_m": 0.0, "descent_m": 0.0}

        def _haversine_km(la1: float, lo1: float, la2: float, lo2: float) -> float:
            r = 6371.0088
            p1, p2 = math.radians(la1), math.radians(la2)
            dp = math.radians(la2 - la1)
            dl = math.radians(lo2 - lo1)
            a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
            return 2 * r * math.asin(min(1.0, math.sqrt(a)))

        seg_dists = []
        cum = [0.0]
        for i in range(len(coordinates) - 1):
            d = _haversine_km(coordinates[i][0], coordinates[i][1], coordinates[i + 1][0], coordinates[i + 1][1])
            seg_dists.append(d)
            cum.append(cum[-1] + d)
        total_km = cum[-1]
        n_pts = max(8, min(160, int(samples)))

        profile_pts = []
        for idx in range(n_pts):
            target_d = (total_km * idx / (n_pts - 1)) if total_km > 0 else 0.0
            seg_idx = 0
            while seg_idx < len(seg_dists) - 1 and cum[seg_idx + 1] < target_d:
                seg_idx += 1
            seg_len = seg_dists[seg_idx]
            frac = ((target_d - cum[seg_idx]) / seg_len) if seg_len > 1e-9 else 0.0
            frac = max(0.0, min(1.0, frac))
            la = coordinates[seg_idx][0] + frac * (coordinates[seg_idx + 1][0] - coordinates[seg_idx][0])
            lo = coordinates[seg_idx][1] + frac * (coordinates[seg_idx + 1][1] - coordinates[seg_idx][1])
            el = max(0.0, self.sample_elevation(la, lo))
            profile_pts.append({"distance_km": round(target_d, 2), "lat": round(la, 5), "lon": round(lo, 5), "elevation_m": round(el, 1)})

        ascent = 0.0
        descent = 0.0
        for i in range(1, len(profile_pts)):
            diff = profile_pts[i]["elevation_m"] - profile_pts[i - 1]["elevation_m"]
            if diff > 0:
                ascent += diff
            else:
                descent += abs(diff)

        elevs = [p["elevation_m"] for p in profile_pts]
        # Naismith's Rule: 5 km/h horizontal + 1 hour per 600 m ascent
        foot_hours = (total_km / 4.8) + (ascent / 600.0)
        water_liters = round(max(0.5, foot_hours * 0.65), 1)
        return {
            "total_distance_km": round(total_km, 2),
            "min_elevation_m": round(min(elevs), 1),
            "max_elevation_m": round(max(elevs), 1),
            "ascent_m": round(ascent, 0),
            "descent_m": round(descent, 0),
            "estimated_foot_hours": round(foot_hours, 2),
            "recommended_water_liters": water_liters,
            "samples": profile_pts,
        }
