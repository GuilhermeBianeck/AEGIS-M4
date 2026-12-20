"""Domain 15 & 02 — Pure-Python MVT Street-Graph A* Turn-by-Turn Router & Upgradient Well Watershed Profiler.

Solves Scenarios #033, #085, #095, and #100:
  1. Decodes ProtoMaps `.pmtiles` Mapbox Vector Tiles (MVT Protobuf) `roads` / `transportation` layers
     100% offline in pure Python (zero external dependencies) to build a real OpenStreetMap street graph,
     routing around user-defined blocked bridges / flood zones via A* with SRTM slope penalties and
     generating turn-by-turn street maneuvers. Falls back gracefully (Law 8) to a 2D SRTM terrain mesh
     when no `.pmtiles` street tile covers a wilderness area.
  2. Profiles upslope (upgradient) watershed catchment directions & 30m downhill latrine setbacks for
     household dug wells using SRTM elevation gradients + local MVT industrial/road vector features,
     while enforcing Law-10 physical reagent/sensor boundaries for dissolved arsenic, nitrates & CO ppm.
"""

from __future__ import annotations

import heapq
import math
import struct
from typing import Any

from edge_runtime.maps.offline_maps import PMTilesReader
from edge_runtime.maps.topo_tiles import OfflineTopoTileEngine


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371008.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def _initial_bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


