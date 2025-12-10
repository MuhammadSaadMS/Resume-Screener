@echo off
REM Setup script for AI Resume Screener (Windows)
echo Setting up AI-Powered Resume Screener...

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create necessary directories
echo Creating directories...
if not exist "data\raw" mkdir data\raw
if not exist "data\processed" mkdir data\processed
if not exist "data\uploads" mkdir data\uploads
if not exist "models\saved_models" mkdir models\saved_models
if not exist "models\production" mkdir models\production
if not exist "logs" mkdir logs
if not exist "notebooks" mkdir notebooks

REM Copy environment file
echo Setting up environment variables...
if not exist ".env" (
    copy .env.example .env
    echo Created .env file. Please update with your configurations.
) else (
    echo .env file already exists.
)

REM Initialize DVC
echo Initializing DVC...
dvc init --no-scm 2>nul || echo DVC already initialized

REM Initialize git
echo Initializing git...
git init 2>nul || echo Git already initialized

echo.
echo Setup completed!
echo.
echo Next steps:
echo 1. Update .env file with your GCS credentials
echo 2. Run: python example.py (to train a sample model)
echo 3. Run: python api/app.py (to start the API)
echo 4. Run: docker-compose up (to start all services)
echo.
echo For more information, see README.md
pause
