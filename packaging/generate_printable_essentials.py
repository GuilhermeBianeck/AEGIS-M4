#!/usr/bin/env python3
"""Generate standalone Emergency Fallback Bundle & Printable Survival Essentials (JSON, HTML, PDF)."""

from __future__ import annotations

import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from edge_runtime.comms.local_comms import PMR446_CHANNELS
from edge_runtime.emergency_fallback.engine import EmergencyFallbackEngine

OUT_DIR = ROOT / "dist" / "emergency_fallback_bundle"


def _write_pdf(pdf_path: Path, engine: EmergencyFallbackEngine) -> None:
    c = canvas.Canvas(str(pdf_path), pagesize=A4)
    w, h = A4
    y = h - 42

    def line(txt: str, font: str = "Helvetica", size: int = 9, step: int = 13) -> None:
        nonlocal y
        if y < 55:
            c.showPage()
            y = h - 42
        c.setFont(font, size)
        # Wrap long lines cleanly at ~95 chars
        while len(txt) > 95:
            cut = txt.rfind(" ", 0, 95)
            cut = cut if cut > 40 else 95
            c.drawString(36, y, txt[:cut])
            y -= step
            if y < 55:
                c.showPage()
                y = h - 42
                c.setFont(font, size)
            txt = "  " + txt[cut:].lstrip()
        c.drawString(36, y, txt)
        y -= step

    line("AEGIS-M4 — PRINTABLE OFFLINE EMERGENCY QUICK-REFERENCE (PT / EU)", "Helvetica-Bold", 13, 20)
    line("Zero-Power / Zero-Internet Field Sheet | Prioritize human life safety first.", "Helvetica-Oblique", 9, 16)

    line("1. PORTUGAL / EU EMERGENCY CONTACTS", "Helvetica-Bold", 11, 16)
    for contact in engine.get_contacts():
        line(f"  - {contact['number']}  |  {contact['service']} ({contact['scope']})")
    y -= 6

    line("2. IMMEDIATE EMERGENCY GUIDES (EN)", "Helvetica-Bold", 11, 16)
    for g in engine.list_guides("en"):
        line(f"[{g['safety_class']} | {g['horizon']}] {g['title']} (Source: {g['source_citation']})", "Helvetica-Bold", 9.5, 14)
        for act in g["immediate_action"]:
            line(f"  * {act}", "Helvetica", 8.5, 11.5)
        for stp in g["stop_conditions"]:
            line(f"  STOP: {stp}", "Helvetica-Bold", 8.5, 11.5)
        y -= 5

    line("3. GUIAS DE EMERGENCIA IMEDIATA (PT-PT)", "Helvetica-Bold", 11, 16)
    for g in engine.list_guides("pt-PT"):
        line(f"[{g['safety_class']} | {g['horizon']}] {g['title']}", "Helvetica-Bold", 9.5, 14)
        for act in g["immediate_action"][:3]:
            line(f"  * {act}", "Helvetica", 8.5, 11.5)
        y -= 4

    line("4. PORTUGAL ANACOM PMR446 CHANNELS (Max 0.5 W ERP, Integral Antenna)", "Helvetica-Bold", 11, 16)
    chan_str = ", ".join(f"Ch{ch['channel']}={ch['freq_mhz']}MHz" for ch in PMR446_CHANNELS)
    line(chan_str, "Helvetica", 8.5, 12)
    line("NOTE: Radio transmission NEVER guarantees emergency services are monitoring.", "Helvetica-Bold", 8.5, 14)

    c.save()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    engine = EmergencyFallbackEngine()
    json_path = engine.export_static_emergency_json(OUT_DIR / "emergency_reference.json")

    guides = engine.list_guides("en")
    contacts = engine.get_contacts()
    blocks = []
    for g in guides:
        steps = "".join(f"<li>{s}</li>" for s in g["immediate_action"])
        stops = "".join(f"<li><strong>STOP:</strong> {s}</li>" for s in g["stop_conditions"])
        blocks.append(
            f"<section style='border:1px solid #222;padding:12px;margin-bottom:10px;page-break-inside:avoid;'>"
            f"<h2>[{g['safety_class']}] {g['title']} ({g['horizon']})</h2>"
            f"<ul>{steps}</ul><ul>{stops}</ul><small>{g['source_citation']}</small></section>"
        )
    html_path = OUT_DIR / "AEGIS_Emergency_Quick_Reference.html"
    html_path.write_text(
        "<!doctype html><html lang='en'><head><meta charset='utf-8'><title>AEGIS-M4 Emergency Reference</title>"
        "<style>body{font-family:-apple-system,sans-serif;max-width:820px;margin:20px auto;line-height:1.4;}</style></head>"
        "<body><h1>AEGIS-M4 Standalone Emergency Quick-Reference</h1><ul>"
        + "".join(f"<li><strong>{c['number']}</strong> — {c['service']} ({c['scope']})</li>" for c in contacts)
        + "</ul>"
        + "".join(blocks)
        + "</body></html>",
        encoding="utf-8",
    )

    pdf_path = OUT_DIR / "AEGIS_Emergency_Quick_Reference.pdf"
    _write_pdf(pdf_path, engine)
    print(f"[PRINTABLE BUNDLE OK] json={json_path.name} | html={html_path.name} | pdf={pdf_path.name} ({pdf_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
