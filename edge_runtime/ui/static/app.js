/* AEGIS-M4 Offline UI Controller — Vanilla ES6, Zero External Dependencies */
(function () {
  "use strict";

  const state = {
    lang: "en",
    zoom: 1.0,
    pinoutVisible: true,
    activeSessionId: null,
  };

  function $(id) { return document.getElementById(id); }

  function showSection(name) {
    document.querySelectorAll(".section").forEach((el) => el.classList.remove("active"));
    document.querySelectorAll(".nav-btn").forEach((el) => el.classList.remove("active"));
    const sec = $("sec-" + name);
    const btn = $("nav-" + name);
    if (sec) sec.classList.add("active");
    if (btn) btn.classList.add("active");

    if (name === "diagnostics") loadFaultTrees();
    if (name === "library") runLibrarySearch();
    if (name === "maps") loadOfflineMap();
    if (name === "inventory") loadInventory();
    if (name === "plans") loadPMR446();
    if (name === "health") loadHealth();
  }

  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => showSection(btn.dataset.section));
  });

  // Keyboard navigation shortcuts (Alt+1..9; supports macOS Option via ev.code Digit1..9)
  document.addEventListener("keydown", (ev) => {
    if (!ev.altKey) return;
    let digit = null;
    if (ev.key >= "1" && ev.key <= "9") {
      digit = parseInt(ev.key, 10);
    } else if (ev.code && /^Digit([1-9])$/.test(ev.code)) {
      digit = parseInt(ev.code.slice(5), 10);
    }
    if (digit !== null) {
      const btns = document.querySelectorAll(".nav-btn");
      if (btns[digit - 1]) {
        ev.preventDefault();
        btns[digit - 1].click();
        btns[digit - 1].focus();
      }
    }
  });

  // Accessibility toggles
  $("toggle-text-btn").addEventListener("click", (ev) => {
    const on = document.body.classList.toggle("large-text");
    ev.target.setAttribute("aria-pressed", String(on));
  });
  $("toggle-contrast-btn").addEventListener("click", (ev) => {
    const on = document.body.classList.toggle("high-contrast");
    ev.target.setAttribute("aria-pressed", String(on));
  });
  $("lang-select").addEventListener("change", (ev) => {
    state.lang = ev.target.value;
    loadEmergencyDashboard();
  });

  // 1. Emergency Dashboard (Zero-LLM)
  async function loadEmergencyDashboard() {
    const resp = await fetch(`/api/emergency/guides?lang=${encodeURIComponent(state.lang)}`);
    const data = await resp.json();
    $("emergency-contacts").innerHTML = data.contacts
      .map((c) => `<div class="contact-chip"><strong>${c.number}</strong> — ${c.service} (${c.scope})</div>`)
      .join("");
    $("emergency-guides-grid").innerHTML = data.guides
      .map((g) => `
        <article class="card ${g.safety_class === "BLACK" ? "card-black" : "card-emergency"}">
          <span class="pill pill-${g.safety_class}">[${g.safety_class} STOP/HAZARD]</span>
          <span class="pill" style="margin-left:6px">${g.horizon}</span>
          <h2 style="margin-top:10px">${g.title}</h2>
          <strong>IMMEDIATE ACTION</strong>
          <ul>${g.immediate_action.map((s) => `<li>${s}</li>`).join("")}</ul>
          <strong>STOP CONDITIONS</strong>
          <ul>${g.stop_conditions.map((s) => `<li>${s}</li>`).join("")}</ul>
          <small>Source: ${g.source_citation}</small>
        </article>
      `)
      .join("");
  }

  // 2. Ask AEGIS
  $("ask-submit-btn").addEventListener("click", async () => {
    const query = $("ask-query").value.trim();
    if (!query) return;
    const resp = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query,
        profile: $("ask-profile").value,
        jurisdiction: $("ask-jurisdiction").value,
        user_role: $("ask-role").value,
        language: state.lang,
      }),
    });
    const data = await resp.json();
    $("ask-result-card").style.display = "block";
    $("ask-badges").innerHTML = `
      <span class="pill pill-${data.classification}">[${data.classification}]</span>
      <span class="pill" style="margin-left:6px">PROFILE: ${data.profile_used}</span>
      <span class="pill" style="margin-left:6px">${data.llm_used ? "LOCAL MLX" : "DETERMINISTIC NO-LLM"}</span>
    `;
    $("ask-output").textContent = data.answer_text;
    $("ask-citations").innerHTML = (data.citations || [])
      .map((c) => `<button type="button" class="citation-link" data-doc="${c.doc_id}">Inspect Source: ${c.doc_id} (${c.section_or_page})</button>`)
      .join("");
    document.querySelectorAll(".citation-link").forEach((b) => {
      b.addEventListener("click", () => inspectSource(b.dataset.doc));
    });
  });

  async function inspectSource(docId) {
    const resp = await fetch(`/api/library/source/${encodeURIComponent(docId)}`);
    const data = await resp.json();
    showSection("library");
    $("source-modal").style.display = "block";
    $("source-modal-content").textContent = JSON.stringify(data, null, 2);
  }

  // 3. Diagnostics Fault-Tree Stepper
  async function loadFaultTrees() {
    const resp = await fetch("/api/diagnostics/trees");
    const trees = await resp.json();
    const sel = $("diag-tree-select");
    if (sel.options.length === 0) {
      sel.innerHTML = trees.map((t) => `<option value="${t.tree_id}">${t.tree_id} — ${t.title}</option>`).join("");
    }
  }

  $("diag-start-btn").addEventListener("click", async () => {
    const treeId = $("diag-tree-select").value;
    const tools = $("diag-tools-input").value.split(",").map((s) => s.trim()).filter(Boolean);
    const resp = await fetch("/api/diagnostics/sessions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tree_id: treeId, available_tools: tools }),
    });
    const data = await resp.json();
    state.activeSessionId = data.session_id;
    renderStepper(data.session_id, data.tree, data.states);
  });

  function renderStepper(sessionId, tree, states) {
    const container = $("diag-stepper");
    container.innerHTML = `<div class="card"><h2>Session ${sessionId} — ${tree.title}</h2>` +
      tree.nodes.map((node) => {
        const st = states[node.node_id] || "LOCKED";
        const reqs = node.evidence_requirements.map((req, idx) => {
          const inputId = `meas-${node.node_id}-${idx}`;
          if (req.required_boolean !== null) {
            return `<label><input type="checkbox" id="${inputId}" data-key="${req.key}" data-type="bool" style="width:auto;margin-right:6px" /> ${req.description}</label>`;
          }
          return `<label for="${inputId}">${req.description} (${req.unit || ""})</label><input id="${inputId}" type="number" step="0.1" data-key="${req.key}" data-type="num" data-unit="${req.unit || ""}" />`;
        }).join("");
        return `
          <div class="node-step node-${st}" id="step-${node.node_id}">
            <strong>${node.title}</strong> <span class="pill">[${st}]</span>
            <p>${node.instruction}</p>
            <small>Stop condition: ${node.stop_conditions.join("; ")}</small>
            <div>${reqs}</div>
            <button type="button" class="btn btn-secondary complete-node-btn" data-node="${node.node_id}" style="margin-top:8px">Verify &amp; Complete Step</button>
            <div id="msg-${node.node_id}" style="margin-top:6px;font-weight:600"></div>
          </div>
        `;
      }).join("") + `</div>`;

    container.querySelectorAll(".complete-node-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const nid = btn.dataset.node;
        const stepEl = $("step-" + nid);
        const measurements = [];
        stepEl.querySelectorAll("input[data-key]").forEach((inp) => {
          if (inp.dataset.type === "bool") {
            measurements.push({ key: inp.dataset.key, boolean_value: inp.checked, instrument_used: "operator-check" });
          } else if (inp.value !== "") {
            measurements.push({ key: inp.dataset.key, numeric_value: parseFloat(inp.value), unit: inp.dataset.unit || null, instrument_used: "multimeter/gauge" });
          }
        });
        const r = await fetch(`/api/diagnostics/sessions/${encodeURIComponent(sessionId)}/nodes/${encodeURIComponent(nid)}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ measurements }),
        });
        const res = await r.json();
        const sessResp = await fetch(`/api/diagnostics/sessions/${encodeURIComponent(sessionId)}`);
        const sessData = await sessResp.json();
        renderStepper(sessionId, sessData.tree, sessData.states);
        const msgEl = $("msg-" + nid);
        if (msgEl) msgEl.textContent = res.validation.rationale;
      });
    });
  }

  // 4. Library & Schematic Viewer
  async function runLibrarySearch() {
    const q = $("lib-search-input").value.trim();
    const resp = await fetch(`/api/library/search?q=${encodeURIComponent(q)}`);
    const data = await resp.json();
    $("lib-results").innerHTML = data.results.map((item) => `
      <div class="node-step">
        <strong>${item.record.title}</strong>
        <span class="pill" style="margin-left:6px">${item.record.domain_id}</span>
        <p>${item.record.body_text.slice(0, 320)}...</p>
        <button type="button" class="citation-link" data-doc="${item.citation.doc_id}">Inspect Provenance: ${item.citation.doc_id}</button>
      </div>
    `).join("") || "<p>No verified local records matched.</p>";
    $("lib-results").querySelectorAll(".citation-link").forEach((b) => {
      b.addEventListener("click", () => inspectSource(b.dataset.doc));
    });
  }
  $("lib-search-btn").addEventListener("click", runLibrarySearch);

  $("zoom-in-btn").addEventListener("click", () => {
    state.zoom = Math.min(2.2, state.zoom + 0.2);
    $("schematic-group").setAttribute("transform", `scale(${state.zoom.toFixed(2)})`);
  });
  $("zoom-out-btn").addEventListener("click", () => {
    state.zoom = Math.max(0.6, state.zoom - 0.2);
    $("schematic-group").setAttribute("transform", `scale(${state.zoom.toFixed(2)})`);
  });
  $("toggle-pinout-btn").addEventListener("click", () => {
    state.pinoutVisible = !state.pinoutVisible;
    $("pinout-overlay").style.display = state.pinoutVisible ? "inline" : "none";
  });
  $("photo-upload-input").addEventListener("change", async (ev) => {
    const f = ev.target.files[0];
    if (!f) return;
    const fd = new FormData();
    fd.append("file", f);
    const resp = await fetch("/api/library/photo-inspect", { method: "POST", body: fd });
    const data = await resp.json();
    $("photo-inspect-out").style.display = "block";
    $("photo-inspect-out").textContent = JSON.stringify(data, null, 2);
  });

  // 5. Calculators
  $("run-pv-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/calculators/pv_cold_voc_calculator", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        modules_in_series: parseInt($("pv-ns").value, 10),
        voc_stc: { value: parseFloat($("pv-voc").value), unit: "V" },
        beta_voc_pct_per_c: { value: parseFloat($("pv-beta").value), unit: "%/degC" },
        t_min: { value: parseFloat($("pv-tmin").value), unit: "degC" },
        inverter_vmax_dc: { value: parseFloat($("pv-vmax").value), unit: "V" },
      }),
    });
    $("calc-output").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  $("run-water-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/calculators/water_treatment_safety_check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        water_volume: { value: parseFloat($("w-vol").value), unit: "liter" },
        bleach_concentration_pct: parseFloat($("w-pct").value),
        water_clarity: $("w-clarity").value,
        chemical_or_fuel_suspected: $("w-chem").value === "yes",
        has_dpd_test_kit: false,
      }),
    });
    $("calc-output").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  // 6. Offline Maps
  async function loadOfflineMap() {
    const resp = await fetch("/api/maps/geojson");
    const geo = await resp.json();
    $("map-vintage-banner").innerHTML = `<strong>Map Vintage: ${geo.metadata.map_vintage_date} (${geo.metadata.datum})</strong> — ${geo.metadata.currency_warning}`;
    const svg = $("offline-map-svg");
    // Simple WGS84 bounding box projection for Portugal (lat 36.8..42.3, lon -9.7..-6.0)
    const pts = geo.features.map((f) => {
      const [lon, lat] = f.geometry.coordinates;
      const x = Math.max(20, Math.min(380, ((lon - (-9.7)) / 3.7) * 360 + 20));
      const y = Math.max(20, Math.min(420, ((42.3 - lat) / 5.5) * 400 + 20));
      return `<g><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="7" fill="#c62828" /><text x="${(x + 10).toFixed(1)}" y="${(y + 4).toFixed(1)}" font-size="11">${f.properties.name.slice(0, 28)}</text></g>`;
    }).join("");
    svg.innerHTML = `<rect x="10" y="10" width="380" height="420" fill="none" stroke="#99b" stroke-dasharray="4 4"/>` + pts;
    $("wp-list").innerHTML = geo.features.map((f) => `<div>• <strong>${f.properties.name}</strong> (${f.geometry.coordinates[1].toFixed(4)}, ${f.geometry.coordinates[0].toFixed(4)} | UTM ${f.properties.utm.utm_zone})</div>`).join("");
  }

  $("add-wp-btn").addEventListener("click", async () => {
    const name = $("wp-name").value.trim();
    if (!name) return;
    await fetch("/api/maps/waypoints", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        waypoint_id: "WP-USR-" + Date.now().toString().slice(-5),
        name,
        category: $("wp-cat").value,
        lat: parseFloat($("wp-lat").value),
        lon: parseFloat($("wp-lon").value),
      }),
    });
    $("wp-name").value = "";
    loadOfflineMap();
  });

  // 7. Inventory
  async function loadInventory() {
    const resp = await fetch("/api/inventory");
    const data = await resp.json();
    $("inv-list").innerHTML = data.items.map((it) => `
      <div class="card">
        <strong>${it.name}</strong> <span class="pill">${it.category}</span>
        <div>${it.quantity} ${it.unit} ${it.expiration_date ? "| Exp: " + it.expiration_date : ""}</div>
      </div>
    `).join("") || "<p>No inventory items logged yet.</p>";
  }
  $("inv-add-btn").addEventListener("click", async () => {
    const name = $("inv-name").value.trim();
    if (!name) return;
    await fetch("/api/inventory", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        item_id: "INV-" + Date.now().toString().slice(-6),
        name,
        category: $("inv-cat").value,
        quantity: parseFloat($("inv-qty").value),
        unit: $("inv-unit").value,
        daily_consumption_rate: $("inv-rate").value ? parseFloat($("inv-rate").value) : null,
        expiration_date: $("inv-exp").value || null,
      }),
    });
    $("inv-name").value = "";
    loadInventory();
  });

  // 8. Equipment Law 4 Checks
  $("test-igbt-pinout-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/equipment/substitution", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        category: "SEMICONDUCTOR",
        original_part_or_material: "IKW40N120H3",
        candidate_part_or_material: "BAD-TO247-PINOUT",
        original_specs: { device_type: "IGBT", package: "TO-247-3", pinout: "G-C-E", v_max_v: 1200, i_max_a: 40, v_gate_th_v: 5.8, gate_charge_nc: 160 },
        candidate_specs: { device_type: "IGBT", package: "TO-247-3", pinout: "C-G-E", v_max_v: 1200, i_max_a: 50, v_gate_th_v: 5.8, gate_charge_nc: 155 },
      }),
    });
    $("equip-sub-out").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  $("test-refrig-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/equipment/substitution", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        category: "REFRIGERANT",
        original_part_or_material: "R134a",
        candidate_part_or_material: "R600a",
        original_specs: { lubricant: "POE" },
        candidate_specs: { lubricant: "Mineral" },
      }),
    });
    $("equip-sub-out").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  // 9. PMR446
  async function loadPMR446() {
    const resp = await fetch("/api/comms/pmr446");
    const data = await resp.json();
    $("pmr446-table").innerHTML = `<p>${data.notice}</p><div class="grid">` +
      data.channels.map((c) => `<div class="contact-chip">Ch ${c.channel}: <strong>${c.freq_mhz} MHz</strong> (${c.max_erp_w} W)</div>`).join("") + `</div>`;
  }

  // 10. System Health
  async function loadHealth() {
    const resp = await fetch("/api/health");
    $("health-json").textContent = JSON.stringify(await resp.json(), null, 2);
  }
  $("refresh-health-btn").addEventListener("click", loadHealth);

  // Initial zero-LLM emergency dashboard load
  loadEmergencyDashboard();
})();
