# ──────────────────────────────────────────────────────────────────────
# controlador_informes.py
# ──────────────────────────────────────────────────────────────────────
# Capa de CONTROLADOR (MVC) para la generación de informes PDF.
#
# Este subcontrolador sigue el mismo patrón que los demás
# (ControladorEquipos, ControladorParticipantes, ControladorPartidos):
#
#   • Recibe la vista (ventana principal) y la BD.
#   • Gestiona un diálogo de informes (DialogInformesView).
#   • Conecta la señal del diálogo con la lógica de generación.
#   • Delega la generación del PDF al motor de JasperReports
#     (mediante pyreportjasper, wrapper Python de JasperReports).
#
# Flujo completo:
#   1. El usuario pulsa «Informes» en el menú/toolbar.
#   2. El controlador principal llama a abrir_dialogo_informes().
#   3. Se abre el diálogo con los combos rellenos desde la BD.
#   4. El usuario configura tipo + parámetros + ruta.
#   5. Al pulsar «Generar PDF», el diálogo emite solicitar_informe.
#   6. Este controlador recoge la señal, llama a GeneradorJasper y
#      notifica éxito o error al diálogo.
#
# NOTA: NO se usa ReportLab.  La generación de PDFs se hace
# exclusivamente con JasperReports vía pyreportjasper (JPype).
# ──────────────────────────────────────────────────────────────────────

from __future__ import annotations

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

from PySide6.QtCore import QThread, Qt, Signal
from PySide6.QtGui import QCursor
from PySide6.QtSql import QSqlDatabase
from PySide6.QtWidgets import QProgressDialog

# Repositorio de datos (capa de modelo/BD).
# Se usa SOLO para rellenar los combos del diálogo con datos frescos,
# NO para generar el PDF (eso lo hace Jasper directamente con JDBC).
from models.repositories.repositorio_informes import RepositorioInformes

# Generador de PDFs basado en pyreportjasper (capa de servicio).
from reports.generador_jasper import GeneradorJasper

# Vista del diálogo de informes + constantes de tipo.
from views.dialogs.vista_dialogo_informes import (
    INFORME_CLASIFICACION_ELIMINATORIAS,
    INFORME_EQUIPOS_JUGADORES,
    INFORME_PARTIDOS_RESULTADOS,
    DialogInformesView,
)


# ─────────────────────────────────────────────────────────────────────
# Hilo secundario para la generación de PDFs
# ─────────────────────────────────────────────────────────────────────

