from __future__ import annotations

"""Controlador de Equipos.

Aquí agrupo toda la lógica relacionada con la pantalla de **Equipos** para que el
controlador principal no sea un "mega-archivo".

Mi objetivo con este módulo es:
- Mantener la separación de responsabilidades (MVC).
- Dejar el controlador principal como orquestador/navegación.
- Encapsular reglas y validaciones específicas de equipos.

Notas de diseño (pensado para DI):
- La Vista (Qt Designer) solo pinta y expone widgets.
- Yo (Controlador) conecto señales, valido, y persisto.
- La BD está desacoplada en models/, y yo la uso vía QtSql.
"""

from dataclasses import dataclass
from pathlib import Path
import shutil
import uuid

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtSql import QSqlDatabase, QSqlQuery, QSqlRecord, QSqlTableModel
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QStyledItemDelegate,
    QStyle,
    QStyleOptionViewItem,
    QTableView,
)
from PySide6.QtSvg import QSvgRenderer

from views.dialogs.vista_dialogo_gestionar_jugadores_equipo import DialogGestionJugadoresEquipoView
from views.dialogs.vista_dialogo_equipo import DialogEquipoView

from models.schemas.constantes import CURSOS
from controllers.base import ControladorMixin
from torneobd_lib.paths import resource_root, storage_root


class DelegadoLogoEquipo(QStyledItemDelegate):
    """Pinto una miniatura del escudo (SVG) en la columna `equipos.logo`.

    Importante:
    - El proyecto guarda rutas relativas (portable): `resources/...` o `data/...`.
    - Solo renderizo SVG (requisito del proyecto).
    """

    def __init__(
        self,
        parent=None,
        *,
        resource_dir: Path,
        data_dir: Path,
        size: int = 56,
    ):
        super().__init__(parent)
        self._resource_dir = resource_dir
        self._data_dir = data_dir
        self._size = max(16, int(size))
        # Cacheo por (ruta_relativa, size) para evitar renderizar el SVG en cada repintado.
        self._cache: dict[tuple[str, int], QPixmap] = {}

    def _to_abs(self, value: str) -> Path:
        # Como guardo relpaths portables, aquí los resuelvo contra el root real.
        p = value.replace("\\", "/")
        if p.startswith("resources/"):
            return (self._resource_dir / p).resolve()
        if p.startswith("data/"):
            return (self._data_dir / p).resolve()
        return Path(p).resolve()

    def paint(self, painter: QPainter, option, index) -> None:  # type: ignore[override]
        # 1) Dibujo el fondo/selección estándar de Qt sin texto.
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        opt.text = ""
        style = opt.widget.style() if opt.widget is not None else QApplication.style()
        style.drawControl(QStyle.CE_ItemViewItem, opt, painter, opt.widget)

        # 2) Leo el valor (relpath) y valido.
        raw = index.data(Qt.DisplayRole)
        rel = "" if raw is None else str(raw).strip()
        if not rel:
            return
        if not rel.lower().endswith(".svg"):
            # Requisito: solo SVG. Si llega otra cosa, no pinto nada.
            return

        # 3) Renderizo (o reutilizo de cache).
        key = rel.replace("\\", "/")
        cache_key = (key, self._size)
        pix = self._cache.get(cache_key)
        if pix is None:
            abs_path = self._to_abs(rel)
            if not abs_path.exists():
                return
            renderer = QSvgRenderer(str(abs_path))
            if not renderer.isValid():
                return
            pix = QPixmap(self._size, self._size)
            pix.fill(Qt.transparent)
            p = QPainter(pix)
            renderer.render(p)
            p.end()
            self._cache[cache_key] = pix

        # 4) Centro la miniatura dentro de la celda.
        r = option.rect
        x = r.left() + (r.width() - pix.width()) // 2
        y = r.top() + (r.height() - pix.height()) // 2
        painter.drawPixmap(x, y, pix)

    def sizeHint(self, option, index):  # type: ignore[override]
        s = super().sizeHint(option, index)
        s.setHeight(max(s.height(), self._size + 12))
        return s


@dataclass(frozen=True)
class _EquipoSeleccionado:
    """Yo uso esta estructura para trabajar cómodo con el equipo seleccionado."""

    id: int
    nombre: str
    estado: str


