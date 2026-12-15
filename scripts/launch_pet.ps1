# CHASE Desktop Pet Launcher
# Launches the floating desktop companion

$ErrorActionPreference = "Continue"

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  CHASE Desktop Pet Launcher" -ForegroundColor White
Write-Host "================================================" -ForegroundColor Cyan

# Find Python
$pythonExe = $null
$candidates = @(
    "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
    "C:\Users\lenovo\AppData\Local\Programs\Python\Python313\python.exe",
    "C:\Python313\python.exe",
    "C:\Python312\python.exe"
)
foreach ($cand in $candidates) {
    if (Test-Path $cand) {
        $pythonExe = $cand
        break
    }
}
if (-not $pythonExe) {
    $pyCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($pyCmd) { $pythonExe = $pyCmd.Source }
}
if (-not $pythonExe) {
    Write-Host "[ERROR] Python not found." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Python: $pythonExe" -ForegroundColor Cyan

# Set working directory to project root
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host "Starting CHASE Desktop Pet..." -ForegroundColor Green
Write-Host "- Double-click character to chat" -ForegroundColor Yellow
Write-Host "- Right-click for context menu" -ForegroundColor Yellow
Write-Host "- Drag to move CHASE around" -ForegroundColor Yellow
Write-Host ""

& $pythonExe "desktop_pet\main.py"

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] CHASE exited with code $LASTEXITCODE" -ForegroundColor Red
    Read-Host "Press Enter to close"
}

