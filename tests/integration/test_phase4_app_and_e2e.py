"""Phase 4 Verification Tests: Offline FastAPI App, LAN Auth/RBAC, Concurrency & Playwright E2E."""

from __future__ import annotations

import concurrent.futures
import shutil
import socket
import threading
import time
from pathlib import Path

import pytest
import uvicorn
from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright

from edge_runtime.ui.app import create_app

pytestmark = pytest.mark.phase4

ROOT = Path(__file__).resolve().parent.parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"
STATIC_DIR = ROOT / "edge_runtime" / "ui" / "static"


def _find_cached_chromium() -> str | None:
    cache_dir = Path.home() / "Library" / "Caches" / "ms-playwright"
    if not cache_dir.exists():
        return None
    for name in ("chrome-headless-shell", "Chromium"):
        matches = list(cache_dir.glob(f"**/{name}"))
        if matches:
            return str(matches[0])
    return None


def _get_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def test_zero_external_asset_urls_in_static_ui() -> None:
    """Law 7: Static HTML/CSS/JS must contain ZERO external CDN, font, or HTTP/HTTPS URLs."""
    for f in STATIC_DIR.iterdir():
        if f.suffix in (".html", ".css", ".js"):
            text = f.read_text(encoding="utf-8")
            assert "https://" not in text and "http://" not in text, (
                f"External URL found in offline static asset {f.name}"
            )


def test_lan_opt_in_authentication_and_rbac_and_llm_disabled_mode(tmp_path: Path) -> None:
    """Section 8.7 & Scenario #34: Unauthenticated LAN access must be blocked; LLM-disabled mode must work."""
    db_copy = tmp_path / "lan.db"
    shutil.copy2(SEED_DB, db_copy)

    # 1. Default app (allow_lan=False) rejects simulated remote LAN IP
    app_local = create_app(db_path=db_copy, allow_lan=False, disable_llm=True)
    with TestClient(app_local) as client:
        r_local = client.get("/api/emergency/guides")
        assert r_local.status_code == 200
        assert "default-src 'self'" in r_local.headers["content-security-policy"]

        r_remote_denied = client.get("/api/emergency/guides", headers={"X-AEGIS-Simulated-Client": "192.168.1.44"})
        assert r_remote_denied.status_code == 403

        # LLM disabled mode still answers Emergency + Reference queries cleanly
        r_ask = client.post(
            "/api/ask",
            json={"query": "What are Portugal PMR446 frequency limits?", "profile": "FULL"},
        )
        assert r_ask.status_code == 200
        body = r_ask.json()
        assert body["llm_used"] is False
        assert body["profile_used"] == "REFERENCE"
        assert any(c["doc_id"] == "ANACOM-PT-RADIO-2024" for c in body["citations"])

    # 2. Opt-in LAN mode requires token & restricts sensitive inventory mutations to admin role
    app_lan = create_app(db_path=db_copy, allow_lan=True, lan_token="secret-lan-token-2026", disable_llm=True)
    with TestClient(app_lan) as client:
        # Unauthenticated LAN client -> 401
        r_unauth = client.get("/api/emergency/guides", headers={"X-AEGIS-Simulated-Client": "192.168.1.50"})
        assert r_unauth.status_code == 401

        # Authenticated read-only LAN client -> 200 for reference, 403 for inventory write!
        lan_headers = {
            "X-AEGIS-Simulated-Client": "192.168.1.50",
            "X-AEGIS-LAN-Token": "secret-lan-token-2026",
        }
        assert client.get("/api/emergency/guides", headers=lan_headers).status_code == 200
        r_write_denied = client.post(
            "/api/inventory",
            headers=lan_headers,
            json={"item_id": "LAN-TEST-1", "category": "water", "name": "Water", "quantity": 10, "unit": "L"},
        )
        assert r_write_denied.status_code == 403

        # Admin LAN client -> 200
        admin_headers = {**lan_headers, "X-AEGIS-LAN-Role": "admin"}
        r_write_ok = client.post(
            "/api/inventory",
            headers=admin_headers,
            json={"item_id": "LAN-TEST-1", "category": "water", "name": "Water", "quantity": 10, "unit": "L"},
        )
        assert r_write_ok.status_code == 200


