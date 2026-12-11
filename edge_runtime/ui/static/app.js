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

    if (name === "ask") loadHouseholdMemory();
    if (name === "diagnostics") loadFaultTrees();
    if (name === "library") runLibrarySearch();
    if (name === "calculators") loadAllCalculators();
    if (name === "maps") loadOfflineMap();
    if (name === "inventory") loadInventory();
    if (name === "plans") { loadPMR446(); loadCommunity(); }
    if (name === "health") loadHealth();
    if (name === "workbench") { loadFieldManuals(); loadClinicalConditions(); loadJournalNotes(); }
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
      <span class="pill" style="margin-left:6px">${data.llm_used ? (data.adapter_used ? "LOCAL MLX + QLORA" : "LOCAL MLX") : "DETERMINISTIC NO-LLM"}</span>
    `;
    $("ask-reasoning-trace").textContent = JSON.stringify(data.reasoning_trace || [], null, 2);
    $("ask-output").textContent = data.answer_text;
    $("passage-highlight-box").style.display = "none";
    const passages = data.cited_passages || [];
    $("ask-citations").innerHTML = (data.citations || [])
      .map((c, idx) => `<button type="button" class="citation-link" data-doc="${c.doc_id}" data-idx="${idx}">Inspect Source: ${c.doc_id} (${c.section_or_page})</button>`)
      .join("");
    document.querySelectorAll(".citation-link").forEach((b) => {
      b.addEventListener("click", () => {
        const p = passages[parseInt(b.dataset.idx, 10)];
        if (p) {
          $("passage-highlight-box").style.display = "block";
          $("passage-highlight-text").textContent = `[${p.doc_id} | ${p.section_or_page}] ${p.title}\n\n${p.full_text}`;
        }
        inspectSource(b.dataset.doc);
      });
    });
  });

  async function loadHouseholdMemory() {
    const resp = await fetch("/api/memory");
    const data = await resp.json();
    $("mem-list").innerHTML = (data.notes || []).map((n) => `
      <div class="contact-chip" style="margin-bottom:6px; display:flex; justify-content:space-between; align-items:center">
        <span><strong>[${n.category}]</strong> ${n.text}</span>
        <button type="button" class="btn btn-secondary mem-del-btn" data-id="${n.note_id}" style="padding:2px 8px; font-size:0.8rem">Delete</button>
      </div>
    `).join("") || "<small>No encrypted household notes saved yet.</small>";
    $("mem-list").querySelectorAll(".mem-del-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        await fetch(`/api/memory/${encodeURIComponent(btn.dataset.id)}`, { method: "DELETE" });
        loadHouseholdMemory();
      });
    });
  }
  $("mem-add-btn").addEventListener("click", async () => {
    const text = $("mem-text").value.trim();
    if (!text) return;
    await fetch("/api/memory", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, category: $("mem-cat").value }),
    });
    $("mem-text").value = "";
    loadHouseholdMemory();
  });
  $("mem-undo-btn").addEventListener("click", async () => {
    await fetch("/api/memory/undo", { method: "POST" });
    loadHouseholdMemory();
  });

  $("diy-plan-btn").addEventListener("click", async () => {
    const query = $("ask-query").value.trim();
    if (!query) return;
    const resp = await fetch("/api/diy/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query,
        austere_no_help_mode: $("austere-mode-chk").checked,
        jurisdiction: $("ask-jurisdiction").value,
        user_role: $("ask-role").value,
        language: state.lang,
      }),
    });
    const plan = await resp.json();
    $("ask-result-card").style.display = "block";
    $("ask-badges").innerHTML = `
      <span class="pill pill-${plan.safety_classification}">[${plan.safety_classification}]</span>
      <span class="pill" style="margin-left:6px">OPEN-WORLD 4-TIER DIY LADDER</span>
      <span class="pill" style="margin-left:6px">${plan.corpus_gap_logged ? "GAP LOGGED FOR IMPORT" : "CORPUS GROUNDED"}</span>
    `;
    $("ask-output").textContent = JSON.stringify(plan, null, 2);
    $("ask-citations").innerHTML = (plan.supporting_citations || [])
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

  $("oem-import-btn").addEventListener("click", async () => {
    const f = $("oem-pdf-input").files[0];
    if (!f) return;
    const fd = new FormData();
    fd.append("file", f);
    fd.append("title", $("oem-title").value.trim() || f.name);
    fd.append("domain_id", $("oem-domain").value);
    fd.append("equipment_tag", $("oem-tag").value.trim());
    const resp = await fetch("/api/library/import-manual", { method: "POST", body: fd });
    const data = await resp.json();
    $("oem-import-out").style.display = "block";
    $("oem-import-out").textContent = JSON.stringify(data, null, 2);
  });

  $("sync-folder-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/library/sync-folder", { method: "POST" });
    const data = await resp.json();
    $("oem-import-out").style.display = "block";
    $("oem-import-out").textContent = JSON.stringify(data, null, 2);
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

  const CALC_TEMPLATES = {
    pv_cold_voc_calculator: { modules_in_series: 10, voc_stc: { value: 49.5, unit: "V" }, beta_voc_pct_per_c: { value: -0.30, unit: "%/degC" }, t_min: { value: -10, unit: "degC" }, inverter_vmax_dc: { value: 500, unit: "V" } },
    water_treatment_safety_check: { water_volume: { value: 20, unit: "liter" }, bleach_concentration_pct: 5.0, water_clarity: "clear", chemical_or_fuel_suspected: false, has_dpd_test_kit: false },
    thermal_heat_loss_calculator: { room_floor_area: { value: 20, unit: "m**2" }, ceiling_height: { value: 2.5, unit: "m" }, indoor_target_temp: { value: 18, unit: "degC" }, outdoor_temp: { value: 2, unit: "degC" }, insulation_grade: "standard_eu_home", occupants: 2, proposed_heat_source: "electric_or_passive" },
    food_ration_nutrition_planner: { adults: 2, children: 1, stored_calories: { value: 45000, unit: "kcal" }, activity_or_climate: "normal", fridge_temp: { value: 3.5, unit: "degC" }, hours_above_4c: 0 },
    agriculture_soil_crop_planner: { crop_key: "potato", plot_area: { value: 50, unit: "m**2" }, portugal_zone: "csa_south", measured_soil_ph: 5.5, soil_texture: "loam" },
    agronomy_crop_disease_and_ipm: { mode: "disease_pest_triage", crop_key: "potato", observed_symptoms: "dark brown water-soaked blotches white fuzz underside", spray_volume: { value: 10, unit: "liter" }, ambient_temp: { value: 20, unit: "degC" }, available_supplies: ["baking soda", "olive soap"] },
    fermentation_brine_and_saline_calculator: { mode: "who_homemade_ors", water_volume: { value: 1.0, unit: "liter" } },
    sodis_and_rainwater_calculator: { mode: "sodis", bottle_material: "clear_pet", bottle_volume: { value: 1.5, unit: "liter" }, turbidity_ntu: 5, sky_condition: "clear_or_partly_cloudy" },
    diy_soap_saponification_calculator: { oil_type: "olive_oil", oil_mass: { value: 1000, unit: "g" }, alkali_type: "naoh_bar_soap", superfat_pct: 5.0 },
    ev_bms_soh_diagnostic_evaluator: { vehicle_model: "renault_zoe", pack_voltage: { value: 390, unit: "V" }, aux_12v_voltage: { value: 12.6, unit: "V" }, cell_min_mv: 3710, cell_max_mv: 3732, reported_soh_pct: 72.0, isolation_resistance_kohm: 4500, pe_earth_resistance_ohm: 65 },
    pump_head_power_calculator: { flow_rate: { value: 40, unit: "liter / minute" }, static_head: { value: 25, unit: "m" }, suction_lift_m: 4.0, pipe_length: { value: 50, unit: "m" }, pipe_inner_diameter: { value: 32, unit: "mm" }, pipe_material: "hdpe_pvc" },
    refrigerant_pt_reference: { refrigerant: "R600A", temperature: { value: 25, unit: "degC" } },
    fuel_consumption_planner: { fuel_type: "diesel", rated_power: { value: 5.0, unit: "kW" }, load_fraction: 0.5, fuel_reserve: { value: 40, unit: "liter" }, indoor_or_garage_operation: false, backfeed_wall_outlet: false },
    solar_production_estimator: { array_power: { value: 3.0, unit: "kW" }, region: "portugal_central", season: "winter", system_derate: 0.72 },
    environmental_exposure_calculator: { air_temp: { value: 36, unit: "degC" }, relative_humidity_pct: 60, wind_speed: { value: 15, unit: "km / hour" } },
    material_mix_and_compatibility_checker: { mode: "masonry_mix", mix_type: "lime_mortar_nhl35_1_3", wet_volume: { value: 0.25, unit: "m**3" }, is_load_bearing_structural: false },
    work_rest_fatigue_planner: { hours_awake: 19, sleep_last_24h_hours: 4, ambient_temp_c: 30, planned_task_risk: "RED" },
    fastener_torque_lookup: { metric_size: "M10", property_class: "8.8", threads_lubricated: false },
    food_preservation_validator: { recipe_key: "green_beans", canner_type: "pressure_canner", gauge_type: "dial", jar_size: "pint", altitude: { value: 300, unit: "m" } },
    water_supply_planner: { people_count: 3, stored_water: { value: 90, unit: "liter" }, scenario_tier: "minimum_survival" },
    rigging_load_calculator: { load_mass: { value: 200, unit: "kg" }, sling_legs: 2, sling_angle_deg: 60, single_sling_wll: { value: 1000, unit: "kg" }, anchor_wll: { value: 1500, unit: "kg" }, pulley_ratio: 2, overhead_personnel: false },
    navigation_geodesy_calculator: { lat1: 38.7223, lon1: -9.1393, lat2: 41.1579, lon2: -8.6291, datum: "WGS84", terrain: "road" },
    antenna_dimension_calculator: { frequency_mhz: 446.00625, jurisdiction: "PT" },
    welding_parameter_lookup: { consumable_sku: "LINCOLN-NR211-MP-0.9MM", structural_load_bearing: false, base_thickness_mm: 4.0 },
    cable_voltage_drop_calculator: { current: { value: 30, unit: "A" }, one_way_length: { value: 10, unit: "m" }, conductor_area: { value: 10, unit: "mm**2" }, system_voltage: { value: 48, unit: "V" }, material: "copper" },
    battery_runtime_calculator: { battery_capacity: { value: 5.12, unit: "kWh" }, load_power: { value: 400, unit: "W" }, usable_dod_pct: 80, inverter_efficiency_pct: 90 },
  };

  async function loadAllCalculators() {
    const sel = $("calc-all-select");
    if (!sel || sel.options.length > 0) return;
    const resp = await fetch("/api/calculators");
    const tools = await resp.json();
    sel.innerHTML = tools.map((t) => `<option value="${t.tool_id}">[${t.domain_id}] ${t.tool_id} — ${t.title}</option>`).join("");
    const updateTemplate = () => {
      const tpl = CALC_TEMPLATES[sel.value] || {};
      $("calc-json-input").value = JSON.stringify(tpl, null, 2);
    };
    sel.addEventListener("change", updateTemplate);
    updateTemplate();
  }

  $("run-generic-calc-btn").addEventListener("click", async () => {
    const toolId = $("calc-all-select").value;
    let payload;
    try {
      payload = JSON.parse($("calc-json-input").value);
    } catch (err) {
      $("calc-output").textContent = "Invalid JSON input: " + err.message;
      return;
    }
    const resp = await fetch(`/api/calculators/${encodeURIComponent(toolId)}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    $("calc-output").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  $("load-crops-ref-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/reference/crops");
    $("calc-output").textContent = JSON.stringify(await resp.json(), null, 2);
  });
  $("load-ipm-ref-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/reference/crop-diseases");
    $("calc-output").textContent = JSON.stringify(await resp.json(), null, 2);
  });
  $("load-refrig-ref-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/reference/refrigerants");
    $("calc-output").textContent = JSON.stringify(await resp.json(), null, 2);
  });
  $("load-fasteners-ref-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/reference/fasteners");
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

  // 9. PMR446 & Domain 24 Community Recovery
  async function loadPMR446() {
    const resp = await fetch("/api/comms/pmr446");
    const data = await resp.json();
    $("pmr446-table").innerHTML = `<p>${data.notice}</p><div class="grid">` +
      data.channels.map((c) => `<div class="contact-chip">Ch ${c.channel}: <strong>${c.freq_mhz} MHz</strong> (${c.max_erp_w} W)</div>`).join("") + `</div>`;
  }

  async function loadCommunity() {
    const resp = await fetch("/api/community/bundle");
    const data = await resp.json();
    $("community-tiers").innerHTML = data.power_priority_tiers
      .map((t) => `<div class="contact-chip"><strong>Tier ${t.tier}: ${t.category}</strong> — ${t.examples}</div>`)
      .join("");
    $("comm-roster").innerHTML = data.members.length
      ? data.members.map((m) => `<div class="node-step"><strong>${m.display_name}</strong> <span class="pill">[${m.status}]</span> ${m.medical_power_dependency ? "<span class='pill pill-RED'>TIER-1 MEDICAL POWER</span>" : ""} ${m.pmr446_channel ? "| PMR Ch " + m.pmr446_channel : ""}</div>`).join("")
      : "<p>No consent-verified neighborhood check-ins logged yet.</p>";
  }

  $("comm-add-btn").addEventListener("click", async () => {
    const name = $("comm-name").value.trim();
    if (!name) return;
    const resp = await fetch("/api/community/members", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        member_id: "MEM-" + Date.now().toString().slice(-6),
        display_name: name,
        consent_recorded: $("comm-consent").checked,
        medical_power_dependency: $("comm-medpower").checked,
        needs_evacuation_assistance: $("comm-evac").checked,
        pmr446_channel: $("comm-ch").value ? parseInt($("comm-ch").value, 10) : null,
        status: $("comm-status").value,
      }),
    });
    const out = await resp.json();
    if (!resp.ok) {
      $("comm-msg").textContent = out.detail || "Consent required.";
      return;
    }
    $("comm-msg").textContent = "Recorded consent-verified check-in for " + out.display_name;
    $("comm-name").value = "";
    loadCommunity();
  });

  // 10. System Health
  async function loadHealth() {
    const resp = await fetch("/api/health");
    $("health-json").textContent = JSON.stringify(await resp.json(), null, 2);
  }
  $("refresh-health-btn").addEventListener("click", loadHealth);

  // 11. Austere Field Manuals, Clinical Spine, Field Journal, Learning Tracks, Kiwix Catalog & Cyber Workbench
  function escHtml(val) {
    return String(val == null ? "" : val)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  async function openFieldManualDetail(manualId) {
    const reader = $("fm-detail-reader");
    reader.style.display = "block";
    reader.innerHTML = "<p>Loading full engineering dossier &amp; verbatim primary textbook chapters...</p>";
    const resp = await fetch(`/api/manuals/${encodeURIComponent(manualId)}?max_passages=6`);
    if (!resp.ok) {
      reader.innerHTML = "<p>Failed to load manual.</p>";
      return;
    }
    const m = await resp.json();
    const specRows = m.reference_specs_table || [];
    let tableHtml = "";
    if (specRows.length > 0) {
      const cols = Object.keys(specRows[0]);
      const ths = cols.map((c) => `<th style="text-align:left;padding:6px;border-bottom:2px solid #ccc">${escHtml(c.replace(/_/g, " ").toUpperCase())}</th>`).join("");
      const trs = specRows
        .map(
          (row) =>
            `<tr>${cols.map((c) => `<td style="padding:6px;border-bottom:1px solid #e5e5ea;vertical-align:top">${escHtml(row[c])}</td>`).join("")}</tr>`
        )
        .join("");
      tableHtml = `<h4>Quantitative Engineering Reference Table</h4><div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table></div>`;
    }

    const stepsHtml = (m.step_by_step_procedure || []).map((s) => `<li style="margin-bottom:6px">${escHtml(s)}</li>`).join("");
    const ptNotesHtml = (m.portugal_eu_adaptation_notes || []).map((n) => `<li style="margin-bottom:4px">${escHtml(n)}</li>`).join("");
    const stopsHtml = (m.hard_stop_boundaries || []).map((s) => `<li style="color:#b71c1c;font-weight:600;margin-bottom:4px">STOP: ${escHtml(s)}</li>`).join("");
    const passagesHtml = (m.verbatim_literature_passages || [])
      .map(
        (p) =>
          `<div style="border:1px solid #d2d2d7;border-radius:8px;padding:10px;margin-top:8px;background:#fafafa">` +
          `<div style="font-weight:700;font-size:13px">[${escHtml(p.doc_id)}] ${escHtml(p.document_title)} — ${escHtml(p.section_or_page)}</div>` +
          `<div style="font-size:12px;color:#515154;margin-bottom:6px">Publisher: ${escHtml(p.publisher)} (${escHtml(p.published_at)}) | License: ${escHtml(p.license)}</div>` +
          `<pre class="output" style="margin:0;max-height:220px;overflow-y:auto;white-space:pre-wrap">${escHtml(p.verbatim_excerpt)}</pre>` +
          `</div>`
      )
      .join("");

    reader.innerHTML =
      `<div style="border:2px solid #0071e3;border-radius:10px;padding:14px;background:#fff">` +
      `<div style="font-size:12px;font-weight:700;color:#0071e3">${escHtml(m.manual_id)} | Domain ${escHtml(m.domain_id)} | Safety: ${escHtml(m.safety_class)} | Horizon: ${escHtml(m.time_horizon)}</div>` +
      `<h3 style="margin:4px 0">${escHtml(m.title_en)}</h3>` +
      `<div style="color:#515154;font-weight:600;margin-bottom:10px">${escHtml(m.title_pt)}</div>` +
      `<p><strong>Ideal Tools:</strong> ${escHtml((m.required_tools_ideal || []).join("; "))}</p>` +
      `<p><strong>Missing-Tool Austere Fallback (Law 9):</strong> ${escHtml((m.austere_tool_fallbacks || []).join(" "))}</p>` +
      `<h4>Step-by-Step Verified Procedure</h4><ol>${stepsHtml}</ol>` +
      tableHtml +
      `<h4>Portugal &amp; EU Metric / Regulatory Adaptation</h4><ul>${ptNotesHtml}</ul>` +
      `<h4>Non-Bypassable Safety Stop Boundaries (Law 2)</h4><ul>${stopsHtml}</ul>` +
      `<h4>Attached Verbatim Primary-Literature Chapters &amp; Tables (${escHtml(m.literature_passages_count)} excerpts from ${escHtml(m.literature_sources_count)} published books)</h4>` +
      passagesHtml +
      `</div>`;
  }

  async function loadFieldManuals() {
    const pillar = $("fm-pillar-select").value;
    const q = $("fm-search-q").value.trim();
    const url = `/api/manuals?q=${encodeURIComponent(q)}` + (pillar ? `&pillar=${encodeURIComponent(pillar)}` : "");
    const resp = await fetch(url);
    const data = await resp.json();
    const out = $("fm-output");
    if (!data.manuals || data.manuals.length === 0) {
      out.innerHTML = "<p>No matching field manuals.</p>";
      return;
    }
    out.innerHTML =
      `<div style="font-size:13px;font-weight:600;margin-bottom:8px">Showing ${data.matched_count} of ${data.total_compendium_manuals} Engineering Dossiers (click any manual to inspect specs &amp; verbatim primary textbooks):</div>` +
      `<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:8px">` +
      data.manuals
        .map(
          (m) =>
            `<button type="button" class="btn btn-secondary fm-open-btn" data-mid="${escHtml(m.manual_id)}" style="text-align:left;padding:10px">` +
            `<strong>[${escHtml(m.manual_id)}]</strong> (${escHtml(m.domain_id)} · ${escHtml(m.safety_class)})<br/>` +
            `<span>${escHtml(m.title_pt)}</span><br/>` +
            `<small style="opacity:0.8">${escHtml(m.title_en)}</small>` +
            `</button>`
        )
        .join("") +
      `</div>`;
    out.querySelectorAll(".fm-open-btn").forEach((btn) => {
      btn.addEventListener("click", () => openFieldManualDetail(btn.getAttribute("data-mid")));
    });
  }
  $("fm-search-btn").addEventListener("click", loadFieldManuals);
  $("fm-pillar-select").addEventListener("change", loadFieldManuals);

  async function loadClinicalConditions() {
    const resp = await fetch("/api/clinical/conditions");
    const data = await resp.json();
    $("clin-cond-select").innerHTML = data.conditions
      .map((c) => `<option value="${c.slug}">[${c.default_safety_class}] ${c.title_en} / ${c.title_pt}</option>`)
      .join("");
  }

  $("clin-cond-btn").addEventListener("click", async () => {
    const slug = $("clin-cond-select").value;
    if (!slug) return;
    const resp = await fetch(`/api/clinical/conditions/${encodeURIComponent(slug)}`);
    $("clin-output").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  $("clin-compare-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/clinical/drugs/compare", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ drug_ids: ["paracetamol", "ibuprofen", "acetylsalicylic_acid"] }),
    });
    $("clin-output").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  async function loadJournalNotes() {
    const resp = await fetch("/api/journal");
    const data = await resp.json();
    $("jrn-list").innerHTML = data.notes.length
      ? data.notes.map((n) => `<div class="node-step"><strong>${n.title}</strong> <small>(${n.tags.join(", ") || "no tags"})</small><p style="margin:6px 0 0">${n.body_markdown}</p></div>`).join("")
      : "<p>No offline field journal notes saved yet.</p>";
  }

  $("jrn-save-btn").addEventListener("click", async () => {
    const title = $("jrn-title").value.trim();
    if (!title) return;
    const tags = $("jrn-tags").value.split(",").map((t) => t.trim()).filter(Boolean);
    await fetch("/api/journal", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, body_markdown: $("jrn-body").value, tags, pinned: false }),
    });
    $("jrn-title").value = "";
    $("jrn-body").value = "";
    loadJournalNotes();
  });

  $("load-tracks-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/learning/tracks");
    $("tracks-kiwix-out").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  $("load-kiwix-cat-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/library/zim/catalog");
    $("tracks-kiwix-out").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  $("load-meshtastic-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/comms/meshtastic");
    $("tracks-kiwix-out").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  $("cyber-run-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/tools/cyber/transform", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ operation: $("cyber-op").value, text: $("cyber-input").value }),
    });
    $("cyber-out").textContent = JSON.stringify(await resp.json(), null, 2);
  });

  // Initial zero-LLM emergency dashboard load
  loadEmergencyDashboard();
})();
