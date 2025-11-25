@echo off
cd /d "%~dp0"

REM Priority 1: Check if uv is installed
where uv >nul 2>&1
if %errorlevel% equ 0 (
    echo Found uv, using it to run the server...
    uv run uvicorn backend.main:app --reload --port 8000
    exit /b %errorlevel%
)

REM Priority 2: Check if a local .venv exists
if exist ".venv\Scripts\python.exe" (
    echo Found local virtual environment - Scripts.
    set PYTHON_CMD=.venv\Scripts\python.exe
    goto :check_dependencies
)
if exist ".venv\bin\python.exe" (
    echo Found local virtual environment - bin.
    set PYTHON_CMD=.venv\bin\python.exe
    goto :check_dependencies
)

REM Priority 3: Try to create .venv if system python exists
echo No uv or local .venv found. Attempting to create one...
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH.
    echo Please install Python to proceed.
    pause
    exit /b 1
)

echo Creating virtual environment...
python -m venv .venv
if %errorlevel% neq 0 (
    echo Failed to create virtual environment.
    pause
    exit /b 1
)

REM Detect where python was created in the venv
if exist ".venv\Scripts\python.exe" (
    set PYTHON_CMD=.venv\Scripts\python.exe
) else if exist ".venv\bin\python.exe" (
    set PYTHON_CMD=.venv\bin\python.exe
) else (
    echo Error: Created virtual environment but could not find python executable.
    echo Checked: .venv\Scripts\python.exe and .venv\bin\python.exe
    pause
    exit /b 1
)

:check_dependencies
echo Checking dependencies...
"%PYTHON_CMD%" -c "import uvicorn" >nul 2>&1
if %errorlevel% equ 0 (
    echo Dependencies already installed.
    goto :start_server
)

echo Installing dependencies using %PYTHON_CMD%...
"%PYTHON_CMD%" -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install dependencies.
    pause
    exit /b 1
)

echo Setup complete.

:start_server
echo Using Python: %PYTHON_CMD%
"%PYTHON_CMD%" -m uvicorn backend.main:app --reload --port 8000
