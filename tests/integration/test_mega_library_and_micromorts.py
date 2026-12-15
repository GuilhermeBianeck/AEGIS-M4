"""Verification suite for AEGIS-M4 v8.0 Mega Offline Library, Sub-Second Search & Micromort Calculator (#32)."""

from __future__ import annotations

import sqlite3
import zlib
from pathlib import Path

from fastapi.testclient import TestClient

from edge_runtime.calculators import MicromortMortalityRiskCalculator, build_default_tool_registry
from edge_runtime.retrieval.mega_encyclopedia import UnifiedEncyclopediaEngine
from edge_runtime.retrieval.zim_reader import KiwixZimLibrary
from edge_runtime.ui.app import create_app
from schemas.engineering.models import CalcStatus
from schemas.safety.models import SafetyClassification


def _create_fixture_encyclopedia_db(db_path: Path) -> None:
    conn = sqlite3.connect(str(db_path))
    conn.executescript(
        """
        CREATE TABLE encyclopedia_sources (
            source_key TEXT PRIMARY KEY,
            source_label TEXT NOT NULL,
            category TEXT NOT NULL,
            language TEXT NOT NULL,
            license_notice TEXT NOT NULL,
            article_count INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE encyclopedia_articles (
            article_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_key TEXT NOT NULL,
            title TEXT NOT NULL,
            url_or_path TEXT NOT NULL,
            author TEXT NOT NULL DEFAULT '',
            snippet TEXT NOT NULL,
            body_zlib BLOB NOT NULL
        );
        CREATE VIRTUAL TABLE encyclopedia_fts USING fts5(
            title, search_text, source_key, content='', tokenize='unicode61 remove_diacritics 2'
        );
        """
    )
    sources = [
        ("wikihow", "wikiHow Practical How-To Guides", "howto", "en", "CC BY-NC-SA 3.0", 2),
        ("ifixitpt", "iFixit Guias de Reparação (Português)", "repair", "pt", "CC BY-NC-SA 3.0", 1),
        ("medlineplus", "MedlinePlus (NIH / NLM)", "medical", "en", "Public Domain", 1),
        ("readygov", "Ready.gov (FEMA)", "emergency", "en", "Public Domain", 1),
        ("micromortrisk", "Micromort & Actuarial Life Tables", "risk", "multi", "Public Domain", 1),
    ]
    for s in sources:
        conn.execute(
            "INSERT INTO encyclopedia_sources VALUES (?, ?, ?, ?, ?, ?, '2026-12-13T00:00:00Z')",
            s,
        )

    samples = [
        (
            "wikihow",
            "Purify Water Using a Solar Still and Boiling",
            "https://www.wikihow.com/Purify-Water",
            "wikiHow contributors",
            "Step 1: Filter turbid water through clean cloth. Step 2: Bring water to a rolling boil for at least 1 minute (3 minutes above 2,000 meters) to inactivate bacteria, viruses, and protozoa.",
        ),
        (
            "ifixitpt",
            "Substituição de Pasta Térmica e Bateria em Portátil",
            "https://pt.ifixit.com/Guide/Substituicao+Pasta+Termica/101",
            "Equipa iFixit PT",
            "Desligue sempre o conector da bateria interna antes de remover o dissipador de cobre. Limpe a pasta térmica antiga com álcool isopropílico a 99% e aplique uma gota central.",
        ),
        (
            "medlineplus",
            "Hypothermia — Symptoms, Rewarming and Frostbite Prevention",
            "https://medlineplus.gov/hypothermia.html",
            "U.S. National Library of Medicine",
            "Hypothermia occurs when core body temperature drops below 35 degC (95 degF). Remove wet clothing, insulate from cold ground, and warm the core trunk first.",
        ),
        (
            "readygov",
            "FEMA Flood & Extended Power Outage Preparedness Checklist",
            "https://www.ready.gov/floods",
            "FEMA Ready.gov",
            "Turn around, don't drown. Never walk or drive through floodwaters and keep portable generators at least 6 meters (20 feet) outdoors away from windows.",
        ),
        (
            "micromortrisk",
            "Actuarial Period Life Table in Micromorts — Portugal & EU",
            "https://ec.europa.eu/eurostat/",
            "Eurostat / INE",
            "Age 35: Male 920 micromorts/yr (2.5 micromorts/day, life expectancy 44.3 yrs). Radiation ICRP Pub 103: 50 micromorts per mSv.",
        ),
    ]
    cur = conn.cursor()
    for sk, title, url, author, body in samples:
        cur.execute(
            "INSERT INTO encyclopedia_articles (source_key, title, url_or_path, author, snippet, body_zlib) VALUES (?, ?, ?, ?, ?, ?)",
            (sk, title, url, author, body[:200], zlib.compress(body.encode("utf-8"))),
        )
        rid = cur.lastrowid
        cur.execute(
            "INSERT INTO encyclopedia_fts (rowid, title, search_text, source_key) VALUES (?, ?, ?, ?)",
            (rid, title, body, sk),
        )
    conn.commit()
    conn.close()


