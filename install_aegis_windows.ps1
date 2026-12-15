<#
.SYNOPSIS
  AEGIS-M4 Native Windows 10/11 Turnkey Installer & Offline Content Provisioner.
.DESCRIPTION
  Creates a Python 3.11-3.13 virtual environment (.venv), installs cross-platform AEGIS-M4
  dependencies (skipping Apple-only MLX wheels), downloads 3D SRTM GIS maps, regional street
  .pmtiles packs, and the 485,996-article SQLite FTS5 Mega-Encyclopedia, and verifies Ed25519
  cryptographic pack signatures.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\install_aegis_windows.ps1 -Profile compact -Country PT
#>
param(
    [ValidateSet("full", "compact", "core")]
    [string]$Profile = "compact",
    [string]$Country = "PT",
    [switch]$SkipStreetMaps
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RootDir

Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host " AEGIS-M4 — Windows 10/11 Turnkey Offline Survival & Engineering Setup" -ForegroundColor Cyan
Write-Host " Profile: $Profile | Country: $Country" -ForegroundColor Cyan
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
    Write-Host "[1/5] Creating Python virtual environment (.venv) using $PyCmd ..."
    Invoke-Expression "$PyCmd -m venv .venv"
}

Write-Host "[2/5] Installing cross-platform AEGIS-M4 dependencies (FastAPI, Pint, PyMuPDF, Cryptography, libzim) ..."
& $VenvPy -m pip install --upgrade pip
& $VenvPy -m pip install -e ".[dev,ingestion,ui]" "huggingface_hub>=0.26.0"

$env:PYTHONPATH = $RootDir
$GhBase = "https://github.com/GuilhermeBianeck/AEGIS-M4/releases/download/v8.0.0"
$HfBase = "https://huggingface.co/datasets/Ggabc/AEGIS-M4-Offline-Library/resolve/main"

New-Item -ItemType Directory -Force -Path "dist\maps", "dist\encyclopedia", "dist\tmp" | Out-Null

# 2. 3D SRTM Topographic GIS Pack
if (-not (Test-Path "dist\maps\aegis_dem_tiles.sqlite")) {
    Write-Host "[3/5] Downloading 3D SRTM/ETOPO Offline Topographic GIS Pack ..."
    $GisTar = "dist\tmp\aegis_offline_gis_pack_v8.tar.gz"
    try {
        Invoke-WebRequest -Uri "$GhBase/aegis_offline_gis_pack_v8.tar.gz" -OutFile $GisTar -UseBasicParsing
    } catch {
        Invoke-WebRequest -Uri "$HfBase/aegis_offline_gis_pack_v8.tar.gz" -OutFile $GisTar -UseBasicParsing
    }
    tar -xzf $GisTar -C "dist\maps"
    Remove-Item -Force $GisTar -ErrorAction SilentlyContinue
}

# 3. Default Regional Street .pmtiles
if (-not $SkipStreetMaps) {
    Write-Host "[3B/5] Provisioning Default Regional Street & Neighborhood Maps ($Country) ..."
    & $VenvPy -c "import time; from pathlib import Path; from edge_runtime.provisioning import PackProvisioningManager; m=PackProvisioningManager(Path('.').resolve()); cat=m.get_catalog(country='$Country', lang='en'); ids=[p['pack_id'] for p in cat['regional_packs'] if p['default_for_active_country'] and not p['installed']]; m.start_downloads(ids, skip_installed=True) if ids else None; time.sleep(1); [time.sleep(2) for _ in range(300) if any(j['status'] in ('queued','downloading') for j in m.list_jobs())]"
}

# 4. 485,996-article SQLite FTS5 Mega-Encyclopedia (for compact / full)
if ($Profile -in @("compact", "full") -and -not (Test-Path "dist\encyclopedia\aegis_mega_encyclopedia.db")) {
    Write-Host "[4/5] Downloading 485,996-Article Pre-Compiled SQLite FTS5 Mega-Encyclopedia (1.4 GB) ..."
    $EncGz = "dist\tmp\aegis_mega_encyclopedia_v8.db.gz"
    try {
        Invoke-WebRequest -Uri "$GhBase/aegis_mega_encyclopedia_v8.db.gz" -OutFile $EncGz -UseBasicParsing
    } catch {
        Invoke-WebRequest -Uri "$HfBase/aegis_mega_encyclopedia_v8.db.gz" -OutFile $EncGz -UseBasicParsing
    }
    & $VenvPy -c "import gzip, shutil; shutil.copyfileobj(gzip.open(r'$EncGz','rb'), open(r'dist\encyclopedia\aegis_mega_encyclopedia.db','wb'))"
    Remove-Item -Force $EncGz -ErrorAction SilentlyContinue
}

# 5. Ed25519 + SHA-256 Integrity Verification
Write-Host "[5/5] Verifying Ed25519 + SHA-256 Cryptographic Knowledge-Pack Signatures ..."
& $VenvPy "scripts\verify_pack_integrity.py"

Write-Host "`n[AEGIS-M4 WINDOWS READY] Launch anytime offline with:" -ForegroundColor Green
Write-Host "  powershell -ExecutionPolicy Bypass -File .\run_aegis_windows.ps1" -ForegroundColor Yellow
Write-Host "  powershell -ExecutionPolicy Bypass -File .\run_aegis_windows.ps1 -Lan   # Multi-device LAN mode" -ForegroundColor Yellow
