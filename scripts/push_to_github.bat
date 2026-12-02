@echo off
setlocal
echo =======================================================
echo          LAND-XAI - Push to GitHub Utility
echo =======================================================
echo.
set PATH=C:\Users\Admin\AppData\Local\Programs\Git\cmd;%PATH%

cd /d C:\Users\Admin\.gemini\antigravity\scratch\LAND-XAI

set /p REPO_URL="Enter your GitHub Repository URL (e.g. https://github.com/username/LAND-XAI.git): "

if "%REPO_URL%"=="" (
    echo Error: No repository URL provided.
    pause
    exit /b 1
)

echo.
echo Setting remote origin to %REPO_URL%...
git remote remove origin 2>nul
git remote add origin %REPO_URL%

echo.
echo Ensuring branch is 'main'...
git branch -M main

echo.
echo Pushing codebase to GitHub...
git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo =======================================================
    echo  SUCCESS! Project successfully published to GitHub.
    echo =======================================================
) else (
    echo.
    echo Failed to push. Please check your GitHub credentials or repo permissions.
)

echo.
pause
