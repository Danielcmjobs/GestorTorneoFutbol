from __future__ import annotations

import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

from PySide6.QtCore import QDateTime, Qt
from PySide6.QtGui import QStandardItemModel
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QMessageBox

from views.ui_compiled.dialog_partido_ui import Ui_DialogPartido


@dataclass(frozen=True)
class SimpleChoice:
    id: int
    text: str


class DialogPartidoView(QDialog):
    def __init__(
        self,
        parent=None,
        *,
        equipos_por_ronda: dict[str, list[SimpleChoice]],
        arbitros: list[SimpleChoice],
        min_fecha_por_ronda: dict[str, str] | None = None,
        apply_min_fecha_limits: bool = True,
        initial: dict | None = None,
    ):
        super().__init__(parent)
        self.ui = Ui_DialogPartido()
        self.ui.setupUi(self)

        # Formato visible en el selector (el valor se guarda en ISODate)
        # Requisito: DD/MM/AA-Hh:Mm (ej: 30/01/26-14h:05)
        self.ui.dtFechaHora.setDisplayFormat("dd/MM/yy-H'h':mm")

        self._data: dict[str, object] = {}

        # Defaults
        self.ui.dtFechaHora.setDateTime(QDateTime.currentDateTime())

        # Rondas
        self.ui.cmbRonda.clear()
        self.ui.cmbRonda.addItems(["Octavos", "Cuartos", "Semis", "Final"])

        self._equipos_por_ronda = equipos_por_ronda
        self._min_fecha_por_ronda = min_fecha_por_ronda or {}
        self._apply_min_fecha_limits = bool(apply_min_fecha_limits)

        # Combos
        self.ui.cmbArbitro.clear()
        for ch in arbitros:
            self.ui.cmbArbitro.addItem(ch.text, ch.id)

        self.ui.cmbRonda.currentTextChanged.connect(self._on_ronda_changed)

        # Evitar seleccionar el mismo equipo en local y visitante.
        self.ui.cmbLocal.currentIndexChanged.connect(self._enforce_distinct_teams)
        self.ui.cmbVisitante.currentIndexChanged.connect(self._enforce_distinct_teams)

        # Jugado (si existe en el .ui)
        if hasattr(self.ui, "chkJugado"):
            self.ui.chkJugado.toggled.connect(self._on_jugado_toggled)

        if initial:
            r = str(initial.get("ronda", ""))
            idx = self.ui.cmbRonda.findText(r)
            if idx >= 0:
                self.ui.cmbRonda.setCurrentIndex(idx)

            fh = str(initial.get("fecha_hora", ""))
            dt = QDateTime.fromString(fh, Qt.ISODate)
            if dt.isValid():
                self.ui.dtFechaHora.setDateTime(dt)

            # Poblar equipos según ronda ya seleccionada
            self._on_ronda_changed(self.ui.cmbRonda.currentText())
            self._set_combo_by_data(self.ui.cmbLocal, int(initial.get("equipo_local_id", 0) or 0))
            self._set_combo_by_data(self.ui.cmbVisitante, int(initial.get("equipo_visitante_id", 0) or 0))
            self._set_combo_by_data(self.ui.cmbArbitro, int(initial.get("arbitro_id", 0) or 0))

            self.ui.spGolesLocal.setValue(int(initial.get("goles_local", 0) or 0))
            self.ui.spGolesVisitante.setValue(int(initial.get("goles_visitante", 0) or 0))

            if hasattr(self.ui, "chkJugado"):
                self.ui.chkJugado.setChecked(int(initial.get("jugado", 0) or 0) == 1)
                self._on_jugado_toggled(self.ui.chkJugado.isChecked())

        # Primera carga si no hay initial
        if not initial:
            self._on_ronda_changed(self.ui.cmbRonda.currentText())
            self._apply_min_dt_for_ronda(self.ui.cmbRonda.currentText())

        self.ui.buttonBox.accepted.connect(self._validar_y_aceptar)
        self.ui.buttonBox.rejected.connect(self.reject)

    def _on_jugado_toggled(self, checked: bool) -> None:
        # Si está jugado, bloqueamos cambiar ronda/equipos (evita incoherencias).
        try:
            self.ui.cmbRonda.setEnabled(not checked)
            self.ui.cmbLocal.setEnabled(not checked)
            self.ui.cmbVisitante.setEnabled(not checked)
        except Exception:
            logger.debug("Error al cambiar estado de combos en _on_jugado_toggled", exc_info=True)

    def _ok_button(self):
        return self.ui.buttonBox.button(QDialogButtonBox.Ok)

    def _on_ronda_changed(self, ronda: str) -> None:
        self._apply_min_dt_for_ronda(ronda)
        equipos = self._equipos_por_ronda.get(str(ronda), [])

        prev_local = self.ui.cmbLocal.currentData()
        prev_visit = self.ui.cmbVisitante.currentData()

        self.ui.cmbLocal.clear()
        self.ui.cmbVisitante.clear()

        if not equipos:
            self.ui.cmbLocal.addItem("—", None)
            self.ui.cmbVisitante.addItem("—", None)
            ok = self._ok_button()
            if ok is not None:
                ok.setEnabled(False)
            return

        for ch in equipos:
            self.ui.cmbLocal.addItem(ch.text, ch.id)
            self.ui.cmbVisitante.addItem(ch.text, ch.id)

        # Si tras recargar quedan iguales, elige un visitante diferente por defecto.
        if self.ui.cmbLocal.count() > 1:
            if self.ui.cmbLocal.currentData() == self.ui.cmbVisitante.currentData():
                self.ui.cmbVisitante.setCurrentIndex(1)

        # Reintentar mantener selección previa si sigue siendo válida
        if prev_local is not None:
            self._set_combo_by_data(self.ui.cmbLocal, int(prev_local))
        if prev_visit is not None:
            self._set_combo_by_data(self.ui.cmbVisitante, int(prev_visit))

        self._enforce_distinct_teams()

    def _apply_min_dt_for_ronda(self, ronda: str) -> None:
        if not self._apply_min_fecha_limits:
            return

        iso = self._min_fecha_por_ronda.get(str(ronda), "")
        if not iso:
            return

        dt_min = QDateTime.fromString(str(iso), Qt.ISODate)
        if not dt_min.isValid():
            return

        self.ui.dtFechaHora.setMinimumDateTime(dt_min)
        # Si el valor actual es inferior, lo ajustamos al mínimo.
        if self.ui.dtFechaHora.dateTime() < dt_min:
            self.ui.dtFechaHora.setDateTime(dt_min)

        ok = self._ok_button()
        if ok is not None:
            ok.setEnabled(True)

    def _set_combo_by_data(self, combo, wanted: int) -> None:
        for i in range(combo.count()):
            data = combo.itemData(i)
            if data is None:
                continue
            if int(data) == int(wanted):
                combo.setCurrentIndex(i)
                return

    def _set_combo_item_enabled_by_id(self, combo, disabled_id: int | None) -> None:
        """Habilita todos los items y deshabilita el item cuyo id coincide con disabled_id."""

        model = combo.model()
        if not isinstance(model, QStandardItemModel):
            return

        for i in range(combo.count()):
            item = model.item(i)
            if item is None:
                continue
            item.setEnabled(True)

        if disabled_id is None:
            return

        for i in range(combo.count()):
            data = combo.itemData(i)
            if data is None:
                continue
            if int(data) == int(disabled_id):
                item = model.item(i)
                if item is not None:
                    item.setEnabled(False)
                return

    def _pick_first_enabled(self, combo) -> None:
        model = combo.model()
        if not isinstance(model, QStandardItemModel):
            return
        for i in range(combo.count()):
            item = model.item(i)
            if item is not None and item.isEnabled():
                combo.setCurrentIndex(i)
                return

    def _enforce_distinct_teams(self) -> None:
        local_id = self.ui.cmbLocal.currentData()
        visit_id = self.ui.cmbVisitante.currentData()

        local_disabled = int(visit_id) if visit_id is not None else None
        visit_disabled = int(local_id) if local_id is not None else None

        self._set_combo_item_enabled_by_id(self.ui.cmbLocal, local_disabled)
        self._set_combo_item_enabled_by_id(self.ui.cmbVisitante, visit_disabled)

        # Si accidentalmente quedan iguales, forzamos un visitante válido.
        if local_id is not None and visit_id is not None and int(local_id) == int(visit_id):
            self._pick_first_enabled(self.ui.cmbVisitante)

    def _validar_y_aceptar(self) -> None:
        if self.ui.cmbLocal.currentData() is None or self.ui.cmbVisitante.currentData() is None:
            QMessageBox.warning(
                self,
                "Validación",
                "No hay equipos elegibles para esta ronda.\n"
                "Asegúrate de que en la ronda anterior hay resultados sin empate.",
            )
            return

        local_id = int(self.ui.cmbLocal.currentData())
        visit_id = int(self.ui.cmbVisitante.currentData())
        if local_id == visit_id:
            QMessageBox.warning(self, "Validación", "El equipo local y visitante no pueden ser el mismo.")
            return

        gl = int(self.ui.spGolesLocal.value())
        gv = int(self.ui.spGolesVisitante.value())
        if gl == gv and not (gl == 0 and gv == 0):
            QMessageBox.warning(self, "Validación", "No se admiten empates.")
            return

        jugado = 0
        if hasattr(self.ui, "chkJugado"):
            jugado = 1 if self.ui.chkJugado.isChecked() else 0
        if jugado == 1 and gl == 0 and gv == 0:
            QMessageBox.warning(self, "Validación", "Si el partido está marcado como JUGADO, el marcador no puede ser 0-0.")
            return

        self._data = {
            "ronda": self.ui.cmbRonda.currentText(),
            "fecha_hora": self.ui.dtFechaHora.dateTime().toString(Qt.ISODate),
            "equipo_local_id": local_id,
            "equipo_visitante_id": visit_id,
            "arbitro_id": int(self.ui.cmbArbitro.currentData()),
            "goles_local": gl,
            "goles_visitante": gv,
            "jugado": jugado,
        }
        self.accept()

    def get_data(self) -> dict[str, object]:
        return self._data
