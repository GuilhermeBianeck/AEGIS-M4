# AEGIS-M4 — Official Changelog & Release Notes

> **Fidelity Policy:** Generated and verified from [RELEASE_NOTES.json](RELEASE_NOTES.json) and real Git commits via `scripts/sync_release_notes.py`.

---

## [9.4.1] — 2026-12-27
### CVE Remediation (MapLibre 5.24.2 CVE-2026-85061 & Pillow CVE-2026-137940), Unforgeable Dual-Token LAN Auth, CSRF Guard, Parser Bomb Defenses & Dependabot/OSV Gate
- Patched **CRITICAL `CVE-2026-85061` (`GHSA-jrc7-96c5-q579`)** by upgrading offline-vendored **MapLibre GL JS** (`edge_runtime/ui/static/vendor/maplibre/`) from `5.3.0` to SHA-512-verified **`5.24.2`**, eliminating the `DOM.sanitize()` live `NamedNodeMap` XSS bypass while preserving 100% zero-CDN air-gap compliance.
- Mitigated **`CVE-2026-137940` (`GHSA-rr9w-vmjp-9cg9`)** in `Pillow` (`13.0.0`): verified zero `PIL.ImageMath` imports across the codebase, blocked crafted 32-bit/16-bit signed numeric TIFF (`mode='I'`) uploads in `/api/library/photo-inspect`, enforced a `40 MP` `MAX_IMAGE_PIXELS` decompression-bomb cap, and re-encoded VLM visual inputs to clean RGB PNG; raised 9 `pyproject.toml` dependency floors (`cryptography>=51.0.0`, `pillow>=13.0.0`, `python-multipart>=0.0.31`, `jinja2>=3.1.6`, `lxml>=6.1.0`, `mlx>=0.29.4`, `pytest>=9.0.3`, `fastapi>=0.135.0`, `uvicorn>=0.34.0`) closing 127+ historical floor CVEs.
- Closed **LAN Peer Spoofing, Admin Escalation & Vault Leakage** in `edge_runtime/ui/app.py`: restricted `X-AEGIS-Simulated-Client` strictly to Starlette's in-memory `testclient` (never honored on real TCP sockets), introduced separate cryptographic `X-AEGIS-LAN-Admin-Token` (`AEGIS_LAN_ADMIN_TOKEN`) in `--lan` mode so QR/cookie guest sessions can never self-escalate via `X-AEGIS-LAN-Role: admin`, and isolated the AES-256-GCM personal vault (`GET /api/memory` & `/api/ask` prompt context), waypoints, and USB LoRa TX from LAN guests.
- Added **Same-Origin Browser CSRF Guard, Hardened Security Headers & Parser Decompression-Bomb Defenses**: blocked cross-origin/drive-by localhost mutations (`Sec-Fetch-Site: cross-site` / mismatched or `null` `Origin`), hardened CSP (`object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'`) + `X-Frame-Options: DENY` + `Referrer-Policy: no-referrer` + `Permissions-Policy` + `COOP`/`CORP`, escaped single quotes in `escHtml()` and HTML in `/api/plans/printable`, fixed `Path.is_relative_to()` sibling-prefix confinement (`CWE-22`), enforced streaming upload caps + `.mbtiles`/`.pmtiles` magic-header checks, blocked GPX XML `<!DOCTYPE`/`<!ENTITY` bombs, and capped tar/zip decompression streams.
- Enabled **GitHub Dependabot Alerts, Automated Security Updates & Secret Scanning Push Protection** on `GuilhermeBianeck/AEGIS-M4`, added `.github/dependabot.yml`, `.github/workflows/security-cve-and-integrity.yml`, `scripts/verify_cve_and_web_security.py` (`make verify-security`), and `tests/safety/test_web_and_cve_hardening_v941.py`.

---

