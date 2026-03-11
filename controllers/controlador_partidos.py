from __future__ import annotations

"""Subcontrolador de Partidos.

Yo he separado aquí toda la lógica relacionada con Partidos para no inflar el
controlador principal.

Qué llevo yo aquí:
- CRUD de Partidos (nuevo/editar/eliminar) usando queries SQL (más fiable con modelos relacionales).
- Validación de reglas del torneo (fechas por ronda, árbitros, slots mañana/tarde, etc.).
- Lecturas auxiliares para el cuadro de eliminatorias (ganadores, partidos por ronda).

Qué dejo fuera:
- El pintado del cuadro en la pantalla de Inicio (eso es UI pura y lo mantiene el controlador principal).
"""

import logging

from PySide6.QtCore import QCoreApplication, QDate, QDateTime, QTime, Qt

logger = logging.getLogger(__name__)
from PySide6.QtSql import QSqlQuery, QSqlRelationalTableModel, QSqlTableModel
from PySide6.QtWidgets import QDialog, QInputDialog, QMessageBox, QStyledItemDelegate, QTableView

from controllers.base import ControladorMixin
from views.dialogs.vista_dialogo_partido import DialogPartidoView, SimpleChoice


class _DelegadoFechaHoraPartidos(QStyledItemDelegate):
    """Yo formateo `partidos.fecha_hora` para mostrar DD/MM/AA-Hh:Mm.

    Importante: en la BD sigo guardando ISODate para que funcionen bien los `date()`/`time()`.
    """

    def displayText(self, value, locale):  # type: ignore[override]
        raw = "" if value is None else str(value)
        dt = QDateTime.fromString(raw, Qt.ISODate)
        if dt.isValid():
            return dt.toString("dd/MM/yy-H'h':mm")

        # Compatibilidad por si llega algún dato con formato antiguo visible.
        dt2 = QDateTime.fromString(raw, "dd/MM/yyyy-HH:mm")
        if dt2.isValid():
            return dt2.toString("dd/MM/yy-H'h':mm")

        return raw


