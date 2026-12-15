"""Verification suite for AEGIS-M4 v8.1 Custom Skippable Onboarding, Regional & General Packs Hub, and Street-Level MapLibre GIS."""

from __future__ import annotations

import gzip
import math
from pathlib import Path

from fastapi.testclient import TestClient

from edge_runtime.ui.app import create_app


def _latlon_to_xy(lat: float, lon: float, z: int) -> tuple[int, int]:
    n = 1 << z
    x = int((lon + 180.0) / 360.0 * n)
    lat_rad = math.radians(lat)
    y = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    return x, y


def test_packs_catalog_defaults_preselected_and_installed(tmp_path: Path) -> None:
    app = create_app(db_path=tmp_path / "cat_test.db", maps_store_path=tmp_path / "wps.json", disable_llm=True)
    client = TestClient(app)

    # 1. Portugal active: map-pt-complete must be pre-checked by default AND installed
    r_pt = client.get("/api/packs/catalog?country=PT&lang=pt-PT")
    assert r_pt.status_code == 200
    cat_pt = r_pt.json()
    reg_by_id = {p["pack_id"]: p for p in cat_pt["regional_packs"]}
    gen_by_id = {p["pack_id"]: p for p in cat_pt["general_packs"]}

    assert reg_by_id["map-pt-complete"]["default_for_active_country"] is True
    assert reg_by_id["map-pt-complete"]["default_checked"] is True
    assert reg_by_id["map-pt-complete"]["installed"] is True
    assert reg_by_id["map-pt-complete"]["actual_size_mb"] > 200.0

    # Recommended general tools/AI/manuals must always be default_checked ("o padrão deve sempre ser baixado por natureza")
    for default_gen_id in (
        "core-safety-calculators-manuals",
        "core-3d-srtm-world-gis",
        "enc-practical-486k",
        "ai-model-aegis-e4b-mlx",
        "zim-medical-suite",
        "zim-offgrid-engineering",
    ):
        assert gen_by_id[default_gen_id]["default_checked"] is True, f"{default_gen_id} must be default_checked"
        assert gen_by_id[default_gen_id]["installed"] is True, f"{default_gen_id} must be installed"

    # 2. United States active: US national overview + NYC metro must be default_checked AND installed
    r_us = client.get("/api/packs/catalog?country=US&lang=en")
    assert r_us.status_code == 200
    reg_us = {p["pack_id"]: p for p in r_us.json()["regional_packs"]}
    assert reg_us["map-us-national-overview"]["default_for_active_country"] is True
    assert reg_us["map-us-national-overview"]["default_checked"] is True
    assert reg_us["map-us-national-overview"]["installed"] is True
    assert reg_us["map-us-nyc-metro"]["default_checked"] is True
    assert reg_us["map-us-nyc-metro"]["installed"] is True
    # Additional US regions available for multi-region download
    for extra_us in (
        "map-us-northeast",
        "map-us-california-west",
        "map-us-southeast-florida",
        "map-us-texas-south",
        "map-us-midwest",
        "map-us-pacific-nw",
    ):
        assert extra_us in reg_us


def test_regional_experience_dossiers_pt_us_br(tmp_path: Path) -> None:
    app = create_app(db_path=tmp_path / "dos_test.db", disable_llm=True)
    client = TestClient(app)

    d_pt = client.get("/api/packs/regional-dossier?country=PT&lang=pt-PT").json()
    assert d_pt["country"] == "PT"
    assert d_pt["emergency_primary"] == "112"
    assert "PMR446" in d_pt["radio_watch"]
    assert "3,5%" in d_pt["bleach_standard"]

    d_us = client.get("/api/packs/regional-dossier?country=US&lang=en").json()
    assert d_us["country"] == "US"
    assert d_us["emergency_primary"] == "911"
    assert "NOAA" in d_us["radio_watch"]
    assert "6.0%" in d_us["bleach_standard"]

    d_br = client.get("/api/packs/regional-dossier?country=BR&lang=pt-BR").json()
    assert d_br["country"] == "BR"
    assert "192" in d_br["emergency_primary"]
    assert "2,0%" in d_br["bleach_standard"]