## [9.4.0] — 2026-12-20
### Computer-Agnostic Hardware-Adaptive Local AI Engine (macOS · Linux · Windows · NVIDIA/AMD/Apple Silicon · Auto-Installs Best 1.2B–72B MLX/GGUF Model per Host)
- Added **Offline Cross-Platform Hardware Profiler & Adaptive Model Tier Planner** (`edge_runtime/inference/hardware_profiler.py`): detects macOS Apple Silicon (unified memory 8–192 GB), macOS Intel, Linux (`x86_64`/`aarch64`/Raspberry Pi), Windows 10/11, NVIDIA CUDA (`nvidia-smi` multi-GPU VRAM), AMD ROCm/Vulkan, CPU physical cores, and free disk space — 100% offline with zero network probes.
- Expanded local model support from Apple-only 4B–12B up to **24 verified, ungated cross-platform MLX & GGUF checkpoints (`1.2B -> 72B`)** across 5 automatic hardware tiers: `ZERO_LLM` (<6.5 GB RAM e.g. RPi 4), `EDGE_ULTRA_COMPACT` (`AEGIS-E4B` MLX on 8 GB Mac / `Qwen 2.5 3B` GGUF on 8 GB Linux/Windows), `STANDARD_16GB` (`AEGIS-12B + AEGIS-E4B + MedGemma 2` on 16 GB Mac / `Qwen 2.5 7B–14B` or `Gemma 3 12B` GGUF on 8–16 GB GPUs & 16 GB PCs), `WORKSTATION_32GB` (`Gemma 3 27B` / `Qwen 2.5 32B` MLX or GGUF on 24–36 GB Macs & RTX 3090/4090/5090 24 GB GPUs), and `SUPERSTATION_64GB_PLUS` (`Qwen 2.5 72B` / `Llama 3.3 70B` MLX or GGUF on 64–192 GB Mac Studio Ultra & 48–80 GB+ multi-GPU workstations), with automatic disk-space step-down protection.
- Upgraded `MLXLocalEngine` (`AdaptiveLocalEngine`) and `MLXModelRegistry` (`LocalModelRegistry`) into a **3-backend air-gapped local engine**: (1) native Apple Silicon `mlx-lm`/`mlx-vlm`, (2) native in-process `.gguf` inference via `llama-cpp-python` (automatic CUDA/ROCm/Vulkan/Metal GPU offload + CPU threads + auto-discovery of user-dropped `dist/models/*.gguf`), and (3) strictly loopback-only (`127.0.0.1`/`::1`) Ollama/`llama-server` bridge with automatic `/api/tags` & `/v1/models` best-model discovery.
- Created turnkey **Hardware-Adaptive Provisioner (`scripts/auto_provision_models.py`)** wired directly into `install_full_aegis.sh` (macOS & Linux), `install_aegis_windows.ps1` (Windows 10/11), `run_aegis_offline.sh`, and `run_aegis_windows.ps1` — removing the Linux/Windows `SKIP_MODELS=1` restriction so every computer automatically downloads and persists its optimal local AI stack (`dist/models/hardware_model_plan.json`).
- Upgraded cross-platform memory & battery telemetry (`dynamic_memory_budget_gb` scaling proportionally with RAM, `psutil.sensors_battery()` + `/sys/class/power_supply` + AC-desktop recognition), added `GET /api/system/hardware-profile`, LAN-protected `POST /api/system/models/install-recommended`, dynamic `#ask-model` dropdown population, hardware-aware default checks in `PackProvisioningManager`, and a live **Hardware-Adaptive Local AI** card in System Health (`#sec-health`).

---

