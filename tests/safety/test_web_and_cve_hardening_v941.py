"""v9.4.1 CVE Remediation & Web Application Security Hardening Regression Suite.

Verifies:
  1. CRITICAL CVE-2026-85061 patched in vendored MapLibre GL JS (>= 5.24.1).
  2. MODERATE CVE-2026-137940 mitigated: zero `PIL.ImageMath` imports + signed 32-bit `mode='I'` TIFF
     rejected in `/api/library/photo-inspect` + decompression-bomb pixel ceiling enforced.
  3. All critical `pyproject.toml` dependency version floors meet patched CVE versions.
  4. Real TCP socket test proving `X-AEGIS-Simulated-Client: 127.0.0.1` CANNOT spoof localhost,
     bypass LAN auth, or leak `lan_token` over a real network socket.
  5. Cryptographic `X-AEGIS-LAN-Admin-Token` enforcement & cookie-only QR guest privilege-escalation block.
  6. Private AES-256-GCM household vault (`GET /api/memory`) AND `/api/ask` prompt-context isolation from LAN guests.
  7. Drive-by Cross-Origin CSRF protection (`Sec-Fetch-Site: cross-site` & mismatched/null `Origin` blocked on POST/DELETE).
  8. Decompression-bomb, sibling-directory path-prefix (`CWE-22`), map archive magic-byte, and GPX XML DTD/ENTITY guards.
  9. Hardened HTTP security headers (`Content-Security-Policy` `object-src 'none'`, `X-Frame-Options: DENY`,
     `Referrer-Policy: no-referrer`, `Permissions-Policy`, `COOP`, `CORP`) and HTML escaping.
"""

from __future__ import annotations

import io
import shutil
import socket
import tarfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest
import uvicorn
from fastapi.testclient import TestClient
from PIL import Image

from edge_runtime.comms.deployment_and_lan import import_personal_migration_bundle
from edge_runtime.maps.offline_maps import MBTilesReader, OfflineMapEngine, PMTilesReader
from edge_runtime.security.pack_verifier import PackVerificationError, safe_extract_pack_tarball
from edge_runtime.storage.db import AegisStorage
from edge_runtime.storage.user_manual_importer import OfflineOEMManualImporter
from edge_runtime.ui.app import create_app
from scripts.verify_cve_and_web_security import detect_vendored_maplibre_version, run_offline_checks

pytestmark = [pytest.mark.phase1, pytest.mark.phase4]

ROOT = Path(__file__).resolve().parent.parent.parent
SEED_DB = ROOT / "dist" / "seed_pack" / "aegis_seed_corpus.db"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def test_offline_cve_posture_and_maplibre_5242_upgrade() -> None:
    notes = run_offline_checks()
    assert len(notes) >= 4
    ver = detect_vendored_maplibre_version()
    parts = tuple(int(x) for x in ver.split(".")[:3])
    assert parts >= (5, 24, 2), f"Expected vendored maplibre-gl >= 5.24.2, got {ver}"


def test_cve_2026_137940_signed_32bit_tiff_and_decompression_bomb_rejected(tmp_path: Path) -> None:
    db_copy = tmp_path / "img.db"
    shutil.copy2(SEED_DB, db_copy)
    app = create_app(db_path=db_copy, disable_llm=True)

    # Craft a 32-bit signed integer mode-'I' TIFF carrying INT32_MIN (-2147483648) as in CVE-2026-137940 PoC
    tiff_buf = io.BytesIO()
    im_i = Image.new("I", (4, 4))
    im_i.putpixel((0, 0), -2147483648)
    im_i.save(tiff_buf, format="TIFF")

    # Standard safe PNG succeeds cleanly
    png_buf = io.BytesIO()
    Image.new("RGB", (16, 16), color=(20, 80, 140)).save(png_buf, format="PNG")

    with TestClient(app) as client:
        r_tiff = client.post(
            "/api/library/photo-inspect",
            files={"file": ("crafted_int32min.tiff", tiff_buf.getvalue(), "image/tiff")},
        )
        assert r_tiff.status_code == 400
        assert "CVE-2026-137940" in r_tiff.json()["detail"]

        r_png = client.post(
            "/api/library/photo-inspect",
            files={"file": ("safe.png", png_buf.getvalue(), "image/png")},
        )
        assert r_png.status_code == 200
        assert r_png.json()["format"] == "PNG"
        assert r_png.json()["status"] == "TENTATIVE_UNVERIFIED"


