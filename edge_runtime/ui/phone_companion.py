"""Domain 16 & 23 — Pure-Python ISO/IEC 18004 Scannable Offline QR SVG & Zero-Server Phone Companion HTML.

Solves Scenarios #044 and #099:
  1. `generate_qr_svg(payload)`: Pure-Python ISO/IEC 18004 Byte-Mode Level-L QR-Code SVG generator
     (versions 2..6, GF(256) Reed-Solomon ECC, zero external dependencies, zero network) so household
     smartphones can pair with AEGIS LAN mode over an unpowered Mac ad-hoc Wi-Fi hotspot in 1 scan.
  2. `build_phone_companion_html(...)`: Exports a `< 350 KB` self-contained, zero-server offline HTML5
     Pocket Survival Companion (containing the active country emergency dossier, National AM/LW frequencies,
     household 72-Hour Crisis Schedule, Pantry Ration Table, interactive offline JS calculators for
     WHO Pediatric ORS, Bleach Water Dosing & Meat Salting, and pinned Field Manuals) so the M4 MacBook Pro
     can stay powered completely OFF 23.5 hours/day!
"""

from __future__ import annotations

import html
import json
from typing import Any

# ==============================================================================
# Pure-Python ISO/IEC 18004 QR Code SVG Encoder (Versions 2..6, ECC Level L)
# ==============================================================================

# (version, size, total_codewords, ec_codewords_per_block, num_blocks, alignment_centers)
_QR_VERSIONS_L: tuple[tuple[int, int, int, int, int, tuple[int, ...]], ...] = (
    (2, 25, 44, 10, 1, (6, 18)),
    (3, 29, 70, 15, 1, (6, 22)),
    (4, 33, 100, 20, 1, (6, 26)),
    (5, 37, 134, 26, 1, (6, 30)),
    (6, 41, 172, 18, 2, (6, 34)),
)

_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    return 0 if (a == 0 or b == 0) else _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator_poly(nsym: int) -> list[int]:
    g = [1]
    for i in range(nsym):
        nxt = [0] * (len(g) + 1)
        factor = _GF_EXP[i]
        for j, coeff in enumerate(g):
            nxt[j] ^= coeff
            nxt[j + 1] ^= _gf_mul(coeff, factor)
        g = nxt
    return g


def _rs_encode(data: list[int], nsym: int) -> list[int]:
    gen = _rs_generator_poly(nsym)
    res = list(data) + [0] * nsym
    for i in range(len(data)):
        coef = res[i]
        if coef != 0:
            for j in range(1, len(gen)):
                res[i + j] ^= _gf_mul(gen[j], coef)
    return res[len(data) :]


