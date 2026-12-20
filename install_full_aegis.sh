#!/usr/bin/env bash
# AEGIS-M4 v9.4.0 — Computer-Agnostic Single-Command Turnkey Installer & Adaptive Model Provisioner
#
# Automatically profiles ANY host computer (macOS Apple Silicon 8–192 GB, macOS Intel,
# Linux x86_64/ARM64/Raspberry Pi, NVIDIA CUDA, AMD ROCm/Vulkan, or CPU-only) and installs:
#   1. Python 3.11-3.13 virtual environment (.venv) & platform-matched AI runtime (MLX or llama-cpp-python)
#   2. 3D Shaded-Relief SRTM/ETOPO Offline Topographic GIS Pack + Regional Complete Street .pmtiles
#   3. Hardware-Adaptive Best Local AI Model(s) matched to this computer's RAM, GPU VRAM & free disk:
#        - 4 GB / Low-RAM edge  -> Zero-LLM Deterministic Reference Mode (0 GB AI download)
#        - 8 GB Mac / RPi 5     -> AEGIS-E4B (MLX 4.0 GB) or Qwen 2.5 3B (GGUF 2.0 GB)
#        - 16 GB Mac / 8-16GB GPU -> AEGIS-12B + AEGIS-E4B + MedGemma 2 (MLX) or Qwen 7B–14B / Gemma 12B (GGUF)
#        - 24–36 GB Mac / 24GB GPU -> Gemma 3 27B / Qwen 2.5 32B (MLX/GGUF) + AEGIS-12B
#        - 48–192 GB Mac / 48GB+ GPU -> Qwen 2.5 72B / Llama 3.3 70B (MLX/GGUF) + AEGIS-12B
#   4. 485,996-article Distilled SQLite FTS5 Mega-Encyclopedia (dist/encyclopedia/)
#   5. All 39 Native Fast Kiwix .zim Archives (11.04M+ entries across EN & PT)
#   6. Ed25519 + SHA-256 cryptographic integrity verification
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PROFILE="full"          # full | compact | core
COMMERCIAL_ONLY=0
SKIP_ZIMS=0
SKIP_MODELS=0
SKIP_STREET_MAPS=0
WITH_MEDGEMMA=0
MODEL_BACKEND="auto"
TIER_OVERRIDE=""
TARGET_COUNTRY="${AEGIS_COUNTRY:-PT}"

for arg in "$@"; do
  case "$arg" in
    --full)             PROFILE="full" ;;
    --compact)          PROFILE="compact"; SKIP_ZIMS=1 ;;
    --core)             PROFILE="core"; SKIP_ZIMS=1; SKIP_MODELS=1 ;;
    --with-medgemma)    WITH_MEDGEMMA=1 ;;
    --skip-zims)        SKIP_ZIMS=1 ;;
    --skip-models)      SKIP_MODELS=1 ;;
    --skip-street-maps) SKIP_STREET_MAPS=1 ;;
    --country=*)        TARGET_COUNTRY="${arg#*=}" ;;
    --backend=*)        MODEL_BACKEND="${arg#*=}" ;;
    --tier=*)           TIER_OVERRIDE="${arg#*=}" ;;
    --commercial-only)  COMMERCIAL_ONLY=1 ;;
    -h|--help)
      cat <<'EOF'
Usage: ./install_full_aegis.sh [OPTIONS]

Profiles:
  --full              Auto-profile this computer and install its best compatible local AI model(s)
                      (1.2B–72B MLX on Apple Silicon OR GGUF on Linux/Intel Mac/NVIDIA/AMD/CPU),
                      3D SRTM GIS, Regional Street Maps, 486k FTS5 Encyclopedia & 39 Kiwix ZIMs [default]
  --compact           Install compact hardware-matched AI model, 3D SRTM GIS, Street Maps & 486k FTS5 DB
  --core              Zero-LLM deterministic core: Python env, signed packs, 35 calculators, GIS & Street Maps
  --with-medgemma     Include Google MedGemma 2 E4B clinical & medical vision specialist (Apple Silicon)
  --country=CODE      Pre-install complete street & neighborhood maps for country CODE (PT, US, BR, ES, UK, FR, DE, IT, CA, AU, JP)
  --backend=TYPE      Force local AI backend: auto | mlx | llama_cpp | ollama | zero_llm
  --tier=TIER         Override auto-detected tier: ZERO_LLM | EDGE_ULTRA_COMPACT | STANDARD_16GB | WORKSTATION_32GB | SUPERSTATION_64GB_PLUS
  --commercial-only   Exclude CC BY-NC-SA and HAI-DEF collections
  --skip-zims         Skip downloading the 39 native Kiwix .zim archives (16.7 GB)
  --skip-models       Skip downloading local LLM weights
  --skip-street-maps  Skip downloading complete OpenStreetMap/Protomaps street .pmtiles packs
