# ──────────────────────────────────────────────────────────────────────
# vista_dialogo_informes.py
# ──────────────────────────────────────────────────────────────────────
# Capa de VISTA (MVC) del diálogo de informes.
#
# Esta es una ventana independiente (QDialog) que permite al usuario:
#
#   1. Seleccionar el tipo de informe (combo desplegable):
#      • Equipos y Jugadores
#      • Partidos y Resultados
#      • Clasificación y Eliminatorias
#
#   2. Configurar parámetros opcionales según el informe:
#      • Filtrar por equipo (informe 1).
#      • Filtrar por ronda/eliminatoria (informes 2 y 3).
#
#   3. Elegir la ruta de almacenamiento (QFileDialog para guardar).
#
#   4. Pulsar «Generar PDF» para crear el documento.
#
# La vista NO accede a la BD ni genera PDFs.  Solo recoge la
# configuración del usuario y emite una señal (solicitar_informe)
# que el controlador escucha para ejecutar la acción.
#
# Estilo visual coherente con la aplicación principal gracias a los
# objectName que enlazan con el QSS global.
# ──────────────────────────────────────────────────────────────────────

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QCoreApplication, Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpacerItem,
    QVBoxLayout,
    QWidget,
)


# ═══════════════════════════════════════════════════════════════════
# Constantes que identifican cada tipo de informe.
# Se usan como «data» del combo y en la señal.
# ═══════════════════════════════════════════════════════════════════
INFORME_EQUIPOS_JUGADORES         = 0
INFORME_PARTIDOS_RESULTADOS       = 1
INFORME_CLASIFICACION_ELIMINATORIAS = 2