def generate_qr_svg(text: str, box_px: int = 7, border: int = 3) -> str:
    """Encode up to 130 UTF-8 bytes into a valid, camera-scannable ISO/IEC 18004 SVG QR Code."""
    raw = text.encode("utf-8")[:130]
    chosen = None
    for spec in _QR_VERSIONS_L:
        _, _, total_cw, ec_cw, nblk, _ = spec
        data_cap = total_cw - ec_cw * nblk
        if len(raw) + 2 <= data_cap:
            chosen = spec
            break
    if chosen is None:
        chosen = _QR_VERSIONS_L[-1]
        raw = raw[:130]

    ver, size, total_cw, ec_cw, nblk, align_c = chosen
    data_cw_total = total_cw - ec_cw * nblk

    # Byte mode (0100) + 8-bit length + bytes + terminator + pad 0xEC / 0x11
    bits: list[int] = [0, 1, 0, 0]
    for sh in range(7, -1, -1):
        bits.append((len(raw) >> sh) & 1)
    for b in raw:
        for sh in range(7, -1, -1):
            bits.append((b >> sh) & 1)
    for _ in range(min(4, data_cw_total * 8 - len(bits))):
        bits.append(0)
    while len(bits) % 8 != 0:
        bits.append(0)
    data_bytes = [
        sum(bits[i + k] << (7 - k) for k in range(8))
        for i in range(0, len(bits), 8)
    ]
    pads = (0xEC, 0x11)
    pi = 0
    while len(data_bytes) < data_cw_total:
        data_bytes.append(pads[pi % 2])
        pi += 1

    # Split into blocks and interleave
    blk_len = data_cw_total // nblk
    d_blocks = [data_bytes[i * blk_len : (i + 1) * blk_len] for i in range(nblk)]
    e_blocks = [_rs_encode(b, ec_cw) for b in d_blocks]
    final_cw: list[int] = []
    for col in range(blk_len):
        for b in range(nblk):
            final_cw.append(d_blocks[b][col])
    for col in range(ec_cw):
        for b in range(nblk):
            final_cw.append(e_blocks[b][col])

    stream_bits: list[int] = []
    for cw in final_cw:
        for sh in range(7, -1, -1):
            stream_bits.append((cw >> sh) & 1)

    grid: list[list[int | None]] = [[None] * size for _ in range(size)]
    reserved = [[False] * size for _ in range(size)]

    def _set_fn(r: int, c: int, val: int) -> None:
        if 0 <= r < size and 0 <= c < size:
            grid[r][c] = val
            reserved[r][c] = True

    def _place_finder(tr: int, tc: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = tr + dr, tc + dc
                if 0 <= r < size and 0 <= c < size:
                    in_outer = 0 <= dr <= 6 and 0 <= dc <= 6
                    on_ring = dr in (0, 6) or dc in (0, 6)
                    in_core = 2 <= dr <= 4 and 2 <= dc <= 4
                    _set_fn(r, c, 1 if (in_outer and (on_ring or in_core)) else 0)

    _place_finder(0, 0)
    _place_finder(0, size - 7)
    _place_finder(size - 7, 0)

    # Alignment patterns
    for ar in align_c:
        for ac in align_c:
            if (ar == 6 and ac == 6) or (ar == 6 and ac == size - 7) or (ar == size - 7 and ac == 6):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    val = 1 if (abs(dr) == 2 or abs(dc) == 2 or (dr == 0 and dc == 0)) else 0
                    _set_fn(ar + dr, ac + dc, val)

    # Timing lines + dark module + reserve format areas
    for i in range(8, size - 8):
        if not reserved[6][i]:
            _set_fn(6, i, 1 if i % 2 == 0 else 0)
        if not reserved[i][6]:
            _set_fn(i, 6, 1 if i % 2 == 0 else 0)
    _set_fn(size - 8, 8, 1)

    for i in range(9):
        if i != 6:
            if not reserved[8][i]:
                reserved[8][i] = True
                grid[8][i] = 0
            if not reserved[i][8]:
                reserved[i][8] = True
                grid[i][8] = 0
    for i in range(8):
        reserved[8][size - 1 - i] = True
        grid[8][size - 1 - i] = 0
        reserved[size - 1 - i][8] = True
        grid[size - 1 - i][8] = 0

    # Zigzag data placement with Mask 0 ((r + c) % 2 == 0)
    bit_idx = 0
    upward = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not reserved[r][c]:
                    b = stream_bits[bit_idx] if bit_idx < len(stream_bits) else 0
                    bit_idx += 1
                    if (r + c) % 2 == 0:
                        b ^= 1
                    grid[r][c] = b
        upward = not upward
        col -= 2

    # Format bits for ECC Level L (01) + Mask 0 (000) -> precomputed BCH + XOR 0x5412 = 0b111011111000100 (0x77C4)
    fmt = 0x77C4
    fmt_bits = [(fmt >> i) & 1 for i in range(15)]  # LSB=0..MSB=14
    top_left_coords = [
        (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
        (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),
    ]
    for idx, (r, c) in enumerate(top_left_coords):
        grid[r][c] = fmt_bits[14 - idx]
    for idx in range(7):
        grid[size - 1 - idx][8] = fmt_bits[14 - idx]
    for idx in range(7, 15):
        grid[8][size - 15 + idx] = fmt_bits[14 - idx]

    dim = (size + 2 * border) * box_px
    rects: list[str] = [f'<rect width="{dim}" height="{dim}" fill="#ffffff" rx="10"/>']
    for r in range(size):
        for c in range(size):
            if grid[r][c] == 1:
                px = (c + border) * box_px
                py = (r + border) * box_px
                rects.append(f'<rect x="{px}" y="{py}" width="{box_px}" height="{box_px}" fill="#0f172a"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {dim} {dim}" width="{dim}" height="{dim}" '
        f'role="img" aria-label="AEGIS-M4 Offline LAN Pairing QR">'
        + "".join(rects)
        + "</svg>"
    )


# ==============================================================================
# Zero-Server <350 KB Standalone HTML5 Phone Pocket Survival Companion (#044, #099)
# ==============================================================================

def build_phone_companion_html(
    *,
    country_profile: dict[str, Any],
    broadcasts: dict[str, Any],
    crisis_72h_plan: dict[str, Any],
    ration_schedule: dict[str, Any],
    pinned_manuals: list[dict[str, Any]],
) -> str:
    """Build a single-file, zero-server offline HTML5 survival app for household phones while MacBook sleeps."""
    from edge_runtime.localization.country_profiles import get_country_profile
    from edge_runtime.references.formulary_navigator import localize_clinical_text

    c_code = str(country_profile.get("code") or "PT").strip().upper()
    full_prof = get_country_profile(c_code)
    c_flag = html.escape(str(country_profile.get("flag") or full_prof.flag))
    c_name = html.escape(str(country_profile.get("name_en") or full_prof.name_en))
    c_grid = html.escape(str(country_profile.get("power_grid_short") or full_prof.power_grid_short))
    c_radio = html.escape(str(country_profile.get("radio_short") or full_prof.radio_short))
    contacts_list = list(country_profile.get("contacts") or full_prof.contacts)
    contacts_html = "".join(
        f"<li><strong>{html.escape(str(ct.get('number', '')))}</strong> — {html.escape(str(ct.get('service') or ct.get('service_en') or ct.get('service_pt') or ''))}</li>"
        for ct in contacts_list
    )
    bleach_default_pct = "6.0" if c_code in ("US", "CA") else "4.2"
    bleach_clear_ml = "0.67" if c_code in ("US", "CA") else "0.95"
    bleach_clear_drops = "13" if c_code in ("US", "CA") else "19"
    bleach_murky_ml = "1.33" if c_code in ("US", "CA") else "1.90"
    bleach_murky_drops = "27" if c_code in ("US", "CA") else "38"

    def _loc_html(s: str) -> str:
        return html.escape(localize_clinical_text(s, c_code))

    am_list = "".join(f"<li><strong>{html.escape(x)}</strong></li>" for x in broadcasts.get("am_mw_lw_frequencies", []))
    fm_list = "".join(f"<li>{html.escape(x)}</li>" for x in broadcasts.get("fm_emergency_network", []))
    bcast_proto = html.escape(str(broadcasts.get("battery_conservation_protocol", "")))

    sched_rows = "".join(
        f'<div class="card"><div class="badge">{html.escape(a["phase_window"])} · #{a["priority_rank"]} · {html.escape(a["safety_class"])}</div>'
        f'<h3>{_loc_html(a["title"])}</h3><p>{_loc_html(a["exact_action"])}</p>'
        f'<small>Ref: {html.escape(a["linked_tool_or_manual"])} [{html.escape(a["source_doc_id"])}]</small></div>'
        for a in crisis_72h_plan.get("schedule", [])
    )

    ration_rows = "".join(
        f"<tr><td>{html.escape(r['name'])}</td><td><strong>{r['daily_grams_or_ml']} g/mL</strong></td>"
        f"<td>{r['daily_kcal']} kcal</td><td>{'10m 100°C BOIL!' if r.get('requires_10min_100c_boil') else 'Standard'}</td></tr>"
        for r in ration_schedule.get("daily_item_allocations", [])
    ) or "<tr><td colspan='4'>Log pantry items in Section 7 before exporting to populate custom gram rations.</td></tr>"

    manuals_html = "".join(
        f"<details class='card'><summary><strong>{html.escape(m['manual_id'])}</strong> — {_loc_html(m['title_en'])}</summary>"
        f"<p><em>Fallback:</em> {_loc_html(' '.join(m.get('austere_tool_fallbacks', ())))}</p>"
        + "<ol>" + "".join(f"<li>{_loc_html(s)}</li>" for s in m.get("step_by_step_procedure", ())) + "</ol>"
        + f"<p class='stop'><strong>STOP:</strong> {_loc_html(' '.join(m.get('hard_stop_boundaries', ())))}</p></details>"
        for m in pinned_manuals[:12]
    )

    meta_json = html.escape(json.dumps({"country": c_code, "version": "9.4.1"}).replace("</", "<\\/"))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>AEGIS-M4 Pocket Phone Companion ({c_name})</title>
<style>
:root{{color-scheme:dark;--bg:#0b1120;--card:#131c31;--fg:#e2e8f0;--acc:#38bdf8;--warn:#f59e0b;--red:#ef4444;}}
body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--fg);margin:0;padding:14px;line-height:1.45;}}
h1{{font-size:1.25rem;margin:0 0 4px;}} h2{{font-size:1.05rem;color:var(--acc);border-bottom:1px solid #1e293b;padding-bottom:4px;margin-top:18px;}}
h3{{font-size:0.96rem;margin:6px 0;}}
.card{{background:var(--card);border:1px solid #1e293b;border-radius:10px;padding:11px;margin:9px 0;}}
.badge{{display:inline-block;background:#1e293b;color:var(--acc);font-size:0.75rem;font-weight:700;padding:2px 7px;border-radius:6px;}}
.stop{{color:#fca5a5;background:#2a1215;padding:7px;border-radius:6px;font-size:0.84rem;}}
table{{width:100%;border-collapse:collapse;font-size:0.84rem;}} th,td{{border-bottom:1px solid #1e293b;padding:6px 4px;text-align:left;}}
input{{background:#0f172a;color:#fff;border:1px solid #334155;border-radius:6px;padding:6px;width:78px;}}
button{{background:var(--acc);color:#0f172a;font-weight:700;border:none;border-radius:6px;padding:7px 12px;cursor:pointer;}}
.out{{margin-top:8px;font-weight:600;color:#86efac;font-size:0.88rem;}}
</style>
</head>
<body data-aegis="{meta_json}">
<h1>🛡️ AEGIS-M4 Zero-Battery Phone Companion</h1>
<small>{c_flag} {c_name} · Grid: {c_grid} · Radio: {c_radio} · Works 100% Offline While MacBook Is Powered OFF</small>

<h2>0. Emergency Contacts ({c_name})</h2>
<div class="card">
  <ul>{contacts_html}</ul>
</div>

<h2>1. Interactive Offline Life-Safety Calculators</h2>
<div class="card">
  <h3>💧 WHO Pediatric / Household ORS &amp; Bleach Chlorination</h3>
  <div>Boiled Water (L): <input id="ors-l" type="number" value="1" step="0.5" min="0.5"/>
  Child Weight (kg): <input id="ors-kg" type="number" value="24" step="1" min="3"/>
  <button onclick="calcOrs()">Compute ORS</button></div>
  <div id="ors-out" class="out">1.0 L boiled water + 2.6 g (1/2 level tsp) salt + 18.0 g (6 level tsp) sugar. Taste check: NEVER saltier than tears!</div>
  <hr style="border-color:#1e293b;margin:10px 0"/>
  <div>Clear Water (L): <input id="bl-l" type="number" value="20" step="1" min="1"/>
  Plain Bleach (%): <input id="bl-p" type="number" value="{bleach_default_pct}" step="0.1" min="1"/>
  <button onclick="calcBleach()">Compute Bleach</button></div>
  <div id="bl-out" class="out">20 L @ {bleach_default_pct}% plain unscented bleach = {bleach_clear_ml} mL (~{bleach_clear_drops} drops) clear / {bleach_murky_ml} mL (~{bleach_murky_drops} drops) settled; wait 30 min (60 min if &lt;10°C).</div>
</div>

<div class="card">
  <h3>🥩 Zero-Power Meat Dry-Salting (Protects 100 g ORS Salt)</h3>
  <div>Meat (kg): <input id="mt-kg" type="number" value="3.5" step="0.5" min="0.5"/>
  Total Pantry Salt (g): <input id="mt-s" type="number" value="450" step="10" min="50"/>
  <button onclick="calcMeat()">Compute Cure</button></div>
  <div id="mt-out" class="out">Slice whole-muscle slabs &lt;=2.5 cm thick: 350 g NaCl (10% salt-box) + 100 g reserved for clinical ORS.</div>
</div>

<h2>2. Active 72-Hour Multi-Crisis Stabilization Schedule</h2>
{sched_rows}

<h2>3. Daily Household Pantry Ration Table</h2>
<div class="card">
  <small>Daily Target: <strong>{html.escape(str(ration_schedule.get('daily_target_kcal', 0)))} kcal/day</strong> · Max Runway: <strong>{html.escape(str(ration_schedule.get('max_supported_days_at_mode', 0)))} days</strong> · Cooking Water: <strong>{html.escape(str(ration_schedule.get('daily_cooking_water_required_L', 0)))} L/day</strong></small>
  <table><thead><tr><th>Staple</th><th>Daily Portion</th><th>Energy</th><th>Prep Gate</th></tr></thead><tbody>{ration_rows}</tbody></table>
</div>

<h2>4. National AM / LW / FM Blackout Broadcast Frequencies</h2>
<div class="card">
  <ul>{am_list}{fm_list}</ul>
  <p><small>{bcast_proto}</small></p>
</div>

<h2>5. Pinned Offline Austere Field Manuals</h2>
{manuals_html}

<script>
function calcOrs(){{
  var l=Math.max(0.5,parseFloat(document.getElementById('ors-l').value)||1);
  var kg=Math.max(3,parseFloat(document.getElementById('ors-kg').value)||24);
  var salt=(l*2.6).toFixed(1), sug=(l*18.0).toFixed(1), sip=Math.min(250,Math.round(kg*7.5));
  document.getElementById('ors-out').textContent=l.toFixed(1)+' L cooled boiled water + '+salt+' g ('+(l*0.5).toFixed(1)+' level tsp) salt + '+sug+' g ('+(l*6).toFixed(1)+' level tsp) sugar. Give ~'+sip+' mL after each loose stool in 5 mL sips. MUST NOT taste saltier than tears!';
}}
function calcBleach(){{
  var l=Math.max(1,parseFloat(document.getElementById('bl-l').value)||20);
  var p=Math.max(1,parseFloat(document.getElementById('bl-p').value)||4.2);
  var ml2=(l*2.0/(p*10)).toFixed(2), ml4=(l*4.0/(p*10)).toFixed(2);
  document.getElementById('bl-out').textContent='Clear water: '+ml2+' mL (~'+Math.round(ml2*20)+' drops) | Settled well/rain water: '+ml4+' mL (~'+Math.round(ml4*20)+' drops). Contact >=30 min (60 min <10°C). NEVER use on fuel/chemical water!';
}}
function calcMeat(){{
  var kg=Math.max(0.2,parseFloat(document.getElementById('mt-kg').value)||3.5);
  var s=Math.max(0,parseFloat(document.getElementById('mt-s').value)||450);
  var need=Math.round(kg*100), avail=Math.max(0,s-100), maxKg=(avail/100).toFixed(2);
  document.getElementById('mt-out').textContent=(need<=avail?'OK: ':'SALT LIMIT WARNING: ')+'Needs '+need+' g salt (10% dry cure on <=2.5 cm slabs at <=12°C). Protecting 100 g for ORS allows curing up to '+maxKg+' kg.';
}}
</script>
</body>
</html>"""
