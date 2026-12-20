<#
.SYNOPSIS
  AEGIS-M4 v9.4.0 Computer-Agnostic Air-Gapped Windows 10/11 Launcher.
.DESCRIPTION
  Binds strictly to 127.0.0.1 by default. Automatically uses hardware-matched local GGUF
  weights via native `llama-cpp-python` OR loopback-only `127.0.0.1` Ollama / `llama-server`.
  Pass -Lan to bind 0.0.0.0 with token/QR authentication so phones, tablets, and other
  computers on the LAN can connect offline.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\run_aegis_windows.ps1
  powershell -ExecutionPolicy Bypass -File .\run_aegis_windows.ps1 -Lan -Port 8421
#>
param(
    [switch]$Lan,
    [switch]$NoLlm,
    [switch]$Emergency,
    [int]$Port = 8421,
    [string]$LanToken = "",
    [string]$LocalLlmUrl = ""
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RootDir

$env:HF_HUB_OFFLINE = "1"
$env:TRANSFORMERS_OFFLINE = "1"
$env:PYTHONPATH = $RootDir
$env:AEGIS_PORT = "$Port"
$env:AEGIS_ALLOW_LAN = if ($Lan) { "1" } else { "0" }
$env:AEGIS_DISABLE_LLM = if ($NoLlm -or $Emergency) { "1" } else { "0" }
if ($LanToken) { $env:AEGIS_LAN_TOKEN = $LanToken }
if ($LocalLlmUrl) { $env:AEGIS_LOCAL_LLM_URL = $LocalLlmUrl }

$VenvPy = Join-Path $RootDir ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPy)) {
    Write-Host "[AEGIS BOOTSTRAP] .venv not found — running .\install_aegis_windows.ps1 -Profile compact ..." -ForegroundColor Yellow
    & "$RootDir\install_aegis_windows.ps1" -Profile compact
}

# Cross-platform battery guard on Windows laptops
try {
    $batt = Get-CimInstance Win32_Battery -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($batt -and $batt.BatteryStatus -eq 1 -and $batt.EstimatedChargeRemaining -le 10) {
        Write-Host "[AEGIS BATTERY GUARD] Critical battery ($($batt.EstimatedChargeRemaining)%) — forcing LLM-disabled Emergency/Reference mode." -ForegroundColor Yellow
        $env:AEGIS_DISABLE_LLM = "1"
    }
} catch {}

& $VenvPy "scripts\auto_provision_models.py" --summary
& $VenvPy "scripts\verify_pack_integrity.py"

if ($Lan) {
    Write-Host "[AEGIS WINDOWS LAN TIP] If other devices cannot reach port $Port, run once in Admin PowerShell:" -ForegroundColor Cyan
    Write-Host "  New-NetFirewallRule -DisplayName 'AEGIS-M4 Offline LAN' -Direction Inbound -Protocol TCP -LocalPort $Port -Profile Private -Action Allow" -ForegroundColor Gray
}

& $VenvPy -m edge_runtime.ui.app