EOF
      exit 0
      ;;
  esac
done

GH_RELEASE_BASE="https://github.com/GuilhermeBianeck/AEGIS-M4/releases/download/v8.0.0"
HF_DATASET_BASE="https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library/resolve/main"

echo "============================================================================"
echo " AEGIS-M4 v9.4.0 — Computer-Agnostic Turnkey Offline Workstation Setup"
echo " Profile: ${PROFILE} | Backend: ${MODEL_BACKEND} | Commercial-Only: ${COMMERCIAL_ONLY}"
echo "============================================================================"

# ---------------------------------------------------------------------------
# 1. Provision Python 3.11-3.13 Virtual Environment (.venv) & Platform AI Engine
# ---------------------------------------------------------------------------
if [[ ! -x ".venv/bin/python" ]]; then
  PY_BIN=""
  for cand in python3.12 python3.13 python3.11 python3; do
    if command -v "$cand" >/dev/null 2>&1; then
      VER="$("$cand" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
      case "$VER" in
        3.11|3.12|3.13) PY_BIN="$cand"; break ;;
      esac
    fi
  done
  if [[ -z "$PY_BIN" ]]; then
    echo "[ERROR] Python 3.11, 3.12, or 3.13 is required. Install via Homebrew/apt/dnf." >&2
    exit 1
  fi
  echo "[1/6] Creating virtual environment (.venv) with $PY_BIN ..."
  "$PY_BIN" -m venv .venv
fi

echo "[1/6] Installing dependencies matched to host architecture ..."
OS_KERNEL="$(uname -s 2>/dev/null || echo Unknown)"
CPU_ARCH="$(uname -m 2>/dev/null || echo Unknown)"
if [[ "$OS_KERNEL" == "Darwin" && "$CPU_ARCH" == "arm64" ]]; then
  PIP_EXTRAS=".[dev,ingestion,runtime,ui,e2e]"
else
  echo "  [COMPUTER-AGNOSTIC] Detected ${OS_KERNEL}/${CPU_ARCH} — installing cross-platform core + GGUF runtime."
  PIP_EXTRAS=".[dev,ingestion,ui,e2e]"
fi

if ! .venv/bin/python -c "import fastapi, pymupdf, huggingface_hub" >/dev/null 2>&1; then
  if [[ -x ".venv/bin/pip" ]]; then
    .venv/bin/pip install -q --upgrade pip
    .venv/bin/pip install -q -e "$PIP_EXTRAS" "huggingface_hub>=0.26.0"
  elif command -v uv >/dev/null 2>&1; then
    uv pip install -q --python .venv/bin/python -e "$PIP_EXTRAS" "huggingface_hub>=0.26.0"
  else
    .venv/bin/python -m ensurepip --upgrade
    .venv/bin/python -m pip install -q --upgrade pip
    .venv/bin/python -m pip install -q -e "$PIP_EXTRAS" "huggingface_hub>=0.26.0"
  fi
fi

# Best-effort native GGUF (`llama-cpp-python`) install on non-Apple-Silicon Linux / Intel macOS
if [[ ! ("$OS_KERNEL" == "Darwin" && "$CPU_ARCH" == "arm64") && "$SKIP_MODELS" -eq 0 ]]; then
  if ! .venv/bin/python -c "import llama_cpp" >/dev/null 2>&1; then
    echo "  [GGUF ENGINE] Installing native llama-cpp-python for air-gapped GGUF inference ..."
    if command -v nvidia-smi >/dev/null 2>&1; then
      echo "  [CUDA DETECTED] Attempting CUDA-accelerated llama-cpp-python install (falls back to CPU wheel if nvcc absent) ..."
      CMAKE_ARGS="-DGGML_CUDA=on" .venv/bin/python -m pip install -q "llama-cpp-python>=0.3.0" 2>/dev/null \
        || .venv/bin/python -m pip install -q "llama-cpp-python>=0.3.0" \
        || echo "  [NOTE] llama-cpp-python wheel unavailable on this host; Ollama (127.0.0.1:11434) or Zero-LLM Reference Mode remains fully supported."
    else
      .venv/bin/python -m pip install -q "llama-cpp-python>=0.3.0" 2>/dev/null \
        || echo "  [NOTE] llama-cpp-python wheel unavailable on this host; Ollama (127.0.0.1:11434) or Zero-LLM Reference Mode remains fully supported."
    fi
  fi
