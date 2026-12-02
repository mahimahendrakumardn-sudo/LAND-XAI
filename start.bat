@echo off
title LAND-XAI Intelligence Platform
echo ======================================================================
echo   LAND-XAI: Karnataka Land Transformation Intelligence System
echo ======================================================================
echo.

:: 1. Force exact project directory
cd /d "C:\Users\Admin\.gemini\antigravity\scratch\LAND-XAI"

:: 2. Ensure Python, Node and Git are in PATH
set "PATH=C:\Users\Admin\AppData\Local\Programs\Python\Python313;C:\Users\Admin\AppData\Local\Programs\Python\Python313\Scripts;C:\Program Files\nodejs;C:\Users\Admin\AppData\Local\Programs\Git\cmd;%PATH%"

:: 3. Check and start Python FastAPI ML Service (Port 8000)
curl.exe -s -f http://localhost:8000/api/health >nul 2>&1
if not errorlevel 1 (
    echo [OK] Python ML Engine is already running on port 8000.
) else (
    echo [1/2] Starting Python FastAPI ML Engine on port 8000...
    start "LAND-XAI - Python ML Engine (Port 8000)" /D "C:\Users\Admin\.gemini\antigravity\scratch\LAND-XAI\ml-service" cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
)

:: 4. Check and start React Frontend (Port 3000)
curl.exe -s -f http://localhost:3000 >nul 2>&1
if not errorlevel 1 (
    echo [OK] React GIS Dashboard is already running on port 3000.
) else (
    echo [2/2] Starting React GIS Dashboard on port 3000...
    start "LAND-XAI - Frontend Dashboard (Port 3000)" /D "C:\Users\Admin\.gemini\antigravity\scratch\LAND-XAI\frontend" cmd /k "npm run dev -- --port 3000 --host 0.0.0.0"
)

echo.
echo Launching http://localhost:3000 in your browser...
ping 127.0.0.1 -n 3 >nul
start http://localhost:3000

echo.
echo ======================================================================
echo   LAND-XAI IS READY!
echo   - Web Dashboard: http://localhost:3000
echo   - ML API Docs:   http://localhost:8000/docs
echo ======================================================================
echo   Keep the two background windows open while using the application.
echo ======================================================================
echo.
pause