def _cardinal_8(deg: float) -> str:
    dirs = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
    return dirs[int(((deg + 22.5) % 360.0) // 45.0)]


def _latlon_to_tile_xy(lat: float, lon: float, z: int) -> tuple[int, int]:
    n = 1 << z
    xt = int((lon + 180.0) / 360.0 * n)
    lat_r = math.radians(max(-85.0511, min(85.0511, lat)))
    yt = int((1.0 - math.asinh(math.tan(lat_r)) / math.pi) / 2.0 * n)
    return max(0, min(n - 1, xt)), max(0, min(n - 1, yt))


def _tile_local_to_latlon(z: int, x: int, y: int, px: int, py: int, extent: int = 4096) -> tuple[float, float]:
    n = float(1 << z)
    lon = ((x + (px / float(extent))) / n) * 360.0 - 180.0
    merc_y = math.pi * (1.0 - 2.0 * (y + (py / float(extent))) / n)
    lat = math.degrees(math.atan(math.sinh(merc_y)))
    return round(lat, 6), round(lon, 6)


# ==============================================================================
# Pure-Python Mapbox Vector Tile (MVT v2.1 Protobuf) Minimal Reader
# ==============================================================================

def _read_varint(buf: bytes, pos: int) -> tuple[int, int]:
    res = 0
    shift = 0
    n = len(buf)
    while pos < n:
        b = buf[pos]
        pos += 1
        res |= (b & 0x7F) << shift
        if not (b & 0x80):
            return res, pos
        shift += 7
    return res, pos


def _zigzag_decode(v: int) -> int:
    return (v >> 1) ^ -(v & 1)


def _iter_pb_fields(buf: bytes, start: int = 0, end: int | None = None):
    pos = start
    lim = len(buf) if end is None else end
    while pos < lim:
        tag, pos = _read_varint(buf, pos)
        field_num = tag >> 3
        wire_type = tag & 0x07
        if wire_type == 0:  # varint
            val, pos = _read_varint(buf, pos)
            yield field_num, wire_type, val
        elif wire_type == 1:  # 64-bit
            yield field_num, wire_type, buf[pos : pos + 8]
            pos += 8
        elif wire_type == 2:  # length-delimited
            ln, pos = _read_varint(buf, pos)
            yield field_num, wire_type, (pos, pos + ln)
            pos += ln
        elif wire_type == 5:  # 32-bit
            yield field_num, wire_type, buf[pos : pos + 4]
            pos += 4
        else:
            break


def _decode_mvt_value(buf: bytes, start: int, end: int) -> Any:
    for fnum, wtype, val in _iter_pb_fields(buf, start, end):
        if fnum == 1 and wtype == 2:  # string_value
            s, e = val
            return buf[s:e].decode("utf-8", errors="replace")
        if fnum == 2 and wtype == 5:  # float_value
            return struct.unpack("<f", val)[0]
        if fnum == 3 and wtype == 1:  # double_value
            return struct.unpack("<d", val)[0]
        if fnum in (4, 5) and wtype == 0:  # int64 / uint64
            return val
        if fnum == 6 and wtype == 0:  # sint64
            return _zigzag_decode(val)
        if fnum == 7 and wtype == 0:  # bool
            return bool(val)
    return None


def _decode_packed_uints(buf: bytes, start: int, end: int) -> list[int]:
    out: list[int] = []
    pos = start
    while pos < end:
        v, pos = _read_varint(buf, pos)
        out.append(v)
    return out


def _decode_mvt_linestrings(cmd_ints: list[int]) -> list[list[tuple[int, int]]]:
    lines: list[list[tuple[int, int]]] = []
    cur: list[tuple[int, int]] = []
    cx, cy = 0, 0
    i = 0
    n = len(cmd_ints)
    while i < n:
        cmd_hdr = cmd_ints[i]
        i += 1
        cmd_id = cmd_hdr & 0x07
        count = cmd_hdr >> 3
        if cmd_id == 1:  # MoveTo
            for _ in range(count):
                if i + 1 >= n:
                    break
                cx += _zigzag_decode(cmd_ints[i])
                cy += _zigzag_decode(cmd_ints[i + 1])
                i += 2
                if len(cur) >= 2:
                    lines.append(cur)
                cur = [(cx, cy)]
        elif cmd_id == 2:  # LineTo
            for _ in range(count):
                if i + 1 >= n:
                    break
                cx += _zigzag_decode(cmd_ints[i])
                cy += _zigzag_decode(cmd_ints[i + 1])
                i += 2
                cur.append((cx, cy))
        elif cmd_id == 7:  # ClosePath
            if cur and len(cur) >= 2:
                cur.append(cur[0])
    if len(cur) >= 2:
        lines.append(cur)
    return lines


def extract_mvt_roads_and_hazards(tile_bytes: bytes, z: int, x: int, y: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract road polylines and industrial/commercial hazard POIs from a raw MVT tile."""
    roads: list[dict[str, Any]] = []
    hazards: list[dict[str, Any]] = []

    for fnum, wtype, span in _iter_pb_fields(tile_bytes):
        if fnum != 3 or wtype != 2:
            continue
        ls, le = span
        layer_name = ""
        extent = 4096
        keys: list[str] = []
        vals: list[Any] = []
        feat_spans: list[tuple[int, int]] = []

        for lf, lw, lv in _iter_pb_fields(tile_bytes, ls, le):
            if lf == 1 and lw == 2:
                s, e = lv
                layer_name = tile_bytes[s:e].decode("utf-8", errors="replace")
            elif lf == 2 and lw == 2:
                feat_spans.append(lv)
            elif lf == 3 and lw == 2:
                s, e = lv
                keys.append(tile_bytes[s:e].decode("utf-8", errors="replace"))
            elif lf == 4 and lw == 2:
                s, e = lv
                vals.append(_decode_mvt_value(tile_bytes, s, e))
            elif lf == 5 and lw == 0:
                extent = int(lv) or 4096

        is_road_layer = layer_name in ("roads", "transportation", "road")
        is_poi_or_landuse = layer_name in ("landuse", "pois", "poi", "buildings")
        if not (is_road_layer or is_poi_or_landuse):
            continue

        for fs, fe in feat_spans:
            ftype = 0
            tags_ints: list[int] = []
            geom_ints: list[int] = []
            for ff, fw, fv in _iter_pb_fields(tile_bytes, fs, fe):
                if ff == 2 and fw == 2:
                    tags_ints.extend(_decode_packed_uints(tile_bytes, fv[0], fv[1]))
                elif ff == 3 and fw == 0:
                    ftype = int(fv)
                elif ff == 4 and fw == 2:
                    geom_ints.extend(_decode_packed_uints(tile_bytes, fv[0], fv[1]))
                elif ff == 4 and fw == 0:
                    geom_ints.append(int(fv))

            props: dict[str, Any] = {}
            for ti in range(0, len(tags_ints) - 1, 2):
                ki, vi = tags_ints[ti], tags_ints[ti + 1]
                if ki < len(keys) and vi < len(vals):
                    props[keys[ki]] = vals[vi]

            if is_road_layer and ftype == 2:  # LINESTRING
                kind = str(props.get("kind") or props.get("class") or props.get("pmap:kind") or "road").lower()
                if kind in ("rail", "ferry", "aerialway"):
                    continue
                road_name = str(props.get("name") or props.get("name:pt") or props.get("name:en") or props.get("ref") or "").strip()
                is_bridge = bool(props.get("is_bridge") or props.get("brunnel") == "bridge")
                for line in _decode_mvt_linestrings(geom_ints):
                    coords = [_tile_local_to_latlon(z, x, y, px, py, extent) for px, py in line]
                    if len(coords) >= 2:
                        roads.append(
                            {
                                "name": road_name,
                                "kind": kind,
                                "is_bridge": is_bridge,
                                "coords": coords,
                            }
                        )
            elif is_poi_or_landuse:
                kind = str(props.get("kind") or props.get("class") or props.get("landuse") or "").lower()
                if any(h in kind for h in ("industrial", "fuel", "hospital", "cemetery", "wastewater", "landfill", "quarry", "farmland", "orchard")):
                    lines = _decode_mvt_linestrings(geom_ints)
                    if lines and lines[0]:
                        px, py = lines[0][0]
                        lat, lon = _tile_local_to_latlon(z, x, y, px, py, extent)
                        hazards.append(
                            {
                                "kind": kind,
                                "name": str(props.get("name") or kind),
                                "lat": lat,
                                "lon": lon,
                            }
                        )
    return roads, hazards


# ==============================================================================
# Offline Street-Graph & SRTM Terrain-Mesh A* Router + Well Watershed Profiler
# ==============================================================================

class OfflineStreetAndTerrainRouter:
    """Computes turn-by-turn pedestrian/bicycle/vehicle routes around blocked bridges & profiles well watersheds."""

    def __init__(self, pmtiles_reader: PMTilesReader, topo_engine: OfflineTopoTileEngine) -> None:
        self.pmtiles = pmtiles_reader
        self.topo = topo_engine

    @staticmethod
    def _in_blocked_zone(lat: float, lon: float, blocked_zones: list[dict[str, Any]]) -> str | None:
        for bz in blocked_zones:
            blat = float(bz["lat"])
            blon = float(bz["lon"])
            brad = float(bz.get("radius_m", 120.0))
            if _haversine_m(lat, lon, blat, blon) <= brad:
                return str(bz.get("label") or "Blocked Hazard Zone")
        return None

    def route_turn_by_turn(
        self,
        *,
        origin_lat: float,
        origin_lon: float,
        dest_lat: float,
        dest_lon: float,
        mode: str = "foot",  # "foot" | "bicycle" | "vehicle"
        blocked_zones: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        bz_list = blocked_zones or []
        straight_m = _haversine_m(origin_lat, origin_lon, dest_lat, dest_lon)
        if straight_m > 500000.0:
            raise ValueError(
                "Offline overland routing supports corridors up to 500 km (split transcontinental trips into <=500 km regional legs)."
            )

        # Long-distance overland evacuation corridor (>45 km .. 500 km): chunk into multi-day SRTM terrain legs
        if straight_m > 45000.0:
            speed_mps = {"foot": 1.15, "bicycle": 3.8, "vehicle": 9.5}.get(mode, 1.15)
            num_legs = max(2, min(14, int(math.ceil(straight_m / 32000.0))))
            poly_multi: list[list[float]] = []
            avoided_all: set[str] = set()
            leg_summaries: list[dict[str, Any]] = []
            for li in range(num_legs):
                f0 = li / float(num_legs)
                f1 = (li + 1) / float(num_legs)
                la0 = origin_lat + (dest_lat - origin_lat) * f0
                lo0 = origin_lon + (dest_lon - origin_lon) * f0
                la1 = origin_lat + (dest_lat - origin_lat) * f1
                lo1 = origin_lon + (dest_lon - origin_lon) * f1
                # Shift intermediate waypoint slightly perpendicular if it falls inside a user blocked zone
                for bz in bz_list:
                    if _haversine_m(la1, lo1, float(bz["lat"]), float(bz["lon"])) <= float(bz.get("radius_m", 500.0)) and li < num_legs - 1:
                        la1 += 0.04
                        avoided_all.add(str(bz.get("label") or "Blocked Hazard Zone"))
                sub_res = self.route_turn_by_turn(
                    origin_lat=la0,
                    origin_lon=lo0,
                    dest_lat=la1,
                    dest_lon=lo1,
                    mode=mode,
                    blocked_zones=bz_list,
                )
                sub_coords = (sub_res.get("geojson") or {}).get("geometry", {}).get("coordinates") or []
                sub_poly = [[pt[1], pt[0]] for pt in sub_coords] if sub_coords else [[la0, lo0], [la1, lo1]]
                if poly_multi and sub_poly:
                    poly_multi.extend(sub_poly[1:])
                else:
                    poly_multi.extend(sub_poly)
                avoided_all.update(sub_res.get("avoided_blocked_zones") or [])
                leg_summaries.append(
                    {
                        "leg": li + 1,
                        "start": [round(la0, 5), round(lo0, 5)],
                        "end": [round(la1, 5), round(lo1, 5)],
                        "distance_km": sub_res.get("total_distance_km"),
                        "estimated_hours": round((sub_res.get("estimated_duration_minutes") or 0) / 60.0, 2),
                    }
                )
            resp = self._build_route_response(
                poly=poly_multi,
                edge_names=[f"Overland Evacuation Corridor (Leg {i + 1}/{num_legs})" for i in range(max(1, len(poly_multi) - 1))],
                routing_source="multi_leg_srtm_overland_corridor",
                graph_nodes_explored=num_legs * 28,
                mode=mode,
                speed_mps=speed_mps,
                avoided_hazards=sorted(avoided_all),
            )
            resp["multi_leg_plan"] = leg_summaries
            resp["estimated_travel_days_at_24km_per_day"] = round((resp["total_distance_km"] / 24.0), 1) if mode == "foot" else None
            return resp

        # Choose vector tile zoom (z=14 gives complete streets while keeping tile count small)
        z = 14 if straight_m <= 18000.0 else 12
        pad_deg = max(0.012, min(0.06, (straight_m / 111320.0) * 0.45))
        min_lat = min(origin_lat, dest_lat) - pad_deg
        max_lat = max(origin_lat, dest_lat) + pad_deg
        min_lon = min(origin_lon, dest_lon) - pad_deg
        max_lon = max(origin_lon, dest_lon) + pad_deg

        x0, y_top = _latlon_to_tile_xy(max_lat, min_lon, z)
        x1, y_bot = _latlon_to_tile_xy(min_lat, max_lon, z)

        all_roads: list[dict[str, Any]] = []
        if (x1 - x0 + 1) * (y_bot - y_top + 1) <= 36:
            for tx in range(x0, x1 + 1):
                for ty in range(y_top, y_bot + 1):
                    hit = self.pmtiles.get_tile_fast(z, tx, ty, allow_gzip_passthrough=False, only_vector=True)
                    if hit is not None:
                        raw_mvt, _, _ = hit
                        r_list, _ = extract_mvt_roads_and_hazards(raw_mvt, z, tx, ty)
                        all_roads.extend(r_list)

        speed_mps = {"foot": 1.25, "bicycle": 4.2, "vehicle": 9.5}.get(mode, 1.25)
        avoided_hazards: set[str] = set()

        # Build planar street graph if vector road segments exist in corridor
        if len(all_roads) >= 8:
            # Snap vertices to ~5.5 m grid (4 decimal places = ~11m, 5 decimals = ~1.1m; round(val * 20000)/20000 = ~5.5m)
            def _snap(lat: float, lon: float) -> tuple[int, int]:
                return (int(round(lat * 25000)), int(round(lon * 25000)))

            node_coords: dict[tuple[int, int], tuple[float, float]] = {}
            adj: dict[tuple[int, int], list[tuple[tuple[int, int], float, str, bool]]] = {}

            for rd in all_roads:
                kind = rd["kind"]
                if mode == "vehicle" and kind in ("path", "footway", "steps", "pedestrian", "cycleway"):
                    continue
                pts = rd["coords"]
                rname = rd["name"] or kind.replace("_", " ").title()
                is_br = bool(rd["is_bridge"])
                for i in range(len(pts) - 1):
                    la1, lo1 = pts[i]
                    la2, lo2 = pts[i + 1]
                    mid_la, mid_lo = (la1 + la2) * 0.5, (lo1 + lo2) * 0.5
                    blk = self._in_blocked_zone(la1, lo1, bz_list) or self._in_blocked_zone(la2, lo2, bz_list) or self._in_blocked_zone(mid_la, mid_lo, bz_list)
                    if blk:
                        avoided_hazards.add(blk)
                        continue
                    u = _snap(la1, lo1)
                    v = _snap(la2, lo2)
                    if u == v:
                        continue
                    node_coords[u] = (la1, lo1)
                    node_coords[v] = (la2, lo2)
                    seg_m = _haversine_m(la1, lo1, la2, lo2)
                    if seg_m <= 0.1:
                        continue
                    # Bicycle/foot prefer local streets/paths over motorways
                    wt = seg_m * (2.5 if (mode in ("foot", "bicycle") and kind in ("highway", "motorway", "trunk")) else 1.0)
                    adj.setdefault(u, []).append((v, wt, rname, is_br))
                    adj.setdefault(v, []).append((u, wt, rname, is_br))

            if len(node_coords) >= 10:
                # Snap origin and destination to nearest connected graph components
                start_node = min(node_coords.keys(), key=lambda k: _haversine_m(origin_lat, origin_lon, *node_coords[k]))
                goal_node = min(node_coords.keys(), key=lambda k: _haversine_m(dest_lat, dest_lon, *node_coords[k]))

                # A* Search over OSM street graph
                open_heap: list[tuple[float, float, tuple[int, int]]] = [
                    (_haversine_m(*node_coords[start_node], *node_coords[goal_node]), 0.0, start_node)
                ]
                came_from: dict[tuple[int, int], tuple[tuple[int, int], str, bool]] = {}
                g_score: dict[tuple[int, int], float] = {start_node: 0.0}
                visited = 0

                while open_heap and visited < 60000:
                    _, g_cur, cur = heapq.heappop(open_heap)
                    if cur == goal_node:
                        break
                    if g_cur > g_score.get(cur, float("inf")) + 1e-6:
                        continue
                    visited += 1
                    for nxt, edge_cost, rname, is_br in adj.get(cur, ()):
                        ng = g_cur + edge_cost
                        if ng < g_score.get(nxt, float("inf")):
                            g_score[nxt] = ng
                            came_from[nxt] = (cur, rname, is_br)
                            h = _haversine_m(*node_coords[nxt], *node_coords[goal_node])
                            heapq.heappush(open_heap, (ng + h, ng, nxt))

                if goal_node in came_from or start_node == goal_node:
                    path_nodes: list[tuple[int, int]] = [goal_node]
                    edge_meta: list[tuple[str, bool]] = []
                    cur = goal_node
                    while cur in came_from:
                        prev, rname, is_br = came_from[cur]
                        path_nodes.append(prev)
                        edge_meta.append((rname, is_br))
                        cur = prev
                    path_nodes.reverse()
                    edge_meta.reverse()

                    poly = [[origin_lat, origin_lon]] + [list(node_coords[n]) for n in path_nodes] + [[dest_lat, dest_lon]]
                    return self._build_route_response(
                        poly=poly,
                        edge_names=[m[0] for m in edge_meta],
                        routing_source="pmtiles_osm_street_graph",
                        graph_nodes_explored=visited,
                        mode=mode,
                        speed_mps=speed_mps,
                        avoided_hazards=sorted(avoided_hazards),
                    )

        # Law 8 Graceful Fallback: 2D SRTM Terrain-Mesh A* Pathfinder around blocked zones & steep cliffs
        grid_n = 28
        lat_span = max(0.008, abs(dest_lat - origin_lat) * 1.5)
        lon_span = max(0.008, abs(dest_lon - origin_lon) * 1.5)
        c_lat = (origin_lat + dest_lat) * 0.5
        c_lon = (origin_lon + dest_lon) * 0.5
        la0 = c_lat - lat_span * 0.6
        lo0 = c_lon - lon_span * 0.6
        d_la = (lat_span * 1.2) / (grid_n - 1)
        d_lo = (lon_span * 1.2) / (grid_n - 1)

        def _gcoord(r: int, c: int) -> tuple[float, float]:
            return (round(la0 + r * d_la, 6), round(lo0 + c * d_lo, 6))

        elev_grid = [[self.topo.sample_elevation(*_gcoord(r, c)) for c in range(grid_n)] for r in range(grid_n)]
        s_rc = min(((r, c) for r in range(grid_n) for c in range(grid_n)), key=lambda rc: _haversine_m(origin_lat, origin_lon, *_gcoord(*rc)))
        g_rc = min(((r, c) for r in range(grid_n) for c in range(grid_n)), key=lambda rc: _haversine_m(dest_lat, dest_lon, *_gcoord(*rc)))

        nbrs = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
        heap_t: list[tuple[float, float, tuple[int, int]]] = [(_haversine_m(*_gcoord(*s_rc), *_gcoord(*g_rc)), 0.0, s_rc)]
        came_t: dict[tuple[int, int], tuple[int, int]] = {}
        g_t: dict[tuple[int, int], float] = {s_rc: 0.0}

        while heap_t:
            _, gc, cur = heapq.heappop(heap_t)
            if cur == g_rc:
                break
            r, c = cur
            la1, lo1 = _gcoord(r, c)
            for dr, dc in nbrs:
                nr, nc = r + dr, c + dc
                if not (0 <= nr < grid_n and 0 <= nc < grid_n):
                    continue
                la2, lo2 = _gcoord(nr, nc)
                blk = self._in_blocked_zone(la2, lo2, bz_list)
                if blk and (nr, nc) != g_rc:
                    avoided_hazards.add(blk)
                    continue
                dist_m = _haversine_m(la1, lo1, la2, lo2)
                dz = abs(elev_grid[nr][nc] - elev_grid[r][c])
                slope_pen = dist_m + (dz * 8.0)  # Naismith vertical penalty
                ng = gc + slope_pen
                if ng < g_t.get((nr, nc), float("inf")):
                    g_t[(nr, nc)] = ng
                    came_t[(nr, nc)] = cur
                    heapq.heappush(heap_t, (ng + _haversine_m(la2, lo2, *_gcoord(*g_rc)), ng, (nr, nc)))

        rc_path = [g_rc]
        cur_rc = g_rc
        while cur_rc in came_t:
            cur_rc = came_t[cur_rc]
            rc_path.append(cur_rc)
        rc_path.reverse()
        poly_t = [[origin_lat, origin_lon]] + [list(_gcoord(*rc)) for rc in rc_path] + [[dest_lat, dest_lon]]
        return self._build_route_response(
            poly=poly_t,
            edge_names=["SRTM Terrain Corridor"] * max(0, len(poly_t) - 1),
            routing_source="srtm_terrain_mesh_fallback",
            graph_nodes_explored=len(g_t),
            mode=mode,
            speed_mps=speed_mps,
            avoided_hazards=sorted(avoided_hazards),
        )

    def _build_route_response(
        self,
        *,
        poly: list[list[float]],
        edge_names: list[str],
        routing_source: str,
        graph_nodes_explored: int,
        mode: str,
        speed_mps: float,
        avoided_hazards: list[str],
    ) -> dict[str, Any]:
        # Consolidate consecutive segments sharing the same street name into crisp turn-by-turn steps
        total_m = 0.0
        steps: list[dict[str, Any]] = []
        cur_street = ""
        cur_dist = 0.0
        cur_bearing = 0.0
        prev_bearing: float | None = None

        for i in range(len(poly) - 1):
            la1, lo1 = poly[i]
            la2, lo2 = poly[i + 1]
            d_m = _haversine_m(la1, lo1, la2, lo2)
            if d_m < 1.0:
                continue
            total_m += d_m
            brg = _initial_bearing_deg(la1, lo1, la2, lo2)
            sname = edge_names[i - 1] if (0 <= i - 1 < len(edge_names)) else "Connector"
            if sname == cur_street:
                cur_dist += d_m
            else:
                if cur_street and cur_dist >= 5.0:
                    steps.append(
                        {
                            "step": len(steps) + 1,
                            "instruction": f"Follow {cur_street} ({_cardinal_8(cur_bearing)}, {round(cur_bearing)}°) for {round(cur_dist)} m",
                            "street_name": cur_street,
                            "distance_m": round(cur_dist, 1),
                            "bearing_deg": round(cur_bearing, 1),
                        }
                    )
                turn_word = "Head"
                if prev_bearing is not None:
                    diff = ((brg - prev_bearing + 540.0) % 360.0) - 180.0
                    if diff > 35.0:
                        turn_word = "Turn right onto"
                    elif diff < -35.0:
                        turn_word = "Turn left onto"
                    else:
                        turn_word = "Continue onto"
                cur_street = sname
                cur_dist = d_m
                cur_bearing = brg
                prev_bearing = brg
                if turn_word != "Head" and steps:
                    steps[-1]["next_turn_hint"] = f"{turn_word} {sname}"

        if cur_street and cur_dist >= 3.0:
            steps.append(
                {
                    "step": len(steps) + 1,
                    "instruction": f"Continue on {cur_street} ({_cardinal_8(cur_bearing)}, {round(cur_bearing)}°) for {round(cur_dist)} m to destination",
                    "street_name": cur_street,
                    "distance_m": round(cur_dist, 1),
                    "bearing_deg": round(cur_bearing, 1),
                }
            )

        elev_prof = self.topo.compute_elevation_profile(poly, samples=min(64, max(12, len(poly))))
        ascent_m = float(elev_prof.get("ascent_m", 0.0))
        # Naismith's Rule: horizontal travel time + 10 min (600 s) per 100 m ascent on foot
        est_sec = (total_m / speed_mps) + (ascent_m * 6.0 if mode == "foot" else ascent_m * 2.5)
        est_min = round(est_sec / 60.0, 1)
        water_need_l = round(max(0.25, (est_min / 60.0) * (0.65 if mode == "foot" else 0.45)), 2)

        return {
            "routing_source": routing_source,
            "transport_mode": mode,
            "graph_nodes_explored": graph_nodes_explored,
            "total_distance_m": round(total_m, 1),
            "total_distance_km": round(total_m / 1000.0, 2),
            "total_ascent_m": round(ascent_m, 1),
            "total_descent_m": round(float(elev_prof.get("descent_m", 0.0)), 1),
            "estimated_duration_minutes": est_min,
            "recommended_march_water_L": water_need_l,
            "avoided_blocked_zones": avoided_hazards,
            "turn_by_turn_steps": steps[:40],
            "geojson": {
                "type": "Feature",
                "properties": {
                    "routing_source": routing_source,
                    "mode": mode,
                    "distance_km": round(total_m / 1000.0, 2),
                    "avoided_blocked_zones": avoided_hazards,
                },
                "geometry": {
                    "type": "LineString",
                    "coordinates": [[pt[1], pt[0]] for pt in poly],  # GeoJSON [lon, lat]
                },
            },
            "map_data_disclaimer": (
                "STATIC OFFLINE MAP DATA (Law 10): Route geometry derives from pre-installed OpenStreetMap PMTiles & SRTM elevation; "
                "physical bridge/road passability MUST be verified visually on the ground."
            ),
        }

    def profile_well_watershed_and_setback(
        self,
        *,
        well_lat: float,
        well_lon: float,
        latrine_lat: float | None = None,
        latrine_lon: float | None = None,
    ) -> dict[str, Any]:
        """Screen SRTM upslope (upgradient) catchment around a dug well & verify >=30m downhill latrine setback (#033, #100)."""
        well_elev = self.topo.sample_elevation(well_lat, well_lon)
        compass_sectors: list[dict[str, Any]] = []
        upslope_directions: list[str] = []

        for az_deg, label in ((0, "N"), (45, "NE"), (90, "E"), (135, "SE"), (180, "S"), (225, "SW"), (270, "W"), (315, "NW")):
            az_r = math.radians(az_deg)
            # Sample 250 m away along azimuth
            d_lat = (250.0 * math.cos(az_r)) / 111320.0
            d_lon = (250.0 * math.sin(az_r)) / (111320.0 * max(0.2, math.cos(math.radians(well_lat))))
            e_250 = self.topo.sample_elevation(well_lat + d_lat, well_lon + d_lon)
            delta_m = round(e_250 - well_elev, 1)
            is_upgradient = delta_m > 1.5
            if is_upgradient:
                upslope_directions.append(f"{label} (+{delta_m} m @ 250m)")
            compass_sectors.append(
                {
                    "azimuth_deg": az_deg,
                    "direction": label,
                    "elevation_at_250m": e_250,
                    "delta_vs_well_m": delta_m,
                    "groundwater_role": "UPGRADIENT_CATCHMENT_FLOWS_TOWARD_WELL" if is_upgradient else "DOWNGRADIENT_SAFE_DRAINAGE_SIDE",
                }
            )

        # Inspect local z=14 vector tile for industrial/fuel/agricultural landuse features uphill of well
        tx, ty = _latlon_to_tile_xy(well_lat, well_lon, 14)
        uphill_vector_hazards: list[dict[str, Any]] = []
        hit = self.pmtiles.get_tile_fast(14, tx, ty, allow_gzip_passthrough=False, only_vector=True)
        if hit is not None:
            _, poi_hazards = extract_mvt_roads_and_hazards(hit[0], 14, tx, ty)
            for hz in poi_hazards[:25]:
                dist_m = _haversine_m(well_lat, well_lon, hz["lat"], hz["lon"])
                if dist_m <= 1000.0:
                    hz_elev = self.topo.sample_elevation(hz["lat"], hz["lon"])
                    if hz_elev >= well_elev - 1.0:
                        uphill_vector_hazards.append(
                            {
                                "kind": hz["kind"],
                                "name": hz["name"],
                                "distance_m": round(dist_m, 1),
                                "elevation_delta_m": round(hz_elev - well_elev, 1),
                            }
                        )

        latrine_check: dict[str, Any] | None = None
        if latrine_lat is not None and latrine_lon is not None:
            lat_dist_m = round(_haversine_m(well_lat, well_lon, latrine_lat, latrine_lon), 1)
            lat_elev = self.topo.sample_elevation(latrine_lat, latrine_lon)
            elev_diff = round(lat_elev - well_elev, 1)
            is_safe = (lat_dist_m >= 30.0) and (elev_diff <= 0.0)
            latrine_check = {
                "horizontal_distance_m": lat_dist_m,
                "minimum_required_m": 30.0,
                "latrine_elevation_m": lat_elev,
                "elevation_vs_well_m": elev_diff,
                "passes_who_setback_and_downhill_rule": is_safe,
                "verdict": (
                    "SAFE_SETBACK_VERIFIED (>=30 m & downhill/level)"
                    if is_safe
                    else "UNSAFE_CONTAMINATION_RISK — Move fecal trench >= 30 m horizontally AND strictly DOWNHILL of well!"
                ),
            }

        return {
            "well_coordinates": {"lat": well_lat, "lon": well_lon, "srtm_elevation_m": well_elev},
            "upgradient_catchment_directions": upslope_directions,
            "compass_slope_rose": compass_sectors,
            "detected_upgradient_map_hazards_within_1km": uphill_vector_hazards,
            "latrine_setback_evaluation": latrine_check,
            "law10_physical_sensor_boundary": (
                "HARDWARE / REAGENT BOUNDARY (Law 1 & Law 10): Software and boiling/bleach CANNOT detect or remove clear, "
                "odorless dissolved arsenic, agricultural organophosphates, nitrates, lead, or airborne Carbon Monoxide (CO ppm). "
                "Visually walk the upgradient directions listed above to confirm zero fuel tanks, pesticide sheds, or septic pits, "
                "and keep physical DPD-1 chlorine strips, 5-in-1 nitrate/heavy-metal strips, and a battery electrochemical CO alarm."
            ),
        }
