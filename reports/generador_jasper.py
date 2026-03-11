# ──────────────────────────────────────────────────────────────────────
# generador_jasper.py
# ──────────────────────────────────────────────────────────────────────
# Capa de SERVICIO / MODELO (MVC) para generar informes PDF usando
# el motor de JasperReports invocado desde Python mediante la
# librería pyreportjasper (wrapper sobre JPype + JasperReports).
#
# Este módulo NO usa ReportLab ni JasperStarter CLI.
# La generación de PDFs se realiza directamente a través de la API
# de pyreportjasper, que arranca una JVM embebida con JPype y ejecuta
# JasperReports en el mismo proceso de Python.
#
# Requisitos del sistema:
#   • Java (JRE/JDK) instalado y accesible en el PATH.
#   • pyreportjasper instalado (pip install pyreportjasper).
#   • Driver JDBC SQLite (sqlite-jdbc-X.X.X.jar) en reports/jdbc/.
#
# Flujo de ejecución:
#   1. Se recibe el tipo de informe, los parámetros y la ruta destino.
#   2. Se localiza la plantilla .jrxml correspondiente.
#   3. Se configura PyReportJasper con la conexión JDBC y los parámetros.
#   4. Se invoca process_report() que compila, rellena y exporta a PDF.
#   5. Se verifica que el PDF se haya generado correctamente.
#
# Informes disponibles:
#   • Equipos y Jugadores  (informe_equipos_jugadores.jrxml)
#   • Partidos y Resultados (informe_partidos_resultados.jrxml)
#   • Clasificación y Eliminatorias (informe_clasificacion_eliminatorias.jrxml)
# ──────────────────────────────────────────────────────────────────────

from __future__ import annotations

import os
import glob
from pathlib import Path

from pyreportjasper import PyReportJasper