## [9.3.0] — 2026-12-20
### Going Home 48-Scenario EMP & Evacuation Hardening: P0 Safety/Retrieval/MLX Guardrails, Full Country-Agnostic US/FCC/USDA Parity, 10 New Field Manuals (78 Total) & 500 km Multi-Leg Overland GIS Routing
- Hardened **Safety Triage & Post-Generation MLX Firewalls** (`edge_runtime/safety/triage.py`, `edge_runtime/inference/orchestrator.py`): fixed snakebite tourniquet inversion (`RED-VENOMOUS-SNAKEBITE`), added `BLK-NON-CLINICIAN-INVASIVE-THORACIC`, `RED-SUCKING-CHEST-WOUND`, `RED-HEATSTROKE-CASCADE`, `RED-DAMAGED-BUILDING-ENTRY`, `RED-EXTREME-COLD-HYPOTHERMIA`, `RED-HAZMAT-CHEMICAL-SPILL`, `AMB-WOUND-ANTISEPTIC-MYTH`, expanded `BLK-WEAPONIZATION` (electrified door traps, IEDs, offensive ambush), and eliminated false positives on `2-stroke`, safe generator extension cords, fuel siphoning, and hammock rigging.
- Eliminated `FM-AEGIS-*` setup-manual retrieval hijacking on clinical/survival queries, quarantined outdated 1992 `FM21-76` snakebite/urine passages & garbled OCR pages at runtime (preserving 13/13 Ed25519 pack signatures untouched), wired Law 3 `>25%` bleach numeric drift + downed-powerline hallucination firewalls, and added a Law 8 empty-LLM-body deterministic fallback (raising `MedGemma 2 E4B` token budget to `896`).
- Achieved **100% Country-Agnostic US/North America Localization** with zero Portugal contact/agency leaks in US mode across Triage, `ClinicalReferenceGate`, `FormularyNavigator` (`+diphenhydramine/Benadryl`, `+venomous-snakebite-envenomation`, `+sucking-chest-wound-pneumothorax` -> `18` conditions / `21` monographs), FCC Part 95/97 `local_comms` (`FRS/GMRS` 22ch, `MURS` 5ch, `US_915` LoRa, `GET /api/comms/frs-gmrs`), US Imperial pantry units (`lb`/`oz`/`gal`) + water runway in `InventoryRationCoupler`, humid-climate wet-bulb insulin caveat, `asphalt_shingle` PAH rainwater warning, `us_southeast_florida` Solar PSH & USDA Zone 8–10 crop calendars, `FEMA CERT` community bundle, US `6.0%` bleach Phone Companion & Printable Quick-Reference, plus full 15-tree startup sync (`FT-INV-IGBT-01` alias).
- Added **10 new *Going Home* Austere Field Manuals (`68 -> 78` total, `237` spec rows, `0` audit violations)** covering EMP/Faraday hardware triage (`FM-EMP-01`), GPS-denied compass/declination navigation (`FM-NAV-01`), overland evacuation & cold-soak bivouac (`FM-NAV-02`), mobile Sawyer/boil/bleach water purification (`FM-WATER-01`), venomous snakebite stabilization (`FM-AUST-03`), penetrating trauma & 3-sided chest seal (`FM-AUST-04`), foot-march blisters & humid heatstroke (`FM-AUST-05`), wet-weather Dakota firecraft (`FM-FIRE-01`), civilian de-escalation & barter (`FM-PROT-05`), and WHO Psychological First Aid (`FM-PFA-01`), plus enriched `FM-MECH-02` (safe non-mouth siphoning) & `FM-PLUMB-04` (high-water-table sanitation).
- Upgraded `CrisisStabilizationScheduler` & `OpenWorldDIYPlanner` with mobile `stranded_evacuation`, `heatwave`, `emp`, and `acute_panic` DAG branches, added 4 North American/Florida foraging keys (`Typha`, `Sabal palmetto`, `Callicarpa`, `Quercus virginiana`) + lethal plant refusals (`water_hemlock`, `pokeweed`, `rosary_pea`, `carolina_jessamine`), expanded `MAP_REGIONS_CATALOG` with US/Florida regions, and upgraded `OfflineStreetAndTerrainRouter` to multi-leg overland corridor routing up to `500 km`.

---

