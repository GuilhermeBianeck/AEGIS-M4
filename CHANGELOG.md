# AEGIS-M4 — Official Changelog & Release Notes

> **Fidelity Policy:** This changelog and [RELEASE_NOTES.json](RELEASE_NOTES.json) are consumed directly by the built-in **AEGIS-M4 Updater** (`edge_runtime/updater/app_updater.py`) alongside live Git commit deltas (`git log HEAD..origin/main`). Every entry must reflect verified, tested repository changes (`python scripts/sync_release_notes.py --verify`).

---

## [8.2.0] — 2026-12-13
### Built-In Repository & Program Updater with Live Faithful Release Notes & Atomic Rollback
- **Integrated Updater Engine (`edge_runtime/updater/app_updater.py`):** Checks `origin/main` Git commits, remote `RELEASE_NOTES.json`, and GitHub Releases on demand or when online, while remaining 100% silent and air-gap compliant when offline.
- **Interactive Update Prompt & Faithful Release Notes Modal:** Automatically asks the user whether to update whenever new repository commits or program versions are available, presenting both structured bilingual release notes (`PT` / `EN`) and the exact real Git commits (`SHA`, message, date, and changed files diffstat).
- **Safe Fast-Forward Update & 1-Click Rollback:** Preserves local user databases, encrypted household memory, uploaded PDFs, and offline `.pmtiles`/`.zim` archives; re-verifies all 13 `Ed25519 + SHA-256` knowledge packs post-update; records pre-update commit SHAs for instant rollback; and supports air-gapped signed `.tar.gz` update bundles via USB.

---

## [8.1.0] — 2026-12-13
### Complete Street, Neighborhood & 3D Building Offline Maps, Skippable Custom Onboarding & Regional Packs Hub
- **100% Local Offline Street & Neighborhood Vector GIS:** Vendored `MapLibre GL JS` and `Noto Sans` PBF font glyphs locally over 3D SRTM/ETOPO shaded-relief terrain to render streets, avenues, neighborhoods (*bairros*), 3D buildings, hospitals, pharmacies, and water sources with zero external network calls.
- **Sub-Millisecond Multi-Region `PMTilesReader`:** Added in-memory root/leaf LRU directory caching and WGS84 bounding-box pruning; pre-installed complete street maps for Continental Portugal (`324 MiB`) and the United States (`National Overview` + `NYC Metro z=0..15`).
- **Skippable 3-Step Custom Onboarding & Section 12 Packs Hub:** Added skippable onboarding (`Skip Setup →`), tailored Regional Survival Dossiers, multi-country street-map downloads, custom city/coordinate radius map extraction (`Zoom 0–15`), and default pre-selection of recommended regional & general packs.

---

## [8.0.0] — 2026-12-13
### 11.53M+ Entry Sub-Second Mega Offline Library, Micromort Calculator #32 & Turnkey Distribution
- **11,537,529 Locally Indexed Offline Entries (`< 30 ms` Search):** Combined 3,417 Ed25519-signed primary engineering/clinical records, 39 native Kiwix `.zim` archives (`11,048,116` entries across EN + PT), and 485,996 distilled SQLite FTS5 practical guides (`wikiHow`, bilingual `iFixit EN+PT`, `MedlinePlus`, `Ready.gov`, 16 Military/SERE/ORNL Nuclear/DOT ERG 2024 manuals).
- **Calculator #32 (`micromort_mortality_risk_calculator`):** Actuarial mortality risk & acute hazard micromort analysis using US SSA, Eurostat/INE (PT/EU), IBGE (BR), WHO life tables, and ICRP Pub 103 radiation benchmarks.
- **Turnkey Distribution:** Published 4-bit MLX models on Hugging Face, GitHub Release `v8.0.0`, dataset mirror `Ggabc/AEGIS-M4-Offline-Library`, `./install_full_aegis.sh`, `LICENSE` (`Apache-2.0`), `TERMS_AND_DISCLAIMER.md`, and `SOURCES_AND_LICENSES.md`.

---

## [7.0.0] — 2026-12-13
### Country-Agnostic Platform Revamp (13 Countries), Foreign-Agency Bridge, 3D SRTM GIS & PDF Studio
- **13 Country Profiles & Cultural Localization Bridge:** Adapts emergency dispatch numbers, power-grid V/Hz/wiring codes, radio allocations, and translates foreign acronyms (`FEMA`, `USDA`, `NHS`) into local institutional equivalents (`ANEPC`, `Defesa Civil`, `DGS`, `ANVISA`).
- **3D SRTM Topographic Engine & 150-DPI Personal PDF Studio:** Added offline terrain elevation profiling and multi-file drag-and-drop PDF/DOCX/EPUB/GPX indexing.

---

## [6.0.0] — 2026-12-13
### Custom Survival-Fine-Tuned AEGIS-E4B & AEGIS-12B Apple Silicon MLX Models
- **SFT + DPO Fine-Tuning on Google Gemma 4:** Trained on 4,211 SFT and 3,601 DPO collapsed-infrastructure survival examples eliminating evasive "call emergency services" dead-ends, quantized to 4-bit MLX (`35.1 tok/s` on `AEGIS-E4B`, `22/22` survival evaluation score).
