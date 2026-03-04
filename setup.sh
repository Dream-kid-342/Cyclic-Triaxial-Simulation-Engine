#!/bin/bash

# setup.sh — Automated Installer for Cyclic Triaxial Simulation
# This script sets up the Python virtual environment and installs Node.js dependencies.

echo "========================================================="
echo "  Cyclic Triaxial Simulation — Installation Support"
echo "========================================================="

# 1. Check for Python
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "❌ Error: Python 3 is not installed. Please install it first."
    exit 1
fi

PYTHON_EXE=$(command -v python3 || command -v python)
echo "✓ Found Python: $PYTHON_EXE"

# 2. Check for Node.js / NPM
if ! command -v npm &> /dev/null; then
    echo "❌ Error: npm is not installed. Please install Node.js (which includes npm)."
    exit 1
fi
echo "✓ Found npm: $(npm -v)"

# 3. Create Virtual Environment
echo ""
echo "--- Setting up Backend (Python) ---"
if [ ! -d "env" ]; then
    echo "Creating virtual environment in 'env'..."
    $PYTHON_EXE -m venv env
else
    echo "Virtual environment 'env' already exists."
fi

# 4. Activate and Install Requirements
echo "Installing Python dependencies from requirements.txt..."
source env/Scripts/activate 2>/dev/null || source env/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

# 5. Setup Frontend
echo ""
echo "--- Setting up Frontend (React) ---"
if [ -d "frontend" ]; then
    cd frontend
    echo "Installing React dependencies (npm install)..."
    npm install
    cd ..
else
    echo "⚠️ Warning: 'frontend' directory not found. Skipping React setup."
fi

echo ""
echo "========================================================="
echo "  Installation Complete!"
echo "========================================================="
echo "To start the project:"
echo "  Windows: run.bat"
echo "  Linux/macOS: Run 'source env/bin/activate' then 'python app.py'"
echo "               In another terminal: 'cd frontend && npm run dev'"
echo "========================================================="