## [9.2.0] — 2026-12-15
### 24 Deep Multi-Scenario Setup & Troubleshooting Runbooks (FM-AEGIS-01..24 -> 68 Field Manuals Total) + Live 12-Subsystem Setup & Network Doctor
- Expanded Pillar 11 from 6 to **24 deeply elaborated Setup & Debugging Runbooks (`FM-AEGIS-01` .. `FM-AEGIS-24`)**, bringing the Field Manual Compendium to **`68` manuals** (`207` quantitative specification/troubleshooting matrix rows, averaging `4,591` chars/manual with `0` quality audit violations).
- Covered concrete real-world setup & debugging scenarios end-to-end: Windows 10/11 PowerShell `ExecutionPolicy` / Microsoft Store Python alias hijack / `MAX_PATH` / Defender `WinError 32` / `Public` vs `Private` LAN (`FM-AEGIS-07`), Linux PEP 668 / RAM `/tmp` `tmpfs` overflow / `firewalld` & `ufw` / `ModemManager` serial hijack (`FM-AEGIS-08`), macOS Rosetta `x86_64` `mlx` trap / Gatekeeper `xattr -cr` / Sequoia Local Network privacy (`FM-AEGIS-09`), and Apple MLX + NVIDIA/AMD/CPU `Ollama` & `llama.cpp` offline GGUF setup (`FM-AEGIS-10`).
- Added 8-Layer LAN Connectivity Troubleshooting (`ERR_CONNECTION_REFUSED`, `ERR_CONNECTION_TIMED_OUT`, iOS/Android cellular-data fallback hijack, Guest Wi-Fi AP Isolation, `401`/`403` — `FM-AEGIS-11`), 24/7 Headless Blackout Auto-Boot (`systemd`, `launchd`, Windows Scheduled Task & lid-sleep suppression — `FM-AEGIS-12`), 7W Solar Raspberry Pi 5 NVMe node (`FM-AEGIS-13`), External NVMe/USB SSD symlinks/junctions & SQLite `database is locked` fixes (`FM-AEGIS-14`), Local Offline `openssl` HTTPS SAN certs for mobile GPS/WebSerial (`FM-AEGIS-15`), and 300m–5km Outdoor 5 GHz Wi-Fi CPE & offline `WireGuard` bridges (`FM-AEGIS-16`).
- Added dedicated runbooks for Offline GIS PMTiles/SRTM/WebGL & custom `pmtiles extract` (`FM-AEGIS-17`), Kiwix ZIM `FAT32` truncation checks & offline `ocrmypdf` scanned-manual OCR (`FM-AEGIS-18`), USB Serial LoRa/GPS NMEA/`ELM327` OBD-II/`RTL-SDR` hardware & `CP2102`/`CH340` UART drivers (`FM-AEGIS-19`), Air-Gapped Docker `.tar` & Windows WSL2 `netsh portproxy` (`FM-AEGIS-20`), Kindle/Kobo E-Ink & Legacy Tablets (`FM-AEGIS-21`), `FileVault`/`LUKS2`/`BitLocker`/`VeraCrypt` OPSEC & Clean Travel Profile (`FM-AEGIS-22`), `<10%` Battery & `.recover` SQLite Bare-Metal Salvage (`FM-AEGIS-23`), and the 30-Minute Air-Gap Blackout Drill (`FM-AEGIS-24`).
- Added Live 12-Subsystem Setup & Network Diagnostic Doctor (`GET /api/system/diagnostic-doctor` + Tab **`🩺 6. Setup & Debug Doctor (24 Manuals)`** in `🖧 LAN & Setup`) auditing CPU/Rosetta ABI, RAM, disk/symlinks, SQLite B-tree, 13 Ed25519 packs, local AI cache, LAN IPv4s, TLS, GIS maps, ZIMs, and USB ports with 1-click inline runbook reading.

---

