@echo off
echo ====================================
echo Initial Setup for Resume Screener
echo ====================================
echo.

set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

echo [1/5] Creating Python virtual environment...
if exist venv (
    echo     Virtual environment already exists, skipping...
) else (
    python -m venv venv
    echo     Virtual environment created!
)

echo.
echo [2/5] Activating virtual environment...
call venv\Scripts\activate

echo.
echo [3/5] Installing Python dependencies...
echo     This may take a few minutes...
pip install --quiet --upgrade pip
pip install --quiet flask flask-cors numpy pandas scikit-learn
pip install --quiet transformers torch sentence-transformers
pip install --quiet lightgbm xgboost loguru python-dotenv PyPDF2 pdfplumber

echo.
echo [4/5] Installing Node.js dependencies...
cd frontend
echo     This may take 2-3 minutes...
call npm install

echo.
echo [5/5] Creating .env file...
cd ..
if not exist .env (
    copy .env.example .env
    echo     .env file created!
) else (
    echo     .env file already exists, skipping...
)

echo.
echo ====================================
echo Setup Complete!
echo ====================================
echo.
echo Next steps:
echo   1. Run: start.bat
echo   2. Wait for both servers to start
echo   3. Open http://localhost:3000
echo.
echo ====================================
pause
