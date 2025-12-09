@echo off
REM Setup script for annotation analysis system (Windows)

echo.
echo 🔧 Setting up Annotation Conflict Analysis System...
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH.
    echo Please install Python 3.8 or higher from https://www.python.org/
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ Python %PYTHON_VERSION% found

REM Create virtual environment
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
) else (
    echo ✅ Virtual environment already exists
)

REM Activate virtual environment
echo 📦 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo 📦 Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo 📦 Installing dependencies...
pip install -r requirements.txt

REM Create output directory
if not exist "output" mkdir output

echo.
echo ✅ Setup complete!
echo.
echo 📝 Usage:
echo    1. Activate virtual environment: venv\Scripts\activate.bat
echo    2. Run analysis: python main.py tickets_label.jsonl
echo    3. Run tests: pytest tests\test_analysis.py -v
echo.
