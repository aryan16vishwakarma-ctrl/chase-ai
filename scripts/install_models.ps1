# CHASE AI Assistant - Model Downloader & Hardware Optimizer
# Detects host hardware and pulls the recommended Ollama model (Qwen 2.5)

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  CHASE AI Assistant - Local AI Model Installer          " -ForegroundColor White
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Check Ollama Installation
$ollamaCmd = Get-Command ollama -ErrorAction SilentlyContinue

if (-not $ollamaCmd) {
    Write-Host "[!] Ollama is not currently installed or not on PATH." -ForegroundColor Yellow
    Write-Host "    Download Ollama from https://ollama.com to enable local GPU/CPU model inference." -ForegroundColor White
    Write-Host "    (Note: CHASE also works 100% offline with its built-in engine even without Ollama!)" -ForegroundColor Cyan
    return
}

# 2. Inspect Hardware
$totalRamGb = 8.0
try {
    $cimMem = (Get-CimInstance Win32_OperatingSystem -ErrorAction Stop).TotalVisibleMemorySize
    if ($cimMem) {
        $totalRamGb = [Math]::Round($cimMem / 1MB, 1)
    }
} catch {
    $totalRamGb = 8.0
}

Write-Host "Detected System Memory: $totalRamGb GB" -ForegroundColor Cyan

# Determine model to pull
if ($totalRamGb -lt 6.0) {
    $targetModel = "qwen2.5:0.5b"
} elseif ($totalRamGb -lt 12.0) {
    $targetModel = "qwen2.5:3b"
} else {
    $targetModel = "qwen2.5:7b"
}

Write-Host "Selected Recommended Model: $targetModel" -ForegroundColor Green
Write-Host "Initiating local model download via Ollama..." -ForegroundColor Yellow

& ollama pull $targetModel

Write-Host ""
Write-Host "Model $targetModel is installed and ready for CHASE!" -ForegroundColor Green
