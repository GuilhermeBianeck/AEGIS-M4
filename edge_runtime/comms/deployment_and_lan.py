"""Domain 16 & 23 — Cross-Platform AEGIS-M4 Setup, Offline LAN Hosting, Zero-Internet Network Creation & Personal State Migration Engine.

Provides:
  1. Zero-outbound local LAN IPv4 interface discovery across macOS, Linux, and Windows.
  2. Browser-friendly Offline LAN Pairing HTML gate (`401` status for unauthenticated browsers, zero external assets).
  3. Complete bilingual (`EN` / `PT`) Multi-OS (`macOS`, `Linux`, `Windows 10/11`) command & topology blueprints:
     - Connecting phones, tablets & computers to a LAN-hosted AEGIS server
     - Setting up a new AEGIS workstation on macOS, Linux, or Windows (online & 100% air-gapped USB wheelhouse)
     - Migrating/cloning AEGIS + personal vault/PDFs/inventory/maps via `exFAT` USB/SSD
     - Building a brand-new Zero-Internet LAN from scratch (12V router, direct Ethernet static IP, Wi-Fi hotspot, USB-C bridge)
  4. Cryptographically verified (SHA-256) 1-Click Personal Migration Bundle `.tar.gz` exporter & path-safe importer.
"""

from __future__ import annotations

import hashlib
import html
import io
import json
import os
import platform
import re
import socket
import subprocess
import tarfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def detect_local_lan_ipv4s() -> list[str]:
    """Discover active private/LAN IPv4 addresses on macOS, Linux, or Windows with ZERO outbound network traffic."""
    found: list[str] = []

    def _add(ip_str: str) -> None:
        s = ip_str.strip()
        if (
            re.match(r"^\d{1,3}(?:\.\d{1,3}){3}$", s)
            and not s.startswith("127.")
            and not s.startswith("169.254.")
            and s != "0.0.0.0"
            and s not in found
        ):
            found.append(s)

    # 1. psutil net_if_addrs() works cleanly offline across macOS, Linux, and Windows
    try:
        import psutil

        for _ifname, addrs in psutil.net_if_addrs().items():
            for a in addrs:
                if a.family == socket.AF_INET and a.address:
                    _add(a.address)
    except Exception:
        pass

    # 2. Hostname table fallback (zero external DNS)
    if not found:
        try:
            for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
                if info[4] and info[4][0]:
                    _add(str(info[4][0]))
        except Exception:
            pass

    # 3. OS local interface output fallback (`ifconfig` / `ip -4 addr`)
    if not found and platform.system() in ("Darwin", "Linux"):
        for cmd in (["ifconfig"], ["ip", "-4", "addr"]):
            try:
                out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=1.5)
                for m in re.findall(r"\binet\s+(\d{1,3}(?:\.\d{1,3}){3})\b", out):
                    _add(m)
                if found:
                    break
            except Exception:
                continue

    return found