def test_multi_region_vector_street_tiles_and_offline_glyphs(tmp_path: Path) -> None:
    app = create_app(db_path=tmp_path / "tile_test.db", disable_llm=True)
    client = TestClient(app)

    # 1. Lisbon z=14 street & neighborhood tile (Alfama / Baixa)
    lx, ly = _latlon_to_xy(38.7139, -9.1334, 14)
    r_lis = client.get(f"/api/maps/vector-tiles/14/{lx}/{ly}.pbf")
    assert r_lis.status_code == 200
    assert "mapbox-vector-tile" in r_lis.headers["content-type"]
    raw_lis = r_lis.content
    if raw_lis[:2] == b"\x1f\x8b":
        raw_lis = gzip.decompress(raw_lis)
    for expected in (b"Alfama", b"Baixa", b"Rua", b"buildings", b"roads", b"pois"):
        assert expected in raw_lis, f"Expected {expected!r} in Lisbon z=14 vector tile"

    # 2. New York City Manhattan z=14 street & neighborhood tile served concurrently from multi-region reader
    nx, ny = _latlon_to_xy(40.7580, -73.9855, 14)
    r_nyc = client.get(f"/api/maps/vector-tiles/14/{nx}/{ny}.pbf")
    assert r_nyc.status_code == 200
    raw_nyc = r_nyc.content
    if raw_nyc[:2] == b"\x1f\x8b":
        raw_nyc = gzip.decompress(raw_nyc)
    for expected in (b"Manhattan", b"Broadway", b"buildings", b"roads"):
        assert expected in raw_nyc, f"Expected {expected!r} in Manhattan z=14 vector tile"

    # 3. Unprovisioned polar ocean tile returns clean 204 No Content (no 404 console spam)
    r_empty = client.get("/api/maps/vector-tiles/14/0/0.pbf")
    assert r_empty.status_code == 204

    # 4. Local offline PBF font glyphs
    r_glyph = client.get("/api/maps/glyphs/Noto%20Sans%20Regular/0-255.pbf")
    assert r_glyph.status_code == 200
    assert len(r_glyph.content) > 10_000

    # 5. Multi-pack coverage sorting: macro US East Coast z=4 tile (4/4/6) must NOT be clipped by NYC metro pack
    r_us_macro = client.get("/api/maps/vector-tiles/4/4/6.pbf")
    assert r_us_macro.status_code == 200
    raw_us_macro = gzip.decompress(r_us_macro.content) if r_us_macro.content[:2] == b"\x1f\x8b" else r_us_macro.content
    assert b"Washington" in raw_us_macro or len(raw_us_macro) > 25_000

    # 6. Dedicated macro-overview vector endpoint serves z=8 US National tiles for seamless overzooming (e.g. Chicago)
    cx, cy = _latlon_to_xy(41.8781, -87.6298, 8)
    r_chi_ov = client.get(f"/api/maps/vector-tiles-overview/8/{cx}/{cy}.pbf")
    assert r_chi_ov.status_code == 200
    assert "mapbox-vector-tile" in r_chi_ov.headers["content-type"]