class ControladorPartidos(ControladorMixin):
    """Yo encapsulo todo lo que tiene que ver con Partidos."""

    def __init__(
        self,
        *,
        view,
        db,
        model_partidos: QSqlRelationalTableModel,
        model_arbitros: QSqlTableModel,
    ) -> None:
        self.view = view
        self.db = db
        self.model_partidos = model_partidos
        self.model_arbitros = model_arbitros

    # -----------------------------------------------------------------
    # Conexiones UI
    # -----------------------------------------------------------------
    def conectar_botones(self) -> None:
        ui = self.view.ui
        ui.btnAddPartido.clicked.connect(self._nuevo_partido)
        ui.btnEditPartido.clicked.connect(self._editar_partido)
        ui.btnDelPartido.clicked.connect(self._eliminar_partido)

        # Temporizador (integrado en runtime en la página de Partidos)
        self._conectar_temporizador_partidos()

        # Formateo visible de la columna fecha/hora en la tabla de Partidos.
        try:
            idx_fecha = self.model_partidos.fieldIndex("fecha_hora")
            if idx_fecha >= 0:
                ui.tblPartidos.setItemDelegateForColumn(idx_fecha, _DelegadoFechaHoraPartidos(ui.tblPartidos))
        except Exception:
            pass

    def _conectar_temporizador_partidos(self) -> None:
        ui = self.view.ui
        reloj = getattr(self.view, "reloj_partidos", None)
        if reloj is None:
            return

        btn_config = getattr(ui, "btnConfigTemporizadorPartidos", None)
        btn_start = getattr(ui, "btnStartTemporizadorPartidos", None)
        btn_pause = getattr(ui, "btnPauseTemporizadorPartidos", None)
        btn_reset = getattr(ui, "btnResetTemporizadorPartidos", None)

        if btn_config is None or btn_start is None or btn_pause is None or btn_reset is None:
            return

        def configurar() -> None:
            minutos, ok = QInputDialog.getInt(
                self.view,
                QCoreApplication.translate("App", "Temporizador"),
                QCoreApplication.translate("App", "Duración (minutos):"),
                10,
                1,
                240,
                1,
            )
            if not ok:
                return

            reloj.set_mode("temporizador")
            reloj.set_duration(int(minutos) * 60)

            try:
                btn_start.setEnabled(True)
                btn_pause.setEnabled(True)
                btn_reset.setEnabled(True)
            except Exception:
                pass

        btn_config.clicked.connect(configurar)
        btn_start.clicked.connect(reloj.start)
        btn_pause.clicked.connect(reloj.pause)
        btn_reset.clicked.connect(reloj.reset)

        # Aviso visual al terminar.
        def _avisar_fin() -> None:
            QMessageBox.information(
                self.view,
                QCoreApplication.translate("App", "Temporizador"),
                QCoreApplication.translate("App", "¡Tiempo!"),
            )

        try:
            reloj.timerFinished.connect(_avisar_fin)
        except Exception:
            try:
                reloj.finished.connect(_avisar_fin)
            except Exception:
                logger.debug("No se pudo conectar señal de fin del temporizador", exc_info=True)

    # -----------------------------------------------------------------
    # API de eliminatorias (para Inicio)
    # -----------------------------------------------------------------
    def get_arbitro_por_defecto_id(self) -> int | None:
        q = QSqlQuery(self.db)
        if not q.exec("SELECT id FROM arbitros ORDER BY id LIMIT 1;"):
            return None
        if not q.next():
            return None
        return int(q.value(0))

    def equipos_validados(self) -> list[SimpleChoice]:
        """Yo devuelvo equipos disponibles para competir (estado VALIDADO)."""

        q = QSqlQuery(self.db)
        if not q.exec("SELECT id, nombre FROM equipos WHERE estado = 'VALIDADO' ORDER BY nombre;"):
            return []

        choices: list[SimpleChoice] = []
        while q.next():
            choices.append(SimpleChoice(int(q.value(0)), str(q.value(1))))
        return choices

    def count_partidos_ronda(self, ronda: str) -> int:
        q = QSqlQuery(self.db)
        q.prepare("SELECT COUNT(*) FROM partidos WHERE ronda = :r;")
        q.bindValue(":r", str(ronda))
        if not q.exec() or not q.next():
            return 0
        return int(q.value(0))

    def ensure_octavos(self, equipos: list[SimpleChoice], arbitro_id: int) -> None:
        """Yo genero Octavos si aún no existen (16 equipos VALIDADO)."""

        if self.count_partidos_ronda("Octavos") > 0:
            return

        for i in range(0, 16, 2):
            local_id = equipos[i].id
            visit_id = equipos[i + 1].id
            self._insert_partido_auto("Octavos", local_id, visit_id)

        self.model_partidos.select()

    def ensure_siguientes_rondas(self, arbitro_id: int) -> None:
        """Yo avanzo rondas cuando ya hay ganadores en la ronda anterior."""

        # Octavos -> Cuartos
        octavos = self.fetch_partidos_ronda("Octavos")
        oct_winners = [self.winner_id(m) for m in octavos]
        if len(octavos) == 8 and all(w is not None for w in oct_winners) and self.count_partidos_ronda("Cuartos") == 0:
            winners = [int(w) for w in oct_winners if w is not None]
            for i in range(0, 8, 2):
                self._insert_partido_auto("Cuartos", winners[i], winners[i + 1])
            self.model_partidos.select()

        # Cuartos -> Semis
        cuartos = self.fetch_partidos_ronda("Cuartos")
        cua_winners = [self.winner_id(m) for m in cuartos]
        if len(cuartos) == 4 and all(w is not None for w in cua_winners) and self.count_partidos_ronda("Semis") == 0:
            winners = [int(w) for w in cua_winners if w is not None]
            for i in range(0, 4, 2):
                self._insert_partido_auto("Semis", winners[i], winners[i + 1])
            self.model_partidos.select()

        # Semis -> Final
        semis = self.fetch_partidos_ronda("Semis")
        sem_winners = [self.winner_id(m) for m in semis]
        if len(semis) == 2 and all(w is not None for w in sem_winners) and self.count_partidos_ronda("Final") == 0:
            winners = [int(w) for w in sem_winners if w is not None]
            self._insert_partido_auto("Final", winners[0], winners[1])
            self.model_partidos.select()

    def fetch_partidos_ronda(self, ronda: str) -> list[dict[str, object]]:
        q = QSqlQuery(self.db)
        q.prepare(
            "SELECT p.id, p.equipo_local_id, el.nombre, p.goles_local, p.equipo_visitante_id, ev.nombre, p.goles_visitante, p.jugado "
            "FROM partidos p "
            "JOIN equipos el ON el.id = p.equipo_local_id "
            "JOIN equipos ev ON ev.id = p.equipo_visitante_id "
            "WHERE p.ronda = :r "
            "ORDER BY p.id;"
        )
        q.bindValue(":r", str(ronda))
        if not q.exec():
            return []

        rows: list[dict[str, object]] = []
        while q.next():
            rows.append(
                {
                    "id": int(q.value(0)),
                    "equipo_local_id": int(q.value(1)),
                    "equipo_local_nombre": str(q.value(2)),
                    "goles_local": int(q.value(3)),
                    "equipo_visitante_id": int(q.value(4)),
                    "equipo_visitante_nombre": str(q.value(5)),
                    "goles_visitante": int(q.value(6)),
                    "jugado": int(q.value(7) or 0),
                }
            )
        return rows

    def winner_id(self, partido: dict[str, object]) -> int | None:
        """Yo calculo el ganador (solo si `jugado=1` y no hay empate)."""

        if int(partido.get("jugado", 0) or 0) != 1:
            return None

        gl = int(partido.get("goles_local", 0) or 0)
        gv = int(partido.get("goles_visitante", 0) or 0)
        if gl == 0 and gv == 0:
            return None
        if gl == gv:
            return None
        if gl > gv:
            return int(partido["equipo_local_id"])
        return int(partido["equipo_visitante_id"])

    # -----------------------------------------------------------------
    # Reglas y autoprogramación
    # -----------------------------------------------------------------
    def _arbitro_ids(self) -> list[int]:
        q = QSqlQuery(self.db)
        if not q.exec("SELECT id FROM arbitros ORDER BY id;"):
            return []
        ids: list[int] = []
        while q.next():
            ids.append(int(q.value(0)))
        return ids

    def _slot_from_datetime(self, dt: QDateTime) -> str:
        return "M" if dt.time() < QTime(14, 0) else "T"

    def _insert_partido_auto(self, ronda: str, equipo_local_id: int, equipo_visitante_id: int) -> None:
        arbitros = self._arbitro_ids()
        if not arbitros:
            return

        base_date = QDate.currentDate()
        q = QSqlQuery(self.db)
        if q.exec("SELECT MAX(date(fecha_hora)) FROM partidos;") and q.next() and q.value(0):
            try:
                last = QDate.fromString(str(q.value(0)), "yyyy-MM-dd")
                if last.isValid() and last >= base_date:
                    base_date = last
            except Exception:
                pass

        slots = [("M", QTime(10, 0)), ("T", QTime(17, 0))]

        for day_offset in range(0, 30):
            d = base_date.addDays(day_offset)
            for _, t in slots:
                dt = QDateTime(d, t)
                for arb_id in arbitros:
                    data = {
                        "ronda": ronda,
                        "fecha_hora": dt.toString(Qt.ISODate),
                        "equipo_local_id": equipo_local_id,
                        "equipo_visitante_id": equipo_visitante_id,
                        "arbitro_id": arb_id,
                        "goles_local": 0,
                        "goles_visitante": 0,
                        "jugado": 0,
                    }
                    err = self.validar_partido_rules(data, partido_id=None, silent=True)
                    if err is None:
                        ins = QSqlQuery(self.db)
                        ins.prepare(
                            "INSERT INTO partidos (ronda, fecha_hora, equipo_local_id, equipo_visitante_id, arbitro_id, goles_local, goles_visitante, jugado) "
                            "VALUES (:ronda, :fecha_hora, :local, :visit, :arb, 0, 0, 0);"
                        )
                        ins.bindValue(":ronda", ronda)
                        ins.bindValue(":fecha_hora", data["fecha_hora"])
                        ins.bindValue(":local", equipo_local_id)
                        ins.bindValue(":visit", equipo_visitante_id)
                        ins.bindValue(":arb", arb_id)
                        ins.exec()
                        return

    def validar_partido_rules(
        self,
        data: dict,
        *,
        partido_id: int | None,
        silent: bool = False,
    ) -> str | None:
        """Yo valido reglas de negocio para un partido."""

        try:
            ronda = str(data["ronda"])
            fecha_hora = str(data["fecha_hora"])
            local_id = int(data["equipo_local_id"])
            visit_id = int(data["equipo_visitante_id"])
            arbitro_id = int(data["arbitro_id"])
            goles_local = int(data.get("goles_local", 0) or 0)
            goles_visit = int(data.get("goles_visitante", 0) or 0)
            jugado = int(data.get("jugado", 0) or 0)
        except Exception:
            return "Datos de partido inválidos."

        if local_id == visit_id:
            return "El equipo visitante no puede competir contra sí mismo."

        if goles_local == goles_visit and not (goles_local == 0 and goles_visit == 0):
            return "No se admiten empates."

        if jugado == 1 and goles_local == 0 and goles_visit == 0:
            return "Si el partido está marcado como JUGADO, el marcador no puede ser 0-0."

        dt = QDateTime.fromString(fecha_hora, Qt.ISODate)
        if not dt.isValid():
            return "La fecha/hora del partido no es válida."

        prev_map = {"Cuartos": "Octavos", "Semis": "Cuartos", "Final": "Semis"}
        prev_ronda = prev_map.get(ronda)
        if prev_ronda:
            q_prev = QSqlQuery(self.db)
            q_prev.prepare("SELECT MAX(fecha_hora) FROM partidos WHERE ronda = :r;")
            q_prev.bindValue(":r", prev_ronda)
            if q_prev.exec() and q_prev.next():
                prev_max = str(q_prev.value(0) or "")
                prev_dt = QDateTime.fromString(prev_max, Qt.ISODate)
                if prev_dt.isValid() and dt < prev_dt:
                    return (
                        f"No puedes programar un partido de {ronda} antes de que termine {prev_ronda}.\n"
                        'Último {}: {}'.format(prev_ronda, prev_dt.toString("dd/MM/yy-H'h':mm"))
                    )

        slot = self._slot_from_datetime(dt)

        q = QSqlQuery(self.db)
        q.prepare("SELECT id, estado FROM equipos WHERE id IN (:l, :v);")
        q.bindValue(":l", local_id)
        q.bindValue(":v", visit_id)
        if not q.exec():
            return q.lastError().text()

        estados: dict[int, str] = {}
        while q.next():
            estados[int(q.value(0))] = str(q.value(1))

        if estados.get(local_id) != "VALIDADO" or estados.get(visit_id) != "VALIDADO":
            return "Solo pueden competir equipos VALIDADO."

        if ronda != "Octavos" and partido_id is None:
            elegibles_ids = {ch.id for ch in self.equipos_eligibles_para_ronda(ronda)}
            if local_id not in elegibles_ids or visit_id not in elegibles_ids:
                return "En esta ronda solo pueden competir ganadores (sin empate) de la ronda anterior."

        q.prepare(
            "SELECT COUNT(*) FROM partidos "
            "WHERE date(fecha_hora) = date(:fh) "
            "AND (CASE WHEN time(fecha_hora) < '14:00:00' THEN 'M' ELSE 'T' END) = :slot "
            "AND (:id IS NULL OR id <> :id);"
        )
        q.bindValue(":fh", fecha_hora)
        q.bindValue(":slot", slot)
        q.bindValue(":id", partido_id)
        if not q.exec() or not q.next():
            return q.lastError().text()
        if int(q.value(0)) > 0:
            franja = "mañana" if slot == "M" else "tarde"
            return f"Ya hay un partido programado por la {franja} ese día (máximo 2 al día: mañana y tarde)."

        q.prepare(
            "SELECT COUNT(*) FROM partidos "
            "WHERE date(fecha_hora) = date(:fh) AND arbitro_id = :a "
            "AND (:id IS NULL OR id <> :id);"
        )
        q.bindValue(":fh", fecha_hora)
        q.bindValue(":a", arbitro_id)
        q.bindValue(":id", partido_id)
        if not q.exec() or not q.next():
            return q.lastError().text()
        if int(q.value(0)) > 0:
            return "Un árbitro no puede arbitrar 2 veces el mismo día."

        q.prepare(
            "SELECT COUNT(*) FROM partidos "
            "WHERE ronda = :r "
            "AND (:id IS NULL OR id <> :id) "
            "AND ( :l IN (equipo_local_id, equipo_visitante_id) OR :v IN (equipo_local_id, equipo_visitante_id) );"
        )
        q.bindValue(":r", ronda)
        q.bindValue(":id", partido_id)
        q.bindValue(":l", local_id)
        q.bindValue(":v", visit_id)
        if not q.exec() or not q.next():
            return q.lastError().text()
        if int(q.value(0)) > 0:
            return "Un equipo no puede competir dos veces en la misma ronda."

        return None

    # -----------------------------------------------------------------
    # Elegibilidad + diálogo
    # -----------------------------------------------------------------
    def _choices_from_model(self, model: QSqlTableModel, id_field: str, text_field: str) -> list[SimpleChoice]:
        model.select()
        id_idx = model.fieldIndex(id_field)
        text_idx = model.fieldIndex(text_field)
        if id_idx < 0 or text_idx < 0:
            return []

        choices: list[SimpleChoice] = []
        for row in range(model.rowCount()):
            rec = model.record(row)
            choices.append(SimpleChoice(int(rec.value(id_idx)), str(rec.value(text_idx))))
        return choices

    def equipos_eligibles_para_ronda(self, ronda: str, *, ignore_partido_id: int | None = None) -> list[SimpleChoice]:
        """Yo calculo los equipos elegibles para la ronda indicada."""

        ronda = str(ronda)

        def _used_team_ids_for_round(r: str) -> set[int]:
            q_used = QSqlQuery(self.db)
            q_used.prepare(
                "SELECT equipo_local_id, equipo_visitante_id FROM partidos "
                "WHERE ronda = :r AND (:id IS NULL OR id <> :id);"
            )
            q_used.bindValue(":r", r)
            q_used.bindValue(":id", ignore_partido_id)
            if not q_used.exec():
                return set()
            used: set[int] = set()
            while q_used.next():
                used.add(int(q_used.value(0)))
                used.add(int(q_used.value(1)))
            return used

        if ronda == "Octavos":
            base = list(self.equipos_validados())
            used = _used_team_ids_for_round("Octavos")
            return [ch for ch in base if ch.id not in used]

        prev_map = {"Cuartos": "Octavos", "Semis": "Cuartos", "Final": "Semis"}
        prev = prev_map.get(ronda)
        if not prev:
            return []

        prev_matches = self.fetch_partidos_ronda(prev)
        winners = sorted({int(w) for w in (self.winner_id(m) for m in prev_matches) if w is not None})
        if not winners:
            return []

        used_this_round = _used_team_ids_for_round(ronda)
        winners = [w for w in winners if int(w) not in used_this_round]
        if not winners:
            return []

        # Consulta parametrizada para evitar SQL injection.
        placeholders = ",".join("?" for _ in winners)
        q = QSqlQuery(self.db)
        q.prepare(f"SELECT id, nombre FROM equipos WHERE id IN ({placeholders}) ORDER BY nombre;")
        for i, w in enumerate(winners):
            q.bindValue(i, int(w))
        if not q.exec():
            return []

        out: list[SimpleChoice] = []
        while q.next():
            out.append(SimpleChoice(id=int(q.value(0)), text=str(q.value(1))))
        return out

    def partido_initial_from_row(self, row: int) -> dict:
        """Yo leo el partido real desde SQLite usando el ID de la fila seleccionada."""

        model = self.model_partidos
        idx_id = model.fieldIndex("id")
        if idx_id < 0:
            return {}

        partido_id = model.data(model.index(row, idx_id), Qt.DisplayRole)
        try:
            partido_id_int = int(partido_id)
        except Exception:
            try:
                partido_id_int = int(model.record(row).value("id"))
            except Exception:
                return {}

        q = QSqlQuery(self.db)
        q.prepare(
            "SELECT id, ronda, fecha_hora, equipo_local_id, equipo_visitante_id, arbitro_id, goles_local, goles_visitante, jugado "
            "FROM partidos WHERE id = :id;"
        )
        q.bindValue(":id", partido_id_int)
        if not q.exec() or not q.next():
            return {}

        return {
            "id": int(q.value(0)),
            "ronda": str(q.value(1)),
            "fecha_hora": str(q.value(2)),
            "equipo_local_id": int(q.value(3)),
            "equipo_visitante_id": int(q.value(4)),
            "arbitro_id": int(q.value(5)),
            "goles_local": int(q.value(6) or 0),
            "goles_visitante": int(q.value(7) or 0),
            "jugado": int(q.value(8) or 0),
        }

    def _partido_dialog(self, initial: dict | None = None) -> dict | None:
        rondas = ["Octavos", "Cuartos", "Semis", "Final"]

        ignore_id: int | None = None
        if initial is not None:
            try:
                ignore_id = int(initial.get("id") or 0) or None
            except Exception:
                ignore_id = None

        equipos_por_ronda = {r: self.equipos_eligibles_para_ronda(r, ignore_partido_id=ignore_id) for r in rondas}

        min_fecha_por_ronda: dict[str, str] = {}
        prev_map = {"Cuartos": "Octavos", "Semis": "Cuartos", "Final": "Semis"}
        if initial is None:
            qmin = QSqlQuery(self.db)
            for ronda, prev in prev_map.items():
                qmin.prepare("SELECT MAX(fecha_hora) FROM partidos WHERE ronda = :r;")
                qmin.bindValue(":r", prev)
                if qmin.exec() and qmin.next():
                    max_iso = str(qmin.value(0) or "")
                    if max_iso:
                        min_fecha_por_ronda[ronda] = max_iso

        if initial is not None:
            try:
                ronda_ini = str(initial.get("ronda", "Octavos") or "Octavos")
                local_id = int(initial.get("equipo_local_id") or 0)
                visit_id = int(initial.get("equipo_visitante_id") or 0)
            except Exception:
                ronda_ini = "Octavos"
                local_id = 0
                visit_id = 0

            if ronda_ini == "Octavos":
                current_ids = {ch.id for ch in equipos_por_ronda.get("Octavos", [])}
                missing = [tid for tid in (local_id, visit_id) if tid and tid not in current_ids]
                if missing:
                    q = QSqlQuery(self.db)
                    # Consulta parametrizada para evitar SQL injection.
                    ph = ",".join("?" for _ in missing)
                    q.prepare(f"SELECT id, nombre FROM equipos WHERE id IN ({ph});")
                    for i, mid in enumerate(missing):
                        q.bindValue(i, int(mid))
                    if q.exec():
                        extra: list[SimpleChoice] = []
                        while q.next():
                            extra.append(SimpleChoice(id=int(q.value(0)), text=str(q.value(1))))
                        if extra:
                            equipos_por_ronda["Octavos"] = equipos_por_ronda.get("Octavos", []) + extra

        arbitros = list(self._choices_from_model(self.model_arbitros, "id", "nombre"))

        if not self.equipos_validados():
            QMessageBox.warning(self.view, "Partidos", "Debe tener al menos un equipo VALIDADO antes de crear partidos.")
            return None
        if not arbitros:
            QMessageBox.warning(self.view, "Partidos", "Debe crear al menos un árbitro antes de crear partidos.")
            return None

        dlg = DialogPartidoView(
            self.view,
            equipos_por_ronda=equipos_por_ronda,
            arbitros=arbitros,
            min_fecha_por_ronda=min_fecha_por_ronda,
            apply_min_fecha_limits=(initial is None),
            initial=initial,
        )
        if dlg.exec() != QDialog.Accepted:
            return None
        return dlg.get_data()

    # -----------------------------------------------------------------
    # CRUD
    # -----------------------------------------------------------------
    def _nuevo_partido(self) -> None:
        data = self._partido_dialog(initial=None)
        if not data:
            return

        err = self.validar_partido_rules(data, partido_id=None)
        if err is not None:
            QMessageBox.warning(self.view, "Partidos", err)
            return

        q = QSqlQuery(self.db)
        q.prepare(
            "INSERT INTO partidos (ronda, fecha_hora, equipo_local_id, equipo_visitante_id, arbitro_id, goles_local, goles_visitante, jugado) "
            "VALUES (:r, :fh, :l, :v, :a, :gl, :gv, :j);"
        )
        q.bindValue(":r", data["ronda"])
        q.bindValue(":fh", data["fecha_hora"])
        q.bindValue(":l", int(data["equipo_local_id"]))
        q.bindValue(":v", int(data["equipo_visitante_id"]))
        q.bindValue(":a", int(data["arbitro_id"]))
        q.bindValue(":gl", int(data.get("goles_local", 0) or 0))
        q.bindValue(":gv", int(data.get("goles_visitante", 0) or 0))
        q.bindValue(":j", int(data.get("jugado", 0) or 0))
        if not q.exec():
            QMessageBox.critical(self.view, "Error al guardar partido", q.lastError().text())
            return

        self.model_partidos.select()

    def _editar_partido(self) -> None:
        row = self._selected_row(self.view.ui.tblPartidos)
        if row is None:
            QMessageBox.information(self.view, "Editar partido", "Seleccione un partido primero.")
            return

        initial = self.partido_initial_from_row(row)
        data = self._partido_dialog(initial=initial)
        if not data:
            return

        partido_id = int(initial.get("id")) if initial.get("id") is not None else None
        err = self.validar_partido_rules(data, partido_id=partido_id)
        if err is not None:
            QMessageBox.warning(self.view, "Partidos", err)
            return

        q = QSqlQuery(self.db)
        q.prepare(
            "UPDATE partidos SET ronda = :r, fecha_hora = :fh, equipo_local_id = :l, equipo_visitante_id = :v, arbitro_id = :a, "
            "goles_local = :gl, goles_visitante = :gv, jugado = :j WHERE id = :id;"
        )
        q.bindValue(":r", data["ronda"])
        q.bindValue(":fh", data["fecha_hora"])
        q.bindValue(":l", int(data["equipo_local_id"]))
        q.bindValue(":v", int(data["equipo_visitante_id"]))
        q.bindValue(":a", int(data["arbitro_id"]))
        q.bindValue(":gl", int(data.get("goles_local", 0) or 0))
        q.bindValue(":gv", int(data.get("goles_visitante", 0) or 0))
        q.bindValue(":j", int(data.get("jugado", 0) or 0))
        q.bindValue(":id", partido_id)
        if not q.exec():
            QMessageBox.critical(self.view, "Error al actualizar partido", q.lastError().text())
            return

        self.model_partidos.select()

    def _eliminar_partido(self) -> None:
        row = self._selected_row(self.view.ui.tblPartidos)
        if row is None:
            QMessageBox.information(self.view, "Eliminar partido", "Seleccione un partido primero.")
            return

        if (
            QMessageBox.question(
                self.view,
                "Confirmar eliminación",
                "¿Eliminar el partido seleccionado?",
                QMessageBox.Yes | QMessageBox.No,
            )
            != QMessageBox.Yes
        ):
            return

        initial = self.partido_initial_from_row(row)
        partido_id = int(initial.get("id")) if initial.get("id") is not None else None
        if partido_id is None:
            QMessageBox.critical(self.view, "Error al eliminar partido", "No se pudo determinar el ID del partido.")
            return

        q = QSqlQuery(self.db)
        q.prepare("DELETE FROM partidos WHERE id = :id;")
        q.bindValue(":id", partido_id)
        if not q.exec():
            QMessageBox.critical(self.view, "Error al eliminar partido", q.lastError().text())
            return

        self.model_partidos.select()