def render_offline_lan_login_html(host_header: str = "192.168.1.50:8421", error_msg: str = "") -> str:
    """Self-contained zero-external-asset HTML pairing screen for LAN browsers without session cookie."""
    safe_host = html.escape(host_header)
    err_block = (
        f'<div style="background:#fdecea;color:#991b1b;border:1px solid #f5c2c7;padding:10px 12px;border-radius:10px;margin-bottom:12px;font-size:0.9rem">'
        f"<strong>Token inválido / Invalid token:</strong> {html.escape(error_msg)}</div>"
        if error_msg
        else ""
    )
    return f"""<!doctype html>
<html lang="pt">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>AEGIS-M4 — Offline LAN Pairing Gate</title>
  <style>
    body {{
      margin: 0; padding: 24px; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #0d1522; color: #f1f5f9; display: flex; min-height: 90vh; align-items: center; justify-content: center;
    }}
    .box {{
      max-width: 460px; width: 100%; background: #162235; border: 1px solid #2b3d59; border-radius: 16px;
      padding: 24px; box-shadow: 0 12px 34px rgba(0,0,0,0.45);
    }}
    h1 {{ margin: 0 0 6px 0; font-size: 1.25rem; }}
    p {{ color: #94a3b8; font-size: 0.9rem; line-height: 1.45; }}
    label {{ display: block; font-weight: 700; font-size: 0.84rem; margin: 14px 0 6px 0; color: #cbd5e1; }}
    input {{
      width: 100%; box-sizing: border-box; padding: 11px 12px; border-radius: 10px; border: 1px solid #3b5173;
      background: #0b1320; color: #f8fafc; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.95rem;
    }}
    button {{
      margin-top: 14px; width: 100%; padding: 12px; border-radius: 10px; border: none; cursor: pointer;
      background: #0071e3; color: #fff; font-weight: 700; font-size: 0.96rem;
    }}
    code {{ background: #0b1320; padding: 2px 6px; border-radius: 5px; font-size: 0.83rem; }}
  </style>
</head>
<body>
  <div class="box">
    <h1>🛡️ AEGIS-M4 · Acesso LAN Offline / Offline LAN Access</h1>
    <p>Este servidor AEGIS (<code>{safe_host}</code>) exige autenticação local para proteger o inventário e o cofre familiar.<br/>
    <em>Enter the LAN Access Token displayed on the host computer (or scan the Pairing QR Code in Section 9 → LAN &amp; Setup).</em></p>
    {err_block}
    <form method="GET" action="/">
      <label for="lan_token">Token de Acesso LAN / LAN Access Token</label>
      <input id="lan_token" name="lan_token" type="password" placeholder="Cole o X-AEGIS-LAN-Token / Paste token..." required autofocus />
      <button type="submit">Conectar em Rede Local / Connect Offline →</button>
    </form>
  </div>
</body>
</html>"""