class _HiloPDF(QThread):
    """Ejecuta la generación del PDF en un hilo secundario.

    Evita bloquear la interfaz de usuario mientras pyreportjasper
    arranca la JVM y procesa el informe (puede tardar 5-15 s).

    Señales:
        exito(str)  – emitida con la ruta del PDF generado.
        error(str)  – emitida con el mensaje descriptivo del error.
    """

    exito = Signal(str)
    error = Signal(str)

    def __init__(
        self,
        gen: GeneradorJasper,
        tipo: int,
        parametros: dict,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._gen = gen
        self._tipo = tipo
        self._params = parametros

    def run(self) -> None:  # noqa: D401
        """Punto de entrada del hilo — genera el PDF."""
        filepath = self._params.get("filepath", "")
        try:
            if self._tipo == INFORME_EQUIPOS_JUGADORES:
                equipo_id = self._params.get("equipo_id")
                self._gen.generar_equipos_jugadores(
                    filepath, equipo_id=equipo_id,
                )

            elif self._tipo == INFORME_PARTIDOS_RESULTADOS:
                ronda = self._params.get("ronda")
                self._gen.generar_partidos_resultados(
                    filepath, ronda=ronda,
                )

            elif self._tipo == INFORME_CLASIFICACION_ELIMINATORIAS:
                ronda = self._params.get("ronda")
                self._gen.generar_clasificacion_eliminatorias(
                    filepath, ronda=ronda,
                )

            else:
                self.error.emit("Tipo de informe no reconocido.")
                return

            self.exito.emit(filepath)

        except FileNotFoundError as e:
            self.error.emit(str(e))
        except Exception as e:
            self.error.emit(f"Error al generar el informe:\n{e}")


class ControladorInformes:
    """Subcontrolador responsable del módulo de informes PDF.

    Se instancia desde el controlador principal (MainWindowController)
    y se invoca mediante abrir_dialogo_informes().

    La generación de PDFs se delega a GeneradorJasper, que utiliza
    pyreportjasper (wrapper Python de JasperReports vía JPype).
    """

    def __init__(
        self, *, view, db: QSqlDatabase, resource_dir: Path
    ) -> None:
        """
        Parámetros:
            view         – referencia a MainWindowView (padre del diálogo).
            db           – conexión QSqlDatabase compartida.
            resource_dir – directorio raíz de recursos (para buscar el logo).
        """
        self.view = view
        self.db = db
        self.resource_dir = resource_dir

        # Instanciamos el repositorio de datos.
        # Se usa para rellenar los combos del diálogo (nombres de equipos,
        # rondas disponibles), NO para la generación del PDF.
        self.repo = RepositorioInformes(db)

        # Referencia al diálogo activo (None si no está abierto).
        self._dialog: DialogInformesView | None = None

        # Referencia al hilo de generación (evita garbage collection).
        self._hilo: _HiloPDF | None = None

        # Obtenemos la ruta de la base de datos SQLite desde la conexión Qt.
        # Esto es necesario para pasársela a pyreportjasper como JDBC URL.
        self._db_path = db.databaseName()

        # Directorio raíz de reports/ (contiene jrxml/, jdbc/).
        self._reports_dir = resource_dir / "reports"

    # ─────────────────────────────────────────────────────────────────
    # Apertura del diálogo
    # ─────────────────────────────────────────────────────────────────

    def abrir_dialogo_informes(self) -> None:
        """Abre el diálogo de informes con los datos actualizados de la BD.

        Se consultan equipos y rondas disponibles para rellenar los combos
        de filtro cada vez que se abre (por si han cambiado).
        """
        # Obtenemos los datos frescos para los combos.
        equipos = self.repo.obtener_nombres_equipos()
        rondas = self.repo.obtener_rondas_disponibles()

        # Creamos el diálogo modal.
        self._dialog = DialogInformesView(
            parent=self.view,
            equipos=equipos,
            rondas=rondas,
        )

        # Conectamos la señal: cuando el usuario pulse «Generar PDF»,
        # se ejecuta nuestro método _generar_informe.
        self._dialog.solicitar_informe.connect(self._generar_informe)

        # Mostramos el diálogo (bloqueante hasta que se cierre).
        self._dialog.exec()

    # ─────────────────────────────────────────────────────────────────
    # Generación del informe
    # ─────────────────────────────────────────────────────────────────

    def _generar_informe(self, tipo: int, parametros: dict) -> None:
        """Lanza la generación del PDF en un hilo secundario.

        Se muestra un QProgressDialog modal mientras el hilo trabaja,
        evitando que la interfaz se congele durante los 5-15 s que
        tarda pyreportjasper en arrancar la JVM y exportar el PDF.

        Parámetros (recibidos de la señal del diálogo):
            tipo       – constante INFORME_* que identifica el informe.
            parametros – dict con filepath y filtros opcionales.
        """
        filepath = parametros.get("filepath", "")
        if not filepath:
            return

        # Nos aseguramos de que el directorio destino existe.
        try:
            os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        except Exception:
            logger.warning("No se pudo crear directorio destino para el informe", exc_info=True)

        # Instanciamos el generador basado en Jasper.
        gen = GeneradorJasper(
            db_path=self._db_path,
            reports_dir=self._reports_dir,
        )

        # ── Diálogo de progreso (modal, indeterminado) ──
        parent_widget = self._dialog or self.view
        progress = QProgressDialog(
            "Generando informe PDF…\nEsto puede tardar unos segundos.",
            None,   # Sin botón de cancelar.
            0, 0,   # Rango 0-0 = barra indeterminada.
            parent_widget,
        )
        progress.setWindowTitle("Generando informe")
        progress.setWindowModality(Qt.WindowModal)
        progress.setCancelButton(None)
        progress.setMinimumDuration(0)
        self._progress = progress  # Evitar garbage collection.
        progress.show()

        # ── Hilo secundario ──
        self._hilo = _HiloPDF(gen, tipo, parametros)
        self._hilo.exito.connect(
            lambda path: self._on_pdf_listo(path)
        )
        self._hilo.error.connect(
            lambda msg: self._on_pdf_error(msg)
        )
        self._hilo.start()

    # ─────────────────────────────────────────────────────────────────
    # Callbacks del hilo de generación
    # ─────────────────────────────────────────────────────────────────

    def _on_pdf_listo(self, filepath: str) -> None:
        """Llamado cuando el hilo termina con éxito."""
        self._cerrar_progreso()
        if self._dialog:
            self._dialog.mostrar_exito(filepath)

    def _on_pdf_error(self, mensaje: str) -> None:
        """Llamado cuando el hilo termina con error."""
        self._cerrar_progreso()
        if self._dialog:
            self._dialog.mostrar_error(mensaje)

    def _cerrar_progreso(self) -> None:
        """Cierra el diálogo de progreso y libera el hilo."""
        if hasattr(self, "_progress") and self._progress:
            self._progress.close()
            self._progress = None
        self._hilo = None
