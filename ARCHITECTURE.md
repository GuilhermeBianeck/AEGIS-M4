# AEGIS-M4 System Architecture

## 1. Repository Directory Contract

Modules are created strictly as vertical slices are implemented and verified (Law 6 — No Fake Implementation):

```text
AEGIS-M4/
├── README.md
├── ARCHITECTURE.md
├── SAFETY_POLICY.md
├── THREAT_MODEL.md
├── COVERAGE_MATRIX.md
├── PERFORMANCE_BUDGET.md
├── Makefile
├── pyproject.toml
├── schemas/
│   ├── evidence/          # Provenance, atomic records, uncertainty tiers
│   ├── safety/            # Triage, interlocks, role & jurisdiction enums
│   ├── survival/          # Scenarios, cascades, context, 7-section answer
│   ├── engineering/       # Calculator I/O, limits, Law 4 substitution contracts
│   ├── diagnostics/       # Fault-tree DAGs, immutable measurements
│   ├── medicine/          # Role-aware clinical & medication schemas
│   ├── geospatial/        # Coordinates, routes, waypoints, offline map metadata (Phase 4)
│   └── migrations/        # SQLite STRICT + FTS5 DDL & checksum-verified runner
├── edge_runtime/
│   ├── safety/            # Deterministic Safety Triage, Law 4 & Citation firewall
│   ├── survival/          # Scenario Registry, Open-World Detector, Decision Engine, Coverage Audit
│   ├── calculators/       # Typed Tool Registry & Pint/Decimal deterministic calculators
│   ├── diagnostics/       # Fault-Tree State Machine & prerequisite enforcement
│   ├── inventory/         # Household resource inventory & consumption forecasts
│   ├── storage/           # SQLite STRICT/WAL/FK manager + AES-256-GCM context vault
│   ├── emergency_fallback/# Zero-LLM stdlib+SQLite Emergency Mode
│   ├── retrieval/         # Hybrid FTS5 + exact ID + disk-backed vector + RRF + reranker (Phase 3)
│   ├── inference/         # Configurable MLX 4-bit model registry & memory scheduler (Phase 3)
│   ├── maps/              # Offline GPX/GeoJSON/topographic & route sheet engine (Phase 4)
│   ├── comms/             # Local LAN/radio/frequency restriction & check-in protocols (Phase 4)
│   ├── security/          # Runtime Ed25519 signature verifier, anti-rollback, backup/recovery (Phase 2/6)
│   └── ui/                # Offline FastAPI + Apple-inspired accessible web UI (Phase 4)
├── cloud_pipeline/        # Physically & logically isolated from edge_runtime (Phase 2)
│   ├── ingestion/         # Source acquisition & untrusted document quarantine
│   ├── pdf_layout/        # Layout-aware PDF, column, table, bbox extraction
│   ├── multimodal/        # Gemini SDK client + local Tesseract/Poppler fallback
│   ├── extraction/        # Typed atomic record extraction with prompt-injection defense
│   ├── validation/        # Cross-validation, unit/plausibility checks, conflict quarantine
│   ├── provenance/        # SHA-256, edition/superseded tracking
│   ├── indexing/          # SQLite + FTS5 + disk-backed embedding pack builder
│   ├── licensing/         # License gate (rejects unverified redistribution)
│   └── packaging/         # Ed25519-signed Knowledge Pack builder
├── knowledge/
│   ├── corpus_manifest/   # Machine-readable coverage_matrix.yaml & pack manifests
│   ├── source_registry/   # Authoritative seed source metadata & verified records
│   ├── domain_manifests/  # 24 coordinated survival domains manifest
│   └── scenario_registry/ # Formal Survival Scenario Registry & compound cascades
├── security/              # Air-gap Seatbelt profile, key management, integrity scripts
├── packaging/             # Offline installer, launcher, printable essentials generator
├── scripts/               # CLI entrypoints for verification, benchmarks, coverage audit
├── tests/
│   ├── unit/
│   ├── calculators/
│   ├── safety/
│   ├── ingestion/
│   ├── retrieval/
│   ├── integration/
│   ├── airgap/
│   ├── performance/
│   ├── recovery/
│   └── bench_redteam/
└── dist/
    ├── seed_pack/
    └── knowledge_packs/
```

