"""Verification suite for AEGIS-M4 v9.1 Multi-OS Setup (macOS/Linux/Windows), Browser LAN Pairing, Zero-Internet LAN & Migration."""

from __future__ import annotations

import io
import json
import tarfile
from pathlib import Path

from fastapi.testclient import TestClient

from edge_runtime.ui.app import create_app


def test_ask_aegis_answers_platform_setup_lan_migration_and_offline_network_in_pt_and_en(tmp_path: Path) -> None:
    app = create_app(db_path=tmp_path / "self_doc.db", disable_llm=True)
    client = TestClient(app)

    cases = [
        (
            "Como faço o setup de um novo AEGIS em outro computador?",
            "pt-PT",
            "REC-FM-AEGIS-01",
            ("Windows", "Linux", "macOS", "install_aegis_windows.ps1", "install_full_aegis.sh"),
        ),
        (
            "E se quero que um dispositivo acesse a plataforma hospedada em outro computador na rede como é feito?",
            "pt-PT",
            "REC-FM-AEGIS-03",
            ("--lan", "8421", "X-AEGIS-LAN-Token", "New-NetFirewallRule"),
        ),
        (
            "E se quero migrar a plataforma para outro computador como é feito?",
            "pt-BR",
            "REC-FM-AEGIS-02",
            ("exFAT", "migration-bundle.tar.gz", "verify_pack_integrity.py"),
        ),
        (
            "E se preciso configurar uma nova LAN para fazer com que outros dispositivos conectem como é feito? (Windows / Linux / Macosx)",
            "pt-BR",
            "REC-FM-AEGIS-04",
            ("192.168.77.1", "nmcli", "New-NetIPAddress", "12V"),
        ),
        (
            "How do I set up AEGIS on a Windows 11 or Ubuntu Linux laptop and connect phones over offline LAN?",
            "en",
            "REC-FM-AEGIS-01",
            ("install_aegis_windows.ps1", "Linux", "exFAT"),
        ),
    ]

    for query, lang, expected_rec, required_terms in cases:
        r = client.post(
            "/api/ask",
            json={"query": query, "profile": "REFERENCE", "language": lang, "jurisdiction": "PT"},
        )
        assert r.status_code == 200
        body = r.json()
        assert body["abstained"] is False
        rec_ids = [p["record_id"] for p in body["cited_passages"]]
        assert expected_rec in rec_ids[:2], f"Expected {expected_rec} in top passages for {query!r}, got {rec_ids}"
        ans = body["answer_text"]
        for term in required_terms:
            assert term.lower() in ans.lower(), f"Missing {term!r} in answer for {query!r}"
        # Must NOT contain irrelevant potato/soil hallucinations
        assert "potato exhibition" not in ans.lower()

    # Mega Library sub-second search also retrieves FM-AEGIS-* manuals and reads full text
    srch = client.get("/api/library/mega/search?q=setup+novo+AEGIS+Windows+Linux+LAN&country=PT&lang=pt-PT")
    assert srch.status_code == 200
    s_hits = srch.json()["results"]
    assert any(h["article_key"].startswith("REC-FM-AEGIS-") for h in s_hits)
    art = client.get("/api/library/mega/article?ref_type=primary&source_id=NIST-SP800-184-CYBER&article_key=REC-FM-AEGIS-01")
    assert art.status_code == 200
    assert "install_aegis_windows.ps1" in art.json()["full_text"]


def test_browser_lan_qr_cookie_pairing_and_token_redaction(tmp_path: Path) -> None:
    app = create_app(
        db_path=tmp_path / "lan_browser.db",
        allow_lan=True,
        lan_token="shelter-lan-pin-7788",
        disable_llm=True,
    )
    client = TestClient(app)

    # 1. Localhost caller sees lan_token in deployment-guide; remote LAN client NEVER sees lan_token leaked
    g_local = client.get("/api/system/deployment-guide").json()
    assert g_local["allow_lan_active"] is True
    assert g_local["lan_token"] == "shelter-lan-pin-7788"
    assert "windows" in g_local["new_computer_setup_by_os"]
    assert "linux" in g_local["new_computer_setup_by_os"]
    assert "macos" in g_local["new_computer_setup_by_os"]

    # 2. Remote browser hitting GET / without token receives 401 Offline HTML Pairing Screen
    r_html_gate = client.get(
        "/",
        headers={"X-AEGIS-Simulated-Client": "192.168.77.22", "Accept": "text/html"},
    )
    assert r_html_gate.status_code == 401
    assert "Offline LAN Pairing Gate" in r_html_gate.text

    # 3. Remote browser scanning QR code `/?lan_token=...` gets 303 redirect + HttpOnly session cookie!
    r_pair = client.get(
        "/?lan_token=shelter-lan-pin-7788",
        headers={"X-AEGIS-Simulated-Client": "192.168.77.22", "Accept": "text/html"},
        follow_redirects=False,
    )
    assert r_pair.status_code == 303
    assert "aegis_lan_session" in r_pair.cookies

    # 4. Subsequent browser requests using only the session cookie succeed for reads, block mutations, and redact lan_token
    client.cookies.set("aegis_lan_session", "shelter-lan-pin-7788")
    r_home = client.get("/", headers={"X-AEGIS-Simulated-Client": "192.168.77.22", "Accept": "text/html"})
    assert r_home.status_code == 200
    assert "AEGIS-M4" in r_home.text

    g_remote = client.get("/api/system/deployment-guide", headers={"X-AEGIS-Simulated-Client": "192.168.77.22"}).json()
    assert g_remote["lan_token"] is None

    # Migration bundle download is blocked for non-admin LAN clients (protects personal vault!)
    r_mig_denied = client.get("/api/system/migration-bundle.tar.gz", headers={"X-AEGIS-Simulated-Client": "192.168.77.22"})
    assert r_mig_denied.status_code == 403


