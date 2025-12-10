@echo off
echo ====================================
echo Starting Resume Screener Application
echo ====================================
echo.

REM Get the directory where the script is located
set SCRIPT_DIR=%~dp0

echo [1/4] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://www.python.org/
    pause
    exit /b 1
)
echo     Python found!

echo.
echo [2/4] Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)
echo     Node.js found!

echo.
echo [3/4] Starting Flask Backend...
start "Resume Screener - Backend" cmd /k "cd /d "%SCRIPT_DIR%" && venv\Scripts\activate && python api\app.py"

timeout /t 5 /nobreak >nul

echo.
echo [4/4] Starting React Frontend...
start "Resume Screener - Frontend" cmd /k "cd /d "%SCRIPT_DIR%frontend" && npm start"

echo.
echo ====================================
echo Application Starting!
echo ====================================
echo.
echo Backend:  http://localhost:5001
echo Frontend: http://localhost:3000
echo.
echo Two windows will open:
echo   1. Backend (Flask API)
echo   2. Frontend (React UI)
echo.
echo Wait for "Compiled successfully!" message
echo Then open: http://localhost:3000
echo.
echo Press Ctrl+C in each window to stop the servers
echo.
echo ====================================
pause