fi

PYTHON="$ROOT_DIR/.venv/bin/python"
export PYTHONPATH="$ROOT_DIR"

# Helper: download with fallback URLs
download_with_fallback() {
  local dest="$1"
  shift
  mkdir -p "$(dirname "$dest")"
  for url in "$@"; do
    echo "  -> Downloading $(basename "$dest") from $url ..."
    if curl -L --fail --retry 3 --connect-timeout 20 -C - -o "$dest" "$url"; then
      return 0
    fi
    rm -f "$dest"
  done
  return 1
}

# ---------------------------------------------------------------------------
# 2. Download 3D Shaded-Relief SRTM/ETOPO Offline GIS Pack (~45 MB compressed)
# ---------------------------------------------------------------------------
mkdir -p dist/maps dist/tmp
if [[ ! -f "dist/maps/aegis_dem_tiles.sqlite" || ! -f "dist/maps/aegis_world_gis_10m.json.gz" ]]; then
  echo "[2/6] Installing 3D Shaded-Relief SRTM/ETOPO Offline Topographic GIS Pack ..."
  GIS_ARCHIVE="dist/tmp/aegis_offline_gis_pack_v8.tar.gz"
  if download_with_fallback "$GIS_ARCHIVE" \
      "${GH_RELEASE_BASE}/aegis_offline_gis_pack_v8.tar.gz" \
      "${HF_DATASET_BASE}/aegis_offline_gis_pack_v8.tar.gz"; then
    tar -xzf "$GIS_ARCHIVE" -C dist/maps
    rm -f "$GIS_ARCHIVE"
    echo "  [OK] Offline 3D SRTM GIS maps unpacked to dist/maps/"
  else
    echo "  [FALLBACK] Building Offline 3D GIS pack from upstream public-domain sources ..."
    "$PYTHON" scripts/build_offline_gis_pack.py
  fi
else
  echo "[2/6] Offline 3D SRTM/ETOPO GIS Pack already installed in dist/maps/."
fi

# ---------------------------------------------------------------------------
# 2B. Provision Default Complete Street, Neighborhood & Building .pmtiles Maps
# ---------------------------------------------------------------------------
if [[ "$SKIP_STREET_MAPS" -eq 0 ]]; then
  echo "[2B/6] Provisioning Default Regional Complete Street & Neighborhood Maps (Country: ${TARGET_COUNTRY}) ..."
  "$PYTHON" - "$TARGET_COUNTRY" <<'PY'
import sys, time
from pathlib import Path
from edge_runtime.provisioning import PackProvisioningManager

country = (sys.argv[1] if len(sys.argv) > 1 else "PT").upper()
mgr = PackProvisioningManager(root_dir=Path(".").resolve())
cat = mgr.get_catalog(country=country, lang="en")
default_map_ids = [
    p["pack_id"]
    for p in cat["regional_packs"]
    if p["default_for_active_country"] and not p["installed"]
]
for base_id in ("map-pt-complete", "map-us-national-overview"):
    if base_id not in default_map_ids:
        spec_list = [p for p in cat["regional_packs"] if p["pack_id"] == base_id and not p["installed"]]
        if spec_list and country in ("PT", "US", "EU", "INTL"):
            default_map_ids.append(base_id)

if not default_map_ids:
    print("  [SKIP] Default regional street maps already installed in dist/maps/.")
else:
    jobs = mgr.start_downloads(default_map_ids, skip_installed=True)
    while any(j["status"] in ("queued", "downloading") for j in mgr.list_jobs()):
        time.sleep(2)
    for j in mgr.list_jobs():
        print(f"  [{j['status'].upper()}] {j['pack_id']}: {j['detail_msg']}")
PY
fi

# ---------------------------------------------------------------------------
# 3. Hardware-Adaptive Best Local AI Model Provisioning (MLX or GGUF/Ollama)
# ---------------------------------------------------------------------------
if [[ "$SKIP_MODELS" -eq 0 ]]; then
  echo "[3/6] Profiling host computer & installing best compatible local AI model(s) ..."
  PROVISION_ARGS=(--install --profile "$PROFILE" --backend "$MODEL_BACKEND")
  [[ "$COMMERCIAL_ONLY" -eq 1 ]] && PROVISION_ARGS+=(--commercial-only)
  [[ "$WITH_MEDGEMMA" -eq 1 ]] && PROVISION_ARGS+=(--with-medgemma)
  [[ -n "$TIER_OVERRIDE" ]] && PROVISION_ARGS+=(--tier "$TIER_OVERRIDE")
  HF_HUB_OFFLINE=0 TRANSFORMERS_OFFLINE=0 "$PYTHON" scripts/auto_provision_models.py "${PROVISION_ARGS[@]}"
