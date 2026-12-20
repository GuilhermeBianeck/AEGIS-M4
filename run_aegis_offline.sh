#!/usr/bin/env bash
# AEGIS-M4 v9.4.0 — Computer-Agnostic Single-Command Air-Gapped Launcher (macOS & Linux)
# Binds strictly to 127.0.0.1 by default. LAN access requires explicit --lan opt-in + bearer token.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTHONPATH="$ROOT_DIR"
export AEGIS_PORT="${AEGIS_PORT:-8421}"
export AEGIS_ALLOW_LAN="${AEGIS_ALLOW_LAN:-0}"
export AEGIS_DISABLE_LLM="${AEGIS_DISABLE_LLM:-0}"

CHECK_ONLY=0
EMERGENCY_ONLY=0

for arg in "$@"; do
  case "$arg" in
    --lan)        export AEGIS_ALLOW_LAN=1 ;;
    --no-llm)     export AEGIS_DISABLE_LLM=1 ;;
    --emergency)  EMERGENCY_ONLY=1; export AEGIS_DISABLE_LLM=1 ;;
    --check)      CHECK_ONLY=1 ;;
    -h|--help)
      echo "Usage: ./run_aegis_offline.sh [--emergency] [--no-llm] [--lan] [--check]"
      exit 0
      ;;
  esac
done

PYTHON="$ROOT_DIR/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
  echo "[AEGIS BOOTSTRAP] Local .venv not found — running first-time hardware-adaptive setup (./install_full_aegis.sh --compact)..."
  echo "                  (Tip: run './install_full_aegis.sh --full' anytime to add all 11.53M Kiwix ZIMs & flagship models)"
  chmod +x "$ROOT_DIR/install_full_aegis.sh"
  "$ROOT_DIR/install_full_aegis.sh" --compact
fi

# 1. Cross-platform battery-conscious auto-degradation check (macOS pmset & Linux /sys/class/power_supply)
if command -v pmset >/dev/null 2>&1; then
  BATT_INFO="$(pmset -g batt 2>/dev/null || true)"
  if echo "$BATT_INFO" | grep -q "Battery Power"; then
    PCT="$(echo "$BATT_INFO" | grep -Eo '[0-9]+%' | head -n 1 | tr -d '%' || echo 100)"
    if [[ "$PCT" -le 10 ]]; then
      echo "[AEGIS BATTERY GUARD] Critical battery (${PCT}% on Battery Power) — forcing LLM-disabled Emergency/Reference mode."
      export AEGIS_DISABLE_LLM=1
    fi
  fi
elif [[ -d "/sys/class/power_supply" ]]; then
  for bat in /sys/class/power_supply/BAT*; do
    if [[ -f "$bat/capacity" && -f "$bat/status" ]]; then
      ST="$(cat "$bat/status" 2>/dev/null || true)"
      PCT="$(cat "$bat/capacity" 2>/dev/null || echo 100)"
      if [[ "$ST" == "Discharging" && "$PCT" -le 10 ]]; then
        echo "[AEGIS BATTERY GUARD] Critical Linux battery (${PCT}% Discharging) — forcing LLM-disabled Emergency/Reference mode."
        export AEGIS_DISABLE_LLM=1
      fi
      break
    fi
  done
fi

# 2. Print detected hardware tier & optimal local AI backend (zero network)
"$PYTHON" scripts/auto_provision_models.py --summary || true

# 3. Verify cryptographic Ed25519 + SHA-256 pack integrity before boot
"$PYTHON" scripts/verify_pack_integrity.py

# 4. Emergency CLI fast-path (works even with zero FastAPI/LLM)
if [[ "$EMERGENCY_ONLY" -eq 1 && "$CHECK_ONLY" -eq 1 ]]; then
  "$PYTHON" scripts/emergency_smoke_test.py
  exit 0
fi

if [[ "$CHECK_ONLY" -eq 1 ]]; then
  "$PYTHON" -c "
from edge_runtime.ui.app import create_app
from fastapi.testclient import TestClient
app = create_app(disable_llm=(${AEGIS_DISABLE_LLM} == 1))
with TestClient(app) as c:
    r = c.get('/api/health')
    assert r.status_code == 200 and r.json()['seed_pack_integrity']['valid'] is True
    e = c.get('/api/emergency/guides?lang=pt')
    assert e.status_code == 200 and len(e.json()['guides']) >= 6
print('[AEGIS LAUNCH CHECK OK] Offline app, Ed25519 pack integrity & zero-LLM emergency guides verified.')
"
  exit 0
fi

exec "$PYTHON" -m edge_runtime.ui.app