def test_micromort_calculator_32_actuarial_radiation_transport_and_law3_rejection() -> None:
    reg = build_default_tool_registry()
    ids = {m.tool_id for m in reg.list_metadata()}
    assert len(ids) == 35
    assert "micromort_mortality_risk_calculator" in ids

    calc = MicromortMortalityRiskCalculator()

    # 1. Law 3 rejection on bare number without explicit unit
    rej = calc.calculate({"age": 35, "region": "PT_EU"})
    assert rej.status == CalcStatus.REJECTED
    assert "unit" in (rej.rejection_reason or "").lower()

    # 2. Gompertz monotonic baseline check (Age 75 > Age 25 in PT_EU & US)
    r25 = calc.calculate({"age": {"value": 25, "unit": "years"}, "sex": "male", "region": "PT_EU"})
    r75 = calc.calculate({"age": {"value": 75, "unit": "years"}, "sex": "male", "region": "PT_EU"})
    assert r25.status == CalcStatus.OK and r75.status == CalcStatus.OK
    assert r75.outputs["baseline_micromorts_per_day"] > r25.outputs["baseline_micromorts_per_day"] * 20
    assert r25.outputs["remaining_life_expectancy_years"] > r75.outputs["remaining_life_expectancy_years"]

    # 3. ICRP Pub 103 radiation micromorts (12 mSv * 50 = 600 micromorts -> AMBER; 600 mSv -> ARS warning)
    r_rad = calc.calculate(
        {
            "age": {"value": 40, "unit": "years"},
            "sex": "female",
            "region": "US",
            "radiation_dose": {"value": 12.0, "unit": "mSv"},
        }
    )
    assert r_rad.status == CalcStatus.OK
    assert r_rad.outputs["scenario_added_micromorts"] == 600.0
    assert r_rad.safety_classification == SafetyClassification.AMBER

    r_ars = calc.calculate(
        {
            "age": {"value": 40, "unit": "years"},
            "radiation_dose": {"value": 600.0, "unit": "mSv"},
        }
    )
    assert any("ARS" in w for w in r_ars.warnings)

    # 4. Indoor generator CO exposure -> BLACK hard stop
    r_co = calc.calculate(
        {
            "age": {"value": 35, "unit": "years"},
            "hazard_key": "indoor_generator_co_hour",
            "exposure_units": {"value": 1.0, "unit": "dimensionless"},
        }
    )
    assert r_co.safety_classification == SafetyClassification.BLACK
    assert any("NEVER" in w for w in r_co.warnings)


