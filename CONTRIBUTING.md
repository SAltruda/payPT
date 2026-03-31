# Contributing to PayPT

Thanks for your interest in contributing. Here's how to get started.

## Local Setup

```bash
git clone https://github.com/SAltruda/payPT.git
cd payPT
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

You also need Tesseract OCR installed on your system:
- **macOS:** `brew install tesseract`
- **Windows:** `choco install tesseract`
- **Linux:** `sudo apt install tesseract-ocr`

## Running the App

```bash
python main.py
```

## Running Tests

```bash
pytest                           # unit tests only
pytest -m ocr_integration       # OCR tests (requires Tesseract)
pytest -v                        # all tests, verbose
```

All tests must pass before submitting a PR.

## Linting

```bash
ruff check .
```

## Building

```bash
python -m build
```

This produces `dist/paypt-*.tar.gz` and `dist/paypt-*.whl`.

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
4. Run `python -m pytest tests/ -v` and confirm all tests pass
5. Write a clear PR description explaining what changed and why
6. Submit the PR to `master`

## Reporting Bugs

Open an issue at https://github.com/SAltruda/payPT/issues with:
- Steps to reproduce
- Expected vs actual behavior
- OS and Python version
- Relevant log output (logs are in `~/Library/Application Support/PayPT/` on macOS)