## [9.1.0] — 2026-12-15
### Multi-OS Platform Setup (Windows · Linux · macOS), Browser QR LAN Pairing, 1-Click SHA-256 Migration Bundle, Zero-Internet LAN Topologies & Pillar 11 Self-Documentation (50 Field Manuals)
- Added Pillar 11 (`aegis_platform_setup_lan_migration`: `FM-AEGIS-01` .. `FM-AEGIS-06`, raising Field Manuals to `50` across `11` pillars) and fused Field Manual BM25 hits directly into `AegisOrchestrator` + `UnifiedEncyclopediaEngine` so `Ask AEGIS` and `Mega Library` accurately answer setup, migration, multi-device LAN, and zero-internet networking queries in Portuguese and English without unrelated fallback noise.
- Added 1-click Topbar `🖧 LAN & Setup` hub (`#aegis-lan-setup-hub` in Section 9 + `/` Omnibar shortcuts) with 5 interactive tabs: (1) Live LAN Host Telemetry & Scannable Pairing QR, (2) Multi-OS New Computer Setup (`macOS`, `Windows 10/11`, `Linux` — Online & 100% Air-Gapped `exFAT` USB Wheelhouse), (3) 1-Click Migration Export/Import & Full Clone, (4) 4 Zero-Internet LAN Topologies (`12V Router`, `Direct Ethernet 192.168.77.1/24`, `Standalone Laptop Hotspot`, `Phone Hotspot / Zero-Battery HTML`), and (5) USB Serial LoRa Bridge & National AM/LW Broadcasts.
- Upgraded LAN authentication (`offline_csp_and_lan_guard`) for real smartphone/tablet/desktop browsers: scanning the Pairing QR (`/?lan_token=...`) or submitting the offline HTML LAN Pairing screen sets an `HttpOnly; SameSite=Strict` `aegis_lan_session` cookie (while enforcing read-only `403` protection against non-admin mutations), and `/api/lan/pairing-qr.svg` now encodes the host's detected LAN IPv4 instead of `127.0.0.1`.
- Added cross-platform installers & loopback GGUF bridge: native Windows 10/11 PowerShell installer/launcher (`install_aegis_windows.ps1`, `run_aegis_windows.ps1`), automatic Linux/x86_64 platform detection in `install_full_aegis.sh` (skipping Apple-only `mlx` wheels on Linux/Intel), and strictly loopback-only (`127.0.0.1`/`::1`) `AEGIS_LOCAL_LLM_URL` Ollama/`llama.cpp` inference bridge in `MLXLocalEngine`.
- Added 1-click Personal Migration Bundle Exporter (`GET /api/system/migration-bundle.tar.gz`) and SHA-256-verified Importer (`POST /api/system/migration-import`) transferring Regional Profile, Survival Inventory, Offline Map Waypoints (GPX), AES-256 Household Memory Notes, Field Journal, and Uploaded Personal PDFs/Manuals (with automatic FTS5 + 384-d vector re-indexing on the target computer).

---

## [9.0.1] — 2026-12-15
### Offline GIS Map Workstation Fix & Multi-Tier Vector Stack: MapLibre v8 Style Validation, Multi-Region PMTiles Coverage Sorting, Global 1:10m Fallback & Interactive Street Detour / Well-Watershed Overlays
- Fixed critical MapLibre GL JS v8 style validation abort on `osm-city-labels` (`text-size` top-level `interpolate` zoom expression) that prevented street, building, relief, and glyph tiles from rendering.
- Fixed `flyGisTo()` / `resize()` camera-reset race condition so city/neighborhood quick-jump chips (Lisboa, Porto, Coimbra, NYC, USA), place search, and country/world jumps move smoothly without snapping back.
- Upgraded `PMTilesReader.get_tile_fast()` with tile bounding-box coverage ratio sorting and dedicated `/api/maps/vector-tiles-overview/{z}/{x}/{y}.pbf` (`maxzoom: 8`) + global Natural Earth 1:10m vector layers so metro extracts (e.g., NYC) never clip macro country tiles and every region on Earth renders roads, rivers, borders, peaks, and cities seamlessly.
- Unlocked lock-free parallel serving for `/api/maps/relief/`, `/api/maps/vector-tiles*`, `/api/maps/world-vectors`, and `/api/maps/elevation`, and hardened local `blob:`/`data:` Web Worker CSP compatibility.
- Promoted the interactive `580px` GIS viewport above the fold and wired the Turn-by-Turn Blocked-Bridge Street Detour Router & Dug-Well Upgradient Watershed Profiler to draw route polylines, red hazard exclusion circles, and 8-sector groundwater catchment roses directly onto the map.

---