def build_deployment_and_lan_guide(
    *,
    allow_lan: bool,
    port: int,
    lan_token: str | None,
    is_localhost_caller: bool,
) -> dict[str, Any]:
    """Return live host network telemetry + copy-paste multi-OS setup, LAN, offline-network, and migration blueprints."""
    lan_ips = detect_local_lan_ipv4s()
    primary_ip = lan_ips[0] if lan_ips else "192.168.77.1"
    exposed_token = lan_token if (is_localhost_caller and allow_lan and lan_token) else None

    lan_urls = [f"http://{ip}:{port}/" for ip in lan_ips]
    paired_urls = (
        [f"http://{ip}:{port}/?lan_token={exposed_token}" for ip in lan_ips]
        if exposed_token
        else []
    )

    return {
        "host_os": platform.system(),
        "host_arch": platform.machine(),
        "python_version": platform.python_version(),
        "allow_lan_active": allow_lan,
        "port": port,
        "detected_lan_ips": lan_ips,
        "primary_lan_ip_example": primary_ip,
        "lan_base_urls": lan_urls,
        # Security boundary: NEVER expose lan_token to remote LAN clients; only show on local host console/UI
        "lan_token": exposed_token,
        "lan_qr_paired_urls": paired_urls,
        "lan_start_commands": {
            "macos": f"./run_aegis_offline.sh --lan   # ou com token fixo: AEGIS_LAN_TOKEN=meu-pin-2026 ./run_aegis_offline.sh --lan",
            "linux": f"./run_aegis_offline.sh --lan   # ou: AEGIS_ALLOW_LAN=1 AEGIS_PORT={port} .venv/bin/python -m edge_runtime.ui.app",
            "windows_powershell": f".\\run_aegis_windows.ps1 -Lan -Port {port}   # ou com token fixo: .\\run_aegis_windows.ps1 -Lan -LanToken meu-pin-2026",
        },
        "firewall_allow_commands": {
            "macos": f"sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add $(pwd)/.venv/bin/python && sudo /usr/libexec/ApplicationFirewall/socketfilterfw --unblockapp $(pwd)/.venv/bin/python",
            "linux_ufw": f"sudo ufw allow from 192.168.0.0/16 to any port {port} proto tcp && sudo ufw allow from 10.0.0.0/8 to any port {port} proto tcp",
            "linux_firewalld": f"sudo firewall-cmd --add-port={port}/tcp",
            "windows_powershell_admin": f'New-NetFirewallRule -DisplayName "AEGIS-M4 Offline LAN" -Direction Inbound -Protocol TCP -LocalPort {port} -Profile Private -Action Allow',
        },
        "new_computer_setup_by_os": {
            "macos": {
                "label": "macOS (Apple Silicon M1–M4 MLX Nativo & Intel)",
                "online_setup": (
                    "brew install python@3.12 git\n"
                    "git clone https://github.com/GuilhermeBianeck/AEGIS-M4.git && cd AEGIS-M4\n"
                    "./install_full_aegis.sh --compact   # (~6.6 GB) ou --full (~29 GB com 11.53M artigos + AEGIS-12B)\n"
                    "./run_aegis_offline.sh"
                ),
                "airgapped_usb_setup": (
                    "# No Mac de origem (antes de copiar p/ USB exFAT), baixe as wheels offline:\n"
                    ".venv/bin/pip download -d dist/wheels_macos_arm64 -e '.[ingestion,runtime,ui]'\n"
                    "# No NOVO Mac totalmente sem internet (a partir do SSD/Pendrive exFAT):\n"
                    "cp -R /Volumes/AEGIS_USB/AEGIS-M4 ~/AEGIS-M4 && cd ~/AEGIS-M4\n"
                    "python3 -m venv .venv\n"
                    ".venv/bin/pip install --no-index --find-links=dist/wheels_macos_arm64 -e '.[ingestion,runtime,ui]'\n"
                    ".venv/bin/python scripts/verify_pack_integrity.py\n"
                    "./run_aegis_offline.sh"
                ),
            },
            "linux": {
                "label": "Linux (Ubuntu / Debian / Fedora / Mint / Raspberry Pi 5)",
                "online_setup": (
                    "sudo apt update && sudo apt install -y python3 python3-venv python3-pip git curl\n"
                    "git clone https://github.com/GuilhermeBianeck/AEGIS-M4.git && cd AEGIS-M4\n"
                    "./install_full_aegis.sh --compact   # Instala automaticamente sem MLX Apple-only\n"
                    "# Opcional (IA local GGUF no Linux com GPU/CPU via Ollama ou llama.cpp em 127.0.0.1):\n"
                    "export AEGIS_LOCAL_LLM_URL=http://127.0.0.1:11434\n"
                    "./run_aegis_offline.sh"
                ),
                "airgapped_usb_setup": (
                    "# Na máquina Linux com rede (pré-posicionamento de pacotes .whl no USB exFAT):\n"
                    "python3 -m pip download -d dist/wheels_linux -e '.[ingestion,ui]'\n"
                    "# No NOVO PC Linux totalmente offline:\n"
                    "cp -r /media/$USER/AEGIS_USB/AEGIS-M4 ~/AEGIS-M4 && cd ~/AEGIS-M4\n"
                    "python3 -m venv .venv\n"
                    ".venv/bin/pip install --no-index --find-links=dist/wheels_linux -e '.[ingestion,ui]'\n"
                    ".venv/bin/python scripts/verify_pack_integrity.py\n"
                    "./run_aegis_offline.sh --no-llm"
                ),
            },
            "windows": {
                "label": "Windows 10 / Windows 11 (x64 & ARM64 — PowerShell Nativo)",
                "online_setup": (
                    "# Instale Python 3.12 (python.org, marque 'Add Python to PATH') e Git:\n"
                    "git clone https://github.com/GuilhermeBianeck/AEGIS-M4.git\n"
                    "cd AEGIS-M4\n"
                    "powershell -ExecutionPolicy Bypass -File .\\install_aegis_windows.ps1 -Profile compact\n"
                    "# Opcional (IA local no Windows via Ollama/llama.cpp em 127.0.0.1:11434):\n"
                    "$env:AEGIS_LOCAL_LLM_URL = 'http://127.0.0.1:11434'\n"
                    "powershell -ExecutionPolicy Bypass -File .\\run_aegis_windows.ps1"
                ),
                "airgapped_usb_setup": (
                    "# Pré-baixe as wheels Windows para dist\\wheels_win64 enquanto online:\n"
                    "py -3.12 -m pip download -d dist\\wheels_win64 -e \".[ingestion,ui]\"\n"
                    "# No NOVO PC Windows totalmente sem internet (copie do Pendrive/SSD exFAT E:\\):\n"
                    "robocopy E:\\AEGIS-M4 C:\\AEGIS-M4 /E\n"
                    "cd C:\\AEGIS-M4\n"
                    "py -3.12 -m venv .venv\n"
                    ".\\.venv\\Scripts\\pip.exe install --no-index --find-links=dist\\wheels_win64 -e \".[ingestion,ui]\"\n"
                    ".\\.venv\\Scripts\\python.exe scripts\\verify_pack_integrity.py\n"
                    "powershell -ExecutionPolicy Bypass -File .\\run_aegis_windows.ps1 -NoLlm"
                ),
            },
        },
        "zero_internet_lan_topologies": [
            {
                "id": "router_12v",
                "title_en": "1. Unplugged Wi-Fi Router on 12V Battery (Best for 3–30 Phones & Laptops)",
                "title_pt": "1. Router Wi-Fi Doméstico sem Internet ligado a Bateria 12V (Ideal p/ 3–30 Telemóveis e PCs)",
                "summary_en": "Any standard Wi-Fi router works as an offline local DHCP + Wi-Fi switch with its WAN/ISP fiber unplugged. Most routers run directly on 12V DC (1–2A, 5.5×2.1mm center-positive plug) from a 12V battery for 24+ hours.",
                "summary_pt": "Qualquer router Wi-Fi comum cria uma rede local Wi-Fi + DHCP mesmo sem cabo de fibra/ISP na porta WAN. A maioria opera a 12V DC direto (1–2A, ficha 5.5×2.1mm centro positivo) numa bateria 12V sem gastar inversor.",
                "commands": {
                    "host": f"./run_aegis_offline.sh --lan   # Host gets e.g. {primary_ip}; phones open http://{primary_ip}:{port}",
                },
            },
            {
                "id": "direct_ethernet",
                "title_en": "2. Direct Ethernet Cable PC-to-PC or Unmanaged Switch (Static IPv4 192.168.77.1/24 — Zero Router)",
                "title_pt": "2. Cabo Ethernet Direto PC-a-PC ou Switch Simples (IP Estático 192.168.77.1/24 — Sem Router)",
                "summary_en": "Plug any Cat5e/Cat6 cable directly between two computers (modern Gigabit NICs auto-crossover via Auto-MDIX). Assign 192.168.77.1 to the AEGIS Host and 192.168.77.2 to the Client (Subnet 255.255.255.0, Gateway blank).",
                "summary_pt": "Ligue qualquer cabo de rede Cat5e/Cat6 direto entre dois computadores (placas modernas têm Auto-MDIX, não precisam de cabo crossover). Defina 192.168.77.1 no Host AEGIS e 192.168.77.2 no Cliente (Máscara 255.255.255.0, sem Gateway).",
                "commands": {
                    "macos_host": "sudo ipconfig set en0 MANUAL 192.168.77.1 255.255.255.0",
                    "linux_host": "sudo ip addr flush dev eth0 && sudo ip addr add 192.168.77.1/24 dev eth0 && sudo ip link set eth0 up",
                    "windows_client_ps": 'New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 192.168.77.2 -PrefixLength 24',
                    "client_url": f"http://192.168.77.1:{port}/",
                },
            },
            {
                "id": "laptop_hotspot",
                "title_en": "3. Laptop as Standalone Offline Wi-Fi Hotspot (No Router & No Internet)",
                "title_pt": "3. Portátil como Hotspot Wi-Fi Autónomo Sem Router e Sem Internet",
                "summary_en": "Turn the AEGIS laptop itself into a local Wi-Fi Access Point + DHCP server so smartphones and other laptops connect directly over Wi-Fi.",
                "summary_pt": "Transforme o próprio computador com AEGIS num Ponto de Acesso Wi-Fi local com DHCP para telemóveis e outros portáteis.",
                "commands": {
                    "linux_nmcli": f'nmcli device wifi hotspot ifname wlan0 ssid "AEGIS-LAN" password "aegis-offline"   # Clients open http://10.42.0.1:{port}',
                    "macos_sharing": "System Settings → General → Sharing → Internet Sharing: Share from 'Thunderbolt Bridge' (static IP 192.168.77.1) To computers using 'Wi-Fi' → Clients open http://192.168.2.1:8421",
                    "windows_note": "No Windows 10/11 sem internet ativa, instale o 'Microsoft KM-TEST Loopback Adapter' (hdwwiz.exe) com IP 192.168.77.1 para destravar o botão 'Mobile Hotspot' offline (192.168.137.1:8421).",
                },
            },
            {
                "id": "usbc_or_phone_tether",
                "title_en": "4. Phone Hotspot Local Subnet or Direct USB-C / Thunderbolt Bridge + Zero-Battery HTML",
                "title_pt": "4. Hotspot do Telemóvel (Sem Dados Móveis) ou Cabo USB-C + App HTML Zero-Bateria",
                "summary_en": "Turn on Personal Hotspot on an iPhone/Android (works on local Wi-Fi subnet even with 0 cellular signal on most Androids/SIMs), connect both laptops/phones, or export the <350 KB Phone Companion HTML so phones work after the laptop powers off.",
                "summary_pt": "Ative o Hotspot Pessoal de um telemóvel Android/iPhone para colocar os dispositivos na mesma sub-rede local, ou exporte o ficheiro autónomo Phone Companion HTML (<350 KB) via cabo USB/AirDrop/Bluetooth para poupar a bateria do portátil.",
                "commands": {
                    "phone_companion_export": f"http://127.0.0.1:{port}/api/plans/phone-companion.html",
                },
            },
        ],
    }


