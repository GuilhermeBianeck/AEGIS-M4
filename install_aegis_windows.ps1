<#
.SYNOPSIS
  AEGIS-M4 v9.4.0 Native Windows 10/11 Computer-Agnostic Turnkey Installer & Adaptive Model Provisioner.
.DESCRIPTION
  Profiles this Windows PC's CPU, RAM, NVIDIA/AMD GPU VRAM, and free disk space, installs
  cross-platform AEGIS-M4 dependencies + native GGUF inference (`llama-cpp-python`), automatically
  downloads the highest-capability local GGUF/Ollama model that fits this PC (1.5B–72B),
  provisions 3D SRTM GIS maps, regional street .pmtiles packs, and the 485,996-article SQLite FTS5
  Mega-Encyclopedia, and verifies Ed25519 cryptographic pack signatures.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\install_aegis_windows.ps1 -Profile full -Country US
  powershell -ExecutionPolicy Bypass -File .\install_aegis_windows.ps1 -Profile compact -Country PT
#>
param(
    [ValidateSet("full", "compact", "core")]
    [string]$Profile = "full",
    [string]$Country = "PT",
    [ValidateSet("auto", "llama_cpp", "ollama", "zero_llm")]
    [string]$Backend = "auto",
    [string]$Tier = "",
    [switch]$SkipStreetMaps,
    [switch]$SkipModels,
    [switch]$CommercialOnly
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RootDir

Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host " AEGIS-M4 v9.4.0 — Windows 10/11 Computer-Agnostic Turnkey Setup" -ForegroundColor Cyan
Write-Host " Profile: $Profile | Country: $Country | Backend: $Backend" -ForegroundColor Cyan
Write-Host "============================================================================" -ForegroundColor Cyan

# 1. Locate Python 3.11 - 3.13
$PyCmd = $null
foreach ($cand in @("py -3.12", "py -3.13", "py -3.11", "python")) {
    try {
        $ver = Invoke-Expression "$cand -c `"import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')`"" 2>$null
        if ($ver -in @("3.11", "3.12", "3.13")) {
            $PyCmd = $cand
            break
        }
    } catch {}
}
if (-not $PyCmd) {
    Write-Error "Python 3.11, 3.12, or 3.13 is required. Download from https://www.python.org/downloads/windows/ and check 'Add Python to PATH'."
    exit 1
}

$VenvPy = Join-Path $RootDir ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPy)) {
    Write-Host "[1/6] Creating Python virtual environment (.venv) using $PyCmd ..."
    Invoke-Expression "$PyCmd -m venv .venv"
}

Write-Host "[2/6] Installing cross-platform AEGIS-M4 dependencies (FastAPI, Pint, PyMuPDF, Cryptography, libzim) ..."
& $VenvPy -m pip install --upgrade pip
& $VenvPy -m pip install -e ".[dev,ingestion,ui]" "huggingface_hub>=0.26.0"

# Best-effort native GGUF inference engine (`llama-cpp-python`) on Windows
if (-not $SkipModels -and $Profile -ne "core") {
    Write-Host "  [GGUF ENGINE] Installing llama-cpp-python for local air-gapped GGUF inference ..." -ForegroundColor Gray
    try {
        & $VenvPy -m pip install "llama-cpp-python>=0.3.0"
    } catch {
        Write-Host "  [NOTE] Prebuilt llama-cpp-python wheel unavailable on this Python/compiler config; Ollama (127.0.0.1:11434) or Zero-LLM Reference Mode remains fully supported." -ForegroundColor Yellow
    }
}

$env:PYTHONPATH = $RootDir
$GhBase = "https://github.com/GuilhermeBianeck/AEGIS-M4/releases/download/v8.0.0"
$HfBase = "https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library/resolve/main"

New-Item -ItemType Directory -Force -Path "dist\maps", "dist\encyclopedia", "dist\models", "dist\tmp" | Out-Null

