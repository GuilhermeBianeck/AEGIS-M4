#!/usr/bin/env bash
# AEGIS-M4 OS-Level Air-Gap Integrity Verification (Section 9.1 & Phase 6)
# Enforces Darwin kernel-level (deny network*) via macOS /usr/bin/sandbox-exec.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PROFILE="$ROOT_DIR/security/airgap_deny_network.sb"
PYTHON="$ROOT_DIR/.venv/bin/python"

export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTHONPATH="$ROOT_DIR"

if [[ ! -x /usr/bin/sandbox-exec ]]; then
  echo "[AIRGAP FAIL] /usr/bin/sandbox-exec unavailable on this OS." >&2
  exit 1
fi

echo "[AIRGAP 1/5] Proving Darwin kernel blocks outbound DNS/TCP under $PROFILE ..."
/usr/bin/sandbox-exec -f "$PROFILE" "$PYTHON" -c "
import socket, sys
blocked_tcp = False
try:
    socket.create_connection(('1.1.1.1', 443), timeout=1)
except OSError:
    blocked_tcp = True
if not blocked_tcp:
    print('[AIRGAP FAIL] Outbound TCP succeeded inside sandbox!', file=sys.stderr)
    sys.exit(1)
print('[AIRGAP OK] Kernel denied outbound network socket as expected.')
"

echo "[AIRGAP 2/5] Running Zero-LLM Emergency Mode inside kernel network-denied sandbox ..."
/usr/bin/sandbox-exec -f "$PROFILE" "$PYTHON" scripts/emergency_smoke_test.py

echo "[AIRGAP 3/5] Verifying Ed25519 + SHA-256 Knowledge Pack Integrity inside network-denied sandbox ..."
/usr/bin/sandbox-exec -f "$PROFILE" "$PYTHON" scripts/verify_pack_integrity.py

echo "[AIRGAP 4/5] Running Phase 1 deterministic safety, calculators & fault trees inside network-denied sandbox ..."
/usr/bin/sandbox-exec -f "$PROFILE" .venv/bin/pytest -q -m phase1 tests/unit tests/calculators tests/safety

echo "[AIRGAP 5/5] Running Hybrid Retrieval + Local MLX 4-bit Inference inside network-denied sandbox ..."
/usr/bin/sandbox-exec -f "$PROFILE" "$PYTHON" -c "
from pathlib import Path
from edge_runtime.storage.db import AegisStorage
from edge_runtime.survival.scenarios import ScenarioRegistry
from edge_runtime.inference.orchestrator import AegisOrchestrator
from edge_runtime.inference.model_registry import OperatingProfile

with AegisStorage(Path('dist/seed_pack/aegis_seed_corpus.db')) as st:
    orch = AegisOrchestrator(st, ScenarioRegistry(Path('knowledge/scenario_registry/scenarios.yaml')))
    res = orch.query(
        'What are Portugal ANACOM PMR446 frequency limits?',
        profile=OperatingProfile.ECONOMY,
        model_id='lfm2.5-1.2b-mlx-4bit',
        max_tokens=48,
    )
    assert res.llm_used is True and 'ANACOM-PT-RADIO-2024' in res.answer_text
    print(f'[AIRGAP MLX OK] model={res.llm_metrics.model_id} ttft={res.llm_metrics.ttft_ms}ms tps={res.llm_metrics.tokens_per_sec} swap_delta={res.llm_metrics.swap_delta_mb}MB')
    orch.mlx_engine.unload()
"

echo "[AIRGAP PASS] All AEGIS-M4 survival layers verified under OS-level (deny network*) enforcement."
