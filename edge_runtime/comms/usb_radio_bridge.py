"""Domain 16 & 18 — Air-Gapped Local USB Serial Meshtastic / RTL-SDR & Environmental Sensor Bridge.

Solves Scenarios #094 and #100 strictly within Law 7 (100% Air-Gapped — ZERO TCP/IP or network sockets):
  1. Scans local macOS `/dev/cu.usbmodem*`, `/dev/cu.usbserial*`, `/dev/cu.SLAB*`, and `/dev/cu.wch*`
     hardware nodes plus local `rtl_fm` CLI availability.
  2. Formats and sends/queues compact LoRa Meshtastic text sitreps over local POSIX `termios` UART
     (with strict `/dev/cu.*` path whitelist enforcement) or spools offline outbox frames when unplugged.
  3. Ingests physical USB/manual environmental sensor readings (Carbon Monoxide `ppm`, Water `TDS ppm`,
     Free Chlorine `mg/L`, Gamma Radiation `uSv/h`) with deterministic RED/BLACK life-safety alarms.
"""

from __future__ import annotations

from datetime import datetime, timezone
import glob
import json
import os
from pathlib import Path
import shutil
from typing import Any

from schemas.safety.models import SafetyClassification


class LocalRadioHardwareBridge:
    """Zero-network local POSIX serial (`/dev/cu.usb*`) Meshtastic outbox & environmental sensor evaluator."""

    _ALLOWED_DEV_PREFIXES = (
        "/dev/cu.usbmodem",
        "/dev/cu.usbserial",
        "/dev/cu.SLAB_USBtoUART",
        "/dev/cu.wchusbserial",
    )

    def __init__(self, spool_path: Path | None = None) -> None:
        self.spool_path = spool_path
        self._outbox: list[dict[str, Any]] = []
        self._sensor_log: list[dict[str, Any]] = []
        if self.spool_path and self.spool_path.exists():
            try:
                raw = json.loads(self.spool_path.read_text(encoding="utf-8"))
                self._outbox = list(raw.get("outbox", []))
                self._sensor_log = list(raw.get("sensor_log", []))
            except Exception:
                pass

    def _persist(self) -> None:
        if self.spool_path:
            self.spool_path.parent.mkdir(parents=True, exist_ok=True)
            self.spool_path.write_text(
                json.dumps({"outbox": self._outbox[-100:], "sensor_log": self._sensor_log[-100:]}, indent=2),
                encoding="utf-8",
            )

    def scan_local_usb_devices(self) -> dict[str, Any]:
        """Enumerate physically attached USB-C serial radio/sensor nodes without opening network sockets."""
        ports: list[str] = []
        for prefix in self._ALLOWED_DEV_PREFIXES:
            ports.extend(sorted(glob.glob(f"{prefix}*")))

        has_termios = False
        try:
            import termios  # noqa: F401
            has_termios = True
        except ImportError:
            has_termios = False

        return {
            "airgap_transport": "LOCAL_POSIX_USB_UART_ONLY (zero TCP/IP)",
            "detected_usb_serial_ports": ports,
            "usb_device_connected": len(ports) > 0,
            "posix_termios_uart_ready": has_termios,
            "meshtastic_cli_installed": shutil.which("meshtastic") is not None,
            "rtl_sdr_fm_installed": shutil.which("rtl_fm") is not None,
            "queued_outbox_frames": len([m for m in self._outbox if m.get("status") == "QUEUED_FOR_USB_NODE"]),
            "recent_sensor_readings": self._sensor_log[-10:],
        }

    def send_or_spool_lora_sitrep(
        self,
        *,
        callsign_or_house: str,
        status_code: str,  # "OK" | "NEED_WATER" | "NEED_MEDICAL" | "HAZARD_ALERT"
        message: str,
        usb_port: str | None = None,
        baudrate: int = 115200,
    ) -> dict[str, Any]:
        clean_msg = " ".join(message.strip().split())[:160]
        tag = callsign_or_house.strip()[:24] or "HOUSE-01"
        st = status_code.strip().upper()[:20] or "SITREP"
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        wire_payload = f"[AEGIS|{tag}|{st}|{ts}] {clean_msg}"
        if len(wire_payload.encode("utf-8")) > 220:
            wire_payload = wire_payload[:215]

        transmitted_live = False
        delivery_note = "No `/dev/cu.usb*` LoRa node currently plugged in — spooled locally for instant USB burst transmission."

        if usb_port:
            if not any(usb_port.startswith(px) for px in self._ALLOWED_DEV_PREFIXES):
                raise ValueError(
                    f"Rejected device path '{usb_port}': only local macOS USB serial nodes ({', '.join(self._ALLOWED_DEV_PREFIXES)}*) are permitted."
                )
            if os.path.exists(usb_port):
                import termios

                fd = os.open(usb_port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
                try:
                    attrs = termios.tcgetattr(fd)
                    baud_const = getattr(termios, f"B{baudrate}", termios.B115200)
                    attrs[0] = 0
                    attrs[1] = 0
                    attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
                    attrs[3] = 0
                    attrs[4] = baud_const
                    attrs[5] = baud_const
                    termios.tcsetattr(fd, termios.TCSANOW, attrs)
                    os.write(fd, (wire_payload + "\n").encode("utf-8"))
                    transmitted_live = True
                    delivery_note = f"Transmitted {len(wire_payload)} bytes directly over local UART {usb_port} @ {baudrate} 8N1."
                finally:
                    os.close(fd)

        record = {
            "frame_id": f"LORA-{len(self._outbox) + 1:04d}",
            "timestamp_utc": ts,
            "wire_payload": wire_payload,
            "byte_length": len(wire_payload.encode("utf-8")),
            "usb_port": usb_port,
            "status": "TRANSMITTED_UART" if transmitted_live else "QUEUED_FOR_USB_NODE",
            "note": delivery_note,
        }
        self._outbox.append(record)
        self._persist()
        return record

    def evaluate_environmental_sensor(
        self,
        *,
        sensor_type: str,  # "co_ppm" | "free_chlorine_mg_l" | "water_tds_ppm" | "gamma_usv_h"
        value: float,
    ) -> dict[str, Any]:
        """Deterministically classify external physical USB/handheld sensor or test-strip measurements (#100)."""
        st = sensor_type.strip().lower()
        val = float(value)
        if val < 0:
            raise ValueError("Sensor measurement value must be >= 0.")

        if st == "co_ppm":
            if val >= 100.0:
                cls = SafetyClassification.BLACK.value
                action = "IMMEDIATE LETHAL CO ALARM (>=100 ppm): EVACUATE ALL OCCUPANTS TO OUTDOOR FRESH AIR IMMEDIATELY! Extinguish/shut off combustion sources if safe on exit."
            elif val >= 35.0:
                cls = SafetyClassification.RED.value
                action = "HIGH CARBON MONOXIDE (>=35 ppm NIOSH ceiling): Open doors/windows immediately, shut down all fuel/wood/charcoal appliances, and move vulnerable elders/children to fresh air."
            elif val >= 10.0:
                cls = SafetyClassification.AMBER.value
                action = "ELEVATED INDOOR CO (10-34 ppm): Check fireplace chimney draft for creosote blockage or downdraft; increase fresh-air ventilation."
            else:
                cls = SafetyClassification.GREEN.value
                action = "Normal background CO (<10 ppm)."
        elif st == "free_chlorine_mg_l":
            if 0.2 <= val <= 1.0:
                cls = SafetyClassification.GREEN.value
                action = "VERIFIED WHO FREE CHLORINE RESIDUAL (0.2-1.0 mg/L after >=30 min contact): Microbiological disinfection confirmed."
            elif val < 0.2:
                cls = SafetyClassification.RED.value
                action = "INSUFFICIENT FREE CHLORINE (<0.2 mg/L): Organic demand consumed chlorine — DO NOT DRINK yet; re-dose or bring to 1-min rolling boil."
            else:
                cls = SafetyClassification.AMBER.value
                action = "HIGH FREE CHLORINE (>1.0 mg/L): Aerate in clean covered pitcher before drinking (hard WHO maximum 5.0 mg/L)."
        elif st == "water_tds_ppm":
            if val > 1500.0:
                cls = SafetyClassification.RED.value
                action = "BRACKISH / SALINE WATER (>1,500 ppm TDS): Do NOT drink raw or merely boiled (concentrates salts!) — requires Two-Pot Thermal Distillation (FM-PLUMB-05)."
            else:
                cls = SafetyClassification.AMBER.value
                action = "Freshwater TDS range (<1,500 ppm) — NOTE: low TDS NEVER rules out pathogens, pesticides, or trace arsenic/lead! Disinfect & check watershed."
        elif st == "gamma_usv_h":
            if val >= 10.0:
                cls = SafetyClassification.BLACK.value
                action = "FALLOUT SHELTER LOCKDOWN (>=10 uSv/h): Retreat immediately to high-mass basement/central core (PF >= 40, ORNL-NWSS-KEARNY-FALLOUT)."
            elif val >= 0.5:
                cls = SafetyClassification.RED.value
                action = "ELEVATED RADIATION (>=0.5 uSv/h above ~0.1-0.2 background): Minimize outdoor exposure, seal dust ingress, monitor AM civil broadcasts."
            else:
                cls = SafetyClassification.GREEN.value
                action = "Normal terrestrial gamma background (<0.5 uSv/h)."
        else:
            raise ValueError("sensor_type must be one of: 'co_ppm', 'free_chlorine_mg_l', 'water_tds_ppm', 'gamma_usv_h'.")

        entry = {
            "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sensor_type": st,
            "value": val,
            "safety_classification": cls,
            "action": action,
        }
        self._sensor_log.append(entry)
        self._persist()
        return entry
