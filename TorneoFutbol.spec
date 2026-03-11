# -*- mode: python ; coding: utf-8 -*-

from __future__ import annotations

from pathlib import Path

from PyInstaller.utils.hooks import collect_all


# PyInstaller 6.18 ejecuta el spec con `exec()` sin garantizar `__file__`.
# Como `build_onefile.bat` hace `cd` al directorio del proyecto, el CWD es fiable.
project_root = Path.cwd().resolve()

# PySide6: incluye plugins Qt (sqldrivers, imageformats, etc.)
# collect_all() devuelve una tupla: (datas, binaries, hiddenimports)
_pyside6_datas, _pyside6_binaries, _pyside6_hiddenimports = collect_all("PySide6")

# Librería local instalable (rutas + BD). Importante: en editable (PEP 660)
# PyInstaller puede no detectarla automáticamente si no la forzamos.
_torneobd_datas, _torneobd_binaries, _torneobd_hiddenimports = collect_all("torneobd_lib")

# Recursos propios (QSS, escudos, iconos)
datas: list[tuple[str, str]] = []
resources_dir = project_root / "resources"
if resources_dir.exists():
    datas.append((str(resources_dir), "resources"))

# Informes: plantillas JRXML y driver JDBC SQLite
# (necesarios para que el .exe pueda generar PDFs con pyreportjasper)
reports_dir = project_root / "reports"
if reports_dir.exists():
    datas.append((str(reports_dir), "reports"))

block_cipher = None


a = Analysis(
    [str(project_root / "main.py")],
    pathex=[
        str(project_root),
        str(project_root / "libs" / "torneobd_lib"),
    ],
    binaries=_pyside6_binaries + _torneobd_binaries,
    datas=datas + _pyside6_datas + _torneobd_datas,
    hiddenimports=_pyside6_hiddenimports + _torneobd_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# ONEFILE en Windows: NO usamos COLLECT.
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="TorneoFutbol",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
)
