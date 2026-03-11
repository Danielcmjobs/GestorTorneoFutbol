# Gestor de Torneo de Fútbol

Aplicación de escritorio para la gestión de un torneo de fútbol por eliminatorias: jugadores, árbitros, equipos, partidos y vista resumen del estado del torneo.

Tecnologías principales: **PySide6 (Qt6)** + **SQLite**.

Este repositorio incluye además un componente reutilizable `RelojDigital` (QWidget) y su integración en la pantalla de Partidos.

Documentación incluida en el repositorio:
- **README** (este documento): visión general + ejecución + empaquetado.
- Documentación del componente reloj: `docs/reloj_digital.md`.
- Documentación del módulo de informes PDF: `docs/informes_pdf.md`.
- Instrucciones de entrega: `Aclaracion.txt`.

## 1. Título y descripción breve

**Nombre del proyecto:** Gestor de Torneo de Fútbol

**Qué es:** una aplicación de escritorio desarrollada con PySide6 para administrar un torneo de fútbol.

**Para qué sirve:** permite dar de alta/editar/eliminar jugadores, árbitros, equipos y partidos; aplicar validaciones de negocio; y visualizar el avance de las eliminatorias (octavos, cuartos, semifinales y final).

**Tecnologías usadas:** PySide6 (Qt for Python), QtSql, SQLite.

## 2. Requisitos del sistema

- **Python:** 3.10+ (recomendado 3.12/3.13).
- **Sistema operativo:** Windows (desarrollo y pruebas realizadas en Windows).
- **Librerías / dependencias de ejecución** (ver `requirements.txt`):

  - PySide6 (==6.10.1)
  - SQLite (incluido con Python)
  - pyreportjasper — generación de informes PDF (JasperReports vía JPype)
  - Java (JRE/JDK) 11+ en el PATH (requerido por pyreportjasper)

- **Dependencias de empaquetado** (ver `requirements-dev.txt`):

  - PyInstaller (>=6.3)

### Requisitos de empaquetado (.exe)

Para generar el `.exe` se usa **PyInstaller** (ver sección 8.2).

## 3. Estructura del proyecto

El proyecto está organizado para facilitar la separación de responsabilidades y el mantenimiento:

