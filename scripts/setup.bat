@echo off
:: PayPT setup script for Windows
:: Installs dependencies and launches the application.

setlocal EnableDelayedExpansion

:: Move to repo root (one level up from scripts\)
cd /d "%~dp0\.."

:: ── Check Python ──────────────────────────────────────────────
set PYTHON=
for %%P in (python py) do (
    where %%P >nul 2>&1
    if not errorlevel 1 (
        for /f "tokens=*" %%V in ('%%P -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2^>nul') do set PY_VER=%%V
        for /f "tokens=*" %%M in ('%%P -c "import sys; print(sys.version_info.major)" 2^>nul') do set PY_MAJOR=%%M
        for /f "tokens=*" %%N in ('%%P -c "import sys; print(sys.version_info.minor)" 2^>nul') do set PY_MINOR=%%N
        if !PY_MAJOR! GEQ 3 if !PY_MINOR! GEQ 10 (
            set PYTHON=%%P
            goto :found_python
        )
    )
)

echo [PayPT] ERROR: Python 3.10+ is required but not found.
echo.
echo Install Python from https://www.python.org/downloads/
echo Make sure to check "Add Python to PATH" during installation.
echo.
echo Then re-run this script.
pause
exit /b 1

:found_python
echo [PayPT] Found Python %PY_VER% (%PYTHON%)

:: ── Check Tesseract ───────────────────────────────────────────
:: Tesseract is a mandatory runtime dependency — PayPT exits on startup if missing.
where tesseract >nul 2>&1
if errorlevel 1 (
    echo [PayPT] ERROR: Tesseract OCR not found. PayPT requires Tesseract at launch.
    echo.
    echo Install Tesseract, then re-run this script:
    echo   Download from: https://github.com/UB-Mannheim/tesseract/wiki
    echo   Or run: choco install tesseract
    echo   Then add to PATH: C:\Program Files\Tesseract-OCR
    echo.
    pause
    exit /b 1
) else (
    echo [PayPT] Found Tesseract OCR.
)

:: ── Create virtual environment ────────────────────────────────
if not exist ".venv" (
    echo [PayPT] Creating virtual environment...
    %PYTHON% -m venv .venv
) else (
    echo [PayPT] Virtual environment already exists.
)

:: Activate
call .venv\Scripts\activate.bat
echo [PayPT] Virtual environment activated.

:: ── Install dependencies ──────────────────────────────────────
echo [PayPT] Installing PayPT and dependencies...
pip install --upgrade pip -q
pip install . -q

echo [PayPT] Installation complete!
echo.

:: ── Launch ────────────────────────────────────────────────────
echo [PayPT] Launching PayPT...
echo ────────────────────────────────────────
paypt

pause