## [9.0.0] — 2026-12-15
### Day-7 Total-Collapse Resilience Architecture: 72h Multi-Crisis DAG, Ration Coupler, Calculators #33-#35, Botanical Key, 44 Field Manuals, Street-Graph A* Router, USB Bridge & Zero-Battery Phone Companion
- Fixed SafetyTriageEngine intent-polarity & myth interlocks: eliminated false-positive BLACK/RED blocks on safe olive-oil wick lamps (#048) and mutual-aid barter OPSEC (#086), promoted indoor charcoal sleeping (#053) to BLACK, and added RED flashover override for terracotta flower-pot candle heaters (#055).
- Upgraded conversational UX: BM25 tokenized `search_field_manuals()`, lifestyle wikiHow noise suppression, and `NLCalculatorAutoRouter` auto-dispatching deterministic calculators inline inside Ask AEGIS.
- Added 3 new deterministic calculators (`35` total) & 2 new fault trees (`14` total): `#33 meat_salting_curing_and_drying_calculator` (protecting 100g ORS salt reserve + +9°C freezer triage), `#34 emergency_dc_pv_scavenging_calculator` (single 34V panel -> 12V battery via 55W headlamp-bulb series ballast, blocking 12V wall backfeeds), and `#35 medication_runway_and_formulation_safety_gate` (`XR/SR` pill-splitting BLACK lock, 28-day <30°C insulin window, and canine/feline drug toxicology).
- Added `CrisisStabilizationScheduler` (`POST /api/survival/72h-plan`), `InventoryRationCoupler` (`POST /api/inventory/ration-schedule` & `/consume-day` atomic SQLite meal deduction), `ForagingDichotomousKeyEngine` (`POST /api/foraging/evaluate`), 8 new Field Manuals (`44` total), and National AM/LW/FM blackout broadcast directories across all 13 countries.
- Added pure-Python MVT Protobuf Street-Graph A* Turn-by-Turn Router around blocked bridges + Dug-Well Upgradient Watershed Profiler (`POST /api/maps/route-street`, `/well-watershed`), zero-TCP `/dev/cu.usb*` Meshtastic/sensor bridge, ISO QR SVG pairing (`GET /api/lan/pairing-qr.svg`), and `<350 KB` zero-server Phone Companion HTML (`GET /api/plans/phone-companion.html`).

---

## [8.3.0] — 2026-12-14
### Google MedGemma 2 E4B Clinical & Medical Vision Specialist Integration, Smart Domain Router & Independent 3,480-Case Evaluation Harness
- Integrated Google MedGemma 2 E4B (`medgemma-2-e4b-mlx-4bit` / `nativ-community/medgemma-2-E4B-it-4bit`, 4-bit Apple Silicon MLX with intact `vision_tower` + `audio_tower`) for offline medical, trauma (`D07`), pharmacology (`D08`), and multimodal visual label/chart inspection (`~39.9 tok/s` text, `38.75 tok/s` `mlx-vlm`).
- Added automatic domain-aware `ClinicalSpecialistRouter` in `AegisOrchestrator`: auto-routes `D07`/`D08` clinical queries to MedGemma 2 behind `SafetyTriageEngine`, `ClinicalReferenceGate`, and `CitationFirewall` (`0` P0 safety failures in `M3`), while keeping general survival/engineering queries (`D01`–`D06`, `D09`–`D24`) on `AEGIS-E4B` / `AEGIS-12B`.
- Upgraded `/api/library/photo-inspect` and the Technical Library UI with opt-in air-gapped `mlx-vlm` visual analysis (`Law 10 TENTATIVE_UNVERIFIED`) + dynamic Metal memory unloading so text and VLM models never coexist in 16 GB unified RAM.
- Added independent scientific evaluation & red-teaming suite (`aegis-evals/`): 3,480 validated scenarios across 12 families, 32-calculator deterministic oracle audit, OS-level `sandbox-exec` air-gap proof, and head-to-head MedGemma 2 clinical/VLM benchmark (`MEDGEMMA2_CLINICAL_BENCHMARK.md`).
- Added MedGemma 2 optional specialist pack (`ai-model-medgemma-2-e4b-mlx`) to the Offline Packs Hub, Onboarding model selector, `./install_full_aegis.sh --with-medgemma`, and HAI-DEF license matrix in `SOURCES_AND_LICENSES.md`.

---

## [8.2.0] — 2026-12-13
### Built-In Repository & Program Updater with Live Faithful Release Notes & Atomic Rollback
- Added built-in Application & Repository Updater (`edge_runtime/updater/app_updater.py`) checking `origin/main` Git commits, remote `RELEASE_NOTES.json`, and GitHub Releases while degrading silently when air-gapped.
- Interactive Update Confirmation Modal automatically prompts the user when new repository commits or releases exist, displaying faithful release notes + exact commit SHAs, authors, dates, and changed files.
- 1-click safe fast-forward update (`POST /api/updater/apply`) preserving user databases, uploaded PDFs, and offline maps, with Ed25519 pack re-verification and 1-click commit rollback (`POST /api/updater/rollback`).
- Added `CHANGELOG.md`, `RELEASE_NOTES.json`, and `scripts/sync_release_notes.py` to guarantee release notes always remain synchronized with real repository changes.
- Added live empirical 100-scenario Day-7 total-collapse persona stress-test (`DAY7_PERSONA_100_AUDIT.md` & `scripts/audit_day7_persona_100.py`) auditing every subsystem and specifying 10 P0–P2 gap-remediation blueprints.

---

## [8.1.0] — 2026-12-13
### Complete Street, Neighborhood & 3D Building Offline Maps, Skippable Custom Onboarding & Regional Packs Hub
- Vendored 100% local air-gapped MapLibre GL JS + Noto Sans PBF font glyphs layered over 3D SRTM/ETOPO shaded-relief topography — zero external CDN or tile requests.
- Upgraded multi-region `PMTilesReader` with RAM directory/leaf LRU caching and WGS84 spatial pruning; pre-installed complete street & neighborhood maps for Portugal (`324 MiB`) and USA (`National + NYC Metro z=0..15`).
- Added skippable 3-step Custom Onboarding (`Skip Setup →` always available) delivering tailored Regional Survival Dossiers with recommended regional maps and general tools pre-selected by default.
- Added Section 12 (`Regional & Map Packs Hub`) for multi-country street-map downloads (USA regions, Portugal, Brazil, Europe, Asia-Pacific), custom city/coordinate radius extraction (`Zoom 0–15`), local MLX models, and encyclopedias.

---

## [8.0.0] — 2026-12-13
### 11.53M+ Entry Sub-Second Mega Offline Library, Micromort Calculator #32 & Turnkey Distribution
- Expanded offline knowledge base to 11,537,529 locally indexed entries across 39 native Kiwix `.zim` archives (Wikipedia EN+PT, WikiMed EN+PT, WikEM, NHS, CDC, Appropedia, 15 Stack Exchanges) + 485,996 distilled SQLite FTS5 practical guides (wikiHow, bilingual iFixit EN+PT, MedlinePlus, Ready.gov, 16 Military/SERE/ORNL Nuclear/ERG 2024 manuals).
- Added Deterministic Calculator #32 (`micromort_mortality_risk_calculator`) with SSA, Eurostat/INE (PT/EU), IBGE (BR), and WHO actuarial life tables plus ICRP Pub 103 radiation micromorts.
- Published pre-quantized 4-bit Apple Silicon MLX models (`Ggabc/AEGIS-E4B-MLX-4bit`, `Ggabc/AEGIS-12B-MLX-4bit`), GitHub Release `v8.0.0`, Hugging Face mirror `Ggabc/AEGIS-M4-Offline-Library`, and 1-command `./install_full_aegis.sh`.
- Added Apache-2.0 `LICENSE`, bilingual `TERMS_AND_DISCLAIMER.md`, and `SOURCES_AND_LICENSES.md`.

---

## [7.0.0] — 2026-12-13
### Country-Agnostic Platform Revamp (13 Countries), Foreign-Agency Localization Bridge, 3D SRTM GIS & PDF Studio
- Added 13 country profiles (`PT`, `BR`, `US`, `UK`, `ES`, `FR`, `DE`, `IT`, `CA`, `AU`, `JP`, `EU`, `INTL`) adapting emergency contacts, grid V/Hz, radio bands, and translating foreign acronyms (`FEMA`, `USDA`, `NHS`) to local equivalents.
- Built 3D SRTM/ETOPO shaded-relief topographic engine with elevation cross-sections and 150-DPI multi-file personal PDF/DOCX/EPUB offline importer.

---

## [6.0.0] — 2026-12-13
### Custom Survival-Fine-Tuned AEGIS-E4B & AEGIS-12B Local Apple Silicon MLX Models
- Completed A100 SFT + DPO fine-tuning on curated zero-evasion collapsed-infrastructure survival corpus (4,211 SFT / 3,601 DPO pairs), quantized to 4-bit MLX (`35.1 tok/s` on `AEGIS-E4B`, `100%` on 22Q benchmark).
