# Contributing to PayPT

Thanks for your interest in contributing. Here's how to get started.

## Prerequisites

- Python 3.10+
- Tesseract OCR (`brew install tesseract` / `sudo apt install tesseract-ocr` / `choco install tesseract`)

## Local Setup

```bash
git clone https://github.com/SAltruda/payPT.git
cd payPT
python3 -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Running the App

```bash
paypt
# or
python -m paypt
```

## Running Tests

```bash
pytest                          # fast unit tests (OCR excluded by default)
pytest -m ocr_integration       # OCR tests only (requires Tesseract)
pytest -m ""                    # full suite: unit + OCR
```

`pytest` (the default) must pass before submitting a PR. Run the OCR suite
locally if your change touches `src/ocr/` or the OCR integration path.

## Linting

```bash
ruff check .
```

## Coding Style

- Python 3.10+ with type hints on public method signatures
- `from __future__ import annotations` for forward references
- Imports: stdlib, then third-party, then local, separated by blank lines
- Absolute imports: `from src.models.expense import Expense`
- Files: `snake_case.py`, classes: `PascalCase`, functions: `snake_case`
- No unused imports or dead code

## Branch Naming

- `feature/short-description` for new features
- `fix/short-description` for bug fixes
- `docs/short-description` for documentation changes

## Pull Requests

1. Fork the repo and create your branch from `master`
2. Make your changes
3. Add or update tests if applicable
4. Run `pytest -v` and confirm all tests pass
5. Run `ruff check .` and fix any issues
6. Write a clear PR description explaining what changed and why
7. Submit the PR to `master`

## Reporting Bugs

Open an issue at https://github.com/SAltruda/payPT/issues with:
- Steps to reproduce
- Expected vs actual behavior
- OS and Python version
- Relevant log output (see README for log file locations)
