<div align="center">

# 🛡️ AEGIS-M4
### Air-Gapped Survival, Emergency Medicine & Infrastructure Intelligence Workstation

[![Release: v8.0.0](https://img.shields.io/badge/Release-v8.0.0_(Pre--Built_Packs)-0f5bd6?style=flat-square)](https://github.com/GuilhermeBianeck/AEGIS-M4/releases/tag/v8.0.0)
[![License: Apache-2.0](https://img.shields.io/badge/Code_License-Apache_2.0-0f5bd6?style=flat-square)](LICENSE)
[![HF Dataset: Offline Library](https://img.shields.io/badge/%F0%9F%A4%97_Offline_Packs-AEGIS--M4--Offline--Library-ffb300?style=flat-square)](https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library)
[![Offline Library: 11.5M+ Entries](https://img.shields.io/badge/Offline_Library-11.5M%2B_Entries_(%3C30ms)-1b6e35?style=flat-square)](#whats-in-the-115m-entry-offline-library)
[![Calculators: 35 Deterministic](https://img.shields.io/badge/Calculators-35_Pint_%2B_Decimal-b26a00?style=flat-square)](#35-deterministic-engineering--survival-calculators)
[![Local AI: AEGIS-E4B, AEGIS-12B & MedGemma 2](https://img.shields.io/badge/Local_MLX_Models-AEGIS--E4B_%C2%B7_AEGIS--12B_%C2%B7_MedGemma_2-6a1b9a?style=flat-square)](#custom-fine-tuned-local-ai-models--official-offline-data-mirrors)
[![Air-Gap: Kernel Verified](https://img.shields.io/badge/Air--Gap-macOS_sandbox--exec_Verified-222222?style=flat-square)](SECURITY.md)
[![Localization: 13 Countries](https://img.shields.io/badge/Localization-13_Countries_%C2%B7_EN_%7C_PT--PT_%7C_PT--BR-00796b?style=flat-square)](#country-agnostic-localization-bridge-solving-the-fema-problem)

**A computer-agnostic, hardware-adaptive, offline-first survival, clinical & infrastructure intelligence workstation for macOS (Apple Silicon & Intel), Linux, and Windows — automatically installing the best compatible local AI model (`1.2B`–`72B` MLX or GGUF) for your exact hardware when internet connectivity, power grids, telecommunications, and professional infrastructure are unavailable.**

[Quickstart](#-quickstart--offline-installation) ·
[11.5M+ Offline Library](#whats-in-the-115m-entry-offline-library) ·
[Fine-Tuned Models](#custom-fine-tuned-local-ai-models-apple-silicon-mlx) ·
[Architecture](#system-architecture--the-10-safety-laws) ·
[Competitor Comparison](#how-aegis-m4-compares-to-other-offline-survival-ais) ·
[Terms & Safety Disclaimers](TERMS_AND_DISCLAIMER.md) ·
[Português 🇵🇹🇧🇷](#-resumo-em-português)

</div>

---

> [!WARNING]
> **Mandatory Life-Safety & Regulatory Notice:** AEGIS-M4 is an educational preparedness and offline engineering/clinical reference workstation. **It is NOT a certified medical device, NOT a licensed clinician or professional engineer, and NOT a substitute for emergency services (`112` / `911` / `192` / `999`) whenever reachable.** Read **[TERMS_AND_DISCLAIMER.md](TERMS_AND_DISCLAIMER.md)** and **[SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md)** before operating or redistributing this system.

---

## Why AEGIS-M4 Exists

Most "offline survival AI" projects wrap an off-the-shelf 3B–8B chat model around raw text chunks. Under real emergency pressure, unguarded small models **hallucinate drug dosages, miscalculate cold-temperature solar PV string voltages, extrapolate lethal low-acid canning times, suggest running generators in garages, or cite US-only agencies (`FEMA`) to users in Europe or South America.**

**AEGIS-M4 is architected differently.** It is not an improvising chatbot—it is an air-gapped field engineering and emergency reference workstation combining:

1. **Pre-Inference Deterministic Safety Triage (`GREEN` / `AMBER` / `RED` / `BLACK`):** Runs *before* retrieval or AI generation. High-lethality hazards (Carbon Monoxide, mains backfeeding, unisolated `400 V+` EV/PV DC buses, chemical water contamination, botulism-risk canning) enforce non-bypassable hard stops.
2. **11,537,529+ Offline Articles, Textbooks, Manuals & Repair Guides (`< 30 ms` Search):** Combines **3,417 Tier 1–3 Ed25519-signed engineering/clinical records** with **39 native Kiwix `.zim` Xapian archives** and **485,996 distilled plain-text SQLite FTS5 guides**—strictly subordinated so community articles can *never* override primary safety rules.
3. **35 Unit-Checked Deterministic Calculators (`Pint` + `Decimal` + `Pydantic v2`):** Zero LLM mental math on PV cold $V_{oc}$, emergency `34V -> 12V` headlamp-bulb solar scavenging, wire sizing, water chlorination, WHO ORS, zero-power meat dry-salting, chronic medication `XR/SR` pill-splitting & insulin stability, USDA pressure canning, 3-tier crop disease IPM, Renault Zoe/EV BMS SOH, lime/concrete mortar, rigging WLL, LoRa link budgets, or **Micromort & Actuarial Mortality Risk**.
4. **Custom Survival-Fine-Tuned & Clinical Specialist Local MLX Models (`AEGIS-E4B`, `AEGIS-12B` & `MedGemma 2 E4B`):** Combines Google Gemma 4 survival-tuned checkpoints (`SFT + DPO`, `35.1 tok/s` on `AEGIS-E4B`) with automatic domain-aware routing of `D07`/`D08` medical queries and offline medication-label/clinical-chart photo inspection (`mlx-vlm`) to **Google MedGemma 2 E4B** (`4-bit MLX`, `~34 tok/s`), strictly behind deterministic safety interlocks.
5. **Country-Agnostic Localization Bridge + Street/Neighborhood & 3D SRTM Offline GIS + Custom Onboarding:** Adapts power grids (`230V/50Hz` vs `120V/60Hz`), radio spectrum rules (`PMR446/EU868` vs `FRS/US915`), emergency numbers, and institutional equivalents across **13 country profiles** (`EN`, `PT-PT`, `PT-BR`). Features a **skippable 3-step Custom Onboarding & Regional/General Packs Hub** (with recommended defaults pre-selected & downloaded by nature), **complete OpenStreetMap vector street, neighborhood (`bairro`), 3D building & survival POI maps** layered over **3D SRTM/ETOPO shaded relief**, and **150-DPI offline PDF import**.
6. **Zero-LLM Emergency Fallback Mode (`< 8 ms` Boot, `18 MB` RAM) + Built-In Faithful Updater:** Operates even if the LLM weights are unloaded or laptop battery drops below `10%`, and includes a built-in **Repository, Program & Offline Signed-Pack Updater** (`Section 10` / Topbar `v8.2.0` pill) that prompts with faithful bilingual release notes (`RELEASE_NOTES.json` + exact Git commit deltas) whenever new updates arrive, with 1-click atomic rollback and air-gapped USB `.tar.gz` update support.

---

## Platform Showcase (100% Local `127.0.0.1` · Zero External Requests)

| **11.53M+ Mega Offline Library (`14/14` Pillars)** | **13-Country Setup & Cultural Localization Bridge** |
|---|---|
| ![Mega Offline Library](docs/assets/01_mega_library_11m.jpg) | ![Country Setup Wizard](docs/assets/02_country_setup_wizard.jpg) |
| **3D Shaded-Relief SRTM/ETOPO Topographic GIS** | **Ask AEGIS (`AEGIS-12B` 4-Bit Apple Silicon MLX)** |
| ![3D SRTM Offline GIS](docs/assets/03_offline_3d_srtm_gis.jpg) | ![Ask AEGIS 12B MLX](docs/assets/05_ask_aegis_12b_mlx.jpg) |

---

## What's in the 11.5M+ Entry Offline Library

Provisioned locally via `make build-mega-library` ([scripts/build_mega_offline_library.py](scripts/build_mega_offline_library.py)) into `~18.7 GiB` on disk using SHA-256 verification and stream-distillation (stripping multi-GB decorative images from web archives into zlib-compressed SQLite FTS5 text while preserving **100% of article text, authors, and open-license notices**):

| # | Offline Knowledge Pillar | Indexed Entries | Search Latency | License Summary |
|---|---|---:|---:|---|
| **0** | **AEGIS Tier 1–3 Engineering, Clinical & Standards Core** (Ed25519-signed records, 78 field manuals incl. EMP/Overland/Trauma & 24 setup/debug runbooks, 15 fault trees) | `3,417` | `< 4 ms` | Public Domain / Apache-2.0 |
| **1** | **Wikipedia Multilingual Encyclopedia (`EN` + `PT`)** — English Top 1M+ (`wikipedia_en_top1m_mini`) + Unabridged Top EN + **100% Complete Portuguese Wikipedia** (`wikipedia_pt_all_mini` + `wikipedia_pt_top_nopic`) + Chemistry & Physics (`EN`+`PT`) | `10,076,237` | `3.7 – 29 ms` | CC BY-SA 4.0 |
| **2** | **WikiMed Medical Encyclopedia (`EN` + `PT`)** — Unabridged `wikipedia_en_medicine_nopic` + `wikipedia_pt_medicine_nopic` | `404,321` | `~10 ms` | CC BY-SA 4.0 |
| **3** | **MedlinePlus (U.S. National Library of Medicine / NIH)** — Health topics, symptoms, lab tests & genetics | `8,674` | `~4 ms` | Public Domain (NLM) |
| **4** | **UK NHS Medicines A to Z** — Indications, cautions, interactions & side effects | `1,347` | `~10 ms` | UK OGL v3.0 |
| **5** | **WikEM Emergency Medicine** — Point-of-care acute clinical reference wiki | `3,782` | `~10 ms` | CC BY-SA 4.0 |
| **6** | **Ready.gov (FEMA) Preparedness Guides** — Localized dynamically via the Cultural Localization Bridge | `2,215` | `~5 ms` | Public Domain |
| **7** | **CDC Travelers' Health & Yellow Book** — Infectious diseases, waterborne outbreaks & sanitation | `1,883` | `~12 ms` | Public Domain |
| **8** | **Military Medicine, SERE, Nuclear Fallout, HAZMAT, WHO/IFRC & USDA Canning** — *Hospital Corpsman (`NAVEDTRA 14295`)*, *Emergency War Surgery*, *USAF SERE (`AFH 10-644`)*, *Army Survival (`ATP 3-50.21`)*, *Cold Weather (`TC 21-3`)*, *Field Water (`TB MED 577`)*, *Heat (`TB MED 507`)*, Cresson Kearny *Nuclear War Survival Skills (`ORNL-5037`)*, DOT *ERG 2024* (HAZMAT), JTS *Prolonged Casualty Care*, *USDA Home Canning*, *IFRC First Aid 2020*, WHO *Basic Emergency Care*, *IMPAC Childbirth* & *Drinking-Water Quality* | `3,189` | `4 – 15 ms` | Public Domain / WHO & IFRC NC* |
| **9** | **Micromort & Actuarial Mortality Risk References** — US SSA 2023, Eurostat/INE (PT/EU), IBGE (BR) & WHO Life Tables in micromorts/yr & day, CDC Death Rates, NHTSA, NWS Lightning, ICRP Pub 103 Radiation (`+ Calculator #32`) | `110` | `~17 ms` | Public Domain / Open Official Stats |
| **10** | **wikiHow Practical How-To Guides** — Step-by-step survival, craft, household & emergency guides | `197,240` | `~12 ms` | CC BY-NC-SA 3.0* |
| **11** | **iFixit Hardware & Appliance Repair Guides (`EN` + `PT` Bilingual)** — `83,571` English + `85,120` Portuguese teardown & component replacement guides | `168,691` | `8 – 64 ms` | CC BY-NC-SA 3.0* |
| **12** | **Appropedia, Energypedia, WikiCiv, Gardenology & Staple Cooking** — Off-grid solar, micro-hydro, biosand filters, biogas, rebuilding technology & pantry recipes | `86,851` | `~18 ms` | CC BY-SA / Public Domain |
| **13** | **15 Stack Exchange Practical Q&A Sites** — Home Improvement & DIY (`105,908`), Motor Vehicle Mechanics, Amateur Radio (`Ham`), The Great Outdoors, Gardening, Cooking, Woodworking, Medical Sciences, Veterinary/Pets, Sustainable Living, Lifehacks, Chemistry, Biology, Arduino, Raspberry Pi | `579,572` | `~10 ms` | CC BY-SA 2.5/3.0/4.0 |
| | **TOTAL LOCALLY INDEXED OFFLINE ENTRIES** | **`11,537,529`** | **`< 30 ms` typ.** | See [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md) |

*\*Note on Non-Commercial Sources:* Collections marked `*` carry non-commercial open licenses (`CC BY-NC-SA 3.0`). For commercial deployments, run `python scripts/build_mega_offline_library.py --commercial-only` to exclude all non-commercial packs automatically.

---

## System Architecture & The 10 Safety Laws

```mermaid
flowchart TD
    Q["User Query / Photo / Diagnostic Input"] --> T["Law 2: Deterministic Safety Triage Engine<br/>(GREEN · AMBER · RED · BLACK — Non-Bypassable)"]
    T -->|"BLACK or Override Attempt"| STOP["Immediate Protective Action & Hard Stop<br/>(Zero LLM Generation)"]
    T -->|"GREEN / AMBER / RED"| TOOLS["Law 3 & Law 5: Deterministic Layer<br/>35 Pint/Decimal Calculators + 14 Prerequisite-Locked Fault Trees"]
    TOOLS --> RET["Sub-30ms Multi-Tier Air-Gapped Retrieval"]
    RET --> T1["Tier 1–3 Ed25519 Signed Core<br/>(3,417 Records + 78 Field Manuals)"]
    RET --> USR["Tier 1 Personal PDF/File Vault<br/>(150-DPI PDF Studio + Injection Guard)"]
    RET --> MEGA["Tier 4–7 Mega Offline Library<br/>(39 Kiwix ZIMs + 486k FTS5 Guides = 11.53M Entries)"]
    T1 & USR & MEGA --> LOC["13-Country Cultural Localization Bridge<br/>(Translates FEMA/USDA/NHS + Local Grid V/Hz & Radio Rules)"]
    LOC --> FW["Law 1 Citation & Numerical Firewall"]
    FW -->|"FULL / ECONOMY Mode"| MLX["Apple Silicon 4-Bit MLX Smart Router<br/>(AEGIS-E4B @ 35 tok/s · AEGIS-12B @ 14 tok/s · MedGemma 2 E4B Clinical + VLM)"]
    FW -->|"REFERENCE / EMERGENCY Mode (<10% Battery)"| ZLLM["Zero-LLM Deterministic Synthesis<br/>(<8 ms Boot · 18 MB RSS)"]
```

Every subsystem enforces the **10 Non-Negotiable Engineering & Safety Laws** documented in [SAFETY_POLICY.md](SAFETY_POLICY.md):
- **Law 1 — Evidence-Grounded, Not Pretend Omniscience:** Zero unsupported actionable claims; hard abstention on unknown OEM part pinouts or unverified specs.
- **Law 2 — Safety Before Answer Generation:** Deterministic triage runs prior to retrieval or LLM inference.
- **Law 3 — Deterministic Calculations:** Explicit `Pint` physical units mandatory (`require_quantity`); unitless bare numbers are rejected.
- **Law 4 — No Unverified Technical Substitutions:** Explicit package pinout, gate-charge, refrigerant lubricant/flammability, and BMS chemistry compatibility gates.
- **Law 5 — Structured Safety-Critical Workflows:** Acyclic diagnostic fault-tree state machines with immutable SQLite measurement logs.
- **Law 6 — No Fake Implementation:** Zero placeholder math, zero dummy citations, zero skipped verification gates.
- **Law 7 — Offline Means Offline:** Verified inside Darwin kernel `sandbox-exec (deny network*)`.
- **Law 8 — Degrade Gracefully:** Full emergency dashboard, calculators, maps, and 11.5M-article library operate even with the LLM completely disabled.
- **Law 9 — Account for Missing Tools:** Workflows check user inventory for multimeters, discharge resistors, torque wrenches, or DPD chlorine kits and offer safe fallbacks.
- **Law 10 — Preserve Uncertainty:** Explicitly labels verified measurements vs. derived estimates vs. tentative visual observations.

---

## Custom Fine-Tuned Local AI Models & Official Offline Data Mirrors

Because GitHub blocks `> 100 MB` files inside raw `git push` commits, all multi-gigabyte AI weights, 3D SRTM topographic maps, and pre-compiled encyclopedic databases are **officially published with SHA-256 verification on Hugging Face Hub and GitHub Releases**, and downloaded automatically by `./install_full_aegis.sh`:

### 1. Ready-to-Run 4-Bit Apple Silicon MLX Models (Zero Local Conversion Needed)

| Model | Ready-to-Run 4-Bit MLX Repo | Master Checkpoint | 4-Bit Disk / Metal RAM | Warm TTFT | Speed | Role & Multimodal Vision |
|---|---|---|---:|---:|---:|---|
| **AEGIS-E4B** *(Fast / Economy)* | [`Ggabc/AEGIS-E4B-MLX-4bit`](https://huggingface.co/Ggabc/AEGIS-E4B-MLX-4bit) | [`Ggabc/AEGIS-E4B`](https://huggingface.co/Ggabc/AEGIS-E4B) | `3.94 GB` / `4.00 GB` | `103.6 ms` | **`35.1 tok/s`** | General 24-domain survival & engineering (`22/22` survival eval) |
| **MedGemma 2 E4B** *(Clinical & VLM Specialist)* | [`nativ-community/medgemma-2-E4B-it-4bit`](https://huggingface.co/nativ-community/medgemma-2-E4B-it-4bit) | [`google/medgemma-2-E4B-it`](https://huggingface.co/google/medgemma-2-E4B-it) | `5.15 GB` / `6.43 GB` | `118.0 ms` | **`~34.4 tok/s`** | Auto-routed `D07`/`D08` clinical specialist + offline `mlx-vlm` label/chart vision |
| **AEGIS-12B** *(Deep Reasoning)* | [`Ggabc/AEGIS-12B-MLX-4bit`](https://huggingface.co/Ggabc/AEGIS-12B-MLX-4bit) | [`Ggabc/AEGIS-12B`](https://huggingface.co/Ggabc/AEGIS-12B) | `6.27 GB` / `6.37 GB` | `362.6 ms` | **`13.7 tok/s`** | Multi-system engineering & deep diagnostics (`22/22` survival eval) |

*(Measured on 16 GB unified memory Apple Silicon; dynamic model unloading ensures only one 4-bit checkpoint occupies Metal RAM at a time, staying well inside the `<= 12.5 GB` unified-memory ceiling. `AEGIS-E4B` / `AEGIS-12B` weights are governed by the [Gemma Terms of Use](https://ai.google.dev/gemma/terms); `MedGemma 2 E4B` is an optional clinical specialist checkpoint governed by the [Google Health AI Developer Foundations (HAI-DEF) Terms of Use](https://developers.google.com/health-ai-developer-foundations/terms).)*

### 2. Official Pre-Compiled Offline Encyclopedias & 3D SRTM GIS Bundles

| Hosted Package | Official Download Mirrors | Contents & Size |
|---|---|---|
| **Pre-Compiled 485,996-Article FTS5 Mega-Encyclopedia** (`aegis_mega_encyclopedia_v8.db.gz`) | [GitHub Release `v8.0.0`](https://github.com/GuilhermeBianeck/AEGIS-M4/releases/tag/v8.0.0) · [Hugging Face `Ggabc/AEGIS-M4-Offline-Library`](https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library) | `1.4 GB` compressed (`2.03 GB` unpacked SQLite FTS5) — ready-to-search wikiHow (`197k`), bilingual iFixit (`EN` `83.5k` + `PT` `85.1k`), MedlinePlus, Ready.gov, 16 Military/SERE/ORNL Nuclear/DOT ERG 2024/WHO/IFRC Manuals, USDA Canning, Micromort Life Tables & DIY Stack Exchange |
| **3D Shaded-Relief SRTM/ETOPO Offline GIS Pack** (`aegis_offline_gis_pack_v8.tar.gz`) | [GitHub Release `v8.0.0`](https://github.com/GuilhermeBianeck/AEGIS-M4/releases/tag/v8.0.0) · [Hugging Face `Ggabc/AEGIS-M4-Offline-Library`](https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library) | `64 MB` — SRTM/ETOPO Digital Elevation Models (`aegis_dem_tiles.sqlite`) + Natural Earth `1:10m` rivers, lakes, `25,609` road corridors, `6,125` cities & `644` mountain peaks |
| **Open-License Native Kiwix `.zim` Mirror** (`zims/*.zim`) | [Hugging Face `Ggabc/AEGIS-M4-Offline-Library`](https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library) + Official Kiwix Mirrors | `11,048,116` entries across Wikipedia (`EN` Top 1M+ & Unabridged + **100% Complete `PT`**), WikiMed (`EN`+`PT`), WikEM, UK NHS Medicines, CDC, Appropedia, Energypedia, WikiCiv & 14 Stack Exchange sites |
| **Printable Zero-LLM Emergency Quick-Reference** (`AEGIS_Emergency_Quick_Reference.pdf`) | [GitHub Release `v8.0.0`](https://github.com/GuilhermeBianeck/AEGIS-M4/releases/tag/v8.0.0) | Standalone printable survival & first-aid emergency sheets |

---

## How AEGIS-M4 Compares to Other Offline Survival AIs

| Feature | **AEGIS-M4 v8.0** | **Survival LLM** | **Project NOMAD** |
|---|---|---|---|
| **Offline Searchable Entries** | **`11,537,529+` (`EN` + `PT`)** | ~1,500,000 (`EN` only) | User-selected ZIMs |
| **Deterministic Physics / Survival Calculators** | **32 (`Pint` + `Decimal`)** | 0 | 0 (CyberChef only) |
| **Pre-LLM Safety Triage & Fault-Tree Interlocks** | **Yes (`GREEN/AMBER/RED/BLACK` + 12 DAGs)** | Prompt-only | None |
| **Custom Survival Fine-Tuned Models** | **Yes (`AEGIS-E4B` & `AEGIS-12B` SFT+DPO)** | Base Ollama models | Base Ollama models |
| **Country-Agnostic Localization Bridge** | **13 Countries (`FEMA` -> `ANEPC` / `Defesa Civil`, V/Hz, Radio)** | US/UK English | English |
| **Offline Street, Neighborhood & 3D Topographic GIS** | **OpenStreetMap Vector Streets, Bairros, 3D Buildings & POIs + 3D SRTM Relief (Multi-Country & Custom City Downloader)** | None | Flat street PMTiles |
| **Personal PDF Upload + Visual Page Viewer** | **150-DPI PDF Page Renderer + DOCX/EPUB/CSV/GPX** | Text extraction only | Manual upload |
| **Encrypted Household Context Vault** | **AES-256-GCM + Undo** | Plain-text JSON | Unencrypted notes |
| **Ed25519 Signed Packs + Kernel Air-Gap Proof** | **13 Ed25519 Packs + `sandbox-exec (deny network*)`** | Daily web update ping | Docker stack |

*(Full audit in [COMPETITIVE_ANALYSIS.md](COMPETITIVE_ANALYSIS.md).)*

---

## 32 Deterministic Engineering & Survival Calculators

![Micromort & Actuarial Calculator](docs/assets/04_calculators_micromort.jpg)

All 32 calculators in `edge_runtime/calculators/` enforce dimensional analysis (`Pint`), boundary checks, explicit assumptions, and mandatory rejection of unsafe or incomplete inputs:

- **Electrical, Solar PV & EV High-Voltage:** `pv_cold_voc_calculator`, `cable_voltage_drop_calculator`, `battery_runtime_calculator`, `solar_production_estimator`, `ev_bms_soh_diagnostic_evaluator` (Renault Zoe / Li-ion cell imbalance & HV isolation).
- **Water, Sanitation & Food Safety:** `water_supply_planner`, `water_treatment_safety_check` (free chlorine residual vs. chemical/fuel rejection), `sodis_and_rainwater_calculator`, `food_ration_nutrition_planner`, `food_preservation_validator` (USDA altitude-adjusted pressure canning), `fermentation_brine_and_saline_calculator` (WHO reduced-osmolarity ORS, wound saline, lacto-fermentation).
- **Agronomy, Homestead Chemistry & Construction:** `agriculture_soil_crop_planner`, `agronomy_crop_disease_and_ipm` (3-tier organic/chemical/zero-supply disease triage), `diy_soap_saponification_calculator`, `material_mix_and_compatibility_checker`, `construction_mortar_concrete_calculator` (NHL 3.5 lime mortar & structural concrete), `house_protection_hardening_planner`.
- **Mechanical, Welding, Machining, HVAC & Rigging:** `welding_parameter_lookup`, `fastener_torque_lookup`, `machining_tap_drill_and_speed_calculator`, `two_stroke_fuel_and_engine_diag_calculator`, `fuel_consumption_planner`, `pump_head_power_calculator`, `refrigerant_pt_reference`, `rigging_load_calculator`.
- **Navigation, Radio Comms, Human Factors & Actuarial Risk:** `navigation_geodesy_calculator` (WGS84 geodesy & Naismith terrain march time), `antenna_dimension_calculator` (ANACOM/FCC/ITU compliance), `lora_mesh_link_calculator`, `environmental_exposure_calculator` (heat index & wind chill), `work_rest_fatigue_planner`, **`micromort_mortality_risk_calculator` (#32 — SSA, Eurostat PT/EU, IBGE BR & WHO life tables + ICRP Pub 103 radiation micromorts)**.

---

## Country-Agnostic Localization Bridge (Solving "The FEMA Problem")

Technical survival manuals from the United States (`FEMA`, `USDA`, `OSHA`, `US Army FM/TM`) or UK (`NHS`) contain invaluable universal physics and medicine, **but foreign acronyms, `120 V / 60 Hz` wiring assumptions, `°F / psi / gallons`, and US radio bands confuse or endanger users in other countries.**

AEGIS-M4's **Cultural Localization Bridge** (`edge_runtime/localization/country_profiles.py`) supports **13 Profiles** (`Portugal`, `Brazil`, `United States`, `United Kingdom`, `Spain`, `France`, `Germany/DACH`, `Italy`, `Canada`, `Australia`, `Japan`, `European Union`, and `Country-Agnostic Off-Grid`):
- Automatically explains foreign citations in local institutional terms (e.g., mapping `FEMA` -> `ANEPC` in Portugal or `Defesa Civil` in Brazil; `NHS/FDA` -> `DGS / INFARMED` or `SUS / ANVISA`; `FCC` -> `ANACOM` or `ANATEL`).
- Adapts emergency numbers, electrical grid voltage/frequency/standards (`RTIEBT`, `NBR 5410`, `NEC`, `BS 7671`), unlicensed radio allocations (`PMR446 / LoRa EU868` vs. `FRS / LoRa 915`), local bleach % warnings (`3.5–5%` PT vs `6–8.25%` US vs `2–2.5%` BR), and offline GIS map viewports.
- **Skippable Custom Onboarding & Regional/General Packs Hub (`Section 12`):** Select your primary country and language (or click **Skip** anytime) to immediately receive a tailored regional survival dossier, while recommended default street maps, local MLX AI models, 32 calculators, 36 field manuals, and offline encyclopedias come **pre-selected and downloaded by default**. Download additional complete street, neighborhood & building `.pmtiles` packs for **Portugal**, **United States** (National + Northeast, California/West, Florida/Southeast, Texas/South, Midwest, Pacific NW, NYC Metro), **Brazil** (Sudeste, Sul, Planalto Central, Nordeste), **Europe, Canada, Australia, Japan**, or **any custom city/coordinate radius (`Zoom 0–15`, overzoomed cleanly to `Zoom 19`)**.

---

## 🚀 Quickstart, Multi-OS Setup (`macOS` · `Linux` · `Windows 10/11`), LAN Hosting & Migration

### Prerequisites & Hardware-Adaptive Auto-Model Tiers (`v9.4.0`)
- **Runs on ANY Computer (`macOS` Apple Silicon & Intel · `Linux` x86_64/ARM64/RPi · `Windows 10/11`):** During installation, `scripts/auto_provision_models.py` inspects your host's OS, CPU cores, unified RAM, NVIDIA CUDA / AMD ROCm / Vulkan GPU VRAM, and free disk space, then automatically downloads and configures the **best compatible local AI model(s)** without OOM crashes or swap thrashing:

| Detected Computer Class | Automatic Hardware Tier | Backend | Automatically Provisioned Best Local AI Model(s) |
|---|---|---|---|
| **< 6.5 GB RAM** *(e.g. Raspberry Pi 4 4 GB)* | `ZERO_LLM` | Deterministic | Zero-LLM Reference Mode (35 calculators, 78 manuals, 15 fault trees, maps & encyclopedia) |
| **8 GB Apple Silicon Mac** *(M1–M4 Air)* | `EDGE_ULTRA_COMPACT` | Native Metal `MLX` | `AEGIS-E4B` (4.0 GB fine-tuned) + `LFM2.5-1.2B` (never swaps 12B!) |
| **8 GB Windows / Linux / RPi 5** *(CPU)* | `EDGE_ULTRA_COMPACT` | Native `llama.cpp` GGUF / Ollama | `Gemma 3 4B` / `Qwen 2.5 3B` GGUF (`Q4_K_M`, 2.0–2.6 GB) |
| **16 GB Apple Silicon Mac** *(M1–M5)* | `STANDARD_16GB` | Native Metal `MLX` | `AEGIS-12B` (6.3 GB) + `AEGIS-E4B` (4.0 GB) + `MedGemma 2 E4B` (4.8 GB clinical/VLM) |
| **8–16 GB NVIDIA/AMD GPU or 16 GB PC** | `STANDARD_16GB` | Native `llama.cpp` GGUF (CUDA/ROCm/CPU) | `Qwen 2.5 7B` (8 GB VRAM / 16 GB CPU) or `Qwen 2.5 14B` / `Gemma 3 12B` (12–16 GB VRAM) |
| **24–36 GB Apple Silicon** *(Pro/Max)* | `WORKSTATION_32GB` | Native Metal `MLX` | `Gemma 3 27B` (24 GB) or `Qwen 2.5 32B` (32–36 GB) + `AEGIS-12B` + `MedGemma 2 E4B` |
| **20–32 GB GPU** *(RTX 3090/4090/5090, RX 7900 XTX)* | `WORKSTATION_32GB` | Native `llama.cpp` GGUF (Full GPU) | `Qwen 2.5 32B` (`19.9 GB`) or `Gemma 3 27B` (`16.6 GB`) + `Gemma 3 12B` / `Qwen 2.5 7B` |
| **48–192 GB Apple Silicon** *(Max/Ultra)* | `SUPERSTATION_64GB_PLUS` | Native Metal `MLX` | `Gemma 3 27B 8-bit` (48 GB) or `Qwen 2.5 72B` / `Llama 3.3 70B` (64–192 GB) + `AEGIS-12B` |
| **48–80 GB+ Multi-GPU** *(Dual 3090/4090, A6000, A100)* | `SUPERSTATION_64GB_PLUS` | Native `llama.cpp` GGUF (Multi-GPU) | `Llama 3.3 70B` (`42.5 GB`) or `Qwen 2.5 72B` (`47.4 GB`) + fast economy companion |

- **Inspect your machine anytime offline before downloading:** `python scripts/auto_provision_models.py --inspect` (or check **System Health -> Hardware-Adaptive Local AI** in the web UI).
- **Python:** Python `3.11` – `3.13`.
- **Storage Profiles:**
  - **`--full`:** Everything — Hardware-matched flagship local AI model(s) (`1.2B`–`72B`), 3D SRTM + Street Maps, `485,996`-article FTS5 Encyclopedia, and all `39` Kiwix `.zim` archives (**`11,537,529+` entries**).
  - **`--compact`:** Hardware-matched compact local AI model, 3D SRTM + Default Street Maps, Tier 1–3 signed packs, and `485,996`-article FTS5 Encyclopedia.
  - **`--core` (`~650 MB`):** Zero-LLM deterministic core: Python `.venv`, Tier 1–3 Ed25519-signed packs (`3,417` records + `78` manuals), `35` calculators, `15` fault trees, and 3D SRTM + Default Street Maps.

### 1. Setup on macOS or Linux (`Ubuntu` / `Debian` / `Fedora` / `RPi5` / GPU Servers)
```bash
git clone https://github.com/GuilhermeBianeck/AEGIS-M4.git
cd AEGIS-M4

# Automatically profiles your CPU, RAM, Apple/NVIDIA/AMD GPU VRAM & disk, then installs the best model(s):
./install_full_aegis.sh --full      # or --compact / --core / --country=US / --country=BR

# Preview detected hardware tier & exact models without downloading:
.venv/bin/python scripts/auto_provision_models.py --inspect

# Launch 100% air-gapped on http://127.0.0.1:8421:
./run_aegis_offline.sh

# Optional: attach a local loopback Ollama / llama-server (auto-discovers your best installed model):
AEGIS_LOCAL_LLM_URL=http://127.0.0.1:11434 ./run_aegis_offline.sh
```

### 2. Setup on Windows 10 / Windows 11 (Native PowerShell)
```powershell
git clone https://github.com/GuilhermeBianeck/AEGIS-M4.git
cd AEGIS-M4

# Automatically profiles Windows CPU, RAM & NVIDIA/AMD VRAM, installs llama-cpp-python + best GGUF model, maps & encyclopedia:
powershell -ExecutionPolicy Bypass -File .\install_aegis_windows.ps1 -Profile compact -Country PT

# Launch 100% offline on http://127.0.0.1:8421 (add -LocalLlmUrl http://127.0.0.1:11434 for local Ollama/llama.cpp):
powershell -ExecutionPolicy Bypass -File .\run_aegis_windows.ps1
```

### 3. Multi-Device LAN Hosting, Zero-Internet LAN Creation & Computer Migration (`🖧 LAN & Setup` in Topbar)
- **Connect Phones, Tablets & Other Computers on Your Network:**
  - **macOS / Linux:** `./run_aegis_offline.sh --lan` *(or fixed PIN: `AEGIS_LAN_TOKEN=shelter-2026 ./run_aegis_offline.sh --lan`)*
  - **Windows PowerShell:** `powershell -ExecutionPolicy Bypass -File .\run_aegis_windows.ps1 -Lan`
  - Open **Topbar → `🖧 LAN & Setup`** on the host to scan the **Offline Pairing QR Code** (auto-authenticates any iOS/Android/Windows/Linux browser via `HttpOnly` cookie while keeping household inventory/vault protected against unauthorized edits) or download the **`<350 KB` Zero-Battery Smartphone Companion `.html`**.
- **Build a Zero-Internet LAN From Scratch (Blackout Topologies in `FM-AEGIS-04`):**
  1. **12V Battery Wi-Fi Router:** Unplug dead ISP WAN fiber and power any `12V DC` (`5.5×2.1 mm` center-positive) home router from a 12V battery (`~10 W` serves 25+ phones/laptops via local DHCP).
  2. **Direct Cat5e/Cat6 Ethernet Cable (`192.168.77.1/24` ↔ `192.168.77.2/24`, No Router):** Plug any Ethernet cable PC-to-PC (Auto-MDIX) and set static IPs (`sudo ipconfig set en0 MANUAL 192.168.77.1 255.255.255.0` on macOS, `sudo ip addr add 192.168.77.1/24 dev eth0` on Linux, `New-NetIPAddress -InterfaceAlias Ethernet -IPAddress 192.168.77.2 -PrefixLength 24` on Windows; leave Gateway blank).
  3. **Standalone Laptop Wi-Fi Hotspot:** `nmcli device wifi hotspot ssid "AEGIS-LAN" password "aegis-offline"` on Linux (`http://10.42.0.1:8421`), Internet Sharing on macOS (`http://192.168.2.1:8421`), or `KM-TEST Loopback` + Mobile Hotspot on Windows (`http://192.168.137.1:8421`).
- **Migrate / Clone to Another Computer (`FM-AEGIS-02`):**
  - Export your personal state & uploaded PDFs in 1 click (**`🖧 LAN & Setup → Migrate / Clone → Export Personal Migration Bundle (.tar.gz)`**), copy `AEGIS-M4/` onto an **`exFAT`-formatted** 64–128 GB USB/SSD drive (works across Windows, Linux, and macOS without `FAT32`'s 4 GB limit), recreate `.venv` on the target OS (using `--no-index --find-links=dist/wheels_<os>` if air-gapped), verify `python scripts/verify_pack_integrity.py`, and import your `.tar.gz` migration bundle.
- **Live Setup & Network Diagnostic Doctor + 24 Deep Troubleshooting Runbooks (`FM-AEGIS-01` .. `FM-AEGIS-24`):**
  - Open **`🖧 LAN & Setup → 🩺 6. Setup & Debug Doctor (24 Manuals)`** (or ask **Ask AEGIS** in Portuguese or English) to run **12 automated host & network diagnostics** and read complete step-by-step runbooks covering Windows PowerShell/Store/Defender fixes (`FM-AEGIS-07`), Linux PEP 668/`tmpfs`/`ModemManager` (`FM-AEGIS-08`), macOS Rosetta/Gatekeeper/Sequoia (`FM-AEGIS-09`), Ollama/`llama.cpp` GGUF (`FM-AEGIS-10`), 8-Layer LAN Timeout/Refused/Cellular-Hijack debug (`FM-AEGIS-11`), 24/7 `systemd`/`launchd` auto-boot (`FM-AEGIS-12`), 7W Solar Raspberry Pi 5 NVMe node (`FM-AEGIS-13`), External SSD symlinks & SQLite lock debug (`FM-AEGIS-14`), Local Offline HTTPS SAN certs (`FM-AEGIS-15`), 5 km Outdoor Wi-Fi CPE & WireGuard bridges (`FM-AEGIS-16`), GIS PMTiles/WebGL debug (`FM-AEGIS-17`), ZIM & PDF `ocrmypdf` debug (`FM-AEGIS-18`), USB LoRa/GPS/OBD-II/RTL-SDR (`FM-AEGIS-19`), Air-Gapped Docker & WSL2 `portproxy` (`FM-AEGIS-20`), Kindle/Kobo E-Ink & Legacy Tablets (`FM-AEGIS-21`), Full-Disk/USB Encryption & Travel Profile (`FM-AEGIS-22`), `<10%` Battery & `.recover` SQLite Salvage (`FM-AEGIS-23`), and the 30-Minute Air-Gap Blackout Drill (`FM-AEGIS-24`).

### 4. Run Automated Verification & OS-Level Air-Gap Audit
```bash
make verify-all          # Runs Phase 1–6 unit, calculator, ingestion, MLX, Playwright E2E & 240+ red-team tests
make verify-airgap       # Proves offline operation inside macOS Darwin kernel `sandbox-exec (deny network*)`
make verify-integrity    # Verifies Ed25519 cryptographic signatures & SHA-256 digests of all 13 packs
```

---

## Repository Map & Documentation

| Document / Path | Purpose |
|---|---|
| **[CHANGELOG.md](CHANGELOG.md)** / **[RELEASE_NOTES.json](RELEASE_NOTES.json)** | **Official bilingual release notes & changelog consumed directly by the built-in AEGIS-M4 Updater** |
| **[TERMS_AND_DISCLAIMER.md](TERMS_AND_DISCLAIMER.md)** | **Mandatory Terms of Use, Medical/Electrical/Food-Safety Disclaimers & Gemma Terms (EN + PT)** |
| **[SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md)** | **Per-corpus copyright attribution, open licenses & commercial vs. non-commercial matrix** |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | Subsystem boundaries, dataflow, SQLite `STRICT` schemas, and 4 operating profiles |
| **[SAFETY_POLICY.md](SAFETY_POLICY.md)** | The 10 Non-Negotiable Engineering & Safety Laws and `GREEN/AMBER/RED/BLACK` triage rules |
| **[THREAT_MODEL.md](THREAT_MODEL.md)** | Prompt-injection quarantine, tampered knowledge packs, air-gap leakage, and hardware degradation |
| **[PERFORMANCE_BUDGET.md](PERFORMANCE_BUDGET.md)** | 16 GB Apple Silicon unified-memory budget, Metal KV-cache limits, and throughput benchmarks |
| **[COVERAGE_MATRIX.md](COVERAGE_MATRIX.md)** | Honest 24-domain survival coverage audit and documented operational boundaries |
| **[DAY7_PERSONA_100_AUDIT.md](DAY7_PERSONA_100_AUDIT.md)** | **Live empirical 100-scenario Day-7 collapse persona stress-test (`#001`–`#100`) & gap-remediation blueprint** |
| **[COMPETITIVE_ANALYSIS.md](COMPETITIVE_ANALYSIS.md)** | Detailed technical comparison against Survival LLM, Project NOMAD, and DIY LocalLLaMA kits |
| **[SECURITY.md](SECURITY.md)** / **[CONTRIBUTING.md](CONTRIBUTING.md)** | Vulnerability & safety-defect reporting policy and contribution verification gates |

---

## 🇵🇹🇧🇷 Resumo em Português

O **AEGIS-M4** é uma estação de inteligência de sobrevivência, medicina de emergência, engenharia off-grid e proteção civil **100% offline (*air-gapped*)**, desenhada para portáteis Apple Silicon de 16 GB quando a internet, a rede elétrica e o socorro externo colapsam:

- **11.537.529+ Artigos, Manuais e Guias Offline (pesquisa em `< 30 ms`):** Inclui **100% da Wikipédia em Português** + Top 1M+ Wikipédia Inglesa, **WikiMed (PT + EN)**, **WikEM**, **MedlinePlus**, **NHS Medicines**, **CDC**, **Ready.gov**, Manuais Militares/SERE/Abrigo Nuclear (`ORNL-5037`)/HAZMAT (`ERG 2024`)/OMS/IFRC/Conservas USDA, Tabelas Atuariais de **Micromorts** (INE/Eurostat PT, IBGE BR, SSA EUA, OMS), **197.240 guias wikiHow**, **168.691 guias de reparação iFixit em Português e Inglês**, **Appropedia + Energypedia**, e **15 redes Stack Exchange** — subordinados a **3.417 registos técnicos primários assinados com Ed25519**.
- **Modelos Locais Fine-Tuned (`AEGIS-E4B` e `AEGIS-12B` em MLX 4-bit):** Treinados especificamente para autonomia total sem respostas evasivas (`"ligue 112"` quando não há rede), mantendo **32 calculadoras físicas determinísticas** (`Pint` + `Decimal`) e **12 árvores de diagnóstico com bloqueio de segurança**.
- **Agnóstico de País + Onboarding Customizado (com Skip) + Mapas Completos de Ruas e Bairros:** Traduz automaticamente referências estrangeiras (`FEMA` -> `ANEPC` / `Defesa Civil`, `230V/50Hz` vs `127V/220V 60Hz`, `PMR446` / `ANACOM` / `ANATEL`), oferece **Onboarding Personalizado com Dossiê Regional** (com opção de **Skip** a qualquer momento e **padrões sempre pré-selecionados e baixados por natureza**), **Central de Mapas & Pacotes Offline (`Secção 12`)** para baixar mapas completos de ruas, bairros, hospitais e edifícios 3D de múltiplos países (Portugal, Estados Unidos e regiões dos EUA, Brasil, Europa, Japão ou **qualquer cidade/coordenada à escolha**), combinados com **Relevo Topográfico 3D SRTM/ETOPO** e **Estúdio Offline de PDFs**.
- **Instalação Automática em 1 Único Comando (`./install_full_aegis.sh --full`):** Descarrega automaticamente os modelos já convertidos em **4-bit MLX** ([`Ggabc/AEGIS-E4B-MLX-4bit`](https://huggingface.co/Ggabc/AEGIS-E4B-MLX-4bit) e [`Ggabc/AEGIS-12B-MLX-4bit`](https://huggingface.co/Ggabc/AEGIS-12B-MLX-4bit)), os **Mapas Topográficos 3D SRTM** e toda a **Mega Enciclopédia pré-compilada** a partir da [Release Oficial `v8.0.0` no GitHub](https://github.com/GuilhermeBianeck/AEGIS-M4/releases/tag/v8.0.0) e do espelho oficial no Hugging Face ([`Ggabc/AEGIS-M4-Offline-Library`](https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library)), validando assinaturas SHA-256 e Ed25519.
- **Updater Integrado com Release Notes Sempre Fiéis (`v8.2.0`):** Deteta automaticamente novas atualizações no repositório Git ou releases quando online (permanecendo 100% silencioso quando offline), pergunta ao utilizador se deseja atualizar apresentando as **Release Notes oficiais + commits e ficheiros exatos alterados**, preserva todos os dados locais, permite **Rollback em 1 clique** e suporta pacotes assinados `Ed25519` offline via USB.
- **Termos e Condições:** Consulte obrigatoriamente **[TERMS_AND_DISCLAIMER.md](TERMS_AND_DISCLAIMER.md)** (Secção em Português incluída) e **[SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md)**.

---

## License

- **Software Source Code:** Licensed under the **[Apache License, Version 2.0](LICENSE)**.
- **Offline Library Content:** Retains the open licenses of each respective publisher (`Public Domain`, `CC BY-SA 4.0`, `OGL v3.0`, `CC BY-NC-SA 3.0`); see **[SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md)**.
- **Fine-Tuned Gemma Model Weights (`AEGIS-E4B`, `AEGIS-12B`):** Subject to the **[Google Gemma Terms of Use](https://ai.google.dev/gemma/terms)**.
- **Optional Clinical Specialist Weights (`MedGemma 2 E4B`):** Subject to the **[Google Health AI Developer Foundations (HAI-DEF) Terms of Use](https://developers.google.com/health-ai-developer-foundations/terms)**.