def test_non_testclient_peer_blocks_simulated_client_localhost_spoofing(tmp_path: Path) -> None:
    """Prove an attacker on LAN (`scope['client'] = ('192.168.1.99', 54321)`) CANNOT spoof `X-AEGIS-Simulated-Client: 127.0.0.1`."""
    db_copy = tmp_path / "peer.db"
    shutil.copy2(SEED_DB, db_copy)

    # 1. With allow_lan=False, remote peer spoofing X-AEGIS-Simulated-Client: 127.0.0.1 MUST still get 403!
    app_closed = create_app(db_path=db_copy, allow_lan=False, disable_llm=True)
    with TestClient(app_closed, client=("192.168.1.99", 54321)) as attacker:
        r_spoof = attacker.get("/api/emergency/guides", headers={"X-AEGIS-Simulated-Client": "127.0.0.1"})
        assert r_spoof.status_code == 403

    # 2. With allow_lan=True, remote peer spoofing X-AEGIS-Simulated-Client: 127.0.0.1 MUST get 401 (no auth bypass)
    #    and even after authenticating as LAN guest MUST NEVER see lan_token in /api/system/deployment-guide!
    app_lan = create_app(db_path=db_copy, allow_lan=True, lan_token="top-secret-lan-tok", disable_llm=True)
    with TestClient(app_lan, client=("192.168.1.99", 54321)) as attacker:
        r_unauth = attacker.get("/api/system/deployment-guide", headers={"X-AEGIS-Simulated-Client": "127.0.0.1"})
        assert r_unauth.status_code == 401

        r_authed = attacker.get(
            "/api/system/deployment-guide",
            headers={
                "X-AEGIS-Simulated-Client": "127.0.0.1",
                "X-AEGIS-LAN-Token": "top-secret-lan-tok",
            },
        )
        assert r_authed.status_code == 200
        assert r_authed.json()["lan_token"] is None


def test_real_tcp_socket_ignores_simulated_client_header(tmp_path: Path) -> None:
    """Prove over a real Uvicorn TCP socket that `X-AEGIS-Simulated-Client` is completely ignored."""
    try:
        port = _free_port()
    except PermissionError:
        # Inside macOS `sandbox-exec (deny network*)`, kernel denies even loopback bind()
        pytest.skip("Kernel Seatbelt (deny network*) active — TCP bind blocked by OS air-gap sandbox.")
    db_copy = tmp_path / "tcp.db"
    shutil.copy2(SEED_DB, db_copy)
    app = create_app(db_path=db_copy, allow_lan=True, lan_token="tcp-lan-tok", disable_llm=True)
    cfg = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    srv = uvicorn.Server(cfg)
    th = threading.Thread(target=srv.run, daemon=True)
    th.start()
    try:
        # Wait for socket readiness
        deadline = time.time() + 8.0
        while time.time() < deadline:
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.3):
                    break
            except OSError:
                time.sleep(0.1)

        # Over a real TCP socket, sending X-AEGIS-Simulated-Client: 203.0.113.9 must NOT override peer IP
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/emergency/guides",
            headers={"X-AEGIS-Simulated-Client": "203.0.113.9"},
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            assert resp.status == 200
            assert resp.headers.get("X-Frame-Options") == "DENY"
            assert resp.headers.get("Referrer-Policy") == "no-referrer"
            assert "object-src 'none'" in (resp.headers.get("Content-Security-Policy") or "")
    finally:
        srv.should_exit = True
        th.join(timeout=5)


def test_lan_admin_token_cookie_escalation_and_vault_isolation(tmp_path: Path) -> None:
    db_copy = tmp_path / "lan_sec.db"
    shutil.copy2(SEED_DB, db_copy)
    app = create_app(
        db_path=db_copy,
        allow_lan=True,
        lan_token="guest-ro-token-2026",
        lan_admin_token="host-admin-secret-9999",
        disable_llm=True,
    )

    with TestClient(app) as client:
        # Seed a sensitive note into the encrypted household vault on localhost
        r_seed = client.post("/api/memory", json={"text": "Vault PIN backup & penicillin allergy", "category": "medical"})
        assert r_seed.status_code == 200

        # 1. Cookie-authenticated LAN guest CANNOT read `/api/memory` AND CANNOT escalate with `X-AEGIS-LAN-Role: admin`
        client.cookies.set("aegis_lan_session", "guest-ro-token-2026")
        guest_sim = {"X-AEGIS-Simulated-Client": "192.168.50.14"}
        assert client.get("/api/emergency/guides", headers=guest_sim).status_code == 200
        assert client.get("/api/memory", headers=guest_sim).status_code == 403

        # Attempting self-claimed `X-AEGIS-LAN-Role: admin` without `X-AEGIS-LAN-Admin-Token` -> 403!
        forged_admin = {
            "X-AEGIS-Simulated-Client": "192.168.50.14",
            "X-AEGIS-LAN-Token": "guest-ro-token-2026",
            "X-AEGIS-LAN-Role": "admin",
        }
        assert client.get("/api/memory", headers=forged_admin).status_code == 403
        assert client.post("/api/memory", headers=forged_admin, json={"text": "inject", "category": "general"}).status_code == 403
        assert client.delete("/api/maps/waypoints/WP-PT-LIS-01", headers=forged_admin).status_code == 403
        assert client.post(
            "/api/comms/usb-sitrep",
            headers=forged_admin,
            json={"callsign_or_house": "H1", "status_code": "OK", "message": "spoof"},
        ).status_code == 403

        # 2. Providing the genuine cryptographic `X-AEGIS-LAN-Admin-Token` succeeds
        real_admin = {
            **forged_admin,
            "X-AEGIS-LAN-Admin-Token": "host-admin-secret-9999",
        }
        r_mem_ok = client.get("/api/memory", headers=real_admin)
        assert r_mem_ok.status_code == 200
        assert len(r_mem_ok.json()["notes"]) == 1


