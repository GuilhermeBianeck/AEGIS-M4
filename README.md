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
