"""Librería local instalable para TorneoFutbol.

Incluye:
- Cálculo de rutas (recursos vs almacenamiento persistente) compatible con PyInstaller.
- Inicialización de base de datos SQLite (vía `PySide6.QtSql`) con esquema idempotente.

Instalación recomendada (editable):
- `python -m pip install -e ./torneobd_lib`
"""

from .database import init_db
from .paths import is_frozen, resource_root, storage_root

__all__ = [
    "init_db",
    "is_frozen",
    "resource_root",
    "storage_root",
]
