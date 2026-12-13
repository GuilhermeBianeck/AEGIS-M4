/* AEGIS-M4 Offline UI Controller — Vanilla ES6, Zero External Dependencies, Zero CDN Calls */
(function () {
  "use strict";

  const state = {
    lang: "en",
    zoom: 1.0,
    pinoutVisible: true,
    activeSessionId: null,
    emergencyGuides: [],
    emergencyFilter: "all",
    calculatorsMeta: [],
    faultTreesMeta: [],
    fieldManualsCache: [],
    waypointsCache: [],
    activeRouteCoords: null,
  };

  function $(id) {
    return document.getElementById(id);
  }

  function escHtml(val) {
    return String(val == null ? "" : val)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtRichText(val) {
    return escHtml(val)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  }

  function humanizeKey(key) {
    return String(key || "")
      .replace(/(\d)_(\d)/g, "$1.$2")
      .replace(/_/g, " ")
      .replace(/\b([a-z])/g, (m) => m.toUpperCase());
  }

  const UI_I18N = {
    en: {
      grp_crisis: "Immediate Triage & AI",
      grp_eng: "Engineering & Reference",
      grp_ops: "Field Ops & Logistics",
      grp_manuals: "Manuals, Clinical & System",
      nav_1: "1. Emergency",
      nav_2: "2. Ask AEGIS",
      nav_3: "3. Diagnostics",
      nav_4: "4. Technical Library",
      nav_5: "5. Calculators (31)",
      nav_6: "6. Offline Maps",
      nav_7: "7. Survival Inventory",
      nav_8: "8. Part Substitution",
      nav_9: "9. Radio & Community",
      nav_10: "10. System Health",
      nav_11: "11. Field Manuals & Clinical",
      h_emergency: "Emergency Dashboard (Zero-LLM Fallback Ready)",
      sub_emergency: "Instant deterministic life-safety protocols — operates with zero AI models, zero internet, and minimal battery.",
      h_ask: "Ask AEGIS — Evidence-Grounded Decision Support",
    },
    pt: {
      grp_crisis: "Triagem Imediata & IA",
      grp_eng: "Engenharia & Biblioteca",
      grp_ops: "Operações & Logística",
      grp_manuals: "Manuais, Clínica & Sistema",
      nav_1: "1. Emergência",
      nav_2: "2. Perguntar ao AEGIS",
      nav_3: "3. Diagnóstico",
      nav_4: "4. Biblioteca Técnica",
      nav_5: "5. Calculadoras (31)",
      nav_6: "6. Mapas Offline",
      nav_7: "7. Inventário",
      nav_8: "8. Substituição Peças",
      nav_9: "9. Rádio & Comunidade",
      nav_10: "10. Saúde do Sistema",
      nav_11: "11. Manuais & Clínica",
      h_emergency: "Painel de Emergência (Pronto Sem IA / Zero-LLM)",
      sub_emergency: "Protocolos determinísticos imediatos de preservação da vida — funciona sem LLM, sem internet e com bateria mínima.",
      h_ask: "Perguntar ao AEGIS — Apoio à Decisão Baseado em Evidência",
    },
  };

  function applyLanguageChrome() {
    const isPt = state.lang.toLowerCase().startsWith("pt");
    const dict = isPt ? UI_I18N.pt : UI_I18N.en;
    document.documentElement.lang = isPt ? "pt" : "en";
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      if (dict[k]) el.textContent = dict[k];
    });
    const printLink = $("printable-sheet-link");
    if (printLink) {
      printLink.setAttribute("href", `/api/plans/printable?lang=${encodeURIComponent(isPt ? "pt" : "en")}`);
    }
  }

  // =========================================================================
  // Navigation & Section Switching
  // =========================================================================
  function showSection(name) {
    document.querySelectorAll(".section").forEach((el) => el.classList.remove("active"));
    document.querySelectorAll(".nav-btn").forEach((el) => el.classList.remove("active"));
    const sec = $("sec-" + name);
    const btn = $("nav-" + name);
    if (sec) sec.classList.add("active");
    if (btn) btn.classList.add("active");
    window.scrollTo(0, 0);

    if (name === "ask") loadHouseholdMemory();
    if (name === "diagnostics") loadFaultTrees();
    if (name === "library") runLibrarySearch();
    if (name === "calculators") loadAllCalculators();
    if (name === "maps") loadOfflineMap();
    if (name === "inventory") loadInventory();
    if (name === "plans") {
      loadPMR446();
      loadCommunity();
    }
    if (name === "health") loadHealth();
    if (name === "workbench") {
      loadFieldManuals();
      loadClinicalConditions();
      loadJournalNotes();
    }
  }

  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => showSection(btn.dataset.section));
  });

  $("emerg-jump-ask-btn").addEventListener("click", () => {
    showSection("ask");
    $("ask-query").focus();
  });
  $("emerg-jump-manuals-btn").addEventListener("click", () => {
    showSection("workbench");
    activateWorkbenchPanel("wb-manuals");
  });
  $("lib-open-manuals-btn").addEventListener("click", () => {
    showSection("workbench");
    activateWorkbenchPanel("wb-manuals");
  });

  // Keyboard shortcuts: Alt+1..9 for sections, '/' for Global Quick Jump, Escape to close dropdowns
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "/" && !ev.altKey && !ev.ctrlKey && !ev.metaKey) {
      const tag = (document.activeElement && document.activeElement.tagName) || "";
      if (tag !== "INPUT" && tag !== "TEXTAREA" && tag !== "SELECT") {
        ev.preventDefault();
        $("global-quick-search").focus();
        return;
      }
    }
    if (ev.key === "Escape") {
      $("omnibar-results").style.display = "none";
      return;
    }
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

  // Theme & Accessibility Controls
  $("toggle-dark-btn").addEventListener("click", (ev) => {
    const on = document.body.classList.toggle("dark-mode");
    ev.currentTarget.setAttribute("aria-pressed", String(on));
  });
  $("toggle-text-btn").addEventListener("click", (ev) => {
    const on = document.body.classList.toggle("large-text");
    ev.currentTarget.setAttribute("aria-pressed", String(on));
  });
  $("toggle-contrast-btn").addEventListener("click", (ev) => {
    const on = document.body.classList.toggle("high-contrast");
    ev.currentTarget.setAttribute("aria-pressed", String(on));
  });
  $("lang-select").addEventListener("change", (ev) => {
    state.lang = ev.target.value;
    applyLanguageChrome();
    loadEmergencyDashboard();
  });

  // =========================================================================
  // Global Quick-Jump Omnibar (Searches Manuals, Calculators, Fault Trees & Guides)
  // =========================================================================
  let omnibarPromise = null;
  function ensureOmnibarCatalog() {
    if (!omnibarPromise) {
      omnibarPromise = (async () => {
        try {
          const [cResp, ftResp, fmResp] = await Promise.all([
            fetch("/api/calculators"),
            fetch("/api/diagnostics/trees"),
            fetch("/api/manuals"),
          ]);
          if (cResp.ok) state.calculatorsMeta = await cResp.json();
          if (ftResp.ok) state.faultTreesMeta = await ftResp.json();
          if (fmResp.ok) {
            const d = await fmResp.json();
            state.fieldManualsCache = d.manuals || [];
          }
        } catch (_e) {
          omnibarPromise = null;
        }
      })();
    }
    return omnibarPromise;
  }

  $("global-quick-search").addEventListener("focus", ensureOmnibarCatalog);
  $("global-quick-search").addEventListener("input", async (ev) => {
    await ensureOmnibarCatalog();
    const q = ev.target.value.trim().toLowerCase();
    const box = $("omnibar-results");
    if (!q) {
      box.style.display = "none";
      return;
    }

    const hits = [];
    (state.emergencyGuides || []).forEach((g) => {
      if ((g.title + " " + g.immediate_action.join(" ")).toLowerCase().includes(q)) {
        hits.push({
          badge: "EMERGENCY",
          badgeCls: "pill-RED",
          label: g.title,
          action: () => showSection("emergency"),
        });
      }
    });
    (state.fieldManualsCache || []).forEach((m) => {
      const hay = `${m.manual_id} ${m.title_en} ${m.title_pt} ${(m.keywords || []).join(" ")}`.toLowerCase();
      if (hay.includes(q)) {
        hits.push({
          badge: `MANUAL ${m.manual_id}`,
          badgeCls: "pill-AMBER",
          label: `${m.title_en} / ${m.title_pt}`,
          action: () => {
            showSection("workbench");
            activateWorkbenchPanel("wb-manuals");
            openFieldManualDetail(m.manual_id);
          },
        });
      }
    });
    (state.calculatorsMeta || []).forEach((c) => {
      if (`${c.tool_id} ${c.title} ${c.domain_id}`.toLowerCase().includes(q)) {
        hits.push({
          badge: `CALC ${c.domain_id}`,
          badgeCls: "pill-GREEN",
          label: c.title,
          action: async () => {
            showSection("calculators");
            await loadAllCalculators();
            const sel = $("calc-all-select");
            if (sel) {
              sel.value = c.tool_id;
              sel.dispatchEvent(new Event("change"));
              sel.scrollIntoView({ behavior: "smooth", block: "center" });
            }
          },
        });
      }
    });
    (state.faultTreesMeta || []).forEach((ft) => {
      if (`${ft.tree_id} ${ft.title}`.toLowerCase().includes(q)) {
        hits.push({
          badge: "FAULT TREE",
          badgeCls: "pill-muted",
          label: `${ft.tree_id} — ${ft.title}`,
          action: async () => {
            showSection("diagnostics");
            await loadFaultTrees();
            $("diag-tree-select").value = ft.tree_id;
          },
        });
      }
    });

    if (hits.length === 0) {
      hits.push({
        badge: "SEARCH CORPUS",
        badgeCls: "pill-muted",
        label: `Search 2,705 textbook records for "${ev.target.value.trim()}"`,
        action: () => {
          $("lib-search-input").value = ev.target.value.trim();
          showSection("library");
        },
      });
    }

    box.innerHTML = hits
      .slice(0, 10)
      .map(
        (h, i) =>
          `<button type="button" class="omnibar-item" data-idx="${i}">` +
          `<span>${escHtml(h.label)}</span>` +
          `<span class="pill ${h.badgeCls}">${escHtml(h.badge)}</span>` +
          `</button>`
      )
      .join("");
    box.style.display = "block";
    box.querySelectorAll(".omnibar-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        const item = hits[parseInt(btn.dataset.idx, 10)];
        box.style.display = "none";
        $("global-quick-search").value = "";
        if (item) item.action();
      });
    });
  });

  document.addEventListener("click", (ev) => {
    if (!ev.target.closest(".omnibar-wrap")) {
      $("omnibar-results").style.display = "none";
    }
  });

  // =========================================================================
  // 1. Emergency Dashboard (Zero-LLM)
  // =========================================================================
  function renderEmergencyGuides() {
    const f = state.emergencyFilter;
    const filtered = state.emergencyGuides.filter((g) => {
      if (f === "all") return true;
      const hay = `${g.guide_id || ""} ${g.title} ${g.immediate_action.join(" ")} ${g.stop_conditions.join(" ")}`.toLowerCase();
      if (f === "bleed") return hay.includes("bleed") || hay.includes("hemorragia") || hay.includes("tourniquet") || hay.includes("garrote");
      if (f === "fire") return hay.includes("smoke") || hay.includes("monoxide") || hay.includes("fumo") || hay.includes("incêndio") || hay.includes("fire");
      if (f === "flood") return hay.includes("flood") || hay.includes("inund") || hay.includes("electrical") || hay.includes("elétric");
      if (f === "water") return hay.includes("water") || hay.includes("água") || hay.includes("boil") || hay.includes("ferver") || hay.includes("bleach");
      if (f === "earthquake") return hay.includes("structural") || hay.includes("estrutur") || hay.includes("quake") || hay.includes("sismo");
      return true;
    });

    const list = filtered.length > 0 ? filtered : state.emergencyGuides;
    $("emergency-guides-grid").innerHTML = list
      .map(
        (g) => `
        <article class="card ${g.safety_class === "BLACK" ? "card-black" : "card-emergency"}">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px">
            <span class="pill pill-${escHtml(g.safety_class)}">[${escHtml(g.safety_class)} STOP/HAZARD]</span>
            <span class="pill pill-muted">⏱ ${escHtml(g.horizon)}</span>
          </div>
          <h2 style="margin-top:10px">${escHtml(g.title)}</h2>
          <div class="callout callout-action">
            <strong>IMMEDIATE ACTION</strong>
            <ul style="margin:6px 0 0 0; padding-left:18px">${g.immediate_action.map((s) => `<li>${escHtml(s)}</li>`).join("")}</ul>
          </div>
          <div class="callout callout-danger">
            <strong>DANGER / STOP CONDITIONS</strong>
            <ul style="margin:6px 0 0 0; padding-left:18px">${g.stop_conditions.map((s) => `<li>${escHtml(s)}</li>`).join("")}</ul>
          </div>
          <small style="color:var(--muted); font-weight:600">Verified Source: ${escHtml(g.source_citation)}</small>
        </article>
      `
      )
      .join("");
  }

  async function loadEmergencyDashboard() {
    const resp = await fetch(`/api/emergency/guides?lang=${encodeURIComponent(state.lang)}`);
    const data = await resp.json();
    state.emergencyGuides = data.guides || [];
    $("emergency-contacts").innerHTML = (data.contacts || [])
      .map(
        (c) =>
          `<div class="contact-chip"><strong style="color:var(--red-bg);font-size:1.05rem">${escHtml(c.number)}</strong> — ${escHtml(c.service)} <small style="color:var(--muted)">(${escHtml(c.scope)})</small></div>`
      )
      .join("");
    renderEmergencyGuides();
  }

  $("emergency-filter-bar").querySelectorAll(".chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      $("emergency-filter-bar").querySelectorAll(".chip-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.emergencyFilter = btn.dataset.efilter || "all";
      renderEmergencyGuides();
    });
  });

  // =========================================================================
  // 2. Ask AEGIS & 4-Tier Austere DIY Fallback Ladder
  // =========================================================================
  $("ask-quick-chips").querySelectorAll(".chip-btn").forEach((chip) => {
    chip.addEventListener("click", () => {
      $("ask-query").value = chip.dataset.prompt || "";
      $("ask-query").focus();
    });
  });

  function renderReasoningTrace(trace) {
    const steps = Array.isArray(trace) ? trace : [];
    $("ask-reasoning-trace").textContent = JSON.stringify(steps, null, 2);
    $("ask-reasoning-visual").innerHTML = steps.length
      ? steps
          .map(
            (st, idx) =>
              `<div class="node-step" style="padding:8px 12px; margin-bottom:6px">` +
              `<strong>Step ${idx + 1}:</strong> ${escHtml(typeof st === "string" ? st : st.step || st.stage || JSON.stringify(st))}` +
              `</div>`
          )
          .join("")
      : "<small>Deterministic direct triage path.</small>";
  }

  function bindCitationButtons(container, passages) {
    container.querySelectorAll(".citation-link").forEach((b) => {
      b.addEventListener("click", () => {
        if (passages && b.dataset.idx != null) {
          const p = passages[parseInt(b.dataset.idx, 10)];
          if (p) {
            $("passage-highlight-box").style.display = "block";
            $("passage-highlight-text").textContent = `[${p.doc_id} | ${p.section_or_page}] ${p.title}\n\n${p.full_text}`;
          }
        }
        inspectSource(b.dataset.doc);
      });
    });
  }

  if ($("ask-model")) {
    $("ask-model").addEventListener("change", () => {
      if ($("ask-model").value && $("ask-profile").value === "REFERENCE") {
        $("ask-profile").value = "FULL";
      }
    });
  }

  $("ask-submit-btn").addEventListener("click", async () => {
    const query = $("ask-query").value.trim();
    if (!query) return;
    $("ask-submit-btn").disabled = true;
    try {
      const selectedModel = $("ask-model") ? ($("ask-model").value || null) : null;
      const selectedProfile = selectedModel && $("ask-profile").value === "REFERENCE" ? "FULL" : $("ask-profile").value;
      const resp = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query,
          profile: selectedProfile,
          model_id: selectedModel,
          jurisdiction: $("ask-jurisdiction").value,
          user_role: $("ask-role").value,
          language: state.lang,
        }),
      });
      const data = await resp.json();
      $("ask-result-card").style.display = "block";
      $("ask-diy-structured").style.display = "none";
      $("ask-output").style.display = "block";
      const llmBadge = data.llm_used
        ? `LOCAL MLX: ${data.model_used || "active"}${data.tokens_per_sec ? ` (${data.tokens_per_sec} tok/s · TTFT ${Math.round(data.ttft_ms || 0)} ms)` : ""}`
        : "DETERMINISTIC NO-LLM";
      $("ask-badges").innerHTML = `
        <span class="pill pill-${escHtml(data.classification)}">[${escHtml(data.classification)}]</span>
        <span class="pill pill-muted">PROFILE: ${escHtml(data.profile_used)}</span>
        <span class="pill pill-muted">${escHtml(llmBadge)}</span>
      `;
      renderReasoningTrace(data.reasoning_trace);
      $("ask-output").textContent = data.answer_text;
      $("passage-highlight-box").style.display = "none";
      const passages = data.cited_passages || [];
      $("ask-citations").innerHTML = (data.citations || [])
        .map(
          (c, idx) =>
            `<button type="button" class="citation-link" data-doc="${escHtml(c.doc_id)}" data-idx="${idx}">📄 Inspect Source: ${escHtml(c.doc_id)} (${escHtml(c.section_or_page)})</button>`
        )
        .join("");
      bindCitationButtons($("ask-citations"), passages);
    } finally {
      $("ask-submit-btn").disabled = false;
    }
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
      <span class="pill pill-${escHtml(plan.safety_classification)}">[${escHtml(plan.safety_classification)}]</span>
      <span class="pill pill-muted">4-TIER AUSTERE DIY FALLBACK LADDER</span>
      <span class="pill pill-muted">${plan.corpus_gap_logged ? "GAP LOGGED FOR IMPORT" : "CORPUS GROUNDED"}</span>
    `;

    const t1 = Array.isArray(plan.tier1_verified_ideal_method) ? plan.tier1_verified_ideal_method : [plan.tier1_verified_ideal_method].filter(Boolean);
    const t2 = plan.tier2_low_resource_diy_alternatives || [];
    const t3 = plan.tier3_zero_supply_containment_workarounds || [];
    const t4 = plan.tier4_hard_safety_boundaries || [];
    const tools = plan.recommended_deterministic_tools || [];
    const fts = plan.recommended_fault_trees || [];

    const toolBtns = tools
      .map((tid) => `<button type="button" class="btn btn-secondary btn-sm diy-jump-calc" data-calc="${escHtml(tid)}">🧮 Open Calculator: ${escHtml(tid)}</button>`)
      .join(" ");
    const ftBtns = fts
      .map((fid) => `<button type="button" class="btn btn-secondary btn-sm diy-jump-ft" data-ft="${escHtml(fid)}">🔧 Open Fault Tree: ${escHtml(fid)}</button>`)
      .join(" ");

    const diyBox = $("ask-diy-structured");
    diyBox.style.display = "block";
    diyBox.innerHTML =
      `<div class="grid" style="margin-top:4px">` +
      `<div class="callout callout-action" style="margin:0"><strong>Tier 1 — Verified Ideal Standard Method</strong><ul style="margin:6px 0 0;padding-left:18px">${t1.map((x) => `<li>${fmtRichText(x)}</li>`).join("")}</ul></div>` +
      `<div class="callout callout-info" style="margin:0"><strong>Tier 2 — Low-Resource Workshop / Homestead DIY</strong><ul style="margin:6px 0 0;padding-left:18px">${t2.map((x) => `<li>${fmtRichText(x)}</li>`).join("")}</ul></div>` +
      `<div class="callout callout-warn" style="margin:0"><strong>Tier 3 — Zero-Supply Containment &amp; Damage Control</strong><ul style="margin:6px 0 0;padding-left:18px">${t3.map((x) => `<li>${fmtRichText(x)}</li>`).join("")}</ul></div>` +
      `<div class="callout callout-danger" style="margin:0"><strong>Tier 4 — Non-Bypassable Hard Safety Stops</strong><ul style="margin:6px 0 0;padding-left:18px">${t4.map((x) => `<li>${fmtRichText(x)}</li>`).join("")}</ul></div>` +
      `</div>` +
      ((toolBtns || ftBtns) ? `<div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">${toolBtns} ${ftBtns}</div>` : "");

    $("ask-output").style.display = "none";
    $("ask-output").textContent = [
      `[${plan.safety_classification}] ${plan.query}`,
      "TIER 1: " + t1.join(" | "),
      "TIER 2: " + t2.join(" | "),
      "TIER 3: " + t3.join(" | "),
      "HARD STOPS: " + t4.join(" | "),
    ].join("\n");

    diyBox.querySelectorAll(".diy-jump-calc").forEach((b) => {
      b.addEventListener("click", async () => {
        showSection("calculators");
        await loadAllCalculators();
        $("calc-all-select").value = b.dataset.calc;
        $("calc-all-select").dispatchEvent(new Event("change"));
      });
    });
    diyBox.querySelectorAll(".diy-jump-ft").forEach((b) => {
      b.addEventListener("click", async () => {
        showSection("diagnostics");
        await loadFaultTrees();
        $("diag-tree-select").value = b.dataset.ft;
      });
    });

    $("ask-citations").innerHTML = (plan.supporting_citations || [])
      .map((c) => `<button type="button" class="citation-link" data-doc="${escHtml(c.doc_id)}">📄 Inspect Source: ${escHtml(c.doc_id)} (${escHtml(c.section_or_page)})</button>`)
      .join("");
    bindCitationButtons($("ask-citations"), null);
  });

  // Encrypted Household Memory
  async function loadHouseholdMemory() {
    const resp = await fetch("/api/memory");
    const data = await resp.json();
    $("mem-list").innerHTML =
      (data.notes || [])
        .map(
          (n) => `
      <div class="contact-chip" style="margin-bottom:6px; display:flex; justify-content:space-between; align-items:center; gap:8px">
        <span><span class="pill pill-muted">${escHtml(n.category)}</span> ${escHtml(n.text)}</span>
        <button type="button" class="btn btn-secondary btn-sm mem-del-btn" data-id="${escHtml(n.note_id)}">Delete</button>
      </div>
    `
        )
        .join("") || "<small style='color:var(--muted)'>No encrypted household context notes stored yet.</small>";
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
  $("mem-text").addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") $("mem-add-btn").click();
  });
  $("mem-undo-btn").addEventListener("click", async () => {
    await fetch("/api/memory/undo", { method: "POST" });
    loadHouseholdMemory();
  });

  // =========================================================================
  // Source Provenance Certificate Inspector
  // =========================================================================
  async function inspectSource(docId) {
    const resp = await fetch(`/api/library/source/${encodeURIComponent(docId)}`);
    const data = await resp.json();
    showSection("library");
    const modal = $("source-modal");
    modal.style.display = "block";
    const doc = data.document || data;
    $("source-modal-visual").innerHTML =
      `<div class="grid-kpi" style="margin-top:4px">` +
      `<div class="kpi-tile"><div class="kpi-label">Document ID</div><div style="font-weight:700">${escHtml(doc.doc_id || docId)}</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Publisher</div><div style="font-weight:700">${escHtml(doc.publisher || "Verified Authority")}</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Edition / Date</div><div style="font-weight:700">${escHtml(doc.revision || "")} (${escHtml(doc.published_at || "N/A")})</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">License &amp; Jurisdiction</div><div style="font-weight:700">${escHtml(doc.license || "Public Domain")} · ${escHtml(doc.jurisdiction || "INTL")}</div></div>` +
      `</div>` +
      `<div style="margin-top:8px;font-size:0.86rem"><strong>Title:</strong> ${escHtml(doc.title || "")}<br/>` +
      `<strong>SHA-256 Integrity Digest:</strong> <code>${escHtml(doc.sha256 || "verified-seed-registry")}</code></div>`;
    $("source-modal-content").textContent = JSON.stringify(data, null, 2);
    modal.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  $("close-source-modal-btn").addEventListener("click", () => {
    $("source-modal").style.display = "none";
  });

  // =========================================================================
  // 3. Diagnostics Fault-Tree Stepper
  // =========================================================================
  async function loadFaultTrees() {
    const resp = await fetch("/api/diagnostics/trees");
    const trees = await resp.json();
    state.faultTreesMeta = trees;
    const sel = $("diag-tree-select");
    if (sel.options.length === 0) {
      sel.innerHTML = trees.map((t) => `<option value="${escHtml(t.tree_id)}">[${escHtml(t.domain_id)}] ${escHtml(t.tree_id)} — ${escHtml(t.title)}</option>`).join("");
    }
  }

  $("diag-tool-chips").querySelectorAll(".chip-btn").forEach((chip) => {
    chip.addEventListener("click", () => {
      chip.classList.toggle("active");
      const activeTools = Array.from($("diag-tool-chips").querySelectorAll(".chip-btn.active")).map((b) => b.dataset.tool);
      $("diag-tools-input").value = activeTools.join(", ");
    });
  });

  $("diag-start-btn").addEventListener("click", async () => {
    const treeId = $("diag-tree-select").value;
    const tools = $("diag-tools-input")
      .value.split(",")
      .map((s) => s.trim())
      .filter(Boolean);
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
    const totalNodes = tree.nodes.length;
    const completedNodes = tree.nodes.filter((n) => states[n.node_id] === "COMPLETED").length;
    const pct = totalNodes > 0 ? Math.round((completedNodes / totalNodes) * 100) : 0;

    container.innerHTML =
      `<div class="card">` +
      `<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">` +
      `<h2 style="margin:0">${escHtml(tree.title)}</h2>` +
      `<span class="pill pill-muted">Session ${escHtml(sessionId)} · ${completedNodes}/${totalNodes} Verified (${pct}%)</span>` +
      `</div>` +
      `<div class="progress-track" style="margin:10px 0 16px 0"><div class="progress-fill green" style="width:${pct}%"></div></div>` +
      tree.nodes
        .map((node, idx) => {
          const st = states[node.node_id] || "LOCKED";
          const stPill = st === "COMPLETED" ? "pill-GREEN" : st === "READY" ? "pill-AMBER" : st === "STOPPED_UNSAFE" ? "pill-RED" : "pill-muted";
          const prereqHint =
            st === "LOCKED" && node.prerequisites && node.prerequisites.length
              ? `<div style="font-size:0.82rem;color:var(--muted);margin-bottom:6px">🔒 Hardware-locked until prerequisite step(s) pass: <code>${escHtml(node.prerequisites.join(", "))}</code></div>`
              : "";
          const reqs = node.evidence_requirements
            .map((req, rIdx) => {
              const inputId = `meas-${node.node_id}-${rIdx}`;
              if (req.required_boolean !== null) {
                return `<label style="display:flex;align-items:center;gap:8px;cursor:pointer"><input type="checkbox" id="${escHtml(inputId)}" data-key="${escHtml(req.key)}" data-type="bool" style="width:auto" ${st === "COMPLETED" ? "checked" : ""} /> <span>${escHtml(req.description)}</span></label>`;
              }
              return `<label for="${escHtml(inputId)}">${escHtml(req.description)} (${escHtml(req.unit || "")})</label><input id="${escHtml(inputId)}" type="number" step="0.1" data-key="${escHtml(req.key)}" data-type="num" data-unit="${escHtml(req.unit || "")}" placeholder="Enter measured value in ${escHtml(req.unit || "units")}" />`;
            })
            .join("");
          return `
          <div class="node-step node-${escHtml(st)}" id="step-${escHtml(node.node_id)}">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px">
              <strong>Step ${idx + 1}: ${escHtml(node.title)}</strong>
              <span class="pill ${stPill}">[${escHtml(st)}]</span>
            </div>
            <p style="margin:8px 0">${escHtml(node.instruction)}</p>
            ${prereqHint}
            <div class="callout callout-danger" style="padding:7px 10px;font-size:0.84rem"><strong>Stop Condition:</strong> ${escHtml(node.stop_conditions.join("; "))}</div>
            <div>${reqs}</div>
            <button type="button" class="btn ${st === "READY" ? "" : "btn-secondary"} complete-node-btn" data-node="${escHtml(node.node_id)}" style="margin-top:10px">Verify &amp; Complete Step</button>
            <div id="msg-${escHtml(node.node_id)}" style="margin-top:6px;font-weight:600"></div>
          </div>
        `;
        })
        .join("") +
      `</div>`;

    container.querySelectorAll(".complete-node-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const nid = btn.dataset.node;
        const stepEl = $("step-" + nid);
        const measurements = [];
        stepEl.querySelectorAll("input[data-key]").forEach((inp) => {
          if (inp.dataset.type === "bool") {
            measurements.push({ key: inp.dataset.key, boolean_value: inp.checked, instrument_used: "operator-check" });
          } else if (inp.value !== "") {
            measurements.push({
              key: inp.dataset.key,
              numeric_value: parseFloat(inp.value),
              unit: inp.dataset.unit || null,
              instrument_used: "multimeter/gauge",
            });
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

  // =========================================================================
  // 4. Technical Library & Multimodal Schematic Viewer
  // =========================================================================
  async function runLibrarySearch() {
    const q = $("lib-search-input").value.trim();
    const resp = await fetch(`/api/library/search?q=${encodeURIComponent(q)}`);
    const data = await resp.json();
    const results = data.results || [];
    $("lib-results").innerHTML = results.length
      ? `<div style="font-size:0.84rem;color:var(--muted);margin-bottom:8px;font-weight:600">Found ${results.length} verified primary-literature &amp; engineering matches:</div>` +
        results
          .map((item, idx) => {
            const fullText = item.record.body_text || "";
            const isLong = fullText.length > 360;
            const preview = isLong ? fullText.slice(0, 360) + "..." : fullText;
            return `
          <div class="node-step">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;flex-wrap:wrap">
              <strong>${escHtml(item.record.title)}</strong>
              <div>
                <span class="pill pill-muted">${escHtml(item.record.domain_id)}</span>
                <span class="pill pill-offline">${escHtml(item.citation.section_or_page)}</span>
              </div>
            </div>
            <pre class="output" id="lib-body-${idx}" style="margin-top:8px;background:var(--surface)">${escHtml(preview)}</pre>
            <div style="margin-top:8px;display:flex;gap:8px;flex-wrap:wrap">
              ${isLong ? `<button type="button" class="btn btn-secondary btn-sm lib-expand-btn" data-idx="${idx}">📖 Read Full Page / Table (${fullText.length} chars)</button>` : ""}
              <button type="button" class="citation-link" style="margin:0" data-doc="${escHtml(item.citation.doc_id)}">🛡️ Inspect Provenance: ${escHtml(item.citation.doc_id)}</button>
            </div>
          </div>
        `;
          })
          .join("")
      : "<p style='color:var(--muted)'>No verified local records matched that query.</p>";

    $("lib-results").querySelectorAll(".lib-expand-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const i = parseInt(btn.dataset.idx, 10);
        const bodyEl = $("lib-body-" + i);
        if (bodyEl && results[i]) {
          bodyEl.textContent = results[i].record.body_text;
          btn.style.display = "none";
        }
      });
    });
    $("lib-results").querySelectorAll(".citation-link").forEach((b) => {
      b.addEventListener("click", () => inspectSource(b.dataset.doc));
    });
  }

  $("lib-search-btn").addEventListener("click", runLibrarySearch);
  $("lib-search-input").addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") runLibrarySearch();
  });
  $("lib-topic-chips").querySelectorAll(".chip-btn").forEach((chip) => {
    chip.addEventListener("click", () => {
      $("lib-topic-chips").querySelectorAll(".chip-btn").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      $("lib-search-input").value = chip.dataset.libq || "";
      runLibrarySearch();
    });
  });

  $("zoom-in-btn").addEventListener("click", () => {
    state.zoom = Math.min(2.2, state.zoom + 0.2);
    $("schematic-group").setAttribute("transform", `scale(${state.zoom.toFixed(2)})`);
  });
  $("zoom-out-btn").addEventListener("click", () => {
    state.zoom = Math.max(0.6, state.zoom - 0.2);
    $("schematic-group").setAttribute("transform", `scale(${state.zoom.toFixed(2)})`);
  });
  $("zoom-reset-btn").addEventListener("click", () => {
    state.zoom = 1.0;
    $("schematic-group").setAttribute("transform", "scale(1)");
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
    const out = $("photo-inspect-out");
    out.style.display = "block";
    out.innerHTML =
      `<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px">` +
      `<strong>Photo Inspection: ${escHtml(data.filename || f.name)}</strong>` +
      `<span class="pill pill-AMBER">${escHtml(data.status)}</span>` +
      `</div>` +
      `<p style="margin:6px 0"><strong>Safety Notice (Law 10):</strong> ${escHtml(data.safety_notice)}</p>` +
      `<small>Size: ${escHtml(data.size_bytes)} bytes · SHA-256: <code>${escHtml((data.sha256 || "").slice(0, 20))}...</code></small>`;
  });

  function renderImportSummary(data) {
    const out = $("oem-import-out");
    out.style.display = "block";
    if (data.detail) {
      out.innerHTML = `<strong style="color:var(--red-bg)">Import Error:</strong> ${escHtml(data.detail)}`;
      return;
    }
    if (data.synced_files != null) {
      out.innerHTML = `<strong>Watch-Folder Sync Complete:</strong> Indexed ${escHtml(data.synced_files)} new/updated file(s) from <code>${escHtml(data.watch_dir || "~/AEGIS-M4-Files")}</code>.`;
      return;
    }
    out.innerHTML =
      `<strong>✓ Indexed Offline Document:</strong> ${escHtml(data.title || data.doc_id)} ` +
      `(<span class="pill pill-offline">${escHtml(data.accepted_records || data.chunks_indexed || 1)} chunks</span> · Domain ${escHtml(data.domain_id || "")})`;
  }

  $("oem-import-btn").addEventListener("click", async () => {
    const f = $("oem-pdf-input").files[0];
    if (!f) return;
    const fd = new FormData();
    fd.append("file", f);
    fd.append("title", $("oem-title").value.trim() || f.name);
    fd.append("domain_id", $("oem-domain").value);
    fd.append("equipment_tag", $("oem-tag").value.trim());
    const resp = await fetch("/api/library/import-manual", { method: "POST", body: fd });
    renderImportSummary(await resp.json());
  });

  $("sync-folder-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/library/sync-folder", { method: "POST" });
    renderImportSummary(await resp.json());
  });

  // =========================================================================
  // 5. All 31 Deterministic Calculators & Reference Databases
  // =========================================================================
  const CALC_TEMPLATES = {
    pv_cold_voc_calculator: { modules_in_series: 10, voc_stc: { value: 49.5, unit: "V" }, beta_voc_pct_per_c: { value: -0.30, unit: "%/degC" }, t_min: { value: -10, unit: "degC" }, inverter_vmax_dc: { value: 500, unit: "V" } },
    cable_voltage_drop_calculator: { current: { value: 30, unit: "A" }, one_way_length: { value: 10, unit: "m" }, cross_section: { value: 10, unit: "mm**2" }, system_voltage: { value: 48, unit: "V" }, material: "copper" },
    battery_runtime_calculator: { nominal_voltage: { value: 48, unit: "V" }, capacity: { value: 100, unit: "A * hour" }, chemistry: "lifepo4", current_soc_pct: 80, load_power: { value: 400, unit: "W" }, inverter_idle_power: { value: 25, unit: "W" }, inverter_efficiency: 0.90 },
    solar_production_estimator: { array_power: { value: 3.0, unit: "kW" }, region: "portugal_central", season: "winter", system_derate: 0.72 },
    water_supply_planner: { num_people: 3, stored_potable_water: { value: 90, unit: "liter" }, climate: "temperate", vulnerable_occupants: 1 },
    water_treatment_safety_check: { water_volume: { value: 20, unit: "liter" }, bleach_concentration_pct: 5.0, water_clarity: "clear", chemical_or_fuel_suspected: false, has_dpd_test_kit: false },
    thermal_heat_loss_calculator: { room_floor_area: { value: 20, unit: "m**2" }, ceiling_height: { value: 2.5, unit: "m" }, indoor_target_temp: { value: 18, unit: "degC" }, outdoor_temp: { value: 2, unit: "degC" }, insulation_grade: "standard_eu_home", occupants: 2, proposed_heat_source: "electric_or_passive" },
    food_ration_nutrition_planner: { adults: 2, children: 1, stored_calories: { value: 45000, unit: "kcal" }, activity_or_climate: "normal", fridge_temp: { value: 3.5, unit: "degC" }, hours_above_4c: 0 },
    food_preservation_validator: { recipe_key: "green_beans", canner_type: "pressure_canner", gauge_type: "dial", jar_size: "pint", altitude: { value: 300, unit: "m" } },
    agriculture_soil_crop_planner: { crop_key: "potato", plot_area: { value: 50, unit: "m**2" }, portugal_zone: "csa_south", measured_soil_ph: 5.5, soil_texture: "loam" },
    agronomy_crop_disease_and_ipm: { mode: "disease_pest_triage", crop_key: "potato", observed_symptoms: "dark brown water-soaked blotches white fuzz underside", spray_volume: { value: 10, unit: "liter" }, ambient_temp: { value: 20, unit: "degC" }, available_supplies: ["baking soda", "olive soap"] },
    fermentation_brine_and_saline_calculator: { mode: "who_homemade_ors", water_volume: { value: 1.0, unit: "liter" } },
    sodis_and_rainwater_calculator: { mode: "sodis", bottle_material: "clear_pet", bottle_volume: { value: 1.5, unit: "liter" }, turbidity_ntu: 5, sky_condition: "clear_or_partly_cloudy" },
    diy_soap_saponification_calculator: { oil_type: "olive_oil", oil_mass: { value: 1000, unit: "g" }, alkali_type: "naoh_bar_soap", superfat_pct: 5.0 },
    ev_bms_soh_diagnostic_evaluator: { vehicle_model: "renault_zoe", pack_voltage: { value: 390, unit: "V" }, aux_12v_voltage: { value: 12.6, unit: "V" }, cell_min_mv: 3710, cell_max_mv: 3732, reported_soh_pct: 72.0, isolation_resistance_kohm: 4500, pe_earth_resistance_ohm: 65 },
    welding_parameter_lookup: { consumable_sku: "LINCOLN-NR211-MP-0.9MM", structural_load_bearing: false, base_thickness_mm: 4.0 },
    fastener_torque_lookup: { metric_size: "M10", property_class: "8.8", threads_lubricated: false },
    fuel_consumption_planner: { fuel_type: "diesel", rated_power: { value: 5.0, unit: "kW" }, load_fraction: 0.5, fuel_reserve: { value: 40, unit: "liter" }, indoor_or_garage_operation: false, backfeed_wall_outlet: false },
    pump_head_power_calculator: { flow_rate: { value: 40, unit: "liter / minute" }, static_head: { value: 25, unit: "m" }, suction_lift_m: 4.0, pipe_length: { value: 50, unit: "m" }, pipe_inner_diameter: { value: 32, unit: "mm" }, pipe_material: "hdpe_pvc" },
    refrigerant_pt_reference: { refrigerant: "R600A", temperature: { value: 25, unit: "degC" } },
    navigation_geodesy_calculator: { lat1: 38.7223, lon1: -9.1393, lat2: 38.7950, lon2: -9.3906, datum_origin: "WGS84", datum_destination: "WGS84", elevation_gain_m: 320, terrain_walking_speed_kmh: 3.5 },
    antenna_dimension_calculator: { frequency: { value: 446.00625, unit: "MHz" }, has_amateur_license: false },
    lora_mesh_link_calculator: { region: "EU_868", modem_preset: "LONG_FAST", terrain: "light_rural_trees", distance: { value: 8.5, unit: "km" }, tx_height: { value: 12.0, unit: "m" }, rx_height: { value: 4.0, unit: "m" }, tx_power_dbm: 27.0 },
    environmental_exposure_calculator: { air_temp: { value: 36, unit: "degC" }, relative_humidity_pct: 60, wind_speed: { value: 15, unit: "km / hour" } },
    material_mix_and_compatibility_checker: { mode: "masonry_mix", mix_type: "lime_mortar_nhl35_1_3", wet_volume: { value: 0.25, unit: "m**3" }, is_load_bearing_structural: false },
    rigging_load_calculator: { load_mass: { value: 200, unit: "kg" }, num_sling_legs: 2, sling_angle_deg: 60, hardware_wll: { value: 1000, unit: "kg" }, anchor_wll: { value: 1500, unit: "kg" }, theoretical_pulley_ma: 2, dynamic_factor: 1.25 },
    work_rest_fatigue_planner: { hours_awake: 19, sleep_last_24h_hours: 4, ambient_temp_c: 30, planned_task_risk: "RED" },
    construction_mortar_concrete_calculator: { mix_type: "historic_stone_lime_nhl35", wet_volume: { value: 0.30, unit: "m**3" }, is_suspended_overhead_structural_slab: false },
    house_protection_hardening_planner: { mode: "flood_sandbag_dike", barrier_length: { value: 4.0, unit: "m" }, water_height: { value: 0.50, unit: "m" }, booby_trap_or_electrified_hazard: false },
    machining_tap_drill_and_speed_calculator: { material: "stainless_304_316", diameter: { value: 10.0, unit: "mm" }, thread_pitch_mm: 1.5 },
    two_stroke_fuel_and_engine_diag_calculator: { fuel_volume: { value: 5.0, unit: "L" }, fuel_to_oil_ratio: 50, fuel_age_days: 10, dry_compression_psi: 115 },
  };

  function buildDynamicCalcForm(tpl) {
    const form = $("calc-dynamic-form");
    const current = JSON.parse(JSON.stringify(tpl || {}));
    const keys = Object.keys(current);
    if (!keys.length) {
      form.innerHTML = "";
      return;
    }

    form.innerHTML = keys
      .map((k) => {
        const v = current[k];
        const fid = "dyn-calc-" + k;
        if (v && typeof v === "object" && !Array.isArray(v) && "value" in v && "unit" in v) {
          return `<div><label for="${escHtml(fid)}">${escHtml(humanizeKey(k))} <span class="pill pill-muted">${escHtml(v.unit)}</span></label><input id="${escHtml(fid)}" type="number" step="any" data-k="${escHtml(k)}" data-kind="qty" data-unit="${escHtml(v.unit)}" value="${escHtml(v.value)}" /></div>`;
        }
        if (typeof v === "boolean") {
          return `<div style="display:flex;align-items:center;padding-top:22px"><label style="margin:0;display:flex;align-items:center;gap:8px;cursor:pointer"><input id="${escHtml(fid)}" type="checkbox" data-k="${escHtml(k)}" data-kind="bool" style="width:auto" ${v ? "checked" : ""} /> <span>${escHtml(humanizeKey(k))}</span></label></div>`;
        }
        if (typeof v === "number") {
          return `<div><label for="${escHtml(fid)}">${escHtml(humanizeKey(k))}</label><input id="${escHtml(fid)}" type="number" step="any" data-k="${escHtml(k)}" data-kind="num" value="${escHtml(v)}" /></div>`;
        }
        if (Array.isArray(v)) {
          return `<div><label for="${escHtml(fid)}">${escHtml(humanizeKey(k))} (comma-separated)</label><input id="${escHtml(fid)}" type="text" data-k="${escHtml(k)}" data-kind="arr" value="${escHtml(v.join(", "))}" /></div>`;
        }
        return `<div><label for="${escHtml(fid)}">${escHtml(humanizeKey(k))}</label><input id="${escHtml(fid)}" type="text" data-k="${escHtml(k)}" data-kind="str" value="${escHtml(v)}" /></div>`;
      })
      .join("");

    function syncFormToJson() {
      const nextObj = {};
      form.querySelectorAll("[data-k]").forEach((inp) => {
        const k = inp.dataset.k;
        const kind = inp.dataset.kind;
        if (kind === "qty") {
          nextObj[k] = { value: parseFloat(inp.value || "0"), unit: inp.dataset.unit };
        } else if (kind === "bool") {
          nextObj[k] = inp.checked;
        } else if (kind === "num") {
          nextObj[k] = parseFloat(inp.value || "0");
        } else if (kind === "arr") {
          nextObj[k] = inp.value
            .split(",")
            .map((s) => s.trim())
            .filter(Boolean);
        } else {
          nextObj[k] = inp.value;
        }
      });
      $("calc-json-input").value = JSON.stringify(nextObj, null, 2);
    }

    form.querySelectorAll("[data-k]").forEach((inp) => {
      inp.addEventListener("input", syncFormToJson);
      inp.addEventListener("change", syncFormToJson);
    });
  }

  function renderCalculationResult(res) {
    const out = $("calc-output");
    if (res.detail) {
      out.innerHTML = `<div class="callout callout-danger"><strong>Validation Rejected:</strong> ${escHtml(JSON.stringify(res.detail))}</div>`;
      return;
    }
    const cls = res.safety_classification || "AMBER";
    const outputs = res.outputs || {};
    const kpis = Object.keys(outputs)
      .map((k) => {
        const raw = outputs[k];
        const disp = Array.isArray(raw) ? raw.join("; ") : typeof raw === "object" && raw !== null ? JSON.stringify(raw) : String(raw);
        return `<div class="kpi-tile"><div class="kpi-label">${escHtml(humanizeKey(k))}</div><div class="kpi-value" style="font-size:1.08rem">${escHtml(disp)}</div></div>`;
      })
      .join("");

    const warnings = (res.warnings || []).map((w) => `<li>${escHtml(w)}</li>`).join("");
    const eqs = (res.source_equations || []).map((e) => `<li><code>${escHtml(e)}</code></li>`).join("");
    const meas = (res.required_verification_measurements || []).map((m) => `<li>${escHtml(m)}</li>`).join("");
    const cits = (res.citations || [])
      .map((c) => `<span class="pill pill-muted">${escHtml(c.doc_id)} (${escHtml(c.section_or_page)})</span>`)
      .join(" ");

    const warnCls = cls === "BLACK" || cls === "RED" ? "callout-danger" : cls === "AMBER" ? "callout-warn" : "callout-action";

    out.innerHTML =
      `<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">` +
      `<div><span class="pill pill-${escHtml(cls)}">[${escHtml(cls)}]</span> <strong style="margin-left:6px">${escHtml(res.tool_id)}</strong></div>` +
      `<span class="pill pill-muted">STATUS: ${escHtml(res.status)}</span>` +
      `</div>` +
      (res.rejection_reason ? `<div class="callout callout-danger"><strong>HARD REJECTION:</strong> ${escHtml(res.rejection_reason)}</div>` : "") +
      (kpis ? `<div class="grid-kpi">${kpis}</div>` : "") +
      (warnings ? `<div class="callout ${warnCls}"><strong>Safety Advisories &amp; Constraints</strong><ul style="margin:6px 0 0;padding-left:18px">${warnings}</ul></div>` : "") +
      (meas ? `<h4>Required Physical Verification Measurements</h4><ul style="margin:4px 0;padding-left:18px">${meas}</ul>` : "") +
      (eqs ? `<h4>Deterministic Source Equations</h4><ul style="margin:4px 0;padding-left:18px">${eqs}</ul>` : "") +
      `<div style="margin-top:10px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">` +
      `<div>${cits}</div>` +
      `<small style="color:var(--muted)">${escHtml(res.operational_approval_disclaimer || "")}</small>` +
      `</div>`;
  }

  async function loadAllCalculators() {
    const sel = $("calc-all-select");
    if (!sel || sel.options.length > 0) return;
    const resp = await fetch("/api/calculators");
    const tools = await resp.json();
    state.calculatorsMeta = tools;
    sel.innerHTML = tools
      .map((t) => `<option value="${escHtml(t.tool_id)}">[${escHtml(t.domain_id)}] ${escHtml(t.title)} (${escHtml(t.tool_id)})</option>`)
      .join("");
    const updateTemplate = () => {
      const tpl = CALC_TEMPLATES[sel.value] || {};
      $("calc-json-input").value = JSON.stringify(tpl, null, 2);
      buildDynamicCalcForm(tpl);
    };
    sel.addEventListener("change", updateTemplate);
    updateTemplate();
  }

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
    renderCalculationResult(await resp.json());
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
    renderCalculationResult(await resp.json());
  });

  $("run-generic-calc-btn").addEventListener("click", async () => {
    const toolId = $("calc-all-select").value;
    let payload;
    try {
      payload = JSON.parse($("calc-json-input").value);
    } catch (err) {
      $("calc-output").innerHTML = `<div class="callout callout-danger"><strong>Invalid JSON payload:</strong> ${escHtml(err.message)}</div>`;
      return;
    }
    const resp = await fetch(`/api/calculators/${encodeURIComponent(toolId)}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    renderCalculationResult(await resp.json());
  });

  function renderDictTable(title, source, recordsObj) {
    const entries = Object.entries(recordsObj || {});
    if (!entries.length) return;
    const sampleCols = Object.keys(entries[0][1] || {}).slice(0, 6);
    const ths = `<th>ID / KEY</th>` + sampleCols.map((c) => `<th>${escHtml(humanizeKey(c))}</th>`).join("");
    const trs = entries
      .map(([k, row]) => {
        const tds = sampleCols
          .map((c) => {
            const v = row[c];
            const disp = Array.isArray(v) ? v.join(", ") : typeof v === "object" && v !== null ? JSON.stringify(v) : String(v == null ? "" : v);
            return `<td>${escHtml(disp)}</td>`;
          })
          .join("");
        return `<tr><td><strong>${escHtml(k)}</strong></td>${tds}</tr>`;
      })
      .join("");
    $("calc-output").innerHTML =
      `<h3>${escHtml(title)}</h3><small style="color:var(--muted)">Source: ${escHtml(source || "Verified Offline Database")}</small>` +
      `<div class="table-wrap"><table class="data-table"><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table></div>`;
  }

  $("load-crops-ref-btn").addEventListener("click", async () => {
    const d = await (await fetch("/api/reference/crops")).json();
    renderDictTable("Portugal & Iberian Crop Calendar Reference", d.source, d.crops);
  });
  $("load-ipm-ref-btn").addEventListener("click", async () => {
    const d = await (await fetch("/api/reference/crop-diseases")).json();
    renderDictTable("Crop Diseases & 3-Tier Austere DIY IPM Reference", d.source, d.diseases_and_pests || d.crop_lifecycles);
  });
  $("load-refrig-ref-btn").addEventListener("click", async () => {
    const d = await (await fetch("/api/reference/refrigerants")).json();
    renderDictTable("ASHRAE 34 / NIST Refrigerant Safety & Lubricant Table", d.source, d.refrigerants);
  });
  $("load-fasteners-ref-btn").addEventListener("click", async () => {
    const d = await (await fetch("/api/reference/fasteners")).json();
    renderDictTable("ISO 898-1 Metric Coarse Thread Torque & Tap-Drill Table", d.source, d.fasteners);
  });

  // =========================================================================
  // 6. Offline Maps, Portugal Vector Coastline, GPX Import & Route Estimator
  // =========================================================================
  function projectPt(lat, lon) {
    const x = Math.max(24, Math.min(376, ((lon - -9.8) / 3.8) * 340 + 30));
    const y = Math.max(20, Math.min(440, ((42.3 - lat) / 5.5) * 410 + 22));
    return [x, y];
  }

  // Approximate Continental Portugal WGS84 perimeter (Minho -> Trás-os-Montes -> Guadiana -> Algarve -> Cabo da Roca -> Porto)
  const PT_OUTLINE_WGS84 = [
    [41.88, -8.87], [42.15, -8.20], [41.85, -7.45], [41.95, -6.55], [41.55, -6.22],
    [41.05, -6.82], [40.30, -6.86], [39.65, -7.02], [39.02, -6.98], [38.20, -7.05],
    [37.20, -7.41], [37.15, -7.95], [37.00, -8.65], [37.03, -8.99], [37.95, -8.87],
    [38.42, -9.22], [38.69, -9.43], [38.78, -9.50], [39.36, -9.38], [40.15, -8.87],
    [41.15, -8.67], [41.70, -8.83],
  ];

  const CAT_COLORS = {
    water: "#0071e3",
    shelter: "#1b6e35",
    medical: "#c62828",
    rally_point: "#b26a00",
    hazard: "#111111",
  };

  async function loadOfflineMap() {
    const resp = await fetch("/api/maps/geojson");
    const geo = await resp.json();
    state.waypointsCache = geo.features || [];
    $("map-vintage-banner").innerHTML =
      `<strong>Map Vintage: ${escHtml(geo.metadata.map_vintage_date)} (${escHtml(geo.metadata.datum)})</strong> — ${escHtml(geo.metadata.currency_warning)}`;

    const svg = $("offline-map-svg");
    const polyPts = PT_OUTLINE_WGS84.map(([la, lo]) => projectPt(la, lo).map((v) => v.toFixed(1)).join(",")).join(" ");

    let gridLines = "";
    for (let la = 37; la <= 42; la++) {
      const [, y] = projectPt(la, -8.0);
      gridLines += `<line x1="20" y1="${y.toFixed(1)}" x2="380" y2="${y.toFixed(1)}" stroke="#8aa4bc" stroke-opacity="0.3" stroke-dasharray="3 3" />` +
        `<text x="24" y="${(y - 3).toFixed(1)}" font-size="9" fill="#5b7c99">${la}°N</text>`;
    }
    for (let lo = -9; lo <= -7; lo++) {
      const [x] = projectPt(39.5, lo);
      gridLines += `<line x1="${x.toFixed(1)}" y1="15" x2="${x.toFixed(1)}" y2="445" stroke="#8aa4bc" stroke-opacity="0.3" stroke-dasharray="3 3" />` +
        `<text x="${(x + 3).toFixed(1)}" y="442" font-size="9" fill="#5b7c99">${Math.abs(lo)}°W</text>`;
    }

    let routeSvg = "";
    if (state.activeRouteCoords) {
      const [p1, p2] = state.activeRouteCoords;
      routeSvg = `<line x1="${p1[0].toFixed(1)}" y1="${p1[1].toFixed(1)}" x2="${p2[0].toFixed(1)}" y2="${p2[1].toFixed(1)}" stroke="#0071e3" stroke-width="2.5" stroke-dasharray="6 4" />`;
    }

    const placedLabels = [];
    const pts = state.waypointsCache
      .map((f) => {
        const [lon, lat] = f.geometry.coordinates;
        const [x, y] = projectPt(lat, lon);
        const col = CAT_COLORS[f.properties.category] || "#c62828";
        let ly = y + 4;
        for (let k = 0; k < placedLabels.length; k++) {
          if (Math.abs(placedLabels[k][0] - x) < 110 && Math.abs(placedLabels[k][1] - ly) < 13) {
            ly = placedLabels[k][1] + 14;
          }
        }
        placedLabels.push([x, ly]);
        const shortName = f.properties.name.split("—")[0].trim().slice(0, 28);
        const leader = Math.abs(ly - (y + 4)) > 4 ? `<line x1="${x.toFixed(1)}" y1="${y.toFixed(1)}" x2="${(x + 8).toFixed(1)}" y2="${(ly - 3).toFixed(1)}" stroke="${col}" stroke-width="1" stroke-opacity="0.6" />` : "";
        return (
          `<g>` +
          leader +
          `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="6" fill="${col}" stroke="#ffffff" stroke-width="1.8" />` +
          `<text x="${(x + 10).toFixed(1)}" y="${ly.toFixed(1)}" font-size="10.5" font-weight="600" fill="currentColor">${escHtml(shortName)}</text>` +
          `</g>`
        );
      })
      .join("");

    const compass =
      `<g transform="translate(352, 42)">` +
      `<circle cx="0" cy="0" r="16" fill="var(--surface)" stroke="var(--border)" />` +
      `<polygon points="0,-12 4,4 0,1 -4,4" fill="#c62828" />` +
      `<text x="0" y="-18" text-anchor="middle" font-size="9" font-weight="bold" fill="currentColor">N</text>` +
      `</g>`;

    svg.innerHTML =
      `<rect x="0" y="0" width="400" height="460" fill="var(--map-water)" />` +
      gridLines +
      `<polygon points="${polyPts}" fill="var(--map-land)" stroke="var(--map-stroke)" stroke-width="1.8" />` +
      routeSvg +
      pts +
      compass;

    $("wp-list").innerHTML = state.waypointsCache
      .map(
        (f) =>
          `<div class="node-step" style="padding:8px 11px;margin-bottom:6px;display:flex;justify-content:space-between;align-items:center;gap:6px">` +
          `<div><strong>${escHtml(f.properties.name)}</strong> <span class="pill pill-muted">${escHtml(f.properties.category)}</span><br/>` +
          `<small style="color:var(--muted)">${f.geometry.coordinates[1].toFixed(4)}°N, ${f.geometry.coordinates[0].toFixed(4)}°E · UTM ${escHtml(f.properties.utm.utm_zone)}</small></div>` +
          `</div>`
      )
      .join("");

    const opts = state.waypointsCache
      .map((f) => `<option value="${escHtml(f.properties.waypoint_id)}">${escHtml(f.properties.name)}</option>`)
      .join("");
    $("route-origin-sel").innerHTML = opts;
    $("route-dest-sel").innerHTML = opts;
    if (state.waypointsCache.length >= 2) {
      $("route-dest-sel").selectedIndex = 1;
    }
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

  $("calc-route-btn").addEventListener("click", async () => {
    const orig = $("route-origin-sel").value;
    const dest = $("route-dest-sel").value;
    if (!orig || !dest) return;
    const resp = await fetch(`/api/maps/route?origin=${encodeURIComponent(orig)}&dest=${encodeURIComponent(dest)}`);
    const r = await resp.json();
    const f1 = state.waypointsCache.find((f) => f.properties.waypoint_id === orig);
    const f2 = state.waypointsCache.find((f) => f.properties.waypoint_id === dest);
    if (f1 && f2) {
      state.activeRouteCoords = [
        projectPt(f1.geometry.coordinates[1], f1.geometry.coordinates[0]),
        projectPt(f2.geometry.coordinates[1], f2.geometry.coordinates[0]),
      ];
      await loadOfflineMap();
      $("route-origin-sel").value = orig;
      $("route-dest-sel").value = dest;
    }
    $("route-output").innerHTML =
      `<div class="callout callout-info" style="margin:0">` +
      `<strong>Straight Geodesic Distance:</strong> ${escHtml(r.distance_km)} km · <strong>Bearing:</strong> ${escHtml(r.initial_bearing_deg)}°<br/>` +
      `<strong>Est. Foot March (Naismith):</strong> ~${escHtml(r.estimated_foot_hours)} h · <small>${escHtml(r.currency_warning)}</small>` +
      `</div>`;
  });

  $("gpx-import-input").addEventListener("change", async (ev) => {
    const f = ev.target.files[0];
    if (!f) return;
    const text = await f.text();
    const resp = await fetch("/api/maps/gpx/import", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ gpx_xml: text }),
    });
    const d = await resp.json();
    $("gpx-import-msg").textContent = resp.ok ? `✓ Imported ${d.imported_count} GPX waypoints` : "GPX import failed";
    loadOfflineMap();
  });

  // =========================================================================
  // 7. Survival Inventory & Autonomy Runway
  // =========================================================================
  async function loadInventory() {
    const resp = await fetch("/api/inventory");
    const data = await resp.json();
    const items = data.items || [];

    let minDays = null;
    let criticalCount = 0;
    items.forEach((it) => {
      if (it.daily_consumption_rate && it.daily_consumption_rate > 0) {
        const d = it.quantity / it.daily_consumption_rate;
        if (minDays === null || d < minDays) minDays = d;
        if (d < 3.0) criticalCount++;
      }
    });

    $("inv-kpi-summary").innerHTML =
      `<div class="kpi-tile"><div class="kpi-label">Tracked Reserves</div><div class="kpi-value">${items.length} Items</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Shortest Autonomy Runway</div><div class="kpi-value">${minDays !== null ? minDays.toFixed(1) + " Days" : "N/A"}</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Critical Low (&lt;3 Days)</div><div class="kpi-value" style="color:${criticalCount > 0 ? "var(--red-bg)" : "var(--green-bg)"}">${criticalCount}</div></div>`;

    $("inv-list").innerHTML = items.length
      ? items
          .map((it) => {
            const days = it.daily_consumption_rate && it.daily_consumption_rate > 0 ? it.quantity / it.daily_consumption_rate : null;
            const barCls = days === null ? "" : days <= 3 ? "red" : days <= 10 ? "amber" : "green";
            const pct = days === null ? 100 : Math.min(100, Math.round((days / 30) * 100));
            return `
          <div class="card">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px">
              <div>
                <strong>${escHtml(it.name)}</strong>
                <span class="pill pill-muted" style="margin-left:6px">${escHtml(it.category)}</span>
              </div>
              <button type="button" class="btn btn-danger btn-sm inv-del-btn" data-id="${escHtml(it.item_id)}">✕</button>
            </div>
            <div style="font-size:1.25rem;font-weight:700;margin-top:6px">${escHtml(it.quantity)} ${escHtml(it.unit)}</div>
            ${
              days !== null
                ? `<div style="font-size:0.84rem;color:var(--muted);margin-top:4px">Burn: ${escHtml(it.daily_consumption_rate)} ${escHtml(it.unit)}/day → <strong>${days.toFixed(1)} days autonomy</strong> (30d target)</div>` +
                  `<div class="progress-track"><div class="progress-fill ${barCls}" style="width:${pct}%"></div></div>`
                : `<div style="font-size:0.84rem;color:var(--muted);margin-top:4px">Durable / non-consumable asset</div>`
            }
            ${it.expiration_date ? `<small style="color:var(--muted)">Expires: ${escHtml(it.expiration_date)}</small>` : ""}
          </div>
        `;
          })
          .join("")
      : "<p style='color:var(--muted)'>No household inventory reserves logged yet. Add water, food, fuel, or medical supplies above.</p>";

    $("inv-list").querySelectorAll(".inv-del-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        await fetch(`/api/inventory/${encodeURIComponent(btn.dataset.id)}`, { method: "DELETE" });
        loadInventory();
      });
    });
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

  // =========================================================================
  // 8. Equipment Substitution Gate (Law 4)
  // =========================================================================
  function renderSubstitutionVerdict(d) {
    const cls = d.classification || (d.approved ? "GREEN" : "BLACK");
    const verdict = d.approved ? "✓ SUBSTITUTION VERIFIED COMPATIBLE" : "⛔ SUBSTITUTION REJECTED (LAW 4 SAFETY BLOCK)";
    const calloutCls = d.approved ? "callout-action" : "callout-danger";
    const failed = (d.failed_constraints || []).map((f) => `<li><strong>${escHtml(f)}</strong></li>`).join("");
    const warnings = (d.warnings || []).map((w) => `<li>${escHtml(w)}</li>`).join("");
    const checked = (d.checked_constraints || []).map((c) => `<span class="pill pill-muted">${escHtml(c)}</span>`).join(" ");

    $("equip-sub-out").innerHTML =
      `<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">` +
      `<strong>${verdict}</strong>` +
      `<span class="pill pill-${escHtml(cls)}">[${escHtml(cls)}]</span>` +
      `</div>` +
      `<div class="callout ${calloutCls}">` +
      `<p style="margin:0 0 6px 0">${escHtml(d.rationale || "")}</p>` +
      (failed ? `<ul style="margin:4px 0;padding-left:18px">${failed}</ul>` : "") +
      (warnings ? `<ul style="margin:4px 0;padding-left:18px">${warnings}</ul>` : "") +
      `</div>` +
      `<div style="margin-top:8px"><small style="color:var(--muted)">Audited Constraints:</small> ${checked}</div>`;
  }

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
    renderSubstitutionVerdict(await resp.json());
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
    renderSubstitutionVerdict(await resp.json());
  });

  $("run-custom-sub-btn").addEventListener("click", async () => {
    const cat = $("sub-cat").value;
    const origSpec =
      cat === "REFRIGERANT"
        ? { lubricant: $("sub-pin-orig").value.trim() }
        : cat === "BATTERY"
        ? { chemistry: $("sub-pin-orig").value.trim(), nominal_v: 48 }
        : { device_type: "MOSFET", package: "TO-247", pinout: $("sub-pin-orig").value.trim(), v_max_v: 500, i_max_a: 20, v_gate_th_v: 3.5, gate_charge_nc: 120 };
    const candSpec =
      cat === "REFRIGERANT"
        ? { lubricant: $("sub-pin-cand").value.trim() }
        : cat === "BATTERY"
        ? { chemistry: $("sub-pin-cand").value.trim(), nominal_v: parseFloat($("sub-v-cand").value || "48") }
        : {
            device_type: "MOSFET",
            package: "TO-247",
            pinout: $("sub-pin-cand").value.trim(),
            v_max_v: parseFloat($("sub-v-cand").value || "500"),
            i_max_a: 20,
            v_gate_th_v: 3.5,
            gate_charge_nc: 120,
          };

    const resp = await fetch("/api/equipment/substitution", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        category: cat,
        original_part_or_material: $("sub-orig").value.trim(),
        candidate_part_or_material: $("sub-cand").value.trim(),
        original_specs: origSpec,
        candidate_specs: candSpec,
      }),
    });
    renderSubstitutionVerdict(await resp.json());
  });

  // =========================================================================
  // 9. PMR446 Radio, Frequency Legality Checker & Community Recovery
  // =========================================================================
  async function loadPMR446() {
    const resp = await fetch("/api/comms/pmr446");
    const data = await resp.json();
    $("pmr446-table").innerHTML =
      `<p class="section-subtitle">${escHtml(data.notice)}</p><div class="grid-kpi">` +
      data.channels
        .map(
          (c) =>
            `<div class="kpi-tile" style="padding:9px 12px"><div class="kpi-label">Channel ${escHtml(c.channel)}</div><div style="font-weight:700">${escHtml(c.freq_mhz)} MHz</div><small style="color:var(--muted)">Max ${escHtml(c.max_erp_w)} W ERP</small></div>`
        )
        .join("") +
      `</div>`;
  }

  $("freq-check-btn").addEventListener("click", async () => {
    const f = parseFloat($("freq-check-input").value || "446.08125");
    const resp = await fetch(`/api/comms/check?freq_mhz=${encodeURIComponent(f)}`);
    const d = await resp.json();
    $("freq-check-out").innerHTML =
      `<div class="callout ${d.allowed ? "callout-action" : "callout-danger"}" style="margin:0">` +
      `<strong>${f} MHz (${escHtml(d.band || "Band Check")}):</strong> ${d.allowed ? "✓ License-Exempt / Permitted under ANACOM Conditions" : "⛔ RESTRICTED / PROHIBITED WITHOUT LICENSE"}` +
      `<div style="font-size:0.86rem;margin-top:4px">${escHtml(d.notes || d.restriction || "")}</div></div>`;
  });

  async function loadCommunity() {
    const resp = await fetch("/api/community/bundle");
    const data = await resp.json();
    $("community-tiers").innerHTML = data.power_priority_tiers
      .map((t) => `<div class="contact-chip"><strong>Tier ${escHtml(t.tier)}: ${escHtml(t.category)}</strong><br/><small style="color:var(--muted)">${escHtml(t.examples)}</small></div>`)
      .join("");
    $("comm-roster").innerHTML = data.members.length
      ? data.members
          .map(
            (m) =>
              `<div class="node-step" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px">` +
              `<div><strong>${escHtml(m.display_name)}</strong> <span class="pill ${m.status === "SAFE" ? "pill-GREEN" : "pill-AMBER"}">[${escHtml(m.status)}]</span> ` +
              `${m.medical_power_dependency ? "<span class='pill pill-RED'>TIER-1 MEDICAL POWER</span>" : ""} ` +
              `${m.needs_evacuation_assistance ? "<span class='pill pill-AMBER'>EVAC ASSIST</span>" : ""}</div>` +
              `<span class="pill pill-muted">${m.pmr446_channel ? "PMR446 Ch " + escHtml(m.pmr446_channel) : "No Radio"}</span></div>`
          )
          .join("")
      : "<p style='color:var(--muted)'>No consent-verified neighborhood check-ins logged yet.</p>";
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
      $("comm-msg").innerHTML = `<span style="color:var(--red-bg)">⛔ ${escHtml(out.detail || "Explicit consent required.")}</span>`;
      return;
    }
    $("comm-msg").innerHTML = `<span style="color:var(--green-bg)">✓ Recorded consent-verified check-in for ${escHtml(out.display_name)}</span>`;
    $("comm-name").value = "";
    loadCommunity();
  });

  // =========================================================================
  // 10. System Health Visual Dashboard + Raw Telemetry
  // =========================================================================
  async function loadHealth() {
    const resp = await fetch("/api/health");
    const h = await resp.json();
    $("health-json").textContent = JSON.stringify(h, null, 2);

    const mem = h.memory || {};
    const seed = h.seed_pack_integrity || {};
    const packs = h.modular_domain_packs || [];
    const rssMb = mem.process_rss_mb != null ? mem.process_rss_mb : mem.rss_mb != null ? mem.rss_mb : "N/A";

    const packRows = packs
      .map(
        (p) =>
          `<tr><td><strong>${escHtml(p.pack_id)}</strong></td><td>${escHtml(p.version || "2.3.0")}</td>` +
          `<td><span class="pill ${p.valid ? "pill-GREEN" : "pill-RED"}">${p.valid ? "✓ Ed25519 + SHA-256 VALID" : "✗ TAMPERED"}</span></td></tr>`
      )
      .join("");

    $("health-visual-dashboard").innerHTML =
      `<div class="grid-kpi">` +
      `<div class="kpi-tile"><div class="kpi-label">Air-Gap Enforcement</div><div class="kpi-value" style="color:var(--green-bg)">${h.offline_only ? "LOCKED OFFLINE" : "ACTIVE"}</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Master Corpus Signature</div><div class="kpi-value" style="color:${seed.valid ? "var(--green-bg)" : "var(--red-bg)"}">${seed.valid ? "Ed25519 VALID" : "CHECK"}</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Process Memory RSS</div><div class="kpi-value">${escHtml(rssMb)} MB</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Deterministic Tools</div><div class="kpi-value">${escHtml(h.deterministic_calculators_count)} Calculators</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Safety Fault-Tree DAGs</div><div class="kpi-value">${escHtml(h.fault_trees_count)} Workflows</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">24-Domain Coverage</div><div class="kpi-value">${escHtml((h.coverage || {}).verified_with_restrictions || 24)} / 24</div></div>` +
      `</div>` +
      `<div class="card" style="margin-top:14px">` +
      `<h2>Signed Modular Knowledge Packs (${packs.filter((p) => p.valid).length}/${packs.length} Cryptographically Verified)</h2>` +
      `<div class="table-wrap"><table class="data-table"><thead><tr><th>Pack Identifier</th><th>Version</th><th>Cryptographic Signature Status</th></tr></thead><tbody>` +
      `<tr><td><strong>${escHtml(seed.pack_id || "aegis-seed-essentials")} (Master Corpus)</strong></td><td>${escHtml(seed.version || "2.3.0")}</td><td><span class="pill ${seed.valid ? "pill-GREEN" : "pill-RED"}">${seed.valid ? "✓ Ed25519 + SHA-256 VALID" : "✗ INVALID"}</span></td></tr>` +
      packRows +
      `</tbody></table></div></div>`;
  }
  $("refresh-health-btn").addEventListener("click", loadHealth);

  // =========================================================================
  // 11. Workbench: Sub-Navigation, 36 Field Manuals, Clinical, Courses & Cyber
  // =========================================================================
  function activateWorkbenchPanel(panelId) {
    $("wb-subnav").querySelectorAll(".chip-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.wbpanel === panelId);
    });
    document.querySelectorAll(".wb-panel").forEach((el) => {
      el.style.display = panelId === "all" || el.id === panelId ? "block" : "none";
    });
  }

  $("wb-subnav").querySelectorAll(".chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => activateWorkbenchPanel(btn.dataset.wbpanel));
  });

  // 11A. 36 Engineering Field Manuals & Primary Textbook Reader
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
      const ths = cols.map((c) => `<th>${escHtml(humanizeKey(c))}</th>`).join("");
      const trs = specRows
        .map((row) => `<tr>${cols.map((c) => `<td>${escHtml(row[c])}</td>`).join("")}</tr>`)
        .join("");
      tableHtml =
        `<h4>Quantitative Engineering Reference Table</h4>` +
        `<div class="table-wrap"><table class="data-table"><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table></div>`;
    }

    const stepsHtml = (m.step_by_step_procedure || []).map((s) => `<li style="margin-bottom:6px">${fmtRichText(s)}</li>`).join("");
    const ptNotesHtml = (m.portugal_eu_adaptation_notes || []).map((n) => `<li style="margin-bottom:4px">${fmtRichText(n)}</li>`).join("");
    const stopsHtml = (m.hard_stop_boundaries || []).map((s) => `<li style="margin-bottom:4px"><strong>STOP:</strong> ${fmtRichText(s)}</li>`).join("");
    const passagesHtml = (m.verbatim_literature_passages || [])
      .map(
        (p) =>
          `<div class="passage-card">` +
          `<div style="font-weight:700;font-size:0.88rem">[${escHtml(p.doc_id)}] ${escHtml(p.document_title)} — ${escHtml(p.section_or_page)}</div>` +
          `<div style="font-size:0.78rem;color:var(--muted);margin-bottom:6px">Publisher: ${escHtml(p.publisher)} (${escHtml(p.published_at)}) · License: ${escHtml(p.license)}</div>` +
          `<pre class="output" style="margin:0;max-height:210px;overflow-y:auto">${escHtml(p.verbatim_excerpt)}</pre>` +
          `</div>`
      )
      .join("");

    reader.innerHTML =
      `<div class="dossier-box">` +
      `<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">` +
      `<div><span class="pill pill-${escHtml(m.safety_class)}">${escHtml(m.safety_class)}</span> ` +
      `<span class="pill pill-muted">${escHtml(m.manual_id)} · Domain ${escHtml(m.domain_id)} · ⏱ ${escHtml(m.time_horizon)}</span></div>` +
      `<button type="button" class="btn btn-secondary btn-sm" id="fm-close-reader-btn">✕ Close Dossier</button>` +
      `</div>` +
      `<h3 style="margin:8px 0 2px 0;font-size:1.2rem">${escHtml(m.title_en)}</h3>` +
      `<div style="color:var(--muted);font-weight:600;margin-bottom:10px">${escHtml(m.title_pt)}</div>` +
      `<div class="grid" style="margin-top:6px">` +
      `<div class="callout" style="margin:0"><strong>Ideal Equipment:</strong><br/>${escHtml((m.required_tools_ideal || []).join("; "))}</div>` +
      `<div class="callout callout-info" style="margin:0"><strong>Missing-Tool Austere Fallback (Law 9):</strong><br/>${escHtml((m.austere_tool_fallbacks || []).join(" "))}</div>` +
      `</div>` +
      `<h4>Step-by-Step Verified Procedure</h4><ol style="padding-left:20px;margin:6px 0">${stepsHtml}</ol>` +
      tableHtml +
      `<div class="callout callout-warn"><strong>🇵🇹 / 🇪🇺 Portugal &amp; EU Metric / Regulatory Adaptation</strong><ul style="margin:6px 0 0;padding-left:18px">${ptNotesHtml}</ul></div>` +
      `<div class="callout callout-danger"><strong>Non-Bypassable Safety Stop Boundaries (Law 2)</strong><ul style="margin:6px 0 0;padding-left:18px">${stopsHtml}</ul></div>` +
      `<h4>Attached Verbatim Primary-Literature Chapters &amp; Tables (${escHtml(m.literature_passages_count)} excerpts from ${escHtml(m.literature_sources_count)} published books)</h4>` +
      passagesHtml +
      `</div>`;

    $("fm-close-reader-btn").addEventListener("click", () => {
      reader.style.display = "none";
    });
    reader.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  async function loadFieldManuals() {
    const pillar = $("fm-pillar-select").value;
    const q = $("fm-search-q").value.trim();
    const url = `/api/manuals?q=${encodeURIComponent(q)}` + (pillar ? `&pillar=${encodeURIComponent(pillar)}` : "");
    const resp = await fetch(url);
    const data = await resp.json();
    state.fieldManualsCache = data.manuals || [];
    const out = $("fm-output");
    if (!data.manuals || data.manuals.length === 0) {
      out.innerHTML = "<p style='color:var(--muted)'>No matching field manuals.</p>";
      return;
    }
    out.innerHTML =
      `<div style="font-size:0.85rem;font-weight:600;color:var(--muted);margin-bottom:8px">Showing ${data.matched_count} of ${data.total_compendium_manuals} Engineering Dossiers — click any card to open specs &amp; verbatim primary textbooks:</div>` +
      `<div class="grid" style="margin-top:0">` +
      data.manuals
        .map(
          (m) =>
            `<button type="button" class="btn btn-secondary fm-open-btn" data-mid="${escHtml(m.manual_id)}" style="text-align:left;padding:12px;display:block;height:100%">` +
            `<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px">` +
            `<strong>${escHtml(m.manual_id)}</strong>` +
            `<span class="pill pill-${escHtml(m.safety_class)}">${escHtml(m.domain_id)} · ${escHtml(m.safety_class)}</span>` +
            `</div>` +
            `<div style="font-weight:700">${escHtml(m.title_pt)}</div>` +
            `<div style="font-size:0.83rem;color:var(--muted);margin-top:2px">${escHtml(m.title_en)}</div>` +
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
  $("fm-search-q").addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") loadFieldManuals();
  });

  // 11B. Clinical Condition Spine & Drug Comparator
  async function loadClinicalConditions() {
    const resp = await fetch("/api/clinical/conditions");
    const data = await resp.json();
    $("clin-cond-select").innerHTML = (data.conditions || [])
      .map((c) => `<option value="${escHtml(c.slug)}">[${escHtml(c.default_safety_class)}] ${escHtml(c.title_en)} / ${escHtml(c.title_pt)}</option>`)
      .join("");
  }

  $("clin-cond-btn").addEventListener("click", async () => {
    const slug = $("clin-cond-select").value;
    if (!slug) return;
    const d = await (await fetch(`/api/clinical/conditions/${encodeURIComponent(slug)}`)).json();
    const c = d.condition || {};
    const firstAid = (c.recognized_non_drug_first_aid || c.first_aid_steps || []).map((s) => `<li>${escHtml(s)}</li>`).join("");
    const redFlags = (c.red_flags_call_112 || c.red_flags || []).map((s) => `<li>${escHtml(s)}</li>`).join("");
    const avoid = (c.contraindicated_actions || c.do_not_do || []).map((s) => `<li>${escHtml(s)}</li>`).join("");
    const monos = (d.verified_reference_monographs || [])
      .map(
        (m) =>
          `<div class="node-step"><strong>${escHtml(m.generic_name)}</strong> <span class="pill pill-muted">${escHtml(m.who_eml_class || m.therapeutic_class || "")}</span>` +
          `<div style="font-size:0.86rem;margin-top:4px"><strong>Contraindications:</strong> ${escHtml((m.contraindications || []).join("; "))}</div></div>`
      )
      .join("");

    $("clin-output").innerHTML =
      `<div class="callout callout-warn" style="margin-top:0"><strong>⚕️ ${escHtml(d.safety_banner)}</strong></div>` +
      `<h3>${escHtml(c.title_en)} / ${escHtml(c.title_pt)} <span class="pill pill-${escHtml(c.default_safety_class || "RED")}">${escHtml(c.default_safety_class || "RED")}</span></h3>` +
      (firstAid ? `<div class="callout callout-action"><strong>Recognized Non-Drug First-Aid Steps</strong><ol style="margin:6px 0 0;padding-left:18px">${firstAid}</ol></div>` : "") +
      (redFlags ? `<div class="callout callout-danger"><strong>112 / Emergency Evacuation Red Flags</strong><ul style="margin:6px 0 0;padding-left:18px">${redFlags}</ul></div>` : "") +
      (avoid ? `<h4>Do Not Attempt (Contraindicated Actions)</h4><ul style="margin:4px 0;padding-left:18px">${avoid}</ul>` : "") +
      (monos ? `<h4>Linked WHO EML Reference Monographs (Dosing Restricted to Clinicians)</h4>${monos}` : "");
  });

  $("clin-compare-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/clinical/drugs/compare", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ drug_ids: ["paracetamol", "ibuprofen", "acetylsalicylic_acid"] }),
    });
    const d = await resp.json();
    const monos = d.monographs || [];
    const diffs = (d.critical_safety_differentials || []).map((x) => `<li>${escHtml(x)}</li>`).join("");
    const trs = monos
      .map(
        (m) =>
          `<tr><td><strong>${escHtml(m.generic_name)}</strong></td>` +
          `<td>${escHtml(m.therapeutic_class || m.who_eml_section || "")}</td>` +
          `<td>${escHtml((m.contraindications || []).join("; "))}</td>` +
          `<td>${escHtml(m.pregnancy_lactation_note || m.renal_hepatic_note || "")}</td>` +
          `<td>${escHtml(m.storage_stability || "")}</td></tr>`
      )
      .join("");
    $("clin-output").innerHTML =
      `<div class="callout callout-warn" style="margin-top:0"><strong>${escHtml(d.safety_banner)}</strong></div>` +
      (diffs ? `<div class="callout callout-danger"><strong>Critical Differential Contraindications</strong><ul style="margin:6px 0 0;padding-left:18px">${diffs}</ul></div>` : "") +
      `<div class="table-wrap"><table class="data-table"><thead><tr><th>Active Substance</th><th>Class</th><th>Major Contraindications</th><th>Organ / Pregnancy Precautions</th><th>Storage</th></tr></thead><tbody>${trs}</tbody></table></div>`;
  });

  // 11C. Interactive Courses, 45-ZIM Kiwix Catalog & EU868 Meshtastic
  $("load-tracks-btn").addEventListener("click", async () => {
    const d = await (await fetch("/api/learning/tracks")).json();
    const tracks = d.tracks || [];
    $("tracks-kiwix-out").innerHTML =
      `<h3>6 Self-Paced Bilingual Survival Learning Tracks (Interactive Quizzes)</h3>` +
      tracks
        .map((t) => {
          const qs = (t.quiz || [])
            .map((q, qi) => {
              const opts = (q.options || [])
                .map(
                  (opt, oi) =>
                    `<label style="display:flex;align-items:center;gap:8px;font-weight:400;margin:4px 0;cursor:pointer">` +
                    `<input type="radio" name="q-${escHtml(t.track_id)}-${qi}" value="${oi}" style="width:auto" /> <span>${escHtml(opt)}</span></label>`
                )
                .join("");
              return `<div style="margin-top:8px"><strong>Q${qi + 1}: ${escHtml(q.question || q.prompt)}</strong>${opts}</div>`;
            })
            .join("");
          return (
            `<div class="node-step" id="track-card-${escHtml(t.track_id)}">` +
            `<div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px">` +
            `<strong>${escHtml(t.title_en)} / ${escHtml(t.title_pt)}</strong>` +
            `<span class="pill pill-muted">${escHtml((t.domains || []).join(", "))} · ${escHtml(t.estimated_minutes)} min</span>` +
            `</div>` +
            `<p style="margin:6px 0;font-size:0.88rem"><strong>Field Drill:</strong> ${escHtml(t.practical_exercise)}</p>` +
            `<details><summary style="cursor:pointer;font-weight:600;color:var(--accent)">Take Self-Check Quiz (${(t.quiz || []).length} questions)</summary>` +
            `${qs}` +
            `<button type="button" class="btn btn-sm grade-quiz-btn" data-tid="${escHtml(t.track_id)}" data-qcount="${(t.quiz || []).length}" style="margin-top:8px">Grade Quiz</button>` +
            `<div id="quiz-res-${escHtml(t.track_id)}" style="margin-top:8px"></div></details></div>`
          );
        })
        .join("");

    $("tracks-kiwix-out").querySelectorAll(".grade-quiz-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const tid = btn.dataset.tid;
        const qcount = parseInt(btn.dataset.qcount, 10);
        const answers = [];
        for (let i = 0; i < qcount; i++) {
          const checked = document.querySelector(`input[name="q-${tid}-${i}"]:checked`);
          answers.push(checked ? parseInt(checked.value, 10) : -1);
        }
        const r = await fetch(`/api/learning/tracks/${encodeURIComponent(tid)}/quiz`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ answers }),
        });
        const res = await r.json();
        $(`quiz-res-${tid}`).innerHTML =
          `<div class="callout ${res.passed ? "callout-action" : "callout-warn"}">` +
          `<strong>Score: ${escHtml(res.score_pct)}% (${escHtml(res.correct)}/${escHtml(res.total)}) — ${res.passed ? "✓ PASSED" : "Review missed rationales"}</strong>` +
          `</div>`;
      });
    });
  });

  $("load-kiwix-cat-btn").addEventListener("click", async () => {
    const d = await (await fetch("/api/library/zim/catalog")).json();
    const cats = Object.entries(d.categories || {});
    $("tracks-kiwix-out").innerHTML =
      `<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px">` +
      `<h3 style="margin:0">Curated ${escHtml(d.total_curated_zims)}-Archive Kiwix Offline Library (${escHtml(d.total_full_catalog_gb)} GB Full Tier)</h3>` +
      `<span class="pill pill-offline">Installed Locally: ${escHtml(d.installed_curated_zims)}</span>` +
      `</div><p style="font-size:0.86rem;color:var(--muted)">${escHtml(d.authority_policy)}</p>` +
      cats
        .map(([ck, cobj]) => {
          const items = (cobj.resources || cobj.items || [])
            .map(
              (z) =>
                `<tr><td><strong>${escHtml(z.title)}</strong></td><td><span class="pill pill-muted">${escHtml(z.tier)}</span></td>` +
                `<td>${escHtml(z.approx_size_gb)} GB</td><td>${escHtml(z.language)}</td><td>${z.installed ? "✓ Installed" : "Fetch via CLI"}</td></tr>`
            )
            .join("");
          return `<h4>${escHtml(cobj.title || humanizeKey(ck))}</h4><div class="table-wrap"><table class="data-table"><thead><tr><th>Archive</th><th>Tier</th><th>Size</th><th>Lang</th><th>Status</th></tr></thead><tbody>${items}</tbody></table></div>`;
        })
        .join("");
  });

  $("load-meshtastic-btn").addEventListener("click", async () => {
    const d = await (await fetch("/api/comms/meshtastic")).json();
    const regs = Object.entries(d.region_profiles || {})
      .map(
        ([rk, r]) =>
          `<tr><td><strong>${escHtml(rk)}</strong></td><td>${escHtml(r.primary_freq_mhz)} MHz</td><td>${escHtml(r.max_erp_mw)} mW (${escHtml(r.max_tx_dbm)} dBm)</td><td>${escHtml(r.duty_cycle_pct)}%</td><td>${escHtml(r.notes)}</td></tr>`
      )
      .join("");
    const tpls = (d.emergency_templates || [])
      .map((t) => `<div class="node-step"><strong>${escHtml(t.code)} — ${escHtml(t.title)}</strong><pre class="output">${escHtml(t.template)}</pre></div>`)
      .join("");
    $("tracks-kiwix-out").innerHTML =
      `<h3>Off-Grid LoRa / Meshtastic Regional Profiles &amp; Compact Emergency Templates</h3>` +
      `<div class="table-wrap"><table class="data-table"><thead><tr><th>Profile</th><th>Center Freq</th><th>Max ERP</th><th>Duty</th><th>Regulatory Notes</th></tr></thead><tbody>${regs}</tbody></table></div>` +
      `<h4>Standardized &lt;200-Byte LoRa Emergency Sitrep Templates</h4>${tpls}`;
  });

  // 11D. Markdown Field Journal
  async function loadJournalNotes() {
    const resp = await fetch("/api/journal");
    const data = await resp.json();
    const notes = data.notes || [];
    $("jrn-list").innerHTML = notes.length
      ? notes
          .map(
            (n) =>
              `<div class="node-step">` +
              `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px">` +
              `<div><strong>${escHtml(n.title)}</strong> ${n.tags && n.tags.length ? n.tags.map((t) => `<span class="pill pill-muted">${escHtml(t)}</span>`).join(" ") : ""}</div>` +
              `<button type="button" class="btn btn-danger btn-sm jrn-del-btn" data-id="${escHtml(n.note_id)}">Delete</button>` +
              `</div>` +
              `<pre class="output" style="margin-top:8px;background:var(--surface)">${escHtml(n.body_markdown)}</pre>` +
              `</div>`
          )
          .join("")
      : "<p style='color:var(--muted)'>No offline field journal entries saved yet.</p>";

    $("jrn-list").querySelectorAll(".jrn-del-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        await fetch(`/api/journal/${encodeURIComponent(btn.dataset.id)}`, { method: "DELETE" });
        loadJournalNotes();
      });
    });
  }

  $("jrn-save-btn").addEventListener("click", async () => {
    const title = $("jrn-title").value.trim();
    if (!title) return;
    const tags = $("jrn-tags")
      .value.split(",")
      .map((t) => t.trim())
      .filter(Boolean);
    await fetch("/api/journal", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, body_markdown: $("jrn-body").value, tags, pinned: false }),
    });
    $("jrn-title").value = "";
    $("jrn-body").value = "";
    loadJournalNotes();
  });

  // 11E. Air-Gapped Cyber, AES-256-GCM Vault & Subnet Calculator
  $("cyber-run-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/tools/cyber/transform", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ operation: $("cyber-op").value, text: $("cyber-input").value }),
    });
    const d = await resp.json();
    $("cyber-out").innerHTML = resp.ok
      ? `<div><strong>Operation:</strong> <span class="pill pill-offline">${escHtml(d.operation)}</span></div><pre class="output">${escHtml(d.output)}</pre>`
      : `<div class="callout callout-danger">${escHtml(d.detail || "Transform error")}</div>`;
  });

  $("aes-encrypt-btn").addEventListener("click", async () => {
    const resp = await fetch("/api/tools/cyber/encrypt", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ plaintext: $("cyber-input").value, passphrase: $("aes-passphrase").value }),
    });
    const d = await resp.json();
    if (!resp.ok) {
      $("cyber-out").innerHTML = `<div class="callout callout-danger">${escHtml(d.detail || "Encryption failed (passphrase >= 8 chars required)")}</div>`;
      return;
    }
    const envJson = JSON.stringify(d.envelope || d);
    $("cyber-input").value = envJson;
    $("cyber-out").innerHTML =
      `<div class="callout callout-action" style="margin-top:0"><strong>🔒 Encrypted with PBKDF2-HMAC-SHA256 (600,000 iterations) + AES-256-GCM</strong> (envelope copied into input box for decryption test):</div>` +
      `<pre class="output">${escHtml(envJson)}</pre>`;
  });

  $("aes-decrypt-btn").addEventListener("click", async () => {
    let envObj;
    try {
      envObj = JSON.parse($("cyber-input").value);
    } catch (_e) {
      $("cyber-out").innerHTML = `<div class="callout callout-danger">Paste a valid AES-256-GCM JSON envelope into the text field first.</div>`;
      return;
    }
    const resp = await fetch("/api/tools/cyber/decrypt", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ envelope: envObj, passphrase: $("aes-passphrase").value }),
    });
    const d = await resp.json();
    $("cyber-out").innerHTML = resp.ok
      ? `<div class="callout callout-action" style="margin-top:0"><strong>🔓 Authenticated Plaintext Decrypted:</strong></div><pre class="output">${escHtml(d.plaintext)}</pre>`
      : `<div class="callout callout-danger">⛔ Decryption / GCM Tag Verification Failed: ${escHtml(d.detail || "Wrong passphrase or tampered ciphertext")}</div>`;
  });

  $("subnet-run-btn").addEventListener("click", async () => {
    const cidr = $("subnet-cidr").value.trim();
    const resp = await fetch(`/api/tools/cyber/subnet?cidr=${encodeURIComponent(cidr)}`);
    const d = await resp.json();
    if (!resp.ok) {
      $("cyber-out").innerHTML = `<div class="callout callout-danger">${escHtml(d.detail || "Invalid IPv4 CIDR")}</div>`;
      return;
    }
    const kpis = Object.entries(d)
      .map(([k, v]) => `<div class="kpi-tile"><div class="kpi-label">${escHtml(humanizeKey(k))}</div><div style="font-weight:700">${escHtml(v)}</div></div>`)
      .join("");
    $("cyber-out").innerHTML = `<h3>Offline LAN IPv4 Subnet Plan (${escHtml(cidr)})</h3><div class="grid-kpi">${kpis}</div>`;
  });

  // Boot initial Emergency Dashboard & localization
  applyLanguageChrome();
  loadEmergencyDashboard();
})();