def test_maps_gpx_photo_tentative_and_concurrent_local_users(tmp_path: Path) -> None:
    db_copy = tmp_path / "conc.db"
    shutil.copy2(SEED_DB, db_copy)
    app = create_app(db_path=db_copy, disable_llm=True, maps_store_path=tmp_path / "wps.json")

    with TestClient(app) as client:
        # GPX export & re-import round-trip + map vintage disclosure
        gpx_resp = client.get("/api/maps/gpx")
        assert gpx_resp.status_code == 200
        assert "<gpx" in gpx_resp.text and "Lisboa" in gpx_resp.text

        imp = client.post("/api/maps/gpx/import", json={"gpx_xml": gpx_resp.text})
        assert imp.status_code == 200 and imp.json()["imported_count"] >= 4

        route = client.get("/api/maps/route?origin=WP-PT-LIS-01&dest=WP-PT-OPO-01")
        assert route.status_code == 200
        assert "OFFLINE STATIC MAP DATA" in route.json()["currency_warning"]

        # Photo upload must explicitly flag TENTATIVE_UNVERIFIED
        photo_resp = client.post(
            "/api/library/photo-inspect",
            files={"file": ("mushroom.jpg", b"\xff\xd8\xff\xe0dummy", "image/jpeg")},
        )
        assert photo_resp.status_code == 200
        assert photo_resp.json()["status"] == "TENTATIVE_UNVERIFIED"
        assert "CANNOT confirm" in photo_resp.json()["safety_notice"]

        # Concurrent local users (12 parallel requests across endpoints)
        def worker(idx: int) -> int:
            if idx % 3 == 0:
                return client.get("/api/emergency/guides?lang=pt").status_code
            if idx % 3 == 1:
                return client.get("/api/library/search?q=PMR446").status_code
            return client.post(
                "/api/calculators/pv_cold_voc_calculator",
                json={
                    "modules_in_series": 8,
                    "voc_stc": {"value": 45.0, "unit": "V"},
                    "beta_voc_pct_per_c": {"value": -0.30, "unit": "%/degC"},
                    "t_min": {"value": 0, "unit": "degC"},
                    "inverter_vmax_dc": {"value": 500, "unit": "V"},
                },
            ).status_code

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            codes = list(ex.map(worker, range(12)))
        assert all(c == 200 for c in codes)

        # Expanded 24-Domain Calculators, Structured Reference Tables & Consent-Gated Community Recovery
        calcs_resp = client.get("/api/calculators")
        assert calcs_resp.status_code == 200 and len(calcs_resp.json()) == 32
        assert client.get("/api/reference/crops").status_code == 200
        assert "potato" in client.get("/api/reference/crops").json()["crops"]
        ipm_resp = client.get("/api/reference/crop-diseases")
        assert ipm_resp.status_code == 200 and ipm_resp.json()["crop_lifecycles_count"] == 12
        assert "R600A" in client.get("/api/reference/refrigerants").json()["refrigerants"]
        assert "M10" in client.get("/api/reference/fasteners").json()["fasteners"]

        # Open-World DIY 4-Tier Fallback Ladder & Gap Logger
        diy_resp = client.post(
            "/api/diy/plan",
            json={"query": "Batata com fungo míldio sem produto comercial disponível", "austere_no_help_mode": True},
        )
        assert diy_resp.status_code == 200
        assert "agronomy_crop_disease_and_ipm" in diy_resp.json()["recommended_deterministic_tools"]
        assert client.get("/api/diy/gaps").status_code == 200

        # Encrypted Household Memory with Undo + Kiwix ZIM + MBTiles + Reasoning Trace in /api/ask
        m_add = client.post("/api/memory", json={"text": "Own Renault Zoe ZE40", "category": "equipment"})
        assert m_add.status_code == 200
        assert len(client.get("/api/memory").json()["notes"]) == 1
        assert client.post("/api/memory/undo").json()["undone"] is True
        assert len(client.get("/api/memory").json()["notes"]) == 0
        assert client.get("/api/library/zim/status").status_code == 200
        assert client.get("/api/maps/mbtiles").status_code == 200

        ask_trace = client.post("/api/ask", json={"query": "Portugal PMR446 radio frequency limits", "profile": "REFERENCE"})
        assert ask_trace.status_code == 200
        assert len(ask_trace.json()["reasoning_trace"]) >= 2
        assert len(ask_trace.json()["cited_passages"]) >= 1

        # Community check-in MUST reject consent_recorded=False (Domain 24 privacy)
        r_no_consent = client.post(
            "/api/community/members",
            json={"member_id": "C-1", "display_name": "Resident X", "consent_recorded": False},
        )
        assert r_no_consent.status_code == 400
        r_ok_consent = client.post(
            "/api/community/members",
            json={
                "member_id": "C-2",
                "display_name": "Dona Maria",
                "consent_recorded": True,
                "medical_power_dependency": True,
                "status": "NEEDS_ASSISTANCE",
                "pmr446_channel": 7,
            },
        )
        assert r_ok_consent.status_code == 200
        bundle = client.get("/api/community/bundle").json()
        assert len(bundle["power_priority_tiers"]) == 4
        assert bundle["members"][0]["display_name"] == "Dona Maria"

        health = client.get("/api/health").json()
        assert health["deterministic_calculators_count"] == 32
        assert health["fault_trees_count"] >= 8
        assert len(health["modular_domain_packs"]) == 12
        assert all(p["valid"] for p in health["modular_domain_packs"])
        assert health["coverage"]["verified_with_restrictions"] == 24