def test_personal_migration_bundle_export_import_roundtrip_and_tamper_rejection(tmp_path: Path) -> None:
    src_uploads = tmp_path / "src_uploads"
    src_app = create_app(
        db_path=tmp_path / "src.db",
        maps_store_path=tmp_path / "src_wps.json",
        uploads_dir=src_uploads,
        disable_llm=True,
    )
    src_client = TestClient(src_app)

    # Populate personal data on Source Computer A
    src_client.post(
        "/api/settings/profile",
        json={"country": "BR", "language": "pt-BR", "default_model_id": "", "austere_mode": True, "setup_completed": True},
    )
    src_client.post(
        "/api/inventory",
        json={"item_id": "INV-MIG-01", "name": "Filtro Cerâmico Gravidade", "category": "water", "quantity": 2, "unit": "un"},
    )
    src_client.post(
        "/api/maps/waypoints",
        json={"waypoint_id": "WP-USR-991", "name": "Nascente Serra", "category": "water", "lat": -22.91, "lon": -43.18},
    )
    src_client.post("/api/memory", json={"text": "Gerador Honda EU22i usa vela CR5HSB", "category": "equipment"})
    src_client.post(
        "/api/library/import-manual",
        files={"file": ("guia_radio_local.md", "# Guia Radio Local\nCanal 7 PMR446 emergencia às 09h00.".encode("utf-8"), "text/markdown")},
        data={"title": "Guia Radio Local", "domain": "D16"},
    )

    # Export 1-Click Migration Bundle (.tar.gz)
    exp_resp = src_client.get("/api/system/migration-bundle.tar.gz")
    assert exp_resp.status_code == 200
    bundle_bytes = exp_resp.content
    assert len(bundle_bytes) > 300

    # Target Computer B (fresh empty state)
    dst_uploads = tmp_path / "dst_uploads"
    dst_app = create_app(
        db_path=tmp_path / "dst.db",
        maps_store_path=tmp_path / "dst_wps.json",
        uploads_dir=dst_uploads,
        disable_llm=True,
    )
    dst_client = TestClient(dst_app)

    imp_resp = dst_client.post(
        "/api/system/migration-import",
        files={"file": ("aegis_personal_migration_bundle.tar.gz", bundle_bytes, "application/gzip")},
    )
    assert imp_resp.status_code == 200
    res = imp_resp.json()
    assert res["status"] == "MIGRATION_RESTORED_VERIFIED"
    assert res["restored"]["regional_profile_restored"] is True
    assert res["restored"]["inventory_items"] >= 1
    assert res["restored"]["waypoints"] >= 1
    assert res["restored"]["memory_notes"] >= 1
    assert res["restored"]["uploaded_files"] >= 1

    # Verify restored state on Target Computer B
    assert dst_client.get("/api/settings/profile").json()["country"] == "BR"
    inv_names = [i["name"] for i in dst_client.get("/api/inventory").json()["items"]]
    assert "Filtro Cerâmico Gravidade" in inv_names
    mem_texts = [n["text"] for n in dst_client.get("/api/memory").json()["notes"]]
    assert any("CR5HSB" in t for t in mem_texts)

    # Tamper rejection: corrupt a file inside the tar.gz without updating SHA-256 manifest -> must reject 400!
    tampered_buf = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(bundle_bytes), mode="r:gz") as rtf, tarfile.open(
        fileobj=tampered_buf, mode="w:gz"
    ) as wtf:
        for m in rtf.getmembers():
            data = rtf.extractfile(m).read() if m.isfile() else b""
            if m.name == "state/inventory_items.json":
                data = json.dumps([{"tampered": True}]).encode("utf-8")
            ti = tarfile.TarInfo(name=m.name)
            ti.size = len(data)
            wtf.addfile(ti, io.BytesIO(data))

    bad_resp = dst_client.post(
        "/api/system/migration-import",
        files={"file": ("tampered.tar.gz", tampered_buf.getvalue(), "application/gzip")},
    )
    assert bad_resp.status_code == 400
    assert "SHA-256" in bad_resp.json()["detail"]