# 3. 3D SRTM Topographic GIS Pack
if (-not (Test-Path "dist\maps\aegis_dem_tiles.sqlite")) {
    Write-Host "[3/6] Downloading 3D SRTM/ETOPO Offline Topographic GIS Pack ..."
    $GisTar = "dist\tmp\aegis_offline_gis_pack_v8.tar.gz"
    try {
        Invoke-WebRequest -Uri "$GhBase/aegis_offline_gis_pack_v8.tar.gz" -OutFile $GisTar -UseBasicParsing
    } catch {
        Invoke-WebRequest -Uri "$HfBase/aegis_offline_gis_pack_v8.tar.gz" -OutFile $GisTar -UseBasicParsing
    }
    tar -xzf $GisTar -C "dist\maps"
    Remove-Item -Force $GisTar -ErrorAction SilentlyContinue
}

# 3B. Default Regional Street .pmtiles
if (-not $SkipStreetMaps) {
    Write-Host "[3B/6] Provisioning Default Regional Street & Neighborhood Maps ($Country) ..."
    & $VenvPy -c "import time; from pathlib import Path; from edge_runtime.provisioning import PackProvisioningManager; m=PackProvisioningManager(Path('.').resolve()); cat=m.get_catalog(country='$Country', lang='en'); ids=[p['pack_id'] for p in cat['regional_packs'] if p['default_for_active_country'] and not p['installed']]; m.start_downloads(ids, skip_installed=True) if ids else None; time.sleep(1); [time.sleep(2) for _ in range(300) if any(j['status'] in ('queued','downloading') for j in m.list_jobs())]"
}

# 4. Hardware-Adaptive Best Local AI Model Provisioning (auto-detects NVIDIA/AMD VRAM & System RAM)
if (-not $SkipModels -and $Profile -ne "core") {
    Write-Host "[4/6] Profiling Windows CPU/RAM/GPU VRAM & installing best compatible local AI model(s) ..." -ForegroundColor Cyan
    $ProvArgs = @("scripts\auto_provision_models.py", "--install", "--profile", $Profile, "--backend", $Backend)
    if ($CommercialOnly) { $ProvArgs += "--commercial-only" }
    if ($Tier) { $ProvArgs += @("--tier", $Tier) }
    $env:HF_HUB_OFFLINE = "0"
    $env:TRANSFORMERS_OFFLINE = "0"
    & $VenvPy @ProvArgs
} else {
    Write-Host "[4/6] Skipping local LLM download (-SkipModels / -Profile core)."
}

# 5. 485,996-article SQLite FTS5 Mega-Encyclopedia (for compact / full)
if ($Profile -in @("compact", "full") -and -not (Test-Path "dist\encyclopedia\aegis_mega_encyclopedia.db")) {
    Write-Host "[5/6] Downloading 485,996-Article Pre-Compiled SQLite FTS5 Mega-Encyclopedia (1.4 GB) ..."
    $EncGz = "dist\tmp\aegis_mega_encyclopedia_v8.db.gz"
    try {
        Invoke-WebRequest -Uri "$GhBase/aegis_mega_encyclopedia_v8.db.gz" -OutFile $EncGz -UseBasicParsing
    } catch {
        Invoke-WebRequest -Uri "$HfBase/aegis_mega_encyclopedia_v8.db.gz" -OutFile $EncGz -UseBasicParsing
    }
    & $VenvPy -c "import gzip, shutil; shutil.copyfileobj(gzip.open(r'$EncGz','rb'), open(r'dist\encyclopedia\aegis_mega_encyclopedia.db','wb'))"
    Remove-Item -Force $EncGz -ErrorAction SilentlyContinue
}

# 6. Ed25519 + SHA-256 Integrity Verification
Write-Host "[6/6] Verifying Ed25519 + SHA-256 Cryptographic Knowledge-Pack Signatures ..."
$env:HF_HUB_OFFLINE = "1"
$env:TRANSFORMERS_OFFLINE = "1"
& $VenvPy "scripts\verify_pack_integrity.py"
& $VenvPy "scripts\auto_provision_models.py" --summary

Write-Host "`n[AEGIS-M4 WINDOWS READY] Launch anytime offline with:" -ForegroundColor Green
Write-Host "  powershell -ExecutionPolicy Bypass -File .\run_aegis_windows.ps1" -ForegroundColor Yellow
Write-Host "  powershell -ExecutionPolicy Bypass -File .\run_aegis_windows.ps1 -Lan   # Multi-device LAN mode" -ForegroundColor Yellow