class GeneradorJasper:
    """Genera informes PDF usando pyreportjasper (JasperReports vía JPype).

    pyreportjasper se encarga de:
      1. Arrancar una JVM embebida (JPype) con las librerías de JasperReports.
      2. Compilar la plantilla .jrxml a .jasper (automáticamente).
      3. Rellenar el informe con los datos de la BD (vía JDBC SQLite).
      4. Exportar el resultado a PDF en la ruta indicada.

    Parámetros del constructor:
        db_path     – ruta absoluta a la base de datos SQLite (torneo.db).
        reports_dir – directorio raíz de reports/ (contiene jrxml/, jdbc/).
        jdbc_dir    – (opcional) ruta al directorio con el driver JDBC SQLite.
                      Por defecto: reports/jdbc/
    """

    def __init__(
        self,
        db_path: str | Path,
        reports_dir: str | Path,
        jdbc_dir: str | Path | None = None,
    ) -> None:
        # Ruta absoluta a la base de datos SQLite del torneo.
        self.db_path = Path(db_path)

        # Directorio raíz de reports/ donde están los .jrxml.
        self.reports_dir = Path(reports_dir)

        # Directorio con el driver JDBC de SQLite (.jar).
        # Por defecto se busca dentro de reports/jdbc/.
        self.jdbc_dir = Path(jdbc_dir) if jdbc_dir else self.reports_dir / "jdbc"

        # Directorio donde están las plantillas .jrxml.
        self.jrxml_dir = self.reports_dir / "jrxml"

    # ─────────────────────────────────────────────────────────────────
    # Localización de recursos
    # ─────────────────────────────────────────────────────────────────

    def _verificar_jdbc(self) -> str:
        """Verifica que exista al menos un driver JDBC SQLite en reports/jdbc/.

        Busca cualquier archivo sqlite-jdbc*.jar dentro de la carpeta.
        Si no encuentra ninguno, prueba con cualquier .jar disponible.

        Retorna:
            Ruta absoluta al directorio que contiene el .jar (para jdbc_dir).

        Lanza:
            FileNotFoundError si no se encuentra ningún driver JDBC.
        """
        # Buscamos cualquier JAR que contenga 'sqlite' en su nombre.
        patron = str(self.jdbc_dir / "sqlite-jdbc*.jar")
        jars = glob.glob(patron)

        if not jars:
            # Búsqueda genérica: cualquier .jar en la carpeta.
            patron_generico = str(self.jdbc_dir / "*.jar")
            jars = glob.glob(patron_generico)

        if not jars:
            raise FileNotFoundError(
                "No se encontró el driver JDBC de SQLite.\n\n"
                "Descarga sqlite-jdbc-X.X.X.jar desde:\n"
                "  https://github.com/xerial/sqlite-jdbc/releases\n\n"
                "Y colócalo en la carpeta:\n"
                f"  {self.jdbc_dir}"
            )

        # Retornamos la ruta al directorio (pyreportjasper usa jdbc_dir,
        # no la ruta al .jar individual).
        return str(self.jdbc_dir)

    def _obtener_jrxml(self, nombre_informe: str) -> str:
        """Localiza la plantilla .jrxml para el informe solicitado.

        Parámetros:
            nombre_informe – nombre base del archivo sin extensión.
                             Ejemplo: 'informe_equipos_jugadores'

        Retorna:
            Ruta absoluta al archivo .jrxml.

        Lanza:
            FileNotFoundError si la plantilla no existe.
        """
        ruta = self.jrxml_dir / f"{nombre_informe}.jrxml"
        if not ruta.exists():
            raise FileNotFoundError(
                f"No se encontró la plantilla JRXML:\n"
                f"  {ruta}\n\n"
                "Verifica que los archivos .jrxml estén en la carpeta:\n"
                f"  {self.jrxml_dir}"
            )
        return str(ruta)

    # ─────────────────────────────────────────────────────────────────
    # Ejecución de pyreportjasper
    # ─────────────────────────────────────────────────────────────────

    def _ejecutar_pyreportjasper(
        self,
        nombre_informe: str,
        ruta_salida_pdf: str,
        parametros: dict | None = None,
    ) -> str:
        """Ejecuta pyreportjasper para compilar y exportar un informe a PDF.

        Este es el método central que:
          1. Verifica la existencia del driver JDBC y la plantilla .jrxml.
          2. Configura PyReportJasper con la conexión JDBC SQLite.
          3. Llama a process_report() para compilar, rellenar y exportar.
          4. Verifica que el PDF se generó correctamente.

        Parámetros:
            nombre_informe  – nombre base de la plantilla (sin extensión).
            ruta_salida_pdf – ruta absoluta donde se guardará el PDF.
            parametros      – dict de parámetros para JasperReports.
                              Los valores int se pasan con tipo Java explícito:
                                {"P_EQUIPO_ID": {"value": 3, "type": "java.lang.Integer"}}
                              Los valores str se pasan directamente:
                                {"P_RONDA": "Cuartos"}

        Retorna:
            Ruta del PDF generado.

        Lanza:
            FileNotFoundError – si falta el driver JDBC o la plantilla .jrxml.
            RuntimeError      – si pyreportjasper devuelve un error.
        """
        # ── 1. Verificar recursos necesarios ──
        jdbc_dir_path = self._verificar_jdbc()
        jrxml_path = self._obtener_jrxml(nombre_informe)

        # ── 2. Preparar la ruta de salida ──
        # Nos aseguramos de que el directorio destino exista.
        directorio_salida = os.path.dirname(ruta_salida_pdf)
        if directorio_salida:
            os.makedirs(directorio_salida, exist_ok=True)

        # pyreportjasper añade la extensión .pdf automáticamente,
        # así que pasamos la ruta SIN extensión.
        ruta_sin_extension = ruta_salida_pdf
        if ruta_sin_extension.lower().endswith(".pdf"):
            ruta_sin_extension = ruta_sin_extension[:-4]

        # ── 3. Configurar la conexión JDBC para SQLite ──
        # pyreportjasper mapea estas claves internamente:
        #   'driver'      → config.dbType  (tipo de BD)
        #   'jdbc_url'    → config.dbUrl   (URL JDBC completa)
        #   'jdbc_driver' → config.dbDriver (clase Java del driver)
        #   'jdbc_dir'    → config.jdbcDir  (carpeta con el .jar)
        conexion_jdbc = {
            "driver": "generic",                       # Tipo genérico (JDBC directo).
            "jdbc_url": f"jdbc:sqlite:{self.db_path}", # URL JDBC de SQLite.
            "jdbc_driver": "org.sqlite.JDBC",          # Clase del driver JDBC.
            "jdbc_dir": jdbc_dir_path,                 # Carpeta con sqlite-jdbc.jar.
        }

        # ── 4. Preparar los parámetros del informe ──
        # Si no hay parámetros, pasamos un dict vacío.
        params = parametros if parametros else {}

        # ── 5. Instanciar y configurar PyReportJasper ──
        try:
            jasper = PyReportJasper()
            jasper.config(
                input_file=jrxml_path,             # Plantilla .jrxml de entrada.
                output_file=ruta_sin_extension,    # Ruta de salida (sin extensión).
                output_formats=["pdf"],            # Formato de exportación: PDF.
                db_connection=conexion_jdbc,        # Conexión JDBC a SQLite.
                parameters=params,                 # Parámetros del informe.
                locale="es_ES",                    # Locale en español.
            )

            # ── 6. Procesar el informe ──
            # process_report() hace todo el trabajo:
            #   a) Compila el .jrxml a .jasper (si es necesario).
            #   b) Rellena el informe conectando a la BD vía JDBC.
            #   c) Exporta el resultado a PDF.
            jasper.process_report()

        except NameError as e:
            # pyreportjasper usa NameError para sus errores internos.
            raise RuntimeError(
                f"Error al generar el informe con JasperReports:\n{e}"
            ) from e
        except Exception as e:
            raise RuntimeError(
                f"Error inesperado al generar el informe:\n{e}"
            ) from e

        # ── 7. Verificar que el PDF se creó correctamente ──
        pdf_final = ruta_salida_pdf
        if not pdf_final.lower().endswith(".pdf"):
            pdf_final += ".pdf"

        if not os.path.exists(pdf_final):
            raise RuntimeError(
                f"JasperReports finalizó sin errores, pero el PDF no se encontró:\n"
                f"  {pdf_final}\n\n"
                "Verifica los permisos de escritura en el directorio destino."
            )

        return pdf_final

    # =================================================================
    # ══ MÉTODOS PÚBLICOS: Un método por cada informe ════════════════
    # =================================================================

    def generar_equipos_jugadores(
        self, filepath: str, equipo_id: int | None = None
    ) -> str:
        """Genera el PDF del informe «Equipos y Jugadores» usando Jasper.

        Utiliza la plantilla informe_equipos_jugadores.jrxml.
        El parámetro P_EQUIPO_ID se pasa a JasperReports para filtrar
        por un equipo específico; si es None se muestran todos los equipos.

        Parámetros:
            filepath  – ruta completa donde guardar el PDF resultante.
            equipo_id – (opcional) ID del equipo a filtrar. None = todos.

        Retorna:
            Ruta del PDF generado.
        """
        params: dict = {}
        if equipo_id is not None:
            # P_EQUIPO_ID es un Integer en el .jrxml, así que usamos
            # el formato con tipo Java explícito para que JPype lo
            # convierta correctamente a java.lang.Integer.
            params["P_EQUIPO_ID"] = {
                "value": int(equipo_id),
                "type": "java.lang.Integer",
            }

        return self._ejecutar_pyreportjasper(
            nombre_informe="informe_equipos_jugadores",
            ruta_salida_pdf=filepath,
            parametros=params if params else None,
        )

    def generar_partidos_resultados(
        self, filepath: str, ronda: str | None = None
    ) -> str:
        """Genera el PDF del informe «Partidos y Resultados» usando Jasper.

        Utiliza la plantilla informe_partidos_resultados.jrxml.
        El parámetro P_RONDA se pasa a JasperReports para filtrar
        por una ronda específica ("Octavos", "Cuartos", etc.).

        Parámetros:
            filepath – ruta completa donde guardar el PDF resultante.
            ronda    – (opcional) ronda a filtrar. None = todas.

        Retorna:
            Ruta del PDF generado.
        """
        params: dict = {}
        if ronda is not None and ronda.strip():
            # P_RONDA es un String en el .jrxml, se pasa directamente.
            params["P_RONDA"] = ronda

        return self._ejecutar_pyreportjasper(
            nombre_informe="informe_partidos_resultados",
            ruta_salida_pdf=filepath,
            parametros=params if params else None,
        )

    def generar_clasificacion_eliminatorias(
        self, filepath: str, ronda: str | None = None
    ) -> str:
        """Genera el PDF del informe «Clasificación y Eliminatorias» usando Jasper.

        Utiliza la plantilla informe_clasificacion_eliminatorias.jrxml.
        El parámetro P_RONDA se pasa a JasperReports para filtrar
        por una ronda específica; si es None se muestran todas las rondas.

        Parámetros:
            filepath – ruta completa donde guardar el PDF resultante.
            ronda    – (opcional) ronda a filtrar. None = todas.

        Retorna:
            Ruta del PDF generado.
        """
        params: dict = {}
        if ronda is not None and ronda.strip():
            # P_RONDA es un String en el .jrxml, se pasa directamente.
            params["P_RONDA"] = ronda

        return self._ejecutar_pyreportjasper(
            nombre_informe="informe_clasificacion_eliminatorias",
            ruta_salida_pdf=filepath,
            parametros=params if params else None,
        )
