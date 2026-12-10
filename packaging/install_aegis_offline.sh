#!/usr/bin/env bash
# AEGIS-M4 Single-Command Offline Installer (Phase 6)
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTHONPATH="$ROOT_DIR"

echo "[AEGIS-M4 INSTALLER] Verifying local offline environment in $ROOT_DIR ..."
if [[ ! -x ".venv/bin/python" ]]; then
  echo "[ERROR] Missing local virtualenv at .venv/bin/python. Provision .venv before moving offline." >&2
  exit 1
fi

echo "[AEGIS-M4 INSTALLER] Verifying Ed25519 signature & SHA-256 integrity of offline knowledge packs ..."
.venv/bin/python scripts/verify_pack_integrity.py

echo "[AEGIS-M4 INSTALLER] Generating standalone zero-LLM emergency fallback & printable essentials ..."
.venv/bin/python packaging/generate_printable_essentials.py

echo "[AEGIS-M4 INSTALLER] Running zero-LLM Emergency Mode smoke test ..."
.venv/bin/python scripts/emergency_smoke_test.py

echo "[AEGIS-M4 INSTALLER] Verifying 24-domain Coverage Matrix ..."
.venv/bin/python scripts/coverage_report.py --check

echo "[AEGIS-M4 INSTALLER] Complete. Launch offline anytime via: ./run_aegis_offline.sh"
