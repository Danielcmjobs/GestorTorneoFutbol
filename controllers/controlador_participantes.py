from __future__ import annotations

"""Subcontrolador de Participantes.

Yo agrupo aquí la lógica de la pantalla de **Participantes** para no inflar el
controlador principal.

Qué hago yo:
- CRUD de Jugadores (alta/edición/borrado) usando `QSqlTableModel`.
- CRUD de Árbitros (alta/edición/borrado) usando `QSqlTableModel`.
- Reglas de negocio:
  - Un árbitro no puede ser jugador y viceversa (comparando nombre + fecha_nacimiento + curso).
  - En altas, el combo Tipo decide en qué tabla se inserta, aunque se abra desde el botón “equivocado”.

Qué dejo fuera:
- Configuración de modelos/tabla (eso lo hace el orquestador).
"""

from PySide6.QtSql import QSqlDatabase, QSqlQuery, QSqlTableModel
from PySide6.QtWidgets import QDialog, QMessageBox, QTableView

from controllers.base import ControladorMixin
from views.dialogs.vista_dialogo_participante import DialogParticipanteView


class ControladorParticipantes(ControladorMixin):
    """Yo encapsulo el dominio de Participantes (Jugadores y Árbitros)."""

    # Tablas permitidas para búsqueda de duplicados (previene SQL injection).
    _TABLAS_PERMITIDAS: frozenset[str] = frozenset({"jugadores", "arbitros"})

    def __init__(
        self,
        *,
        view,
        db: QSqlDatabase,
        model_jugadores: QSqlTableModel,
        model_arbitros: QSqlTableModel,
    ) -> None:
        self.view = view
        self.ui = view.ui
        self.db = db
        self.model_jugadores = model_jugadores
        self.model_arbitros = model_arbitros

    # -----------------------------------------------------------------
    # Conexiones UI
    # -----------------------------------------------------------------
    def conectar_botones(self) -> None:
        ui = self.ui

        ui.btnAddJugador.clicked.connect(self._nuevo_jugador)
        ui.btnEditJugador.clicked.connect(self._editar_jugador)
        ui.btnDelJugador.clicked.connect(self._eliminar_jugador)

        ui.btnAddArbitro.clicked.connect(self._nuevo_arbitro)
        ui.btnEditArbitro.clicked.connect(self._editar_arbitro)
        ui.btnDelArbitro.clicked.connect(self._eliminar_arbitro)

    # -----------------------------------------------------------------
    # Utilidades
    # -----------------------------------------------------------------
    def _persona_existe_en_tabla(
        self,
        tabla: str,
        *,
        nombre: str,
        fecha_nacimiento: str,
        curso: str,
        ignore_id: int | None = None,
    ) -> bool:
        # Validar tabla contra whitelist (prevenir SQL injection).
        if tabla not in self._TABLAS_PERMITIDAS:
            raise ValueError(f"Tabla no permitida: {tabla!r}")

        q = QSqlQuery(self.db)
        sql = (
            f"SELECT COUNT(*) FROM {tabla} "
            "WHERE nombre = :n AND fecha_nacimiento = :f AND curso = :c "
            "AND (:id IS NULL OR id <> :id);"
        )
        q.prepare(sql)
        q.bindValue(":n", nombre)
        q.bindValue(":f", fecha_nacimiento)
        q.bindValue(":c", curso)
        q.bindValue(":id", ignore_id)
        if not q.exec() or not q.next():
            return False
        return int(q.value(0) or 0) > 0

    def _insertar_jugador(self, data: dict) -> None:
        if self._persona_existe_en_tabla(
            "arbitros",
            nombre=str(data["nombre"]),
            fecha_nacimiento=str(data["fecha_nacimiento"]),
            curso=str(data["curso"]),
        ):
            QMessageBox.warning(
                self.view,
                "Validación",
                "Un jugador no puede ser árbitro.\n"
                "Ya existe un árbitro con el mismo nombre, fecha de nacimiento y curso.",
            )
            return

        rec = self.model_jugadores.record()
        rec.setValue("nombre", data["nombre"])
        rec.setValue("fecha_nacimiento", data["fecha_nacimiento"])
        rec.setValue("curso", data["curso"])
        rec.setValue("posicion", data.get("posicion", ""))
        rec.setValue("goles", int(data.get("goles", 0) or 0))
        rec.setValue("tarjetas_amarillas", int(data.get("tarjetas_amarillas", 0) or 0))
        rec.setValue("tarjetas_rojas", int(data.get("tarjetas_rojas", 0) or 0))
        rec.setNull("equipo_id")

        if not self.model_jugadores.insertRecord(-1, rec):
            QMessageBox.critical(self.view, "Error", self.model_jugadores.lastError().text())
            return
        if not self._submit_or_show_error(self.model_jugadores, "Error al guardar jugador"):
            return
        self.model_jugadores.select()

    def _insertar_arbitro(self, data: dict) -> None:
        if self._persona_existe_en_tabla(
            "jugadores",
            nombre=str(data["nombre"]),
            fecha_nacimiento=str(data["fecha_nacimiento"]),
            curso=str(data["curso"]),
        ):
            QMessageBox.warning(
                self.view,
                "Validación",
                "Un árbitro no puede ser jugador.\n"
                "Ya existe un jugador con el mismo nombre, fecha de nacimiento y curso.",
            )
            return

        rec = self.model_arbitros.record()
        rec.setValue("nombre", data["nombre"])
        rec.setValue("fecha_nacimiento", data["fecha_nacimiento"])
        rec.setValue("curso", data["curso"])
        rec.setValue("nivel", data.get("nivel", ""))
        rec.setValue("observaciones", data.get("observaciones", ""))

        if not self.model_arbitros.insertRecord(-1, rec):
            QMessageBox.critical(self.view, "Error", self.model_arbitros.lastError().text())
            return
        if not self._submit_or_show_error(self.model_arbitros, "Error al guardar árbitro"):
            return
        self.model_arbitros.select()

    # -----------------------------------------------------------------
    # CRUD Jugadores
    # -----------------------------------------------------------------
    def _nuevo_jugador(self) -> None:
        dlg = DialogParticipanteView(self.view, tipo_participante="Jugador")
        if dlg.exec() != QDialog.Accepted:
            return

        data = dlg.get_data()
        tipo = str(data.get("tipo") or "")
        if tipo == "Árbitro":
            self._insertar_arbitro(data)
            try:
                self.ui.tabWidgetParticipantes.setCurrentWidget(self.ui.tabArbitros)
            except Exception:
                pass
            return

        self._insertar_jugador(data)

    def _editar_jugador(self) -> None:
        row = self._selected_row(self.ui.tblJugadores)
        if row is None:
            QMessageBox.information(self.view, "Editar jugador", "Seleccione un jugador primero.")
            return

        rec = self.model_jugadores.record(row)
        jugador_id = int(rec.value("id"))
        initial = {
            "id": jugador_id,
            "tipo": "Jugador",
            "nombre": str(rec.value("nombre")),
            "fecha_nacimiento": str(rec.value("fecha_nacimiento")),
            "curso": str(rec.value("curso")),
            "posicion": str(rec.value("posicion")),
            "goles": int(rec.value("goles") or 0),
            "tarjetas_amarillas": int(rec.value("tarjetas_amarillas") or 0),
            "tarjetas_rojas": int(rec.value("tarjetas_rojas") or 0),
        }

        dlg = DialogParticipanteView(self.view, participante_data=initial, tipo_participante="Jugador")
        if dlg.exec() != QDialog.Accepted:
            return

        data = dlg.get_data()
        if str(data.get("tipo")) != "Jugador":
            QMessageBox.warning(self.view, "Participantes", "No se puede convertir un jugador en árbitro desde aquí.")
            return

        if self._persona_existe_en_tabla(
            "arbitros",
            nombre=str(data["nombre"]),
            fecha_nacimiento=str(data["fecha_nacimiento"]),
            curso=str(data["curso"]),
            ignore_id=None,
        ):
            QMessageBox.warning(
                self.view,
                "Validación",
                "Un jugador no puede ser árbitro.\n"
                "Ya existe un árbitro con el mismo nombre, fecha de nacimiento y curso.",
            )
            return

        rec.setValue("nombre", data["nombre"])
        rec.setValue("fecha_nacimiento", data["fecha_nacimiento"])
        rec.setValue("curso", data["curso"])
        rec.setValue("posicion", data.get("posicion", ""))
        rec.setValue("goles", int(data.get("goles", 0) or 0))
        rec.setValue("tarjetas_amarillas", int(data.get("tarjetas_amarillas", 0) or 0))
        rec.setValue("tarjetas_rojas", int(data.get("tarjetas_rojas", 0) or 0))

        self.model_jugadores.setRecord(row, rec)
        if not self._submit_or_show_error(self.model_jugadores, "Error al actualizar jugador"):
            return
        self.model_jugadores.select()

    def _eliminar_jugador(self) -> None:
        row = self._selected_row(self.ui.tblJugadores)
        if row is None:
            QMessageBox.information(self.view, "Eliminar jugador", "Seleccione un jugador primero.")
            return

        nombre = str(self.model_jugadores.record(row).value("nombre"))
        if (
            QMessageBox.question(
                self.view,
                "Confirmar eliminación",
                f"¿Eliminar el jugador '{nombre}'?",
                QMessageBox.Yes | QMessageBox.No,
            )
            != QMessageBox.Yes
        ):
            return

        self.model_jugadores.removeRow(row)
        if not self._submit_or_show_error(self.model_jugadores, "Error al eliminar jugador"):
            return
        self.model_jugadores.select()

    # -----------------------------------------------------------------
    # CRUD Árbitros
    # -----------------------------------------------------------------
    def _nuevo_arbitro(self) -> None:
        dlg = DialogParticipanteView(self.view, tipo_participante="Árbitro")
        if dlg.exec() != QDialog.Accepted:
            return

        data = dlg.get_data()
        tipo = str(data.get("tipo") or "")
        if tipo == "Jugador":
            self._insertar_jugador(data)
            try:
                self.ui.tabWidgetParticipantes.setCurrentWidget(self.ui.tabJugadores)
            except Exception:
                pass
            return

        self._insertar_arbitro(data)

    def _editar_arbitro(self) -> None:
        row = self._selected_row(self.ui.tblArbitros)
        if row is None:
            QMessageBox.information(self.view, "Editar árbitro", "Seleccione un árbitro primero.")
            return

        rec = self.model_arbitros.record(row)
        arbitro_id = int(rec.value("id"))
        initial = {
            "id": arbitro_id,
            "tipo": "Árbitro",
            "nombre": str(rec.value("nombre")),
            "fecha_nacimiento": str(rec.value("fecha_nacimiento")),
            "curso": str(rec.value("curso")),
            "nivel": str(rec.value("nivel") or ""),
            "observaciones": str(rec.value("observaciones") or ""),
        }

        dlg = DialogParticipanteView(self.view, participante_data=initial, tipo_participante="Árbitro")
        if dlg.exec() != QDialog.Accepted:
            return

        data = dlg.get_data()
        if str(data.get("tipo")) != "Árbitro":
            QMessageBox.warning(self.view, "Participantes", "No se puede convertir un árbitro en jugador desde aquí.")
            return

        if self._persona_existe_en_tabla(
            "jugadores",
            nombre=str(data["nombre"]),
            fecha_nacimiento=str(data["fecha_nacimiento"]),
            curso=str(data["curso"]),
            ignore_id=None,
        ):
            QMessageBox.warning(
                self.view,
                "Validación",
                "Un árbitro no puede ser jugador.\n"
                "Ya existe un jugador con el mismo nombre, fecha de nacimiento y curso.",
            )
            return

        rec.setValue("nombre", data["nombre"])
        rec.setValue("fecha_nacimiento", data["fecha_nacimiento"])
        rec.setValue("curso", data["curso"])
        rec.setValue("nivel", data.get("nivel", ""))
        rec.setValue("observaciones", data.get("observaciones", ""))

        self.model_arbitros.setRecord(row, rec)
        if not self._submit_or_show_error(self.model_arbitros, "Error al actualizar árbitro"):
            return
        self.model_arbitros.select()

    def _eliminar_arbitro(self) -> None:
        row = self._selected_row(self.ui.tblArbitros)
        if row is None:
            QMessageBox.information(self.view, "Eliminar árbitro", "Seleccione un árbitro primero.")
            return

        nombre = str(self.model_arbitros.record(row).value("nombre"))
        if (
            QMessageBox.question(
                self.view,
                "Confirmar eliminación",
                f"¿Eliminar el árbitro '{nombre}'?",
                QMessageBox.Yes | QMessageBox.No,
            )
            != QMessageBox.Yes
        ):
            return

        self.model_arbitros.removeRow(row)
        if not self._submit_or_show_error(self.model_arbitros, "Error al eliminar árbitro"):
            return
        self.model_arbitros.select()