else
  echo "[3/6] Skipping local LLM download (--skip-models / --core)."
fi

# ---------------------------------------------------------------------------
# 4. Install Pre-Compiled 485,996-Article Distilled SQLite FTS5 Mega-Encyclopedia
# ---------------------------------------------------------------------------
mkdir -p dist/encyclopedia dist/kiwix_zims
if [[ "$PROFILE" != "core" ]]; then
  if [[ "$COMMERCIAL_ONLY" -eq 1 ]]; then
    echo "[4/6] Building Commercial-Safe Offline Library (--commercial-only, excluding CC BY-NC-SA sources) ..."
    HF_HUB_OFFLINE=0 TRANSFORMERS_OFFLINE=0 "$PYTHON" scripts/build_mega_offline_library.py --commercial-only $( [[ "$SKIP_ZIMS" -eq 1 ]] && echo "--skip-zims" || true )
  else
    if [[ ! -f "dist/encyclopedia/aegis_mega_encyclopedia.db" ]]; then
      echo "[4/6] Downloading Pre-Compiled 485,996-Article SQLite FTS5 Mega-Encyclopedia (~1.3 GB) ..."
      ENC_GZ="dist/tmp/aegis_mega_encyclopedia_v8.db.gz"
      if download_with_fallback "$ENC_GZ" \
          "${GH_RELEASE_BASE}/aegis_mega_encyclopedia_v8.db.gz" \
          "${HF_DATASET_BASE}/aegis_mega_encyclopedia_v8.db.gz"; then
        echo "  -> Decompressing aegis_mega_encyclopedia.db ..."
        gunzip -c "$ENC_GZ" > dist/encyclopedia/aegis_mega_encyclopedia.db
        rm -f "$ENC_GZ"
        download_with_fallback "dist/encyclopedia/library_manifest.json" \
          "${GH_RELEASE_BASE}/library_manifest_v8.json" \
          "${HF_DATASET_BASE}/library_manifest_v8.json" || true
        echo "  [OK] 485,996 distilled articles ready in dist/encyclopedia/aegis_mega_encyclopedia.db"
      else
        echo "  [FALLBACK] Building distilled FTS5 encyclopedia from upstream sources ..."
        HF_HUB_OFFLINE=0 TRANSFORMERS_OFFLINE=0 "$PYTHON" scripts/build_mega_offline_library.py --skip-zims
      fi
    else
      echo "[4/6] Pre-compiled SQLite FTS5 Mega-Encyclopedia already present."
    fi

    # ---------------------------------------------------------------------------
    # 5. Download 39 Native Fast Kiwix .zim Archives (11,048,116 entries)
    # ---------------------------------------------------------------------------
    if [[ "$SKIP_ZIMS" -eq 0 ]]; then
      echo "[5/6] Provisioning 39 Native Fast Kiwix .zim Archives (11.04M+ entries across EN & PT) ..."
      HF_HUB_OFFLINE=0 TRANSFORMERS_OFFLINE=0 "$PYTHON" scripts/build_mega_offline_library.py --skip-distill
    else
      echo "[5/6] Skipping 16.7 GiB native Kiwix .zim archives (--compact / --skip-zims)."
    fi
  fi
else
  echo "[4/6] Core profile selected — skipping multi-GB encyclopedias."
  echo "[5/6] Core profile selected — skipping Kiwix ZIM archives."
fi

# ---------------------------------------------------------------------------
# 6. Cryptographic Ed25519 + SHA-256 Verification & Zero-LLM Smoke Check
# ---------------------------------------------------------------------------
echo "[6/6] Verifying Ed25519 signatures, SHA-256 manifests & Zero-LLM Emergency Mode ..."
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
"$PYTHON" scripts/verify_pack_integrity.py
"$PYTHON" packaging/generate_printable_essentials.py
"$PYTHON" scripts/emergency_smoke_test.py

rm -rf dist/tmp/aegis_offline_gis_pack_v8.tar.gz dist/tmp/aegis_mega_encyclopedia_v8.db.gz
echo "============================================================================"
echo " ✓ AEGIS-M4 v9.4.0 INSTALLATION COMPLETE (100% READY FOR AIR-GAPPED OPERATION)"
"$PYTHON" scripts/auto_provision_models.py --summary || true
echo "   Disconnect Wi-Fi anytime and start the workstation with:"
echo "     ./run_aegis_offline.sh"
echo "============================================================================"
