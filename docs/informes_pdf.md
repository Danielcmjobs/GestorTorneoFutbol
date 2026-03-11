# Módulo de Informes PDF — Documentación Técnica

## Índice

1. [Descripción general](#descripción-general)
2. [Arquitectura MVC](#arquitectura-mvc)
3. [Requisitos del sistema](#requisitos-del-sistema)
4. [Instalación y configuración](#instalación-y-configuración)
5. [Estructura de archivos](#estructura-de-archivos)
6. [Flujo de ejecución](#flujo-de-ejecución)
7. [Plantillas JRXML](#plantillas-jrxml)
8. [Configuración de JasperSoft Studio](#configuración-de-jaspersoft-studio)
9. [Solución de problemas](#solución-de-problemas)

---

## Descripción general

El módulo de informes genera PDFs del torneo de fútbol usando
**JasperReports** como motor de renderizado.  La integración se
realiza a través de **pyreportjasper**, un wrapper Python que
ejecuta JasperReports dentro de una JVM embebida (JPype).

**No se usa ReportLab ni JasperStarter CLI.**
Todo se ejecuta en el mismo proceso de Python.

### Informes disponibles

| # | Informe | Plantilla JRXML | Parámetro |
|---|---------|-----------------|-----------|
| 1 | Equipos y Jugadores | `informe_equipos_jugadores.jrxml` | `P_EQUIPO_ID` (Integer, opcional) |
| 2 | Partidos y Resultados | `informe_partidos_resultados.jrxml` | `P_RONDA` (String, opcional) |
| 3 | Clasificación y Eliminatorias | `informe_clasificacion_eliminatorias.jrxml` | `P_RONDA` (String, opcional) |

---

## Arquitectura MVC

```
┌─────────────────────────────────────────────────────────────────────┐
│                        VISTA (View)                                │
│  vista_dialogo_informes.py  — QDialog con combos y botón generar   │
│  Señal: solicitar_informe(tipo: int, parametros: dict)             │
└────────────────────┬────────────────────────────────────────────────┘
                     │ emite señal
                     ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    CONTROLADOR (Controller)                         │
│  controlador_informes.py  — Conecta diálogo ↔ generador            │
│  Hereda ControladorMixin (controllers/base.py)                     │
│  Método: _generar_informe(tipo, parametros)                        │
│  Genera el PDF en _HiloPDF(QThread) + QProgressDialog              │
│  Logging: logger = logging.getLogger(__name__)                     │
└────────────────────┬────────────────────────────────────────────────┘
                     │ _HiloPDF ejecuta GeneradorJasper en hilo
                     ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    MODELO / SERVICIO                                │
│  generador_jasper.py  — Configura y ejecuta pyreportjasper          │
│  repositorio_informes.py — 2 métodos para rellenar combos          │
│    obtener_nombres_equipos() · obtener_rondas_disponibles()        │
└────────────────────┬────────────────────────────────────────────────┘
                     │ pyreportjasper (JPype + JVM)
                     ▼
┌─────────────────────────────────────────────────────────────────────┐
│                  JASPERREPORTS (JVM embebida)                       │
│  .jrxml → compilar → .jasper → rellenar (JDBC SQLite) → PDF       │
└─────────────────────────────────────────────────────────────────────┘
```

### Componentes clave

- **`controllers/base.py`** — Mixin `ControladorMixin` con métodos
  compartidos por todos los subcontroladores: `_selected_row()` y
  `_submit_or_show_error()`.
- **`views/dialogs/vista_dialogo_informes.py`** — Diálogo Qt (QDialog)
  con selección de tipo de informe, filtros y ruta de guardado.
- **`controllers/controlador_informes.py`** — Subcontrolador que
  conecta la señal del diálogo con el generador de informes.
  Ejecuta la generación en `_HiloPDF(QThread)` para no bloquear la UI,
  mostrando un `QProgressDialog` mientras se procesa.
- **`reports/generador_jasper.py`** — Capa de servicio que utiliza
  pyreportjasper para compilar y exportar los informes.
- **`models/repositories/repositorio_informes.py`** — Repositorio
  reducido a 2 métodos (`obtener_nombres_equipos`,
  `obtener_rondas_disponibles`) usados SOLO para rellenar los combos
  del diálogo. Jasper usa JDBC directamente para los datos del informe.

> **Logging**: todos los componentes usan `logging.getLogger(__name__)`.
> Las excepciones se registran con `logger.warning()` / `logger.debug()`
> en lugar de silenciarse con `pass`.

---

## Requisitos del sistema

### Obligatorios

1. **Java (JRE/JDK) 11 o superior**
   - Comprobación: `java -version`
   - Debe estar en el PATH del sistema.

2. **pyreportjasper** (se instala automáticamente con pip)
   ```bash
   pip install pyreportjasper
   ```

3. **Driver JDBC de SQLite**
   - Archivo: `sqlite-jdbc-X.X.X.jar`
   - Ubicación: `reports/jdbc/`
   - Descarga: https://github.com/xerial/sqlite-jdbc/releases

### Opcionales (para diseñar plantillas)

4. **JasperSoft Studio** (IDE para editar archivos .jrxml)
   - Descarga: https://community.jaspersoft.com/download-jaspersoft/community-edition/
   - Ver sección [Configuración de JasperSoft Studio](#configuración-de-jaspersoft-studio).

---

## Instalación y configuración

### 1. Instalar dependencias Python

```bash
pip install -r requirements.txt
```

Esto instala `PySide6` y `pyreportjasper`.

### 2. Verificar Java

```bash
java -version
```

Si no está instalado, descargarlo de https://adoptium.net/

### 3. Driver JDBC SQLite

El archivo `sqlite-jdbc-3.47.2.0.jar` ya está incluido en
`reports/jdbc/`.  Si necesitas actualizarlo:

1. Descarga la última versión de https://github.com/xerial/sqlite-jdbc/releases
2. Copia el `.jar` en la carpeta `reports/jdbc/`.
3. Puedes eliminar el `.jar` anterior.

---

## Estructura de archivos

```
reports/
├── __init__.py                  # Marcador de paquete Python.
├── generador_jasper.py          # Servicio: genera PDFs con pyreportjasper.
├── jdbc/
│   └── sqlite-jdbc-3.47.2.0.jar # Driver JDBC de SQLite para JasperReports.
└── jrxml/
    ├── informe_equipos_jugadores.jrxml
    ├── informe_partidos_resultados.jrxml
    └── informe_clasificacion_eliminatorias.jrxml

controllers/
├── base.py                      # ControladorMixin (métodos compartidos).
└── controlador_informes.py      # Controlador del módulo de informes.

models/repositories/
└── repositorio_informes.py      # 2 métodos: equipos + rondas (combos del diálogo).

views/dialogs/
└── vista_dialogo_informes.py    # Diálogo de configuración de informes.
```

---

## Flujo de ejecución

1. El usuario pulsa **«Informes PDF»** en el menú principal.
2. `ControladorInformes.abrir_dialogo_informes()` consulta la BD
   para obtener equipos y rondas, y abre el diálogo.
3. El usuario selecciona tipo de informe, filtros y ruta destino.
4. Al pulsar **«Generar PDF»**, el diálogo emite la señal
   `solicitar_informe(tipo, parametros)`.
5. `ControladorInformes._generar_informe()` lanza `_HiloPDF(QThread)`
   con los datos seleccionados y muestra un `QProgressDialog`.
6. Dentro del hilo, se instancia `GeneradorJasper` y se llama al
   método correspondiente:
   - Verifica el driver JDBC y la plantilla .jrxml.
   - Configura `PyReportJasper` con la conexión JDBC y parámetros.
   - Llama a `process_report()` (compilar + rellenar + exportar).
7. Al finalizar el hilo, se cierra el diálogo de progreso,
   se verifica que el PDF se haya creado y se notifica al usuario.

### Conexión JDBC a SQLite

pyreportjasper se conecta a la BD del torneo usando:

| Parámetro | Valor |
|-----------|-------|
| driver | `generic` |
| jdbc_url | `jdbc:sqlite:<ruta_bd>` |
| jdbc_driver | `org.sqlite.JDBC` |
| jdbc_dir | `reports/jdbc/` |

La ruta de la BD se obtiene automáticamente de la conexión
`QSqlDatabase` compartida por toda la aplicación.

---

## Plantillas JRXML

### informe_equipos_jugadores.jrxml

- **Parámetro**: `P_EQUIPO_ID` (java.lang.Integer, opcional).
- **Consulta SQL embebida**: JOIN entre `equipos` y `jugadores`.
- **Agrupación**: Por equipo (`GrupoEquipo`).
- **Contenido**: Nombre del equipo, curso, color de camiseta,
  y tabla de jugadores con posición, goles, tarjetas.
- **Estadísticas acumuladas**: Pie de grupo con total de goles,
  tarjetas amarillas, rojas y promedio goles/jugador por equipo.
- **Jugadores destacados**: Indicadores visuales (★) para el
  máximo goleador (fondo verde `#E8F5E9`) y el jugador con más
  tarjetas (fondo rojo `#FFEBEE`) dentro de cada equipo.
- **Logo**: Icono ⚽ en la cabecera de página.

### informe_partidos_resultados.jrxml

- **Parámetro**: `P_RONDA` (java.lang.String, opcional).
- **Consulta SQL embebida**: JOIN entre `partidos`, `equipos` y `arbitros`.
- **Agrupación**: Por ronda (`GrupoRonda`).
- **Contenido**: Fecha, equipos, marcador, árbitro.
  Los partidos pendientes se destacan con fondo amarillo.
- **Estadísticas por ronda**: Pie de grupo con recuento de partidos
  y total de goles por ronda.
- **Resumen global**: Banda de resumen (fondo azul `#E3F2FD`) con:
  total partidos, jugados, pendientes (naranja), total goles y
  promedio goles/partido.
- **Logo**: Icono ⚽ en la cabecera de página.

### informe_clasificacion_eliminatorias.jrxml

- **Parámetro**: `P_RONDA` (java.lang.String, opcional).
- **Consulta SQL embebida**: Sub-selects para calcular victorias,
  goles a favor/en contra y diferencia de goles.
- **Contenido**: Tabla de clasificación ordenada por victorias
  y diferencia de goles.
- **Indicadores visuales**: Fondo verde (`#E8F5E9`) para equipos
  clasificados (sin derrotas), fondo rojo (`#FFEBEE`) para
  eliminados. Columna de estado con ✓/✗.
- **Estadísticas globales**: Banda de resumen (fondo azul `#E3F2FD`)
  con total equipos, goles marcados y promedio goles/equipo.
- **Tabla comparativa de rendimiento**: Sección amarilla (`#FFF8E1`)
  con el equipo con más victorias y criterios de ordenación.
- **Leyenda**: Cuadros de color con significado de verde/rojo.
- **Logo**: Icono ⚽ en la cabecera de página.

---

## Configuración de JasperSoft Studio

JasperSoft Studio es el IDE para crear y editar las plantillas
`.jrxml`.  Estos son los pasos para configurarlo con este proyecto.

### 1. Descargar e instalar

1. Ve a https://community.jaspersoft.com/download-jaspersoft/community-edition/
2. Descarga la versión para tu sistema operativo.
3. Instala siguiendo el asistente.

### 2. Crear un Data Adapter para SQLite

1. Abre JasperSoft Studio.
2. Ve a **Data Adapters** → **Create Data Adapter**.
3. Selecciona **Database JDBC Connection**.
4. Configura:
   - **Name**: `TorneoFutbol SQLite`
   - **JDBC Driver**: `org.sqlite.JDBC`
   - **JDBC URL**: `jdbc:sqlite:C:/Users/<tu_usuario>/AppData/Local/TorneoFutbol/data/torneo.db`
5. En la pestaña **Classpath**, añade el archivo
   `reports/jdbc/sqlite-jdbc-3.47.2.0.jar`.
6. Pulsa **Test** para verificar la conexión.
7. Guarda el Data Adapter.

### 3. Abrir y editar plantillas

1. Ve a **File** → **Open File**.
2. Navega hasta la carpeta `reports/jrxml/` del proyecto.
3. Abre cualquier archivo `.jrxml`.
4. Usa la vista **Design** para editar visualmente.
5. Usa **Preview** para ver el resultado con datos reales.

### 4. Consejos para editar las plantillas

- **Parámetros**: Se definen en la sección `<parameter>` del XML.
  En el editor visual, pestaña **Parameters**.
- **Consulta SQL**: Se define en `<queryString>`.  Para editarla,
  haz clic derecho en la consulta → **Edit Query**.
- **Agrupaciones**: Sección `<group>`.  Permiten agrupar filas
  por equipo, ronda, etc.
- **Estilos condicionales**: Usa `<conditionalStyle>` con
  expresiones como `$F{jugado} == 0` para destacar filas.

### 5. Estructura de la BD (referencia rápida)

```sql
-- Tabla equipos
CREATE TABLE equipos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    curso TEXT,
    color_camiseta TEXT,
    logo TEXT,
    estado TEXT NOT NULL DEFAULT 'BORRADOR' CHECK (estado IN ('BORRADOR', 'VALIDADO')),
    num_jugadores INTEGER DEFAULT 0
);

-- Tabla jugadores
CREATE TABLE jugadores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    fecha_nacimiento TEXT,
    curso TEXT,
    posicion TEXT,
    goles INTEGER DEFAULT 0,
    tarjetas_amarillas INTEGER DEFAULT 0,
    tarjetas_rojas INTEGER DEFAULT 0,
    equipo_id INTEGER REFERENCES equipos(id)
);

-- Tabla arbitros
CREATE TABLE arbitros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    fecha_nacimiento TEXT,
    curso TEXT,
    nivel TEXT,
    observaciones TEXT
);

-- Tabla partidos
CREATE TABLE partidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ronda TEXT NOT NULL,
    fecha_hora TEXT,
    equipo_local_id INTEGER REFERENCES equipos(id),
    equipo_visitante_id INTEGER REFERENCES equipos(id),
    arbitro_id INTEGER REFERENCES arbitros(id),
    goles_local INTEGER DEFAULT 0,
    goles_visitante INTEGER DEFAULT 0,
    jugado INTEGER DEFAULT 0
);
```

---

## Solución de problemas

### Error: "No se encontró el driver JDBC de SQLite"

- Verifica que `reports/jdbc/` contiene un archivo `sqlite-jdbc-*.jar`.
- Descarga desde: https://github.com/xerial/sqlite-jdbc/releases

### Error: "No se encontró la plantilla JRXML"

- Verifica que `reports/jrxml/` contiene los 3 archivos `.jrxml`.

### Error: "Error al generar el informe con JasperReports"

- Verifica que Java está instalado: `java -version`.
- Verifica que Java está en el PATH del sistema.
- Comprueba que la BD existe en la ruta esperada.

### Error: "JVM could not be started"

- pyreportjasper necesita Java para funcionar.
- Si tienes múltiples versiones de Java, asegúrate de que la
  correcta esté en el PATH.
- En Windows, la variable `JAVA_HOME` debe apuntar al JDK.

### El PDF se genera vacío

- Abre la plantilla `.jrxml` en JasperSoft Studio.
- Usa **Preview** con el Data Adapter de SQLite.
- Verifica que la consulta SQL devuelve datos.
- Si usas parámetros (P_EQUIPO_ID, P_RONDA), comprueba que los
  valores son correctos.

### pyreportjasper no se instala

```bash
pip install pyreportjasper
```

Si falla, puede ser un problema con JPype.  Asegúrate de tener:
- Python 3.8 o superior.
- Java JDK (no solo JRE) instalado.
- En Windows: Microsoft Visual C++ Build Tools.