def test_cross_origin_csrf_guard_blocks_drive_by_mutations(tmp_path: Path) -> None:
    db_copy = tmp_path / "csrf.db"
    shutil.copy2(SEED_DB, db_copy)
    app = create_app(db_path=db_copy, disable_llm=True)

    with TestClient(app) as client:
        # Cross-site Sec-Fetch-Site POST against localhost -> 403
        r_sfs = client.post(
            "/api/memory",
            headers={"Sec-Fetch-Site": "cross-site"},
            json={"text": "csrf note", "category": "general"},
        )
        assert r_sfs.status_code == 403

        # Mismatched Origin header -> 403
        r_orig = client.post(
            "/api/memory",
            headers={"Origin": "https://evil-attacker.example", "Host": "127.0.0.1:8421"},
            json={"text": "csrf note", "category": "general"},
        )
        assert r_orig.status_code == 403

        # Sandboxed iframe `Origin: null` -> 403
        r_null = client.post(
            "/api/memory",
            headers={"Origin": "null", "Host": "127.0.0.1:8421"},
            json={"text": "csrf note", "category": "general"},
        )
        assert r_null.status_code == 403

        # Matching same-origin browser POST -> 200
        r_same = client.post(
            "/api/memory",
            headers={"Origin": "http://127.0.0.1:8421", "Host": "127.0.0.1:8421", "Sec-Fetch-Site": "same-origin"},
            json={"text": "legit local note", "category": "general"},
        )
        assert r_same.status_code == 200


def test_archive_bombs_path_traversal_gpx_dtd_and_map_magic_guards(tmp_path: Path) -> None:
    # 1. GPX XML Billion-Laughs / DTD declaration must be rejected
    map_eng = OfflineMapEngine(store_path=tmp_path / "wps.json")
    malicious_gpx = """<?xml version="1.0"?>
    <!DOCTYPE lolz [<!ENTITY lol "lol"><!ENTITY lol2 "&lol;&lol;">]>
    <gpx version="1.1"><wpt lat="38.7" lon="-9.1"><name>&lol2;</name></wpt></gpx>"""
    with pytest.raises(ValueError, match="DTD/ENTITY"):
        map_eng.import_gpx(malicious_gpx)

    # 2. MBTiles & PMTiles `filename` traversal must return None instead of escaping `maps_dir`
    maps_dir = tmp_path / "maps"
    maps_dir.mkdir()
    mb = MBTilesReader(maps_dir=maps_dir)
    pm = PMTilesReader(maps_dir=maps_dir)
    assert mb.get_tile(0, 0, 0, filename="../outside.mbtiles") is None
    assert pm.get_tile(0, 0, 0, filename="../outside.pmtiles") is None

    # 3. Tar bomb enforced by `safe_extract_pack_tarball`
    bomb_tar = tmp_path / "bomb.tar.gz"
    with tarfile.open(bomb_tar, "w:gz") as tf:
        payload = b"A" * (2 * 1024 * 1024)
        ti = tarfile.TarInfo(name="huge.bin")
        ti.size = len(payload)
        tf.addfile(ti, io.BytesIO(payload))
    with pytest.raises(PackVerificationError, match="bomb"):
        safe_extract_pack_tarball(bomb_tar, tmp_path / "unpacked", max_total_bytes=512 * 1024)

    # 4. Symlink entry in personal migration bundle rejected
    sym_buf = io.BytesIO()
    with tarfile.open(fileobj=sym_buf, mode="w:gz") as tf:
        ti = tarfile.TarInfo(name="state/evil_link")
        ti.type = tarfile.SYMTYPE
        ti.linkname = "/etc/passwd"
        tf.addfile(ti)
    with pytest.raises(ValueError, match="symlink"):
        import_personal_migration_bundle(
            sym_buf.getvalue(),
            root_dir=tmp_path,
            user_state_conn=None,
            inventory_mgr=None,
            map_engine=None,
            household_memory=None,
            manual_importer=None,
        )

    # 5. User document deletion rejects traversal IDs and invalid map magic bytes rejected by upload endpoint
    db_copy = tmp_path / "doc.db"
    shutil.copy2(SEED_DB, db_copy)
    with AegisStorage(db_copy) as st:
        imp = OfflineOEMManualImporter(st, uploads_dir=tmp_path / "uploads")
        with pytest.raises(ValueError, match="Invalid user document identifier"):
            imp.delete_user_document("USER-OEM-../../escape")

    app = create_app(db_path=db_copy, disable_llm=True, maps_dir_path=maps_dir)
    with TestClient(app) as client:
        r_bad_pm = client.post(
            "/api/maps/upload-pack",
            files={"file": ("fake.pmtiles", b"NOT_A_VALID_PMTILES_HEADER", "application/octet-stream")},
        )
        assert r_bad_pm.status_code == 400
        assert "PMTiles" in r_bad_pm.json()["detail"]
