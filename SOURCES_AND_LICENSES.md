# AEGIS-M4 — Third-Party Knowledge Sources, Provenance & Open Licenses

AEGIS-M4 strictly separates its **open-source software engine** ([Apache License 2.0](LICENSE)) from the **offline reference libraries, geospatial datasets, and AI model weights** that users download and index locally on their own machines.

> [!IMPORTANT]
> **Commercial vs. Non-Commercial Library Builds**
> The full personal/humanitarian library (`make build-mega-library`) indexes **11,537,529+ offline entries**, including four high-value collections licensed for **Non-Commercial (`NC`) use only** (`wikiHow`, `iFixit EN & PT`, `WHO publications`, and `IFRC First Aid Guidelines`).
> - **Personal, Educational & Non-Commercial Humanitarian Use:** All 14 pillars may be downloaded and used locally under their respective open licenses below.
> - **Commercial Use or Commercial Redistribution:** Run `python scripts/build_mega_offline_library.py --commercial-only` to build a strictly commercial-compatible corpus containing only Public Domain, `CC BY-SA`, and `OGL v3.0` collections.

---

## 1. The 14 Offline Knowledge Pillars (`11,537,529+` Entries)

| Pillar | Collection / Archive | Language | Authority Tier | License & Attribution | Commercial OK? |
|---|---|---|---|---|---|
| **0. Primary Engineering, Clinical & Safety Core** | AEGIS Cross-Validated Atomic Corpus, 36 Field Manuals, FEMA/EPA/USDA Seed PDFs | `EN`, `PT` | **Tier 1–3 (Supreme)** | U.S. Gov Public Domain (`17 U.S.C. § 105`) & AEGIS Original Synthesis (`Apache-2.0`) | **Yes** |
| **1. Wikipedia Multilingual** | `wikipedia_en_top1m_mini`, `wikipedia_en_top_nopic`, `wikipedia_pt_all_mini`, `wikipedia_pt_top_nopic`, Chemistry & Physics (`EN`+`PT`) | `EN`, `PT` | Tier 4–7 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) — Wikipedia / Wikipédia Contributors | **Yes** (ShareAlike) |
| **2. WikiMed Medical Encyclopedia** | `wikipedia_en_medicine_nopic`, `wikipedia_pt_medicine_nopic` | `EN`, `PT` | Tier 4–5 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) — WikiProject Medicine & Wikipedia Contributors | **Yes** (ShareAlike) |
| **3. MedlinePlus (NIH / NLM)** | `medlineplus.gov_en_all` (NLM-authored health topics, lab tests & genetics; third-party `ency/` & `druginfo/` excluded) | `EN` | Tier 1–4 | Public Domain — U.S. National Library of Medicine / National Institutes of Health | **Yes** |
| **4. UK NHS Medicines A to Z** | `nhs.uk_en_medicines` | `EN` | Tier 1–4 | [UK Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) — Contains public sector information licensed under OGL v3.0 | **Yes** (with OGL notice) |
| **5. WikEM Emergency Medicine** | `wikem_en_all_nopic` | `EN` | Tier 4 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) — WikEM Contributors | **Yes** (ShareAlike) |
| **6. Ready.gov (FEMA)** | `ready.gov_en_all`, *Are You Ready?* (`P-2064`), *CERT Basic Manual* | `EN` (+ Localized Bridge) | Tier 1–4 | Public Domain — FEMA / U.S. Department of Homeland Security (`17 U.S.C. § 105`) | **Yes** |
| **7. CDC Travelers' Health** | `wwwnc.cdc.gov_en_all` (CDC Travelers' Health & Yellow Book online text) | `EN` | Tier 1–4 | Public Domain — U.S. Centers for Disease Control and Prevention *(printed book edition published by Oxford University Press)* | **Yes** |
| **8a. U.S. Military Medicine, SERE, Survival & USDA** | `irp.fas.org_en_military-medicine` (`NAVEDTRA 14295`, `FM 4-25.11`, *Emergency War Surgery*), `AFH 10-644`, `ATP 3-50.21`, `ATP 4-02.11`, `TC 21-3`, `ATP 4-25.12`, `TB MED 577`, `TB MED 507`, JTS *Prolonged Casualty Care*, `usda-2015_en` (*Complete Guide to Home Canning*) | `EN` | Tier 1–3 | Public Domain — U.S. Federal Government Works (`17 U.S.C. § 105`) | **Yes** |
| **8b. Nuclear Fallout & HAZMAT** | Cresson H. Kearny, *Nuclear War Survival Skills* (`ORNL-5037`, Oak Ridge National Laboratory); *Emergency Response Guidebook 2024* (DOT/PHMSA, Transport Canada, SICT, CIQUIME) | `EN` | Tier 1–3 | `ORNL-5037`: Public Domain U.S. Gov report (1986 additions © Cresson H. Kearny, reproduced with author's open-reproduction notice). `ERG 2024`: Open non-resale reproduction permitted by participating governments. | **Non-resale for ERG 2024** |
| **8c. WHO & IFRC Clinical First-Aid Guides** | WHO-ICRC *Basic Emergency Care* (2018); WHO *Managing Complications in Pregnancy and Childbirth*; WHO *Guidelines for Drinking-Water Quality* (4th ed.); IFRC *International First Aid, Resuscitation and Education Guidelines 2020* | `EN` | Tier 1–2 | WHO: [CC BY-NC-SA 3.0 IGO](https://creativecommons.org/licenses/by-nc-sa/3.0/igo/) *(WHO does not endorse third-party apps)*. IFRC: © IFRC, non-commercial reproduction with acknowledgement. | **No (Non-Commercial)** |
| **8d. ZimGit Archival Field Libraries** | `zimgit-water_en`, `zimgit-medicine_en`, `zimgit-food-preparation_en`, `zimgit-knots_en` | `EN` | Tier 4–6 | Open Kiwix Archival Compilations (local personal download only; excluded under `--commercial-only`) | **Personal Only** |
| **9. Micromort & Actuarial Mortality Risk** | U.S. SSA Period Life Table (2023), CDC NCHS Mortality & Leading Causes (2024), NHTSA Traffic Crash Rates, NWS Lightning Odds, Eurostat/INE PT/EU & IBGE BR Life Table knots, ICRP Pub 103 nominal coefficients | `EN`, `PT` | Tier 2–4 | Public Domain U.S. Gov (`SSA`, `CDC`, `NHTSA`, `NWS`) & Open Official Statistical Tables (`Eurostat` CC BY 4.0 / `IBGE` Open Data) | **Yes** |
| **10. wikiHow How-To Guides** | `Lajvi/wikihowAll` (~197,240 deduplicated step-by-step articles) | `EN` | Tier 6–7 | [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/) — wikiHow Contributors | **No (Non-Commercial)** |
| **11. iFixit Hardware & Appliance Repair** | `ifixit_en_all` (`83,571` guides) & `ifixit_pt_all` (`85,120` guides) | `EN`, `PT` | Tier 4–5 | [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/) — iFixit Guide Authors | **No (Non-Commercial)** |
| **12. Appropedia, Energypedia, WikiCiv, Gardenology & Cooking** | `appropedia_en_all_maxi`, `energypedia_en_all_nopic`, `wikiciv_en_all_maxi`, `gardenology.org_en_all`, `based.cooking`, `foss.cooking` | `EN` | Tier 4–6 | Appropedia & Energypedia: `CC BY-SA 3.0 / 4.0`. WikiCiv & Gardenology: `CC BY-SA 4.0`. Based.Cooking / FOSS.Cooking: Public Domain / Unlicense / MIT. | **Yes** (ShareAlike) |
| **13. 15 Stack Exchange Practical Q&A Sites** | `diy` (Home Improvement), `mechanics`, `ham` (Amateur Radio), `outdoors`, `gardening`, `cooking`, `woodworking`, `medicalsciences`, `pets`, `sustainability`, `lifehacks`, `chemistry`, `biology`, `arduino`, `raspberrypi` | `EN` | Tier 5–7 | [CC BY-SA 2.5 / 3.0 / 4.0](https://stackoverflow.com/help/licensing) by post date — Attributed to individual Stack Exchange post authors | **Yes** (ShareAlike) |

---

## 2. Offline Topographic & Hydrographic GIS Datasets

| Dataset | Coverage & Resolution | License & Attribution |
|---|---|---|
| **Natural Earth `1:10m` Physical & Cultural Vectors** | `258` countries, `1,431` rivers/centerlines, `692` lakes/reservoirs, `25,609` highway/road corridors, `6,125` populated places, `644` mountain peaks | **Public Domain** ([naturalearthdata.com](https://www.naturalearthdata.com/about/terms-of-use/)) |
| **NOAA ETOPO 2022 & Regional SRTM Elevation Tiles** | Global & regional Digital Elevation Models (`aegis_dem_tiles.sqlite`) powering 3D hillshaded terrain, contour lines, and 80-point route elevation cross-sections | **Public Domain** — NOAA National Centers for Environmental Information / NASA SRTM |

---

## 3. Official Pre-Compiled Offline Releases, Mirrors & Fine-Tuned Model Weights

| Asset / Repository | Hosted URL | Format & Size | Terms & License |
|---|---|---|---|
| **AEGIS-E4B (4-Bit MLX — Ready to Run)** | [`https://huggingface.co/Ggabc/AEGIS-E4B-MLX-4bit`](https://huggingface.co/Ggabc/AEGIS-E4B-MLX-4bit) | 4-Bit Apple Silicon MLX (`3.94 GB`) | [Gemma Terms of Use](https://ai.google.dev/gemma/terms) |
| **AEGIS-12B (4-Bit MLX — Ready to Run)** | [`https://huggingface.co/Ggabc/AEGIS-12B-MLX-4bit`](https://huggingface.co/Ggabc/AEGIS-12B-MLX-4bit) | 4-Bit Apple Silicon MLX (`6.27 GB`) | [Gemma Terms of Use](https://ai.google.dev/gemma/terms) |
| **MedGemma 2 E4B (4-Bit MLX — Clinical & Multimodal VLM Specialist)** | [`https://huggingface.co/nativ-community/medgemma-2-E4B-it-4bit`](https://huggingface.co/nativ-community/medgemma-2-E4B-it-4bit) (derived from [`google/medgemma-2-E4B-it`](https://huggingface.co/google/medgemma-2-E4B-it)) | 4-Bit Apple Silicon MLX with `vision_tower` + `audio_tower` (`5.15 GB`) | [Google Health AI Developer Foundations (HAI-DEF) Terms of Use](https://developers.google.com/health-ai-developer-foundations/terms) *(Optional specialist checkpoint; excluded under `--commercial-only` unless complying with HAI-DEF clinical/regulatory terms)* |
| **AEGIS-E4B & AEGIS-12B (BF16 Masters)** | [`Ggabc/AEGIS-E4B`](https://huggingface.co/Ggabc/AEGIS-E4B) · [`Ggabc/AEGIS-12B`](https://huggingface.co/Ggabc/AEGIS-12B) | Full BF16 Safetensors | [Gemma Terms of Use](https://ai.google.dev/gemma/terms) |
| **Pre-Compiled Offline Library & 3D GIS Dataset** | [`https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library`](https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library) | `aegis_mega_encyclopedia_v8.db.gz` (`1.4 GB`), `aegis_offline_gis_pack_v8.tar.gz` (`64 MB`) & Open-License `.zim` Mirror | Per-source open & non-commercial licenses above |
| **GitHub Official Release `v8.0.0`** | [`https://github.com/GuilhermeBianeck/AEGIS-M4/releases/tag/v8.0.0`](https://github.com/GuilhermeBianeck/AEGIS-M4/releases/tag/v8.0.0) | Pre-built FTS5 Encyclopedia (`1.4 GB`), 3D SRTM GIS (`64 MB`), Printable Emergency PDF & `SHA256SUMS.txt` | Per-source open & non-commercial licenses above |
| **Multilingual Embeddings** | 384-d Offline Semantic Vector Index | `paraphrase-multilingual-MiniLM-L12-v2` | Apache License 2.0 |
