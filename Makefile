.PHONY: help setup install-full install-compact build-mega-library verify-phase-1 verify-phase-2 verify-phase-3 verify-phase-4 verify-phase-5 verify-phase-6 verify-all verify-airgap verify-integrity verify-security verify-release-notes benchmark-m4 coverage-report emergency-smoke-test

PYTHON := .venv/bin/python
PYTEST := .venv/bin/pytest
export PYTHONPATH := $(CURDIR)
export HF_HUB_OFFLINE := 1
export TRANSFORMERS_OFFLINE := 1

help:
	@echo "AEGIS-M4 Build & Verification Targets:"
	@echo "  make verify-phase-1        - Run Phase 1 schema, safety, calculator, fault-tree & emergency tests"
	@echo "  make verify-phase-2        - Run Phase 2 ingestion, cross-validation & signed pack tests"
	@echo "  make verify-phase-3        - Run Phase 3 air-gapped runtime, retrieval & MLX inference tests"
	@echo "  make verify-phase-4        - Run Phase 4 offline FastAPI + Playwright UI tests"
	@echo "  make verify-phase-5        - Run Phase 5 240+ adversarial red-team evaluation"
	@echo "  make verify-phase-6        - Run Phase 6 distribution, recovery & field acceptance"
	@echo "  make verify-all            - Run all phases + airgap + integrity + coverage + smoke test"
	@echo "  make verify-airgap         - Enforce OS-level macOS sandbox-exec (deny network*) test"
	@echo "  make verify-integrity      - Verify Ed25519 signatures and SHA-256 manifests of knowledge packs"
	@echo "  make benchmark-m4          - Run Apple Silicon memory/latency/throughput benchmark"
	@echo "  make coverage-report       - Generate 24-domain coverage matrix report"
	@echo "  make emergency-smoke-test  - Verify zero-LLM emergency mode with minimal memory"
	@echo "  make install-full          - 1-command turnkey setup: 4-bit MLX models + 3D GIS + 11.53M Offline Library"
	@echo "  make install-compact       - Compact setup (~6.2 GB): AEGIS-E4B MLX + 3D GIS + 486k-article FTS5 DB"
	@echo "  make build-mega-library    - Rebuild/update offline ZIM + FTS5 library from upstream sources"

install-full:
	./install_full_aegis.sh --full

install-compact:
	./install_full_aegis.sh --compact

build-mega-library:
	HF_HUB_OFFLINE=0 TRANSFORMERS_OFFLINE=0 $(PYTHON) scripts/build_mega_offline_library.py

verify-phase-1:
	$(PYTEST) -m phase1 tests/unit tests/calculators tests/safety
	$(PYTHON) scripts/coverage_report.py --check
	$(PYTHON) scripts/emergency_smoke_test.py

verify-phase-2:
	$(PYTEST) -m phase2 tests/ingestion

verify-phase-3:
	$(PYTEST) -m phase3 tests/retrieval tests/performance

verify-phase-4:
	$(PYTEST) -m phase4 tests/integration

verify-phase-5:
	$(PYTEST) -m phase5 tests/bench_redteam

verify-phase-6:
	$(MAKE) verify-release-notes
	$(MAKE) verify-security
	$(MAKE) verify-integrity
	$(MAKE) verify-airgap
	$(PYTEST) -m phase6 tests/recovery tests/airgap
	$(MAKE) emergency-smoke-test
	$(MAKE) coverage-report

verify-release-notes:
	$(PYTHON) scripts/sync_release_notes.py --verify

verify-airgap:
	./verify_airgap_integrity.sh

verify-integrity:
	$(PYTHON) scripts/verify_pack_integrity.py

verify-security:
	$(PYTHON) scripts/verify_cve_and_web_security.py

benchmark-m4:
	$(PYTHON) scripts/benchmark_apple_silicon.py

coverage-report:
	$(PYTHON) scripts/coverage_report.py --output COVERAGE_MATRIX.md

emergency-smoke-test:
	$(PYTHON) scripts/emergency_smoke_test.py

verify-all: verify-phase-1 verify-phase-2 verify-phase-3 verify-phase-4 verify-phase-5 verify-phase-6