def test_24_deep_setup_and_debugging_manuals_plus_live_diagnostic_doctor(tmp_path: Path) -> None:
    app = create_app(db_path=tmp_path / "doctor_debug.db", disable_llm=True)
    client = TestClient(app)

    # 1. Live Setup & Network Doctor returns 12 host checks + all 24 FM-AEGIS-01..24 runbooks across 4 clusters
    doc_resp = client.get("/api/system/diagnostic-doctor")
    assert doc_resp.status_code == 200
    doc = doc_resp.json()
    assert doc["summary"]["total_checks"] == 12
    assert doc["summary"]["total_aegis_runbooks"] == 24
    assert len(doc["runbook_clusters"]) == 4
    clustered_ids = [m["manual_id"] for cl in doc["runbook_clusters"] for m in cl["manuals"]]
    assert len(clustered_ids) == 24
    assert set(clustered_ids) == {f"FM-AEGIS-{i:02d}" for i in range(1, 25)}

    # 2. Ask AEGIS resolves concrete OS, LAN, container, hardware, AI & recovery debugging queries to exact runbooks
    debug_cases = [
        (
            "Erro PSSecurityException ExecutionPolicy e Python da Microsoft Store no Windows 11 com WinError 32",
            "pt-BR",
            "REC-FM-AEGIS-07",
            ("App execution aliases", "LongPathsEnabled", "Set-NetConnectionProfile"),
        ),
        (
            "Erro externally-managed-environment PEP 668 e Permission denied /dev/ttyACM0 ModemManager no Ubuntu Linux",
            "pt-PT",
            "REC-FM-AEGIS-08",
            ("python3-venv", "TMPDIR", "dialout", "ModemManager"),
        ),
        (
            "No matching distribution found for mlx no MacBook Apple Silicon por causa do Rosetta x86_64 e Gatekeeper xattr",
            "pt-PT",
            "REC-FM-AEGIS-09",
            ("arm64", "xattr -cr", "Local Network"),
        ),
        (
            "Como rodar IA local no Windows ou Linux com placa NVIDIA ou CPU usando Ollama e llama-server GGUF offline?",
            "pt-BR",
            "REC-FM-AEGIS-10",
            ("Modelfile", "llama-server", "127.0.0.1:11434"),
        ),
        (
            "O meu telemóvel dá ERR_CONNECTION_TIMED_OUT ou ERR_CONNECTION_REFUSED ao abrir a porta 8421 na LAN",
            "pt-PT",
            "REC-FM-AEGIS-11",
            ("0.0.0.0:8421", "Airplane Mode", "403"),
        ),
        (
            "Como fazer o AEGIS iniciar sozinho 24/7 após queda de energia com systemd, launchd ou Task Scheduler?",
            "pt-BR",
            "REC-FM-AEGIS-12",
            ("systemd", "launchd", "Register-ScheduledTask"),
        ),
        (
            "Como instalar o AEGIS num Raspberry Pi 5 solar 12V com SSD NVMe sem corromper cartão microSD?",
            "pt-PT",
            "REC-FM-AEGIS-13",
            ("5.15V", "vcgencmd get_throttled", "BOOT_ORDER"),
        ),
        (
            "Tenho pouco espaço no disco interno, como usar SSD externo USB-C e corrigir sqlite3 database is locked?",
            "pt-BR",
            "REC-FM-AEGIS-14",
            ("mklink /J", "ln -s", "HF_HOME"),
        ),
        (
            "Como ativar HTTPS certificado TLS local offline com openssl para usar GPS do telemóvel e WebSerial na LAN?",
            "pt-PT",
            "REC-FM-AEGIS-15",
            ("aegis_rootCA.crt", "825", "8443"),
        ),
        (
            "Como rodar o AEGIS em Docker container offline .tar e corrigir rede LAN no Windows WSL2 portproxy?",
            "pt-BR",
            "REC-FM-AEGIS-20",
            ("docker save", "docker load", "portproxy"),
        ),
        (
            "Como debugar cabo USB driver CP2102 CH340, GPS USB NMEA, scanner OBD-II ELM327 e rádio RTL-SDR no AEGIS?",
            "pt-PT",
            "REC-FM-AEGIS-19",
            ("CP210", "NMEA", "ELM327", "RTL-SDR"),
        ),
        (
            "Bateria do portátil a 5% e erro sqlite3 database disk image is malformed após apagão, como recuperar?",
            "pt-PT",
            "REC-FM-AEGIS-23",
            ("--emergency", ".recover", "aegis_seed_corpus.db"),
        ),
    ]

    for query, lang, expected_rec, required_terms in debug_cases:
        resp = client.post(
            "/api/ask",
            json={"query": query, "profile": "REFERENCE", "language": lang, "jurisdiction": "PT"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["abstained"] is False, f"Unexpected abstention for {query!r}: {body['answer_text']}"
        rec_ids = [p["record_id"] for p in body["cited_passages"]]
        assert expected_rec in rec_ids[:2], f"Expected {expected_rec} in top 2 for {query!r}, got {rec_ids}"
        ans_low = body["answer_text"].lower()
        for term in required_terms:
            assert term.lower() in ans_low, f"Missing {term!r} in answer for {query!r}"