class DialogInformesView(QDialog):
    """Diálogo independiente para la generación de informes PDF.

    Señales:
        solicitar_informe(int, dict)
            Se emite cuando el usuario pulsa «Generar PDF».
            - int  → tipo de informe (constantes INFORME_*).
            - dict → parámetros:
                  filepath  (str)           – ruta destino.
                  equipo_id (int | None)    – filtro de equipo.
                  ronda     (str | None)    – filtro de ronda.
    """

    # Señal: el controlador la conecta para iniciar la generación.
    solicitar_informe = Signal(int, dict)

    def __init__(
        self,
        parent=None,
        *,
        equipos: list[tuple[int, str]] | None = None,
        rondas: list[str] | None = None,
    ):
        """Inicializa el diálogo de informes.

        Parámetros:
            parent  – widget padre (normalmente la ventana principal).
            equipos – lista de (id, nombre) para el combo de filtro.
            rondas  – lista de rondas disponibles ("Octavos", etc.)
        """
        super().__init__(parent)
        self.setWindowTitle(self._tr("Informes del Torneo"))
        self.setMinimumSize(520, 420)
        self.setObjectName("DialogInformes")

        # Datos para rellenar combos de filtro.
        self._equipos = equipos or []
        self._rondas = rondas or []

        self._setup_ui()
        self._connect_signals()

    # ── Función auxiliar de traducción ──
    def _tr(self, text: str) -> str:
        """Atajo para QCoreApplication.translate con contexto propio."""
        return QCoreApplication.translate("DialogInformes", text)

    # ─────────────────────────────────────────────────────────────────
    # Construcción de la interfaz de usuario
    # ─────────────────────────────────────────────────────────────────

    def _setup_ui(self) -> None:
        """Monta todos los widgets del diálogo."""

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        # ── Título del diálogo ──
        lbl_titulo = QLabel(self._tr("Generación de Informes PDF"))
        lbl_titulo.setObjectName("lblTituloInformes")
        lbl_titulo.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_titulo)

        # ── Grupo: Selector de tipo de informe ──
        grp_tipo = QGroupBox(self._tr("Tipo de Informe"))
        grp_tipo.setObjectName("grpTipoInforme")
        form_tipo = QFormLayout(grp_tipo)
        form_tipo.setSpacing(8)

        self.cmbTipoInforme = QComboBox()
        self.cmbTipoInforme.setObjectName("cmbTipoInforme")
        # Cada item tiene un texto visible y un data = constante del informe.
        self.cmbTipoInforme.addItem(
            self._tr("Equipos y Jugadores"), INFORME_EQUIPOS_JUGADORES
        )
        self.cmbTipoInforme.addItem(
            self._tr("Partidos y Resultados"), INFORME_PARTIDOS_RESULTADOS
        )
        self.cmbTipoInforme.addItem(
            self._tr("Clasificación y Eliminatorias"), INFORME_CLASIFICACION_ELIMINATORIAS
        )
        form_tipo.addRow(self._tr("Informe:"), self.cmbTipoInforme)
        layout.addWidget(grp_tipo)

        # ── Grupo: Parámetros opcionales ──
        self.grpParametros = QGroupBox(self._tr("Parámetros Opcionales"))
        self.grpParametros.setObjectName("grpParametrosInforme")
        form_params = QFormLayout(self.grpParametros)
        form_params.setSpacing(8)

        # Combo filtro por equipo.
        self.cmbEquipo = QComboBox()
        self.cmbEquipo.setObjectName("cmbEquipoInforme")
        self.cmbEquipo.addItem(self._tr("-- Todos los equipos --"), None)
        for eid, nombre in self._equipos:
            self.cmbEquipo.addItem(nombre, eid)
        self.lblEquipo = QLabel(self._tr("Equipo:"))
        form_params.addRow(self.lblEquipo, self.cmbEquipo)

        # Combo filtro por ronda.
        self.cmbRonda = QComboBox()
        self.cmbRonda.setObjectName("cmbRondaInforme")
        self.cmbRonda.addItem(self._tr("-- Todas las rondas --"), None)
        for r in self._rondas:
            self.cmbRonda.addItem(r, r)
        self.lblRonda = QLabel(self._tr("Ronda:"))
        form_params.addRow(self.lblRonda, self.cmbRonda)

        layout.addWidget(self.grpParametros)

        # ── Grupo: Ruta de almacenamiento ──
        grp_ruta = QGroupBox(self._tr("Destino del Archivo"))
        grp_ruta.setObjectName("grpRutaInforme")
        h_ruta = QHBoxLayout(grp_ruta)
        h_ruta.setSpacing(8)

        self.txtRuta = QLineEdit()
        self.txtRuta.setObjectName("txtRutaInforme")
        self.txtRuta.setPlaceholderText(
            self._tr("Selecciona dónde guardar el PDF...")
        )
        self.txtRuta.setReadOnly(True)  # Solo se rellena con el diálogo.
        h_ruta.addWidget(self.txtRuta)

        self.btnExaminar = QPushButton(self._tr("Examinar…"))
        self.btnExaminar.setObjectName("btnExaminarInforme")
        h_ruta.addWidget(self.btnExaminar)

        layout.addWidget(grp_ruta)

        # ── Botones de acción ──
        h_botones = QHBoxLayout()
        h_botones.setSpacing(10)

        # Espaciador para alinear botones a la derecha.
        h_botones.addItem(
            QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        )

        self.btnGenerar = QPushButton(self._tr("Generar PDF"))
        self.btnGenerar.setObjectName("btnGenerarInforme")
        self.btnGenerar.setMinimumWidth(140)
        h_botones.addWidget(self.btnGenerar)

        self.btnCerrar = QPushButton(self._tr("Cerrar"))
        self.btnCerrar.setObjectName("btnCerrarInforme")
        h_botones.addWidget(self.btnCerrar)

        layout.addLayout(h_botones)

        # Actualizamos la visibilidad de filtros según el informe por defecto.
        self._actualizar_filtros_visibles()

    # ─────────────────────────────────────────────────────────────────
    # Conexiones de señales internas
    # ─────────────────────────────────────────────────────────────────

    def _connect_signals(self) -> None:
        """Conecta las señales internas del diálogo."""

        # Al cambiar el tipo de informe, mostramos/ocultamos filtros.
        self.cmbTipoInforme.currentIndexChanged.connect(
            self._actualizar_filtros_visibles
        )
        # Botón «Examinar»: abre el selector de archivo.
        self.btnExaminar.clicked.connect(self._seleccionar_ruta)
        # Botón «Generar PDF»: valida y emite la señal.
        self.btnGenerar.clicked.connect(self._solicitar_generacion)
        # Botón «Cerrar»: cierra el diálogo.
        self.btnCerrar.clicked.connect(self.reject)

    # ─────────────────────────────────────────────────────────────────
    # Lógica de visibilidad de filtros
    # ─────────────────────────────────────────────────────────────────

    def _actualizar_filtros_visibles(self) -> None:
        """Muestra u oculta los combos de filtro según el informe seleccionado.

        • Equipos y Jugadores → muestra filtro de equipo, oculta ronda.
        • Partidos y Resultados → oculta equipo, muestra ronda.
        • Clasificación → oculta equipo, muestra ronda.
        """
        tipo = self.cmbTipoInforme.currentData()

        if tipo == INFORME_EQUIPOS_JUGADORES:
            self.lblEquipo.setVisible(True)
            self.cmbEquipo.setVisible(True)
            self.lblRonda.setVisible(False)
            self.cmbRonda.setVisible(False)

        elif tipo == INFORME_PARTIDOS_RESULTADOS:
            self.lblEquipo.setVisible(False)
            self.cmbEquipo.setVisible(False)
            self.lblRonda.setVisible(True)
            self.cmbRonda.setVisible(True)

        elif tipo == INFORME_CLASIFICACION_ELIMINATORIAS:
            self.lblEquipo.setVisible(False)
            self.cmbEquipo.setVisible(False)
            self.lblRonda.setVisible(True)
            self.cmbRonda.setVisible(True)

    # ─────────────────────────────────────────────────────────────────
    # Selección de ruta de archivo
    # ─────────────────────────────────────────────────────────────────

    def _nombre_archivo_default(self) -> str:
        """Propone un nombre de archivo según el informe seleccionado."""
        tipo = self.cmbTipoInforme.currentData()
        nombres = {
            INFORME_EQUIPOS_JUGADORES:         "informe_equipos_jugadores.pdf",
            INFORME_PARTIDOS_RESULTADOS:       "informe_partidos_resultados.pdf",
            INFORME_CLASIFICACION_ELIMINATORIAS: "informe_clasificacion_eliminatorias.pdf",
        }
        return nombres.get(tipo, "informe_torneo.pdf")

    def _seleccionar_ruta(self) -> None:
        """Abre un QFileDialog de «Guardar como» y rellena txtRuta."""
        default_name = self._nombre_archivo_default()
        filepath, _ = QFileDialog.getSaveFileName(
            self,
            self._tr("Guardar informe PDF"),
            default_name,
            self._tr("Archivos PDF (*.pdf)"),
        )
        if filepath:
            # Aseguramos que termine en .pdf.
            if not filepath.lower().endswith(".pdf"):
                filepath += ".pdf"
            self.txtRuta.setText(filepath)

    # ─────────────────────────────────────────────────────────────────
    # Validación y emisión de la señal
    # ─────────────────────────────────────────────────────────────────

    def _solicitar_generacion(self) -> None:
        """Valida los campos y emite solicitar_informe(tipo, params)."""

        # Comprobamos que se ha elegido una ruta.
        ruta = self.txtRuta.text().strip()
        if not ruta:
            QMessageBox.warning(
                self,
                self._tr("Ruta no seleccionada"),
                self._tr("Debes seleccionar una ubicación para guardar el informe PDF."),
            )
            return

        tipo = self.cmbTipoInforme.currentData()
        parametros: dict = {"filepath": ruta}

        # Incluimos el parámetro opcional correspondiente.
        if tipo == INFORME_EQUIPOS_JUGADORES:
            parametros["equipo_id"] = self.cmbEquipo.currentData()

        elif tipo == INFORME_PARTIDOS_RESULTADOS:
            parametros["ronda"] = self.cmbRonda.currentData()

        elif tipo == INFORME_CLASIFICACION_ELIMINATORIAS:
            parametros["ronda"] = self.cmbRonda.currentData()

        # Emitimos la señal para que el controlador haga el trabajo.
        self.solicitar_informe.emit(tipo, parametros)

    # ─────────────────────────────────────────────────────────────────
    # Métodos públicos para feedback al usuario
    # ─────────────────────────────────────────────────────────────────

    def mostrar_exito(self, filepath: str) -> None:
        """Muestra un cuadro de diálogo informando que el PDF se generó bien."""
        QMessageBox.information(
            self,
            self._tr("Informe generado"),
            self._tr("El informe se ha generado correctamente en:")
            + f"\n\n{filepath}",
        )

    def mostrar_error(self, mensaje: str) -> None:
        """Muestra un cuadro de error con el detalle del problema."""
        QMessageBox.critical(
            self,
            self._tr("Error al generar informe"),
            mensaje,
        )