def export_personal_migration_bundle(
    *,
    root_dir: Path,
    user_state_conn: Any,
    inventory_mgr: Any,
    map_engine: Any,
    household_memory: Any,
    uploads_dir: Path | None = None,
) -> bytes:
    """Create a portable, SHA-256-manifested `.tar.gz` bundle containing all user-created state & uploaded PDFs."""
    eff_uploads = uploads_dir or (root_dir / "dist" / "user_uploads")

    # 1. Collect structured JSON snapshots from live managers
    reg_row = user_state_conn.execute(
        "SELECT country, language, default_model_id, austere_mode, setup_completed, updated_at FROM user_regional_profile WHERE slot = 1"
    ).fetchone()
    regional_profile = (
        {
            "country": reg_row[0],
            "language": reg_row[1],
            "default_model_id": reg_row[2],
            "austere_mode": bool(reg_row[3]),
            "setup_completed": bool(reg_row[4]),
            "updated_at": reg_row[5],
        }
        if reg_row
        else {"country": "PT", "language": "pt-PT", "default_model_id": "", "austere_mode": True, "setup_completed": True}
    )

    inventory_items = [it.model_dump(mode="json") for it in inventory_mgr.list_items()]
    waypoints_gpx = map_engine.export_gpx()
    memory_notes = household_memory.list_notes()

    journal_entries: list[dict[str, Any]] = []
    try:
        j_rows = user_state_conn.execute(
            "SELECT entry_id, title, tags_json, body_md, created_at FROM field_journal_entries ORDER BY created_at ASC"
        ).fetchall()
        for jr in j_rows:
            journal_entries.append(
                {
                    "entry_id": jr[0],
                    "title": jr[1],
                    "tags": json.loads(jr[2] or "[]"),
                    "body_md": jr[3],
                    "created_at": jr[4],
                }
            )
    except Exception:
        pass

    payload_files: dict[str, bytes] = {
        "state/regional_profile.json": json.dumps(regional_profile, indent=2, ensure_ascii=False).encode("utf-8"),
        "state/inventory_items.json": json.dumps(inventory_items, indent=2, ensure_ascii=False).encode("utf-8"),
        "state/waypoints.gpx": waypoints_gpx.encode("utf-8"),
        "state/household_memory_notes.json": json.dumps(memory_notes, indent=2, ensure_ascii=False).encode("utf-8"),
        "state/field_journal.json": json.dumps(journal_entries, indent=2, ensure_ascii=False).encode("utf-8"),
    }

    uploaded_count = 0
    if eff_uploads.exists() and eff_uploads.is_dir():
        for up_file in sorted(eff_uploads.rglob("*")):
            if up_file.is_file() and not up_file.name.startswith(".") and up_file.stat().st_size <= 80 * 1024 * 1024:
                rel_up = up_file.relative_to(eff_uploads).as_posix()
                payload_files[f"user_uploads/{rel_up}"] = up_file.read_bytes()
                uploaded_count += 1

    manifest = {
        "bundle_schema": "aegis-m4-personal-migration-v1",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source_os": platform.system(),
        "counts": {
            "inventory_items": len(inventory_items),
            "memory_notes": len(memory_notes),
            "journal_entries": len(journal_entries),
            "uploaded_files": uploaded_count,
        },
        "files_sha256": {
            rel_path: hashlib.sha256(content).hexdigest() for rel_path, content in sorted(payload_files.items())
        },
    }
    payload_files["migration_manifest.json"] = json.dumps(manifest, indent=2, ensure_ascii=False).encode("utf-8")

    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for rel_path, content in sorted(payload_files.items()):
            ti = tarfile.TarInfo(name=rel_path)
            ti.size = len(content)
            ti.mtime = int(datetime.now(timezone.utc).timestamp())
            tf.addfile(ti, io.BytesIO(content))
    return buf.getvalue()


