# CHASE AI Assistant - Startup Script
# Starts the FastAPI backend, frontend interface, and floating desktop pet companion

param(
    [switch]$PetOnly,
    [switch]$NoPet
)

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  Starting CHASE - Personal Desktop AI Assistant         " -ForegroundColor White
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Resolve Python Executable
$pythonExe = $null
$pyCmd = Get-Command python -ErrorAction SilentlyContinue
if ($pyCmd) {
    $pythonExe = $pyCmd.Source
}

if (-not $pythonExe) {
    $candidates = @(
        "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
        "C:\Users\lenovo\AppData\Local\Programs\Python\Python313\python.exe",
        "C:\Python313\python.exe",
        "C:\Python312\python.exe",
        "C:\Python311\python.exe"
    )
    foreach ($cand in $candidates) {
        if (Test-Path $cand) {
            $pythonExe = $cand
            break
        }
    }
}

if (-not $pythonExe) {
    Write-Host "[ERROR] Python 3.11+ executable not found. Please run .\scripts\setup.ps1 first." -ForegroundColor Red
    exit 1
}

if ($PetOnly) {
    Write-Host "Launching CHASE Desktop Pet Companion..." -ForegroundColor Cyan
    & $pythonExe "desktop_pet\main.py"
    exit 0
}

# 2. Start Backend in Background Process
Write-Host "Starting local backend on http://127.0.0.1:8000..." -ForegroundColor Yellow
$backendJob = Start-Process -FilePath $pythonExe -ArgumentList @("-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000", "--reload") -WorkingDirectory (Join-Path $root "backend") -PassThru -WindowStyle Hidden

Write-Host "Backend process launched (PID: $($backendJob.Id))" -ForegroundColor Green

# 3. Start Frontend Dev Server
Write-Host "Starting frontend interface on http://localhost:5173..." -ForegroundColor Yellow
$frontendJob = Start-Process -FilePath "cmd.exe" -ArgumentList @("/c", "npm run dev --prefix frontend") -WorkingDirectory $root -PassThru -WindowStyle Hidden

# Wait for servers to become responsive
Start-Sleep -Seconds 3

# 4. Launch Floating Desktop Pet Companion (if not -NoPet)
$petJob = $null
if (-not $NoPet) {
    Write-Host "Spawning CHASE Desktop Pet Companion..." -ForegroundColor Cyan
    $petJob = Start-Process -FilePath $pythonExe -ArgumentList @("desktop_pet\main.py") -WorkingDirectory $root -PassThru -WindowStyle Hidden
}

# 5. Launch Desktop App Window (Edge App Mode or Default Browser)
Write-Host "Opening CHASE Desktop Window..." -ForegroundColor Cyan
try {
    Start-Process "msedge.exe" -ArgumentList "--app=http://localhost:5173 --window-size=1280,820"
} catch {
    Start-Process "http://localhost:5173"
}

Write-Host ""
Write-Host "CHASE is now actively running!" -ForegroundColor Green
Write-Host "- Desktop companion is active on your screen" -ForegroundColor Cyan
Write-Host "- Dashboard is accessible at http://localhost:5173" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to close and terminate all CHASE background services." -ForegroundColor White

try {
    while ($true) {
        Start-Sleep -Seconds 2
    }
} finally {
    Write-Host ""
    Write-Host "Stopping CHASE processes..." -ForegroundColor Yellow
    if ($backendJob) { Stop-Process -Id $backendJob.Id -Force -ErrorAction SilentlyContinue }
    if ($frontendJob) { Stop-Process -Id $frontendJob.Id -Force -ErrorAction SilentlyContinue }
    if ($petJob) { Stop-Process -Id $petJob.Id -Force -ErrorAction SilentlyContinue }
    Write-Host "Services stopped cleanly." -ForegroundColor Green
}
