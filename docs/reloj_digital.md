# Componente `RelojDigital` (PySide6)

## Qué es
`RelojDigital` es un componente visual reutilizable (un `QWidget`) para mostrar y gestionar tiempo de forma autónoma.

Características clave:
- Es **independiente**: no depende de la BD, controladores ni vistas del gestor del torneo.
- Es **reutilizable**: se puede instanciar en cualquier UI de PySide6.
- Se **autogestiona** internamente (usa `QTimer`), no necesita “lógica externa” para actualizarse.

## Modos
El widget soporta estos modos:
- **Reloj** (`"reloj"`): muestra la hora actual `HH:mm:ss`.
- **Cronómetro** (`"cronometro"`): cuenta hacia arriba desde 00:00 (formato `MM:SS` o `HH:MM:SS`).
- **Temporizador** (`"temporizador"`): cuenta atrás desde una duración configurada.
  - Si no hay duración configurada, muestra `--:--`.
  - Al llegar a 0 desde un valor >0 emite la señal `finished()`.

## API pública
Métodos:
- `set_mode(mode: str) -> None`
- `set_duration(seconds: int) -> None` (solo aplica al modo temporizador)
- `start() -> None`
- `pause() -> None`
- `reset() -> None`

Señales:
- `tick(str)` — emite el texto que se muestra (útil para sincronizar UI externa si se quiere).
- `finished()` — se emite cuando el temporizador llega a 0.

## Evidencia de reutilización
### 1) Demo standalone
Se puede ejecutar el componente de forma aislada:
- Opción A (script): `python demo_reloj.py --modo temporizador --minutos 10 --autostart`
- Opción B (módulo): `python -m widgets.reloj_digital`
- Opción C (archivo): `python widgets/reloj_digital.py`

### 2) Integración en el gestor (Pantalla Partidos)
El reloj está integrado en la pantalla de Partidos:
- Se crea en runtime y se muestra en la página de Partidos.
- Se controla desde botones de la interfaz: **Duración…**, **Iniciar**, **Pausar**, **Reset**.
- Al terminar el temporizador se muestra un aviso.

Archivos implicados:
- Integración UI runtime: `views/vista_ventana_principal.py`
- Cableado de botones/acciones: `controllers/controlador_partidos.py`

## Archivos a entregar (mínimo)
- `widgets/reloj_digital.py`
- `widgets/ui_compiled/reloj_digital_ui.py` (y opcionalmente `widgets/ui/reloj_digital.ui`)
- Integración en Partidos (vista + controlador)
- Esta documentación (o sección equivalente en el README)
