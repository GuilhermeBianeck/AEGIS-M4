"""Integration tests for Platform Revamp v7.0:
1. Country-Agnostic Regional Setup Wizard & 13 Country Profiles
2. Cross-Jurisdiction Agency Localization Bridge ("The FEMA Problem" Solution)
3. High-Detail Shaded-Relief SRTM/ETOPO Topographic Tiles, Elevation Profiler & Natural Earth 1:10m GIS
4. Multi-File & Multi-Page PDF Upload Studio with Auto-Domain Detection & 150-DPI PDF Page Previewer
"""

from __future__ import annotations

import io
import shutil
from pathlib import Path

import numpy as np
import pymupdf
from fastapi.testclient import TestClient
from PIL import Image

from edge_runtime.localization.country_profiles import explain_source_for_country, humanize_prose_acronyms
from edge_runtime.ui.app import create_app

ROOT = Path(__file__).resolve().parent.parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"


def _make_sample_two_page_pdf() -> bytes:
    doc = pymupdf.open()
    p1 = doc.new_page()
    p1.insert_text(
        (54, 72),
        "Victron SmartSolar MPPT 250/100 Off-Grid Manual\n"
        "Maximum PV open-circuit voltage: 250 V DC absolute cold limit.\n"
        "LiFePO4 absorption voltage: 56.8 V, float 54.0 V; disable charging below 2 degC.",
    )
    p2 = doc.new_page()
    p2.insert_text(
        (54, 72),
        "Page 2 — Battery Terminal Torque & Fuse Sizing\n"
        "Use M8 copper lugs torqued to 14 Nm with Class-T 125 A DC main fuse.",
    )
    raw = doc.tobytes()
    doc.close()
    return raw


def test_country_agnostic_profiles_and_fema_localization_bridge(tmp_path: Path) -> None:
    # 1. Verify Agency Localization Bridge translates cryptic US acronyms for Portugal & Brazil
    pt_loc = explain_source_for_country("FEMA-P2055-STRUCTURAL", country_code="PT", lang="pt-PT")
    assert "Proteção Civil" in pt_loc["friendly_label"]
    assert "ANEPC" in pt_loc["local_agency_equivalent"]
    assert "230 V / 50 Hz" in pt_loc["country_adaptation_note"]

    br_loc = explain_source_for_country("USDA-CANNING-2015", country_code="BR", lang="pt-BR")
    assert "Segurança Alimentar" in br_loc["friendly_label"]
    assert "ANVISA" in br_loc["local_agency_equivalent"]

    # Standalone "FEMA" in prose is localized without corrupting [FEMA-P2055-STRUCTURAL] citation brackets
    prose = "According to FEMA guidelines [FEMA-P2055-STRUCTURAL], evacuate cracked masonry."
    localized_pt = humanize_prose_acronyms(prose, country_code="PT", lang="pt-PT")
    assert "Proteção Civil (ANEPC)" in localized_pt
    assert "[FEMA-P2055-STRUCTURAL]" in localized_pt

    db_copy = tmp_path / "revamp.db"
    shutil.copy2(SEED_DB, db_copy)
    app = create_app(db_path=db_copy, disable_llm=True, maps_store_path=tmp_path / "wps.json")
    with TestClient(app) as client:
        assert client.get("/favicon.ico").status_code == 200

        countries = client.get("/api/settings/countries").json()["countries"]
        codes = {c["code"] for c in countries}
        assert {"PT", "BR", "US", "UK", "ES", "FR", "DE", "IT", "CA", "AU", "JP", "INTL"}.issubset(codes)

        # Save initial setup for Brazil + pt-BR
        saved = client.post(
            "/api/settings/profile",
            json={
                "country": "BR",
                "language": "pt-BR",
                "default_model_id": "aegis-e4b-mlx-4bit",
                "austere_mode": True,
                "setup_completed": True,
            },
        )
        assert saved.status_code == 200
        prof = client.get("/api/settings/profile").json()
        assert prof["setup_completed"] is True
        assert prof["country"] == "BR"
        assert prof["language"] == "pt-BR"

        # Emergency dashboard adapts contacts & emergency numbers to Brazil (192 / 193 / 199) and Australia (000)
        emg_br = client.get("/api/emergency/guides?country=BR&lang=pt-BR").json()
        br_nums = {c["number"] for c in emg_br["contacts"]}
        assert {"192", "193", "199"}.issubset(br_nums)
        assert any("192 / 193" in step for step in emg_br["guides"][0]["immediate_action"])

        emg_au = client.get("/api/emergency/guides?country=AU&lang=en").json()
        assert any("000" in c["number"] for c in emg_au["contacts"])

        # Ask AEGIS returns localized source descriptors so UI never displays raw unexplained foreign acronyms
        ask_pt = client.post(
            "/api/ask",
            json={
                "query": "Diagonal cracks in masonry wall after earthquake — how to assess structural damage?",
                "profile": "REFERENCE",
                "jurisdiction": "PT",
                "language": "pt-PT",
            },
        )
        assert ask_pt.status_code == 200
        cits = ask_pt.json()["citations"]
        assert len(cits) >= 1
        assert "localized" in cits[0]
        assert cits[0]["localized"]["display_badge"]


