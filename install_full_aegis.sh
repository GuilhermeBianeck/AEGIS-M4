#!/usr/bin/env bash
# AEGIS-M4 v8.0 — Single-Command Turnkey Full Installer & Offline Content Provisioner
#
# Provisions 100% of AEGIS-M4 locally so any user who clones the repository gets:
#   1. Python 3.11-3.13 virtual environment (.venv) & all dependencies
#   2. 3D Shaded-Relief SRTM/ETOPO Offline Topographic GIS Pack (dist/maps/)
#   3. Ready-to-run 4-bit Apple Silicon MLX AI Models:
#        - Ggabc/AEGIS-E4B-MLX-4bit (3.94 GB, ~35 tok/s)
#        - Ggabc/AEGIS-12B-MLX-4bit (6.27 GB, ~14 tok/s)
#   4. Pre-compiled 485,996-article Distilled SQLite FTS5 Mega-Encyclopedia (dist/encyclopedia/)
#      (wikiHow, iFixit EN+PT, MedlinePlus, Ready.gov, 16 Military/ORNL/ERG/WHO/IFRC Manuals,
#       USDA Canning, Micromorts & Life Tables, DIY Stack Exchange)
#   5. All 39 Native Fast Kiwix .zim Archives (11,048,116 entries: Wikipedia EN+PT, WikiMed EN+PT,
#      WikEM, NHS Medicines, CDC, Appropedia, Energypedia, WikiCiv, 14 Stack Exchange sites)
#   6. Ed25519 + SHA-256 cryptographic integrity verification
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PROFILE="full"          # full (~29 GB) | compact (~9.5 GB: E4B + GIS + 486k FTS5 DB) | core (~650 MB: Zero-LLM + GIS + Street Maps)
COMMERCIAL_ONLY=0
SKIP_ZIMS=0
SKIP_MODELS=0
SKIP_STREET_MAPS=0
WITH_MEDGEMMA=0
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
    --commercial-only)  COMMERCIAL_ONLY=1 ;;
    -h|--help)
      cat <<'EOF'
Usage: ./install_full_aegis.sh [OPTIONS]

Profiles:
  --full              Install everything: AEGIS-E4B + AEGIS-12B + MedGemma 2 E4B (4-bit MLX),
                      3D SRTM GIS, Default Complete Street & Neighborhood Maps, 486k-article FTS5
                      Encyclopedia, and 39 Kiwix ZIMs (11.53M+ entries) [default]
  --compact           Install AEGIS-E4B (4-bit MLX), 3D SRTM GIS, Default Street Maps, and 486k FTS5 DB (~6.6 GB)
  --with-medgemma     Also provision Google MedGemma 2 E4B (4-bit MLX clinical & medical VLM specialist, 5.15 GB)
  --core              Install Python environment, Tier 1-3 signed packs, 32 calculators, 3D SRTM GIS & Street Maps (~650 MB)
  --country=CODE      Pre-install complete street & neighborhood maps for country CODE (PT, US, BR, ES, UK, FR, DE, IT, CA, AU, JP)
  --commercial-only   Build offline library excluding non-commercial (CC BY-NC-SA) and HAI-DEF collections
  --skip-zims         Skip downloading the 39 native Kiwix .zim archives (16.7 GB)
  --skip-models       Skip downloading local 4-bit MLX LLM weights
  --skip-street-maps  Skip downloading complete OpenStreetMap/Protomaps street .pmtiles packs
EOF
      exit 0
      ;;
  esac
done

GH_RELEASE_BASE="https://github.com/GuilhermeBianeck/AEGIS-M4/releases/download/v8.0.0"
HF_DATASET_BASE="https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library/resolve/main"

echo "============================================================================"
echo " AEGIS-M4 v8.0 — Turnkey Offline Survival & Engineering Workstation Setup"
echo " Profile: ${PROFILE} | Commercial-Only Filter: ${COMMERCIAL_ONLY}"
echo "============================================================================"

# ---------------------------------------------------------------------------
# 1. Provision Python 3.11-3.13 Virtual Environment (.venv)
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
    echo "[ERROR] Python 3.11, 3.12, or 3.13 is required. Install via: brew install python@3.12" >&2
    exit 1
  fi
  echo "[1/6] Creating virtual environment (.venv) with $PY_BIN ..."
  "$PY_BIN" -m venv .venv
fi

echo "[1/6] Ensuring Python dependencies & huggingface_hub are installed ..."
OS_KERNEL="$(uname -s 2>/dev/null || echo Unknown)"
CPU_ARCH="$(uname -m 2>/dev/null || echo Unknown)"
if [[ "$OS_KERNEL" == "Darwin" && "$CPU_ARCH" == "arm64" ]]; then
  PIP_EXTRAS=".[dev,ingestion,runtime,ui,e2e]"
else
  echo "  [CROSS-PLATFORM] Detected ${OS_KERNEL}/${CPU_ARCH} — installing cross-platform profile (skipping Apple-only MLX wheels; use Reference Mode or local 127.0.0.1 Ollama/llama.cpp via AEGIS_LOCAL_LLM_URL)."
  PIP_EXTRAS=".[dev,ingestion,ui,e2e]"
  SKIP_MODELS=1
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
# Always include US National Overview + Portugal Complete if PT/INTL so street maps work out-of-the-box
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
# 3. Download Ready-to-Run 4-Bit Apple Silicon MLX AI Models from Hugging Face
# ---------------------------------------------------------------------------
if [[ "$SKIP_MODELS" -eq 0 ]]; then
  echo "[3/6] Provisioning Pre-Quantized 4-Bit Apple Silicon MLX Models ..."
  "$PYTHON" - "$PROFILE" "$WITH_MEDGEMMA" "$COMMERCIAL_ONLY" <<'PY'
import sys
from pathlib import Path
from huggingface_hub import snapshot_download

profile = sys.argv[1]
with_medgemma = sys.argv[2] == "1"
commercial_only = sys.argv[3] == "1"
models = [("Ggabc/AEGIS-E4B-MLX-4bit", Path("dist/models/aegis-e4b-mlx-4bit"))]
if profile == "full":
    models.append(("Ggabc/AEGIS-12B-MLX-4bit", Path("dist/models/aegis-12b-mlx-4bit")))
if (profile == "full" or with_medgemma) and not commercial_only:
    models.append(("nativ-community/medgemma-2-E4B-it-4bit", Path("dist/models/medgemma-2-e4b-mlx-4bit")))

for repo_id, target_dir in models:
    if (target_dir / "config.json").exists() and any(target_dir.resolve().glob("*.safetensors")):
        print(f"  [SKIP] {target_dir.name} already installed locally.")
        continue
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"  [HF] Downloading {repo_id} -> {target_dir} ...", flush=True)
    snapshot_download(repo_id=repo_id, local_dir=str(target_dir))
    print(f"  [OK] {repo_id} ready for air-gapped MLX inference.", flush=True)
PY
else
  echo "[3/6] Skipping local MLX LLM download (--skip-models / --core)."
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
echo " ✓ AEGIS-M4 v8.0 INSTALLATION COMPLETE (100% READY FOR AIR-GAPPED OPERATION)"
echo "   Disconnect Wi-Fi anytime and start the workstation with:"
echo "     ./run_aegis_offline.sh"
echo "============================================================================"