def test_unified_mega_encyclopedia_subsecond_search_decompression_and_api(tmp_path: Path) -> None:
    app = create_app(db_path=tmp_path / "aegis_test.db", maps_store_path=tmp_path / "maps.json")
    enc_db = tmp_path / "fixture_mega_enc.db"
    _create_fixture_encyclopedia_db(enc_db)

    engine = UnifiedEncyclopediaEngine(
        storage=app.state.storage,
        retriever=KiwixZimLibrary(zim_dir=tmp_path / "empty_zims") and app.state.storage and None,  # replaced below
        zim_library=KiwixZimLibrary(zim_dir=tmp_path / "empty_zims"),
        encyclopedia_db_path=enc_db,
    )
    from edge_runtime.retrieval.hybrid import HybridRetriever

    engine.retriever = HybridRetriever(app.state.storage)

    # 1. Sub-100ms search across bilingual PT + EN distilled FTS5 + Tier 1-3 primary records
    res_pt = engine.search("pasta termica bateria portatil", category="repair", language="pt", country="PT", ui_lang="pt-PT")
    assert res_pt["elapsed_ms"] < 100.0
    assert res_pt["count"] >= 1
    top_pt = res_pt["results"][0]
    assert top_pt["source_id"] == "ifixitpt"
    assert "Pasta Térmica" in top_pt["title"]

    # 2. Full zlib article reader decompression (< 10 ms)
    full_art = engine.read_article(
        ref_type="sqlite",
        source_id=top_pt["source_id"],
        article_key=top_pt["article_key"],
        country="PT",
        ui_lang="pt-PT",
    )
    assert full_art is not None
    assert "isopropílico a 99%" in full_art["full_text"]
    assert "CC BY-NC-SA" in full_art["license_notice"]

    # 3. Foreign-agency localization bridge on FEMA Ready.gov for Portugal (`ANEPC`)
    res_fema = engine.search("flood preparedness generator outdoors", category="emergency", country="PT", ui_lang="pt-PT")
    assert res_fema["count"] >= 1

    # 4. Verify FastAPI `/api/library/mega/stats`, `/api/library/mega/search`, `/api/reference/micromorts`, and `/api/ask` Micromort dispatch
    with TestClient(app) as client:
        st_r = client.get("/api/library/mega/stats")
        assert st_r.status_code == 200
        assert st_r.json()["tier1_3_verified_records"] > 0
        assert len(st_r.json()["pillars"]) == 14

        mm_r = client.get("/api/reference/micromorts")
        assert mm_r.status_code == 200
        assert "PT_EU" in mm_r.json()["regions"]
        assert "radiation_msv" in mm_r.json()["benchmarks"]

        srch_r = client.get("/api/library/mega/search?q=PMR446&country=PT&lang=en")
        assert srch_r.status_code == 200
        assert srch_r.json()["elapsed_ms"] < 250.0
        assert srch_r.json()["count"] >= 1

        ask_mm = client.post(
            "/api/ask",
            json={
                "query": "How many micromorts is 10 mSv radiation exposure for a 35 years old man?",
                "profile": "REFERENCE",
                "jurisdiction": "PT",
                "language": "en",
            },
        )
        assert ask_mm.status_code == 200
        body = ask_mm.json()
        assert body["tool_result"]["tool_id"] == "micromort_mortality_risk_calculator"
        assert body["tool_result"]["outputs"]["scenario_added_micromorts"] == 500.0


def test_playwright_e2e_mega_library_14_pillars_reader_modal_and_micromort_calculator(tmp_path: Path) -> None:
    import socket
    import threading
    import time
    import uvicorn
    from playwright.sync_api import expect, sync_playwright

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    app = create_app(db_path=tmp_path / "e2e_v8.db", maps_store_path=tmp_path / "e2e_maps.json")
    cfg = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(cfg)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    time.sleep(0.8)

    base_url = f"http://127.0.0.1:{port}"
    external_requests: list[str] = []
    console_errors: list[str] = []

    try:
        from tests.integration.test_phase4_app_and_e2e import _find_cached_chromium

        chromium_exe = _find_cached_chromium()
        with sync_playwright() as p:
            launch_kwargs = {"headless": True}
            if chromium_exe:
                launch_kwargs["executable_path"] = chromium_exe
            browser = p.chromium.launch(**launch_kwargs)
            page = browser.new_page(viewport={"width": 1360, "height": 900})
            page.on(
                "request",
                lambda req: external_requests.append(req.url)
                if not req.url.startswith((base_url, "data:", "blob:"))
                else None,
            )
            page.on("pageerror", lambda err: console_errors.append(str(err)))

            page.goto(base_url, wait_until="networkidle")
            page.click("#nav-library")
            page.wait_for_selector("#sec-library.active")
            expect(page.locator("#mega-total-count")).to_contain_text("Offline Articles")

            # Test Medical search + Full-Article Reader Modal
            page.click("[data-libcat='medical']")
            page.fill("#lib-search-input", "anaphylaxis epinephrine")
            page.click("#lib-search-btn")
            page.wait_for_selector("#lib-results .lib-read-full-btn")
            expect(page.locator("#lib-speed-badge")).to_contain_text("ms")
            page.click("#lib-results .lib-read-full-btn >> nth=0")
            page.wait_for_selector("#article-reader-modal", state="visible")
            expect(page.locator("#article-reader-body")).not_to_be_empty()
            page.click("#close-article-reader-btn")

            # Test Micromort Calculator #32 in Calculators UI
            page.click("#nav-calculators")
            page.wait_for_selector("#sec-calculators.active")
            page.select_option("#calc-all-select", "micromort_mortality_risk_calculator")
            page.click("#run-generic-calc-btn")
            expect(page.locator("#calc-output")).to_contain_text("600")

            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=5.0)

    assert external_requests == [], f"External requests detected: {external_requests}"
    assert console_errors == [], f"Console errors detected: {console_errors}"