def test_offline_shaded_relief_gis_tiles_elevation_and_multi_file_pdf_studio(tmp_path: Path) -> None:
    db_copy = tmp_path / "gis_pdf.db"
    shutil.copy2(SEED_DB, db_copy)
    app = create_app(db_path=db_copy, disable_llm=True, maps_store_path=tmp_path / "wps.json")

    with TestClient(app) as client:
        # 1. Shaded-relief topographic PNG tile & offline SRTM elevation query
        tile_resp = client.get("/api/maps/relief/topo/7/60/48.png")
        assert tile_resp.status_code == 200
        assert tile_resp.headers["content-type"] == "image/png"
        with Image.open(io.BytesIO(tile_resp.content)) as im:
            assert im.size == (256, 256)
            arr = np.asarray(im)
            assert float(arr.std()) > 4.0, "Shaded-relief tile must contain realistic elevation/relief variance"

        if (ROOT / "dist" / "maps" / "aegis_dem_tiles.sqlite").exists():
            elev_estrela = client.get("/api/maps/elevation?lat=40.3219&lon=-7.6129").json()
            assert elev_estrela["elevation_m"] > 1100.0
            prof = client.post(
                "/api/maps/elevation-profile",
                json={"coordinates": [[38.7294, -9.1526], [40.3219, -7.6129]], "samples": 40},
            ).json()
            assert prof["total_distance_km"] > 180.0
            assert prof["max_elevation_m"] > 1000.0
            assert len(prof["samples"]) == 40

        if (ROOT / "dist" / "maps" / "aegis_world_gis_10m.json.gz").exists():
            wv = client.get("/api/maps/world-vectors").json()
            assert len(wv["countries"]) >= 200
            assert len(wv["rivers"]) >= 1000
            assert len(wv["places"]) >= 5000

        # Country-switched map waypoints & route across Brazil default landmarks
        geo_br = client.get("/api/maps/geojson?country=BR").json()
        br_ids = {f["properties"]["waypoint_id"] for f in geo_br["features"]}
        assert "WP-BR-SP-01" in br_ids and "WP-BR-RJ-01" in br_ids
        route_br = client.get("/api/maps/route?origin=WP-BR-SP-01&dest=WP-BR-RJ-01")
        assert route_br.status_code == 200
        assert route_br.json()["geodesy"]["straight_line_distance_km"] > 300.0

        # 2. Multi-file upload (2-page PDF + CSV) with AUTO domain detection & 150-DPI PDF page preview
        pdf_bytes = _make_sample_two_page_pdf()
        csv_bytes = b"crop,fungicide_diy,interval_days\npotato,horsetail_decoction_1_to_5,7\n"
        up_resp = client.post(
            "/api/library/upload-files",
            data={"domain_id": "AUTO", "collection_tag": "energy", "equipment_tag": "Victron MPPT 250/100"},
            files=[
                ("files", ("victron_mppt_250_100.pdf", pdf_bytes, "application/pdf")),
                ("files", ("homestead_spray_schedule.csv", csv_bytes, "text/csv")),
            ],
        )
        assert up_resp.status_code == 200
        up_data = up_resp.json()
        assert up_data["imported_count"] == 2
        pdf_rec = next(x for x in up_data["imported"] if x["file_format"] == "pdf")
        assert pdf_rec["domain_id"] == "D09"  # Auto-detected Solar/Electrical!
        assert pdf_rec["pages_indexed"] == 2

        # Verify uploaded PDF is immediately searchable in Technical Library
        srch = client.get("/api/library/search?q=SmartSolar+250/100+56.8").json()
        assert any(r["citation"]["doc_id"] == pdf_rec["doc_id"] for r in srch["results"])

        # Render Page 1 & Page 2 as crisp PNG previews
        p1_png = client.get(f"/api/library/user-docs/{pdf_rec['doc_id']}/page/1.png")
        p2_png = client.get(f"/api/library/user-docs/{pdf_rec['doc_id']}/page/2.png")
        assert p1_png.status_code == 200 and p2_png.status_code == 200
        assert p1_png.headers["X-AEGIS-Total-Pages"] == "2"
        with Image.open(io.BytesIO(p1_png.content)) as pim:
            assert pim.size[0] > 400 and pim.size[1] > 500

        # Download & delete user PDF cleanly (while blocking deletion of core corpus docs)
        assert client.get(f"/api/library/user-docs/{pdf_rec['doc_id']}/download").status_code == 200
        assert client.delete("/api/library/user-docs/ANACOM-PT-RADIO-2024").status_code == 400
        assert client.delete(f"/api/library/user-docs/{pdf_rec['doc_id']}").status_code == 200


