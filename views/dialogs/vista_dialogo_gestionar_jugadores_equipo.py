from __future__ import annotations

import logging

from PySide6.QtCore import Qt

logger = logging.getLogger(__name__)
from PySide6.QtSql import QSqlDatabase, QSqlField, QSqlQuery, QSqlTableModel
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QMessageBox,
    QTableView,
)

from views.ui_compiled.gestionar_jugadores_equipo_ui import Ui_DialogGestionJugadoresEquipo


class DialogGestionJugadoresEquipoView(QDialog):
    def __init__(
        self,
        parent,
        *,
        db: QSqlDatabase,
        equipo_id: int,
        equipo_nombre: str,
        equipo_curso: str,
        editable: bool,
    ):
        super().__init__(parent)
        self.ui = Ui_DialogGestionJugadoresEquipo()
        self.ui.setupUi(self)
        self._db = db
        self._equipo_id = int(equipo_id)
        self._equipo_curso = str(equipo_curso or "").strip()
        self._editable = bool(editable)

        self.setWindowTitle(f"Gestionar jugadores · {equipo_nombre}")

        self.ui.lblCurso.setText(f"Curso del equipo: {self._equipo_curso or '—'}")
        self.ui.buttonBox.rejected.connect(self.reject)

        # Models
        self.model_sin_equipo = QSqlTableModel(self, self._db)
        self.model_sin_equipo.setTable("jugadores")
        if self._equipo_curso:
            # Solo candidatos del mismo curso.
            # Usamos QSqlDriver.formatValue() para escapar el valor de forma
            # segura a nivel del driver, evitando SQL injection.
            campo = QSqlField()
            campo.setValue(self._equipo_curso)
            curso_escapado = self._db.driver().formatValue(campo)
            self.model_sin_equipo.setFilter(
                f"equipo_id IS NULL AND curso = {curso_escapado}"
            )
        else:
            self.model_sin_equipo.setFilter("equipo_id IS NULL")
        self.model_sin_equipo.setEditStrategy(QSqlTableModel.OnManualSubmit)
        self.model_sin_equipo.select()

        self.model_en_equipo = QSqlTableModel(self, self._db)
        self.model_en_equipo.setTable("jugadores")
        self.model_en_equipo.setFilter(f"equipo_id = {int(self._equipo_id)}")
        self.model_en_equipo.setEditStrategy(QSqlTableModel.OnManualSubmit)
        self.model_en_equipo.select()

        self._config_table(self.ui.tblSinEquipo, self.model_sin_equipo)
        self._config_table(self.ui.tblEnEquipo, self.model_en_equipo)

        self.ui.btnAdd.clicked.connect(self._add_selected)
        self.ui.btnRemove.clicked.connect(self._remove_selected)

        if not self._editable:
            self.ui.btnAdd.setEnabled(False)
            self.ui.btnRemove.setEnabled(False)
            self.ui.lblInfo.setText("El equipo está VALIDADO. Desvalídalo para poder modificar jugadores.")

        self._refresh_counters()

    def _config_table(self, table: QTableView, model: QSqlTableModel):
        table.setModel(model)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.horizontalHeader().setStretchLastSection(True)

        # Ocultar columnas técnicas si existen
        for col_name in ("id", "equipo_id"):
            idx = model.fieldIndex(col_name)
            if idx >= 0:
                table.setColumnHidden(idx, True)

    def _selected_id(self, table: QTableView, model: QSqlTableModel) -> int | None:
        selection = table.selectionModel()
        if selection is None:
            return None
        rows = selection.selectedRows()
        if not rows:
            return None
        row = rows[0].row()
        rec = model.record(row)
        try:
            return int(rec.value("id"))
        except Exception:
            logger.debug("No se pudo obtener id de la fila seleccionada", exc_info=True)
            return None

    def _equipo_count(self) -> int:
        return int(self.model_en_equipo.rowCount())

    def _equipo_porteros(self) -> int:
        q = QSqlQuery(self._db)
        q.prepare("SELECT COUNT(*) FROM jugadores WHERE equipo_id = :id AND posicion = 'Portero';")
        q.bindValue(":id", self._equipo_id)
        if not q.exec() or not q.next():
            return 0
        return int(q.value(0))

    def _jugador_info(self, jugador_id: int) -> tuple[str, str] | None:
        q = QSqlQuery(self._db)
        q.prepare("SELECT curso, posicion FROM jugadores WHERE id = :id;")
        q.bindValue(":id", jugador_id)
        if not q.exec() or not q.next():
            return None
        return str(q.value(0) or ""), str(q.value(1) or "")

    def _refresh_models(self):
        self.model_sin_equipo.select()
        self.model_en_equipo.select()
        self._refresh_counters()

    def _refresh_counters(self):
        self.ui.lblSinEquipo.setText(f"Jugadores sin equipo ({self.model_sin_equipo.rowCount()})")
        self.ui.lblEnEquipo.setText(f"Jugadores en el equipo ({self.model_en_equipo.rowCount()}/9)")

    def _add_selected(self):
        if not self._editable:
            return
        if self._equipo_count() >= 9:
            QMessageBox.warning(self, "Límite", "Este equipo ya tiene 9 jugadores.")
            return

        jugador_id = self._selected_id(self.ui.tblSinEquipo, self.model_sin_equipo)
        if jugador_id is None:
            QMessageBox.information(self, "Añadir", "Seleccione un jugador sin equipo.")
            return

        info = self._jugador_info(jugador_id)
        if info is None:
            QMessageBox.critical(self, "Error", "No se pudo leer la información del jugador.")
            return
        curso, posicion = info

        if self._equipo_curso and curso != self._equipo_curso:
            QMessageBox.warning(
                self,
                "Curso no válido",
                f"El jugador es de '{curso}' y el equipo es de '{self._equipo_curso}'.",
            )
            return

        if posicion == "Portero" and self._equipo_porteros() >= 1:
            QMessageBox.warning(self, "Portero", "Este equipo ya tiene 1 portero.")
            return

        q = QSqlQuery(self._db)
        q.prepare("UPDATE jugadores SET equipo_id = :equipo_id WHERE id = :id AND equipo_id IS NULL;")
        q.bindValue(":equipo_id", self._equipo_id)
        q.bindValue(":id", jugador_id)
        if not q.exec():
            QMessageBox.critical(self, "Error", q.lastError().text())
            return

        if q.numRowsAffected() <= 0:
            QMessageBox.warning(self, "Añadir", "No se pudo añadir el jugador (puede que ya tenga equipo).")
            return

        self._refresh_models()

    def _remove_selected(self):
        if not self._editable:
            return

        jugador_id = self._selected_id(self.ui.tblEnEquipo, self.model_en_equipo)
        if jugador_id is None:
            QMessageBox.information(self, "Quitar", "Seleccione un jugador del equipo.")
            return

        q = QSqlQuery(self._db)
        q.prepare("UPDATE jugadores SET equipo_id = NULL WHERE id = :id AND equipo_id = :equipo_id;")
        q.bindValue(":id", jugador_id)
        q.bindValue(":equipo_id", self._equipo_id)
        if not q.exec():
            QMessageBox.critical(self, "Error", q.lastError().text())
            return

        if q.numRowsAffected() <= 0:
            QMessageBox.warning(self, "Quitar", "No se pudo quitar el jugador.")
            return

        self._refresh_models()
