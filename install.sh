#!/usr/bin/env bash
set -euo pipefail

# Minimum required Python version
MIN_PYTHON_MAJOR=3
MIN_PYTHON_MINOR=9

# Resolve python binary
PYTHON=$(command -v python3 2>/dev/null || command -v python 2>/dev/null || true)

if [[ -z "$PYTHON" ]]; then
    echo "Error: Python 3 not found. Please install Python ${MIN_PYTHON_MAJOR}.${MIN_PYTHON_MINOR}+." >&2
    exit 1
fi

# Check version
PY_VERSION=$("$PYTHON" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
PY_MAJOR=$("$PYTHON" -c "import sys; print(sys.version_info.major)")
PY_MINOR=$("$PYTHON" -c "import sys; print(sys.version_info.minor)")

if (( PY_MAJOR < MIN_PYTHON_MAJOR )) || { (( PY_MAJOR == MIN_PYTHON_MAJOR )) && (( PY_MINOR < MIN_PYTHON_MINOR )); }; then
    echo "Error: Python ${MIN_PYTHON_MAJOR}.${MIN_PYTHON_MINOR}+ required (found ${PY_VERSION})." >&2
    exit 1
fi

echo "Using Python ${PY_VERSION} (${PYTHON})"

# Create virtual environment
VENV_DIR=".venv"
if [[ ! -d "$VENV_DIR" ]]; then
    echo "Creating virtual environment in .venv/ ..."
    "$PYTHON" -m venv "$VENV_DIR"
else
    echo "Virtual environment already exists at .venv/ — skipping creation."
fi

# Activate and install
echo "Installing dependencies..."
"$VENV_DIR/bin/pip" install --upgrade pip --quiet
"$VENV_DIR/bin/pip" install -e . --quiet

echo ""
echo "Installation complete."
echo ""
echo "To get started:"
echo "  source .venv/bin/activate"
echo "  epub-convert your-book.epub"
echo ""
echo "Options:"
echo "  epub-convert your-book.epub --output ./my-output"
echo "  epub-convert your-book.epub --image-format jpg"