## 2. Core Dataflow (Safety Before Retrieval, Evidence Before Generation)

```text
User Query / Sensor / Photo
         │
         ▼
┌─────────────────────────────────┐
│ 1. Deterministic Safety Triage  │  <── Runs BEFORE retrieval/LLM (Law 2)
│    GREEN / AMBER / RED / BLACK  │      Anti-persuasion lock; role & jurisdiction check
└────────────────┬────────────────┘
                 │ (BLACK -> Immediate safe abstention / emergency escalation)
                 ▼
┌─────────────────────────────────┐
│ 2. Survival Decision Engine     │  <── Scenario match / Open-World Detector
│    & Resource Dependency Graph  │      Missing-tool check (Law 9); urgent action first
└────────┬──────────────┬─────────┘
         │              │
         ▼              ▼
┌────────────────┐  ┌────────────────────────────────┐
│ 3a. Deterministic │  │ 3b. Hybrid Local Retrieval     │
│ Tools & Fault  │  │ Exact ID + SQLite FTS5 + Disk  │
│ Tree State     │  │ Vectors + RRF + Reranker       │
│ Machine        │  │ (Zero network, STRICT tables)  │
└────────┬───────┘  └───────────────┬────────────────┘
         └──────────────┬───────────┘
                        ▼
┌─────────────────────────────────┐
│ 4. Citation & Safety Firewall   │  <── Enforces Law 1, Law 4, Law 10
│    + Optional MLX Synthesis     │      Every actionable claim bound to doc_id+section
│    (Skipped in Reference/Emerg) │      Preserves warnings/contraindications verbatim
└─────────────────────────────────┘
```

## 3. Four Degraded Operating Profiles

| Profile | Primary LLM | Retrieval | Calculators & Fault Trees | Target Footprint | Trigger |
|---|---|---|---|---|---|
| **FULL** | Local 4-bit MLX (4B–12B registry) | FTS5 + Exact + Vectors + Optional Reranker | Full | ≤ 12.5 GB unified | AC power / ample RAM |
| **ECONOMY** | Compact 4-bit MLX (1.2B–2B) | FTS5 + Exact + Lightweight Vectors | Full | ≤ 4.5 GB unified | Low battery / high RAM pressure |
| **REFERENCE** | Disabled (0 MB) | SQLite Exact + FTS5 + Diagrams + Maps | Full | ≤ 512 MB | LLM unavailable / technician lookup |
| **EMERGENCY** | Disabled (0 MB) | Stdlib + SQLite immediate 0–60m guides | Critical survival only | ≤ 128 MB | Critical battery (≤ 5%) / panic / crash recovery |

## 4. Physical & Logical Isolation of Cloud Pipeline

`edge_runtime/` **never imports** from `cloud_pipeline/`. All runtime network sockets are blocked under air-gap verification via both Python socket guards and macOS Seatbelt (`sandbox-exec` `(deny network*)`). Knowledge packs move from `cloud_pipeline` to `edge_runtime` strictly as immutable, SHA-256-hashed, Ed25519-signed offline bundles.

## 5. Localization & Jurisdictions

- Default primary jurisdiction: **Portugal (`PT`) / European Union (`EU`)** — emergency numbers `112` (General Emergency), `808 24 24 24` (SNS 24 Health Line), `800 250 250` (CIAV Poison Information Center), ANEPC civil protection alerts, EU RTIEBT / IEC 60364 electrical reference boundaries, ANACOM PMR446/amateur radio rules.
- Supported languages: European Portuguese (`pt-PT`), Brazilian Portuguese (`pt-BR`), English (`en`).
- Additional jurisdictions (`US`, `UK`, `INTL`) supported via explicit jurisdiction tags; cross-jurisdiction rules are never silently applied.