- **views/**: interfaz gráfica.
  - Contiene pantallas y diálogos.
  - Incluye `.ui` creados con Qt Designer y sus versiones compiladas a Python.
- **controllers/**: lógica de la aplicación.
  - `base.py`: mixin `ControladorMixin` con utilidades comunes (`_selected_row`, `_submit_or_show_error`).
  - Subcontroladores: equipos, participantes, partidos, informes.
  - Gestiona navegación entre pantallas.
  - Responde a eventos de UI (botones/acciones).
  - Aplica validaciones y reglas de negocio antes de guardar.
- **models/**: acceso a datos y lógica de base de datos.
  - Centraliza inicialización de la BD y el esquema.
  - Encapsula configuración de SQLite (claves foráneas, etc.).
  - `schemas/constantes.py`: constantes centralizadas (CURSOS, RONDAS, POSICIONES).
- **data/**: datos persistentes (en desarrollo).
  - Base de datos SQLite (se genera automáticamente).
  - Recursos guardados por el usuario (p. ej. escudos personalizados).
- **resources/**: recursos estáticos.
  - Estilos QSS.
  - Iconos y catálogo de escudos.
- **main.py**: punto de entrada.
  - Arranca la aplicación y carga la UI principal.

Extras:
- **widgets/**: componentes UI reutilizables.
- **reports/**: motor de informes PDF con JasperReports.
  - `generador_jasper.py`: servicio que genera PDFs con pyreportjasper.
  - `jrxml/`: plantillas de informes (3 archivos `.jrxml`).
  - `jdbc/`: driver SQLite JDBC.

## 4. Arquitectura y patrón usado

La aplicación sigue el patrón **MVC (Modelo–Vista–Controlador)**:

- **Vista (views):** presenta la interfaz al usuario (solo UI).
- **Controlador (controllers):** gestiona eventos, navegación y validaciones.
- **Modelo (models):** gestiona el acceso a datos y el esquema.

Beneficios: **mantenibilidad**, **escalabilidad** y facilidad para extender.

## 5. Funcionalidades implementadas

**Participantes (jugadores y árbitros)**
- Alta, edición y eliminación de jugadores.
- Alta, edición y eliminación de árbitros.
- Jugador y árbitro no se mezclan (entidades separadas).
- Un jugador solo puede pertenecer a un equipo.

**Equipos**
- Crear, editar y eliminar equipos.
- Gestión de jugadores por equipo.
- Máximo 9 jugadores por equipo.
- Solo un portero por equipo.
- Validación de equipo completo antes de competir.
- Escudo/logo por equipo en formato **SVG** (catálogo y subida de personalizados).

**Partidos**
- Crear, editar y eliminar partidos.
- Selección de equipos enfrentados (local/visitante) y árbitro asignado.
- Control de partido jugado/pendiente y validaciones sobre el resultado.
- Un árbitro no puede arbitrar dos partidos el mismo día.

**Resumen del torneo**
- Vista general del torneo con eliminatorias (octavos, cuartos, semifinales, final).
- Indicadores visuales de estado (partidos jugados/pendientes).

**Informes en PDF (JasperReports)**
- Diálogo de informes con selección de tipo, filtros opcionales y ruta de guardado.
- 3 informes: Equipos y Jugadores, Partidos y Resultados, Clasificación y Eliminatorias.
- Generación en hilo secundario (QThread) con barra de progreso, sin bloquear la UI.
- Motor: pyreportjasper (JasperReports vía JPype), con driver JDBC SQLite.
- Parámetros opcionales: `P_EQUIPO_ID` (Integer), `P_RONDA` (String: Octavos/Cuartos/Semis/Final).

## 5.1 Seguridad y calidad del código

- **Prevención de SQL injection**: todas las consultas usan parámetros vinculados (`?`/`:param`), validación de tablas por whitelist y `QSqlDriver.formatValue()`. No se interpolan valores directamente en SQL.
- **Logging centralizado**: `logging.basicConfig()` en `main.py` con formato `%(asctime)s [%(levelname)s] %(name)s: %(message)s`. Todos los bloques `except` registran la excepción en lugar de silenciarla.
- **Constantes centralizadas**: `CURSOS`, `RONDAS` y `POSICIONES` definidas una sola vez en `models/schemas/constantes.py` e importadas donde se necesitan.
- **Mixin de controladores**: `controllers/base.py` (`ControladorMixin`) evita duplicación de métodos comunes entre subcontroladores.
- **Compatibilidad PyInstaller**: las rutas de recursos usan `torneobd_lib.paths.resource_root()` en lugar de `Path(__file__).parents[N]`, garantizando funcionamiento en modo `--onefile`.

## 6. Validaciones de negocio

Validaciones destacadas para evitar datos incoherentes y demostrar lógica real más allá del CRUD:

- Un jugador no puede estar en dos equipos.
- Un equipo no puede tener más de 9 jugadores.
- Un equipo no puede tener más de un portero.
- Un árbitro no puede arbitrar dos partidos el mismo día.
- No se puede crear/editar un partido con equipos incompletos.
- Validaciones de coherencia en partidos: equipos distintos, marcador válido para declarar ganador, etc.
- Validación de fechas para mantener coherencia entre rondas.

## 7. Base de datos

- **Motor:** SQLite.
- **Tablas principales:** equipos, jugadores, arbitros, partidos.
- **Integridad referencial:** se activa `foreign_keys` al abrir la conexión.

## 8. Cómo ejecutar el proyecto

### 8.0 Preparación del entorno (Windows)

Recomendado: usar un entorno virtual.

1) Crear venv (solo una vez):
- `python -m venv .venv`

2) Activar venv:
- `.\.venv\Scripts\activate`

3) Instalar dependencias:
- `pip install -r requirements.txt`

4) Instalar la librería local (requisito del proyecto):
- `pip install -e ./libs/torneobd_lib`

### 8.1 Ejecutar en desarrollo

Ejecutar la aplicación:
- `python main.py`

Cambio de idioma (internacionalización):
- En la barra de menú hay un menú **Idioma** para cambiar entre Español e Inglés.
- Las traducciones se cargan con `QTranslator` desde `resources/i18n/torneo_en.qm`.

Base de datos en desarrollo:
- Se crea (si no existe) en `data/torneo.db` dentro del proyecto.

Comprobación rápida (opcional) de que el arranque no rompe por import/errores de sintaxis:
- `python -m py_compile main.py`

### 8.1.1 Compilar interfaces (.ui) si se modifican en Qt Designer

Regla: los archivos en `views/ui_compiled/` NO se editan a mano; se regeneran con `pyside6-uic`.

Ejemplo (ventana principal):
- `pyside6-uic views/ui/MainWindowFutbol.ui -o views/ui_compiled/MainWindowFutbol_ui.py`

Ejemplo (diálogo):
- `pyside6-uic views/ui/dialog_partido.ui -o views/ui_compiled/dialog_partido_ui.py`

### 8.1.2 Demo standalone del reloj (evidencia de reutilización)

Ejecutar solo el componente:
- `python demo_reloj.py --modo reloj`

Temporizador de 10 minutos con autostart:
- `python demo_reloj.py --modo temporizador --minutos 10 --autostart`

## 8.2 Cómo generar el .exe (PyInstaller onefile)

Requisitos (solo para empaquetar):
- `pip install -r requirements.txt`
- `pip install -r requirements-dev.txt`

Build (Windows):
- Ejecutar `build_onefile.bat`

Build del componente (Windows, ejecutable separado):
- Ejecutar `build_reloj_onefile.bat`

Salida:
- El ejecutable queda en `dist/TorneoFutbol.exe`
- El ejecutable del componente queda en `dist/RelojDigital.exe`

Notas importantes (para que el .exe arranque siempre):
- Los recursos (QSS, iconos, escudos catálogo) se empaquetan dentro del .exe.
- La base de datos NO se guarda dentro del .exe: en modo empaquetado se crea en `%LOCALAPPDATA%\TorneoFutbol\data\torneo.db`.
- Los SVG personalizados que el usuario suba se guardan en `%LOCALAPPDATA%\TorneoFutbol\data\escudos_custom\`.

Importante: la BD **empieza vacía**. Si has estado probando con `python main.py`, esos datos estarán en `data/torneo.db` (desarrollo), pero el `.exe` usa **otra** BD distinta en `%LOCALAPPDATA%`.

En el `.exe`, si detecta la BD vacía en el primer arranque, **genera automáticamente una demo**:
- 16 equipos completos (VALIDADO) con 9 jugadores cada uno.
- 1 equipo incompleto (BORRADOR) con 8 jugadores.
- 9 árbitros.

Para desactivar el autoseed (si quieres empezar 100% vacío): define la variable de entorno `TORNEO_NO_DEMO=1` antes de abrir el `.exe`.

### 8.2.0 Verificación del ejecutable (checklist “doble clic o muere”)

1) Generar el `.exe`:
- Ejecutar `build_onefile.bat`.

2) Primera ejecución desde consola (para capturar errores si los hubiera):
- PowerShell en la raíz del proyecto:
  - `./dist/TorneoFutbol.exe`

3) Verificar que crea datos persistentes:
- Debe existir `%LOCALAPPDATA%\TorneoFutbol\data\torneo.db` después de abrir la app.
- Si se sube un escudo SVG personalizado, debe quedar en `%LOCALAPPDATA%\TorneoFutbol\data\escudos_custom\`.

4) Verificar “doble clic”:
- Cerrar la app.
- Abrir `dist/` en el Explorador y ejecutar `TorneoFutbol.exe` con doble clic.

### 8.2.1 Troubleshooting del .exe (lo típico que rompe el “doble clic”)

- Si el `.exe` no abre:
  - Prueba a ejecutarlo desde una consola para ver el error (PowerShell):
    - `./dist/TorneoFutbol.exe`
  - Si es un problema de permisos/antivirus, mueve `dist/` a una carpeta sin restricciones (p.ej. Escritorio).

- Si falla la base de datos:
  - Comprueba que existe la carpeta `%LOCALAPPDATA%\TorneoFutbol\data\`.
  - Borra `torneo.db` si necesitas “resetear” la BD y vuelve a abrir el programa.

- Si el `.exe` abre, pero se cierra al entrar en una pantalla concreta:
  - Ejecutarlo desde PowerShell suele mostrar la traza del error.
  - En desarrollo, intentar reproducir con `python main.py` para depurar con más información.

- Si no aparecen estilos (QSS) o recursos:
  - Asegura que el build se hizo con `TorneoFutbol.spec` y que `resources/` existe en el proyecto.

### 8.2.2 Cargar datos de demo en la BD del .exe (opcional)

Si quieres que el `.exe` tenga datos para la demo (equipos/jugadores/árbitros), puedes rellenar la BD persistente de `%LOCALAPPDATA%`:

- 1 comando (recomendado): inserta 16 equipos completos (9 jugadores), 1 equipo incompleto (8 jugadores) y deja 9 árbitros en total:
  - `python tools/seed_demo_data.py --localappdata`

Alternativa rápida: copiar `data/torneo.db` (desarrollo) a `%LOCALAPPDATA%\TorneoFutbol\data\torneo.db` con la app cerrada.

## 8.3 Componente reutilizable: RelojDigital

Este proyecto incluye un componente visual reutilizable `RelojDigital` (QWidget) con 3 modos: **reloj**, **cronómetro** y **temporizador**.

Evidencias de reutilización:
- Demo standalone: ejecutar `python demo_reloj.py --modo temporizador --minutos 10 --autostart`
- Integración en la app: el reloj está visible en la pantalla **Partidos** y se controla con botones (Duración/Iniciar/Pausar/Reset).

Documentación corta del componente: ver `docs/reloj_digital.md`.

## 9. Autor y asignatura

- **Autor:** Daniel del Campo
- **Asignatura:** Desarrollo de Interfaces (DI)
- **Curso:** 2º DAM

## 10. Alcance del proyecto

Este documento define el alcance exacto del proyecto. Cualquier funcionalidad no descrita aquí se considera fuera del alcance.

## 11. Checklist de entrega (resumen)

- Ejecutar en desarrollo: `python main.py`
- Ejecutar demo del reloj: `python demo_reloj.py --modo reloj`
- Integración del reloj: visible en pantalla **Partidos**
- Generar exe: `build_onefile.bat` → `dist/TorneoFutbol.exe`
- Verificar exe (desde consola + doble clic) y creación de BD en `%LOCALAPPDATA%\TorneoFutbol\data\torneo.db`
- **Informes PDF**: abrir el diálogo de informes desde el menú y generar al menos un PDF
- **Carpeta `reports/`**: incluida con plantillas `.jrxml`, generador y driver JDBC
  - `reports/jrxml/informe_equipos_jugadores.jrxml`
  - `reports/jrxml/informe_partidos_resultados.jrxml`
  - `reports/jrxml/informe_clasificacion_eliminatorias.jrxml`
  - `reports/jdbc/sqlite-jdbc-3.47.2.0.jar`
  - `reports/generador_jasper.py`
- **`Aclaracion.txt`**: instrucciones de entrega y uso del ejecutable
