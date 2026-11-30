@echo off
setlocal
cd /d "%~dp0"

echo ==========================================================
echo Classroom Student Activity Monitoring System (Windows)
echo ==========================================================

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in your PATH!
    echo Please install Python 3.11+ from https://www.python.org/
    echo Make sure to check "Add python.exe to PATH" during installation.
    pause
    exit /b 1
)

:: Activate virtual environment if present
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

set PYTHONPATH=%~dp0backend
set YOLO_CONFIG_DIR=%TEMP%\ultralytics

:: Resolve Python executable (prefer installed system Python with packages if active venv is empty)
set "PYTHON_CMD=python"
python -c "import uvicorn" >nul 2>&1
if errorlevel 1 (
    if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
        set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    )
)

:: Verify model files
if not exist "models\face_detection_yunet_2023mar.onnx" (
    echo Downloading AI models...
    "%PYTHON_CMD%" models\download_models.py
)

:: Seed database if missing
if not exist "database\classroom_monitoring.db" (
    echo Initializing clean database...
    "%PYTHON_CMD%" scripts\seed_demo_data.py
)

echo.
echo ==========================================================
echo Starting Classroom Vision Server on http://localhost:8000
echo Default Login: teacher@school.edu  ^|  Password: Teacher@123
echo ==========================================================
echo.

:: Automatically open browser after 3 seconds in background
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://localhost:8000"

:: Check if current python has uvicorn, otherwise fall back to system Python
set "PYTHON_CMD=python"
python -c "import uvicorn" >nul 2>&1
if errorlevel 1 (
    if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
        set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    )
)

:: Start Uvicorn backend server
"%PYTHON_CMD%" -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload

pause

