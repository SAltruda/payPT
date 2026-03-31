# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec file for PayPT.

Build with: pyinstaller paypt.spec
Output goes to dist/PayPT.app (macOS) or dist/PayPT/ (Windows/Linux).

Note: Tesseract OCR must be installed separately on the target system.
"""

import sys
from pathlib import Path

block_cipher = None

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        "PyQt6.QtCore",
        "PyQt6.QtGui",
        "PyQt6.QtWidgets",
        "PIL",
        "pytesseract",
        "fitz",  # PyMuPDF
        "pandas",
        "openpyxl",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest", "ruff", "build", "setuptools", "pip"],
    noarchive=False,
    cipher=block_cipher,
)

pyz = PYZ(a.pure, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PayPT",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # No terminal window
    target_arch=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="PayPT",
)

# macOS .app bundle
if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="PayPT.app",
        icon=None,  # Add icon path here when available: "assets/paypt.icns"
        bundle_identifier="com.paypt.app",
        info_plist={
            "CFBundleDisplayName": "PayPT",
            "CFBundleShortVersionString": "0.1.0",
            "CFBundleVersion": "0.1.0",
            "NSHighResolutionCapable": True,
            "LSMinimumSystemVersion": "10.15",
        },
    )
