@echo off
REM Try to use the Python installation where we know dependencies are installed
set PYTHON_PATH=C:\Users\tomas\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.12_qbz5n2kfra8p0\python.exe

if exist "%PYTHON_PATH%" (
    "%PYTHON_PATH%" -m uvicorn backend.main:app --reload --port 8000
) else (
    echo Could not find the specific Python installation.
    echo Please ensure you have Python installed and dependencies are installed via:
    echo pip install -r requirements.txt
    echo.
    echo Then run: python -m uvicorn backend.main:app --reload --port 8000
    pause
)