def test_playwright_e2e_skippable_onboarding_packs_hub_and_street_maplibre(tmp_path: Path) -> None:
    import socket
    import threading
    import time
    import uvicorn
    from playwright.sync_api import expect, sync_playwright
    from tests.integration.test_phase4_app_and_e2e import _find_cached_chromium

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    app = create_app(db_path=tmp_path / "e2e_v81.db", maps_store_path=tmp_path / "e2e_wps.json", disable_llm=True)
    cfg = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(cfg)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    time.sleep(0.8)

    base_url = f"http://127.0.0.1:{port}"
    external_requests: list[str] = []
    console_errors: list[str] = []
    vector_tile_hits: list[str] = []

    try:
        chromium_exe = _find_cached_chromium()
        with sync_playwright() as p:
            launch_kwargs = {"headless": True}
            if chromium_exe:
                launch_kwargs["executable_path"] = chromium_exe
            browser = p.chromium.launch(**launch_kwargs)
            page = browser.new_page(viewport={"width": 1400, "height": 900})
            page.on(
                "request",
                lambda req: (
                    external_requests.append(req.url)
                    if not req.url.startswith((base_url, "data:", "blob:"))
                    else (vector_tile_hits.append(req.url) if "/api/maps/vector-tiles/" in req.url else None)
                ),
            )
            page.on("pageerror", lambda err: console_errors.append(str(err)))
            page.on(
                "console",
                lambda msg: (
                    console_errors.append(f"[{msg.type}] {msg.text}")
                    if "[AEGIS MapLibre]" in msg.text or msg.type == "error"
                    else None
                ),
            )

            page.goto(base_url, wait_until="networkidle")

            # 1. Open Custom Onboarding & verify immediate Skip button works cleanly
            page.click("#open-setup-wizard-btn")
            page.wait_for_selector("#setup-wizard-modal", state="visible")
            expect(page.locator("#skip-setup-wizard-btn")).to_be_visible()
            page.click("#skip-setup-wizard-btn")
            page.wait_for_selector("#setup-wizard-modal", state="hidden")

            # 2. Re-open Custom Onboarding, pick United States, inspect Regional Briefing, Step 2 & Step 3 defaults
            page.click("#open-setup-wizard-btn")
            page.wait_for_selector("#setup-wizard-modal", state="visible")
            page.click("#wizard-country-grid [data-ccode='US']")
            expect(page.locator("#wizard-regional-dossier-box")).to_contain_text("911")

            # Step 2: Regional Street Maps — US defaults must be pre-checked AND Portugal also pre-checked (installed)
            page.click("#wiz-tab-2")
            page.wait_for_selector("#wiz-pane-2", state="visible")
            us_nat_chk = page.locator("#wizard-regional-packs-list .pack-sel-chk[data-packid='map-us-national-overview']")
            expect(us_nat_chk).to_be_checked()

            # Step 3: General Tools, AI Models & Manuals — defaults pre-checked by nature
            page.click("#wiz-tab-3")
            page.wait_for_selector("#wiz-pane-3", state="visible")
            core_chk = page.locator("#wizard-general-packs-list .pack-sel-chk[data-packid='core-safety-calculators-manuals']")
            expect(core_chk).to_be_checked()

            page.click("#save-setup-wizard-btn")
            page.wait_for_selector("#setup-wizard-modal", state="hidden")
            expect(page.locator("#region-pill-text")).to_contain_text("United States")

            # 3. Dedicated Section 12: Regional & Map Packs Hub
            page.click("#nav-packs")
            page.wait_for_selector("#sec-packs.active")
            expect(page.locator("#packs-dossier-body")).to_contain_text("911")
            expect(page.locator("#packs-regional-grid")).to_contain_text("Portugal Continental")
            expect(page.locator("#packs-general-grid")).to_contain_text("AEGIS-E4B")

            # Test section tabs (Regional vs Custom City vs General)
            page.click("#packs-section-tabs [data-packtab='custom_city']")
            expect(page.locator("#packs-custom-city-card")).to_be_visible()
            page.click("#packs-section-tabs [data-packtab='all']")

            # 4. Section 6: Offline Street, Neighborhood & 3D Topographic GIS Map
            page.click("#nav-maps")
            page.wait_for_selector("#sec-maps.active")
            page.wait_for_timeout(1200)

            # Search Alfama (Lisbon bairro) and verify offline place jump + real MapLibre street tiles loaded!
            page.fill("#gis-place-search", "Alfama")
            page.click("#gis-place-go-btn")
            page.wait_for_timeout(1200)
            expect(page.locator("#gis-scale-readout")).to_contain_text("Street")
            expect(page.locator("#gis-coverage-pill")).to_contain_text("Street, Bairro & 3D Building Pack Active")
            expect(page.locator("#gis-search-status")).to_contain_text("Alfama")

            # Compute & plot Turn-by-Turn Blocked-Bridge Detour Route right onto the MapLibre canvas
            page.click("#run-street-route-btn")
            page.wait_for_timeout(1100)
            expect(page.locator("#street-route-out")).to_contain_text("pmtiles_osm_street_graph")
            expect(page.locator("#gis-clear-measure-btn")).to_be_visible()

            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=5.0)

    assert len(vector_tile_hits) >= 4, f"MapLibre failed to fetch offline street vector tiles: {vector_tile_hits}"
    assert external_requests == [], f"Air-gap violation — external requests detected: {external_requests}"
    assert console_errors == [], f"JS/MapLibre console errors detected: {console_errors}"
