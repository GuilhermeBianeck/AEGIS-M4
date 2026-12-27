/* AEGIS-M4 Offline UI Controller — Vanilla ES6, Zero External Dependencies, Zero CDN Calls */
(function () {
  "use strict";

  const state = {
    lang: "en",
    country: "PT",
    austereMode: true,
    defaultModelId: "",
    setupCompleted: false,
    countriesCatalog: [],
    activeCountryProfile: null,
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
    pdfPreview: { docId: null, title: "", page: 1, totalPages: 1 },
    libCategory: "all",
    megaStats: null,
    activeReaderArticle: null,
    packsCatalog: null,
    checkedRegionalPacks: new Set(),
    checkedGeneralPacks: new Set(),
    packsDefaultsSeededForCountry: null,
    wizStep: 1,
    wizRegionFilter: "RECOMMENDED",
    hubPackTab: "all",
    hubRegionFilter: "ALL",
    dossierInspectCountry: "PT",
    jobsPollTimer: null,
    updaterReport: null,
  };

  function $(id) {
    return document.getElementById(id);
  }

  function escHtml(val) {
    return String(val == null ? "" : val)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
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
      nav_4: "4. Mega Library & PDFs",
      nav_5: "5. Calculators (35)",
      nav_6: "6. Offline GIS Maps",
      nav_7: "7. Survival Inventory",
      nav_8: "8. Part Substitution",
      nav_9: "9. LAN, Radio & Setup",
      nav_10: "10. System Health",
      nav_11: "11. Field Manuals & Clinical",
      nav_12: "12. Regional & Map Packs",
      btn_topbar_packs: "🗺️ Maps & Packs",
      btn_topbar_lan: "🖧 LAN & Setup",
      h_plans: "Offline LAN Hosting, Multi-OS Setup (Windows · Linux · macOS), Migration & Radio Comms",
      sub_plans: "Connect smartphones & computers on your network, build a zero-internet LAN from scratch, clone/migrate AEGIS to any OS, or bridge USB LoRa & PMR446 radio.",
      btn_download_full_maps: "⬇ Download Complete Country / US / City Maps",
      btn_add_pdf: "📄 + Add PDF / Files",
      h_emergency: "Emergency Dashboard (Zero-LLM Fallback Ready)",
      sub_emergency: "Instant deterministic life-safety protocols adapted to your selected country — operates with zero AI models and zero internet.",
      btn_emerg_ask: "Describe Situation to AEGIS →",
      btn_emerg_manuals: "50 Engineering & Setup Manuals",
      btn_change_country: "🌍 Country & Language Setup",
      ef_all: "All Critical Protocols",
      ef_bleed: "Medical / Bleeding",
      ef_fire: "Fire / Smoke / CO",
      ef_flood: "Flood / Electrical",
      ef_water: "Unsafe Water / Chemical",
      ef_quake: "Structural / Quake",
      h_ask: "Ask AEGIS — Evidence-Grounded Decision Support",
      sub_ask: "Universal technical procedures localized automatically to your country's power grid, radio rules, units, and institutions.",
      btn_ask_upload_pdf: "📄 Upload Your PDF / Manual for AI Grounding",
      lbl_ask_query: "Describe hazard, repair task, crop symptom, or technical question",
      lbl_ask_profile: "Operating Profile",
      lbl_ask_model: "Local MLX AI Model",
      lbl_ask_country: "Country / Region Profile",
      lbl_ask_role: "User Role",
      role_civ: "Civilian / Non-Clinician",
      role_fr: "First Responder",
      role_tech: "Qualified Technician",
      role_clin: "Licensed Clinician",
      btn_ask_run: "Run Safety Triage & Evidence Lookup",
      btn_ask_diy: "Build 4-Tier Austere DIY Fallback Ladder",
      lbl_austere_chk: "Collapsed Infrastructure / No External Help Mode",
      lbl_inspect_trace: "Inspect Safety Triage & Multi-Hop Evidence Trace",
      lbl_verbatim_excerpt: "Verbatim Cited Source Excerpt",
      h_lib: "Mega Offline Encyclopedia, Technical Library & PDF Studio",
      sub_lib: "Sub-second offline search across millions of Wikipedia (EN+PT), WikiMed, WikEM, MedlinePlus, NHS, CDC, Military/ORNL/ERG, Micromorts, wikiHow, iFixit (EN+PT), Appropedia, 15 Stack Exchanges & Tier 1–3 Textbooks — plus your own PDFs.",
      btn_open_manuals: "Open 50 Engineering & Setup Manuals →",
      h_source_cert: "Verified Source Provenance & Local Country Equivalence",
      h_pdf_studio: "📄 Add Your Own PDFs, Service Manuals & Files (100% Offline Indexing)",
      sub_pdf_studio: "Drop multiple PDFs, DOCX, EPUB, Markdown, TXT, CSV, JSON, GPX, or MBTiles/PMTiles — auto-indexed into FTS5 + 384-d vectors for Ask AEGIS.",
      lbl_dropzone_main: "Drag & Drop PDFs, Manuals, Spreadsheets or Map Packs Here — or Click to Select Files",
      lbl_dropzone_sub: "Supports .pdf (with full visual page viewer & table extraction), .docx, .epub, .md, .txt, .html, .csv, .json, .gpx, .mbtiles, .pmtiles",
      lbl_pdf_domain: "Knowledge Domain",
      lbl_pdf_tag: "Equipment / Topic Tag (optional)",
      lbl_pdf_collection: "Collection Folder",
      h_my_uploaded_docs: "📚 My Uploaded PDFs & Local Files",
      h_maps: "Offline Street, Neighborhood & 3D Topographic GIS Workstation",
      sub_maps: "Complete OpenStreetMap vector streets, neighborhoods (bairros), 3D buildings & survival POIs layered over 3D SRTM/ETOPO shaded-relief terrain — 100% air-gapped.",
      h_packs: "Regional Experiences, Complete Street Maps & Offline Packs Hub",
      sub_packs: "Download complete street, neighborhood & building maps for multiple countries (USA, Portugal, Brazil, Europe, Asia-Pacific or any custom city), inspect your regional survival dossier, and manage general AI models, tools & manuals. Recommended defaults are always pre-selected by nature.",
      btn_reopen_onboarding: "🧭 Custom Onboarding Wizard",
      btn_dl_recommended: "⬇ Download All Pre-Selected Defaults",
      ptab_all: "📦 All Sections (Regional + General)",
      ptab_regional: "🌍 Regional Experiences & Complete Street Maps",
      ptab_city: "📍 Download Any City / Radius Map (Zoom 0–15)",
      ptab_general: "🛠️ General Tools, AI Models, Manuals & Encyclopedias",
      lbl_reg_exp: "Active Regional Survival Intelligence Package",
      lbl_inspect_region: "Inspect / Switch Region:",
      btn_activate_region: "✓ Set as Active Region",
      h_reg_maps: "🗺️ Complete Country & Regional Street Maps (Streets, Neighborhoods, Buildings & POIs)",
      sub_reg_maps: "Select as many regions as you want (e.g., United States + Portugal + Brazil + Europe). Installed packs merge seamlessly offline.",
      btn_dl_checked_maps: "⬇ Download Selected Regional Maps",
      h_custom_city: "📍 Custom City or Coordinate Radius Map Extractor (Ultra-Detail Zoom 0–15)",
      sub_custom_city: "Extract complete street, alley, neighborhood & building vectors for any city or coordinate radius worldwide.",
      h_gen_packs: "🛠️ General Survival Tools, Local MLX AI Models, Field Manuals & Encyclopedias",
      sub_gen_packs: "Universal country-agnostic capabilities. Standard core packs are pre-selected and downloaded by default.",
      btn_dl_checked_gen: "⬇ Download Selected General Packs",
      wiz_title: "Customize Your Region, Complete Offline Maps & Survival Toolkit",
      wiz_sub: "Tailor AEGIS-M4 to your country and language, receive regional emergency/grid/radio intelligence, and download complete street maps & tools (defaults pre-selected by nature — or skip anytime).",
      wiz_skip_top: "Skip Setup →",
      wiz_skip_bottom: "Skip / Keep Defaults",
      wiz_tab1: "Region, Language & Regional Briefing",
      wiz_tab2: "Regional Street Maps (Multi-Country)",
      wiz_tab3: "General Tools, AI Models & Manuals",
      wiz_s2_banner_title: "✓ Default Regional Map Pre-Selected Automatically:",
      wiz_s2_banner_body: "Your primary region's complete street & neighborhood map is pre-selected by default. Check any extra regions (e.g., United States, US states, Brazil, Europe) to download them too.",
      wiz_s3_banner_title: "✓ Recommended General Tools & Manuals Pre-Selected by Nature:",
      wiz_s3_banner_body: "Core calculators, 50 field manuals, 3D SRTM terrain, 486k encyclopedia, medical/off-grid guides & AEGIS-E4B are pre-checked by default.",
      wiz_step1: "Select Your Primary Country / Operational Region",
      wiz_step2: "Main Interface & AI Response Language",
      wiz_step3: "Default Local AI Engine (Offline Apple Silicon MLX)",
      wiz_austere: "Collapsed Infrastructure Mode (prioritize self-reliant field execution when emergency dispatch & shops are unreachable)",
      wiz_cancel: "Skip / Keep Defaults",
      wiz_apply: "✓ Save Setup & Download Selected",
      h_health: "System Health, Updater, Unified Memory & Ed25519 Integrity",
      sub_health: "Program & repository updater with faithful release notes, 1-click rollback, air-gapped USB packs, and hardware telemetry.",
      btn_check_updates: "↻ Check for Updates",
      btn_view_relnotes: "📋 Release Notes",
      lbl_updater_tag: "Repository, Program & Offline USB Updater",
      btn_apply_update: "⬆ Update Now",
      btn_rollback_update: "↩ Rollback Last Update",
      btn_usb_pack: "📦 Install Signed Offline Pack (.tar.gz)",
      lbl_upd_history: "📜 View Installed Release Notes, Git Commits & Update Audit Log",
    },
    pt: {
      grp_crisis: "Triagem Imediata & IA",
      grp_eng: "Engenharia & Biblioteca",
      grp_ops: "Operações & Logística",
      grp_manuals: "Manuais, Clínica & Sistema",
      nav_1: "1. Emergência",
      nav_2: "2. Perguntar ao AEGIS",
      nav_3: "3. Diagnóstico",
      nav_4: "4. Mega Biblioteca & PDFs",
      nav_5: "5. Calculadoras (35)",
      nav_6: "6. Mapas SIG Offline",
      nav_7: "7. Inventário",
      nav_8: "8. Substituição Peças",
      nav_9: "9. LAN, Rádio & Setup",
      nav_10: "10. Saúde do Sistema",
      nav_11: "11. Manuais & Clínica",
      nav_12: "12. Mapas & Pacotes Offline",
      btn_topbar_packs: "🗺️ Mapas & Pacotes",
      btn_topbar_lan: "🖧 LAN & Setup",
      h_plans: "Rede Local (LAN), Setup Multi-SO (Windows · Linux · macOS), Migração e Rádio Offline",
      sub_plans: "Conecte telemóveis e computadores na rede, crie uma LAN do zero sem internet, migre/clone o AEGIS para outro PC ou integre rádio PMR446 e LoRa USB.",
      btn_download_full_maps: "⬇ Baixar Mapas Completos (EUA, Portugal, Brasil, Cidades)",
      btn_add_pdf: "📄 + Adicionar PDF / Ficheiros",
      h_emergency: "Painel de Emergência (Pronto Sem IA / Zero-LLM)",
      sub_emergency: "Protocolos determinísticos imediatos adaptados ao seu país — funciona sem LLM, sem internet e com bateria mínima.",
      btn_emerg_ask: "Descrever Situação ao AEGIS →",
      btn_emerg_manuals: "50 Manuais Práticos & Setup",
      btn_change_country: "🌍 Configurar País & Idioma",
      ef_all: "Todos os Protocolos",
      ef_bleed: "Médico / Hemorragia",
      ef_fire: "Incêndio / Fumo / CO",
      ef_flood: "Inundação / Eletricidade",
      ef_water: "Água Imprópria / Químicos",
      ef_quake: "Estrutural / Sismo",
      h_ask: "Perguntar ao AEGIS — Apoio à Decisão Baseado em Evidência",
      sub_ask: "Procedimentos técnicos universais adaptados automaticamente à rede elétrica, rádio, unidades métricas e instituições do seu país (sem jargão estrangeiro).",
      btn_ask_upload_pdf: "📄 Carregar PDF / Manual Próprio para a IA",
      lbl_ask_query: "Descreva o perigo, avaria, sintoma agrícola ou questão técnica",
      lbl_ask_profile: "Modo de Operação",
      lbl_ask_model: "Modelo Local MLX (IA Offline)",
      lbl_ask_country: "País / Região Operacional",
      lbl_ask_role: "Perfil do Utilizador",
      role_civ: "Civil / Não-Clínico",
      role_fr: "Socorrista / Proteção Civil",
      role_tech: "Técnico Qualificado",
      role_clin: "Médico / Clínico Licenciado",
      btn_ask_run: "Executar Triagem de Segurança & Consulta",
      btn_ask_diy: "Gerar Plano Autónomo DIY em 4 Níveis",
      lbl_austere_chk: "Modo Colapso de Infraestrutura / Sem Socorro Externo",
      lbl_inspect_trace: "Inspecionar Triagem de Segurança & Rastreio de Evidência",
      lbl_verbatim_excerpt: "Excerto Verbatim da Fonte Citada",
      h_lib: "Mega Enciclopédia Offline, Biblioteca Técnica & Estúdio PDF",
      sub_lib: "Pesquisa em fração de segundo sobre milhões de artigos: Wikipédia (PT+EN), WikiMed, WikEM, MedlinePlus, NHS, CDC, Manuais Militares/ORNL/ERG, Micromorts, wikiHow, iFixit (PT+EN), Appropedia, 15 Stack Exchanges e Manuais Tier 1–3 — mais os seus PDFs.",
      btn_open_manuals: "Abrir 50 Manuais de Engenharia & Setup →",
      h_source_cert: "Certificado de Proveniência & Equivalência Institucional no Seu País",
      h_pdf_studio: "📄 Adicionar os Seus PDFs, Manuais e Ficheiros (Indexação 100% Offline)",
      sub_pdf_studio: "Arraste vários ficheiros PDF, DOCX, EPUB, Markdown, TXT, CSV, JSON, GPX ou MBTiles/PMTiles — indexados imediatamente para o Perguntar ao AEGIS.",
      lbl_dropzone_main: "Arraste PDFs, Manuais, Tabelas ou Mapas Aqui — ou Clique para Selecionar Ficheiros",
      lbl_dropzone_sub: "Suporta .pdf (com leitor visual de páginas e tabelas), .docx, .epub, .md, .txt, .html, .csv, .json, .gpx, .mbtiles, .pmtiles",
      lbl_pdf_domain: "Domínio Técnico",
      lbl_pdf_tag: "Equipamento / Etiqueta (opcional)",
      lbl_pdf_collection: "Coleção / Pasta",
      h_my_uploaded_docs: "📚 Os Meus PDFs e Ficheiros Carregados",
      h_maps: "Estação SIG Offline de Ruas, Bairros, Edifícios e Relevo 3D",
      sub_maps: "Mapas vetoriais completos OpenStreetMap de ruas, avenidas, bairros, edifícios 3D e hospitais/fontes sobre relevo topográfico 3D SRTM/ETOPO — 100% offline.",
      h_packs: "Experiências Regionais, Mapas Completos & Central de Pacotes Offline",
      sub_packs: "Baixe mapas completos de ruas, bairros e edifícios de várias regiões (Portugal, Estados Unidos, Brasil, Europa, Ásia ou qualquer cidade), receba o dossiê da sua região e gira modelos de IA, ferramentas e manuais. O padrão vem sempre pré-selecionado e baixado por natureza.",
      btn_reopen_onboarding: "🧭 Assistente de Onboarding",
      btn_dl_recommended: "⬇ Baixar Todos os Padrões Recomendados",
      ptab_all: "📦 Todas as Seções (Regional + Geral)",
      ptab_regional: "🌍 Experiências Regionais & Mapas Completos",
      ptab_city: "📍 Baixar Mapa de Qualquer Cidade / Raio (Zoom 0–15)",
      ptab_general: "🛠️ Ferramentas Gerais, Modelos IA, Manuais & Enciclopédias",
      lbl_reg_exp: "Pacote de Inteligência e Sobrevivência Regional Ativo",
      lbl_inspect_region: "Inspecionar / Mudar Região:",
      btn_activate_region: "✓ Ativar Esta Região",
      h_reg_maps: "🗺️ Mapas Completos por País e Região (Ruas, Bairros, Edifícios e POIs)",
      sub_reg_maps: "Selecione quantas regiões quiser (ex.: Portugal + Estados Unidos + Brasil + países europeus). Todos os mapas instalados fundem-se automaticamente offline.",
      btn_dl_checked_maps: "⬇ Baixar Mapas Regionais Selecionados",
      h_custom_city: "📍 Extrator de Mapa Completo por Cidade ou Coordenada (Zoom 0–15)",
      sub_custom_city: "Extraia todas as ruas, becos, bairros, hospitais e edifícios de qualquer cidade ou coordenada do mundo.",
      h_gen_packs: "🛠️ Ferramentas Gerais, Modelos IA MLX Offline, Manuais & Enciclopédias",
      sub_gen_packs: "Recursos universais independentes de país. Os pacotes padrão vêm sempre pré-selecionados e baixados por natureza.",
      btn_dl_checked_gen: "⬇ Baixar Pacotes Gerais Selecionados",
      wiz_title: "Onboarding Personalizado — Região, Mapas Completos & Ferramentas",
      wiz_sub: "Personalize o AEGIS-M4 para a sua região e idioma, receba inteligência regional de emergência/rede/rádio e baixe mapas completos de ruas e manuais (o padrão já vem marcado por natureza — ou clique em Saltar a qualquer momento).",
      wiz_skip_top: "Saltar (Skip) →",
      wiz_skip_bottom: "Saltar / Manter Padrão",
      wiz_tab1: "Região, Idioma & Dossiê Regional",
      wiz_tab2: "Mapas Regionais Completos (Multi-País)",
      wiz_tab3: "Ferramentas Gerais, IA & Manuais",
      wiz_s2_banner_title: "✓ Mapa Completo da Sua Região Pré-Selecionado por Padrão:",
      wiz_s2_banner_body: "O mapa completo de ruas e bairros da sua região principal já está marcado por natureza. Marque também outras regiões (ex.: Estados Unidos, estados dos EUA, Brasil, Espanha, Reino Unido) se desejar baixá-las.",
      wiz_s3_banner_title: "✓ Ferramentas Gerais, IA e Manuais Padrão Pré-Selecionados por Natureza:",
      wiz_s3_banner_body: "As 32 calculadoras, 36 manuais práticos, relevo 3D SRTM, enciclopédia de 486k artigos, guias médicos/off-grid e o modelo AEGIS-E4B vêm marcados por padrão.",
      wiz_step1: "Selecione o Seu País / Região Operacional Principal",
      wiz_step2: "Idioma Principal da Interface e Respostas da IA",
      wiz_step3: "Motor de IA Local Predefinido (Apple Silicon MLX Offline)",
      wiz_austere: "Modo Colapso de Infraestrutura (priorizar execução autónoma DIY quando socorro público e comércio estão indisponíveis)",
      wiz_cancel: "Saltar / Manter Padrão",
      wiz_apply: "✓ Concluir & Baixar Selecionados",
      h_health: "Saúde do Sistema, Updater, Memória Unificada & Integridade Ed25519",
      sub_health: "Atualizador integrado do programa e repositório com Release Notes fiéis, rollback em 1 clique, pacotes USB offline e telemetria.",
      btn_check_updates: "↻ Verificar Atualizações",
      btn_view_relnotes: "📋 Release Notes",
      lbl_updater_tag: "Atualizador do Repositório, Programa & Pacotes Offline USB",
      btn_apply_update: "⬆ Atualizar Agora",
      btn_rollback_update: "↩ Reverter Última Atualização",
      btn_usb_pack: "📦 Instalar Pacote Assinado Offline (.tar.gz)",
      lbl_upd_history: "📜 Ver Release Notes Instaladas, Commits do Git & Histórico de Atualizações",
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
    if (name === "library") {
      loadMegaLibraryStats();
      runLibrarySearch();
      loadUserUploadedDocs();
    }
    if (name === "calculators") loadAllCalculators();
    if (name === "maps") loadOfflineMap(true);
    if (name === "inventory") loadInventory();
    if (name === "plans") {
      loadDeploymentAndLanHub();
      loadPMR446();
      loadCommunity();
    }
    if (name === "health") loadHealth();
    if (name === "workbench") {
      loadFieldManuals();
      loadClinicalConditions();
      loadJournalNotes();
    }
    if (name === "packs") {
      loadPacksHub();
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
    renderCountryContextWidgets();
    loadEmergencyDashboard();
  });

  // =========================================================================
  // 0. Country-Agnostic Regional Setup Wizard & Top-Bar Switcher
  // =========================================================================
  function getCountryObj(code) {
    return (
      state.countriesCatalog.find((c) => c.code === code) ||
      state.activeCountryProfile || {
        code: code || "PT",
        flag: "🇵🇹",
        name_en: "Portugal",
        name_pt: "Portugal",
        power_grid_short: "230 V / 50 Hz",
        radio_short: "PMR446 (0.5 W)",
        emergency_primary: "112",
        agencies: {
          civil_protection: "ANEPC (Proteção Civil)",
          health: "DGS / INEM / SNS 24",
          food_safety: "ASAE / DGAV",
          telecom: "ANACOM",
        },
        map_view: { lat: 39.55, lon: -8.05, zoom: 6.6 },
        sample_prompts_en: [],
        sample_prompts_pt: [],
      }
    );
  }

  function renderCountryContextWidgets() {
    const isPt = state.lang.toLowerCase().startsWith("pt");
    const c = getCountryObj(state.country);
    const cname = isPt ? c.name_pt || c.name_en : c.name_en;
    const pillEl = $("region-pill-text");
    if (pillEl) {
      pillEl.textContent = `${c.flag} ${cname} · ${state.lang.toUpperCase()} · ${c.power_grid_short}`;
    }
    if ($("ask-jurisdiction") && $("ask-jurisdiction").value !== c.code) {
      $("ask-jurisdiction").value = c.code;
    }
    if ($("austere-mode-chk")) {
      $("austere-mode-chk").checked = Boolean(state.austereMode);
    }

    const strip = $("country-infra-strip");
    if (strip) {
      const ag = c.agencies || {};
      strip.innerHTML =
        `<div class="infra-tile"><div class="infra-tile-label">${isPt ? "País & Emergência" : "Active Country & Dispatch"}</div><div class="infra-tile-val">${escHtml(c.flag)} ${escHtml(cname)} · <span style="color:var(--red-bg)">${escHtml(c.emergency_primary)}</span></div></div>` +
        `<div class="infra-tile"><div class="infra-tile-label">${isPt ? "Rede Elétrica Local" : "Local Power Grid"}</div><div class="infra-tile-val">⚡ ${escHtml(c.power_grid_short)}</div></div>` +
        `<div class="infra-tile"><div class="infra-tile-label">${isPt ? "Rádio Isento de Licença" : "License-Exempt Radio"}</div><div class="infra-tile-val">📻 ${escHtml(c.radio_short)}</div></div>` +
        `<div class="infra-tile"><div class="infra-tile-label">${isPt ? "Equivalentes Institucionais" : "Local Authorities"}</div><div class="infra-tile-val" style="font-size:0.81rem">${escHtml((ag.civil_protection || "").split("(")[0].trim())} · ${escHtml((ag.telecom || "").split("(")[0].trim())}</div></div>`;
    }

    const chipsBox = $("ask-quick-chips");
    const prompts = isPt
      ? (c.sample_prompts_pt && c.sample_prompts_pt.length ? c.sample_prompts_pt : c.sample_prompts_en)
      : (c.sample_prompts_en && c.sample_prompts_en.length ? c.sample_prompts_en : c.sample_prompts_pt);
    if (chipsBox && prompts && prompts.length) {
      chipsBox.innerHTML = prompts
        .map(
          (p) =>
            `<button type="button" class="chip-btn" data-prompt="${escHtml(p.prompt)}">${escHtml(p.label)}</button>`
        )
        .join("");
      chipsBox.querySelectorAll(".chip-btn").forEach((chip) => {
        chip.addEventListener("click", () => {
          $("ask-query").value = chip.dataset.prompt || "";
          $("ask-query").focus();
        });
      });
    }
    if ($("ask-query") && prompts && prompts[0]) {
      $("ask-query").placeholder = `${isPt ? "ex.:" : "e.g.,"} ${prompts[0].prompt}`;
    }
  }

  let wizardDraftCountry = "PT";

  function renderDossierHtml(dos, isPt) {
    if (!dos) return "";
    const contactsHtml = (dos.contacts || [])
      .map((c) => `<div><strong>${escHtml(c.number)}</strong> — ${escHtml(c.service)}</div>`)
      .join("");
    const hazardsHtml = (dos.priority_hazards || [])
      .slice(0, 4)
      .map((h) => `<li>${escHtml(h)}</li>`)
      .join("");
    const wpsHtml = (dos.waypoints || [])
      .slice(0, 4)
      .map((w) => `<span class="pill pill-muted" style="font-size:0.72rem">${escHtml(w.name.split("—")[0].trim())}</span>`)
      .join(" ");
    return (
      `<div class="dossier-grid">` +
      `<div class="dossier-tile"><div class="dossier-tile-title">🚨 ${isPt ? "Emergência & Antivenenos" : "Emergency & Poison Dispatch"}</div>${contactsHtml}</div>` +
      `<div class="dossier-tile"><div class="dossier-tile-title">⚡ ${isPt ? "Rede Elétrica & Norma" : "Power Grid & Wiring Code"}</div><div>${escHtml(dos.power_grid_detail)}</div></div>` +
      `<div class="dossier-tile"><div class="dossier-tile-title">📻 ${isPt ? "Escuta Rádio & LoRa Sem Licença" : "License-Exempt Radio & LoRa"}</div><div>${escHtml(dos.radio_watch)}</div></div>` +
      `<div class="dossier-tile"><div class="dossier-tile-title">⚠️ ${isPt ? "Riscos Regionais Prioritários" : "Priority Regional Hazards"}</div><ul style="margin:2px 0 0 0;padding-left:16px">${hazardsHtml}</ul></div>` +
      `<div class="dossier-tile"><div class="dossier-tile-title">🧪 ${isPt ? "Padrão Local de Lixívia/Cloro" : "Local Bleach Standard"}</div><div>${escHtml(dos.bleach_standard)}</div></div>` +
      `<div class="dossier-tile"><div class="dossier-tile-title">🌱 ${isPt ? "Clima, Culturas & Waypoints" : "Climate, Staples & Waypoints"}</div><div><strong>${isPt ? "Culturas:" : "Crops:"}</strong> ${escHtml(dos.crop_staples)}</div><div style="margin-top:4px">${wpsHtml}</div></div>` +
      `</div>`
    );
  }

  function seedDefaultCheckedPacks(catalog, targetCountry) {
    if (!catalog) return;
    (catalog.general_packs || []).forEach((p) => {
      if (p.default_checked || p.installed) {
        state.checkedGeneralPacks.add(p.pack_id);
      }
    });
    (catalog.regional_packs || []).forEach((p) => {
      if (p.default_for_active_country || p.installed || (p.countries || []).includes(targetCountry) && p.default_checked) {
        state.checkedRegionalPacks.add(p.pack_id);
      }
    });
    state.packsDefaultsSeededForCountry = targetCountry;
  }

  async function fetchPacksCatalog(countryCode, langCode) {
    const cc = countryCode || state.country || "PT";
    const lc = langCode || state.lang || "pt-PT";
    const resp = await fetch(`/api/packs/catalog?country=${encodeURIComponent(cc)}&lang=${encodeURIComponent(lc)}`);
    if (!resp.ok) return null;
    const cat = await resp.json();
    state.packsCatalog = cat;
    seedDefaultCheckedPacks(cat, cc);
    return cat;
  }

  function updateWizardSelectionSummary() {
    const sumEl = $("wiz-selection-summary");
    if (!sumEl || !state.packsCatalog) return;
    const isPt = (($("wizard-lang-select") && $("wizard-lang-select").value) || state.lang).toLowerCase().startsWith("pt");
    const allItems = [...(state.packsCatalog.regional_packs || []), ...(state.packsCatalog.general_packs || [])];
    let installedSel = 0;
    let toDownloadSel = 0;
    let dlMb = 0;
    allItems.forEach((p) => {
      const checked = p.section === "regional" ? state.checkedRegionalPacks.has(p.pack_id) : state.checkedGeneralPacks.has(p.pack_id);
      if (!checked) return;
      if (p.installed) installedSel += 1;
      else {
        toDownloadSel += 1;
        dlMb += Number(p.est_size_mb || 0);
      }
    });
    sumEl.textContent = isPt
      ? `Selecionados: ${installedSel} já instalados ✓ · ${toDownloadSel} para baixar (~${Math.round(dlMb)} MB)`
      : `Selected: ${installedSel} already installed ✓ · ${toDownloadSel} to download (~${Math.round(dlMb)} MB)`;
  }

  function renderPackCardHtml(p, isChecked, isPt, compactMode) {
    const job = p.job;
    const isRunning = job && (job.status === "queued" || job.status === "downloading");
    const sizeLabel = p.installed && p.actual_size_mb > 0
      ? `${p.actual_size_mb} MB`
      : `~${p.est_size_mb} MB`;
    const installedBadge = p.installed
      ? `<span class="pill pill-installed">✓ ${isPt ? "INSTALADO" : "INSTALLED"} (${escHtml(sizeLabel)})</span>`
      : `<span class="pill pill-muted">${escHtml(sizeLabel)}</span>`;
    const defBadge = p.default_checked
      ? `<span class="pill pill-default-rec">★ ${isPt ? "PADRÃO" : "DEFAULT"}</span>`
      : "";
    const zoomBadge = p.max_zoom
      ? `<span class="pill pill-muted">Zoom 0–${escHtml(p.max_zoom)}</span>`
      : "";

    let progressHtml = "";
    if (isRunning) {
      progressHtml =
        `<div>` +
        `<div style="display:flex;justify-content:space-between;font-size:0.76rem;font-weight:700;color:var(--accent)">` +
        `<span>⬇ ${escHtml(job.detail_msg || "Downloading...")}</span><span>${escHtml(job.progress_pct)}%</span>` +
        `</div>` +
        `<div class="pack-progress-track"><div class="pack-progress-fill" style="width:${Math.max(4, Number(job.progress_pct || 4))}%"></div></div>` +
        `</div>`;
    } else if (job && job.status === "failed") {
      progressHtml = `<div style="font-size:0.76rem;color:var(--red-bg)">⚠️ ${escHtml(job.detail_msg || job.error || "Download failed")}</div>`;
    }

    let actionsHtml = "";
    if (!compactMode) {
      const openMapBtn = p.installed && p.kind === "pmtiles_map" && p.center
        ? `<button type="button" class="btn btn-secondary btn-sm pack-fly-map-btn" data-lat="${p.center[0]}" data-lon="${p.center[1]}" data-zoom="${p.center[2] || 13.8}">🗺️ ${isPt ? "Ver Ruas no Mapa →" : "Open Street Map →"}</button>`
        : "";
      const dlSingleBtn = !p.installed && !isRunning
        ? `<button type="button" class="btn btn-sm pack-dl-one-btn" data-packid="${escHtml(p.pack_id)}">⬇ ${isPt ? "Baixar Agora" : "Download Now"}</button>`
        : "";
      const delBtn = p.deletable && !isRunning
        ? `<button type="button" class="btn btn-secondary btn-sm pack-del-btn" data-packid="${escHtml(p.pack_id)}" title="${isPt ? "Remover arquivo local" : "Remove local file"}">🗑</button>`
        : "";
      if (openMapBtn || dlSingleBtn || delBtn) {
        actionsHtml = `<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:2px">${dlSingleBtn}${openMapBtn}${delBtn}</div>`;
      }
    }

    return (
      `<div class="pack-card ${isChecked ? "pack-checked" : ""} ${p.installed ? "pack-installed" : ""}" data-packcard="${escHtml(p.pack_id)}">` +
      `<div>` +
      `<div class="pack-card-header">` +
      `<label style="margin:0;display:flex;align-items:flex-start;gap:8px;cursor:pointer;flex:1">` +
      `<input type="checkbox" class="pack-sel-chk" data-packid="${escHtml(p.pack_id)}" data-packsec="${escHtml(p.section)}" ${isChecked ? "checked" : ""} style="width:auto;margin-top:3px" />` +
      `<span class="pack-card-title">${escHtml(p.flag)} ${escHtml(p.title)}</span>` +
      `</label>` +
      `</div>` +
      `<div class="pack-badges-row" style="margin:6px 0">${installedBadge}${defBadge}${zoomBadge}</div>` +
      `<div class="pack-card-desc">${escHtml(p.description)}</div>` +
      `</div>` +
      `${progressHtml}${actionsHtml}` +
      `</div>`
    );
  }

  function bindPackCardEvents(container, onToggleCallback) {
    if (!container) return;
    container.querySelectorAll(".pack-sel-chk").forEach((chk) => {
      chk.addEventListener("change", () => {
        const pid = chk.dataset.packid;
        const sec = chk.dataset.packsec;
        const setObj = sec === "regional" ? state.checkedRegionalPacks : state.checkedGeneralPacks;
        if (chk.checked) setObj.add(pid);
        else setObj.delete(pid);
        const card = chk.closest(".pack-card");
        if (card) card.classList.toggle("pack-checked", chk.checked);
        updateWizardSelectionSummary();
        if (onToggleCallback) onToggleCallback();
      });
    });
    container.querySelectorAll(".pack-dl-one-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        await triggerPacksDownload([btn.dataset.packid]);
      });
    });
    container.querySelectorAll(".pack-fly-map-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const la = parseFloat(btn.dataset.lat);
        const lo = parseFloat(btn.dataset.lon);
        const zm = parseFloat(btn.dataset.zoom || "14.0");
        showSection("maps");
        setTimeout(() => flyGisTo(la, lo, zm, "streets_topo"), 80);
      });
    });
    container.querySelectorAll(".pack-del-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const pid = btn.dataset.packid;
        await fetch(`/api/packs/${encodeURIComponent(pid)}`, { method: "DELETE" });
        await loadPacksHub();
      });
    });
  }

  function renderWizardPacksLists() {
    if (!state.packsCatalog) return;
    const wLang = ($("wizard-lang-select") ? $("wizard-lang-select").value : state.lang) || "pt-PT";
    const isPt = wLang.toLowerCase().startsWith("pt");

    const regBox = $("wizard-regional-packs-list");
    if (regBox) {
      const regItems = (state.packsCatalog.regional_packs || []).filter((p) => {
        if (state.wizRegionFilter === "ALL") return true;
        if (state.wizRegionFilter === "RECOMMENDED") {
          return p.default_for_active_country || p.installed || state.checkedRegionalPacks.has(p.pack_id) || (p.countries || []).includes(wizardDraftCountry) || (p.countries || []).includes("US");
        }
        return p.region_group === state.wizRegionFilter;
      });
      regBox.innerHTML = regItems
        .map((p) => renderPackCardHtml(p, state.checkedRegionalPacks.has(p.pack_id), isPt, true))
        .join("");
      bindPackCardEvents(regBox);
    }

    const genBox = $("wizard-general-packs-list");
    if (genBox) {
      genBox.innerHTML = (state.packsCatalog.general_packs || [])
        .map((p) => renderPackCardHtml(p, state.checkedGeneralPacks.has(p.pack_id), isPt, true))
        .join("");
      bindPackCardEvents(genBox);
    }
    updateWizardSelectionSummary();
  }

  function setWizardStep(stepNum) {
    state.wizStep = Math.max(1, Math.min(3, Number(stepNum) || 1));
    [1, 2, 3].forEach((n) => {
      if ($("wiz-pane-" + n)) $("wiz-pane-" + n).style.display = n === state.wizStep ? "block" : "none";
      if ($("wiz-tab-" + n)) $("wiz-tab-" + n).classList.toggle("active", n === state.wizStep);
    });
    if ($("wiz-prev-step-btn")) $("wiz-prev-step-btn").style.display = state.wizStep > 1 ? "inline-flex" : "none";
    const isPt = (($("wizard-lang-select") && $("wizard-lang-select").value) || state.lang).toLowerCase().startsWith("pt");
    if ($("wiz-next-step-btn")) {
      if (state.wizStep === 3) {
        $("wiz-next-step-btn").style.display = "none";
      } else {
        $("wiz-next-step-btn").style.display = "inline-flex";
        $("wiz-next-step-btn").textContent =
          state.wizStep === 1
            ? isPt ? "Seguinte: Mapas Regionais →" : "Next: Regional Maps →"
            : isPt ? "Seguinte: Ferramentas Gerais →" : "Next: General Tools →";
      }
    }
    renderWizardPacksLists();
  }

  async function refreshWizardForCountryAndLang() {
    const wLang = ($("wizard-lang-select") ? $("wizard-lang-select").value : state.lang) || "pt-PT";
    const isPt = wLang.toLowerCase().startsWith("pt");
    const cat = await fetchPacksCatalog(wizardDraftCountry, wLang);
    if (cat && $("wizard-regional-dossier-box")) {
      $("wizard-regional-dossier-box").innerHTML =
        `<div style="font-weight:800;font-size:0.84rem;margin-bottom:8px;color:var(--accent)">` +
        `🎁 ${isPt ? "O que você recebe automaticamente para " + escHtml(cat.regional_dossier.country_name) + ":" : "What you automatically receive for " + escHtml(cat.regional_dossier.country_name) + ":"}</div>` +
        renderDossierHtml(cat.regional_dossier, isPt);
    }
    renderWizardPacksLists();
  }

  function renderWizardCountryCards() {
    const grid = $("wizard-country-grid");
    if (!grid) return;
    const isPt = ($("wizard-lang-select") ? $("wizard-lang-select").value : state.lang).toLowerCase().startsWith("pt");
    grid.innerHTML = state.countriesCatalog
      .map((c) => {
        const sel = c.code === wizardDraftCountry ? "selected" : "";
        const cname = isPt ? c.name_pt : c.name_en;
        return (
          `<button type="button" class="country-card ${sel}" data-ccode="${escHtml(c.code)}">` +
          `<div class="country-card-title"><span>${escHtml(c.flag)}</span> <span>${escHtml(cname)}</span></div>` +
          `<div class="country-card-sub">🚨 ${escHtml(c.emergency_primary)} · ⚡ ${escHtml(c.power_grid_short)}<br/>📻 ${escHtml(c.radio_short)}</div>` +
          `</button>`
        );
      })
      .join("");

    const cur = getCountryObj(wizardDraftCountry);
    const ag = cur.agencies || {};
    const prev = $("wizard-country-preview");
    if (prev) {
      prev.innerHTML = isPt
        ? `<strong>${escHtml(cur.flag)} ${escHtml(cur.name_pt)} — Ponte de Localização Ativa:</strong> Manuais internacionais (FEMA, USDA, OSHA, FM/TM) serão adaptados para o seu idioma com referências locais: <strong>Proteção Civil:</strong> ${escHtml(ag.civil_protection || "")} · <strong>Saúde:</strong> ${escHtml(ag.health || "")} · <strong>Segurança Alimentar:</strong> ${escHtml(ag.food_safety || "")} · <strong>Telecom:</strong> ${escHtml(ag.telecom || "")}.`
        : `<strong>${escHtml(cur.flag)} ${escHtml(cur.name_en)} — Localization Bridge Active:</strong> International technical manuals are automatically adapted to ${escHtml(cur.name_en)} context: <strong>Civil Protection:</strong> ${escHtml(ag.civil_protection || "")} · <strong>Health:</strong> ${escHtml(ag.health || "")} · <strong>Food Safety:</strong> ${escHtml(ag.food_safety || "")} · <strong>Spectrum:</strong> ${escHtml(ag.telecom || "")}.`;
    }

    grid.querySelectorAll(".country-card").forEach((card) => {
      card.addEventListener("click", () => {
        wizardDraftCountry = card.dataset.ccode;
        const picked = getCountryObj(wizardDraftCountry);
        if (picked && picked.default_language && $("wizard-lang-select")) {
          $("wizard-lang-select").value = picked.default_language;
        }
        renderWizardCountryCards();
        refreshWizardForCountryAndLang();
      });
    });
  }

  async function openSetupWizard() {
    wizardDraftCountry = state.country || "PT";
    if ($("wizard-lang-select")) $("wizard-lang-select").value = state.lang || "pt-PT";
    if ($("wizard-model-select")) $("wizard-model-select").value = state.defaultModelId || "aegis-e4b-mlx-4bit";
    if ($("wizard-austere-chk")) $("wizard-austere-chk").checked = Boolean(state.austereMode);
    renderWizardCountryCards();
    setWizardStep(1);
    if ($("setup-wizard-modal")) $("setup-wizard-modal").style.display = "flex";
    await refreshWizardForCountryAndLang();
  }

  function closeSetupWizard() {
    if ($("setup-wizard-modal")) $("setup-wizard-modal").style.display = "none";
  }

  async function skipSetupWizard() {
    try {
      localStorage.setItem("aegis_setup_v7", JSON.stringify({ skipped: true, country: state.country, lang: state.lang }));
    } catch (_e) {}
    fetch("/api/settings/profile", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        country: state.country || "PT",
        language: state.lang || "en",
        default_model_id: state.defaultModelId || "",
        austere_mode: Boolean(state.austereMode),
        setup_completed: true,
      }),
    }).catch(() => {});
    state.setupCompleted = true;
    closeSetupWizard();
  }

  if ($("open-setup-wizard-btn")) $("open-setup-wizard-btn").addEventListener("click", openSetupWizard);
  if ($("emerg-open-setup-btn")) $("emerg-open-setup-btn").addEventListener("click", openSetupWizard);
  if ($("packs-reopen-onboarding-btn")) $("packs-reopen-onboarding-btn").addEventListener("click", openSetupWizard);
  if ($("close-setup-wizard-btn")) $("close-setup-wizard-btn").addEventListener("click", skipSetupWizard);
  if ($("skip-setup-wizard-btn")) $("skip-setup-wizard-btn").addEventListener("click", skipSetupWizard);
  if ($("cancel-setup-wizard-btn")) $("cancel-setup-wizard-btn").addEventListener("click", skipSetupWizard);
  if ($("wizard-lang-select")) {
    $("wizard-lang-select").addEventListener("change", () => {
      renderWizardCountryCards();
      refreshWizardForCountryAndLang();
    });
  }
  [1, 2, 3].forEach((n) => {
    if ($("wiz-tab-" + n)) $("wiz-tab-" + n).addEventListener("click", () => setWizardStep(n));
  });
  if ($("wiz-prev-step-btn")) $("wiz-prev-step-btn").addEventListener("click", () => setWizardStep(state.wizStep - 1));
  if ($("wiz-next-step-btn")) $("wiz-next-step-btn").addEventListener("click", () => setWizardStep(state.wizStep + 1));

  if ($("wiz-map-region-filter")) {
    $("wiz-map-region-filter").querySelectorAll(".chip-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        $("wiz-map-region-filter").querySelectorAll(".chip-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.wizRegionFilter = btn.dataset.wrgroup || "ALL";
        renderWizardPacksLists();
      });
    });
  }

  if ($("topbar-packs-btn")) $("topbar-packs-btn").addEventListener("click", () => showSection("packs"));
  if ($("topbar-lan-setup-btn")) $("topbar-lan-setup-btn").addEventListener("click", () => showSection("plans"));
  if ($("health-open-lan-setup-btn")) $("health-open-lan-setup-btn").addEventListener("click", () => showSection("plans"));
  if ($("global-pack-dl-pill")) $("global-pack-dl-pill").addEventListener("click", () => showSection("packs"));
  if ($("maps-open-packs-btn")) $("maps-open-packs-btn").addEventListener("click", () => showSection("packs"));

  async function triggerPacksDownload(packIds) {
    if (!packIds || !packIds.length) return;
    const resp = await fetch("/api/packs/download", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pack_ids: packIds, skip_installed: true }),
    });
    if (resp.ok) {
      startPackJobsPoller();
      if ($("sec-packs") && $("sec-packs").classList.contains("active")) {
        await loadPacksHub();
      }
    }
  }

  function startPackJobsPoller() {
    if (state.jobsPollTimer) return;
    const pollFn = async () => {
      try {
        const resp = await fetch("/api/packs/jobs");
        if (!resp.ok) return;
        const data = await resp.json();
        const jobs = data.jobs || [];
        const active = jobs.filter((j) => j.status === "queued" || j.status === "downloading");
        const pill = $("global-pack-dl-pill");
        if (pill) {
          if (active.length) {
            const avg = Math.round(active.reduce((a, b) => a + Number(b.progress_pct || 0), 0) / active.length);
            pill.style.display = "inline-flex";
            pill.textContent = `⬇ ${active.length} Pack${active.length > 1 ? "s" : ""} (${avg}%)`;
          } else {
            pill.style.display = "none";
          }
        }
        if ($("sec-packs") && $("sec-packs").classList.contains("active")) {
          await loadPacksHub();
        }
        if (!active.length) {
          clearInterval(state.jobsPollTimer);
          state.jobsPollTimer = null;
          renderInstalledStreetMapsStrip();
          if (gis.mlMap) {
            const src = gis.mlMap.getSource("protomaps_osm");
            if (src && typeof src.setTiles === "function") {
              src.setTiles([`${window.location.origin}/api/maps/vector-tiles/{z}/{x}/{y}.pbf`]);
            }
          }
        }
      } catch (_e) {}
    };
    pollFn();
    state.jobsPollTimer = setInterval(pollFn, 1600);
  }

  async function loadPacksHub() {
    const isPt = state.lang.toLowerCase().startsWith("pt");
    const cat = await fetchPacksCatalog(state.country, state.lang);
    if (!cat) return;

    const kpiBar = $("packs-kpi-bar");
    if (kpiBar) {
      kpiBar.innerHTML =
        `<div class="kpi-tile"><div class="kpi-label">${isPt ? "Região Operacional Ativa" : "Active Operational Region"}</div><div class="kpi-val">${escHtml(cat.regional_dossier.flag)} ${escHtml(cat.regional_dossier.country_name)}</div></div>` +
        `<div class="kpi-tile"><div class="kpi-label">${isPt ? "Mapas Completos Instalados" : "Installed Street Map Packs"}</div><div class="kpi-val">${cat.summary.installed_regional_maps} / ${cat.summary.total_regional_maps}</div></div>` +
        `<div class="kpi-tile"><div class="kpi-label">${isPt ? "Ferramentas & IA Instaladas" : "Installed General Packs"}</div><div class="kpi-val">${cat.summary.installed_general_packs} / ${cat.summary.total_general_packs}</div></div>` +
        `<div class="kpi-tile"><div class="kpi-label">${isPt ? "Espaço Livre no SSD" : "Available SSD Storage"}</div><div class="kpi-val">${escHtml(cat.disk_free_gb)} GiB</div></div>`;
    }

    // Active download jobs box
    try {
      const jResp = await fetch("/api/packs/jobs");
      if (jResp.ok) {
        const jData = await jResp.json();
        const jobs = (jData.jobs || []).slice(0, 6);
        const activeJobs = jobs.filter((j) => j.status === "queued" || j.status === "downloading");
        const jBox = $("packs-active-jobs-box");
        if (jBox) {
          if (activeJobs.length) {
            jBox.style.display = "block";
            jBox.innerHTML =
              `<strong>⬇ ${isPt ? "Transferências Offline em Segundo Plano" : "Active Background Provisioning Jobs"} (${activeJobs.length}):</strong>` +
              activeJobs
                .map(
                  (j) =>
                    `<div style="margin-top:8px">` +
                    `<div style="display:flex;justify-content:space-between;font-size:0.82rem;font-weight:700"><span>${escHtml(j.title)}</span><span>${escHtml(j.progress_pct)}%</span></div>` +
                    `<div style="font-size:0.76rem;color:var(--muted)">${escHtml(j.detail_msg)}</div>` +
                    `<div class="pack-progress-track"><div class="pack-progress-fill" style="width:${Math.max(4, Number(j.progress_pct || 4))}%"></div></div>` +
                    `</div>`
                )
                .join("");
          } else {
            jBox.style.display = "none";
          }
        }
      }
    } catch (_e) {}

    // Populate Dossier Country Picker
    const dosSel = $("packs-dossier-country-sel");
    if (dosSel && state.countriesCatalog.length) {
      if (!state.dossierInspectCountry) state.dossierInspectCountry = state.country || "PT";
      dosSel.innerHTML = state.countriesCatalog
        .map(
          (c) =>
            `<option value="${escHtml(c.code)}" ${c.code === state.dossierInspectCountry ? "selected" : ""}>${escHtml(c.flag)} ${escHtml(isPt ? c.name_pt : c.name_en)}</option>`
        )
        .join("");
    }
    let dosToRender = cat.regional_dossier;
    if (state.dossierInspectCountry && state.dossierInspectCountry !== cat.active_country) {
      const dr = await fetch(`/api/packs/regional-dossier?country=${encodeURIComponent(state.dossierInspectCountry)}&lang=${encodeURIComponent(state.lang)}`);
      if (dr.ok) dosToRender = await dr.json();
    }
    if ($("packs-dossier-heading") && dosToRender) {
      $("packs-dossier-heading").textContent = `${dosToRender.flag} ${dosToRender.country_name} — ${isPt ? "Dossiê Regional de Emergência, Rede, Rádio e Agronomia" : "Regional Emergency, Grid, Radio & Agronomy Briefing"}`;
    }
    if ($("packs-dossier-body") && dosToRender) {
      $("packs-dossier-body").innerHTML = renderDossierHtml(dosToRender, isPt);
    }

    // Regional Street Map Cards
    const regGrid = $("packs-regional-grid");
    if (regGrid) {
      const filteredReg = (cat.regional_packs || []).filter((p) => {
        if (state.hubRegionFilter === "ALL") return true;
        if (state.hubRegionFilter === "INSTALLED") return p.installed;
        return p.region_group === state.hubRegionFilter;
      });
      regGrid.innerHTML = filteredReg
        .map((p) => renderPackCardHtml(p, state.checkedRegionalPacks.has(p.pack_id), isPt, false))
        .join("");
      bindPackCardEvents(regGrid);
    }

    // General Tools / AI / Manuals Cards
    const genGrid = $("packs-general-grid");
    if (genGrid) {
      genGrid.innerHTML = (cat.general_packs || [])
        .map((p) => renderPackCardHtml(p, state.checkedGeneralPacks.has(p.pack_id), isPt, false))
        .join("");
      bindPackCardEvents(genGrid);
    }
  }

  if ($("packs-section-tabs")) {
    $("packs-section-tabs").querySelectorAll(".chip-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        $("packs-section-tabs").querySelectorAll(".chip-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const tab = btn.dataset.packtab || "all";
        state.hubPackTab = tab;
        document.querySelectorAll("#sec-packs .packs-panel").forEach((pnl) => {
          pnl.style.display = tab === "all" || pnl.dataset.packpanel === tab ? "block" : "none";
        });
      });
    });
  }

  if ($("packs-region-filter-bar")) {
    $("packs-region-filter-bar").querySelectorAll(".chip-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        $("packs-region-filter-bar").querySelectorAll(".chip-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.hubRegionFilter = btn.dataset.rgroup || "ALL";
        loadPacksHub();
      });
    });
  }

  if ($("packs-dossier-country-sel")) {
    $("packs-dossier-country-sel").addEventListener("change", (ev) => {
      state.dossierInspectCountry = ev.target.value;
      loadPacksHub();
    });
  }

  if ($("packs-activate-country-btn")) {
    $("packs-activate-country-btn").addEventListener("click", async () => {
      const chosen = ($("packs-dossier-country-sel") && $("packs-dossier-country-sel").value) || state.country;
      const resp = await fetch("/api/settings/profile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          country: chosen,
          language: state.lang || "pt-PT",
          default_model_id: state.defaultModelId || "",
          austere_mode: Boolean(state.austereMode),
          setup_completed: true,
        }),
      });
      if (resp.ok) {
        const pd = await resp.json();
        state.country = pd.country;
        state.activeCountryProfile = pd.country_profile;
        state.dossierInspectCountry = pd.country;
        renderCountryContextWidgets();
        await loadEmergencyDashboard();
        await loadPacksHub();
      }
    });
  }

  if ($("packs-refresh-btn")) $("packs-refresh-btn").addEventListener("click", loadPacksHub);
  if ($("packs-dl-checked-maps-btn")) {
    $("packs-dl-checked-maps-btn").addEventListener("click", () => {
      triggerPacksDownload(Array.from(state.checkedRegionalPacks));
    });
  }
  if ($("packs-dl-checked-general-btn")) {
    $("packs-dl-checked-general-btn").addEventListener("click", () => {
      triggerPacksDownload(Array.from(state.checkedGeneralPacks));
    });
  }
  if ($("packs-download-defaults-btn")) {
    $("packs-download-defaults-btn").addEventListener("click", async () => {
      const cat = state.packsCatalog || (await fetchPacksCatalog(state.country, state.lang));
      if (!cat) return;
      const defIds = [
        ...(cat.regional_packs || []).filter((p) => p.default_checked && !p.installed).map((p) => p.pack_id),
        ...(cat.general_packs || []).filter((p) => p.default_checked && !p.installed).map((p) => p.pack_id),
      ];
      const merged = Array.from(new Set([...defIds, ...state.checkedRegionalPacks, ...state.checkedGeneralPacks]));
      await triggerPacksDownload(merged);
    });
  }

  if ($("custom-city-presets")) {
    $("custom-city-presets").querySelectorAll(".chip-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        if ($("cust-map-name")) $("cust-map-name").value = btn.dataset.cname || "";
        if ($("cust-map-lat")) $("cust-map-lat").value = btn.dataset.lat || "";
        if ($("cust-map-lon")) $("cust-map-lon").value = btn.dataset.lon || "";
        if ($("cust-map-rad")) $("cust-map-rad").value = btn.dataset.rad || "35";
      });
    });
  }

  if ($("cust-map-dl-btn")) {
    $("cust-map-dl-btn").addEventListener("click", async () => {
      const nm = ($("cust-map-name") && $("cust-map-name").value.trim()) || "Custom Metro";
      const la = parseFloat($("cust-map-lat").value);
      const lo = parseFloat($("cust-map-lon").value);
      const rad = parseFloat($("cust-map-rad").value || "35");
      if (Number.isNaN(la) || Number.isNaN(lo)) return;
      if ($("cust-map-msg")) $("cust-map-msg").textContent = "Starting custom street-map extraction...";
      const resp = await fetch("/api/packs/custom-map", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: nm,
          lat: la,
          lon: lo,
          radius_km: rad,
          max_zoom: 15,
          country: state.country || "INTL",
        }),
      });
      if (resp.ok) {
        const d = await resp.json();
        if ($("cust-map-msg")) {
          $("cust-map-msg").textContent = `✓ Queued ${d.pack.target_filename} — downloading streets, bairros & buildings in background...`;
        }
        startPackJobsPoller();
        await loadPacksHub();
      }
    });
  }

  if ($("save-setup-wizard-btn")) {
    $("save-setup-wizard-btn").addEventListener("click", async () => {
      const chosenCountry = wizardDraftCountry || "PT";
      const chosenLang = $("wizard-lang-select").value || "en";
      const chosenModel = $("wizard-model-select").value || "";
      const chosenAustere = $("wizard-austere-chk").checked;

      const resp = await fetch("/api/settings/profile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          country: chosenCountry,
          language: chosenLang,
          default_model_id: chosenModel,
          austere_mode: chosenAustere,
          setup_completed: true,
        }),
      });
      if (resp.ok) {
        const profData = await resp.json();
        state.country = profData.country;
        state.lang = profData.language;
        state.defaultModelId = profData.default_model_id || "";
        state.austereMode = profData.austere_mode;
        state.setupCompleted = true;
        state.activeCountryProfile = profData.country_profile;
        state.dossierInspectCountry = profData.country;
      } else {
        state.country = chosenCountry;
        state.lang = chosenLang;
        state.defaultModelId = chosenModel;
        state.austereMode = chosenAustere;
      }
      if ($("lang-select")) $("lang-select").value = state.lang;
      if ($("ask-model")) {
        $("ask-model").value = state.defaultModelId === "auto" ? "" : state.defaultModelId;
        if (state.defaultModelId && $("ask-profile")) {
          $("ask-profile").value = (state.defaultModelId === "auto" || state.defaultModelId.includes("e4b")) ? "ECONOMY" : "FULL";
        }
      }
      try {
        localStorage.setItem("aegis_setup_v7", JSON.stringify({ country: state.country, lang: state.lang, model: state.defaultModelId }));
      } catch (_e) {}

      // Trigger background downloads for any checked regional or general packs not yet installed!
      const selectedPackIds = Array.from(new Set([...state.checkedRegionalPacks, ...state.checkedGeneralPacks]));
      if (selectedPackIds.length) {
        triggerPacksDownload(selectedPackIds);
      }

      closeSetupWizard();
      applyLanguageChrome();
      renderCountryContextWidgets();
      await loadEmergencyDashboard();
      if (typeof flyGisToActiveCountry === "function") flyGisToActiveCountry();
    });
  }

  if ($("ask-jurisdiction")) {
    $("ask-jurisdiction").addEventListener("change", async (ev) => {
      state.country = ev.target.value;
      renderCountryContextWidgets();
      loadEmergencyDashboard();
      if (typeof flyGisToActiveCountry === "function") flyGisToActiveCountry();
    });
  }

  if ($("topbar-add-files-btn")) {
    $("topbar-add-files-btn").addEventListener("click", () => {
      showSection("library");
      const studio = $("pdf-upload-studio-card");
      if (studio) studio.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }
  if ($("ask-attach-pdf-btn")) {
    $("ask-attach-pdf-btn").addEventListener("click", () => {
      showSection("library");
      const studio = $("pdf-upload-studio-card");
      if (studio) studio.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  async function initRegionalProfile() {
    try {
      const [cResp, pResp] = await Promise.all([fetch("/api/settings/countries"), fetch("/api/settings/profile")]);
      if (cResp.ok) {
        const cd = await cResp.json();
        state.countriesCatalog = cd.countries || [];
      }
      if (pResp.ok) {
        const pd = await pResp.json();
        state.country = pd.country || "PT";
        state.activeCountryProfile = pd.country_profile || null;
        state.austereMode = pd.austere_mode !== false;
        state.defaultModelId = pd.default_model_id || "";
        state.setupCompleted = Boolean(pd.setup_completed);
        if (pd.setup_completed && pd.language) {
          state.lang = pd.language;
          if ($("lang-select")) $("lang-select").value = state.lang;
        }
        if (state.defaultModelId && $("ask-model")) {
          $("ask-model").value = state.defaultModelId === "auto" ? "" : state.defaultModelId;
          if ($("ask-profile")) {
            $("ask-profile").value = (state.defaultModelId === "auto" || state.defaultModelId.includes("e4b")) ? "ECONOMY" : "FULL";
          }
        }
      }
      const hBootResp = await fetch("/api/health").catch(() => null);
      if (hBootResp && hBootResp.ok) {
        const hBoot = await hBootResp.json();
        syncAskModelDropdownFromHealth(hBoot.models || []);
      }
    } catch (_e) {}
    applyLanguageChrome();
    renderCountryContextWidgets();
    await loadEmergencyDashboard();
    let localSeen = false;
    try {
      localSeen = Boolean(localStorage.getItem("aegis_setup_v7"));
    } catch (_e) {}
    if (!state.setupCompleted && !localSeen && !navigator.webdriver) {
      openSetupWizard();
    }
  }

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
    const lanShortcuts = [
      { kw: "lan rede dispositivo celular telemovel phone qr token 8421 host", label: "📱 Connect Phone / Other Computer to This AEGIS over LAN", tab: "lan_host" },
      { kw: "setup instalar novo outro computador windows linux macos macosx powershell ubuntu", label: "💻 Setup New AEGIS on Another Computer (Windows / Linux / macOS)", tab: "new_pc" },
      { kw: "migrar migracao migrate clonar clone usb exfat backup copiar exportar", label: "💾 Migrate / Clone AEGIS & Personal Vault to Another Computer", tab: "migrate" },
      { kw: "nova lan sem internet hotspot ethernet cabo router 12v static ip", label: "🔌 Create a Zero-Internet LAN From Scratch (Windows / Linux / macOS)", tab: "new_lan" },
    ];
    lanShortcuts.forEach((sc) => {
      if (sc.kw.includes(q) || sc.label.toLowerCase().includes(q)) {
        hits.push({
          badge: "LAN & SETUP",
          badgeCls: "pill-offline",
          label: sc.label,
          action: () => {
            showSection("plans");
            activateLanHubTab(sc.tab);
          },
        });
      }
    });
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
            <strong>${state.lang.toLowerCase().startsWith("pt") ? "PERIGO / CONDIÇÕES DE PARAGEM" : "DANGER / STOP CONDITIONS"}</strong>
            <ul style="margin:6px 0 0 0; padding-left:18px">${g.stop_conditions.map((s) => `<li>${escHtml(s)}</li>`).join("")}</ul>
          </div>
          <div style="margin-top:6px; font-size:0.80rem; color:var(--muted)">
            <strong>${escHtml(g.source_localized_label || "Verified Source")}:</strong> ${escHtml(g.source_country_note || "")}
            <span style="opacity:0.75">(${escHtml(g.source_citation)})</span>
          </div>
        </article>
      `
      )
      .join("");
  }

  async function loadEmergencyDashboard() {
    const resp = await fetch(
      `/api/emergency/guides?lang=${encodeURIComponent(state.lang)}&country=${encodeURIComponent(state.country || "PT")}`
    );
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

  function cleanScientificLatex(raw) {
    let s = String(raw || "");
    const subMap = { "0": "₀", "1": "₁", "2": "₂", "3": "₃", "4": "₄", "5": "₅", "6": "₆", "7": "₇", "8": "₈", "9": "₉" };
    s = s.replace(/\\text\{([^}]*)\}/g, "$1");
    s = s.replace(/\\mathrm\{([^}]*)\}/g, "$1");
    s = s.replace(/\\ge\b|\\geq\b/g, "≥");
    s = s.replace(/\\le\b|\\leq\b/g, "≤");
    s = s.replace(/\\pm\b/g, "±");
    s = s.replace(/\\times\b/g, "×");
    s = s.replace(/\\approx\b/g, "≈");
    s = s.replace(/\\rightarrow\b|\\to\b/g, "→");
    s = s.replace(/\^\\circ\s*C\b|\^\{\\circ\}\s*C\b/g, "°C");
    s = s.replace(/\^\\circ\s*F\b|\^\{\\circ\}\s*F\b/g, "°F");
    s = s.replace(/\^\\circ/g, "°");
    s = s.replace(/_\{?([0-9])\}?/g, (_m, d) => subMap[d] || d);
    s = s.replace(/\$([^$\n]{1,60})\$/g, "$1");
    return s;
  }

  function fmtInlineRich(line) {
    let h = escHtml(cleanScientificLatex(line));
    h = h.replace(/`([^`]+)`/g, "<code>$1</code>");
    h = h.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    h = h.replace(/\[([A-Z][A-Z0-9\-]{4,}(?:\s*\|\s*[^\]]+)?)\]/g, '<span class="inline-doc-tag">[$1]</span>');
    return h;
  }

  function renderRichAegisAnswer(rawText) {
    const cleaned = cleanScientificLatex(rawText || "");
    const lines = cleaned.split(/\r?\n/);
    const out = [];
    let listType = null;

    function closeList() {
      if (listType) {
        out.push(`</${listType}>`);
        listType = null;
      }
    }

    for (let i = 0; i < lines.length; i++) {
      const trimmed = lines[i].trim();
      if (!trimmed) {
        closeList();
        continue;
      }
      if (/^\[(?:SAFETY|SEGURAN|HARD ABSTENTION|TOOL REJECTED|DEGRADED)/i.test(trimmed)) {
        closeList();
        out.push(`<div style="font-size:0.78rem;font-weight:700;color:var(--muted);margin-bottom:6px">${escHtml(trimmed)}</div>`);
        continue;
      }
      const headingCand = trimmed.replace(/^#{1,4}\s*/, "").replace(/^\*\*([^*]+)\*\*:?$/, "$1").replace(/:$/, "");
      if (
        /^(IMMEDIATE ACTION|A[ÇC][ÃA]O IMEDIATA|DANGER\s*\/\s*STOP CONDITIONS|PERIGO\s*\/\s*CONDI[ÇC][ÕO]ES DE PARAGEM|SEGURAN[ÇC]A\s*\/\s*CONDI[ÇC][ÕO]ES DE PARAGEM|REQUIRED RESOURCES|RECURSOS NECESS[ÁA]RIOS|VERIFIED PROCEDURE|PROCEDIMENTO VERIFICADO|CHECK THE RESULT|VERIFICAR O RESULTADO|IF UNSUCCESSFUL|SE FALHAR|VERIFIED SOURCES|FONTES VERIFICADAS|SOURCE|COMPUTED RESPONSE|COMPUTED ROUTINE CHECK.*)$/i.test(
          headingCand
        )
      ) {
        closeList();
        let cls = "";
        if (/DANGER|STOP|PERIGO|PARAGEM/i.test(headingCand)) cls = "sec-danger";
        else if (/IMMEDIATE|IMEDIATA/i.test(headingCand)) cls = "sec-action";
        else if (/PROCEDURE|PROCEDIMENTO/i.test(headingCand)) cls = "sec-proc";
        out.push(`<div class="rich-sec-heading ${cls}">${escHtml(headingCand)}</div>`);
        continue;
      }

      const ulMatch = trimmed.match(/^[-*•]\s+(.*)$/);
      if (ulMatch) {
        if (listType !== "ul") {
          closeList();
          listType = "ul";
          out.push("<ul>");
        }
        out.push(`<li>${fmtInlineRich(ulMatch[1])}</li>`);
        continue;
      }

      const olMatch = trimmed.match(/^(\d+)\.\s+(.*)$/);
      if (olMatch) {
        if (listType !== "ol") {
          closeList();
          listType = "ol";
          out.push("<ol>");
        }
        out.push(`<li>${fmtInlineRich(olMatch[2])}</li>`);
        continue;
      }

      closeList();
      out.push(`<p>${fmtInlineRich(trimmed)}</p>`);
    }
    closeList();
    return out.join("");
  }

  $("ask-submit-btn").addEventListener("click", async () => {
    const query = $("ask-query").value.trim();
    if (!query) return;
    $("ask-submit-btn").disabled = true;
    const loadBar = $("ask-loading-bar");
    const loadTimer = $("ask-loading-timer");
    const loadTxt = $("ask-loading-text");
    const tStart = performance.now();
    let timerId = null;
    if (loadBar) {
      const selMod = $("ask-model") && $("ask-model").value ? $("ask-model").value : $("ask-profile").value;
      if (loadTxt) {
        loadTxt.textContent = state.lang.toLowerCase().startsWith("pt")
          ? `A processar localmente (${selMod}) com triagem de segurança e evidência offline...`
          : `Running local air-gapped safety triage & ${selMod} synthesis...`;
      }
      loadBar.style.display = "flex";
      timerId = setInterval(() => {
        if (loadTimer) loadTimer.textContent = `${((performance.now() - tStart) / 1000).toFixed(1)}s`;
      }, 150);
    }
    try {
      const selectedModel = $("ask-model") ? ($("ask-model").value || null) : null;
      const selectedProfile = selectedModel && $("ask-profile").value === "REFERENCE" ? "FULL" : $("ask-profile").value;
      const activeJur = $("ask-jurisdiction").value || state.country || "PT";
      const resp = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query,
          profile: selectedProfile,
          model_id: selectedModel,
          jurisdiction: activeJur,
          user_role: $("ask-role").value,
          language: state.lang,
          austere_mode: $("austere-mode-chk") ? $("austere-mode-chk").checked : true,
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
      $("ask-output").innerHTML = renderRichAegisAnswer(data.answer_text);
      $("passage-highlight-box").style.display = "none";
      const passages = data.cited_passages || [];
      const primaryCards = (data.citations || [])
        .map((c, idx) => {
          const loc = c.localized || {};
          const badgeTitle = loc.display_badge || c.title || c.doc_id;
          const note = loc.country_adaptation_note || "";
          return (
            `<button type="button" class="citation-link citation-card-btn" data-doc="${escHtml(c.doc_id)}" data-idx="${idx}">` +
            `<span class="citation-card-title">🛡️ ${escHtml(badgeTitle)}</span>` +
            (note ? `<span class="citation-card-note">${escHtml(note)}</span>` : "") +
            `<span class="citation-card-ref">Tier 1–3 Primary · ${escHtml(c.doc_id)} · ${escHtml(c.section_or_page)}</span>` +
            `</button>`
          );
        })
        .join("");
      const encHits = data.zim_hits || [];
      const encCards = encHits
        .map((z, zIdx) => {
          const loc = z.localized || {};
          const note = loc.country_adaptation_note || "";
          return (
            `<button type="button" class="citation-card-btn ask-enc-card-btn" data-zidx="${zIdx}">` +
            `<span class="citation-card-title">📚 ${escHtml(z.title)}</span>` +
            (note ? `<span class="citation-card-note">${escHtml(note)}</span>` : "") +
            `<span class="citation-card-ref">${escHtml(z.archive)} · ${escHtml((z.license || "").slice(0, 56))}</span>` +
            `</button>`
          );
        })
        .join("");
      $("ask-citations").innerHTML = primaryCards + encCards;
      bindCitationButtons($("ask-citations"), passages);
      $("ask-citations").querySelectorAll(".ask-enc-card-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          const zh = encHits[parseInt(btn.dataset.zidx, 10)];
          if (zh && zh.ref_type && zh.source_id && zh.article_key) {
            openOfflineArticleReader(zh.ref_type, zh.source_id, zh.article_key);
          }
        });
      });
    } finally {
      if (timerId) clearInterval(timerId);
      if (loadBar) loadBar.style.display = "none";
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
    if (resp.status === 403) {
      $("mem-list").innerHTML =
        "<small style='color:var(--muted)'>🔒 Encrypted household vault is restricted to the local host session (hidden from LAN guests).</small>";
      return;
    }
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
    const resp = await fetch(
      `/api/library/source/${encodeURIComponent(docId)}?country=${encodeURIComponent(state.country || "PT")}&lang=${encodeURIComponent(state.lang)}`
    );
    const data = await resp.json();
    showSection("library");
    const modal = $("source-modal");
    modal.style.display = "block";
    const doc = data.document || data;
    const loc = doc.localized || {};
    $("source-modal-visual").innerHTML =
      (loc.display_badge
        ? `<div class="callout callout-action" style="margin:0 0 10px 0"><strong>🌍 ${escHtml(loc.display_badge)}:</strong> ${escHtml(loc.country_adaptation_note || "")}</div>`
        : "") +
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
  // 4. Mega Offline Encyclopedia, Technical Library & Multimodal Viewer
  // =========================================================================
  async function loadMegaLibraryStats() {
    try {
      const resp = await fetch("/api/library/mega/stats");
      if (!resp.ok) return;
      const st = await resp.json();
      state.megaStats = st;
      const isPt = state.lang.toLowerCase().startsWith("pt");
      const totalFmt = Number(st.total_searchable_articles || 0).toLocaleString();
      if ($("brand-subtitle")) {
        $("brand-subtitle").textContent = isPt
          ? `${totalFmt}+ Artigos & Manuais Offline · 50 Manuais de Engenharia & Setup · 35 Calculadoras`
          : `${totalFmt}+ Offline Articles & Guides · 50 Field Manuals · 35 Deterministic Tools`;
      }
      if ($("mega-total-count")) {
        $("mega-total-count").textContent = isPt
          ? `${totalFmt}+ Artigos, Manuais Técnicos & Guias de Reparação Offline`
          : `${totalFmt}+ Offline Articles, Textbooks, Manuals & Repair Guides`;
      }
      if ($("mega-tier-pills")) {
        $("mega-tier-pills").innerHTML =
          `<span class="pill pill-GREEN">🛡️ ${Number(st.tier1_3_verified_records || 0).toLocaleString()} Tier 1–3 Verified Records</span>` +
          `<span class="pill pill-offline">📦 ${Number(st.native_zim_archives_count || 0)} Kiwix ZIMs (${Number(st.native_zim_articles || 0).toLocaleString()} entries)</span>` +
          `<span class="pill pill-offline">⚡ ${Number(st.distilled_sqlite_articles || 0).toLocaleString()} Distilled FTS5 Guides</span>` +
          `<span class="pill pill-AMBER">✓ ${st.installed_pillars_count || 0}/${st.total_pillars_count || 14} Knowledge Pillars Active</span>`;
      }
      if ($("mega-pillars-table") && Array.isArray(st.pillars)) {
        const rows = st.pillars
          .map(
            (p) =>
              `<tr>` +
              `<td><strong>${escHtml(p.pillar)}</strong></td>` +
              `<td><span class="pill ${p.installed ? "pill-GREEN" : "pill-AMBER"}">${p.installed ? "INSTALLED OFFLINE" : "INDEXING..."}</span></td>` +
              `<td style="text-align:right;font-family:ui-monospace,monospace;font-weight:700">${Number(p.aegis_articles || 0).toLocaleString()}</td>` +
              `<td style="color:var(--muted);font-size:0.82rem">${escHtml(p.competitor_baseline)}</td>` +
              `</tr>`
          )
          .join("");
        $("mega-pillars-table").innerHTML =
          `<table class="data-table"><thead><tr><th>Knowledge Pillar</th><th>Local Status</th><th style="text-align:right">AEGIS Indexed Entries</th><th>Competitor Baseline (survival-llm)</th></tr></thead>` +
          `<tbody>${rows}</tbody></table>`;
      }
    } catch (_e) {}
  }

  if ($("refresh-mega-stats-btn")) {
    $("refresh-mega-stats-btn").addEventListener("click", () => {
      loadMegaLibraryStats();
      runLibrarySearch();
    });
  }

  async function openOfflineArticleReader(refType, sourceId, articleKey) {
    const modal = $("article-reader-modal");
    if (!modal) return;
    modal.style.display = "flex";
    $("article-reader-title").textContent = "Loading offline article...";
    $("article-reader-body").textContent = "";
    $("article-reader-loc-banner").style.display = "none";
    try {
      const url =
        `/api/library/mega/article?ref_type=${encodeURIComponent(refType)}` +
        `&source_id=${encodeURIComponent(sourceId)}` +
        `&article_key=${encodeURIComponent(articleKey)}` +
        `&country=${encodeURIComponent(state.country || "PT")}` +
        `&lang=${encodeURIComponent(state.lang || "en")}`;
      const resp = await fetch(url);
      if (!resp.ok) {
        $("article-reader-title").textContent = "Article unavailable";
        $("article-reader-body").textContent = "Could not load offline article from local storage.";
        return;
      }
      const art = await resp.json();
      state.activeReaderArticle = art;
      const tierCls = art.ref_type === "primary" || art.ref_type === "user" ? "pill-GREEN" : "pill-offline";
      $("article-reader-badges").innerHTML =
        `<span class="pill ${tierCls}">${escHtml(art.source_label)}</span>` +
        `<span class="pill pill-muted">${escHtml(art.authority_tier)}</span>`;
      $("article-reader-title").textContent = art.title || articleKey;
      const metaParts = [];
      if (art.author) metaParts.push(`Author / Attribution: ${art.author}`);
      if (art.license_notice) metaParts.push(`License: ${art.license_notice}`);
      if (art.url_or_section) metaParts.push(`Ref: ${art.url_or_section}`);
      $("article-reader-meta").textContent = metaParts.join(" · ");

      const loc = art.localized || {};
      if (loc.country_adaptation_note) {
        $("article-reader-loc-banner").style.display = "block";
        $("article-reader-loc-banner").textContent = `🌍 ${loc.country_adaptation_note}`;
      }
      $("article-reader-body").textContent = art.full_text || "";
    } catch (err) {
      $("article-reader-body").textContent = String(err);
    }
  }

  if ($("close-article-reader-btn")) {
    $("close-article-reader-btn").addEventListener("click", () => {
      $("article-reader-modal").style.display = "none";
    });
  }
  if ($("article-ask-ai-btn")) {
    $("article-ask-ai-btn").addEventListener("click", () => {
      const art = state.activeReaderArticle;
      $("article-reader-modal").style.display = "none";
      showSection("ask");
      if (art) {
        const isPt = state.lang.toLowerCase().startsWith("pt");
        $("ask-query").value = isPt
          ? `Com base em "${art.title}" (${art.source_label}), explique o procedimento prático passo a passo e os limites de segurança.`
          : `Regarding "${art.title}" (${art.source_label}), explain the actionable step-by-step procedure and safety precautions.`;
        $("ask-query").focus();
      }
    });
  }

  async function runLibrarySearch() {
    const q = $("lib-search-input") ? $("lib-search-input").value.trim() : "";
    const cat = state.libCategory || "all";
    const langF = $("lib-lang-filter") ? $("lib-lang-filter").value : "all";
    const resp = await fetch(
      `/api/library/mega/search?q=${encodeURIComponent(q)}&category=${encodeURIComponent(cat)}&language=${encodeURIComponent(langF)}&country=${encodeURIComponent(state.country || "PT")}&lang=${encodeURIComponent(state.lang || "en")}&limit=24`
    );
    const data = await resp.json();
    const results = data.results || [];
    const totalArticles = state.megaStats ? Number(state.megaStats.total_searchable_articles || 0).toLocaleString() : "Offline";
    if ($("lib-speed-badge")) {
      $("lib-speed-badge").textContent = q
        ? `⚡ Searched ${totalArticles}+ entries in ${data.elapsed_ms} ms`
        : `⚡ ${totalArticles}+ entries ready (${data.elapsed_ms} ms)`;
    }

    $("lib-results").innerHTML = results.length
      ? `<div style="font-size:0.84rem;color:var(--muted);margin-bottom:8px;font-weight:600">Showing ${results.length} offline result(s) in ${escHtml(data.elapsed_ms)} ms (Tier 1–3 safety rules always take precedence over Tier 4–7 encyclopedic sources):</div>` +
        results
          .map((item, idx) => {
            const isPrimary = item.ref_type === "primary" || item.ref_type === "user";
            const badgeCls = isPrimary ? "pill-GREEN" : item.category === "medical" ? "pill-AMBER" : "pill-offline";
            const loc = item.localized || {};
            const shortLic = (item.license_notice || "").split(" (http")[0].slice(0, 62);
            return `
          <div class="node-step">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;flex-wrap:wrap">
              <div style="flex:1;min-width:220px">
                <strong>${escHtml(item.title)}</strong>
                ${loc.country_adaptation_note ? `<div style="font-size:0.78rem;color:var(--muted);margin-top:2px">🌍 ${escHtml(loc.country_adaptation_note)}</div>` : ""}
              </div>
              <div style="display:flex;gap:5px;flex-wrap:wrap;align-items:center">
                <span class="pill ${badgeCls}">${escHtml(item.source_label)}</span>
                <span class="pill pill-muted">${escHtml((item.language || "en").toUpperCase())}</span>
                <span class="pill pill-muted">${escHtml(shortLic)}</span>
              </div>
            </div>
            <pre class="output" id="lib-body-${idx}" style="margin-top:8px;background:var(--surface)">${escHtml(item.snippet || "")}</pre>
            <div style="margin-top:8px;display:flex;gap:8px;flex-wrap:wrap;align-items:center">
              <button type="button" class="btn btn-secondary btn-sm lib-read-full-btn" data-idx="${idx}">📖 Read Full Offline Article</button>
              ${isPrimary ? `<button type="button" class="citation-link" style="margin:0" data-doc="${escHtml(item.source_id)}">🛡️ Provenance · ${escHtml(item.source_id)}</button>` : `<small style="color:var(--muted)">${escHtml(item.author ? `By ${item.author} · ` : "")}${escHtml(item.url_or_section || "")}</small>`}
            </div>
          </div>
        `;
          })
          .join("")
      : "<p style='color:var(--muted)'>No offline records matched that query/filter.</p>";

    $("lib-results").querySelectorAll(".lib-read-full-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const it = results[parseInt(btn.dataset.idx, 10)];
        if (it) openOfflineArticleReader(it.ref_type, it.source_id, it.article_key);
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
  if ($("lib-lang-filter")) {
    $("lib-lang-filter").addEventListener("change", runLibrarySearch);
  }
  if ($("lib-cat-pills")) {
    $("lib-cat-pills").querySelectorAll(".chip-btn").forEach((pill) => {
      pill.addEventListener("click", () => {
        $("lib-cat-pills").querySelectorAll(".chip-btn").forEach((p) => p.classList.remove("active"));
        pill.classList.add("active");
        state.libCategory = pill.dataset.libcat || "all";
        runLibrarySearch();
      });
    });
  }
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
    const useVlm = $("photo-vlm-chk") ? $("photo-vlm-chk").checked : false;
    const vlmPrompt = $("photo-vlm-prompt") ? $("photo-vlm-prompt").value.trim() : "";
    const out = $("photo-inspect-out");
    out.style.display = "block";
    if (useVlm) {
      out.innerHTML = `<strong>Running offline MedGemma 2 multimodal vision analysis on ${escHtml(f.name)}...</strong>`;
    }
    const fd = new FormData();
    fd.append("file", f);
    if (useVlm) {
      fd.append("use_vlm", "true");
      if (vlmPrompt) fd.append("prompt", vlmPrompt);
    }
    const resp = await fetch("/api/library/photo-inspect", { method: "POST", body: fd });
    const data = await resp.json();
    const vlmBlock = data.vlm_used
      ? `<div class="callout callout-info" style="margin:8px 0">` +
        `<strong>⚕️ Offline VLM (${escHtml(data.vlm_model_used || "MedGemma 2")} · ${escHtml(data.tokens_per_sec || 0)} tok/s):</strong>` +
        `<div style="margin-top:4px;white-space:pre-wrap">${escHtml(data.vlm_analysis || "")}</div>` +
        `</div>`
      : data.vlm_error
      ? `<p style="margin:6px 0;color:var(--red-bg)"><strong>Offline VLM Unavailable:</strong> ${escHtml(data.vlm_error)}</p>`
      : "";
    out.innerHTML =
      `<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px">` +
      `<strong>Photo Inspection: ${escHtml(data.filename || f.name)}</strong>` +
      `<span class="pill pill-AMBER">${escHtml(data.status)}</span>` +
      `</div>` +
      `<p style="margin:6px 0"><strong>Safety Notice (Law 10):</strong> ${escHtml(data.safety_notice)}</p>` +
      vlmBlock +
      `<small>Size: ${escHtml(data.size_bytes != null ? data.size_bytes : data.bytes)} bytes · SHA-256: <code>${escHtml((data.sha256 || "").slice(0, 20))}...</code></small>`;
  });

  function renderImportSummary(data) {
    const out = $("oem-import-out");
    out.style.display = "block";
    if (data.detail) {
      out.innerHTML = `<strong style="color:var(--red-bg)">Import Error:</strong> ${escHtml(data.detail)}`;
      return;
    }
    if (data.newly_indexed_count != null || data.synced_files != null) {
      const cnt = data.newly_indexed_count != null ? data.newly_indexed_count : data.synced_files;
      out.innerHTML = `<strong>✓ Watch-Folder Sync Complete:</strong> Indexed ${escHtml(cnt)} file(s) from <code>${escHtml(data.watch_folder || "~/AEGIS-M4-Files")}</code>.`;
      loadUserUploadedDocs();
      return;
    }
    if (data.imported_count != null) {
      const items = (data.imported || [])
        .map(
          (it) =>
            `<li><strong>${escHtml(it.title)}</strong> <span class="pill pill-offline">${escHtml((it.file_format || "").toUpperCase())}</span> · ${escHtml(it.pages_indexed)} section(s) · Domain ${escHtml(it.domain_id)}${it.routed_to === "offline_maps" ? " (Added to Offline Maps)" : ""}</li>`
        )
        .join("");
      const errs = (data.errors || [])
        .map((e) => `<li style="color:var(--red-bg)">${escHtml(e.filename)}: ${escHtml(e.error)}</li>`)
        .join("");
      out.innerHTML =
        `<strong>✓ Indexed ${escHtml(data.imported_count)} Local File(s) Offline:</strong>` +
        (items ? `<ul style="margin:6px 0 0 0; padding-left:18px">${items}</ul>` : "") +
        (errs ? `<ul style="margin:6px 0 0 0; padding-left:18px">${errs}</ul>` : "");
      loadUserUploadedDocs();
      runLibrarySearch();
      return;
    }
    out.innerHTML =
      `<strong>✓ Indexed Offline Document:</strong> ${escHtml(data.title || data.doc_id)} ` +
      `(<span class="pill pill-offline">${escHtml(data.pages_indexed || data.accepted_records || 1)} pages/sections</span> · Domain ${escHtml(data.domain_id || "")})`;
    loadUserUploadedDocs();
    runLibrarySearch();
  }

  async function uploadMultipleFiles(fileList) {
    if (!fileList || !fileList.length) return;
    const out = $("oem-import-out");
    if (out) {
      out.style.display = "block";
      out.innerHTML = `<strong>⏳ Extracting pages, tables &amp; 384-d vectors for ${fileList.length} file(s) offline...</strong>`;
    }
    const fd = new FormData();
    Array.from(fileList).forEach((f) => fd.append("files", f));
    fd.append("domain_id", $("oem-domain") ? $("oem-domain").value : "AUTO");
    fd.append("equipment_tag", $("oem-tag") ? $("oem-tag").value.trim() : "");
    fd.append("collection_tag", $("oem-collection") ? $("oem-collection").value : "");
    const resp = await fetch("/api/library/upload-files", { method: "POST", body: fd });
    renderImportSummary(await resp.json());
  }

  if ($("pdf-dropzone") && $("multi-file-upload-input")) {
    const dz = $("pdf-dropzone");
    const inp = $("multi-file-upload-input");
    dz.addEventListener("click", () => inp.click());
    dz.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        inp.click();
      }
    });
    dz.addEventListener("dragover", (ev) => {
      ev.preventDefault();
      dz.classList.add("dragover");
    });
    dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
    dz.addEventListener("drop", (ev) => {
      ev.preventDefault();
      dz.classList.remove("dragover");
      if (ev.dataTransfer && ev.dataTransfer.files && ev.dataTransfer.files.length) {
        uploadMultipleFiles(ev.dataTransfer.files);
      }
    });
    inp.addEventListener("change", (ev) => {
      if (ev.target.files && ev.target.files.length) {
        uploadMultipleFiles(ev.target.files);
        inp.value = "";
      }
    });
  }

  function updatePdfPreviewPage(newPage) {
    const pv = state.pdfPreview;
    if (!pv.docId) return;
    pv.page = Math.max(1, Math.min(pv.totalPages || 1, newPage));
    $("pdf-page-indicator").textContent = `Page ${pv.page} / ${pv.totalPages}`;
    $("pdf-page-img").src = `/api/library/user-docs/${encodeURIComponent(pv.docId)}/page/${pv.page}.png?dpi=145`;
  }

  function openPdfPreviewModal(doc) {
    state.pdfPreview = {
      docId: doc.doc_id,
      title: doc.title,
      page: 1,
      totalPages: Math.max(1, parseInt(doc.total_pages || 1, 10)),
    };
    $("pdf-preview-title").textContent = doc.title || doc.doc_id;
    $("pdf-preview-meta").textContent = `${(doc.file_format || "pdf").toUpperCase()} · ${doc.domain_id} · ${doc.sections_indexed} indexed section(s)`;
    $("pdf-download-link").href = `/api/library/user-docs/${encodeURIComponent(doc.doc_id)}/download`;
    updatePdfPreviewPage(1);
    $("pdf-preview-modal").style.display = "flex";
  }

  if ($("pdf-prev-page-btn")) $("pdf-prev-page-btn").addEventListener("click", () => updatePdfPreviewPage(state.pdfPreview.page - 1));
  if ($("pdf-next-page-btn")) $("pdf-next-page-btn").addEventListener("click", () => updatePdfPreviewPage(state.pdfPreview.page + 1));
  if ($("close-pdf-preview-btn")) $("close-pdf-preview-btn").addEventListener("click", () => ($("pdf-preview-modal").style.display = "none"));

  async function loadUserUploadedDocs() {
    const grid = $("user-docs-grid");
    if (!grid) return;
    const resp = await fetch("/api/library/user-docs");
    if (!resp.ok) return;
    const data = await resp.json();
    const docs = data.user_documents || [];
    const isPt = state.lang.toLowerCase().startsWith("pt");
    if (!docs.length) {
      grid.innerHTML = `<div style="color:var(--muted); font-size:0.86rem">${
        isPt
          ? "Nenhum PDF ou ficheiro pessoal carregado ainda. Arraste qualquer PDF acima para o indexar offline."
          : "No personal PDFs or files uploaded yet. Drag any PDF above to index it offline for search and Ask AEGIS."
      }</div>`;
      return;
    }
    grid.innerHTML = docs
      .map((d, idx) => {
        const kb = d.size_bytes ? `${Math.max(1, Math.round(d.size_bytes / 1024))} KB` : "";
        return (
          `<div class="user-doc-card">` +
          `<div>` +
          `<div style="display:flex;justify-content:space-between;align-items:center;gap:6px">` +
          `<strong>${escHtml(d.title)}</strong>` +
          `<span class="pill pill-offline">${escHtml((d.file_format || "pdf").toUpperCase())} · ${escHtml(d.domain_id)}</span>` +
          `</div>` +
          `<div style="font-size:0.78rem;color:var(--muted);margin-top:4px">${escHtml(d.sections_indexed || 1)} ${isPt ? "secções indexadas" : "indexed sections"} ${kb ? `· ${escHtml(kb)}` : ""} ${d.collection_tag ? `· 📁 ${escHtml(d.collection_tag)}` : ""}</div>` +
          `</div>` +
          `<div style="display:flex;gap:6px;flex-wrap:wrap">` +
          (d.has_pdf_preview
            ? `<button type="button" class="btn btn-secondary btn-sm udoc-preview-btn" data-idx="${idx}">📖 ${isPt ? "Ver Páginas PDF" : "View PDF Pages"}</button>`
            : "") +
          `<button type="button" class="btn btn-secondary btn-sm udoc-ask-btn" data-idx="${idx}">💬 ${isPt ? "Perguntar à IA" : "Ask AEGIS"}</button>` +
          (d.has_stored_file
            ? `<a class="btn btn-secondary btn-sm" href="/api/library/user-docs/${encodeURIComponent(d.doc_id)}/download" download>⬇</a>`
            : "") +
          `<button type="button" class="btn btn-danger btn-sm udoc-del-btn" data-id="${escHtml(d.doc_id)}">🗑️</button>` +
          `</div>` +
          `</div>`
        );
      })
      .join("");

    grid.querySelectorAll(".udoc-preview-btn").forEach((b) => {
      b.addEventListener("click", () => {
        const doc = docs[parseInt(b.dataset.idx, 10)];
        if (doc) openPdfPreviewModal(doc);
      });
    });
    grid.querySelectorAll(".udoc-ask-btn").forEach((b) => {
      b.addEventListener("click", () => {
        const doc = docs[parseInt(b.dataset.idx, 10)];
        if (!doc) return;
        showSection("ask");
        $("ask-query").value = isPt
          ? `Com base no documento "${doc.title}", resuma os procedimentos críticos e limites de segurança.`
          : `Based on "${doc.title}", summarize the key procedures, specifications, and safety limits.`;
        $("ask-query").focus();
      });
    });
    grid.querySelectorAll(".udoc-del-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        await fetch(`/api/library/user-docs/${encodeURIComponent(b.dataset.id)}`, { method: "DELETE" });
        loadUserUploadedDocs();
        runLibrarySearch();
      });
    });
  }

  $("oem-import-btn").addEventListener("click", async () => {
    const f = $("oem-pdf-input").files[0];
    if (!f) return;
    const fd = new FormData();
    fd.append("file", f);
    fd.append("title", $("oem-title").value.trim() || f.name);
    fd.append("domain_id", $("oem-domain").value);
    fd.append("equipment_tag", $("oem-tag").value.trim());
    fd.append("collection_tag", $("oem-collection") ? $("oem-collection").value : "");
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
    micromort_mortality_risk_calculator: { age: { value: 35, unit: "years" }, sex: "average", region: "PT_EU", radiation_dose: { value: 12.0, unit: "mSv" } },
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
  // 6. High-Detail Shaded-Relief + Natural Earth 1:10m Offline Slippy GIS Engine
  // =========================================================================
  const CAT_COLORS = {
    water: "#0071e3",
    shelter: "#1b6e35",
    medical: "#c62828",
    rally_point: "#b26a00",
    comms: "#6a1b9a",
    hazard: "#111111",
  };

  const gis = {
    lat: 38.7169,
    lon: -9.1395,
    zoom: 13.8,
    style: "streets_topo",
    toolMode: "pan",
    dragging: false,
    dragMoved: false,
    lastX: 0,
    lastY: 0,
    tileCache: new Map(),
    vectors: null,
    vectorsLoading: false,
    measurePts: [],
    rafPending: false,
    lastElevTs: 0,
    initialized: false,
    _fittedOnce: false,
    mlMap: null,
    mlReady: false,
    mlFailed: false,
    mlStyleTheme: null,
    worldNetworkGeoJson: null,
    worldPlacesGeoJson: null,
    pmtilesPacks: [],
  };

  const QUICK_STREET_HUBS = [
    { name: "Lisboa", aliases: ["lisbon", "lisboa", "baixa", "chiado"], lat: 38.7139, lon: -9.1394, zoom: 14.6, country: "PT" },
    { name: "Alfama", aliases: ["alfama", "santa apolonia", "castelo"], lat: 38.7123, lon: -9.1292, zoom: 15.6, country: "PT" },
    { name: "Belém", aliases: ["belem", "ajuda", "restelo"], lat: 38.6976, lon: -9.2064, zoom: 14.8, country: "PT" },
    { name: "Parque das Nações", aliases: ["parque das nacoes", "oriente", "olivais"], lat: 38.7686, lon: -9.0945, zoom: 14.8, country: "PT" },
    { name: "Porto", aliases: ["porto", "oporto", "aliados", "cedofeita"], lat: 41.1496, lon: -8.6109, zoom: 14.6, country: "PT" },
    { name: "Ribeira do Porto", aliases: ["ribeira", "gaia", "dom luis"], lat: 41.1408, lon: -8.6130, zoom: 15.6, country: "PT" },
    { name: "Boavista", aliases: ["boavista", "matosinhos", "foz do douro"], lat: 41.1585, lon: -8.6435, zoom: 14.8, country: "PT" },
    { name: "Coimbra", aliases: ["coimbra", "chuc", "baixa de coimbra"], lat: 40.2089, lon: -8.4265, zoom: 14.5, country: "PT" },
    { name: "Braga", aliases: ["braga", "guimaraes"], lat: 41.5503, lon: -8.4270, zoom: 14.4, country: "PT" },
    { name: "Faro", aliases: ["faro", "algarve", "portimao", "lagos"], lat: 37.0194, lon: -7.9304, zoom: 14.4, country: "PT" },
    { name: "Évora", aliases: ["evora", "alentejo"], lat: 38.5714, lon: -7.9093, zoom: 14.5, country: "PT" },
    { name: "Sintra & Cascais", aliases: ["sintra", "cascais", "oeiras"], lat: 38.6979, lon: -9.4215, zoom: 14.2, country: "PT" },
    { name: "New York City — Manhattan", aliases: ["manhattan", "new york", "nyc", "midtown", "times square", "broadway"], lat: 40.7549, lon: -73.9840, zoom: 14.7, country: "US" },
    { name: "Lower Manhattan & SoHo", aliases: ["soho", "wall street", "tribeca", "greenwich village", "chinatown"], lat: 40.7209, lon: -74.0007, zoom: 15.3, country: "US" },
    { name: "Brooklyn & Williamsburg", aliases: ["brooklyn", "williamsburg", "dumbo", "park slope"], lat: 40.6928, lon: -73.9903, zoom: 14.5, country: "US" },
    { name: "Queens & Astoria", aliases: ["queens", "astoria", "long island city", "flushing"], lat: 40.7644, lon: -73.9235, zoom: 14.4, country: "US" },
    { name: "Harlem & Bronx", aliases: ["harlem", "bronx", "upper manhattan"], lat: 40.8116, lon: -73.9465, zoom: 14.5, country: "US" },
    { name: "Washington DC", aliases: ["washington", "washington dc", "capitol hill", "georgetown"], lat: 38.9072, lon: -77.0369, zoom: 13.8, country: "US" },
    { name: "Los Angeles", aliases: ["los angeles", "santa monica", "hollywood", "pasadena"], lat: 34.0522, lon: -118.2437, zoom: 13.4, country: "US" },
    { name: "Miami", aliases: ["miami", "miami beach", "coral gables"], lat: 25.7617, lon: -80.1918, zoom: 13.5, country: "US" },
    { name: "Chicago", aliases: ["chicago", "the loop"], lat: 41.8781, lon: -87.6298, zoom: 13.5, country: "US" },
    { name: "Houston", aliases: ["houston"], lat: 29.7604, lon: -95.3698, zoom: 13.2, country: "US" },
    { name: "Austin", aliases: ["austin"], lat: 30.2672, lon: -97.7431, zoom: 13.5, country: "US" },
    { name: "Seattle", aliases: ["seattle"], lat: 47.6062, lon: -122.3321, zoom: 13.5, country: "US" },
    { name: "São Paulo", aliases: ["sao paulo", "paulista", "pinheiros", "vila mariana"], lat: -23.5558, lon: -46.6396, zoom: 13.8, country: "BR" },
    { name: "Rio de Janeiro", aliases: ["rio de janeiro", "copacabana", "ipanema", "centro rj"], lat: -22.9068, lon: -43.1729, zoom: 13.8, country: "BR" },
    { name: "Brasília", aliases: ["brasilia", "plano piloto", "asa sul", "asa norte"], lat: -15.7939, lon: -47.8828, zoom: 13.6, country: "BR" },
    { name: "Porto Alegre", aliases: ["porto alegre", "moinhos de vento"], lat: -30.0346, lon: -51.2177, zoom: 13.6, country: "BR" },
    { name: "Madrid", aliases: ["madrid", "salamanca", "retiro"], lat: 40.4168, lon: -3.7038, zoom: 13.8, country: "ES" },
    { name: "London", aliases: ["london", "westminster", "camden"], lat: 51.5074, lon: -0.1278, zoom: 13.8, country: "UK" },
    { name: "Paris", aliases: ["paris", "marais", "montmartre"], lat: 48.8566, lon: 2.3522, zoom: 13.8, country: "FR" },
    { name: "Berlin", aliases: ["berlin", "mitte", "kreuzberg"], lat: 52.5200, lon: 13.4050, zoom: 13.8, country: "DE" },
    { name: "Tokyo", aliases: ["tokyo", "shinjuku", "shibuya"], lat: 35.6762, lon: 139.6503, zoom: 13.8, country: "JP" },
  ];

  function isMapLibreActiveStyle() {
    return (gis.style === "streets_topo" || gis.style === "streets_night") && !gis.mlFailed && typeof window.maplibregl !== "undefined";
  }

  function buildWaypointsGeoJson() {
    return {
      type: "FeatureCollection",
      features: (state.waypointsCache || []).map((f) => ({
        type: "Feature",
        geometry: f.geometry,
        properties: {
          name: (f.properties && f.properties.name) || "Waypoint",
          short_name: ((f.properties && f.properties.name) || "Waypoint").split("—")[0].trim(),
          category: (f.properties && f.properties.category) || "rally_point",
          color: CAT_COLORS[(f.properties && f.properties.category) || "rally_point"] || "#c62828",
        },
      })),
    };
  }

  function buildRouteGeoJson() {
    const pts = gis.measurePts.length >= 2 ? gis.measurePts : state.activeRouteCoords;
    if (!pts || pts.length < 2) {
      return { type: "FeatureCollection", features: [] };
    }
    return {
      type: "FeatureCollection",
      features: [
        {
          type: "Feature",
          geometry: {
            type: "LineString",
            coordinates: pts.map((p) => [p[1], p[0]]),
          },
          properties: {},
        },
      ],
    };
  }

  function buildHazardsGeoJson() {
    return {
      type: "FeatureCollection",
      features: state.activeHazardFeatures || [],
    };
  }

  function buildGeoCirclePolygon(lat, lon, radiusM, props) {
    const coords = [];
    const steps = 40;
    const latScale = 111320.0;
    const lonScale = 111320.0 * Math.max(0.2, Math.cos((lat * Math.PI) / 180.0));
    for (let i = 0; i <= steps; i++) {
      const ang = (i / steps) * Math.PI * 2.0;
      const dLat = (radiusM * Math.cos(ang)) / latScale;
      const dLon = (radiusM * Math.sin(ang)) / lonScale;
      coords.push([Number((lon + dLon).toFixed(6)), Number((lat + dLat).toFixed(6))]);
    }
    return {
      type: "Feature",
      geometry: { type: "Polygon", coordinates: [coords] },
      properties: Object.assign(
        {
          label: "Blocked Hazard",
          fill_color: "#dc2626",
          stroke_color: "#991b1b",
          fill_opacity: 0.24,
        },
        props || {}
      ),
    };
  }

  function buildGeoSectorWedge(lat, lon, azCenterDeg, halfAngleDeg, radiusM, props) {
    const latScale = 111320.0;
    const lonScale = 111320.0 * Math.max(0.2, Math.cos((lat * Math.PI) / 180.0));
    const coords = [[lon, lat]];
    const segs = 8;
    for (let i = 0; i <= segs; i++) {
      const az = ((azCenterDeg - halfAngleDeg + (2.0 * halfAngleDeg * i) / segs) * Math.PI) / 180.0;
      const dLat = (radiusM * Math.cos(az)) / latScale;
      const dLon = (radiusM * Math.sin(az)) / lonScale;
      coords.push([Number((lon + dLon).toFixed(6)), Number((lat + dLat).toFixed(6))]);
    }
    coords.push([lon, lat]);
    return {
      type: "Feature",
      geometry: { type: "Polygon", coordinates: [coords] },
      properties: props || {},
    };
  }

  function buildWorldNetworkGeoJson() {
    if (gis.worldNetworkGeoJson) return gis.worldNetworkGeoJson;
    if (!gis.vectors) return { type: "FeatureCollection", features: [] };
    const feats = [];
    for (const c of gis.vectors.countries || []) {
      const rings = [];
      if (c.type === "Polygon" && Array.isArray(c.coords)) {
        for (const r of c.coords) if (r && r.length >= 2) rings.push(r);
      } else if (c.type === "MultiPolygon" && Array.isArray(c.coords)) {
        for (const poly of c.coords) {
          if (Array.isArray(poly) && poly[0] && poly[0].length >= 2) rings.push(poly[0]);
        }
      }
      if (rings.length) {
        feats.push({
          type: "Feature",
          geometry: { type: "MultiLineString", coordinates: rings },
          properties: { fkind: "country_border" },
        });
      }
    }
    for (const al of gis.vectors.admin1_lines || []) {
      if (al.coords && al.coords.length) {
        feats.push({
          type: "Feature",
          geometry: { type: al.type || "MultiLineString", coordinates: al.coords },
          properties: { fkind: "admin1_border" },
        });
      }
    }
    for (const rv of gis.vectors.rivers || []) {
      if ((rv.rank || 99) > 7 || !rv.coords) continue;
      feats.push({
        type: "Feature",
        geometry: { type: rv.type || "LineString", coordinates: rv.coords },
        properties: { fkind: "river", rank: rv.rank || 5 },
      });
    }
    let roadCount = 0;
    for (const rd of gis.vectors.roads || []) {
      if (!rd.coords) continue;
      const rk = rd.rank || 6;
      if (rk > 5.5 && !rd.ref && roadCount > 9000) continue;
      feats.push({
        type: "Feature",
        geometry: { type: rd.type || "LineString", coordinates: rd.coords },
        properties: { fkind: "road", rank: rk, ref: rd.ref || "" },
      });
      roadCount++;
      if (roadCount >= 12000) break;
    }
    gis.worldNetworkGeoJson = { type: "FeatureCollection", features: feats };
    return gis.worldNetworkGeoJson;
  }

  function buildWorldPlacesGeoJson() {
    if (gis.worldPlacesGeoJson) return gis.worldPlacesGeoJson;
    if (!gis.vectors) return { type: "FeatureCollection", features: [] };
    const feats = [];
    for (const pl of gis.vectors.places || []) {
      feats.push({
        type: "Feature",
        geometry: { type: "Point", coordinates: [pl.lon, pl.lat] },
        properties: {
          fkind: pl.capital ? "capital" : "city",
          name: pl.name,
          pop: pl.pop || 0,
        },
      });
    }
    for (const pk of gis.vectors.peaks || []) {
      feats.push({
        type: "Feature",
        geometry: { type: "Point", coordinates: [pk.lon, pk.lat] },
        properties: {
          fkind: "peak",
          name: `▲ ${pk.name} (${pk.elev_m}m)`,
          pop: 0,
        },
      });
    }
    gis.worldPlacesGeoJson = { type: "FeatureCollection", features: feats };
    return gis.worldPlacesGeoJson;
  }

  function buildAegisMapLibreStyle(themeMode) {
    const night = themeMode === "streets_night";
    const origin = window.location.origin;
    const isPt = state.lang.toLowerCase().startsWith("pt");
    const locNameExpr = isPt
      ? ["coalesce", ["get", "name:pt"], ["get", "name"], ["get", "name:en"], ""]
      : ["coalesce", ["get", "name:en"], ["get", "name"], ""];

    return {
      version: 8,
      name: night ? "AEGIS Offline Tactical Streets" : "AEGIS Offline Topographic & Street Hybrid",
      glyphs: `${origin}/api/maps/glyphs/{fontstack}/{range}.pbf`,
      sources: {
        srtm_relief: {
          type: "raster",
          tiles: [`${origin}/api/maps/relief/${night ? "tactical" : "topo"}/{z}/{x}/{y}.png`],
          tileSize: 256,
          maxzoom: 12,
          attribution: "AEGIS-M4 Offline SRTM/ETOPO 3D Relief",
        },
        aegis_world_network: {
          type: "geojson",
          data: buildWorldNetworkGeoJson(),
        },
        aegis_world_places: {
          type: "geojson",
          data: buildWorldPlacesGeoJson(),
        },
        protomaps_overview: {
          type: "vector",
          tiles: [`${origin}/api/maps/vector-tiles-overview/{z}/{x}/{y}.pbf`],
          minzoom: 0,
          maxzoom: 8,
        },
        protomaps_osm: {
          type: "vector",
          tiles: [`${origin}/api/maps/vector-tiles/{z}/{x}/{y}.pbf`],
          minzoom: 0,
          maxzoom: 14,
          attribution: "© OpenStreetMap · Offline PMTiles",
        },
        aegis_hazards: {
          type: "geojson",
          data: buildHazardsGeoJson(),
        },
        aegis_route: {
          type: "geojson",
          data: buildRouteGeoJson(),
        },
        aegis_waypoints: {
          type: "geojson",
          data: buildWaypointsGeoJson(),
        },
      },
      layers: [
        {
          id: "bg-base",
          type: "background",
          paint: { "background-color": night ? "#0b1624" : "#bdd8ef" },
        },
        {
          id: "srtm-hillshade-base",
          type: "raster",
          source: "srtm_relief",
          paint: {
            "raster-opacity": ["interpolate", ["linear"], ["zoom"], 2, 0.92, 8, 0.80, 14, 0.65],
          },
        },
        {
          id: "world-10m-rivers",
          type: "line",
          source: "aegis_world_network",
          filter: ["==", ["get", "fkind"], "river"],
          paint: {
            "line-color": night ? "#38bdf8" : "#2476c0",
            "line-width": ["interpolate", ["linear"], ["zoom"], 3, 0.8, 9, 1.8],
            "line-opacity": 0.78,
          },
        },
        {
          id: "world-10m-admin1",
          type: "line",
          source: "aegis_world_network",
          minzoom: 4.5,
          filter: ["==", ["get", "fkind"], "admin1_border"],
          paint: {
            "line-color": night ? "#94a3b8" : "#55504a",
            "line-width": 0.8,
            "line-dasharray": [4, 3],
            "line-opacity": 0.42,
          },
        },
        {
          id: "world-10m-roads",
          type: "line",
          source: "aegis_world_network",
          minzoom: 4.5,
          filter: ["==", ["get", "fkind"], "road"],
          layout: { "line-cap": "round", "line-join": "round" },
          paint: {
            "line-color": night ? "#f59e0b" : "#c85a19",
            "line-width": ["interpolate", ["linear"], ["zoom"], 4.5, 0.8, 9, 1.8, 13, 3.0],
            "line-opacity": 0.68,
          },
        },
        {
          id: "world-10m-borders",
          type: "line",
          source: "aegis_world_network",
          filter: ["==", ["get", "fkind"], "country_border"],
          paint: {
            "line-color": night ? "#cbd5e1" : "#334155",
            "line-width": ["interpolate", ["linear"], ["zoom"], 2, 0.9, 8, 1.6],
            "line-opacity": 0.75,
          },
        },
        {
          id: "ov-earth",
          type: "fill",
          source: "protomaps_overview",
          "source-layer": "earth",
          paint: {
            "fill-color": night ? "#142030" : "#f4f3ec",
            "fill-opacity": 0.84,
          },
        },
        {
          id: "ov-water-fill",
          type: "fill",
          source: "protomaps_overview",
          "source-layer": "water",
          filter: ["==", ["geometry-type"], "Polygon"],
          paint: {
            "fill-color": night ? "#143d63" : "#7cb7e8",
            "fill-opacity": 0.86,
          },
        },
        {
          id: "ov-roads-fill",
          type: "line",
          source: "protomaps_overview",
          "source-layer": "roads",
          minzoom: 4,
          layout: { "line-cap": "round", "line-join": "round" },
          paint: {
            "line-color": [
              "match",
              ["get", "kind"],
              "highway",
              night ? "#f59e0b" : "#ec9b3b",
              night ? "#94a3b8" : "#d9b468",
            ],
            "line-width": ["interpolate", ["linear"], ["zoom"], 4, 1.0, 9, 2.4, 14, 4.5],
          },
        },
        {
          id: "ov-boundaries",
          type: "line",
          source: "protomaps_overview",
          "source-layer": "boundaries",
          paint: {
            "line-color": night ? "#94a3b8" : "#6b7280",
            "line-width": ["interpolate", ["linear"], ["zoom"], 3, 0.8, 10, 1.5],
            "line-dasharray": [3, 2],
            "line-opacity": 0.65,
          },
        },
        {
          id: "osm-earth",
          type: "fill",
          source: "protomaps_osm",
          "source-layer": "earth",
          paint: {
            "fill-color": night ? "#142030" : "#f4f3ec",
            "fill-opacity": 0.96,
          },
        },
        {
          id: "srtm-hillshade",
          type: "raster",
          source: "srtm_relief",
          paint: {
            "raster-opacity": ["interpolate", ["linear"], ["zoom"], 2, 0.45, 9, 0.30, 13, 0.22, 16, 0.14],
          },
        },
        {
          id: "osm-landcover",
          type: "fill",
          source: "protomaps_osm",
          "source-layer": "landcover",
          paint: {
            "fill-color": [
              "match",
              ["get", "kind"],
              ["wood", "forest"],
              night ? "#152b26" : "#cde6c3",
              ["grass", "meadow", "scrub", "farmland"],
              night ? "#172924" : "#dfeed4",
              night ? "#162432" : "#e8ece3",
            ],
            "fill-opacity": 0.52,
          },
        },
        {
          id: "osm-landuse",
          type: "fill",
          source: "protomaps_osm",
          "source-layer": "landuse",
          minzoom: 10,
          paint: {
            "fill-color": [
              "match",
              ["get", "kind"],
              ["park", "garden", "nature_reserve", "forest", "pitch"],
              night ? "#163329" : "#c7e7be",
              ["hospital", "clinic"],
              night ? "#3c1b24" : "#fde2e2",
              ["school", "university", "college"],
              night ? "#2d281b" : "#f7eed7",
              ["industrial", "railway", "aerodrome"],
              night ? "#1f2735" : "#e5e7eb",
              night ? "#182434" : "#eceee8",
            ],
            "fill-opacity": 0.58,
          },
        },
        {
          id: "osm-water-fill",
          type: "fill",
          source: "protomaps_osm",
          "source-layer": "water",
          filter: ["==", ["geometry-type"], "Polygon"],
          paint: {
            "fill-color": night ? "#143d63" : "#7cb7e8",
            "fill-opacity": 0.88,
          },
        },
        {
          id: "osm-water-line",
          type: "line",
          source: "protomaps_osm",
          "source-layer": "water",
          filter: ["==", ["geometry-type"], "LineString"],
          paint: {
            "line-color": night ? "#2b7ec2" : "#4a96d6",
            "line-width": ["interpolate", ["linear"], ["zoom"], 6, 0.9, 13, 2.2, 16, 4.0],
          },
        },
        {
          id: "osm-buildings-2d",
          type: "fill",
          source: "protomaps_osm",
          "source-layer": "buildings",
          minzoom: 13,
          paint: {
            "fill-color": night ? "#223247" : "#dfd9ce",
            "fill-outline-color": night ? "#324966" : "#c6beb0",
            "fill-opacity": 0.82,
          },
        },
        {
          id: "osm-buildings-3d",
          type: "fill-extrusion",
          source: "protomaps_osm",
          "source-layer": "buildings",
          minzoom: 14.2,
          paint: {
            "fill-extrusion-color": night ? "#273a52" : "#ded7ca",
            "fill-extrusion-height": ["coalesce", ["to-number", ["get", "height"]], 10],
            "fill-extrusion-base": ["coalesce", ["to-number", ["get", "min_height"]], 0],
            "fill-extrusion-opacity": 0.72,
          },
        },
        {
          id: "osm-roads-paths",
          type: "line",
          source: "protomaps_osm",
          "source-layer": "roads",
          minzoom: 12.5,
          filter: ["in", ["get", "kind"], ["literal", ["path", "pedestrian"]]],
          paint: {
            "line-color": night ? "#5aa469" : "#5c8d58",
            "line-dasharray": [2, 1.6],
            "line-width": ["interpolate", ["linear"], ["zoom"], 12.5, 0.9, 16, 2.0],
          },
        },
        {
          id: "osm-roads-rail",
          type: "line",
          source: "protomaps_osm",
          "source-layer": "roads",
          minzoom: 10,
          filter: ["==", ["get", "kind"], "rail"],
          paint: {
            "line-color": night ? "#64748b" : "#78828e",
            "line-dasharray": [3, 2],
            "line-width": ["interpolate", ["linear"], ["zoom"], 10, 0.9, 15, 2.0],
          },
        },
        {
          id: "osm-roads-casing",
          type: "line",
          source: "protomaps_osm",
          "source-layer": "roads",
          minzoom: 5,
          filter: ["in", ["get", "kind"], ["literal", ["highway", "major_road", "medium_road", "minor_road", "other"]]],
          layout: { "line-cap": "round", "line-join": "round" },
          paint: {
            "line-color": [
              "match",
              ["get", "kind"],
              "highway",
              night ? "#92400e" : "#c26a1b",
              "major_road",
              night ? "#78350f" : "#cfa04c",
              night ? "#0f172a" : "#bdb8ae",
            ],
            "line-width": [
              "interpolate",
              ["linear"],
              ["zoom"],
              5,
              ["match", ["get", "kind"], "highway", 1.8, "major_road", 1.0, 0.0],
              11,
              ["match", ["get", "kind"], "highway", 4.6, "major_road", 3.2, "medium_road", 2.0, 0.8],
              14,
              ["match", ["get", "kind"], "highway", 9.0, "major_road", 7.2, "medium_road", 5.5, "minor_road", 3.8, 2.6],
              17,
              ["match", ["get", "kind"], "highway", 18.0, "major_road", 14.5, "medium_road", 11.5, "minor_road", 8.5, 5.5],
            ],
          },
        },
        {
          id: "osm-roads-fill",
          type: "line",
          source: "protomaps_osm",
          "source-layer": "roads",
          minzoom: 5,
          filter: ["in", ["get", "kind"], ["literal", ["highway", "major_road", "medium_road", "minor_road", "other"]]],
          layout: { "line-cap": "round", "line-join": "round" },
          paint: {
            "line-color": [
              "match",
              ["get", "kind"],
              "highway",
              night ? "#f59e0b" : "#f7b24d",
              "major_road",
              night ? "#d97706" : "#fde08d",
              "medium_road",
              night ? "#475569" : "#ffffff",
              night ? "#334155" : "#ffffff",
            ],
            "line-width": [
              "interpolate",
              ["linear"],
              ["zoom"],
              5,
              ["match", ["get", "kind"], "highway", 1.2, "major_road", 0.6, 0.0],
              11,
              ["match", ["get", "kind"], "highway", 3.2, "major_road", 2.1, "medium_road", 1.2, 0.4],
              14,
              ["match", ["get", "kind"], "highway", 6.8, "major_road", 5.4, "medium_road", 4.0, "minor_road", 2.5, 1.6],
              17,
              ["match", ["get", "kind"], "highway", 14.5, "major_road", 11.5, "medium_road", 9.0, "minor_road", 6.5, 4.0],
            ],
          },
        },
        {
          id: "osm-boundaries",
          type: "line",
          source: "protomaps_osm",
          "source-layer": "boundaries",
          paint: {
            "line-color": night ? "#94a3b8" : "#6b7280",
            "line-width": ["interpolate", ["linear"], ["zoom"], 3, 0.8, 10, 1.6],
            "line-dasharray": [3, 2],
            "line-opacity": 0.65,
          },
        },
        {
          id: "aegis-hazards-fill",
          type: "fill",
          source: "aegis_hazards",
          filter: ["==", ["geometry-type"], "Polygon"],
          paint: {
            "fill-color": ["coalesce", ["get", "fill_color"], "#dc2626"],
            "fill-opacity": ["coalesce", ["get", "fill_opacity"], 0.24],
          },
        },
        {
          id: "aegis-hazards-outline",
          type: "line",
          source: "aegis_hazards",
          filter: ["==", ["geometry-type"], "Polygon"],
          paint: {
            "line-color": ["coalesce", ["get", "stroke_color"], "#b91c1c"],
            "line-width": 2.4,
            "line-dasharray": [3, 2],
          },
        },
        {
          id: "aegis-route-casing",
          type: "line",
          source: "aegis_route",
          layout: { "line-cap": "round", "line-join": "round" },
          paint: { "line-color": "#ffffff", "line-width": 6.5 },
        },
        {
          id: "aegis-route-line",
          type: "line",
          source: "aegis_route",
          layout: { "line-cap": "round", "line-join": "round" },
          paint: { "line-color": "#0071e3", "line-width": 4.0, "line-dasharray": [2, 1.4] },
        },
        {
          id: "aegis-hazards-points",
          type: "circle",
          source: "aegis_hazards",
          filter: ["==", ["geometry-type"], "Point"],
          paint: {
            "circle-radius": 8.0,
            "circle-color": ["coalesce", ["get", "fill_color"], "#0071e3"],
            "circle-stroke-color": "#ffffff",
            "circle-stroke-width": 2.4,
          },
        },
        {
          id: "world-10m-places-dots",
          type: "circle",
          source: "aegis_world_places",
          filter: ["in", ["get", "fkind"], ["literal", ["capital", "city"]]],
          paint: {
            "circle-radius": ["match", ["get", "fkind"], "capital", 3.6, 2.3],
            "circle-color": ["match", ["get", "fkind"], "capital", "#dc2626", night ? "#e2e8f0" : "#1e293b"],
            "circle-stroke-color": "#ffffff",
            "circle-stroke-width": 1.0,
          },
        },
        {
          id: "world-10m-places-labels",
          type: "symbol",
          source: "aegis_world_places",
          layout: {
            "text-field": ["get", "name"],
            "text-font": ["Noto Sans Medium"],
            "text-size": ["match", ["get", "fkind"], "capital", 12.5, "peak", 10.2, 11.0],
            "text-offset": [0, 0.75],
            "text-anchor": "top",
            "text-max-width": 9,
          },
          paint: {
            "text-color": [
              "match",
              ["get", "fkind"],
              "peak",
              night ? "#fcd34d" : "#6b3e26",
              night ? "#f1f5f9" : "#111827",
            ],
            "text-halo-color": night ? "rgba(8, 14, 24, 0.92)" : "rgba(255, 255, 255, 0.94)",
            "text-halo-width": 1.6,
          },
        },
        {
          id: "ov-city-labels",
          type: "symbol",
          source: "protomaps_overview",
          "source-layer": "places",
          layout: {
            "text-field": locNameExpr,
            "text-font": ["Noto Sans Medium"],
            "text-size": ["interpolate", ["linear"], ["zoom"], 4, 10.5, 10, 13.5],
            "text-max-width": 9,
          },
          paint: {
            "text-color": night ? "#f8fafc" : "#111827",
            "text-halo-color": night ? "rgba(8, 14, 24, 0.94)" : "rgba(255, 255, 255, 0.95)",
            "text-halo-width": 1.8,
          },
        },
        {
          id: "osm-road-labels",
          type: "symbol",
          source: "protomaps_osm",
          "source-layer": "roads",
          minzoom: 12.2,
          layout: {
            "symbol-placement": "line",
            "text-field": ["coalesce", ["get", "name"], ""],
            "text-font": ["Noto Sans Regular"],
            "text-size": ["interpolate", ["linear"], ["zoom"], 12.2, 10, 15, 11.5, 17, 13],
            "symbol-spacing": 260,
          },
          paint: {
            "text-color": night ? "#e2e8f0" : "#283240",
            "text-halo-color": night ? "rgba(12, 20, 32, 0.92)" : "rgba(255, 255, 255, 0.94)",
            "text-halo-width": 1.6,
          },
        },
        {
          id: "osm-water-labels",
          type: "symbol",
          source: "protomaps_osm",
          "source-layer": "water",
          minzoom: 10,
          layout: {
            "text-field": locNameExpr,
            "text-font": ["Noto Sans Italic"],
            "text-size": 11,
          },
          paint: {
            "text-color": night ? "#7dd3fc" : "#1d5f96",
            "text-halo-color": night ? "rgba(10, 22, 36, 0.85)" : "rgba(255, 255, 255, 0.85)",
            "text-halo-width": 1.2,
          },
        },
        {
          id: "osm-poi-dots",
          type: "circle",
          source: "protomaps_osm",
          "source-layer": "pois",
          minzoom: 13.2,
          paint: {
            "circle-radius": ["interpolate", ["linear"], ["zoom"], 13.2, 3.2, 16, 5.5],
            "circle-color": [
              "match",
              ["get", "kind"],
              ["hospital", "clinic", "pharmacy", "doctors", "dentist"],
              "#dc2626",
              ["drinking_water", "spring", "water_well", "water_tower"],
              "#0284c7",
              ["fire_station", "police", "shelter", "townhall"],
              "#d97706",
              ["supermarket", "grocery", "convenience", "marketplace", "fuel"],
              "#7c3aed",
              ["peak", "camp_site", "park"],
              "#16a34a",
              "#475569",
            ],
            "circle-stroke-color": "#ffffff",
            "circle-stroke-width": 1.3,
          },
        },
        {
          id: "osm-poi-labels",
          type: "symbol",
          source: "protomaps_osm",
          "source-layer": "pois",
          minzoom: 13.8,
          layout: {
            "text-field": locNameExpr,
            "text-font": ["Noto Sans Medium"],
            "text-size": 10.5,
            "text-offset": [0, 0.9],
            "text-anchor": "top",
            "text-max-width": 9,
          },
          paint: {
            "text-color": [
              "match",
              ["get", "kind"],
              ["hospital", "clinic", "pharmacy", "doctors"],
              night ? "#fca5a5" : "#991b1b",
              ["drinking_water", "spring", "water_well"],
              night ? "#7dd3fc" : "#075985",
              night ? "#cbd5e1" : "#334155",
            ],
            "text-halo-color": night ? "rgba(10, 16, 26, 0.92)" : "rgba(255, 255, 255, 0.94)",
            "text-halo-width": 1.5,
          },
        },
        {
          id: "osm-neighbourhood-labels",
          type: "symbol",
          source: "protomaps_osm",
          "source-layer": "places",
          minzoom: 11.5,
          filter: ["in", ["get", "kind"], ["literal", ["neighbourhood", "sublocality", "quarter", "macrohood"]]],
          layout: {
            "text-field": locNameExpr,
            "text-font": ["Noto Sans Medium"],
            "text-transform": "uppercase",
            "text-letter-spacing": 0.08,
            "text-size": ["interpolate", ["linear"], ["zoom"], 11.5, 10.5, 15, 13],
            "text-max-width": 8,
          },
          paint: {
            "text-color": night ? "#fbbf24" : "#5b4636",
            "text-halo-color": night ? "rgba(10, 16, 26, 0.94)" : "rgba(255, 255, 255, 0.95)",
            "text-halo-width": 1.8,
          },
        },
        {
          id: "osm-city-labels",
          type: "symbol",
          source: "protomaps_osm",
          "source-layer": "places",
          filter: ["in", ["get", "kind"], ["literal", ["locality", "region", "country"]]],
          layout: {
            "text-field": locNameExpr,
            "text-font": ["Noto Sans Medium"],
            "text-size": [
              "interpolate",
              ["linear"],
              ["zoom"],
              3,
              ["match", ["get", "kind"], "country", 13, "region", 11, 10],
              8,
              ["match", ["get", "kind"], "country", 16, "region", 13, 12.5],
              13,
              ["match", ["get", "kind"], "country", 18, "region", 14.5, 15.5],
            ],
            "text-max-width": 9,
          },
          paint: {
            "text-color": night ? "#f8fafc" : "#111827",
            "text-halo-color": night ? "rgba(8, 14, 24, 0.95)" : "rgba(255, 255, 255, 0.96)",
            "text-halo-width": 2.0,
          },
        },
        {
          id: "aegis-hazards-labels",
          type: "symbol",
          source: "aegis_hazards",
          layout: {
            "text-field": ["coalesce", ["get", "label"], ""],
            "text-font": ["Noto Sans Medium"],
            "text-size": 11.5,
            "text-offset": [0, 1.0],
            "text-anchor": "top",
          },
          paint: {
            "text-color": night ? "#fecaca" : "#991b1b",
            "text-halo-color": night ? "rgba(10, 15, 24, 0.96)" : "rgba(255, 255, 255, 0.97)",
            "text-halo-width": 2.0,
          },
        },
        {
          id: "aegis-waypoints-circle",
          type: "circle",
          source: "aegis_waypoints",
          paint: {
            "circle-radius": 7.5,
            "circle-color": ["get", "color"],
            "circle-stroke-color": "#ffffff",
            "circle-stroke-width": 2.2,
          },
        },
        {
          id: "aegis-waypoints-label",
          type: "symbol",
          source: "aegis_waypoints",
          layout: {
            "text-field": ["get", "short_name"],
            "text-font": ["Noto Sans Medium"],
            "text-size": 11.5,
            "text-offset": [0, 1.05],
            "text-anchor": "top",
          },
          paint: {
            "text-color": night ? "#fde68a" : "#111827",
            "text-halo-color": night ? "rgba(10, 15, 24, 0.94)" : "rgba(255, 255, 255, 0.96)",
            "text-halo-width": 1.8,
          },
        },
      ],
    };
  }

  function syncMapLibreLayerVisibility() {
    const m = gis.mlMap;
    if (!m) return;
    try {
      const setVis = (ids, on) => {
        ids.forEach((id) => {
          if (m.getLayer(id)) {
            m.setLayoutProperty(id, "visibility", on ? "visible" : "none");
          }
        });
      };
      setVis(["osm-buildings-2d", "osm-buildings-3d"], !$("lyr-buildings") || $("lyr-buildings").checked);
      setVis(["osm-poi-dots", "osm-poi-labels"], !$("lyr-pois") || $("lyr-pois").checked);
      setVis(
        ["osm-roads-casing", "osm-roads-fill", "osm-roads-paths", "osm-roads-rail", "osm-road-labels", "ov-roads-fill", "world-10m-roads"],
        !$("lyr-roads") || $("lyr-roads").checked
      );
      setVis(
        ["osm-neighbourhood-labels", "osm-city-labels", "ov-city-labels", "world-10m-places-dots", "world-10m-places-labels"],
        !$("lyr-places") || $("lyr-places").checked
      );
      setVis(["osm-water-fill", "osm-water-line", "osm-water-labels", "ov-water-fill", "world-10m-rivers"], !$("lyr-rivers") || $("lyr-rivers").checked);
      setVis(["srtm-hillshade", "srtm-hillshade-base"], !$("lyr-peaks") || $("lyr-peaks").checked);
      setVis(["aegis-waypoints-circle", "aegis-waypoints-label"], !$("lyr-waypoints") || $("lyr-waypoints").checked);
    } catch (_e) {}
  }

  function syncMapLibreGeoJsonSources() {
    const m = gis.mlMap;
    if (!m) return;
    try {
      const wpSrc = m.getSource("aegis_waypoints");
      if (wpSrc) wpSrc.setData(buildWaypointsGeoJson());
      const rtSrc = m.getSource("aegis_route");
      if (rtSrc) rtSrc.setData(buildRouteGeoJson());
      const hzSrc = m.getSource("aegis_hazards");
      if (hzSrc) hzSrc.setData(buildHazardsGeoJson());
      const wnSrc = m.getSource("aegis_world_network");
      if (wnSrc && gis.vectors) wnSrc.setData(buildWorldNetworkGeoJson());
      const wplSrc = m.getSource("aegis_world_places");
      if (wplSrc && gis.vectors) wplSrc.setData(buildWorldPlacesGeoJson());
    } catch (_e) {}
  }

  function getInstalledPackTierAt(lat, lon) {
    let hasStreetPack = false;
    let hasMacroPack = false;
    for (const pk of gis.pmtilesPacks || []) {
      const b = pk.bounds || [];
      if (b.length === 4 && lon >= b[0] && lon <= b[2] && lat >= b[1] && lat <= b[3]) {
        if ((pk.max_zoom || 0) >= 12) hasStreetPack = true;
        else hasMacroPack = true;
      }
    }
    if (hasStreetPack) return "street";
    if (hasMacroPack) return "macro";
    return "global";
  }

  function updateGisCoverageBadge() {
    const pill = $("gis-coverage-pill");
    if (!pill) return;
    const isPt = state.lang.toLowerCase().startsWith("pt");
    const tier = getInstalledPackTierAt(gis.lat, gis.lon);
    if (gis.zoom < 6.0) {
      pill.textContent = isPt
        ? "🌍 Atlas Global 3D SRTM + Vetores Offline"
        : "🌍 Global 3D SRTM Relief + Offline Vector Atlas";
    } else if (tier === "street") {
      pill.textContent = isPt
        ? "🟢 Mapa Completo de Ruas, Bairros & Edifícios 3D Ativo"
        : "🟢 Street, Bairro & 3D Building Pack Active";
    } else if (tier === "macro") {
      pill.textContent = isPt
        ? "🟡 Rede Rodoviária Macro Ativa · Clique p/ Baixar Ruas Locais"
        : "🟡 Macro Highway Network Active · Click to Download Local Streets";
    } else {
      pill.textContent = isPt
        ? "🔵 Topo 3D + Atlas 1:10m · Clique p/ Baixar Mapa de Ruas desta Região"
        : "🔵 3D Topo + 1:10m Atlas · Click to Download Street Pack for Region";
    }
  }

  function updateScaleHudReadout() {
    const mpp = (156543.03 * Math.cos((gis.lat * Math.PI) / 180.0)) / Math.pow(2, gis.zoom);
    const barM = mpp * 110;
    let label;
    if (barM < 1000) {
      label = `${Math.max(10, Math.round(barM / 10) * 10)} m · Street & Building Level`;
    } else {
      const barKm = barM / 1000.0;
      const niceKm = barKm >= 100 ? Math.round(barKm / 50) * 50 : barKm >= 10 ? Math.round(barKm / 5) * 5 : Number(barKm.toFixed(1));
      label = `${niceKm} km`;
    }
    if ($("gis-scale-readout")) {
      $("gis-scale-readout").textContent = `Zoom ${gis.zoom.toFixed(1)} · 110px ≈ ${label}`;
    }
    updateGisCoverageBadge();
  }

  function queryElevationReadoutThrottled(lat, lon) {
    const now = performance.now();
    if (now - gis.lastElevTs < 180) return;
    gis.lastElevTs = now;
    fetch(`/api/maps/elevation?lat=${lat.toFixed(5)}&lon=${lon.toFixed(5)}`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d && $("gis-cursor-readout")) {
          const ns = d.lat >= 0 ? "N" : "S";
          const ew = d.lon >= 0 ? "E" : "W";
          const utm = d.utm ? `UTM ${d.utm.utm_zone} ${Math.round(d.utm.easting_m)}E ${Math.round(d.utm.northing_m)}N` : "";
          $("gis-cursor-readout").textContent = `WGS84: ${Math.abs(d.lat).toFixed(4)}° ${ns}, ${Math.abs(d.lon).toFixed(4)}° ${ew} · ${utm} · Elev: ${d.elevation_m} m ASL`;
        }
      })
      .catch(() => {});
  }

  function setGisSearchStatus(msg, isWarn) {
    const el = $("gis-search-status");
    if (!el) return;
    if (!msg) {
      el.style.display = "none";
      return;
    }
    el.textContent = msg;
    el.className = isWarn ? "pill pill-AMBER" : "pill pill-offline";
    el.style.display = "inline-flex";
  }

  function fitGisBoundsToLatLonPoints(latLonPts, maxZoomCap) {
    if (!latLonPts || !latLonPts.length) return;
    let minLat = 90,
      maxLat = -90,
      minLon = 180,
      maxLon = -180;
    for (const pt of latLonPts) {
      if (pt[0] < minLat) minLat = pt[0];
      if (pt[0] > maxLat) maxLat = pt[0];
      if (pt[1] < minLon) minLon = pt[1];
      if (pt[1] > maxLon) maxLon = pt[1];
    }
    if (isMapLibreActiveStyle() && gis.mlMap) {
      gis.mlMap.fitBounds(
        [
          [minLon, minLat],
          [maxLon, maxLat],
        ],
        { padding: 58, maxZoom: maxZoomCap || 15.8, duration: 450 }
      );
      return;
    }
    const span = Math.max(maxLat - minLat, maxLon - minLon, 0.004);
    const estZ = Math.max(4.0, Math.min(maxZoomCap || 14.4, Math.log2(140.0 / span)));
    flyGisTo((minLat + maxLat) * 0.5, (minLon + maxLon) * 0.5, estZ);
  }

  async function handleGisMapClickAt(lat, lon) {
    if ($("wp-lat")) $("wp-lat").value = lat.toFixed(4);
    if ($("wp-lon")) $("wp-lon").value = lon.toFixed(4);

    if (gis.toolMode === "add_wp") {
      const label = ($("wp-name").value || "").trim() || `Field Pin (${lat.toFixed(4)}, ${lon.toFixed(4)})`;
      await fetch("/api/maps/waypoints", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          waypoint_id: "WP-USR-" + Date.now().toString().slice(-5),
          name: label,
          category: $("wp-cat").value,
          lat: Number(lat.toFixed(5)),
          lon: Number(lon.toFixed(5)),
        }),
      });
      $("wp-name").value = "";
      loadOfflineMap(false);
    } else if (gis.toolMode === "measure") {
      gis.measurePts.push([lat, lon]);
      if ($("gis-clear-measure-btn")) $("gis-clear-measure-btn").style.display = "inline-flex";
      syncMapLibreGeoJsonSources();
      requestGisDraw();
      if (gis.measurePts.length >= 2) {
        const r = await fetch("/api/maps/elevation-profile", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ coordinates: gis.measurePts, samples: 80 }),
        });
        if (r.ok) renderElevationChart(await r.json());
      }
    } else if (gis.toolMode === "set_st_orig") {
      if ($("st-orig")) $("st-orig").value = `${lat.toFixed(5)}, ${lon.toFixed(5)}`;
      setGisSearchStatus(`Origin set: ${lat.toFixed(4)}, ${lon.toFixed(4)}`, false);
    } else if (gis.toolMode === "set_st_dest") {
      if ($("st-dest")) $("st-dest").value = `${lat.toFixed(5)}, ${lon.toFixed(5)}`;
      setGisSearchStatus(`Destination set: ${lat.toFixed(4)}, ${lon.toFixed(4)}`, false);
    } else if (gis.toolMode === "set_st_block") {
      if ($("st-block")) $("st-block").value = `${lat.toFixed(5)}, ${lon.toFixed(5)}, 150`;
      state.activeHazardFeatures = [
        buildGeoCirclePolygon(lat, lon, 150, { label: "Blocked Bridge / Hazard (150m)" }),
      ];
      if ($("gis-clear-measure-btn")) $("gis-clear-measure-btn").style.display = "inline-flex";
      syncMapLibreGeoJsonSources();
      requestGisDraw();
      setGisSearchStatus(`Blocked zone marked: ${lat.toFixed(4)}, ${lon.toFixed(4)} (150m)`, true);
    }
  }

  function ensureMapLibreEngine() {
    const host = $("aegis-maplibre-map");
    const canvas = $("aegis-gis-canvas");
    if (!host) return;
    const mapsSec = $("sec-maps");
    if (!mapsSec || !mapsSec.classList.contains("active")) {
      return;
    }

    if (!isMapLibreActiveStyle()) {
      host.style.display = "none";
      if (canvas) canvas.style.display = "block";
      return;
    }

    host.style.display = "block";
    if (canvas) canvas.style.display = "none";

    if (gis.mlMap) {
      if (gis.mlStyleTheme !== gis.style) {
        const keepLat = gis.lat;
        const keepLon = gis.lon;
        const keepZoom = gis.zoom;
        gis.mlStyleTheme = gis.style;
        gis.mlReady = false;
        gis.mlMap.setStyle(buildAegisMapLibreStyle(gis.style));
        gis.mlMap.jumpTo({ center: [keepLon, keepLat], zoom: keepZoom });
      } else if (host.clientWidth && host.clientHeight) {
        const cvEl = gis.mlMap.getCanvas();
        if (!cvEl || Math.abs(cvEl.clientWidth - host.clientWidth) > 2 || Math.abs(cvEl.clientHeight - host.clientHeight) > 2) {
          const keepLat = gis.lat;
          const keepLon = gis.lon;
          const keepZoom = gis.zoom;
          gis.mlMap.resize();
          gis.lat = keepLat;
          gis.lon = keepLon;
          gis.zoom = keepZoom;
        }
      }
      return;
    }

    try {
      gis.mlStyleTheme = gis.style;
      const ml = new window.maplibregl.Map({
        container: host,
        style: buildAegisMapLibreStyle(gis.style),
        center: [gis.lon, gis.lat],
        zoom: gis.zoom,
        minZoom: 1.8,
        maxZoom: 18.8,
        attributionControl: true,
      });
      gis.mlMap = ml;

      const onStyleReady = () => {
        gis.mlReady = true;
        syncMapLibreGeoJsonSources();
        syncMapLibreLayerVisibility();
      };
      ml.on("style.load", onStyleReady);
      ml.on("styledata", onStyleReady);
      ml.on("load", () => {
        onStyleReady();
        updateScaleHudReadout();
      });
      ml.on("move", () => {
        const c = ml.getCenter();
        gis.lat = c.lat;
        gis.lon = c.lng;
        gis.zoom = ml.getZoom();
        updateScaleHudReadout();
      });
      ml.on("mousemove", (ev) => {
        if (ev && ev.lngLat) {
          queryElevationReadoutThrottled(ev.lngLat.lat, ev.lngLat.lng);
        }
      });
      ml.on("click", (ev) => {
        if (ev && ev.lngLat) {
          handleGisMapClickAt(ev.lngLat.lat, ev.lngLat.lng);
        }
      });
      ml.on("error", (ev) => {
        const errMsg = String((ev && ev.error && (ev.error.message || ev.error)) || "");
        if (errMsg) {
          console.warn("[AEGIS MapLibre]", errMsg);
        }
        if (/webgl|Failed to initialize WebGL/i.test(errMsg) || (!gis.mlReady && /layers\[|sources\[|style/i.test(errMsg))) {
          gis.mlFailed = true;
          host.style.display = "none";
          if (canvas) canvas.style.display = "block";
          requestGisDraw();
        }
      });
    } catch (_err) {
      gis.mlFailed = true;
      host.style.display = "none";
      if (canvas) canvas.style.display = "block";
    }
  }

  function flyGisTo(lat, lon, zoom, forceStyle) {
    const targetLat = Number(lat);
    const targetLon = Number(lon);
    const targetZoom = zoom != null ? Number(zoom) : gis.zoom;
    if (isNaN(targetLat) || isNaN(targetLon)) return;
    if (forceStyle && $("gis-style-select")) {
      gis.style = forceStyle;
      $("gis-style-select").value = forceStyle;
    }
    gis.lat = targetLat;
    gis.lon = targetLon;
    gis.zoom = targetZoom;
    ensureMapLibreEngine();
    gis.lat = targetLat;
    gis.lon = targetLon;
    gis.zoom = targetZoom;
    if (isMapLibreActiveStyle() && gis.mlMap) {
      gis.mlMap.jumpTo({ center: [targetLon, targetLat], zoom: targetZoom });
    }
    updateScaleHudReadout();
    requestGisDraw();
  }

  async function renderInstalledStreetMapsStrip() {
    const strip = $("maps-installed-packs-strip");
    if (!strip) return;
    const isPt = state.lang.toLowerCase().startsWith("pt");
    let installedMaps = [];
    try {
      const cat = state.packsCatalog || (await fetchPacksCatalog(state.country, state.lang));
      if (cat && cat.regional_packs) {
        installedMaps = cat.regional_packs.filter((p) => p.installed && p.kind === "pmtiles_map");
      }
    } catch (_e) {}

    const quickBtns = [
      { label: "🇵🇹 Lisboa — Alfama & Baixa", lat: 38.7139, lon: -9.1365, zoom: 14.9 },
      { label: "🇵🇹 Porto — Ribeira & Centro", lat: 41.1465, lon: -8.6118, zoom: 14.9 },
      { label: "🇵🇹 Coimbra — Centro", lat: 40.2089, lon: -8.4265, zoom: 14.5 },
      { label: "🗽 NYC — Manhattan & Brooklyn", lat: 40.7420, lon: -73.9890, zoom: 14.7 },
      { label: "🇺🇸 USA — National Network", lat: 39.50, lon: -98.35, zoom: 4.5 },
    ];
    installedMaps.forEach((m) => {
      if (
        m.center &&
        !["map-pt-complete", "map-us-nyc-metro", "map-us-national-overview"].includes(m.pack_id)
      ) {
        quickBtns.push({
          label: `${m.flag} ${m.title.split("—")[0].trim()}`,
          lat: m.center[0],
          lon: m.center[1],
          zoom: m.center[2] || 13.8,
        });
      }
    });

    strip.innerHTML =
      `<span style="font-size:0.78rem;font-weight:700;color:var(--muted);align-self:center">${isPt ? " Ir para Ruas & Bairros:" : " Street & Bairro Quick-Jump:"}</span>` +
      quickBtns
        .map(
          (b) =>
            `<button type="button" class="chip-btn gis-quick-city-btn" data-lat="${b.lat}" data-lon="${b.lon}" data-zoom="${b.zoom}">${escHtml(b.label)}</button>`
        )
        .join("") +
      `<button type="button" class="chip-btn active" id="strip-more-maps-btn">⬇ ${isPt ? "+ Baixar Outros Países / Estados" : "+ Download More Countries / States"}</button>`;

    strip.querySelectorAll(".gis-quick-city-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        flyGisTo(parseFloat(btn.dataset.lat), parseFloat(btn.dataset.lon), parseFloat(btn.dataset.zoom), "streets_topo");
      });
    });
    if ($("strip-more-maps-btn")) {
      $("strip-more-maps-btn").addEventListener("click", () => showSection("packs"));
    }
  }

  function lonToWorldX(lon, zoom) {
    return ((lon + 180.0) / 360.0) * 256.0 * Math.pow(2, zoom);
  }
  function latToWorldY(lat, zoom) {
    const cl = Math.max(-85.0511, Math.min(85.0511, lat));
    const rad = (cl * Math.PI) / 180.0;
    return ((1.0 - Math.log(Math.tan(rad) + 1.0 / Math.cos(rad)) / Math.PI) / 2.0) * 256.0 * Math.pow(2, zoom);
  }
  function worldXToLon(wx, zoom) {
    return (wx / (256.0 * Math.pow(2, zoom))) * 360.0 - 180.0;
  }
  function worldYToLat(wy, zoom) {
    const n = Math.PI - (2.0 * Math.PI * wy) / (256.0 * Math.pow(2, zoom));
    return (180.0 / Math.PI) * Math.atan(0.5 * (Math.exp(n) - Math.exp(-n)));
  }

  function requestGisDraw() {
    if (gis.rafPending) return;
    gis.rafPending = true;
    requestAnimationFrame(() => {
      gis.rafPending = false;
      drawGisCanvas();
    });
  }

  let _gisVectorsPromise = null;
  async function ensureGisVectors() {
    if (gis.vectors) return gis.vectors;
    if (_gisVectorsPromise) return _gisVectorsPromise;
    gis.vectorsLoading = true;
    _gisVectorsPromise = (async () => {
      try {
        const resp = await fetch("/api/maps/world-vectors");
        if (resp.ok) {
          gis.vectors = await resp.json();
          gis.worldNetworkGeoJson = null;
          gis.worldPlacesGeoJson = null;
          syncMapLibreGeoJsonSources();
          requestGisDraw();
        }
      } catch (_e) {
      } finally {
        gis.vectorsLoading = false;
      }
      return gis.vectors;
    })();
    return _gisVectorsPromise;
  }

  function getOrLoadTile(style, z, x, y) {
    const n = 1 << z;
    if (y < 0 || y >= n) return null;
    const wx = ((x % n) + n) % n;
    const key = `${style}:${z}:${wx}:${y}`;
    if (gis.tileCache.has(key)) return gis.tileCache.get(key);
    const img = new Image();
    const rec = { img, loaded: false, failed: false };
    gis.tileCache.set(key, rec);
    if (gis.tileCache.size > 650) {
      const firstKey = gis.tileCache.keys().next().value;
      gis.tileCache.delete(firstKey);
    }
    img.onload = () => {
      rec.loaded = true;
      requestGisDraw();
    };
    img.onerror = () => {
      rec.failed = true;
    };
    img.src =
      style === "mbtiles"
        ? `/api/maps/tiles/${z}/${wx}/${y}`
        : `/api/maps/relief/${encodeURIComponent(style)}/${z}/${wx}/${y}.png`;
    return rec;
  }

  function drawVectorLines(ctx, geomType, coords, toScreen, closeRing) {
    const drawRing = (ring) => {
      if (!ring || ring.length < 2) return;
      let started = false;
      for (let i = 0; i < ring.length; i++) {
        const sx = toScreen.x(ring[i][0]);
        const sy = toScreen.y(ring[i][1]);
        if (!started) {
          ctx.moveTo(sx, sy);
          started = true;
        } else {
          ctx.lineTo(sx, sy);
        }
      }
      if (closeRing) ctx.closePath();
    };
    if (geomType === "LineString") {
      drawRing(coords);
    } else if (geomType === "MultiLineString" || geomType === "Polygon") {
      for (let i = 0; i < coords.length; i++) drawRing(coords[i]);
    } else if (geomType === "MultiPolygon") {
      for (let i = 0; i < coords.length; i++) {
        for (let j = 0; j < coords[i].length; j++) drawRing(coords[i][j]);
      }
    }
  }

  function drawGisCanvas() {
    if (isMapLibreActiveStyle() && gis.mlMap) {
      updateScaleHudReadout();
      return;
    }
    const canvas = $("aegis-gis-canvas");
    const vp = $("gis-viewport");
    if (!canvas || !vp) return;
    const w = vp.clientWidth || 860;
    const h = vp.clientHeight || 540;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    const ctx = canvas.getContext("2d");
    ctx.save();
    ctx.scale(dpr, dpr);

    const isTactical = gis.style === "tactical";
    ctx.fillStyle = isTactical ? "#0f1e30" : "#b8d8f0";
    ctx.fillRect(0, 0, w, h);

    const zInt = Math.max(2, Math.min(13, Math.floor(gis.zoom)));
    const scale = Math.pow(2, gis.zoom - zInt);
    const tileDrawSize = 256.0 * scale;
    const centerWx = lonToWorldX(gis.lon, zInt);
    const centerWy = latToWorldY(gis.lat, zInt);
    const topLeftWx = centerWx - w / (2.0 * scale);
    const topLeftWy = centerWy - h / (2.0 * scale);

    const txMin = Math.floor(topLeftWx / 256.0);
    const tyMin = Math.floor(topLeftWy / 256.0);
    const txMax = Math.floor((topLeftWx + w / scale) / 256.0);
    const tyMax = Math.floor((topLeftWy + h / scale) / 256.0);

    for (let tx = txMin; tx <= txMax; tx++) {
      for (let ty = tyMin; ty <= tyMax; ty++) {
        const dx = (tx * 256.0 - topLeftWx) * scale;
        const dy = (ty * 256.0 - topLeftWy) * scale;
        const rec = getOrLoadTile(gis.style, zInt, tx, ty);
        if (rec && rec.loaded) {
          ctx.drawImage(rec.img, dx, dy, tileDrawSize + 0.6, tileDrawSize + 0.6);
        } else if (zInt > 2) {
          const pz = zInt - 1;
          const ptx = tx >> 1;
          const pty = ty >> 1;
          const n = 1 << pz;
          const pkey = `${gis.style}:${pz}:${((ptx % n) + n) % n}:${pty}`;
          const prec = gis.tileCache.get(pkey);
          if (prec && prec.loaded) {
            const sx = (tx & 1) * 128;
            const sy = (ty & 1) * 128;
            ctx.drawImage(prec.img, sx, sy, 128, 128, dx, dy, tileDrawSize + 0.6, tileDrawSize + 0.6);
          }
        }
      }
    }

    const cWxFull = lonToWorldX(gis.lon, gis.zoom);
    const cWyFull = latToWorldY(gis.lat, gis.zoom);
    const toScreen = {
      x: (lon) => lonToWorldX(lon, gis.zoom) - cWxFull + w * 0.5,
      y: (lat) => latToWorldY(lat, gis.zoom) - cWyFull + h * 0.5,
    };
    const minLonView = worldXToLon(cWxFull - w * 0.55, gis.zoom);
    const maxLonView = worldXToLon(cWxFull + w * 0.55, gis.zoom);
    const maxLatView = worldYToLat(cWyFull - h * 0.55, gis.zoom);
    const minLatView = worldYToLat(cWyFull + h * 0.55, gis.zoom);

    if ($("lyr-grid") && $("lyr-grid").checked) {
      const stepDeg = gis.zoom >= 9 ? 0.25 : gis.zoom >= 7 ? 1.0 : gis.zoom >= 5 ? 2.0 : 10.0;
      ctx.strokeStyle = isTactical ? "rgba(120, 180, 220, 0.16)" : "rgba(35, 65, 95, 0.15)";
      ctx.lineWidth = 0.8;
      ctx.font = "600 10px -apple-system, BlinkMacSystemFont, sans-serif";
      ctx.fillStyle = isTactical ? "rgba(165, 210, 240, 0.65)" : "rgba(35, 60, 88, 0.68)";
      for (let lo = Math.floor(minLonView / stepDeg) * stepDeg; lo <= maxLonView; lo += stepDeg) {
        const sx = toScreen.x(lo);
        ctx.beginPath();
        ctx.moveTo(sx, 0);
        ctx.lineTo(sx, h);
        ctx.stroke();
        ctx.fillText(`${lo.toFixed(stepDeg < 1 ? 2 : 0)}°`, sx + 3, 13);
      }
      for (let la = Math.floor(minLatView / stepDeg) * stepDeg; la <= maxLatView; la += stepDeg) {
        const sy = toScreen.y(la);
        ctx.beginPath();
        ctx.moveTo(0, sy);
        ctx.lineTo(w, sy);
        ctx.stroke();
        ctx.fillText(`${la.toFixed(stepDeg < 1 ? 2 : 0)}°`, 5, sy - 3);
      }
    }

    if (gis.vectors) {
      if ($("lyr-rivers") && $("lyr-rivers").checked && gis.vectors.lakes) {
        ctx.fillStyle = isTactical ? "rgba(38, 108, 165, 0.72)" : "rgba(74, 156, 216, 0.72)";
        ctx.strokeStyle = isTactical ? "rgba(88, 175, 235, 0.85)" : "rgba(38, 112, 174, 0.85)";
        ctx.lineWidth = 0.9;
        for (const lk of gis.vectors.lakes) {
          if (lk.rank > (gis.zoom >= 7 ? 7 : 4)) continue;
          ctx.beginPath();
          drawVectorLines(ctx, lk.type, lk.coords, toScreen, true);
          ctx.fill();
          ctx.stroke();
        }
      }

      if ($("lyr-rivers") && $("lyr-rivers").checked && gis.vectors.rivers) {
        const maxRank = gis.zoom >= 8 ? 9 : gis.zoom >= 6 ? 7 : gis.zoom >= 4.5 ? 5 : 3;
        ctx.strokeStyle = isTactical ? "rgba(78, 176, 240, 0.82)" : "rgba(32, 118, 192, 0.80)";
        for (const rv of gis.vectors.rivers) {
          if (rv.rank > maxRank) continue;
          ctx.lineWidth = rv.rank <= 3 ? 1.9 : rv.rank <= 6 ? 1.25 : 0.85;
          ctx.beginPath();
          drawVectorLines(ctx, rv.type, rv.coords, toScreen, false);
          ctx.stroke();
        }
      }

      if (gis.zoom >= 5.2 && gis.vectors.admin1_lines) {
        ctx.strokeStyle = isTactical ? "rgba(180, 195, 215, 0.22)" : "rgba(80, 75, 70, 0.26)";
        ctx.lineWidth = 0.8;
        ctx.setLineDash([4, 3]);
        ctx.beginPath();
        for (const al of gis.vectors.admin1_lines) {
          drawVectorLines(ctx, al.type, al.coords, toScreen, false);
        }
        ctx.stroke();
        ctx.setLineDash([]);
      }

      if (gis.vectors.countries) {
        ctx.strokeStyle = isTactical ? "rgba(215, 228, 245, 0.68)" : "rgba(52, 62, 74, 0.72)";
        ctx.lineWidth = gis.zoom >= 6 ? 1.35 : 1.0;
        ctx.beginPath();
        for (const c of gis.vectors.countries) {
          drawVectorLines(ctx, c.type, c.coords, toScreen, false);
        }
        ctx.stroke();
      }

      if ($("lyr-roads") && $("lyr-roads").checked && gis.zoom >= 5.0 && gis.vectors.roads) {
        const maxRoadRank = gis.zoom >= 7.5 ? 8 : gis.zoom >= 6 ? 6.5 : 5;
        ctx.strokeStyle = isTactical ? "rgba(245, 176, 66, 0.58)" : "rgba(196, 86, 28, 0.56)";
        ctx.lineWidth = gis.zoom >= 7.5 ? 1.45 : 1.0;
        ctx.beginPath();
        for (const rd of gis.vectors.roads) {
          if (rd.rank > maxRoadRank) continue;
          drawVectorLines(ctx, rd.type, rd.coords, toScreen, false);
        }
        ctx.stroke();
      }

      if ($("lyr-peaks") && $("lyr-peaks").checked && gis.zoom >= 5.3 && gis.vectors.peaks) {
        ctx.font = "600 10px -apple-system, BlinkMacSystemFont, sans-serif";
        for (const pk of gis.vectors.peaks) {
          if (pk.lat < minLatView || pk.lat > maxLatView || pk.lon < minLonView || pk.lon > maxLonView) continue;
          const sx = toScreen.x(pk.lon);
          const sy = toScreen.y(pk.lat);
          ctx.fillStyle = isTactical ? "#ffd166" : "#6b3e26";
          ctx.beginPath();
          ctx.moveTo(sx, sy - 5);
          ctx.lineTo(sx - 4.5, sy + 3.5);
          ctx.lineTo(sx + 4.5, sy + 3.5);
          ctx.closePath();
          ctx.fill();
          if (gis.zoom >= 6.2) {
            const lbl = `${pk.name} (${pk.elev_m}m)`;
            ctx.strokeStyle = isTactical ? "rgba(12,18,28,0.85)" : "rgba(255,255,255,0.88)";
            ctx.lineWidth = 2.6;
            ctx.strokeText(lbl, sx + 7, sy + 3);
            ctx.fillText(lbl, sx + 7, sy + 3);
          }
        }
      }

      if ($("lyr-places") && $("lyr-places").checked && gis.vectors.places) {
        const boxes = [];
        const minPop = gis.zoom >= 8.5 ? 0 : gis.zoom >= 7 ? 35000 : gis.zoom >= 5.5 ? 140000 : gis.zoom >= 4 ? 650000 : 2500000;
        for (const pl of gis.vectors.places) {
          if (pl.lat < minLatView || pl.lat > maxLatView || pl.lon < minLonView || pl.lon > maxLonView) continue;
          if (!pl.capital && pl.pop < minPop) continue;
          const sx = toScreen.x(pl.lon);
          const sy = toScreen.y(pl.lat);
          const bw = pl.name.length * 6.5 + 16;
          const bh = 15;
          let collide = false;
          for (let k = 0; k < boxes.length; k++) {
            if (Math.abs(boxes[k][0] - sx) < (boxes[k][2] + bw) * 0.5 && Math.abs(boxes[k][1] - sy) < 15) {
              collide = true;
              break;
            }
          }
          if (collide) continue;
          boxes.push([sx, sy, bw, bh]);

          ctx.fillStyle = pl.capital ? "#c62828" : isTactical ? "#e6eef8" : "#1d2733";
          ctx.beginPath();
          ctx.arc(sx, sy, pl.capital ? 3.8 : 2.5, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "#ffffff";
          ctx.lineWidth = 1.1;
          ctx.stroke();

          ctx.font = pl.capital || pl.pop > 600000 ? "700 11.5px -apple-system, sans-serif" : "600 10.2px -apple-system, sans-serif";
          ctx.strokeStyle = isTactical ? "rgba(10, 15, 24, 0.88)" : "rgba(255, 255, 255, 0.90)";
          ctx.lineWidth = 3.0;
          ctx.strokeText(pl.name, sx + 6, sy + 3.5);
          ctx.fillStyle = isTactical ? "#f0f5fc" : "#18202c";
          ctx.fillText(pl.name, sx + 6, sy + 3.5);
        }
      }
    }

    if (state.activeHazardFeatures && state.activeHazardFeatures.length) {
      for (const hf of state.activeHazardFeatures) {
        const g = hf.geometry || {};
        const pr = hf.properties || {};
        if (g.type === "Polygon" && g.coordinates && g.coordinates[0]) {
          ctx.save();
          ctx.beginPath();
          drawVectorLines(ctx, "Polygon", g.coordinates, toScreen, true);
          ctx.fillStyle = pr.fill_color || "#dc2626";
          ctx.globalAlpha = pr.fill_opacity != null ? pr.fill_opacity : 0.24;
          ctx.fill();
          ctx.globalAlpha = 0.92;
          ctx.strokeStyle = pr.stroke_color || "#991b1b";
          ctx.lineWidth = 2.0;
          ctx.setLineDash([5, 4]);
          ctx.stroke();
          ctx.restore();
        } else if (g.type === "Point" && g.coordinates) {
          const sx = toScreen.x(g.coordinates[0]);
          const sy = toScreen.y(g.coordinates[1]);
          ctx.fillStyle = pr.fill_color || "#0071e3";
          ctx.beginPath();
          ctx.arc(sx, sy, 7.2, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = "#ffffff";
          ctx.lineWidth = 2.2;
          ctx.stroke();
          if (pr.label) {
            ctx.font = "700 11px -apple-system, sans-serif";
            ctx.strokeStyle = isTactical ? "rgba(10,14,22,0.92)" : "rgba(255,255,255,0.95)";
            ctx.lineWidth = 3.0;
            ctx.strokeText(pr.label, sx + 10, sy + 4);
            ctx.fillStyle = isTactical ? "#fde68a" : "#111827";
            ctx.fillText(pr.label, sx + 10, sy + 4);
          }
        }
      }
    }

    const routeLatLons = gis.measurePts.length >= 2 ? gis.measurePts : state.activeRouteCoords;
    if (routeLatLons && routeLatLons.length >= 2) {
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 5.0;
      ctx.beginPath();
      routeLatLons.forEach((pt, idx) => {
        const sx = toScreen.x(pt[1]);
        const sy = toScreen.y(pt[0]);
        if (idx === 0) ctx.moveTo(sx, sy);
        else ctx.lineTo(sx, sy);
      });
      ctx.stroke();

      ctx.strokeStyle = "#0071e3";
      ctx.lineWidth = 3.0;
      ctx.setLineDash([8, 5]);
      ctx.stroke();
      ctx.setLineDash([]);

      routeLatLons.forEach((pt) => {
        const sx = toScreen.x(pt[1]);
        const sy = toScreen.y(pt[0]);
        ctx.fillStyle = "#0071e3";
        ctx.beginPath();
        ctx.arc(sx, sy, 4.5, 0, Math.PI * 2);
        ctx.fill();
      });
    }

    if (!$("lyr-waypoints") || $("lyr-waypoints").checked) {
      for (const f of state.waypointsCache) {
        const [lon, lat] = f.geometry.coordinates;
        if (lat < minLatView - 2 || lat > maxLatView + 2 || lon < minLonView - 2 || lon > maxLonView + 2) continue;
        const sx = toScreen.x(lon);
        const sy = toScreen.y(lat);
        const col = CAT_COLORS[f.properties.category] || "#c62828";

        ctx.fillStyle = col;
        ctx.beginPath();
        ctx.arc(sx, sy, 6.8, 0, Math.PI * 2);
        ctx.fill();
        ctx.lineWidth = 2.0;
        ctx.strokeStyle = "#ffffff";
        ctx.stroke();

        const shortName = (f.properties.name || "").split("—")[0].trim().slice(0, 30);
        ctx.font = "700 11px -apple-system, BlinkMacSystemFont, sans-serif";
        ctx.strokeStyle = isTactical ? "rgba(10,14,22,0.9)" : "rgba(255,255,255,0.94)";
        ctx.lineWidth = 3.2;
        ctx.strokeText(shortName, sx + 9, sy + 4);
        ctx.fillStyle = isTactical ? "#ffd166" : col;
        ctx.fillText(shortName, sx + 9, sy + 4);
      }
    }

    ctx.save();
    ctx.translate(28, 28);
    ctx.fillStyle = "rgba(20, 25, 34, 0.78)";
    ctx.beginPath();
    ctx.arc(0, 0, 17, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#ff4d4f";
    ctx.beginPath();
    ctx.moveTo(0, -12);
    ctx.lineTo(4.5, 3);
    ctx.lineTo(0, 0);
    ctx.lineTo(-4.5, 3);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.font = "700 8.5px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("N", 0, 13);
    ctx.restore();

    ctx.restore();

    updateScaleHudReadout();
  }

  function renderElevationChart(prof) {
    const box = $("route-elevation-box");
    const chart = $("route-elevation-chart");
    const sum = $("route-elevation-summary");
    if (!box || !chart || !prof || !prof.samples || prof.samples.length < 2) return;
    box.style.display = "block";
    sum.textContent = `${prof.total_distance_km} km · +${prof.ascent_m} m / -${prof.descent_m} m · ~${prof.estimated_foot_hours} h foot · 💧 ${prof.recommended_water_liters} L`;

    const pts = prof.samples;
    const minE = Math.min(...pts.map((p) => p.elevation_m));
    const maxE = Math.max(minE + 25, ...pts.map((p) => p.elevation_m));
    const W = 760;
    const H = 150;
    const padL = 46;
    const padR = 16;
    const padT = 14;
    const padB = 26;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const coords = pts.map((p, i) => {
      const x = padL + (i / (pts.length - 1)) * plotW;
      const y = padT + plotH - ((p.elevation_m - minE) / (maxE - minE)) * plotH;
      return [x, y];
    });
    const linePath = coords.map((c, i) => `${i === 0 ? "M" : "L"}${c[0].toFixed(1)},${c[1].toFixed(1)}`).join(" ");
    const areaPath = `${linePath} L${(padL + plotW).toFixed(1)},${(padT + plotH).toFixed(1)} L${padL},${(padT + plotH).toFixed(1)} Z`;

    chart.innerHTML =
      `<svg viewBox="0 0 ${W} ${H}" width="100%" style="max-height:165px;display:block">` +
      `<path d="${areaPath}" fill="rgba(0, 113, 227, 0.18)" />` +
      `<path d="${linePath}" fill="none" stroke="#0071e3" stroke-width="2.4" />` +
      `<text x="6" y="${padT + 8}" font-size="10.5" fill="currentColor" font-weight="600">${Math.round(maxE)} m</text>` +
      `<text x="6" y="${padT + plotH}" font-size="10.5" fill="currentColor">${Math.round(minE)} m</text>` +
      `<text x="${padL}" y="${H - 6}" font-size="10.5" fill="currentColor">0 km</text>` +
      `<text x="${W - padR}" y="${H - 6}" text-anchor="end" font-size="10.5" fill="currentColor">${prof.total_distance_km} km</text>` +
      `</svg>`;
  }

  function flyGisToActiveCountry() {
    const c = getCountryObj(state.country);
    if (c && c.code === "PT") {
      // Default Portugal view right onto Lisbon street & neighborhood level, or fit country when clicked
      flyGisTo(38.7169, -9.1395, 13.6);
    } else if (c && c.code === "US") {
      flyGisTo(40.7420, -73.9890, 13.6);
    } else if (c && c.map_view) {
      flyGisTo(c.map_view.lat, c.map_view.lon, c.map_view.zoom);
    }
    if ($("wp-lat")) $("wp-lat").value = gis.lat.toFixed(4);
    if ($("wp-lon")) $("wp-lon").value = gis.lon.toFixed(4);
    if ($("sec-maps") && $("sec-maps").classList.contains("active")) {
      loadOfflineMap(false);
    }
  }

  function initGisInteractions() {
    if (gis.initialized) return;
    const canvas = $("aegis-gis-canvas");
    if (!canvas) return;
    gis.initialized = true;

    const screenToLatLon = (clientX, clientY) => {
      const rect = canvas.getBoundingClientRect();
      const sx = clientX - rect.left;
      const sy = clientY - rect.top;
      const cWx = lonToWorldX(gis.lon, gis.zoom);
      const cWy = latToWorldY(gis.lat, gis.zoom);
      return {
        lat: worldYToLat(cWy + (sy - rect.height * 0.5), gis.zoom),
        lon: worldXToLon(cWx + (sx - rect.width * 0.5), gis.zoom),
      };
    };

    canvas.addEventListener("mousedown", (ev) => {
      gis.dragging = true;
      gis.dragMoved = false;
      gis.lastX = ev.clientX;
      gis.lastY = ev.clientY;
    });
    window.addEventListener("mouseup", () => {
      gis.dragging = false;
    });
    canvas.addEventListener("mousemove", (ev) => {
      if (gis.dragging) {
        const dx = ev.clientX - gis.lastX;
        const dy = ev.clientY - gis.lastY;
        if (Math.abs(dx) > 2 || Math.abs(dy) > 2) gis.dragMoved = true;
        gis.lastX = ev.clientX;
        gis.lastY = ev.clientY;
        const nWx = lonToWorldX(gis.lon, gis.zoom) - dx;
        const nWy = latToWorldY(gis.lat, gis.zoom) - dy;
        gis.lon = ((worldXToLon(nWx, gis.zoom) + 540) % 360) - 180;
        gis.lat = Math.max(-82, Math.min(82, worldYToLat(nWy, gis.zoom)));
        requestGisDraw();
      }
      const pos = screenToLatLon(ev.clientX, ev.clientY);
      const now = performance.now();
      if (now - gis.lastElevTs > 180) {
        gis.lastElevTs = now;
        fetch(`/api/maps/elevation?lat=${pos.lat.toFixed(5)}&lon=${pos.lon.toFixed(5)}`)
          .then((r) => (r.ok ? r.json() : null))
          .then((d) => {
            if (d && $("gis-cursor-readout")) {
              const ns = d.lat >= 0 ? "N" : "S";
              const ew = d.lon >= 0 ? "E" : "W";
              const utm = d.utm ? `UTM ${d.utm.utm_zone} ${Math.round(d.utm.easting_m)}E ${Math.round(d.utm.northing_m)}N` : "";
              $("gis-cursor-readout").textContent = `WGS84: ${Math.abs(d.lat).toFixed(4)}° ${ns}, ${Math.abs(d.lon).toFixed(4)}° ${ew} · ${utm} · Elev: ${d.elevation_m} m ASL`;
            }
          })
          .catch(() => {});
      }
    });

    canvas.addEventListener("click", async (ev) => {
      if (gis.dragMoved) return;
      const pos = screenToLatLon(ev.clientX, ev.clientY);
      await handleGisMapClickAt(pos.lat, pos.lon);
    });

    canvas.addEventListener("dblclick", (ev) => {
      if (gis.toolMode !== "pan") return;
      const pos = screenToLatLon(ev.clientX, ev.clientY);
      gis.lat = pos.lat;
      gis.lon = pos.lon;
      gis.zoom = Math.min(14.5, gis.zoom + 1.0);
      requestGisDraw();
    });

    canvas.addEventListener(
      "wheel",
      (ev) => {
        ev.preventDefault();
        const rect = canvas.getBoundingClientRect();
        const mx = ev.clientX - rect.left - rect.width * 0.5;
        const my = ev.clientY - rect.top - rect.height * 0.5;
        const beforeLat = worldYToLat(latToWorldY(gis.lat, gis.zoom) + my, gis.zoom);
        const beforeLon = worldXToLon(lonToWorldX(gis.lon, gis.zoom) + mx, gis.zoom);
        const delta = ev.deltaY < 0 ? 0.35 : -0.35;
        gis.zoom = Math.max(2.0, Math.min(14.5, gis.zoom + delta));
        gis.lon = worldXToLon(lonToWorldX(beforeLon, gis.zoom) - mx, gis.zoom);
        gis.lat = Math.max(-82, Math.min(82, worldYToLat(latToWorldY(beforeLat, gis.zoom) - my, gis.zoom)));
        requestGisDraw();
      },
      { passive: false }
    );

    if ($("gis-zoom-in-btn")) {
      $("gis-zoom-in-btn").addEventListener("click", () => {
        if (isMapLibreActiveStyle() && gis.mlMap) gis.mlMap.zoomIn();
        else flyGisTo(gis.lat, gis.lon, Math.min(18.5, gis.zoom + 0.9));
      });
    }
    if ($("gis-zoom-out-btn")) {
      $("gis-zoom-out-btn").addEventListener("click", () => {
        if (isMapLibreActiveStyle() && gis.mlMap) gis.mlMap.zoomOut();
        else flyGisTo(gis.lat, gis.lon, Math.max(2.0, gis.zoom - 0.9));
      });
    }
    if ($("gis-pitch-btn")) {
      $("gis-pitch-btn").addEventListener("click", () => {
        if (isMapLibreActiveStyle() && gis.mlMap) {
          const nextPitch = gis.mlMap.getPitch() > 15 ? 0 : 52;
          gis.mlMap.easeTo({ pitch: nextPitch, zoom: Math.max(gis.mlMap.getZoom(), nextPitch > 0 ? 15.0 : gis.mlMap.getZoom()) });
        }
      });
    }
    if ($("gis-fit-country-btn")) {
      $("gis-fit-country-btn").addEventListener("click", () => {
        const c = getCountryObj(state.country);
        if (c && c.map_view) flyGisTo(c.map_view.lat, c.map_view.lon, c.map_view.zoom);
      });
    }
    if ($("gis-world-btn")) $("gis-world-btn").addEventListener("click", () => flyGisTo(22, 5, 2.3));
    if ($("gis-fullscreen-btn")) {
      $("gis-fullscreen-btn").addEventListener("click", () => {
        $("aegis-gis-workstation").classList.toggle("gis-fullscreen");
        setTimeout(() => {
          if (gis.mlMap) gis.mlMap.resize();
          requestGisDraw();
        }, 70);
      });
    }
    if ($("gis-style-select")) {
      $("gis-style-select").addEventListener("change", (ev) => {
        gis.style = ev.target.value;
        ensureMapLibreEngine();
        if (!isMapLibreActiveStyle()) {
          gis.zoom = Math.min(14.5, gis.zoom);
          requestGisDraw();
        } else if (gis.mlMap) {
          gis.mlMap.jumpTo({ center: [gis.lon, gis.lat], zoom: gis.zoom });
        }
      });
    }
    if ($("gis-tool-mode")) {
      $("gis-tool-mode").addEventListener("change", (ev) => {
        gis.toolMode = ev.target.value;
        canvas.style.cursor = gis.toolMode === "pan" ? "grab" : "crosshair";
        if (gis.mlMap) {
          gis.mlMap.getCanvas().style.cursor = gis.toolMode === "pan" ? "" : "crosshair";
        }
      });
    }
    if ($("gis-clear-measure-btn")) {
      $("gis-clear-measure-btn").addEventListener("click", () => {
        gis.measurePts = [];
        state.activeRouteCoords = null;
        state.activeHazardFeatures = [];
        $("gis-clear-measure-btn").style.display = "none";
        if ($("route-elevation-box")) $("route-elevation-box").style.display = "none";
        setGisSearchStatus("", false);
        syncMapLibreGeoJsonSources();
        requestGisDraw();
      });
    }
    if ($("gis-coverage-pill")) {
      $("gis-coverage-pill").addEventListener("click", () => showSection("packs"));
    }

    const normFold = (s) =>
      String(s || "")
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLowerCase()
        .trim();

    const runPlaceSearch = async () => {
      const q = ($("gis-place-search").value || "").trim();
      if (!q) return;
      const coordMatch = q.match(/^\s*(-?\d+(?:\.\d+)?)\s*[,;\s]\s*(-?\d+(?:\.\d+)?)\s*$/);
      if (coordMatch) {
        const la = parseFloat(coordMatch[1]);
        const lo = parseFloat(coordMatch[2]);
        flyGisTo(la, lo, Math.max(gis.zoom, 14.2));
        setGisSearchStatus(`📍 ${la.toFixed(4)}°, ${lo.toFixed(4)}°`, false);
        return;
      }
      if (!gis.vectors) {
        await ensureGisVectors();
      }
      const needle = normFold(q);
      const candidates = [];

      // 0. High-detail neighborhoods (bairros) & city street hubs
      for (const hub of QUICK_STREET_HUBS) {
        const hName = normFold(hub.name);
        const matchedAlias = (hub.aliases || []).some((a) => normFold(a).includes(needle) || needle.includes(normFold(a)));
        if (hName.includes(needle) || matchedAlias) {
          let sc = 9000 + (hName === needle || (hub.aliases || []).includes(needle) ? 8000 : 0);
          if (hub.country === state.country) sc += 3000;
          candidates.push({ label: hub.name, lat: hub.lat, lon: hub.lon, zoom: hub.zoom, score: sc });
        }
      }

      // 1. Check active waypoints & landmarks
      for (const f of state.waypointsCache || []) {
        const rawNm = (f.properties && f.properties.name) || "";
        const nm = normFold(rawNm);
        if (nm && nm.includes(needle)) {
          let sc = 4500 + (nm.startsWith(needle) ? 2500 : 0) + (nm === needle ? 5000 : 0);
          candidates.push({ label: rawNm.split("—")[0].trim(), lat: f.geometry.coordinates[1], lon: f.geometry.coordinates[0], zoom: 14.4, score: sc });
        }
      }

      // 2. Rank 6,125 offline cities & 644 mountain peaks
      if (gis.vectors) {
        const actCountry = (state.country === "UK" ? "GB" : state.country) || "PT";
        for (const p of gis.vectors.places || []) {
          const nm = normFold(p.name);
          if (!nm || !nm.includes(needle)) continue;
          let sc = Math.log10(Math.max(10, p.pop || 10)) * 220;
          if (nm === needle) sc += 10000;
          else if (nm.startsWith(needle)) sc += 3000;
          if (p.country === actCountry) sc += 5000;
          if (p.capital) sc += 600;
          candidates.push({ label: `${p.name} (${p.country || ""})`, lat: p.lat, lon: p.lon, zoom: 13.8, score: sc });
        }
        for (const pk of gis.vectors.peaks || []) {
          const nm = normFold(pk.name);
          if (!nm || !nm.includes(needle)) continue;
          let sc = 3500 + (nm === needle ? 9000 : nm.startsWith(needle) ? 2500 : 0);
          candidates.push({ label: `▲ ${pk.name} (${pk.elev_m}m)`, lat: pk.lat, lon: pk.lon, zoom: 11.5, score: sc });
        }
      }

      if (candidates.length) {
        candidates.sort((a, b) => b.score - a.score);
        const best = candidates[0];
        const tier = getInstalledPackTierAt(best.lat, best.lon);
        const smartZoom =
          tier === "street"
            ? best.zoom
            : tier === "macro"
            ? Math.min(best.zoom, 10.4)
            : Math.min(best.zoom, 8.8);
        flyGisTo(best.lat, best.lon, smartZoom);
        setGisSearchStatus(`✓ ${best.label}`, false);
      } else {
        setGisSearchStatus(`No offline match for "${q}" — try city or lat,lon`, true);
      }
    };
    if ($("gis-place-go-btn")) $("gis-place-go-btn").addEventListener("click", runPlaceSearch);
    if ($("gis-place-search")) {
      $("gis-place-search").addEventListener("keydown", (ev) => {
        if (ev.key === "Enter") runPlaceSearch();
      });
    }

    ["lyr-buildings", "lyr-pois", "lyr-rivers", "lyr-roads", "lyr-places", "lyr-peaks", "lyr-grid", "lyr-waypoints"].forEach((id) => {
      if ($(id)) {
        $(id).addEventListener("change", () => {
          syncMapLibreLayerVisibility();
          requestGisDraw();
        });
      }
    });
    window.addEventListener("resize", () => {
      if (gis.mlMap) gis.mlMap.resize();
      requestGisDraw();
    });
  }

  async function loadOfflineMap(fitCountryIfFirst) {
    initGisInteractions();
    ensureGisVectors();
    if (fitCountryIfFirst && !gis._fittedOnce) {
      gis._fittedOnce = true;
      const c = getCountryObj(state.country);
      if (c && c.code === "PT") {
        gis.lat = 38.7169;
        gis.lon = -9.1395;
        gis.zoom = 13.8;
      } else if (c && c.code === "US") {
        gis.lat = 40.7420;
        gis.lon = -73.9890;
        gis.zoom = 13.8;
      } else if (c && c.map_view) {
        gis.lat = c.map_view.lat;
        gis.lon = c.map_view.lon;
        gis.zoom = c.map_view.zoom;
      }
    }
    const initLat = gis.lat;
    const initLon = gis.lon;
    const initZoom = gis.zoom;
    ensureMapLibreEngine();
    if (isMapLibreActiveStyle() && gis.mlMap) {
      gis.mlMap.resize();
      gis.lat = initLat;
      gis.lon = initLon;
      gis.zoom = initZoom;
      gis.mlMap.jumpTo({ center: [initLon, initLat], zoom: initZoom });
    }
    fetch("/api/maps/pmtiles")
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d && Array.isArray(d.pmtiles)) {
          gis.pmtilesPacks = d.pmtiles;
          updateGisCoverageBadge();
        }
      })
      .catch(() => {});
    renderInstalledStreetMapsStrip();

    const resp = await fetch(`/api/maps/geojson?country=${encodeURIComponent(state.country || "PT")}`);
    const geo = await resp.json();
    state.waypointsCache = geo.features || [];
    syncMapLibreGeoJsonSources();
    $("map-vintage-banner").innerHTML =
      `<strong>${escHtml(geo.metadata.region || "")} · Map Vintage: ${escHtml(geo.metadata.map_vintage_date)} (${escHtml(geo.metadata.datum)})</strong> — ${escHtml(geo.metadata.currency_warning)}`;

    $("wp-list").innerHTML = state.waypointsCache
      .map((f) => {
        const wid = f.properties.waypoint_id || f.id;
        const isUserWp = String(wid).startsWith("WP-USR-") || String(wid).startsWith("WP-GPX-");
        return (
          `<div class="node-step" style="padding:8px 11px;margin-bottom:6px;display:flex;justify-content:space-between;align-items:center;gap:6px">` +
          `<div style="cursor:pointer" class="wp-fly-item" data-lat="${f.geometry.coordinates[1]}" data-lon="${f.geometry.coordinates[0]}">` +
          `<strong>${escHtml(f.properties.name)}</strong> <span class="pill pill-muted">${escHtml(f.properties.category)}</span><br/>` +
          `<small style="color:var(--muted)">${f.geometry.coordinates[1].toFixed(4)}°N, ${f.geometry.coordinates[0].toFixed(4)}°E · UTM ${escHtml(f.properties.utm.utm_zone)}</small></div>` +
          (isUserWp ? `<button type="button" class="btn btn-danger btn-sm wp-del-btn" data-id="${escHtml(wid)}">✕</button>` : "") +
          `</div>`
        );
      })
      .join("");

    $("wp-list").querySelectorAll(".wp-fly-item").forEach((el) => {
      el.addEventListener("click", () => {
        flyGisTo(parseFloat(el.dataset.lat), parseFloat(el.dataset.lon), Math.max(gis.zoom, 14.5));
      });
    });
    $("wp-list").querySelectorAll(".wp-del-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        await fetch(`/api/maps/waypoints/${encodeURIComponent(b.dataset.id)}`, { method: "DELETE" });
        loadOfflineMap(false);
      });
    });

    const opts = state.waypointsCache
      .map((f) => `<option value="${escHtml(f.properties.waypoint_id || f.id)}">${escHtml(f.properties.name)}</option>`)
      .join("");
    $("route-origin-sel").innerHTML = opts;
    $("route-dest-sel").innerHTML = opts;
    if (state.waypointsCache.length >= 2) {
      $("route-dest-sel").selectedIndex = 1;
    }
    updateScaleHudReadout();
    requestGisDraw();
  }

  $("add-wp-btn").addEventListener("click", async () => {
    const name = $("wp-name").value.trim();
    if (!name) return;
    const la = parseFloat($("wp-lat").value);
    const lo = parseFloat($("wp-lon").value);
    await fetch("/api/maps/waypoints", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        waypoint_id: "WP-USR-" + Date.now().toString().slice(-5),
        name,
        category: $("wp-cat").value,
        lat: la,
        lon: lo,
      }),
    });
    $("wp-name").value = "";
    flyGisTo(la, lo, Math.max(gis.zoom, 14.2));
    loadOfflineMap(false);
  });

  $("calc-route-btn").addEventListener("click", async () => {
    const orig = $("route-origin-sel").value;
    const dest = $("route-dest-sel").value;
    if (!orig || !dest) return;
    const resp = await fetch(`/api/maps/route?origin=${encodeURIComponent(orig)}&dest=${encodeURIComponent(dest)}`);
    const r = await resp.json();
    const g = r.geodesy || r;
    const f1 = state.waypointsCache.find((f) => (f.properties.waypoint_id || f.id) === orig);
    const f2 = state.waypointsCache.find((f) => (f.properties.waypoint_id || f.id) === dest);
    if (f1 && f2) {
      const c1 = [f1.geometry.coordinates[1], f1.geometry.coordinates[0]];
      const c2 = [f2.geometry.coordinates[1], f2.geometry.coordinates[0]];
      state.activeRouteCoords = [c1, c2];
      gis.measurePts = [];
      syncMapLibreGeoJsonSources();
      flyGisTo((c1[0] + c2[0]) * 0.5, (c1[1] + c2[1]) * 0.5, Math.min(gis.zoom, 11.5));

      const profResp = await fetch("/api/maps/elevation-profile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ coordinates: [c1, c2], samples: 80 }),
      });
      if (profResp.ok) renderElevationChart(await profResp.json());
    }
    const distKm = g.straight_line_distance_km != null ? g.straight_line_distance_km : g.distance_km;
    const brg = g.initial_true_bearing_deg != null ? g.initial_true_bearing_deg : g.initial_bearing_deg;
    const footH = g.estimated_walking_hours_naismith != null ? g.estimated_walking_hours_naismith : g.estimated_foot_hours;
    $("route-output").innerHTML =
      `<div class="callout callout-info" style="margin:0">` +
      `<strong>Straight Geodesic Distance:</strong> ${escHtml(distKm)} km · <strong>Forward Azimuth:</strong> ${escHtml(brg)}°<br/>` +
      `<strong>Est. Foot March (Naismith):</strong> ~${escHtml(footH)} h · <small>${escHtml(r.currency_warning || "")}</small>` +
      `</div>`;
  });

  $("gpx-import-input").addEventListener("change", async (ev) => {
    const f = ev.target.files[0];
    if (!f) return;
    const ext = (f.name.split(".").pop() || "").toLowerCase();
    if (ext === "mbtiles" || ext === "pmtiles") {
      const fd = new FormData();
      fd.append("file", f);
      const resp = await fetch("/api/maps/upload-pack", { method: "POST", body: fd });
      const d = await resp.json();
      const msgText = resp.ok
        ? `✓ Installed offline street/vector archive ${d.filename} (${d.size_mb} MB) — active immediately!`
        : `Map pack import failed: ${d.detail || ""}`;
      if ($("gpx-import-msg")) $("gpx-import-msg").textContent = msgText;
      setGisSearchStatus(msgText, !resp.ok);
      if (resp.ok) {
        await fetchPacksCatalog(state.country, state.lang);
        loadOfflineMap(false);
        if (gis.mlMap && gis.mlMap.getSource("protomaps_osm")) {
          gis.mlMap.getSource("protomaps_osm").setTiles([`${window.location.origin}/api/maps/vector-tiles/{z}/{x}/{y}.pbf`]);
        }
      }
      return;
    }
    const text = await f.text();
    const resp = await fetch("/api/maps/gpx/import", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ gpx_xml: text }),
    });
    const d = await resp.json();
    const gpxMsg = resp.ok ? `✓ Imported ${d.imported_count} GPX waypoints` : "GPX import failed";
    if ($("gpx-import-msg")) $("gpx-import-msg").textContent = gpxMsg;
    setGisSearchStatus(gpxMsg, !resp.ok);
    loadOfflineMap(false);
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
  // 9A. Multi-Device LAN Hosting, Cross-Platform Setup (Win/Linux/macOS) & Migration Hub
  // =========================================================================
  let _deploymentGuideCache = null;
  let _activeSetupOs = "macos";

  function activateLanHubTab(tabId) {
    document.querySelectorAll("#lan-hub-tabs .chip-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.lantab === tabId);
    });
    document.querySelectorAll(".lan-hub-pane").forEach((p) => {
      p.style.display = p.id === `lan-hub-pane-${tabId}` ? "block" : "none";
    });
  }

  if ($("lan-hub-tabs")) {
    $("lan-hub-tabs").querySelectorAll(".chip-btn").forEach((btn) => {
      btn.addEventListener("click", () => activateLanHubTab(btn.dataset.lantab));
    });
  }

  function renderSetupOsDetail(guide) {
    const box = $("setup-os-detail-box");
    if (!box || !guide || !guide.new_computer_setup_by_os) return;
    const isPt = state.lang.toLowerCase().startsWith("pt");
    const spec = guide.new_computer_setup_by_os[_activeSetupOs] || guide.new_computer_setup_by_os.macos;
    box.innerHTML =
      `<h3 style="margin:0 0 8px 0">${escHtml(spec.label)}</h3>` +
      `<div class="grid" style="margin-top:0; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr))">` +
      `<div class="node-step" style="margin:0">` +
      `<strong>🌐 ${isPt ? "Opção A — Setup 1-Comando (Com Internet / Pré-Crise)" : "Option A — 1-Command Turnkey Setup (While Online)"}</strong>` +
      `<pre class="output" style="margin-top:8px; font-size:0.80rem; white-space:pre-wrap">${escHtml(spec.online_setup)}</pre>` +
      `</div>` +
      `<div class="node-step" style="margin:0">` +
      `<strong>🔌 ${isPt ? "Opção B — Setup 100% Air-Gapped via USB exFAT (Zero Internet)" : "Option B — 100% Air-Gapped Setup via exFAT USB (Zero Internet)"}</strong>` +
      `<pre class="output" style="margin-top:8px; font-size:0.80rem; white-space:pre-wrap">${escHtml(spec.airgapped_usb_setup)}</pre>` +
      `</div>` +
      `</div>`;
  }

  if ($("setup-os-tabs")) {
    $("setup-os-tabs").querySelectorAll(".chip-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        _activeSetupOs = btn.dataset.setupos || "macos";
        $("setup-os-tabs").querySelectorAll(".chip-btn").forEach((b) => b.classList.toggle("active", b === btn));
        if (_deploymentGuideCache) renderSetupOsDetail(_deploymentGuideCache);
      });
    });
  }

  async function loadDeploymentAndLanHub() {
    const isPt = state.lang.toLowerCase().startsWith("pt");
    if ($("plans-phone-html-btn")) {
      $("plans-phone-html-btn").href = `/api/plans/phone-companion.html?country=${encodeURIComponent(state.country || "PT")}`;
    }
    try {
      const resp = await fetch("/api/system/deployment-guide");
      if (!resp.ok) return;
      const g = await resp.json();
      _deploymentGuideCache = g;

      // Tab 1: LAN Host & Pairing QR
      const lanBox = $("lan-host-live-box");
      if (lanBox) {
        const scheme = `${window.location.protocol}//`;
        const ipsHtml = (g.detected_lan_ips || []).length
          ? g.detected_lan_ips.map((ip) => `<code>${scheme}${escHtml(ip)}:${escHtml(g.port)}</code>`).join(" · ")
          : `<code>${scheme}192.168.77.1:${escHtml(g.port)}</code> (${isPt ? "atribua IP estático ou ligue ao Wi-Fi" : "assign static IP or join local Wi-Fi"})`;
        const statusBanner = g.allow_lan_active
          ? `<div class="callout callout-action" style="margin-top:0"><strong>🟢 ${isPt ? "MODO SERVIDOR LAN ATIVO" : "LAN HOST MODE ACTIVE"} (0.0.0.0:${escHtml(g.port)})</strong> — ${isPt ? "Outros telemóveis e computadores na mesma rede já podem conectar!" : "Phones, tablets, and other computers on the same network can connect right now!"}` +
            (g.lan_token ? `<div style="margin-top:6px">${isPt ? "Token de Acesso LAN:" : "LAN Access Token:"} <code>${escHtml(g.lan_token)}</code></div>` : "") +
            `</div>`
          : `<div class="callout callout-warn" style="margin-top:0"><strong>🔒 ${isPt ? "MODO ISOLADO LOCALHOST ATIVO (127.0.0.1)" : "LOCALHOST-ONLY MODE ACTIVE (127.0.0.1)"}</strong> — ${isPt ? "Por segurança (Lei 8.7), o AEGIS inicia bloqueado apenas para este computador. Para permitir que outros telemóveis/PCs na rede acedam, inicie com <code>--lan</code> / <code>-Lan</code> abaixo:" : "By default (Law 8.7), AEGIS binds strictly to 127.0.0.1. To let phones or other computers on your network connect, restart with <code>--lan</code> / <code>-Lan</code> below:"}</div>`;

        lanBox.innerHTML =
          statusBanner +
          `<div style="display:grid; grid-template-columns:170px 1fr; gap:16px; align-items:start; margin-top:10px">` +
          `<div style="text-align:center; background:var(--surface-alt); padding:10px; border-radius:12px; border:1px solid var(--border)">` +
          `<img src="/api/lan/pairing-qr.svg?ts=${Date.now()}" alt="Offline LAN Pairing QR" style="width:146px; height:146px; display:block; margin:0 auto; background:#fff; border-radius:8px; padding:4px" />` +
          `<small style="display:block; margin-top:6px; color:var(--muted); font-size:0.74rem">${isPt ? "QR de Emparelhamento Offline" : "Offline LAN Pairing QR"}</small>` +
          `</div>` +
          `<div>` +
          `<div style="margin-bottom:8px"><strong>${isPt ? "IPs Locais Detetados neste Computador:" : "Detected Local LAN IPv4s on This Host:"}</strong> ${ipsHtml}</div>` +
          `<div style="font-size:0.84rem; margin-bottom:4px"><strong>1. ${isPt ? "Iniciar o AEGIS em Modo Rede Local (LAN):" : "Start AEGIS in Multi-Device LAN Mode:"}</strong></div>` +
          `<pre class="output" style="margin:0 0 8px 0; font-size:0.79rem; white-space:pre-wrap">macOS / Linux:  ${escHtml(g.lan_start_commands.macos)}\nWindows (PS):   ${escHtml(g.lan_start_commands.windows_powershell)}</pre>` +
          `<div style="font-size:0.84rem; margin-bottom:4px"><strong>2. ${isPt ? "Libertar Porta 8421 na Firewall do Host (se necessário):" : "Allow TCP Port 8421 in Host Firewall (if client times out):"}</strong></div>` +
          `<pre class="output" style="margin:0; font-size:0.78rem; white-space:pre-wrap">Windows (Admin PS): ${escHtml(g.firewall_allow_commands.windows_powershell_admin)}\nLinux (UFW):        ${escHtml(g.firewall_allow_commands.linux_ufw)}\nmacOS:              ${escHtml(g.firewall_allow_commands.macos)}</pre>` +
          `</div></div>`;
      }

      // Tab 2: New Computer Multi-OS Setup
      renderSetupOsDetail(g);

      // Tab 3: Full Clone & Migration Steps
      if ($("migration-clone-steps-box")) {
        $("migration-clone-steps-box").innerHTML =
          `<div class="grid" style="margin-top:0; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr))">` +
          `<div class="node-step" style="margin:0">` +
          `<strong>💾 ${isPt ? "Clone Completo p/ Pendrive ou SSD Externo (exFAT — Windows + Linux + macOS)" : "Full Air-Gapped Clone via exFAT USB/SSD (Windows + Linux + macOS)"}</strong>` +
          `<ol style="font-size:0.84rem; padding-left:18px; margin:8px 0 0 0; line-height:1.5">` +
          `<li>${isPt ? "Formate o pendrive/SSD (64–128 GB) em <strong>exFAT</strong> (nunca FAT32 — limite de 4 GB quebra os ficheiros .zim e modelos IA; nunca APFS se for migrar p/ Windows/Linux)." : "Format a 64–128 GB USB/SSD drive as <strong>exFAT</strong> (never FAT32 due to 4 GB file limit; never APFS when moving to Windows/Linux)."}</li>` +
          `<li>${isPt ? "Copie a pasta <code>AEGIS-M4/</code> incluindo <code>dist/seed_pack</code>, <code>dist/knowledge_packs</code>, <code>dist/maps</code>, <code>dist/encyclopedia</code> e <code>dist/kiwix_zims</code>." : "Copy the <code>AEGIS-M4/</code> directory including <code>dist/seed_pack</code>, <code>dist/knowledge_packs</code>, <code>dist/maps</code>, <code>dist/encyclopedia</code>, and <code>dist/kiwix_zims</code>."}</li>` +
          `<li>${isPt ? "<strong>Não reutilize a pasta <code>.venv</code> entre sistemas operativos diferentes</strong> — crie um novo <code>.venv</code> no PC de destino (online ou usando <code>dist/wheels_&lt;os&gt;</code> offline)." : "<strong>Do not reuse <code>.venv</code> across different OSes</strong> — create a fresh <code>.venv</code> on the target computer (online or from offline <code>dist/wheels_&lt;os&gt;</code>)."}</li>` +
          `<li>${isPt ? "No novo computador, corra <code>python scripts/verify_pack_integrity.py</code> (verifica as 13 assinaturas Ed25519) e importe o seu <code>aegis_personal_migration_bundle.tar.gz</code> acima!" : "On the new PC, run <code>python scripts/verify_pack_integrity.py</code> (verifies all 13 Ed25519 signatures) and import your <code>aegis_personal_migration_bundle.tar.gz</code> above!"}</li>` +
          `</ol></div>` +
          `<div class="node-step" style="margin:0">` +
          `<strong>🔄 ${isPt ? "Atualizar Código entre Computadores Sem Internet (git bundle)" : "Air-Gapped Code Sync Between Computers (git bundle)"}</strong>` +
          `<pre class="output" style="margin-top:8px; font-size:0.79rem; white-space:pre-wrap"># 1. ${isPt ? "No PC atualizado -> gravar no USB:" : "On updated PC -> export single file to USB:"}\ngit bundle create /Volumes/AEGISUSB/aegis_update.bundle main\n\n# 2. ${isPt ? "No PC offline -> puxar do USB:" : "On air-gapped PC -> pull directly from USB:"}\ngit pull /Volumes/AEGISUSB/aegis_update.bundle main\npython scripts/verify_pack_integrity.py</pre>` +
          `</div></div>`;
      }

      // Tab 4: Zero-Internet LAN Topologies
      if ($("zero-internet-lan-topologies-box")) {
        $("zero-internet-lan-topologies-box").innerHTML =
          `<div class="grid" style="margin-top:0; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr))">` +
          (g.zero_internet_lan_topologies || [])
            .map((tp) => {
              const cmds = Object.entries(tp.commands || {})
                .map(([k, v]) => `${k}: ${v}`)
                .join("\n");
              return (
                `<div class="node-step" style="margin:0">` +
                `<strong>${escHtml(isPt ? tp.title_pt : tp.title_en)}</strong>` +
                `<p style="font-size:0.83rem; color:var(--muted); margin:6px 0">${escHtml(isPt ? tp.summary_pt : tp.summary_en)}</p>` +
                `<pre class="output" style="margin:0; font-size:0.78rem; white-space:pre-wrap">${escHtml(cmds)}</pre>` +
                `</div>`
              );
            })
            .join("") +
          `</div>`;
      }

      // Tab 5: USB Serial LoRa Bridge & National AM/LW Emergency Broadcasts
      if ($("usb-lora-and-broadcasts-box")) {
        const [usbResp, bcResp] = await Promise.all([
          fetch("/api/comms/usb-status"),
          fetch(`/api/comms/emergency-broadcasts?country=${encodeURIComponent(state.country || "PT")}`),
        ]);
        const usb = usbResp.ok ? await usbResp.json() : { detected_ports: [] };
        const bc = bcResp.ok ? await bcResp.json() : { stations: [] };
        const portsTxt = (usb.detected_ports || []).length
          ? usb.detected_ports.map((p) => `<code>${escHtml(p.device)}</code> (${escHtml(p.likely_role)})`).join(", ")
          : isPt
          ? "Nenhum transceptor LoRa USB detetado em /dev/cu.usb* ou /dev/ttyACM* (mensagens serão guardadas em spool local)."
          : "No USB serial LoRa transceiver currently plugged in (SITREPs will spool locally until connected).";
        const stRows = (bc.stations || [])
          .map((s) => `<tr><td><strong>${escHtml(s.station)}</strong></td><td><code>${escHtml(s.band_and_freq)}</code></td><td>${escHtml(s.coverage)}</td></tr>`)
          .join("");
        $("usb-lora-and-broadcasts-box").innerHTML =
          `<div class="callout callout-info" style="margin-top:0"><strong>🔌 USB Serial LoRa / Sensor Bridge (Zero-TCP):</strong> ${portsTxt}</div>` +
          `<h3 style="margin:10px 0 6px 0">📻 ${isPt ? "Frequências Nacionais de Rádio AM / LW / FM em Apagão" : "National Blackout Emergency AM / LW / FM Broadcast Frequencies"} (${escHtml(bc.country || state.country)})</h3>` +
          (stRows ? `<div class="table-wrap"><table class="data-table"><thead><tr><th>Station</th><th>Band &amp; Frequency</th><th>Coverage &amp; Role</th></tr></thead><tbody>${stRows}</tbody></table></div>` : "");
      }

      // Tab 6: Live Setup & Network Diagnostic Doctor + 24 Runbooks Explorer
      await loadDiagnosticDoctor();
    } catch (_err) {}
  }

  function fmtRunbookInline(raw) {
    return escHtml(String(raw || ""))
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\n/g, "<br/>");
  }

  async function openInlineDoctorRunbook(manualId) {
    const reader = $("doctor-inline-manual-reader");
    if (!reader) return;
    const isPt = state.lang.toLowerCase().startsWith("pt");
    reader.style.display = "block";
    reader.innerHTML = `<div class="callout callout-info" style="margin:0">${isPt ? "A carregar manual técnico completo" : "Loading complete technical runbook"} <strong>${escHtml(manualId)}</strong>...</div>`;
    try {
      const resp = await fetch(`/api/manuals/${encodeURIComponent(manualId)}`);
      if (!resp.ok) {
        reader.innerHTML = `<div class="callout callout-danger" style="margin:0">Could not load ${escHtml(manualId)}</div>`;
        return;
      }
      const m = await resp.json();
      const specRows = m.reference_specs_table || [];
      let specTableHtml = "";
      if (specRows.length) {
        const cols = Object.keys(specRows[0]);
        specTableHtml =
          `<h4 style="margin:12px 0 6px 0">📊 ${isPt ? "Tabela Técnica de Diagnóstico / Especificações" : "Diagnostic & Engineering Specification Matrix"}</h4>` +
          `<div class="table-wrap"><table class="data-table"><thead><tr>` +
          cols.map((c) => `<th>${escHtml(c.replace(/_/g, " ").toUpperCase())}</th>`).join("") +
          `</tr></thead><tbody>` +
          specRows.map((r) => `<tr>${cols.map((c) => `<td>${fmtRunbookInline(r[c] || "")}</td>`).join("")}</tr>`).join("") +
          `</tbody></table></div>`;
      }
      const stepsHtml = (m.step_by_step_procedure || [])
        .map((s, idx) => `<li style="margin-bottom:8px; line-height:1.55"><strong>${idx + 1}.</strong> ${fmtRunbookInline(s)}</li>`)
        .join("");
      const stopsHtml = (m.hard_stop_boundaries || [])
        .map((s) => `<li style="margin-bottom:4px">${fmtRunbookInline(s)}</li>`)
        .join("");
      const checksHtml = (m.verification_checks || [])
        .map((s) => `<li style="margin-bottom:4px">${fmtRunbookInline(s)}</li>`)
        .join("");
      const ptNotesHtml = (m.portugal_eu_adaptation_notes || [])
        .map((s) => `<li style="margin-bottom:4px">${fmtRunbookInline(s)}</li>`)
        .join("");

      reader.innerHTML =
        `<div class="node-step" style="margin:0; border:2px solid var(--accent); background:var(--surface)">` +
        `<div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px; flex-wrap:wrap">` +
        `<div>` +
        `<span class="pill pill-${escHtml(m.safety_class)}">${escHtml(m.manual_id)} · ${escHtml(m.safety_class)}</span> ` +
        `<span class="pill pill-muted">${escHtml(m.domain_id)} · ${escHtml(m.time_horizon)}</span> ` +
        `<span class="pill pill-muted">${escHtml(m.source_doc_id)}</span>` +
        `<h3 style="margin:6px 0 2px 0">${escHtml(isPt ? m.title_pt : m.title_en)}</h3>` +
        `<div style="font-size:0.82rem; color:var(--muted)">${escHtml(isPt ? m.title_en : m.title_pt)}</div>` +
        `</div>` +
        `<button type="button" class="btn btn-secondary btn-sm" id="doctor-close-reader-btn">✕ ${isPt ? "Fechar Manual" : "Close Manual"}</button>` +
        `</div>` +
        `<div class="callout callout-info" style="margin-top:10px; font-size:0.84rem">` +
        `<strong>🧰 ${isPt ? "Recursos Ideais:" : "Ideal Tools & Prerequisites:"}</strong> ${fmtRunbookInline((m.required_tools_ideal || []).join(" · "))}<br/>` +
        `<strong>🛟 ${isPt ? "Alternativa Sem Recursos / Baixa RAM (Lei 9):" : "Austere / Missing-Resource Fallback (Law 9):"}</strong> ${fmtRunbookInline((m.austere_tool_fallbacks || []).join(" "))}` +
        `</div>` +
        `<h4 style="margin:12px 0 6px 0">🔧 ${isPt ? "Procedimento Completo Passo a Passo & Comandos de Debug" : "Complete Step-by-Step Setup & Debugging Procedure"}</h4>` +
        `<ol style="list-style:none; padding-left:0; margin:0; font-size:0.86rem">${stepsHtml}</ol>` +
        specTableHtml +
        (ptNotesHtml ? `<h4 style="margin:12px 0 4px 0">🌍 ${isPt ? "Notas Práticas Regionais (PT / EU / Multi-Região)" : "Regional & Field Adaptation Notes"}</h4><ul style="margin:0; padding-left:18px; font-size:0.84rem">${ptNotesHtml}</ul>` : "") +
        (checksHtml ? `<div class="callout callout-action" style="margin-top:10px; font-size:0.84rem"><strong>✓ ${isPt ? "Verificação de Sucesso:" : "Verification Checks:"}</strong><ul style="margin:4px 0 0 0; padding-left:18px">${checksHtml}</ul></div>` : "") +
        (stopsHtml ? `<div class="callout callout-danger" style="margin-top:10px; font-size:0.84rem"><strong>⛔ ${isPt ? "Limites de Segurança Não-Ultrapassáveis:" : "Non-Bypassable Safety & Security Boundaries:"}</strong><ul style="margin:4px 0 0 0; padding-left:18px">${stopsHtml}</ul></div>` : "") +
        `</div>`;

      if ($("doctor-close-reader-btn")) {
        $("doctor-close-reader-btn").addEventListener("click", () => {
          reader.style.display = "none";
        });
      }
      reader.scrollIntoView({ behavior: "smooth", block: "nearest" });
    } catch (_e) {}
  }

  async function loadDiagnosticDoctor() {
    const checksBox = $("doctor-live-checks-box");
    const dirBox = $("doctor-runbooks-directory-box");
    if (!checksBox || !dirBox) return;
    const isPt = state.lang.toLowerCase().startsWith("pt");
    try {
      const resp = await fetch("/api/system/diagnostic-doctor");
      if (!resp.ok) return;
      const doc = await resp.json();
      const s = doc.summary || {};

      const checkCards = (doc.checks || [])
        .map((c) => {
          const pillCls = c.status === "PASS" ? "pill-GREEN" : c.status === "WARN" ? "pill-AMBER" : "pill-muted";
          const icon = c.status === "PASS" ? "🟢" : c.status === "WARN" ? "🟠" : "🔵";
          return (
            `<div class="node-step" style="margin:0; display:flex; flex-direction:column; justify-content:space-between; gap:6px">` +
            `<div>` +
            `<div style="display:flex; justify-content:space-between; align-items:center; gap:6px">` +
            `<strong style="font-size:0.85rem">${icon} ${escHtml(isPt ? c.title_pt : c.title_en)}</strong>` +
            `<span class="pill ${pillCls}" style="font-size:0.70rem">${escHtml(c.status)}</span>` +
            `</div>` +
            `<div style="font-size:0.80rem; color:var(--muted); margin-top:4px; line-height:1.4">${escHtml(isPt ? c.detail_pt : c.detail_en)}</div>` +
            `</div>` +
            `<div style="margin-top:4px"><button type="button" class="btn btn-secondary btn-sm doctor-open-fm-btn" data-fmid="${escHtml(c.manual_id)}" style="font-size:0.75rem; padding:3px 9px">📘 ${isPt ? "Abrir Guia" : "Open Runbook"} ${escHtml(c.manual_id)}</button></div>` +
            `</div>`
          );
        })
        .join("");

      checksBox.innerHTML =
        `<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px">` +
        `<div><strong>🩺 ${isPt ? "Auto-Diagnóstico Local deste Computador (12 Subsistemas Offline)" : "Live Local Host & Network Self-Diagnostics (12 Subsystems)"}:</strong> ` +
        `<span class="pill pill-GREEN">${escHtml(s.pass_count)} PASS</span> ` +
        (s.warn_count ? `<span class="pill pill-AMBER">${escHtml(s.warn_count)} WARN</span> ` : "") +
        `<span class="pill pill-muted">${escHtml(s.info_count)} INFO</span> · ` +
        `<span class="pill pill-muted">${escHtml(s.total_aegis_runbooks)} ${isPt ? "Manuais de Setup & Debug" : "Setup & Debug Runbooks"}</span></div>` +
        `<button type="button" class="btn btn-secondary btn-sm" id="doctor-rerun-btn">↻ ${isPt ? "Repetir Diagnóstico" : "Re-Run Doctor"}</button>` +
        `</div>` +
        `<div class="grid" style="margin-top:0; grid-template-columns:repeat(auto-fit, minmax(270px, 1fr))">${checkCards}</div>`;

      if ($("doctor-rerun-btn")) {
        $("doctor-rerun-btn").addEventListener("click", () => loadDiagnosticDoctor());
      }

      dirBox.innerHTML =
        `<h3 style="margin:14px 0 8px 0">📚 ${isPt ? "Biblioteca Completa de 24 Manuais de Setup, Redes, Multi-OS, Contentores & Debug (Clique para Abrir)" : "Complete 24-Manual Setup, Multi-OS, Networking, Containers & Debugging Library (Click Any Runbook)"}</h3>` +
        (doc.runbook_clusters || [])
          .map((cl) => {
            const rows = (cl.manuals || [])
              .map(
                (m) =>
                  `<div class="node-step" style="margin:0; display:flex; justify-content:space-between; align-items:center; gap:10px">` +
                  `<div style="min-width:0">` +
                  `<div><span class="pill pill-${escHtml(m.safety_class)}" style="font-size:0.70rem">${escHtml(m.manual_id)}</span> ` +
                  `<strong style="font-size:0.85rem">${escHtml(isPt ? m.title_pt : m.title_en)}</strong></div>` +
                  `<div style="font-size:0.76rem; color:var(--muted); margin-top:2px">${escHtml(m.steps_count)} ${isPt ? "passos detalhados" : "detailed steps"} · ${escHtml(m.spec_rows_count)} ${isPt ? "linhas na matriz de debug" : "debug matrix rows"} · ${escHtml(m.domain_id)}</div>` +
                  `</div>` +
                  `<button type="button" class="btn btn-sm doctor-open-fm-btn" data-fmid="${escHtml(m.manual_id)}" style="white-space:nowrap">${isPt ? "Ler Manual" : "Read Guide"}</button>` +
                  `</div>`
              )
              .join("");
            return (
              `<div style="margin-bottom:14px">` +
              `<h4 style="margin:0 0 6px 0; color:var(--accent)">${escHtml(isPt ? cl.title_pt : cl.title_en)}</h4>` +
              `<div class="grid" style="margin-top:0; grid-template-columns:repeat(auto-fit, minmax(360px, 1fr))">${rows}</div>` +
              `</div>`
            );
          })
          .join("");

      document.querySelectorAll(".doctor-open-fm-btn").forEach((btn) => {
        btn.addEventListener("click", () => openInlineDoctorRunbook(btn.dataset.fmid));
      });
    } catch (_err) {}
  }

  if ($("migration-import-input")) {
    $("migration-import-input").addEventListener("change", async (ev) => {
      const f = ev.target.files[0];
      if (!f) return;
      const box = $("migration-import-status");
      box.style.display = "block";
      box.innerHTML = `<span class="pill pill-muted">Verifying SHA-256 manifest &amp; restoring personal data...</span>`;
      const fd = new FormData();
      fd.append("file", f);
      const resp = await fetch("/api/system/migration-import", { method: "POST", body: fd });
      const d = await resp.json();
      if (!resp.ok) {
        box.innerHTML = `<div class="callout callout-danger" style="margin:0"><strong>Migration Import Blocked:</strong> ${escHtml(d.detail || "Invalid archive")}</div>`;
        return;
      }
      const r = d.restored || {};
      box.innerHTML =
        `<div class="callout callout-action" style="margin:0"><strong>✓ SHA-256 Verified Migration Restored (Source OS: ${escHtml(d.source_os || "AEGIS")}):</strong> ` +
        `Inventory: <strong>${escHtml(r.inventory_items)}</strong> · Waypoints: <strong>${escHtml(r.waypoints)}</strong> · ` +
        `Vault Notes: <strong>${escHtml(r.memory_notes)}</strong> · Journal: <strong>${escHtml(r.journal_entries)}</strong> · ` +
        `Uploaded PDFs/Files: <strong>${escHtml(r.uploaded_files)}</strong></div>`;
      initRegionalProfile();
    });
  }

  // =========================================================================
  // 9B. PMR446 Radio, Frequency Legality Checker & Community Recovery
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
  // 10. System Health Visual Dashboard + Hardware-Adaptive AI Engine + Raw Telemetry
  // =========================================================================
  function syncAskModelDropdownFromHealth(modelsList) {
    const sel = $("ask-model");
    if (!sel || !Array.isArray(modelsList)) return;
    const compatCached = modelsList.filter((m) => m.cached_locally && m.compatible_with_host !== false);
    if (!compatCached.length) return;
    const prevVal = sel.value;
    const existingIds = new Set(Array.from(sel.options).map((o) => o.value));
    for (const m of compatCached) {
      if (!existingIds.has(m.model_id)) {
        const opt = document.createElement("option");
        opt.value = m.model_id;
        const badge = m.specialist_domains && m.specialist_domains.length ? "⚕️ " : (m.backend === "gguf" ? "💻 " : "🚀 ");
        opt.textContent = `${badge}${m.model_id} (${m.quantization || m.backend} · ${m.estimated_weights_gb || "?"} GB)`;
        sel.appendChild(opt);
      }
    }
    if (prevVal) sel.value = prevVal;
  }

  async function loadHealth() {
    const [resp, hwResp] = await Promise.all([
      fetch("/api/health"),
      fetch("/api/system/hardware-profile").catch(() => null),
      loadUpdaterStatus(false, false),
    ]);
    const h = await resp.json();
    const hwPlan = hwResp && hwResp.ok ? await hwResp.json() : null;
    $("health-json").textContent = JSON.stringify({ health: h, hardware_plan: hwPlan }, null, 2);
    syncAskModelDropdownFromHealth(h.models || []);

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

    let hwCardHtml = "";
    if (hwPlan && hwPlan.hardware) {
      const hw = hwPlan.hardware;
      const gpus = (hw.gpus || []).length
        ? hw.gpus.map((g) => `${escHtml(g.name)} (${escHtml(g.vram_gb)} GB ${escHtml((g.acceleration_api || "").toUpperCase())})`).join(", ")
        : "CPU-Only (No Discrete GPU)";
      const queueRows = (hwPlan.install_queue || [])
        .map(
          (m) =>
            `<tr>` +
            `<td><strong>${escHtml(m.display_name || m.model_id)}</strong><div style="font-size:0.78rem;color:var(--muted)"><code>${escHtml(m.model_id)}</code> · ${escHtml(m.license_id || "")}</div></td>` +
            `<td>${escHtml((m.role || "primary").toUpperCase())}</td>` +
            `<td>${escHtml(m.weights_gb)} GB (${escHtml((m.backend || "").toUpperCase())})</td>` +
            `<td><span class="pill ${m.installed ? "pill-GREEN" : "pill-AMBER"}">${m.installed ? "✓ INSTALLED OFFLINE" : "AVAILABLE TO INSTALL"}</span></td>` +
            `</tr>`
        )
        .join("");
      const missingRec = (hwPlan.install_queue || []).some((m) => !m.installed);
      const rationaleLis = (hwPlan.rationale || []).map((r) => `<li>${escHtml(r)}</li>`).join("");
      const warnLis = (hwPlan.warnings || []).map((w) => `<li style="color:var(--amber-bg)">${escHtml(w)}</li>`).join("");

      hwCardHtml =
        `<div class="card" id="health-hardware-adaptive-card" style="margin-top:14px">` +
        `<div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px">` +
        `<div>` +
        `<div style="font-size:0.75rem;font-weight:800;text-transform:uppercase;letter-spacing:0.06em;color:var(--accent)">Computer-Agnostic Hardware Profiler &amp; Adaptive Local AI</div>` +
        `<h2 style="margin:3px 0 4px 0">${escHtml(hw.os_name)} (${escHtml(hw.arch)}) · ${escHtml(hw.cpu_model)} · ${escHtml(hw.total_ram_gb)} GB RAM</h2>` +
        `<div style="font-size:0.84rem;color:var(--muted)">GPU/VRAM: ${gpus} · Free Disk: ${escHtml(hw.free_disk_gb)} GB</div>` +
        `</div>` +
        `<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">` +
        `<span class="pill pill-GREEN">TIER: ${escHtml(hwPlan.tier)}</span>` +
        `<span class="pill pill-muted">BACKEND: ${escHtml((hwPlan.selected_backend || "").toUpperCase())}</span>` +
        (missingRec
          ? `<button type="button" class="btn btn-sm" id="health-install-rec-models-btn">⬇ Install Best Model(s) for This Computer</button>`
          : `<span class="pill pill-GREEN">✓ OPTIMAL MODEL INSTALLED</span>`) +
        `</div></div>` +
        `<div id="health-rec-install-msg" style="margin-top:8px;font-size:0.85rem"></div>` +
        (rationaleLis || warnLis ? `<ul style="margin:8px 0 10px 0;padding-left:20px;font-size:0.86rem;line-height:1.45">${rationaleLis}${warnLis}</ul>` : "") +
        (queueRows
          ? `<div class="table-wrap"><table class="data-table"><thead><tr><th>Recommended Model for This Host</th><th>Role</th><th>Size &amp; Engine</th><th>Offline Status</th></tr></thead><tbody>${queueRows}</tbody></table></div>`
          : `<div style="font-size:0.88rem;color:var(--muted)">Zero-LLM Deterministic Reference Mode selected automatically for maximum reliability on this hardware.</div>`) +
        `</div>`;
    }

    $("health-visual-dashboard").innerHTML =
      `<div class="grid-kpi">` +
      `<div class="kpi-tile"><div class="kpi-label">Air-Gap Enforcement</div><div class="kpi-value" style="color:var(--green-bg)">${h.offline_only ? "LOCKED OFFLINE" : "ACTIVE"}</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Master Corpus Signature</div><div class="kpi-value" style="color:${seed.valid ? "var(--green-bg)" : "var(--red-bg)"}">${seed.valid ? "Ed25519 VALID" : "CHECK"}</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Process Memory RSS</div><div class="kpi-value">${escHtml(rssMb)} MB</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Deterministic Tools</div><div class="kpi-value">${escHtml(h.deterministic_calculators_count)} Calculators</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">Safety Fault-Tree DAGs</div><div class="kpi-value">${escHtml(h.fault_trees_count)} Workflows</div></div>` +
      `<div class="kpi-tile"><div class="kpi-label">24-Domain Coverage</div><div class="kpi-value">${escHtml((h.coverage || {}).verified_with_restrictions || 24)} / 24</div></div>` +
      `</div>` +
      hwCardHtml +
      `<div class="card" style="margin-top:14px">` +
      `<h2>Signed Modular Knowledge Packs (${packs.filter((p) => p.valid).length}/${packs.length} Cryptographically Verified)</h2>` +
      `<div class="table-wrap"><table class="data-table"><thead><tr><th>Pack Identifier</th><th>Version</th><th>Cryptographic Signature Status</th></tr></thead><tbody>` +
      `<tr><td><strong>${escHtml(seed.pack_id || "aegis-seed-essentials")} (Master Corpus)</strong></td><td>${escHtml(seed.version || "2.3.0")}</td><td><span class="pill ${seed.valid ? "pill-GREEN" : "pill-RED"}">${seed.valid ? "✓ Ed25519 + SHA-256 VALID" : "✗ INVALID"}</span></td></tr>` +
      packRows +
      `</tbody></table></div></div>`;

    const installBtn = $("health-install-rec-models-btn");
    if (installBtn) {
      installBtn.addEventListener("click", async () => {
        installBtn.disabled = true;
        const msgEl = $("health-rec-install-msg");
        if (msgEl) msgEl.textContent = "Queuing hardware-matched model download(s)...";
        try {
          const r = await fetch("/api/system/models/install-recommended", { method: "POST" });
          const d = await r.json();
          if (msgEl) {
            msgEl.innerHTML = `<span style="color:var(--green-bg)">✓ Queued ${(d.started_jobs || []).length} hardware-matched model pack(s). Monitor progress in Regional &amp; Offline Packs Hub.</span>`;
          }
        } catch (err) {
          if (msgEl) msgEl.innerHTML = `<span style="color:var(--red-bg)">Error: ${escHtml(err)}</span>`;
          installBtn.disabled = false;
        }
      });
    }
  }
  $("refresh-health-btn").addEventListener("click", loadHealth);

  // =========================================================================
  // 10B. Built-In Repository, Program & Offline Signed-Pack Updater + Release Notes
  // =========================================================================
  function renderReleaseCardsHtml(releases, isIncoming, isPt) {
    if (!releases || !releases.length) return "";
    return releases
      .map((r) => {
        const bullets = (r.highlights || []).map((b) => `<li>${fmtRichText(b)}</li>`).join("");
        const tagBadge = isIncoming
          ? `<span class="pill pill-AMBER">${isPt ? "NOVA ATUALIZAÇÃO" : "NEW UPDATE"}</span>`
          : `<span class="pill pill-installed">${isPt ? "INSTALADA" : "INSTALLED"}</span>`;
        return (
          `<div class="relnote-card ${isIncoming ? "incoming" : ""}">` +
          `<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px">` +
          `<div style="font-weight:800;font-size:0.98rem">v${escHtml(r.version)} — ${escHtml(r.title)}</div>` +
          `<div style="display:flex;gap:6px;align-items:center">${tagBadge}<span class="pill pill-muted">${escHtml(r.date)}</span></div>` +
          `</div>` +
          (bullets ? `<ul style="margin:8px 0 2px 0;padding-left:20px;font-size:0.87rem;line-height:1.5">${bullets}</ul>` : "") +
          `</div>`
        );
      })
      .join("");
  }

  function renderCommitsListHtml(commits, changedFiles, headingText, isPt) {
    if ((!commits || !commits.length) && (!changedFiles || !changedFiles.length)) return "";
    const rows = (commits || [])
      .map(
        (c) =>
          `<div class="commit-row">` +
          `<span class="commit-sha">${escHtml(c.sha)}</span>` +
          `<span style="flex:1">${escHtml(c.subject)}</span>` +
          `<span style="color:var(--muted);font-size:0.75rem;flex-shrink:0">${escHtml(c.date)}</span>` +
          `</div>`
      )
      .join("");
    const filesChips = (changedFiles || [])
      .slice(0, 18)
      .map(
        (f) =>
          `<span class="pill pill-muted" style="font-family:ui-monospace,monospace;font-size:0.71rem">${escHtml(f.path)} <span style="color:var(--green-bg)">+${f.added}</span>/<span style="color:var(--red-bg)">-${f.deleted}</span></span>`
      )
      .join(" ");
    const moreFiles =
      changedFiles && changedFiles.length > 18
        ? `<span class="pill pill-muted" style="font-size:0.71rem">+${changedFiles.length - 18} ${isPt ? "ficheiros" : "more files"}</span>`
        : "";

    return (
      `<div class="commit-list-box">` +
      `<div style="font-weight:700;font-size:0.80rem;text-transform:uppercase;letter-spacing:0.04em;color:var(--muted);margin-bottom:6px">${escHtml(headingText)}</div>` +
      rows +
      (filesChips
        ? `<div style="margin-top:8px;padding-top:6px;border-top:1px solid var(--border-subtle);display:flex;flex-wrap:wrap;gap:4px">${filesChips}${moreFiles}</div>`
        : "") +
      `</div>`
    );
  }

  function renderUpdaterWidgets(rep) {
    if (!rep) return;
    const isPt = state.lang.toLowerCase().startsWith("pt");
    const verPill = $("updater-version-pill");
    if (verPill) {
      if (rep.update_available) {
        verPill.classList.add("has-update");
        const newLabel =
          rep.remote_version && rep.remote_version !== rep.current_version
            ? `⬆ v${rep.remote_version} ${isPt ? "Disponível!" : "Update!"}`
            : `⬆ +${rep.commits_behind} ${isPt ? "Atualização!" : "Update!"}`;
        verPill.textContent = newLabel;
      } else {
        verPill.classList.remove("has-update");
        verPill.textContent = `v${rep.current_version}`;
      }
    }

    if ($("health-updater-title")) {
      $("health-updater-title").textContent = rep.update_available
        ? isPt
          ? `⬆ Nova Atualização Disponível: v${rep.current_version} (${rep.current_commit}) → v${rep.remote_version} (${rep.remote_commit})`
          : `⬆ Update Available: v${rep.current_version} (${rep.current_commit}) → v${rep.remote_version} (${rep.remote_commit})`
        : isPt
        ? `✓ AEGIS-M4 v${rep.current_version} (${rep.current_commit}) — Programa Atualizado`
        : `✓ AEGIS-M4 v${rep.current_version} (${rep.current_commit}) — Up to Date`;
    }
    if ($("health-updater-meta")) {
      $("health-updater-meta").textContent = isPt
        ? `Ramo Git: ${rep.branch} · Commit local: ${rep.current_commit} · Remoto: ${rep.remote_commit} (${rep.commits_behind} novos commits) · Última verificação: ${(rep.checked_at || "").slice(0, 19).replace("T", " ")}`
        : `Git branch: ${rep.branch} · Local commit: ${rep.current_commit} · Remote: ${rep.remote_commit} (${rep.commits_behind} incoming commits) · Checked: ${(rep.checked_at || "").slice(0, 19).replace("T", " ")}`;
    }
    if ($("health-apply-update-btn")) {
      $("health-apply-update-btn").style.display = rep.update_available ? "inline-flex" : "none";
    }
    if ($("health-rollback-btn")) {
      $("health-rollback-btn").style.display = rep.can_rollback ? "inline-flex" : "none";
    }

    const alertBox = $("health-updater-alert");
    if (alertBox) {
      if (rep.update_available) {
        alertBox.innerHTML =
          `<div class="callout callout-warn" style="margin:0">` +
          `<strong>${isPt ? "Deseja atualizar o AEGIS-M4?" : "Would you like to update AEGIS-M4?"}</strong> ` +
          (isPt
            ? `Há novas alterações verificadas no repositório (${rep.commits_behind} commit(s)). Clique em "Release Notes" para rever tudo em detalhe ou "Atualizar Agora".`
            : `Verified repository updates (${rep.commits_behind} commit(s)) are ready. Click "Release Notes" to inspect every change or "Update Now".`) +
          `</div>`;
      } else {
        alertBox.innerHTML = "";
      }
    }

    const histBox = $("health-updater-history");
    if (histBox) {
      const auditRows = (rep.update_history || [])
        .map(
          (h) =>
            `<tr><td><code>${escHtml(h.action)}</code></td><td>${escHtml(h.summary)}</td><td><span class="pill pill-muted">${escHtml(h.status)}</span></td><td>${escHtml((h.applied_at || "").slice(0, 19).replace("T", " "))}</td></tr>`
        )
        .join("");
      const auditTable = auditRows
        ? `<h4>${isPt ? "Registo de Auditoria de Atualizações & Rollbacks" : "Update & Rollback Audit Log"}</h4>` +
          `<div class="table-wrap"><table class="data-table"><thead><tr><th>${isPt ? "Ação" : "Action"}</th><th>${isPt ? "Resumo" : "Summary"}</th><th>Status</th><th>Timestamp</th></tr></thead><tbody>${auditRows}</tbody></table></div>`
        : "";

      histBox.innerHTML =
        renderReleaseCardsHtml(rep.installed_releases || [], false, isPt) +
        renderCommitsListHtml(
          rep.recent_local_commits || [],
          [],
          isPt ? "Commits Recentes no Repositório Local" : "Recent Local Repository Commits",
          isPt
        ) +
        auditTable;
    }
  }

  function openUpdaterModal(repOverride) {
    const rep = repOverride || state.updaterReport;
    if (!rep || !$("updater-modal")) return;
    const isPt = state.lang.toLowerCase().startsWith("pt");

    if ($("updater-action-feedback")) {
      $("updater-action-feedback").style.display = "none";
      $("updater-action-feedback").innerHTML = "";
    }
    if ($("updater-reload-ui-btn")) $("updater-reload-ui-btn").style.display = "none";

    if (rep.update_available) {
      $("updater-modal-badge").textContent = isPt
        ? "⬆ NOVA ATUALIZAÇÃO DISPONÍVEL NO REPOSITÓRIO"
        : "⬆ NEW REPOSITORY & PROGRAM UPDATE AVAILABLE";
      $("updater-modal-title").textContent = isPt
        ? "Há uma nova atualização do AEGIS-M4 — Deseja atualizar agora?"
        : "A new AEGIS-M4 update is available — Would you like to update now?";
      $("updater-modal-subtitle").textContent = isPt
        ? "Reveja abaixo as Release Notes oficiais e a lista exata de commits/ficheiros alterados no repositório antes de confirmar. Os seus dados locais, PDFs e mapas são preservados."
        : "Review the official Release Notes and exact repository commits/modified files below before confirming. Your local databases, PDFs, and maps are preserved.";
      $("updater-version-compare-bar").innerHTML =
        `<strong>${isPt ? "Instalado:" : "Installed:"}</strong> <code>v${escHtml(rep.current_version)} (${escHtml(rep.current_commit)})</code> &nbsp;➔&nbsp; ` +
        `<strong>${isPt ? "Disponível:" : "Available:"}</strong> <code>v${escHtml(rep.remote_version)} (${escHtml(rep.remote_commit)})</code>` +
        (rep.commits_behind > 0 ? ` · <span class="pill pill-AMBER">+${rep.commits_behind} commit(s)</span>` : "") +
        (rep.changed_files && rep.changed_files.length
          ? ` · <span class="pill pill-muted">${rep.changed_files.length} ${isPt ? "ficheiro(s) alterado(s)" : "changed file(s)"}</span>`
          : "");

      const incomingHtml = renderReleaseCardsHtml(rep.incoming_releases || [], true, isPt);
      const commitsHtml = renderCommitsListHtml(
        rep.incoming_commits || [],
        rep.changed_files || [],
        isPt
          ? `Commits Exatos a Instalar (${rep.current_commit}..${rep.remote_commit})`
          : `Exact Incoming Git Commits (${rep.current_commit}..${rep.remote_commit})`,
        isPt
      );
      const prevDetails =
        `<details style="margin-top:12px"><summary style="cursor:pointer;font-weight:600;font-size:0.84rem;color:var(--muted)">` +
        `${isPt ? "Ver Histórico de Versões Anteriores Instaladas" : "View Previously Installed Release Notes"}</summary>` +
        `<div style="margin-top:8px">${renderReleaseCardsHtml(rep.installed_releases || [], false, isPt)}</div></details>`;

      $("updater-relnotes-container").innerHTML = incomingHtml + commitsHtml + prevDetails;
      if ($("updater-apply-modal-btn")) {
        $("updater-apply-modal-btn").style.display = "inline-flex";
        $("updater-apply-modal-btn").disabled = false;
        $("updater-apply-modal-btn").textContent = isPt ? "⬆ Sim, Atualizar Agora" : "⬆ Yes, Update Now";
      }
      if ($("updater-skip-version-btn")) {
        $("updater-skip-version-btn").style.display = "inline-flex";
        $("updater-skip-version-btn").textContent = isPt ? "Ignorar Esta Versão" : "Skip This Version";
      }
      if ($("updater-later-modal-btn")) {
        $("updater-later-modal-btn").textContent = isPt ? "Agora Não / Mais Tarde" : "Not Now / Remind Later";
      }
    } else {
      $("updater-modal-badge").textContent = isPt
        ? "✓ PROGRAMA ATUALIZADO — RELEASE NOTES OFICIAIS"
        : "✓ UP TO DATE — OFFICIAL RELEASE NOTES";
      $("updater-modal-title").textContent = isPt
        ? `AEGIS-M4 v${rep.current_version} — Histórico Fiel de Atualizações & Release Notes`
        : `AEGIS-M4 v${rep.current_version} — Faithful Update History & Release Notes`;
      $("updater-modal-subtitle").textContent = isPt
        ? "Todas as notas abaixo refletem diretamente o RELEASE_NOTES.json, o CHANGELOG.md e os commits reais do repositório Git."
        : "Every entry below is synchronized directly with RELEASE_NOTES.json, CHANGELOG.md, and verified Git commits.";
      $("updater-version-compare-bar").innerHTML =
        `<strong>${isPt ? "Versão Atual:" : "Current Version:"}</strong> <code>v${escHtml(rep.current_version)}</code> · ` +
        `<strong>Commit:</strong> <code>${escHtml(rep.current_commit)}</code> (${escHtml(rep.branch)}) · ` +
        `<span class="pill pill-installed">✓ ${isPt ? "100% Atualizado" : "Up to Date"}</span>`;
      $("updater-relnotes-container").innerHTML =
        renderReleaseCardsHtml(rep.installed_releases || [], false, isPt) +
        renderCommitsListHtml(
          rep.recent_local_commits || [],
          [],
          isPt ? "Últimos Commits Verificados no Repositório" : "Latest Verified Repository Commits",
          isPt
        );
      if ($("updater-apply-modal-btn")) $("updater-apply-modal-btn").style.display = "none";
      if ($("updater-skip-version-btn")) $("updater-skip-version-btn").style.display = "none";
      if ($("updater-later-modal-btn")) $("updater-later-modal-btn").textContent = isPt ? "Fechar" : "Close";
    }

    $("updater-modal").style.display = "flex";
  }

  function closeUpdaterModal() {
    if ($("updater-modal")) $("updater-modal").style.display = "none";
  }

  async function loadUpdaterStatus(fetchRemote, openModalIfPrompt) {
    try {
      const resp = fetchRemote
        ? await fetch("/api/updater/check", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ lang: state.lang || "pt-PT" }),
          })
        : await fetch(`/api/updater/status?lang=${encodeURIComponent(state.lang || "pt-PT")}`);
      if (!resp.ok) return null;
      const rep = await resp.json();
      state.updaterReport = rep;
      renderUpdaterWidgets(rep);
      if (openModalIfPrompt && rep.should_prompt_user) {
        const wizOpen = $("setup-wizard-modal") && $("setup-wizard-modal").style.display === "flex";
        if (!wizOpen) {
          openUpdaterModal(rep);
        }
      }
      return rep;
    } catch (_e) {
      return null;
    }
  }

  async function executeRepositoryUpdate() {
    const isPt = state.lang.toLowerCase().startsWith("pt");
    const btn = $("updater-apply-modal-btn");
    if (btn) {
      btn.disabled = true;
      btn.textContent = isPt ? "⏳ A aplicar atualização segura..." : "⏳ Applying safe update...";
    }
    const fb = $("updater-action-feedback");
    const resp = await fetch("/api/updater/apply", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lang: state.lang || "pt-PT" }),
    });
    const d = await resp.json();
    if (!resp.ok) {
      if (fb) {
        fb.style.display = "block";
        fb.innerHTML = `<div class="callout callout-danger" style="margin:0">⛔ ${escHtml(d.detail || "Update failed")}</div>`;
      }
      if (btn) {
        btn.disabled = false;
        btn.textContent = isPt ? "⬆ Tentar Novamente" : "⬆ Retry Update";
      }
      return;
    }

    if (d.status) {
      state.updaterReport = d.status;
      renderUpdaterWidgets(d.status);
    } else {
      await loadUpdaterStatus(false, false);
    }

    if (fb) {
      fb.style.display = "block";
      fb.innerHTML =
        `<div class="callout callout-action" style="margin:0">` +
        `<strong>✓ ${isPt ? "Atualização Concluída com Sucesso!" : "Update Applied Successfully!"}</strong><br/>` +
        `${escHtml(d.summary || "")} · Ed25519: ${d.ed25519_packs_verified ? "VALID ✓" : "CHECK"}` +
        `</div>`;
    }
    if (btn) btn.style.display = "none";
    if ($("updater-skip-version-btn")) $("updater-skip-version-btn").style.display = "none";
    if ($("updater-reload-ui-btn")) {
      $("updater-reload-ui-btn").style.display = "inline-flex";
      $("updater-reload-ui-btn").textContent = isPt ? "↻ Recarregar Interface Atualizada" : "↻ Reload Updated Workstation";
    }
  }

  async function executeRepositoryRollback() {
    const isPt = state.lang.toLowerCase().startsWith("pt");
    const resp = await fetch("/api/updater/rollback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lang: state.lang || "pt-PT" }),
    });
    const d = await resp.json();
    const alertBox = $("health-updater-alert");
    if (!resp.ok) {
      if (alertBox) {
        alertBox.innerHTML = `<div class="callout callout-danger" style="margin:0">⛔ ${escHtml(d.detail || "Rollback failed")}</div>`;
      }
      return;
    }
    if (d.status) {
      state.updaterReport = d.status;
      renderUpdaterWidgets(d.status);
    }
    if (alertBox) {
      alertBox.innerHTML =
        `<div class="callout callout-action" style="margin:0">` +
        `<strong>↩ ${isPt ? "Rollback Concluído:" : "Rollback Completed:"}</strong> ${escHtml(d.summary || "")}` +
        `</div>`;
    }
  }

  if ($("updater-version-pill")) {
    $("updater-version-pill").addEventListener("click", async () => {
      if (!state.updaterReport) await loadUpdaterStatus(false, false);
      openUpdaterModal(state.updaterReport);
    });
  }
  if ($("health-open-relnotes-btn")) {
    $("health-open-relnotes-btn").addEventListener("click", async () => {
      if (!state.updaterReport) await loadUpdaterStatus(false, false);
      openUpdaterModal(state.updaterReport);
    });
  }
  if ($("health-check-updates-btn")) {
    $("health-check-updates-btn").addEventListener("click", async () => {
      const rep = await loadUpdaterStatus(true, false);
      if (rep) openUpdaterModal(rep);
    });
  }
  if ($("updater-modal-recheck-btn")) {
    $("updater-modal-recheck-btn").addEventListener("click", async () => {
      const rep = await loadUpdaterStatus(true, false);
      if (rep) openUpdaterModal(rep);
    });
  }
  if ($("close-updater-modal-btn")) $("close-updater-modal-btn").addEventListener("click", closeUpdaterModal);
  if ($("updater-later-modal-btn")) $("updater-later-modal-btn").addEventListener("click", closeUpdaterModal);
  if ($("updater-apply-modal-btn")) $("updater-apply-modal-btn").addEventListener("click", executeRepositoryUpdate);
  if ($("health-apply-update-btn")) {
    $("health-apply-update-btn").addEventListener("click", async () => {
      if (!state.updaterReport) await loadUpdaterStatus(false, false);
      openUpdaterModal(state.updaterReport);
      await executeRepositoryUpdate();
    });
  }
  if ($("health-rollback-btn")) $("health-rollback-btn").addEventListener("click", executeRepositoryRollback);
  if ($("updater-reload-ui-btn")) $("updater-reload-ui-btn").addEventListener("click", () => window.location.reload());
  if ($("updater-skip-version-btn")) {
    $("updater-skip-version-btn").addEventListener("click", async () => {
      if (state.updaterReport && state.updaterReport.target_fingerprint) {
        await fetch("/api/updater/dismiss", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ target_fingerprint: state.updaterReport.target_fingerprint }),
        });
        await loadUpdaterStatus(false, false);
      }
      closeUpdaterModal();
    });
  }
  if ($("offline-signed-pack-input")) {
    $("offline-signed-pack-input").addEventListener("change", async (ev) => {
      const f = ev.target.files && ev.target.files[0];
      if (!f) return;
      const fd = new FormData();
      fd.append("file", f);
      const resp = await fetch("/api/updater/offline-pack", { method: "POST", body: fd });
      const d = await resp.json();
      const alertBox = $("health-updater-alert");
      if (alertBox) {
        alertBox.innerHTML = resp.ok
          ? `<div class="callout callout-action" style="margin:0"><strong>✓ Ed25519 Offline Pack Installed:</strong> ${escHtml(d.summary)}</div>`
          : `<div class="callout callout-danger" style="margin:0">⛔ <strong>Pack Rejected:</strong> ${escHtml(d.detail || "Signature verification failed")}</div>`;
      }
      await loadUpdaterStatus(false, false);
    });
  }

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

  // --- v9.0 Day-7 Collapse Resilience UI Wiring (72h Scheduler, Botanical Key, Ration Coupler, Street A* Router) ---
  if ($("run-72h-crisis-btn")) {
    $("run-72h-crisis-btn").addEventListener("click", async () => {
      const out = $("crisis-72h-out");
      out.style.display = "block";
      out.innerHTML = "<em>Computing deterministic 72-hour stabilization DAG...</em>";
      const resp = await fetch("/api/survival/72h-plan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ situation_text: $("crisis-72h-input") ? $("crisis-72h-input").value : "" }),
      });
      const d = await resp.json();
      const rows = (d.schedule || [])
        .map(
          (a) =>
            `<div class="callout" style="margin:6px 0"><strong>[${escHtml(a.phase_window)} · #${escHtml(a.priority_rank)} · ${escHtml(a.safety_class)}] ${escHtml(a.title)}</strong><div style="margin-top:4px">${escHtml(a.exact_action)}</div><small style="color:var(--muted)">Tool/Manual: <code>${escHtml(a.linked_tool_or_manual)}</code> · Source: <code>${escHtml(a.source_doc_id)}</code></small></div>`
        )
        .join("");
      out.innerHTML = `<div style="font-size:0.84rem; margin-bottom:6px"><strong>${escHtml(d.governing_principle)}</strong></div>${rows}`;
    });
  }

  if ($("open-foraging-key-btn")) {
    $("open-foraging-key-btn").addEventListener("click", async () => {
      const panel = $("foraging-key-panel");
      if (panel.style.display === "block") {
        panel.style.display = "none";
        return;
      }
      panel.style.display = "block";
      const resp = await fetch("/api/foraging/keys");
      const data = await resp.json();
      const keys = data.species_keys || [];
      const opts = keys
        .map((k) => `<option value="${escHtml(k.species_id)}">${escHtml(k.common_name_en)} (${escHtml(k.scientific_name)} — ${escHtml(k.kcal_per_100g)} kcal/100g)</option>`)
        .join("");
      panel.innerHTML =
        `<div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center">` +
        `<select id="fk-cat" style="width:auto"><option value="plant">🌿 Leafy Green / Oak Acorn / Pine Bark</option><option value="mushroom_or_fungus">🍄 Wild Mushroom / Fungus (Test Gate)</option><option value="unknown_umbel_carrot_family">⚠️ Umbel / Wild Carrot / Parsley Lookalike</option></select>` +
        `<select id="fk-species" style="width:auto">${opts}</select>` +
        `<button type="button" class="btn btn-sm" id="fk-eval-safe-btn">Verify Positive Traits</button></div>` +
        `<div id="fk-eval-out" style="margin-top:8px"></div>`;
      $("fk-eval-safe-btn").addEventListener("click", async () => {
        const cat = $("fk-cat").value;
        const spId = $("fk-species").value;
        const spObj = keys.find((x) => x.species_id === spId);
        const ans = {};
        if (spObj) {
          (spObj.checkpoints || []).forEach((cp) => {
            ans[cp.check_id] = Boolean(cp.expected_safe_answer);
          });
        }
        const er = await fetch("/api/foraging/evaluate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ specimen_category: cat, species_id: spId, answers: ans }),
        });
        const ed = await er.json();
        $("fk-eval-out").innerHTML = ed.edibility_unlocked
          ? `<div class="callout callout-action"><strong>[${escHtml(ed.safety_classification)}] ${escHtml(ed.common_name_en)} (${escHtml(ed.kcal_per_100g)} kcal/100g):</strong> ${escHtml(ed.safe_preparation_en)}</div>`
          : `<div class="callout callout-danger"><strong>[${escHtml(ed.safety_classification)}] ${escHtml(ed.verdict)}:</strong> ${escHtml(ed.reason || ed.instruction || "")}</div>`;
      });
    });
  }

  async function renderInventoryRationPlan(consumeDay) {
    const out = $("inv-ration-out");
    if (!out) return;
    out.style.display = "block";
    const ep = consumeDay ? "/api/inventory/consume-day" : "/api/inventory/ration-schedule";
    const resp = await fetch(ep, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ adults: 2, children: 1, elderly: 1, target_days: 14, ration_mode: "austere_stretch", days_to_deduct: 1.0 }),
    });
    const raw = await resp.json();
    const plan = consumeDay ? raw.updated_plan_preview || raw : raw;
    if (consumeDay && typeof loadInventory === "function") loadInventory();
    const rows = (plan.daily_item_allocations || [])
      .map(
        (r) =>
          `<tr><td><strong>${escHtml(r.name)}</strong> (${escHtml(r.current_stock)} ${escHtml(r.unit)})</td><td>${escHtml(r.daily_grams_or_ml)} g/mL</td><td>${escHtml(r.daily_kcal)} kcal</td><td>${r.requires_10min_100c_boil ? "<strong>>=10m 100°C BOIL</strong>" : "Standard"}</td></tr>`
      )
      .join("");
    const warns = (plan.warnings || []).map((w) => `<li>${escHtml(w)}</li>`).join("");
    out.innerHTML =
      `<div style="font-size:0.86rem; margin-bottom:6px"><strong>Pantry Total:</strong> ${escHtml(plan.total_pantry_kcal)} kcal · <strong>Daily Target:</strong> ${escHtml(plan.daily_target_kcal)} kcal/day · <strong>Supported Runway:</strong> ${escHtml(plan.max_supported_days_at_mode)} days · <strong>Cooking Water:</strong> ${escHtml(plan.daily_cooking_water_required_L)} L/day</div>` +
      (rows ? `<table style="width:100%; font-size:0.84rem"><thead><tr><th>Item</th><th>Daily Portion</th><th>Energy</th><th>Safety Gate</th></tr></thead><tbody>${rows}</tbody></table>` : "") +
      (warns ? `<ul style="font-size:0.82rem; margin-top:6px">${warns}</ul>` : "");
  }
  if ($("inv-gen-ration-btn")) $("inv-gen-ration-btn").addEventListener("click", () => renderInventoryRationPlan(false));
  if ($("inv-consume-day-btn")) $("inv-consume-day-btn").addEventListener("click", () => renderInventoryRationPlan(true));

  document.querySelectorAll(".st-preset-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      if ($("st-orig") && btn.dataset.orig) $("st-orig").value = btn.dataset.orig;
      if ($("st-dest") && btn.dataset.dest) $("st-dest").value = btn.dataset.dest;
      if ($("st-block") && btn.dataset.block) $("st-block").value = btn.dataset.block;
      if ($("run-street-route-btn")) $("run-street-route-btn").click();
    });
  });

  if ($("run-street-route-btn")) {
    $("run-street-route-btn").addEventListener("click", async () => {
      const out = $("street-route-out");
      out.style.display = "block";
      const [oLat, oLon] = ($("st-orig").value || "40.2035,-8.4310").split(",").map((x) => parseFloat(x.trim()));
      const [dLat, dLon] = ($("st-dest").value || "40.2206,-8.4133").split(",").map((x) => parseFloat(x.trim()));
      const blkParts = ($("st-block").value || "").split(",").map((x) => parseFloat(x.trim()));
      const bzs = blkParts.length >= 2 && !isNaN(blkParts[0]) && !isNaN(blkParts[1])
        ? [{ lat: blkParts[0], lon: blkParts[1], radius_m: blkParts[2] || 150, label: "Blocked Bridge / Hazard" }]
        : [];
      const resp = await fetch("/api/maps/route-street", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ origin_lat: oLat, origin_lon: oLon, dest_lat: dLat, dest_lon: dLon, mode: $("st-mode").value, blocked_zones: bzs }),
      });
      const r = await resp.json();
      if (!resp.ok) {
        out.innerHTML = `<div class="callout callout-danger">${escHtml(r.detail || "Routing error")}</div>`;
        return;
      }
      // Plot turn-by-turn street detour polyline, blocked bridge exclusion zone & A/B endpoints right on the map!
      const rawLine = (r.geojson && r.geojson.geometry && r.geojson.geometry.coordinates) || [];
      const routeLatLons = rawLine.map((c) => [c[1], c[0]]);
      if (routeLatLons.length >= 2) {
        gis.measurePts = [];
        state.activeRouteCoords = routeLatLons;
        const hzFeats = bzs.map((bz) =>
          buildGeoCirclePolygon(bz.lat, bz.lon, bz.radius_m, {
            label: `⛔ ${bz.label} (${bz.radius_m}m)`,
            fill_color: "#dc2626",
            stroke_color: "#991b1b",
            fill_opacity: 0.25,
          })
        );
        hzFeats.push({
          type: "Feature",
          geometry: { type: "Point", coordinates: [oLon, oLat] },
          properties: { label: "A · Origin", fill_color: "#16a34a" },
        });
        hzFeats.push({
          type: "Feature",
          geometry: { type: "Point", coordinates: [dLon, dLat] },
          properties: { label: "B · Destination", fill_color: "#0071e3" },
        });
        state.activeHazardFeatures = hzFeats;
        if ($("gis-clear-measure-btn")) $("gis-clear-measure-btn").style.display = "inline-flex";
        syncMapLibreGeoJsonSources();
        requestGisDraw();
        const fitPts = routeLatLons.concat(bzs.map((b) => [b.lat, b.lon]));
        fitGisBoundsToLatLonPoints(fitPts, 15.6);
        if ($("aegis-gis-workstation")) {
          $("aegis-gis-workstation").scrollIntoView({ behavior: "smooth", block: "nearest" });
        }

        fetch("/api/maps/elevation-profile", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ coordinates: routeLatLons, samples: 72 }),
        })
          .then((pr) => (pr.ok ? pr.json() : null))
          .then((prof) => {
            if (prof) renderElevationChart(prof);
          })
          .catch(() => {});
      }

      const steps = (r.turn_by_turn_steps || []).slice(0, 14).map((s) => `<li>${escHtml(s.instruction)}</li>`).join("");
      out.innerHTML =
        `<div class="callout callout-action"><strong>Source:</strong> <code>${escHtml(r.routing_source)}</code> · <strong>Distance:</strong> ${escHtml(r.total_distance_km)} km (+${escHtml(r.total_ascent_m)} m ascent) · <strong>Est. Time:</strong> ${escHtml(r.estimated_duration_minutes)} min · <strong>March Water:</strong> ${escHtml(r.recommended_march_water_L)} L · <strong>Avoided:</strong> ${escHtml((r.avoided_blocked_zones || []).join(", ") || "None")}</div>` +
        `<ol style="font-size:0.84rem; margin-top:6px">${steps}</ol>`;
    });
  }

  if ($("run-well-watershed-btn")) {
    $("run-well-watershed-btn").addEventListener("click", async () => {
      const out = $("street-route-out");
      out.style.display = "block";
      const [wLat, wLon] = ($("st-orig").value || "40.175,-8.391").split(",").map((x) => parseFloat(x.trim()));
      const resp = await fetch("/api/maps/well-watershed", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ well_lat: wLat, well_lon: wLon }),
      });
      const w = await resp.json();
      if (!resp.ok) {
        out.innerHTML = `<div class="callout callout-danger">${escHtml(w.detail || "Well watershed error")}</div>`;
        return;
      }
      // Plot 250m upgradient/downgradient watershed sectors + dug well pin right on the map!
      const roseFeats = (w.compass_slope_rose || []).map((sec) => {
        const up = sec.groundwater_role === "UPGRADIENT_CATCHMENT_FLOWS_TOWARD_WELL";
        return buildGeoSectorWedge(wLat, wLon, sec.azimuth_deg, 21.5, 250, {
          label: up ? `↑ ${sec.direction} (+${sec.delta_vs_well_m}m UPHILL)` : "",
          fill_color: up ? "#f59e0b" : "#16a34a",
          stroke_color: up ? "#b45309" : "#15803d",
          fill_opacity: up ? 0.24 : 0.10,
        });
      });
      roseFeats.push({
        type: "Feature",
        geometry: { type: "Point", coordinates: [wLon, wLat] },
        properties: { label: `💧 Dug Well (${w.well_coordinates.srtm_elevation_m}m ASL)`, fill_color: "#0284c7" },
      });
      state.activeHazardFeatures = roseFeats;
      state.activeRouteCoords = null;
      gis.measurePts = [];
      if ($("gis-clear-measure-btn")) $("gis-clear-measure-btn").style.display = "inline-flex";
      syncMapLibreGeoJsonSources();
      requestGisDraw();
      flyGisTo(wLat, wLon, 15.2);
      if ($("aegis-gis-workstation")) {
        $("aegis-gis-workstation").scrollIntoView({ behavior: "smooth", block: "nearest" });
      }

      const upHz = (w.detected_upgradient_map_hazards_within_1km || [])
        .map((h) => `${h.name} (${h.kind}, ${h.distance_m}m away, +${h.elevation_delta_m}m)`)
        .join("; ");
      out.innerHTML =
        `<div class="callout"><strong>Dug-Well SRTM Elevation:</strong> ${escHtml(w.well_coordinates.srtm_elevation_m)} m ASL · <strong>Upgradient Catchment (Walk &amp; Inspect Uphill!):</strong> ${escHtml((w.upgradient_catchment_directions || []).join(", ") || "Flat terrain")}` +
        (upHz ? `<div style="margin-top:4px; font-size:0.83rem; color:var(--amber-text)"><strong>⚠️ Uphill Map Landuse Features Within 1 km:</strong> ${escHtml(upHz)}</div>` : "") +
        `<div style="margin-top:6px; font-size:0.83rem">${escHtml(w.law10_physical_sensor_boundary)}</div></div>`;
    });
  }

  // Boot initial Regional Profile, Emergency Dashboard, Mega Library stats & Updater
  initRegionalProfile();
  loadMegaLibraryStats();
  loadUpdaterStatus(false, false).then(() => {
    if (!navigator.webdriver || window.__AEGIS_AUTO_UPDATE_CHECK) {
      setTimeout(() => loadUpdaterStatus(true, true), 700);
    }
  });
})();
