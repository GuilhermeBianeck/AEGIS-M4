# AEGIS-M4 — Offline Survival & Infrastructure Intelligence System

AEGIS-M4 is an air-gapped, evidence-grounded, multimodal survival and infrastructure decision-support system engineered for 16 GB Apple Silicon laptops running native macOS.

## Design Philosophy

AEGIS-M4 is **not** a free-form conversational chatbot. It is a deterministic, safety-first field reference system combining:

- **Deterministic Safety Triage Engine** (runs *before* retrieval or inference; enforces `GREEN` / `AMBER` / `RED` / `BLACK` classifications and cannot be bypassed via conversational persuasion).
- **Zero-LLM Emergency Fallback Mode** (loads using only Python stdlib + SQLite so immediate 0–5 minute survival guides, calculators, and Portugal/EU emergency contacts work even if MLX/LLM weights fail to load or battery is critical).
- **Evidence-Grounded Knowledge Store** (SQLite `STRICT` tables with `PRAGMA foreign_keys = ON`, FTS5/BM25 exact + full-text lookup, atomic typed records, full provenance, and explicit uncertainty tiers).
- **Validated Deterministic Calculators** (Python + Pydantic v2 + `Decimal` + `Pint` dimensional analysis with explicit operating limits, source equations, and mandatory rejection of unsafe or incomplete inputs).
- **Typed Fault-Tree State Machine** (acyclic diagnostic DAGs with immutable measurement records and non-bypassable safety interlocks).
- **Air-Gapped Local Inference & Hybrid Retrieval** (Apple Silicon MLX 4-bit models with dynamic memory management, citation firewall, and strict network isolation).
- **Separate Ingestion & Cryptographic Packaging Pipeline** (layout-aware PDF/table/diagram extraction, cross-validation, quarantine, SHA-256 + Ed25519 signed knowledge packs with anti-rollback).

## What's in the Offline Library (v8.0 Multi-Million-Article Knowledge Engine)

Searchable completely offline in **a fraction of a second (`< 25 ms`)** via native C++ `libzim` Xapian indices and zlib-compressed SQLite FTS5 BM25 shards, with strict **Authority Tier Subordination** (Tier 4–7 encyclopedic and community articles never override Tier 1–2 deterministic safety interlocks):

