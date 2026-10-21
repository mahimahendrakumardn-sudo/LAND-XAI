# ==============================================================================
# LAND-XAI: Automated Dual-Service Startup Script (Windows PowerShell)
# ==============================================================================

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host " Starting LAND-XAI Intelligence System for Karnataka" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

$RootDir = Split-Path -Parent $PSScriptRoot
$MlDir = Join-Path $RootDir "ml-service"
$FrontendDir = Join-Path $RootDir "frontend"

# 1. Start Python FastAPI ML Service on Port 8000
Write-Host "`n[1/2] Launching Python FastAPI ML Engine on http://localhost:8000 ..." -ForegroundColor Yellow
$mlJob = Start-Job -ScriptBlock {
    param($dir)
    Set-Location $dir
    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
} -ArgumentList $MlDir

# 2. Start Vite React Frontend on Port 3000
Write-Host "[2/2] Launching Vite React GIS Dashboard on http://localhost:3000 ..." -ForegroundColor Yellow
$feJob = Start-Job -ScriptBlock {
    param($dir)
    Set-Location $dir
    npm run dev -- --port 3000 --host 0.0.0.0
} -ArgumentList $FrontendDir

Write-Host "`nWaiting 10 seconds for ML service warmup..." -ForegroundColor Cyan
Start-Sleep -Seconds 10

# 3. Verify Health
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/api/health" -Method Get -TimeoutSec 5
    Write-Host "`n✔ ML Engine Health: OK (Version: $($health.version), DB: $($health.database_connectivity))" -ForegroundColor Green
} catch {
    Write-Host "`n⚠ ML Engine warming up on port 8000. Check background jobs if needed." -ForegroundColor Yellow
}

Write-Host "`n======================================================================" -ForegroundColor Green
Write-Host " LAND-XAI Services Running:" -ForegroundColor Green
Write-Host " - GIS Dashboard:     http://localhost:3000" -ForegroundColor White
Write-Host " - ML Engine & Docs:  http://localhost:8000/docs" -ForegroundColor White
Write-Host " - Health Telemetry:  http://localhost:8000/api/health" -ForegroundColor White
Write-Host "======================================================================" -ForegroundColor Green
Write-Host "To stop services, run: Stop-Job $($mlJob.Id), $($feJob.Id)`n" -ForegroundColor DarkGray
