# torneobd_lib

Librería local instalable para el proyecto **TorneoFutbol**.

Incluye:
- Cálculo de rutas (recursos vs almacenamiento persistente) compatible con PyInstaller.
- Inicialización de base de datos SQLite (vía `PySide6.QtSql`) con esquema idempotente.

## Instalación (modo desarrollo)

Desde la raíz del proyecto (repo), con el entorno virtual activado:

- `python -m pip install -e ./libs/torneobd_lib`

Alternativa (si estás dentro de `libs/torneobd_lib/`):

- `python -m pip install -e .`

Esto instala la librería en modo *editable* (si cambias el código, no hace falta reinstalar).

## Uso

- `from torneobd_lib.paths import resource_root, storage_root, is_frozen`
- `from torneobd_lib.database import init_db`
