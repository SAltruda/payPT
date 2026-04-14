#!/usr/bin/env bash
# PayPT setup script for macOS and Linux
# Installs dependencies and launches the application.

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

info()  { echo -e "${GREEN}[PayPT]${NC} $1"; }
warn()  { echo -e "${YELLOW}[PayPT]${NC} $1"; }
error() { echo -e "${RED}[PayPT]${NC} $1"; }

# Move to repo root (one level up from scripts/)
cd "$(dirname "$0")/.."

# ── Check Python ──────────────────────────────────────────────
PYTHON=""
for cmd in python3 python; do
    if command -v "$cmd" &>/dev/null; then
        version=$("$cmd" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>/dev/null)
        major=$("$cmd" -c "import sys; print(sys.version_info.major)" 2>/dev/null)
        minor=$("$cmd" -c "import sys; print(sys.version_info.minor)" 2>/dev/null)
        if [ "$major" -ge 3 ] && [ "$minor" -ge 10 ]; then
            PYTHON="$cmd"
            break
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    error "Python 3.10+ is required but not found."
    echo ""
    echo "Install Python:"
    echo "  macOS:  brew install python@3.12"
    echo "  Linux:  sudo apt install python3.12 python3.12-venv"
    echo ""
    echo "Then re-run this script."
    exit 1
fi

info "Found Python $version ($PYTHON)"

# ── Check Tesseract ───────────────────────────────────────────
# Tesseract is a mandatory runtime dependency — PayPT exits on startup if missing.
if command -v tesseract &>/dev/null; then
    tess_version=$(tesseract --version 2>&1 | head -1)
    info "Found $tess_version"
else
    error "Tesseract OCR not found. PayPT requires Tesseract at launch."
    echo ""
    echo "Install Tesseract, then re-run this script:"
    echo "  macOS:  brew install tesseract"
    echo "  Linux:  sudo apt install tesseract-ocr"
    echo ""
    exit 1
fi

# ── Create virtual environment ────────────────────────────────
if [ ! -d ".venv" ]; then
    info "Creating virtual environment..."
    "$PYTHON" -m venv .venv
else
    info "Virtual environment already exists."
fi

# Activate
source .venv/bin/activate
info "Virtual environment activated."

# ── Install dependencies ──────────────────────────────────────
info "Installing PayPT and dependencies..."
pip install --upgrade pip -q
pip install . -q

info "Installation complete!"
echo ""

# ── Launch ────────────────────────────────────────────────────
info "Launching PayPT..."
echo "────────────────────────────────────────"
paypt
