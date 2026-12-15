# CHASE AI Assistant - Automated Setup Script
# Sets up local storage, installs dependencies, and initializes SQLite database

$ErrorActionPreference = "Continue"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  CHASE AI Assistant - Automated Environment Setup       " -ForegroundColor White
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
    Write-Host "[ERROR] Python 3.11+ executable not found. Please install Python." -ForegroundColor Red
    exit 1
}

Write-Host "Using Python: $pythonExe" -ForegroundColor Cyan

# 2. Setup Local Storage Directories
$localAppData = [System.Environment]::GetFolderPath('LocalApplicationData')
$chaseDir = Join-Path $localAppData "ChaseAI"
$canWriteLocalAppData = $false

try {
    if (-not (Test-Path $chaseDir)) {
        New-Item -ItemType Directory -Force -Path $chaseDir -ErrorAction Stop | Out-Null
    }
    $testFile = Join-Path $chaseDir ".perm_check"
    [System.IO.File]::WriteAllText($testFile, "ok")
    Remove-Item $testFile -Force -ErrorAction SilentlyContinue
    $canWriteLocalAppData = $true
} catch {
    $canWriteLocalAppData = $false
}

if (-not $canWriteLocalAppData) {
    $chaseDir = Join-Path (Get-Location) "data\ChaseAI"
    Write-Host "[1/4] Using workspace local storage at: $chaseDir" -ForegroundColor Yellow
} else {
    Write-Host "[1/4] Initializing local storage at: $chaseDir" -ForegroundColor Yellow
}

$dirs = @(
    "database",
    "memory\conversations",
    "company\invoices",
    "company\customers",
    "company\receipts",
    "company\reports",
    "character\presets",
    "character\customizations",
    "models\language",
    "models\speech",
    "models\voices",
    "documents\indexed",
    "backups",
    "logs",
    "screenshots"
)

foreach ($d in $dirs) {
    $fullPath = Join-Path $chaseDir $d
    if (-not (Test-Path $fullPath)) {
        New-Item -ItemType Directory -Force -Path $fullPath | Out-Null
    }
}
Write-Host "Storage directories verified!" -ForegroundColor Green

# 3. Python Dependencies
Write-Host ""
Write-Host "[2/4] Verifying and installing Python dependencies..." -ForegroundColor Yellow
& $pythonExe -m pip install -r "backend\requirements.txt"
if ($LASTEXITCODE -eq 0) {
    Write-Host "Python dependencies verified!" -ForegroundColor Green
} else {
    Write-Host "Warning: Some python packages could not be installed automatically. Continuing..." -ForegroundColor Yellow
}

# 4. Frontend Dependencies
Write-Host ""
Write-Host "[3/4] Checking frontend npm packages..." -ForegroundColor Yellow
if (Test-Path "frontend\package.json") {
    if (-not (Test-Path "frontend\node_modules")) {
        npm install --prefix frontend
    } else {
        Write-Host "Frontend node_modules already present!" -ForegroundColor Green
    }
}

# 5. Initialize Database via Dedicated Python Script
Write-Host ""
Write-Host "[4/4] Initializing SQLite database and default character presets..." -ForegroundColor Yellow
& $pythonExe "backend\init_db.py"

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  SETUP COMPLETE! Run .\scripts\start.ps1 to launch CHASE! " -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Cyan
