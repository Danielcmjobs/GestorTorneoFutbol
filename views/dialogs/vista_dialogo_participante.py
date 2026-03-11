import logging

from PySide6.QtCore import QDate
from PySide6.QtWidgets import QDialog, QMessageBox

logger = logging.getLogger(__name__)

from views.ui_compiled.dialog_participante_ui import Ui_DialogParticipante


class DialogParticipanteView(QDialog):
    """Vista (UI + validación de formulario) para Jugador/Árbitro.

    - Es un diálogo unificado (Jugador/Árbitro) con QStackedWidget interno.
    - Valida campos antes de aceptar.

    El controlador decide qué hace con los datos (INSERT/UPDATE).
    """

    def __init__(self, parent=None, participante_data=None, tipo_participante="Jugador"):
        super().__init__(parent)
        self.ui = Ui_DialogParticipante()
        self.ui.setupUi(self)

        self.participante_data = {}
        self.modo_edicion = participante_data is not None
        self.tipo_participante = str(tipo_participante or "")

        # Al cambiar el tipo, mostramos el bloque de campos específico.
        self.ui.cmbTipo.currentIndexChanged.connect(self._cambiar_tipo_participante)

        # Botones del diálogo
        self.ui.btnGuardar.clicked.connect(self._validar_y_guardar)
        self.ui.btnCancelar.clicked.connect(self.reject)

        # Fecha por defecto (año razonable para estudiantes)
        self.ui.dateFechaNacimiento.setDate(QDate(2005, 1, 1))

        if self.modo_edicion:
            self._cargar_datos(participante_data)
            # En edición no permito cambiar Jugador/Árbitro: evita guardar en tablas equivocadas.
            try:
                self.ui.cmbTipo.setEnabled(False)
            except Exception:
                logger.debug("No se pudo deshabilitar cmbTipo en modo edición", exc_info=True)
            self._cambiar_tipo_participante()
        else:
            # En el UI hay un placeholder en índice 0: "-- Selecciona tipo --".
            if self.tipo_participante == "Árbitro":
                self.ui.cmbTipo.setCurrentIndex(2)  # Árbitro
            elif self.tipo_participante == "Jugador":
                self.ui.cmbTipo.setCurrentIndex(1)  # Jugador
            # Si no se especifica, queda en índice 0
            self._cambiar_tipo_participante()

    def _cambiar_tipo_participante(self):
        """Cambia la página del stackedWidget según el tipo seleccionado."""

        # Si no hay tipo aún, ocultamos la sección específica para no confundir.
        if self.ui.cmbTipo.currentIndex() == 0:
            self.ui.stackedDatosEspecificos.setVisible(False)
            return

        self.ui.stackedDatosEspecificos.setVisible(True)

        tipo = self.ui.cmbTipo.currentText()
        if tipo == "Jugador":
            self.ui.stackedDatosEspecificos.setCurrentWidget(self.ui.pageJugador)
        elif tipo == "Árbitro":
            self.ui.stackedDatosEspecificos.setCurrentWidget(self.ui.pageArbitro)

    def _cargar_datos(self, data):
        """Carga los datos del participante en el formulario."""

        # Datos comunes
        self.ui.txtNombre.setText(data.get("nombre", ""))

        if "fecha_nacimiento" in data:
            if isinstance(data["fecha_nacimiento"], str):
                fecha = QDate.fromString(data["fecha_nacimiento"], "yyyy-MM-dd")
            else:
                fecha = data["fecha_nacimiento"]
            self.ui.dateFechaNacimiento.setDate(fecha)

        if "curso" in data:
            idx = self.ui.cmbCurso.findText(str(data["curso"]))
            if idx >= 0:
                self.ui.cmbCurso.setCurrentIndex(idx)

        # Tipo
        tipo = data.get("tipo", "Jugador")
        idx = self.ui.cmbTipo.findText(str(tipo))
        if idx >= 0:
            self.ui.cmbTipo.setCurrentIndex(idx)

        # Específicos
        if tipo == "Jugador":
            if "posicion" in data:
                idx = self.ui.cmbPosicion.findText(str(data["posicion"]))
                if idx >= 0:
                    self.ui.cmbPosicion.setCurrentIndex(idx)

            self.ui.spinGoles.setValue(int(data.get("goles", 0) or 0))
            self.ui.spinTarjetasAmarillas.setValue(int(data.get("tarjetas_amarillas", 0) or 0))
            self.ui.spinTarjetasRojas.setValue(int(data.get("tarjetas_rojas", 0) or 0))

        elif tipo == "Árbitro":
            self.ui.txtNivel.setText(str(data.get("nivel", "") or ""))
            self.ui.txtObservaciones.setPlainText(str(data.get("observaciones", "") or ""))

    def _validar_y_guardar(self):
        """Valida campos obligatorios y prepara `self.participante_data`."""

        nombre = self.ui.txtNombre.text().strip()
        if not nombre:
            QMessageBox.warning(self, "Campo obligatorio", "El nombre es obligatorio.")
            self.ui.txtNombre.setFocus()
            return

        # Curso (índice 0 = placeholder)
        if self.ui.cmbCurso.currentIndex() == 0:
            QMessageBox.warning(self, "Campo obligatorio", "Debe seleccionar un curso.")
            self.ui.cmbCurso.setFocus()
            return

        # Tipo (índice 0 = placeholder)
        if self.ui.cmbTipo.currentIndex() == 0:
            QMessageBox.warning(self, "Campo obligatorio", "Debe seleccionar el tipo de participante.")
            self.ui.cmbTipo.setFocus()
            return

        # Fecha no futura
        fecha = self.ui.dateFechaNacimiento.date()
        if fecha > QDate.currentDate():
            QMessageBox.warning(self, "Fecha inválida", "La fecha de nacimiento no puede ser futura.")
            self.ui.dateFechaNacimiento.setFocus()
            return

        tipo = self.ui.cmbTipo.currentText()

        # Validación específica: Jugador debe elegir posición (índice 0 = placeholder)
        posicion = None
        if tipo == "Jugador":
            if self.ui.cmbPosicion.currentIndex() == 0:
                QMessageBox.warning(self, "Campo obligatorio", "Debe seleccionar una posición.")
                self.ui.cmbPosicion.setFocus()
                return
            posicion = self.ui.cmbPosicion.currentText()

        # Datos comunes
        self.participante_data = {
            "nombre": nombre,
            "fecha_nacimiento": fecha.toString("yyyy-MM-dd"),
            "curso": self.ui.cmbCurso.currentText(),
            "tipo": tipo,
        }

        # Datos específicos
        if tipo == "Jugador":
            self.participante_data.update(
                {
                    "posicion": posicion,
                    "goles": self.ui.spinGoles.value(),
                    "tarjetas_amarillas": self.ui.spinTarjetasAmarillas.value(),
                    "tarjetas_rojas": self.ui.spinTarjetasRojas.value(),
                }
            )
        elif tipo == "Árbitro":
            self.participante_data.update(
                {
                    "nivel": self.ui.txtNivel.text().strip(),
                    "observaciones": self.ui.txtObservaciones.toPlainText().strip(),
                }
            )

        self.accept()

    def get_data(self):
        """Retorna los datos validados (dict)."""

        return self.participante_data