class ControladorEquipos(ControladorMixin):
    """Subcontrolador centrado en la pantalla de Equipos.

    Yo me encargo de:
    - Conectar los botones CRUD de Equipos.
    - Gestionar jugadores del equipo.
    - Validar/desvalidar equipos (reglas de negocio).
    - Gestionar escudos/logos portables (catálogo + subidas SVG).

    Para mantenerlo simple, recibo el `view`, `db` y los modelos QtSql desde el
    controlador principal.
    """

    def __init__(
        self,
        *,
        view,
        db: QSqlDatabase,
        model_equipos: QSqlTableModel,
        model_jugadores: QSqlTableModel,
        fs_root: callable,
    ):
        self.view = view
        self.ui = view.ui
        self.db = db
        self.model_equipos = model_equipos
        self.model_jugadores = model_jugadores

        # Dependencias pequeñas que no quiero duplicar fuera.
        self._fs_root = fs_root

        # Widgets añadidos en runtime (no dependo del .ui para estos extras).
        self.lbl_estado_equipo: QLabel | None = None
        self.btn_validar_equipo: QPushButton | None = None

    # -----------------------------------------------------------------
    # Inicialización UI (extras)
    # -----------------------------------------------------------------
    def inicializar_ui_extras(self) -> None:
        """Creo widgets extra y los conecto.

        - Muestro un label con el estado del equipo seleccionado.
        - Añado un botón de Validar/Desvalidar.
        """

        # Etiqueta de estado (entre tabla y botones)
        self.lbl_estado_equipo = QLabel("Estado: —", self.view)
        self.lbl_estado_equipo.setObjectName("lblEstadoEquipo")
        try:
            self.ui.layoutEquipos.insertWidget(2, self.lbl_estado_equipo)
        except Exception:
            self.ui.layoutEquipos.addWidget(self.lbl_estado_equipo)

        # Botón de validación
        self.btn_validar_equipo = QPushButton("Validar equipo", self.view)
        self.ui.layoutBotonesEquipos.addWidget(self.btn_validar_equipo)

        # Actualizo etiqueta al cambiar selección
        sel = self.ui.tblEquipos.selectionModel()
        if sel is not None:
            sel.selectionChanged.connect(lambda *_: self._actualizar_estado_equipo_seleccionado())

        self._actualizar_estado_equipo_seleccionado()

    def conectar_botones(self) -> None:
        """Conecto señales de la pantalla de Equipos."""

        self.ui.btnAddEquipo.clicked.connect(self.nuevo_equipo)
        self.ui.btnEditEquipo.clicked.connect(self.editar_equipo)
        self.ui.btnDelEquipo.clicked.connect(self.eliminar_equipo)
        self.ui.btnGestionJugadoresEquipo.clicked.connect(self.gestionar_jugadores_equipo)

        if self.btn_validar_equipo is not None:
            self.btn_validar_equipo.clicked.connect(self.validar_o_desvalidar_equipo)

    # -----------------------------------------------------------------
    # Utilidades de selección / modelos
    # -----------------------------------------------------------------
    def _record_to_dict(self, record: QSqlRecord) -> dict:
        data: dict[str, object] = {}
        for i in range(record.count()):
            data[record.fieldName(i)] = record.value(i)
        return data

    def _equipo_seleccionado(self) -> _EquipoSeleccionado | None:
        row = self._selected_row(self.ui.tblEquipos)
        if row is None:
            return None
        rec = self.model_equipos.record(row)
        return _EquipoSeleccionado(
            id=int(rec.value("id")),
            nombre=str(rec.value("nombre")),
            estado=str(rec.value("estado") or "BORRADOR"),
        )

    def _actualizar_estado_equipo_seleccionado(self) -> None:
        # Si no hay selección, dejo la UI en estado neutral.
        row = self._selected_row(self.ui.tblEquipos)
        if row is None:
            if self.lbl_estado_equipo is not None:
                self.lbl_estado_equipo.setText("Estado: —")
            self.ui.btnGestionJugadoresEquipo.setEnabled(False)
            if self.btn_validar_equipo is not None:
                self.btn_validar_equipo.setEnabled(False)
                self.btn_validar_equipo.setText("Validar equipo")
            return

        rec = self.model_equipos.record(row)
        estado = str(rec.value("estado") or "BORRADOR")
        if self.lbl_estado_equipo is not None:
            self.lbl_estado_equipo.setText(f"Estado: {estado}")

        # Gestionar jugadores solo en BORRADOR.
        self.ui.btnGestionJugadoresEquipo.setEnabled(estado != "VALIDADO")

        if self.btn_validar_equipo is not None:
            self.btn_validar_equipo.setEnabled(True)
            self.btn_validar_equipo.setText("Desvalidar equipo" if estado == "VALIDADO" else "Validar equipo")

    # -----------------------------------------------------------------
    # Diálogo y escudos/logos (portable)
    # -----------------------------------------------------------------
    def _equipo_dialog(self, initial: dict | None = None) -> dict | None:
        """Abro el diálogo de equipo, con catálogo filtrado por disponibilidad."""

        catalog_options = self._escudos_catalog_allowed(
            current_logo=str((initial or {}).get("logo") or ""),
            current_id=(initial or {}).get("id"),
        )
        dlg = DialogEquipoView(self.view, cursos=CURSOS, catalog_escudos=catalog_options, initial=initial)
        if dlg.exec() != QDialog.Accepted:
            return None
        return dlg.get_data()

    def _escudos_catalog_dir(self) -> Path:
        return resource_root() / "resources" / "escudos"

    def _escudos_custom_dir(self) -> Path:
        return storage_root("TorneoFutbol") / "data" / "escudos_custom"

    def _escudos_catalog_used(self) -> set[str]:
        """Devuelvo qué escudos del catálogo ya están asignados.

        Regla del proyecto: la exclusividad solo aplica al catálogo.
        """

        used: set[str] = set()
        q = QSqlQuery(self.db)
        if not q.exec("SELECT logo FROM equipos WHERE logo IS NOT NULL AND logo LIKE 'resources/escudos/%';"):
            return used
        while q.next():
            v = str(q.value(0) or "").strip()
            if v:
                used.add(v.replace("\\", "/"))
        return used

    def _escudos_catalog_allowed(self, *, current_logo: str, current_id=None) -> list[str]:
        """Devuelvo relpaths del catálogo que están libres (no usados por otros equipos)."""

        catalog_dir = self._escudos_catalog_dir()
        if not catalog_dir.exists():
            return []

        all_svgs = sorted(p.name for p in catalog_dir.glob("*.svg"))
        all_rel = [f"resources/escudos/{name}" for name in all_svgs]

        used = self._escudos_catalog_used()
        cur = (current_logo or "").replace("\\", "/")
        if cur and cur in used:
            used.remove(cur)

        return [r for r in all_rel if r not in used]

    def _is_catalog_escudo(self, logo: str | None) -> bool:
        if not logo:
            return False
        p = str(logo).replace("\\", "/")
        return p.startswith("resources/escudos/") and p.lower().endswith(".svg")

    def _catalog_escudo_is_free(self, *, logo: str, ignore_equipo_id: int | None = None) -> bool:
        q = QSqlQuery(self.db)
        if ignore_equipo_id is None:
            q.prepare("SELECT COUNT(*) FROM equipos WHERE logo = :logo;")
        else:
            q.prepare("SELECT COUNT(*) FROM equipos WHERE logo = :logo AND id <> :id;")
            q.bindValue(":id", int(ignore_equipo_id))
        q.bindValue(":logo", logo)
        if not q.exec() or not q.next():
            return False
        return int(q.value(0) or 0) == 0

    def _copy_custom_svg(self, source_path: str) -> str:
        """Copio un SVG subido a data/escudos_custom/ y guardo el relpath.

        Así me aseguro de que el proyecto es portable: no dependo de rutas del PC.
        """

        src = Path(source_path)
        if src.suffix.lower() != ".svg":
            raise ValueError("Solo SVG")

        dst_dir = self._escudos_custom_dir()
        dst_dir.mkdir(parents=True, exist_ok=True)

        # Normalizo nombre para evitar caracteres raros y colisiones.
        try:
            stem = "".join(ch for ch in src.stem if ch.isalnum() or ch in ("_", "-"))[:32] or "logo"
        except Exception:
            stem = "logo"

        fname = f"{stem}_{uuid.uuid4().hex}.svg"
        dst = dst_dir / fname
        shutil.copy2(src, dst)

        return f"data/escudos_custom/{fname}"

    # -----------------------------------------------------------------
    # CRUD: Equipos
    # -----------------------------------------------------------------
    def nuevo_equipo(self) -> None:
        data = self._equipo_dialog(initial=None)
        if not data:
            return

        logo = data.get("logo")
        logo_upload = data.get("logo_upload_source")
        if logo_upload:
            try:
                logo = self._copy_custom_svg(str(logo_upload))
            except Exception:
                QMessageBox.warning(self.view, "Logo", "No se pudo guardar el logo. Asegúrate de que es un SVG válido.")
                return

        # Regla: exclusividad solo para catálogo.
        if self._is_catalog_escudo(str(logo) if logo else None):
            if not self._catalog_escudo_is_free(logo=str(logo)):
                QMessageBox.warning(self.view, "Escudo", "Ese escudo del catálogo ya está asignado a otro equipo.")
                return

        rec = self.model_equipos.record()
        rec.setValue("nombre", data["nombre"])
        rec.setValue("curso", data["curso"])
        rec.setValue("color_camiseta", data.get("color_camiseta", ""))
        rec.setValue("logo", logo)

        estado_idx = self.model_equipos.fieldIndex("estado")
        if estado_idx >= 0:
            rec.setValue("estado", "BORRADOR")

        # Importante: `equipos.num_jugadores` es NOT NULL (lo mantienen triggers).
        # Si inserto un record con el campo sin valor, Qt puede intentar meter NULL y fallar.
        num_idx = self.model_equipos.fieldIndex("num_jugadores")
        if num_idx >= 0:
            rec.setValue("num_jugadores", 0)

        self.model_equipos.insertRecord(-1, rec)
        if not self._submit_or_show_error(self.model_equipos, "Error al guardar equipo"):
            return

        self.model_equipos.select()
        self._actualizar_estado_equipo_seleccionado()

    def editar_equipo(self) -> None:
        row = self._selected_row(self.ui.tblEquipos)
        if row is None:
            QMessageBox.information(self.view, "Editar equipo", "Seleccione un equipo primero.")
            return

        record = self.model_equipos.record(row)
        initial = self._record_to_dict(record)

        data = self._equipo_dialog(initial=initial)
        if not data:
            return

        logo = data.get("logo")
        logo_upload = data.get("logo_upload_source")
        if logo_upload:
            try:
                logo = self._copy_custom_svg(str(logo_upload))
            except Exception:
                QMessageBox.warning(self.view, "Logo", "No se pudo guardar el logo. Asegúrate de que es un SVG válido.")
                return

        if self._is_catalog_escudo(str(logo) if logo else None):
            ignore_id = int(initial.get("id") or 0) or None
            if not self._catalog_escudo_is_free(logo=str(logo), ignore_equipo_id=ignore_id):
                QMessageBox.warning(self.view, "Escudo", "Ese escudo del catálogo ya está asignado a otro equipo.")
                return

        record.setValue("nombre", data["nombre"])
        record.setValue("curso", data["curso"])
        record.setValue("color_camiseta", data.get("color_camiseta", ""))
        record.setValue("logo", logo)

        self.model_equipos.setRecord(row, record)
        if not self._submit_or_show_error(self.model_equipos, "Error al actualizar equipo"):
            return

        self.model_equipos.select()
        self._actualizar_estado_equipo_seleccionado()

    def eliminar_equipo(self) -> None:
        row = self._selected_row(self.ui.tblEquipos)
        if row is None:
            QMessageBox.information(self.view, "Eliminar equipo", "Seleccione un equipo primero.")
            return

        nombre = str(self.model_equipos.record(row).value("nombre"))
        if (
            QMessageBox.question(
                self.view,
                "Confirmar eliminación",
                f"¿Eliminar el equipo '{nombre}'?\n\n"
                "Los jugadores de ese equipo quedarán SIN equipo (equipo_id = NULL).",
                QMessageBox.Yes | QMessageBox.No,
            )
            != QMessageBox.Yes
        ):
            return

        self.model_equipos.removeRow(row)
        if not self._submit_or_show_error(self.model_equipos, "Error al eliminar equipo"):
            return

        self.model_equipos.select()
        self.model_jugadores.select()
        self._actualizar_estado_equipo_seleccionado()

    def gestionar_jugadores_equipo(self) -> None:
        selected = self._equipo_seleccionado()
        if not selected:
            QMessageBox.information(self.view, "Gestionar jugadores", "Seleccione un equipo primero.")
            return

        if selected.estado == "VALIDADO":
            QMessageBox.information(
                self.view,
                "Equipo validado",
                "Este equipo está VALIDADO. Desvalídalo para poder modificar jugadores.",
            )
            return

        # Curso del equipo (lo uso para filtrar y validar asignaciones).
        row = self._selected_row(self.ui.tblEquipos)
        curso_equipo = ""
        if row is not None:
            curso_equipo = str(self.model_equipos.record(row).value("curso") or "")

        dlg = DialogGestionJugadoresEquipoView(
            self.view,
            db=self.db,
            equipo_id=selected.id,
            equipo_nombre=selected.nombre,
            equipo_curso=curso_equipo,
            editable=True,
        )
        dlg.exec()
        self.model_jugadores.select()
        self._actualizar_estado_equipo_seleccionado()

    def validar_o_desvalidar_equipo(self) -> None:
        selected = self._equipo_seleccionado()
        if not selected:
            return

        if selected.estado == "VALIDADO":
            if (
                QMessageBox.question(
                    self.view,
                    "Desvalidar equipo",
                    f"¿Desvalidar el equipo '{selected.nombre}'?\n\n"
                    "Volverá a estado BORRADOR y podrá modificarse.",
                    QMessageBox.Yes | QMessageBox.No,
                )
                != QMessageBox.Yes
            ):
                return

            q = QSqlQuery(self.db)
            q.prepare("UPDATE equipos SET estado = 'BORRADOR' WHERE id = :id;")
            q.bindValue(":id", selected.id)
            if not q.exec():
                QMessageBox.critical(self.view, "Error", q.lastError().text())
                return

            self.model_equipos.select()
            self._actualizar_estado_equipo_seleccionado()
            return

        # Validar (requisitos mínimos)
        q = QSqlQuery(self.db)

        q.prepare("SELECT COUNT(*) FROM jugadores WHERE equipo_id = :id;")
        q.bindValue(":id", selected.id)
        if not q.exec() or not q.next():
            QMessageBox.critical(self.view, "Error", q.lastError().text())
            return
        total = int(q.value(0))

        q.prepare("SELECT COUNT(*) FROM jugadores WHERE equipo_id = :id AND posicion = 'Portero';")
        q.bindValue(":id", selected.id)
        if not q.exec() or not q.next():
            QMessageBox.critical(self.view, "Error", q.lastError().text())
            return
        porteros = int(q.value(0))

        # Coherencia de curso: todos los jugadores deben coincidir con el curso del equipo.
        q.prepare(
            "SELECT COUNT(*) FROM jugadores "
            "WHERE equipo_id = :id AND curso <> (SELECT curso FROM equipos WHERE id = :id);"
        )
        q.bindValue(":id", selected.id)
        if not q.exec() or not q.next():
            QMessageBox.critical(self.view, "Error", q.lastError().text())
            return
        jugadores_fuera_de_curso = int(q.value(0))

        problemas: list[str] = []
        if total != 9:
            problemas.append(f"Debe tener exactamente 9 jugadores (tiene {total}).")
        if porteros != 1:
            problemas.append(f"Debe tener exactamente 1 portero (tiene {porteros}).")
        if jugadores_fuera_de_curso != 0:
            problemas.append("Hay jugadores cuyo curso no coincide con el del equipo.")

        if problemas:
            QMessageBox.warning(self.view, "No se puede validar", "\n".join(problemas))
            return

        q.prepare("UPDATE equipos SET estado = 'VALIDADO' WHERE id = :id;")
        q.bindValue(":id", selected.id)
        if not q.exec():
            QMessageBox.critical(self.view, "Error", q.lastError().text())
            return

        self.model_equipos.select()
        self._actualizar_estado_equipo_seleccionado()
        QMessageBox.information(self.view, "Equipo validado", f"El equipo '{selected.nombre}' está VALIDADO.")