def import_personal_migration_bundle(
    raw_tar_gz: bytes,
    *,
    root_dir: Path,
    user_state_conn: Any,
    inventory_mgr: Any,
    map_engine: Any,
    household_memory: Any,
    manual_importer: Any,
    uploads_dir: Path | None = None,
) -> dict[str, Any]:
    """Verify SHA-256 manifest, reject path traversal, and restore personal state & uploaded PDFs on a target computer."""
    if not raw_tar_gz or len(raw_tar_gz) > 250 * 1024 * 1024:
        raise ValueError("Invalid or oversized migration bundle (max 250 MB for personal state archive).")

    extracted: dict[str, bytes] = {}
    try:
        with tarfile.open(fileobj=io.BytesIO(raw_tar_gz), mode="r:gz") as tf:
            for member in tf.getmembers():
                if not member.isfile():
                    continue
                norm_name = member.name.lstrip("./")
                if ".." in Path(norm_name).parts or norm_name.startswith("/"):
                    raise ValueError(f"Blocked unsafe archive path in migration bundle: {member.name}")
                fobj = tf.extractfile(member)
                if fobj is not None:
                    extracted[norm_name] = fobj.read()
    except tarfile.TarError as exc:
        raise ValueError(f"Corrupted tar.gz migration archive: {exc}") from exc

    if "migration_manifest.json" not in extracted:
        raise ValueError("Missing migration_manifest.json in bundle.")

    manifest = json.loads(extracted["migration_manifest.json"].decode("utf-8"))
    if manifest.get("bundle_schema") != "aegis-m4-personal-migration-v1":
        raise ValueError(f"Unsupported migration schema: {manifest.get('bundle_schema')}")

    expected_hashes: dict[str, str] = manifest.get("files_sha256") or {}
    for rel_path, exp_sha in expected_hashes.items():
        if rel_path not in extracted:
            raise ValueError(f"Missing expected file '{rel_path}' declared in migration manifest.")
        actual_sha = hashlib.sha256(extracted[rel_path]).hexdigest()
        if actual_sha != exp_sha:
            raise ValueError(f"SHA-256 integrity mismatch on '{rel_path}' during migration import!")

    restored_counts = {
        "regional_profile_restored": False,
        "inventory_items": 0,
        "waypoints": 0,
        "memory_notes": 0,
        "journal_entries": 0,
        "uploaded_files": 0,
    }

    # 1. Regional profile
    if "state/regional_profile.json" in extracted:
        rp = json.loads(extracted["state/regional_profile.json"].decode("utf-8"))
        user_state_conn.execute(
            """
            INSERT INTO user_regional_profile (slot, country, language, default_model_id, austere_mode, setup_completed, updated_at)
            VALUES (1, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(slot) DO UPDATE SET
                country = excluded.country,
                language = excluded.language,
                default_model_id = excluded.default_model_id,
                austere_mode = excluded.austere_mode,
                setup_completed = excluded.setup_completed,
                updated_at = excluded.updated_at
            """,
            (
                str(rp.get("country") or "PT"),
                str(rp.get("language") or "en"),
                str(rp.get("default_model_id") or ""),
                1 if rp.get("austere_mode", True) else 0,
                1 if rp.get("setup_completed", True) else 0,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        user_state_conn.commit()
        restored_counts["regional_profile_restored"] = True

    # 2. Inventory items
    if "state/inventory_items.json" in extracted:
        from edge_runtime.inventory.manager import InventoryItem

        for raw_it in json.loads(extracted["state/inventory_items.json"].decode("utf-8")):
            inventory_mgr.upsert_item(InventoryItem.model_validate(raw_it))
            restored_counts["inventory_items"] += 1

    # 3. Waypoints GPX
    if "state/waypoints.gpx" in extracted:
        wps = map_engine.import_gpx(extracted["state/waypoints.gpx"].decode("utf-8"))
        restored_counts["waypoints"] = len(wps)

    # 4. Household memory notes (re-encrypted under target machine's local AES-256-GCM key!)
    if "state/household_memory_notes.json" in extracted:
        existing_texts = {n.get("text") for n in household_memory.list_notes()}
        for note in json.loads(extracted["state/household_memory_notes.json"].decode("utf-8")):
            txt = str(note.get("text") or "").strip()
            if txt and txt not in existing_texts:
                household_memory.add_note(txt, category=str(note.get("category") or "household"))
                existing_texts.add(txt)
                restored_counts["memory_notes"] += 1

    # 5. Field Journal
    if "state/field_journal.json" in extracted:
        for je in json.loads(extracted["state/field_journal.json"].decode("utf-8")):
            try:
                user_state_conn.execute(
                    """
                    INSERT OR IGNORE INTO field_journal_entries (entry_id, title, tags_json, body_md, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        str(je["entry_id"]),
                        str(je["title"]),
                        json.dumps(je.get("tags") or []),
                        str(je["body_md"]),
                        str(je["created_at"]),
                    ),
                )
                restored_counts["journal_entries"] += 1
            except Exception:
                pass
        user_state_conn.commit()

    # 6. Uploaded PDFs & local manuals (save & index automatically into target machine's FTS5 + vectors!)
    eff_uploads = uploads_dir or (root_dir / "dist" / "user_uploads")
    eff_uploads.mkdir(parents=True, exist_ok=True)
    for rel_path, content in sorted(extracted.items()):
        if rel_path.startswith("user_uploads/"):
            safe_fname = Path(rel_path).name
            if not safe_fname:
                continue
            try:
                manual_importer.import_file_bytes(
                    raw_bytes=content,
                    filename=safe_fname,
                    title=Path(safe_fname).stem.replace("_", " "),
                    domain_id="AUTO",
                )
                restored_counts["uploaded_files"] += 1
            except Exception:
                (eff_uploads / safe_fname).write_bytes(content)
                restored_counts["uploaded_files"] += 1

    return {
        "status": "MIGRATION_RESTORED_VERIFIED",
        "source_os": manifest.get("source_os"),
        "bundle_created_at": manifest.get("created_at"),
        "restored": restored_counts,
    }
