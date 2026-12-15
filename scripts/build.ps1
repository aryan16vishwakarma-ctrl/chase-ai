# CHASE AI Assistant - Production Build Script
# Builds the production Vite web application bundle and invokes Tauri 2 compilation if Rust is installed

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  Building CHASE Desktop Production Release              " -ForegroundColor White
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Build Frontend
Write-Host ""
Write-Host "[1/2] Compiling frontend bundle with Vite & Tailwind..." -ForegroundColor Yellow
npm run build --prefix frontend
if ($LASTEXITCODE -ne 0) {
    Write-Host "Frontend build failed!" -ForegroundColor Red
    exit 1
}
Write-Host "Frontend build complete: frontend\dist\" -ForegroundColor Green

# 2. Check Rust & Cargo for Tauri
Write-Host ""
Write-Host "[2/2] Checking for Tauri compilation prerequisites..." -ForegroundColor Yellow
$cargoCmd = Get-Command cargo -ErrorAction SilentlyContinue

if ($cargoCmd) {
    Write-Host "Rust toolchain detected! Compiling native Tauri 2 binary..." -ForegroundColor Green
    npm run tauri build --prefix desktop
} else {
    Write-Host "[NOTE] Rust / Cargo is not currently installed on PATH." -ForegroundColor Yellow
    Write-Host "       The production bundle (frontend\dist) has been compiled successfully." -ForegroundColor White
    Write-Host "       You can run CHASE immediately using 'node desktop\launcher.js' or '.\scripts\start.ps1'." -ForegroundColor Cyan
    Write-Host "       To build a single native .exe binary, install Rust from https://rustup.rs and run 'cargo tauri build'." -ForegroundColor Cyan
}

Write-Host ""
Write-Host "Build process finished!" -ForegroundColor Green
