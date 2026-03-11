from __future__ import annotations

"""Rutas de la app (recursos vs datos) compatibles con PyInstaller.

Problema en onefile:
- Los recursos viven en el directorio temporal de extracción (sys._MEIPASS).
- Pero ese directorio NO es persistente para escribir la BD o ficheros del usuario.

Aquí separo:
- `resource_root()`: base para leer recursos empaquetados.
- `storage_root()`: base persistente para escribir `data/`.
"""

import os
import sys
from pathlib import Path


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def resource_root() -> Path:
    """Directorio base para leer recursos (QSS, escudos catálogo, iconos)."""

    if hasattr(sys, "_MEIPASS"):
        return Path(getattr(sys, "_MEIPASS")).resolve()

    # En desarrollo: raíz de la app (donde está el script principal, p.ej. main.py).
    # Esto hace que la librería sea reutilizable sin depender de su propia ruta.
    main_mod = sys.modules.get("__main__")
    main_file = getattr(main_mod, "__file__", None) if main_mod is not None else None
    if main_file:
        try:
            return Path(main_file).resolve().parent
        except Exception:
            pass

    # Fallback conservador.
    return Path.cwd().resolve()


def storage_root(app_name: str = "TorneoFutbol") -> Path:
    """Directorio base persistente para datos del usuario (`data/`).

    En desarrollo: usa la raíz del proyecto.
    En EXE: usa `%LOCALAPPDATA%/<app_name>/` (si existe) o `~/.<app_name>/`.
    """

    if not is_frozen():
        return resource_root()

    base = os.environ.get("LOCALAPPDATA")
    if base:
        return (Path(base) / app_name).resolve()

    return (Path.home() / f".{app_name}").resolve()
