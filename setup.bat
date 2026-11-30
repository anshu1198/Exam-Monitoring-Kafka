@echo off
setlocal
cd /d "%~dp0"

echo ==========================================================
echo Setting up Classroom Student Activity Monitoring System
echo ==========================================================

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in your PATH!
    echo Please install Python 3.11+ from https://www.python.org/
    echo Make sure to check "Add python.exe to PATH" during installation.
    pause
    exit /b 1
)

:: 1. Create Virtual Environment
echo [1/4] Creating Python virtual environment...
if not exist "venv" (
    python -m venv venv
)
call venv\Scripts\activate.bat

:: 2. Install Backend Dependencies
echo [2/4] Installing Python requirements...
python -m pip install --upgrade pip
pip install -r backend\requirements.txt

:: 3. Download Model Weights
echo [3/4] Downloading Computer Vision Deep Learning Models...
python models\download_models.py

:: 4. Seed Database
echo [4/4] Seeding clean demo classroom data...
set PYTHONPATH=%~dp0backend
set YOLO_CONFIG_DIR=%TEMP%\ultralytics
python scripts\seed_demo_data.py

echo.
echo ==========================================================
echo Setup Completed Successfully!
echo You can now double-click "run.bat" to start the project.
echo ==========================================================
pause

