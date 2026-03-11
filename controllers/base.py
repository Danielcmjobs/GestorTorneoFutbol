"""Mixin base para controladores que trabajan con QSqlTableModel.

Centraliza utilidades comunes a ControladorEquipos,
ControladorParticipantes y ControladorPartidos, evitando
duplicar código en cada subcontrolador.
"""

from __future__ import annotations

from PySide6.QtSql import QSqlTableModel
from PySide6.QtWidgets import QMessageBox, QTableView


class ControladorMixin:
    """Métodos de conveniencia compartidos por los subcontroladores."""

    # Nota: los subcontroladores deben tener `self.view` (parent para
    # QMessageBox) para poder usar `_submit_or_show_error`.

    @staticmethod
    def _selected_row(table: QTableView) -> int | None:
        """Devuelve el índice de la fila seleccionada o ``None``."""
        selection = table.selectionModel()
        if selection is None:
            return None
        rows = selection.selectedRows()
        if not rows:
            return None
        return rows[0].row()

    def _submit_or_show_error(self, model: QSqlTableModel, title: str) -> bool:
        """Intenta ``submitAll()``; si falla, revierte y muestra el error."""
        if model.submitAll():
            return True
        model.revertAll()
        QMessageBox.critical(self.view, title, model.lastError().text())  # type: ignore[attr-defined]
        return False
