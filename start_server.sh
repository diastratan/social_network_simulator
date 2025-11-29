#!/bin/bash

# Change to the directory where the script is located
cd "$(dirname "$0")"

# Priority 1: Check if uv is installed
if command -v uv >/dev/null 2>&1; then
    echo "Found uv, using it to run the server..."
    uv run uvicorn backend.main:app --reload --port 8000
    exit $?
fi

# Priority 2: Check if a local .venv exists
if [ -f ".venv/bin/python" ]; then
    echo "Found local virtual environment - bin."
    PYTHON_CMD=".venv/bin/python"
elif [ -f ".venv/Scripts/python.exe" ]; then
    # Fallback for some weird edge cases or mixed environments, though unlikely on *nix
    echo "Found local virtual environment - Scripts."
    PYTHON_CMD=".venv/Scripts/python.exe"
fi

# Priority 3: Try to create .venv if system python exists
if [ -z "$PYTHON_CMD" ]; then
    echo "No uv or local .venv found. Attempting to create one..."
    
    if command -v python3 >/dev/null 2>&1; then
        SYSTEM_PYTHON="python3"
    elif command -v python >/dev/null 2>&1; then
        SYSTEM_PYTHON="python"
    else
        echo "Error: Python is not installed or not in PATH."
        echo "Please install Python to proceed."
        exit 1
    fi

    echo "Creating virtual environment..."
    $SYSTEM_PYTHON -m venv .venv
    if [ $? -ne 0 ]; then
        echo "Failed to create virtual environment."
        exit 1
    fi

    if [ -f ".venv/bin/python" ]; then
        PYTHON_CMD=".venv/bin/python"
    else
        echo "Error: Created virtual environment but could not find python executable."
        exit 1
    fi
fi

# Check dependencies
echo "Checking dependencies..."
"$PYTHON_CMD" -c "import uvicorn" >/dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "Dependencies already installed."
else
    echo "Installing dependencies using $PYTHON_CMD..."
    "$PYTHON_CMD" -m pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "Failed to install dependencies."
        exit 1
    fi
fi

echo "Setup complete."
echo "Using Python: $PYTHON_CMD"
"$PYTHON_CMD" -m uvicorn backend.main:app --reload --port 8000