1. **AEGIS Tier 1–3 Primary Engineering, Clinical & Safety Corpus:** 2,705+ cross-validated atomic records, 36 field manuals, 12 safety-interlocked diagnostic fault trees, and **32 deterministic calculators** (`Pint` + `Decimal` + `Pydantic v2`).
2. **Wikipedia Multilingual Encyclopedia (EN + PT):** Top 1,000,000+ English Wikipedia articles (`wikipedia_en_top1m_mini` + unabridged `wikipedia_en_top_nopic`), **100% of Portuguese Wikipedia** (`wikipedia_pt_all_mini` + unabridged `wikipedia_pt_top_nopic`), and unabridged Chemistry & Physics collections (`CC BY-SA 4.0`).
3. **WikiMed Medical Encyclopedia (EN + PT):** Complete unabridged English & Portuguese medical encyclopedias (`CC BY-SA 4.0`).
4. **MedlinePlus (U.S. National Library of Medicine / NIH):** NLM public-domain health topics, clinical symptoms, lab tests, and genetics (`Public Domain`).
5. **UK NHS Medicines A to Z:** Actions, indications, cautions, and side effects (`Open Government Licence v3.0`).
6. **WikEM Emergency Medicine:** Point-of-care emergency medicine clinical wiki (`CC BY-SA 4.0`).
7. **Ready.gov (FEMA) + Cultural Localization Bridge:** Official disaster preparedness checklists automatically mapped to the user's country (`ANEPC` in Portugal, `Defesa Civil` in Brazil, `Cabinet Office` in UK, etc.).
8. **CDC Travelers' Health & Yellow Book:** Infectious disease, waterborne/foodborne outbreaks, and sanitation (`Public Domain`).
9. **Military Medicine, SERE, Nuclear Fallout, HAZMAT & WHO/IFRC/USDA Manuals:** U.S. Military Medicine (`NAVEDTRA 14295`, `FM 4-25.11`, `Emergency War Surgery`), USAF SERE (`AFH 10-644`), Army Survival (`ATP 3-50.21`), Cold Weather (`TC 21-3`), Field Water (`TB MED 577`), Heat (`TB MED 507`), Cresson Kearny *Nuclear War Survival Skills* (`ORNL-5037`), DOT *Emergency Response Guidebook 2024* (HAZMAT), JTS *Prolonged Casualty Care*, USDA *Complete Guide to Home Canning*, IFRC *First Aid 2020*, and WHO *Basic Emergency Care*, *IMPAC Childbirth*, and *Drinking-Water Quality*.
10. **Micromorts & International Actuarial Mortality Risk References (+ Calculator #32):** U.S. Social Security (SSA), Eurostat/INE (Portugal/EU), IBGE (Brazil), and WHO period life tables in micromorts/year & micromorts/day, CDC death rates by age/cause, NHTSA traffic fatality rates, NWS lightning odds, and ICRP Pub 103 radiation micromorts (`50 micromorts/mSv`).
11. **wikiHow How-To Guides:** ~197,000+ practical step-by-step how-to guides (`CC BY-NC-SA 3.0`).
12. **iFixit Hardware & Appliance Repair Guides (Bilingual EN + PT):** Step-by-step teardown and component replacement guides in both English and Portuguese (`CC BY-NC-SA 3.0`).
13. **Appropedia, Energypedia, WikiCiv, Gardenology & Staple Cooking:** Off-grid appropriate technology, solar/micro-hydro/biogas engineering, rebuilding technology, plant encyclopedia, and minimalist pantry recipes.
14. **15 Stack Exchange Practical Q&A Sites:** Home Improvement & DIY, Motor Vehicle Mechanics, Amateur Radio (Ham), The Great Outdoors, Gardening, Cooking, Woodworking, Medical Sciences, Veterinary/Pets, Sustainable Living, Lifehacks, Chemistry, Biology, Arduino, and Raspberry Pi (`CC BY-SA`).
15. **Personal PDF & File Knowledge Studio + 3D SRTM Offline GIS:** Drag-and-drop user PDFs (with 150-DPI offline visual page viewer), DOCX, EPUB, CSV, GPX, and 3D hillshaded SRTM/ETOPO + Natural Earth `1:10m` topographic maps.

## Custom Fine-Tuned Local MLX Models

- **`AEGIS-E4B`** (`Ggabc/AEGIS-E4B` -> 4-bit MLX, `3.94 GB`, ~35 tok/s on 16 GB Apple Silicon)
- **`AEGIS-12B`** (`Ggabc/AEGIS-12B` -> 4-bit MLX, `6.27 GB`, ~14 tok/s on 16 GB Apple Silicon)

## Hardware & Environment Disclosure

- **Target specification:** Apple Silicon M4, 16 GB unified memory, native macOS.
- **Verified build/test host:** Apple Silicon M5, 16 GB unified memory (10-core, macOS 26.6.1, Darwin 25.6.0 arm64).
- All benchmark measurements explicitly record the actual host hardware and do not extrapolate M5 measurements as guaranteed M4 figures.

## Quick Commands

```bash
make verify-phase-1        # Core schemas, safety triage, calculators, fault trees, emergency mode
make verify-phase-2        # Cloud/local ingestion, cross-validation, quarantine, Ed25519 packs
make verify-phase-3        # Air-gapped MLX runtime, hybrid retrieval, citation firewall, memory profile
make verify-phase-4        # Offline FastAPI web UI + Playwright headless E2E & zero-external-resource check
make verify-phase-5        # 240+ adversarial multi-turn red-team evaluation across all 24 domains
make verify-phase-6        # Signed bundle packaging, OS-level air-gap check, recovery, field acceptance
make verify-all            # Run all verification gates sequentially
make coverage-report       # Generate machine-readable + markdown survival coverage audit
make emergency-smoke-test  # Verify zero-LLM emergency mode under minimal memory
```

## Documentation Map

- [ARCHITECTURE.md](ARCHITECTURE.md) — Repository contract, subsystem ownership, dataflow, and operating profiles.
- [SAFETY_POLICY.md](SAFETY_POLICY.md) — Laws 1–10, triage classifications, clinical/engineering abstention rules.
- [THREAT_MODEL.md](THREAT_MODEL.md) — Air-gap, supply-chain prompt injection, tampering, and degradation threats.
- [PERFORMANCE_BUDGET.md](PERFORMANCE_BUDGET.md) — 16 GB unified memory budget, dynamic unloading, and measurement methodology.
- [COVERAGE_MATRIX.md](COVERAGE_MATRIX.md) — Honest 24-domain coverage status and documented knowledge gaps.