def test_playwright_e2e_offline_ui_accessibility_fault_tree_and_zero_external_requests(tmp_path: Path) -> None:
    """Live Playwright headless Chromium E2E test against local Uvicorn (LLM disabled, zero external URLs)."""
    db_copy = tmp_path / "e2e.db"
    shutil.copy2(SEED_DB, db_copy)
    port = _get_free_port()
    app = create_app(db_path=db_copy, disable_llm=True, maps_store_path=tmp_path / "e2e_wps.json")

    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    server.install_signal_handlers = lambda: None  # type: ignore[method-assign]
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    # Wait for local Uvicorn startup
    deadline = time.time() + 10.0
    while not server.started and time.time() < deadline:
        time.sleep(0.05)
    assert server.started, "Local Uvicorn server failed to start"

    base_url = f"http://127.0.0.1:{port}"
    external_requests: list[str] = []
    console_errors: list[str] = []

    try:
        chromium_exe = _find_cached_chromium()
        with sync_playwright() as p:
            launch_kwargs = {"headless": True}
            if chromium_exe:
                launch_kwargs["executable_path"] = chromium_exe
            browser = p.chromium.launch(**launch_kwargs)
            context = browser.new_context(viewport={"width": 1280, "height": 840})
            page = context.new_page()
            page.set_default_timeout(8000)

            page.on(
                "request",
                lambda req: external_requests.append(req.url)
                if not req.url.startswith((base_url, "data:", "blob:"))
                else None,
            )
            page.on("pageerror", lambda err: console_errors.append(str(err)))

            # 1. Load Emergency Dashboard (Zero-LLM)
            page.goto(base_url, wait_until="networkidle")
            page.wait_for_selector("#emergency-guides-grid article")
            assert "112" in page.inner_text("#emergency-contacts")
            assert "808 24 24 24" in page.inner_text("#emergency-contacts")

            # Switch to Portuguese (PT-PT)
            page.select_option("#lang-select", "pt-PT")
            expect(page.locator("#emergency-guides-grid")).to_contain_text("Hemorragia")

            # Accessibility toggles: Large Text + High Contrast
            page.click("#toggle-text-btn")
            page.click("#toggle-contrast-btn")
            assert "large-text" in (page.get_attribute("body", "class") or "")
            assert "high-contrast" in (page.get_attribute("body", "class") or "")

            # 2. Keyboard navigation to Ask AEGIS (Alt+2) & source provenance inspection
            page.keyboard.press("Alt+2")
            page.wait_for_selector("#sec-ask.active")
            page.fill("#ask-query", "What are Portugal ANACOM PMR446 frequency limits?")
            page.click("#ask-submit-btn")
            page.wait_for_selector("#ask-result-card", state="visible")
            assert "ANACOM-PT-RADIO-2024" in page.inner_text("#ask-output")

            # Click source citation button -> inspects provenance in Library
            page.click("#ask-citations button.citation-link")
            page.wait_for_selector("#source-modal", state="visible")
            assert "ANACOM-PT-RADIO-2024" in page.inner_text("#source-modal-content")

            # 3. Diagnostics Fault-Tree Stepper: verify prerequisite interlock & SQLite persistence
            page.click("#nav-diagnostics")
            page.wait_for_selector("#diag-tree-select option", state="attached")
            page.select_option("#diag-tree-select", "FT-INVERTER-IGBT-REPLACE")
            page.click("#diag-start-btn")
            page.wait_for_selector("#step-isolate_all_sources")

            # Attempting to complete locked Step 4 before Step 1 MUST remain LOCKED
            page.click("#step-install_verified_igbt .complete-node-btn")
            expect(page.locator("#msg-install_verified_igbt")).to_contain_text("INTERLOCK BLOCKED")

            # Complete Step 1 properly -> Step 2 unlocks to READY!
            page.check("#step-isolate_all_sources input[type='checkbox']")
            page.click("#step-isolate_all_sources .complete-node-btn")
            page.wait_for_selector("#step-isolate_all_sources.node-COMPLETED")
            page.wait_for_selector("#step-verify_dc_bus_discharged.node-READY")

            # 4. Deterministic Calculator (PV Cold Voc BLACK overvoltage)
            page.click("#nav-calculators")
            page.click("#run-pv-btn")
            expect(page.locator("#calc-output")).to_contain_text("BLACK")

            # 5. Offline Maps & System Health
            page.click("#nav-maps")
            expect(page.locator("#map-vintage-banner")).to_contain_text("WGS84")
            page.click("#nav-health")
            expect(page.locator("#health-json")).to_contain_text("seed_pack_integrity")

            # 6. Quick-Jump Omnibar ('/'), Dynamic 31-Calculator Form, DIY Tier Cards, Route Plot & Night Mode
            page.keyboard.press("/")
            page.fill("#global-quick-search", "mortar")
            page.wait_for_selector("#omnibar-results .omnibar-item", state="visible")
            expect(page.locator("#omnibar-results")).to_contain_text("FM-CONST-01")
            page.click("#omnibar-results .omnibar-item >> nth=0")
            page.wait_for_selector("#fm-detail-reader .dossier-box", state="visible")
            expect(page.locator("#fm-detail-reader")).to_contain_text("NHL 3.5")

            # Clinical sub-tab & Drug Comparison renders structured HTML table (zero raw JSON dump)
            page.click("[data-wbpanel='wb-clinical']")
            page.click("#clin-compare-btn")
            expect(page.locator("#clin-output table.data-table")).to_contain_text("Paracetamol")

            # Dynamic Calculator Form syncs inputs to JSON and renders KPI tiles
            page.click("#nav-calculators")
            page.select_option("#calc-all-select", "two_stroke_fuel_and_engine_diag_calculator")
            page.fill("#dyn-calc-fuel_volume", "10")
            page.click("#run-generic-calc-btn")
            expect(page.locator("#calc-output")).to_contain_text("200")

            # Night mode toggle & desktop horizontal-overflow check
            page.click("#toggle-dark-btn")
            assert "dark-mode" in (page.get_attribute("body", "class") or "")
            desktop_overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            assert desktop_overflow <= 2, f"Desktop horizontal overflow detected: {desktop_overflow}px"

            # 7. Responsive mobile layout & zero horizontal overflow check (390x844)
            page.set_viewport_size({"width": 390, "height": 844})
            page.click("#nav-emergency")
            page.wait_for_selector("#sec-emergency.active")
            mobile_overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            assert mobile_overflow <= 2, f"Mobile horizontal overflow detected: {mobile_overflow}px"

            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=5.0)

    assert external_requests == [], f"AIR-GAP UI VIOLATION — external requests detected: {external_requests}"
    assert console_errors == [], f"Browser JS runtime errors: {console_errors}"
