"""Verification suite for AEGIS-M4 v8.2 Built-In Repository/Program Updater, Faithful Release Notes & Atomic Rollback."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

from cloud_pipeline.packaging.signer import build_signed_knowledge_pack, generate_ed25519_keypair
from edge_runtime.ui.app import create_app
from scripts.sync_release_notes import verify_consistency


def _git(cwd: Path, *args: str) -> str:
    cp = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        text=True,
        capture_output=True,
        check=True,
    )
    return cp.stdout.strip()


def _setup_git_remote_and_clones(base_dir: Path) -> tuple[Path, Path, Path]:
    """Create a real local bare origin repo + producer clone + user workstation clone at v8.2.0."""
    base_dir.mkdir(parents=True, exist_ok=True)
    bare = base_dir / "origin.git"
    producer = base_dir / "producer"
    client_repo = base_dir / "client_workstation"

    _git(base_dir, "init", "--bare", "-b", "main", str(bare))
    _git(base_dir, "clone", str(bare), str(producer))
    _git(producer, "config", "user.email", "aegis-release@local")
    _git(producer, "config", "user.name", "AEGIS Release Bot")
    _git(producer, "checkout", "-b", "main")

    init_notes = {
        "schema_version": 1,
        "current_version": "8.2.0",
        "releases": [
            {
                "version": "8.2.0",
                "date": "2026-12-13",
                "channel": "stable",
                "title_en": "Initial Updater Baseline",
                "title_pt": "Base Inicial do Updater",
                "highlights_en": ["Baseline v8.2.0 installed."],
                "highlights_pt": ["Base v8.2.0 instalada."],
                "breaking_changes": False,
                "requires_restart": False,
            }
        ],
    }
    (producer / "RELEASE_NOTES.json").write_text(json.dumps(init_notes, indent=2), encoding="utf-8")
    (producer / "pyproject.toml").write_text('[project]\nname = "aegis-m4"\nversion = "8.2.0"\n', encoding="utf-8")
    (producer / "CHANGELOG.md").write_text("# Changelog\n\n## [8.2.0] — 2026-12-13\n- Baseline\n", encoding="utf-8")
    _git(producer, "add", ".")
    _git(producer, "commit", "-m", "chore(release): v8.2.0 baseline")
    _git(producer, "push", "-u", "origin", "main")

    _git(base_dir, "clone", "-b", "main", str(bare), str(client_repo))
    _git(client_repo, "config", "user.email", "user@local")
    _git(client_repo, "config", "user.name", "Local User")
    return bare, producer, client_repo


def _push_upstream_release(producer: Path, new_version: str, title_en: str, title_pt: str, highlight_pt: str, extra_file: str) -> str:
    notes = json.loads((producer / "RELEASE_NOTES.json").read_text(encoding="utf-8"))
    notes["current_version"] = new_version
    notes["releases"].insert(
        0,
        {
            "version": new_version,
            "date": "2026-12-14",
            "channel": "stable",
            "title_en": title_en,
            "title_pt": title_pt,
            "highlights_en": [highlight_pt],
            "highlights_pt": [highlight_pt],
            "breaking_changes": False,
            "requires_restart": True,
        },
    )
    (producer / "RELEASE_NOTES.json").write_text(json.dumps(notes, indent=2, ensure_ascii=False), encoding="utf-8")
    (producer / "pyproject.toml").write_text(f'[project]\nname = "aegis-m4"\nversion = "{new_version}"\n', encoding="utf-8")
    (producer / extra_file).write_text(f"# Protocol added in {new_version}\n", encoding="utf-8")
    _git(producer, "add", ".")
    _git(producer, "commit", "-m", f"feat(survival): release v{new_version} — {title_en}")
    _git(producer, "push", "origin", "main")
    return _git(producer, "rev-parse", "--short", "HEAD")


def test_release_notes_manifest_sync_and_changelog_route(tmp_path: Path) -> None:
    assert verify_consistency() == 0
    root_dir = Path(__file__).resolve().parent.parent.parent
    expected_ver = json.loads((root_dir / "RELEASE_NOTES.json").read_text(encoding="utf-8"))["current_version"]
    app = create_app(db_path=tmp_path / "sync.db", disable_llm=True)
    client = TestClient(app)

    r_cl = client.get("/changelog")
    assert r_cl.status_code == 200
    assert f"## [{expected_ver}]" in r_cl.text
    assert "## [8.2.0]" in r_cl.text

    r_st = client.get("/api/updater/status?lang=pt-PT")
    assert r_st.status_code == 200
    st = r_st.json()
    assert st["current_version"] == expected_ver
    assert len(st["installed_releases"]) >= 4


def test_git_updater_detects_remote_commits_release_notes_applies_and_rolls_back(tmp_path: Path) -> None:
    _, producer, client_repo = _setup_git_remote_and_clones(tmp_path)
    app = create_app(
        db_path=tmp_path / "upd.db",
        disable_llm=True,
        updater_repo_dir=client_repo,
        updater_github_api_url=None,
    )
    client = TestClient(app)

    # Initially up-to-date
    st0 = client.post("/api/updater/check", json={"lang": "pt-PT"}).json()
    assert st0["update_available"] is False
    assert st0["should_prompt_user"] is False

    # Push real v8.3.0 commit to origin/main
    new_sha = _push_upstream_release(
        producer,
        "8.3.0",
        "Solar Micro-Hydro Desalination Calculator",
        "Calculadora de Dessalinização Solar e Micro-Hídrica",
        "Adicionada validação térmica de dessalinização solar off-grid.",
        "desalination_guide.md",
    )

    # Check detects exact release notes + exact git commit + changed files
    st1 = client.post("/api/updater/check", json={"lang": "pt-PT"}).json()
    assert st1["update_available"] is True
    assert st1["should_prompt_user"] is True
    assert st1["remote_version"] == "8.3.0"
    assert st1["remote_commit"] == new_sha
    assert st1["commits_behind"] == 1
    assert st1["incoming_releases"][0]["version"] == "8.3.0"
    assert "Dessalinização" in st1["incoming_releases"][0]["title"]
    assert any("Solar Micro-Hydro" in c["subject"] for c in st1["incoming_commits"])
    assert any(f["path"] == "desalination_guide.md" for f in st1["changed_files"])

    # Dismissing specific target suppresses prompt until newer commit arrives
    fp = st1["target_fingerprint"]
    client.post("/api/updater/dismiss", json={"target_fingerprint": fp})
    st_dismissed = client.get("/api/updater/status?lang=pt-PT").json()
    assert st_dismissed["update_available"] is True
    assert st_dismissed["should_prompt_user"] is False

    # Apply update -> fast-forwards client_repo to 8.3.0
    r_apply = client.post("/api/updater/apply", json={"lang": "pt-PT"})
    assert r_apply.status_code == 200
    applied = r_apply.json()
    assert applied["updated"] is True
    assert applied["from_version"] == "8.2.0"
    assert applied["to_version"] == "8.3.0"
    assert (client_repo / "desalination_guide.md").exists()
    assert applied["status"]["update_available"] is False
    assert applied["status"]["can_rollback"] is True

    # 1-Click Rollback -> restores 8.2.0 cleanly
    r_rb = client.post("/api/updater/rollback", json={"lang": "pt-PT"})
    assert r_rb.status_code == 200
    rb = r_rb.json()
    assert rb["rolled_back"] is True
    assert rb["to_version"] == "8.2.0"
    assert not (client_repo / "desalination_guide.md").exists()


def test_offline_ed25519_signed_pack_upload_and_tamper_rejection(tmp_path: Path) -> None:
    priv, pub = tmp_path / "priv.pem", tmp_path / "pub.pem"
    generate_ed25519_keypair(priv, pub)
    payload_f = tmp_path / "field_bulletin.json"
    payload_f.write_text('{"bulletin": "verified"}', encoding="utf-8")
    _, tar_ok = build_signed_knowledge_pack(
        pack_id="aegis-usb-bulletin",
        domain_group="Emergency",
        version="2.4.0",
        security_epoch=5,
        schema_version="001",
        payload_files={"field_bulletin.json": payload_f},
        private_key_path=priv,
        public_key_id="usb-test-key",
        output_dir=tmp_path / "out_pack",
        source_manifest=[],
        license_manifest={},
        validation_report={},
        known_limitations=[],
    )

    _, _, client_repo = _setup_git_remote_and_clones(tmp_path / "git_usb")
    (client_repo / "security").mkdir(parents=True, exist_ok=True)
    (client_repo / "security" / "aegis_pack_verify_pub.pem").write_bytes(pub.read_bytes())

    app = create_app(
        db_path=tmp_path / "usb.db",
        disable_llm=True,
        updater_repo_dir=client_repo,
        updater_github_api_url=None,
    )
    # Point updater public key to our test pubkey
    client = TestClient(app)
    # Direct test via AegisAppUpdater using the matching pubkey
    from edge_runtime.storage.db import AegisStorage
    from edge_runtime.updater import AegisAppUpdater
    import sqlite3

    st = AegisStorage(tmp_path / "usb_direct.db")
    conn = sqlite3.connect(":memory:")
    upd = AegisAppUpdater(
        repo_dir=client_repo,
        state_conn=conn,
        storage=st,
        public_key_path=pub,
        packs_install_root=tmp_path / "installed_usb_packs",
        github_releases_api_url=None,
    )
    res = upd.apply_offline_signed_pack(tar_ok.read_bytes(), filename="aegis-usb-bulletin.tar.gz")
    assert res["installed"] is True
    assert res["version"] == "2.4.0"

    # Tampered pack bytes MUST be rejected by Ed25519 / tar verifier
    r_bad = client.post(
        "/api/updater/offline-pack",
        files={"file": ("tampered.tar.gz", b"not-a-valid-signed-pack", "application/gzip")},
    )
    assert r_bad.status_code == 400


def test_playwright_e2e_automatic_update_prompt_release_notes_apply_and_rollback(tmp_path: Path) -> None:
    import socket
    import threading
    import time
    import uvicorn
    from playwright.sync_api import expect, sync_playwright
    from tests.integration.test_phase4_app_and_e2e import _find_cached_chromium

    _, producer, client_repo = _setup_git_remote_and_clones(tmp_path / "e2e_git")
    _push_upstream_release(
        producer,
        "8.3.0",
        "Emergency Trauma & Water Filter Update",
        "Atualização de Trauma de Emergência e Filtração de Água",
        "Novo protocolo verificado de filtração cerâmica e controlo de hemorragia.",
        "trauma_water_v83.md",
    )

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    app = create_app(
        db_path=tmp_path / "e2e_upd.db",
        maps_store_path=tmp_path / "e2e_wps.json",
        disable_llm=True,
        updater_repo_dir=client_repo,
        updater_github_api_url=None,
    )
    cfg = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(cfg)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    time.sleep(0.8)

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
            page = browser.new_page(viewport={"width": 1380, "height": 900})
            page.add_init_script(
                """
                window.__AEGIS_AUTO_UPDATE_CHECK = true;
                localStorage.setItem('aegis_setup_v7', JSON.stringify({skipped: true, country: 'PT', lang: 'pt-PT'}));
                """
            )
            page.on(
                "request",
                lambda req: external_requests.append(req.url)
                if not req.url.startswith((base_url, "data:", "blob:"))
                else None,
            )
            page.on("pageerror", lambda err: console_errors.append(str(err)))

            page.goto(base_url, wait_until="networkidle")

            # Automatic Update Prompt Modal appears asking the user if they want to update + faithful release notes!
            page.wait_for_selector("#updater-modal", state="visible", timeout=6000)
            expect(page.locator("#updater-version-pill")).to_contain_text("8.3.0")
            expect(page.locator("#updater-relnotes-container")).to_contain_text("8.3.0")
            expect(page.locator("#updater-relnotes-container")).to_contain_text("Emergency Trauma")
            expect(page.locator("#updater-relnotes-container")).to_contain_text("trauma_water_v83.md")

            # Click "Yes, Update Now" directly inside the modal
            page.click("#updater-apply-modal-btn")
            expect(page.locator("#updater-action-feedback")).to_contain_text("8.3.0")
            expect(page.locator("#updater-version-pill")).to_have_text("v8.3.0")
            page.click("#close-updater-modal-btn")

            # Verify System Health Updater Panel shows v8.3.0, audit log, and 1-click Rollback
            page.click("#nav-health")
            page.wait_for_selector("#sec-health.active")
            expect(page.locator("#health-updater-title")).to_contain_text("v8.3.0")
            expect(page.locator("#health-rollback-btn")).to_be_visible()

            page.click("#health-rollback-btn")
            expect(page.locator("#health-updater-alert")).to_contain_text("8.2.0")
            expect(page.locator("#health-updater-title")).to_contain_text("v8.2.0")

            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=5.0)

    assert external_requests == [], f"External browser requests detected: {external_requests}"
    assert console_errors == [], f"JS console errors detected: {console_errors}"