def test_playwright_revamp_v7_wizard_gis_search_and_pdf_page_viewer(tmp_path: Path) -> None:
    import socket
    import threading
    import time

    import uvicorn
    from playwright.sync_api import expect, sync_playwright

    db_copy = tmp_path / "pw_revamp.db"
    shutil.copy2(SEED_DB, db_copy)
    sample_pdf_file = tmp_path / "victron_mppt_250_100.pdf"
    sample_pdf_file.write_bytes(_make_sample_two_page_pdf())

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        port = int(s.getsockname()[1])

    app = create_app(db_path=db_copy, disable_llm=True, maps_store_path=tmp_path / "pw_wps.json")
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    server.install_signal_handlers = lambda: None  # type: ignore[method-assign]
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 10.0
    while not server.started and time.time() < deadline:
        time.sleep(0.05)
    assert server.started

    cache_dir = Path.home() / "Library" / "Caches" / "ms-playwright"
    chromium_exe = None
    if cache_dir.exists():
        for name in ("chrome-headless-shell", "Chromium"):
            matches = list(cache_dir.glob(f"**/{name}"))
            if matches:
                chromium_exe = str(matches[0])
                break

    base_url = f"http://127.0.0.1:{port}"
    external_reqs: list[str] = []
    console_errs: list[str] = []

    try:
        with sync_playwright() as p:
            kw = {"headless": True}
            if chromium_exe:
                kw["executable_path"] = chromium_exe
            browser = p.chromium.launch(**kw)
            page = browser.new_page(viewport={"width": 1380, "height": 900})
            page.on(
                "request",
                lambda r: external_reqs.append(r.url) if not r.url.startswith((base_url, "data:", "blob:")) else None,
            )
            page.on("pageerror", lambda e: console_errs.append(str(e)))

            page.goto(base_url, wait_until="networkidle")

            # 1. Open Setup Wizard, switch to Brazil (pt-BR), save, and verify contacts + top pill
            page.click("#open-setup-wizard-btn")
            page.wait_for_selector("#setup-wizard-modal", state="visible")
            page.click(".country-card[data-ccode='BR']")
            page.click("#save-setup-wizard-btn")
            expect(page.locator("#region-pill-text")).to_contain_text("Brasil")
            expect(page.locator("#emergency-contacts")).to_contain_text("192")

            # Switch back to Portugal (pt-PT)
            page.click("#open-setup-wizard-btn")
            page.click(".country-card[data-ccode='PT']")
            page.click("#save-setup-wizard-btn")
            expect(page.locator("#region-pill-text")).to_contain_text("Portugal")

            # 2. Upload multi-page PDF in Library & flip through rendered pages in #pdf-preview-modal
            page.click("#topbar-add-files-btn")
            page.wait_for_selector("#sec-library.active")
            page.set_input_files("#multi-file-upload-input", str(sample_pdf_file))
            expect(page.locator("#user-docs-grid")).to_contain_text("PDF · D09")
            page.click("#user-docs-grid .udoc-preview-btn >> nth=0")
            page.wait_for_selector("#pdf-preview-modal", state="visible")
            page.wait_for_function("() => document.querySelector('#pdf-page-img').naturalWidth > 400")
            expect(page.locator("#pdf-page-indicator")).to_have_text("Page 1 / 2")
            page.click("#pdf-next-page-btn")
            expect(page.locator("#pdf-page-indicator")).to_have_text("Page 2 / 2")
            page.click("#close-pdf-preview-btn")

            # 3. Verify Offline GIS Shaded-Relief Map, Serra da Estrela & Porto search, and Elevation Profile
            page.click("#nav-maps")
            page.wait_for_selector("#sec-maps.active")
            page.fill("#gis-place-search", "Serra da Estrela")
            page.click("#gis-place-go-btn")
            page.click("#calc-route-btn")
            page.wait_for_selector("#route-elevation-box", state="visible")
            expect(page.locator("#route-elevation-summary")).to_contain_text("km")

            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=5.0)

    assert external_reqs == []
    assert console_errs == []

