# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for WeighMaster Pro — Windows x64 build."""

import sys
from pathlib import Path

ROOT = Path(SPECPATH)

block_cipher = None

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        # i18n strings
        (str(ROOT / "weighmaster" / "i18n" / "en.json"),   "weighmaster/i18n"),
        (str(ROOT / "weighmaster" / "i18n" / "sw.json"),   "weighmaster/i18n"),
        # PDF assets
        (str(ROOT / "weighmaster" / "pdf" / "assets"),     "weighmaster/pdf/assets"),
        # App icons
        (str(ROOT / "weighmaster" / "assets" / "icons"),   "weighmaster/assets/icons"),
        # Fonts (downloaded by CI; empty dir is silently skipped)
        (str(ROOT / "weighmaster" / "assets" / "fonts"),   "weighmaster/assets/fonts"),
    ],
    hiddenimports=[
        # SQLAlchemy SQLite dialect
        "sqlalchemy.dialects.sqlite",
        "sqlalchemy.dialects.sqlite.pysqlite",
        # passlib bcrypt
        "passlib.handlers.bcrypt",
        "passlib.utils.pbkdf2",
        # pyserial
        "serial",
        "serial.serialutil",
        "serial.serialwin32",
        "serial.serialposix",
        # PyQt6 sub-modules that may be missed
        "PyQt6.QtPrintSupport",
        "PyQt6.QtSvg",
        # qrcode PIL backend
        "qrcode.image.pil",
        # reportlab internals
        "reportlab.graphics.barcode.code128",
        "reportlab.pdfbase._fontdata_enc_winansi",
        "reportlab.pdfbase._fontdata_enc_macroman",
        "reportlab.pdfbase._fontdata_enc_standard",
        "reportlab.pdfbase._fontdata_enc_symbol",
        "reportlab.pdfbase._fontdata_enc_zapfdingbats",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "numpy", "pandas", "scipy"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="WeighMasterPro",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,          # no terminal window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ROOT / "weighmaster" / "assets" / "icons" / "app.ico")
    if (ROOT / "weighmaster" / "assets" / "icons" / "app.ico").exists()
    else None,
    version_file=str(ROOT / "version_info.txt")
    if (ROOT / "version_info.txt").exists()
    else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="WeighMaster Pro",
)
