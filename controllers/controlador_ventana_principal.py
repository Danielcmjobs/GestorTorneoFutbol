from __future__ import annotations

"""Controlador principal (ventana principal).

Yo dejo este controlador como orquestador:
- Abro la BD y configuro modelos QtSql.
- Conecto la navegación del menú.
- Mantengo el pintado del cuadro de eliminatorias (Inicio).
- Delego el dominio de Equipos, Participantes y Partidos en subcontroladores.
"""

import os
import sys
from pathlib import Path

from PySide6.QtCore import QCoreApplication, Qt, QTranslator
from PySide6.QtGui import QActionGroup
from PySide6.QtSql import QSqlRelation, QSqlRelationalTableModel, QSqlTableModel
from PySide6.QtWidgets import QApplication, QAbstractItemView, QLabel, QMenu, QMessageBox, QTableView

from controllers.controlador_equipos import ControladorEquipos, DelegadoLogoEquipo
from controllers.controlador_informes import ControladorInformes
from controllers.controlador_participantes import ControladorParticipantes
from controllers.controlador_partidos import ControladorPartidos
from models.schemas.constantes import CURSOS
from torneobd_lib.paths import is_frozen, resource_root, storage_root
from torneobd_lib.database import init_db
from models.demo_seed import ensure_demo_seeded
from views.vista_ventana_principal import MainWindowView


class MainWindowController:
    """Orquestador de la app."""

    def __init__(self) -> None:
        self._translator = QTranslator()
        self._language: str = "es"
        self._lang_menu: QMenu | None = None
        self._action_lang_es = None
        self._action_lang_en = None

        self._resource_dir = resource_root()
        self._data_dir = storage_root("TorneoFutbol")

        # Yo uso este flag para evitar re-entradas: si `ensure_*` inserta/actualiza
        # partidos, el modelo puede emitir señales y volver a llamar a refrescar.
        self._refrescando_campeonato = False

        self.view = MainWindowView()
        self.db = init_db()

        self._init_language_menu()

        # Demo automática: solo en el EXE y solo en primer arranque (BD vacía).
        # Para desactivarlo puntualmente: define TORNEO_NO_DEMO=1.
        if is_frozen() and os.environ.get("TORNEO_NO_DEMO") != "1":
            try:
                ensure_demo_seeded(self.db)
            except Exception as e:
                # No rompemos el arranque por un seed fallido.
                try:
                    QMessageBox.warning(
                        self.view,
                        QCoreApplication.translate("App", "Demo"),
                        QCoreApplication.translate(
                            "App", "No se pudo generar la demo automática en el primer arranque."
                        )
                        + "\n\n"
                        + QCoreApplication.translate("App", "Detalle:")
                        + f" {e}",
                    )
                except Exception:
                    pass

        self._crear_modelos()
        self._configurar_tablas()

        # Subcontroladores (dominio separado)
        self.controlador_participantes = ControladorParticipantes(
            view=self.view,
            db=self.db,
            model_jugadores=self.model_jugadores,
            model_arbitros=self.model_arbitros,
        )
        self.controlador_participantes.conectar_botones()

        self.controlador_equipos = ControladorEquipos(
            view=self.view,
            db=self.db,
            model_equipos=self.model_equipos,
            model_jugadores=self.model_jugadores,
            fs_root=self._fs_root,
        )
        self.controlador_equipos.inicializar_ui_extras()
        self.controlador_equipos.conectar_botones()

        self.controlador_partidos = ControladorPartidos(
            view=self.view,
            db=self.db,
            model_partidos=self.model_partidos,
            model_arbitros=self.model_arbitros,
        )
        self.controlador_partidos.conectar_botones()

        # Subcontrolador de Informes PDF.
        self.controlador_informes = ControladorInformes(
            view=self.view,
            db=self.db,
            resource_dir=self._resource_dir,
        )

        # Navegación se conecta después de crear todos los subcontroladores
        # para que _agregar_accion_informes() pueda referenciar controlador_informes.
        self._conectar_navegacion()

        self._conectar_refrescos()
        self._poblar_creditos()

        # Pintado inicial del cuadro
        self._refrescar_estado_campeonato()

    def _init_language_menu(self) -> None:
        ui = self.view.ui
        menubar = getattr(ui, "menubar", None)
        if menubar is None:
            return

        lang_menu = QMenu(QCoreApplication.translate("App", "Idioma"), self.view)
        group = QActionGroup(self.view)
        group.setExclusive(True)

        action_es = lang_menu.addAction(QCoreApplication.translate("App", "Español"))
        action_es.setCheckable(True)
        action_es.setChecked(True)
        group.addAction(action_es)

        action_en = lang_menu.addAction(QCoreApplication.translate("App", "Inglés"))
        action_en.setCheckable(True)
        group.addAction(action_en)

        action_es.triggered.connect(lambda: self._set_language("es"))
        action_en.triggered.connect(lambda: self._set_language("en"))

        menubar.addMenu(lang_menu)

        self._lang_menu = lang_menu
        self._action_lang_es = action_es
        self._action_lang_en = action_en

    def _set_language(self, lang: str) -> None:
        lang = (lang or "").strip().lower()
        if lang not in ("es", "en"):
            return
        if lang == self._language:
            return

        app = QApplication.instance()
        if app is None:
            return

        # Quito el traductor anterior (si estaba instalado)
        try:
            app.removeTranslator(self._translator)
        except Exception:
            pass

        if lang == "en":
            qm_path = self._resource_dir / "resources" / "i18n" / "torneo_en.qm"
            if qm_path.exists() and self._translator.load(str(qm_path)):
                app.installTranslator(self._translator)

        self._language = lang

        # Fuerzo refresco inmediato de los textos ya construidos.
        try:
            self.view.ui.retranslateUi(self.view)
        except Exception:
            pass
        try:
            if self._lang_menu is not None:
                self._lang_menu.setTitle(QCoreApplication.translate("App", "Idioma"))
            if self._action_lang_es is not None:
                self._action_lang_es.setText(QCoreApplication.translate("App", "Español"))
            if self._action_lang_en is not None:
                self._action_lang_en.setText(QCoreApplication.translate("App", "Inglés"))
        except Exception:
            pass
        try:
            self.view._retranslate_runtime_ui()  # type: ignore[attr-defined]
        except Exception:
            pass

    # -----------------------------------------------------------------
    # API pública
    # -----------------------------------------------------------------
    def show(self) -> None:
        self.view.show()

    # -----------------------------------------------------------------
    # Inicialización: modelos
    # -----------------------------------------------------------------
    def _crear_modelos(self) -> None:
        self.model_jugadores = QSqlTableModel(self.view, self.db)
        self.model_jugadores.setTable("jugadores")
        self.model_jugadores.select()

        self.model_arbitros = QSqlTableModel(self.view, self.db)
        self.model_arbitros.setTable("arbitros")
        self.model_arbitros.select()

        self.model_equipos = QSqlTableModel(self.view, self.db)
        self.model_equipos.setTable("equipos")
        self.model_equipos.select()

        self.model_partidos = QSqlRelationalTableModel(self.view, self.db)
        self.model_partidos.setTable("partidos")
        self.model_partidos.setRelation(
            self.model_partidos.fieldIndex("equipo_local_id"), QSqlRelation("equipos", "id", "nombre")
        )
        self.model_partidos.setRelation(
            self.model_partidos.fieldIndex("equipo_visitante_id"), QSqlRelation("equipos", "id", "nombre")
        )
        self.model_partidos.setRelation(
            self.model_partidos.fieldIndex("arbitro_id"), QSqlRelation("arbitros", "id", "nombre")
        )
        self.model_partidos.select()

    def _configurar_tablas(self) -> None:
        ui = self.view.ui

        ui.tblJugadores.setModel(self.model_jugadores)
        ui.tblArbitros.setModel(self.model_arbitros)
        ui.tblEquipos.setModel(self.model_equipos)
        ui.tblPartidos.setModel(self.model_partidos)

        for tbl in (ui.tblJugadores, ui.tblArbitros, ui.tblEquipos, ui.tblPartidos):
            self._configurar_tabla_basica(tbl)

        # Escudos (logo) en equipos
        logo_col = self.model_equipos.fieldIndex("logo")
        if logo_col >= 0:
            ui.tblEquipos.setItemDelegateForColumn(
                logo_col,
                DelegadoLogoEquipo(
                    ui.tblEquipos,
                    resource_dir=self._resource_dir,
                    data_dir=self._data_dir,
                    size=56,
                ),
            )
            ui.tblEquipos.verticalHeader().setDefaultSectionSize(72)

        # Orden sugerido
        try:
            ui.tblEquipos.sortByColumn(self.model_equipos.fieldIndex("nombre"), Qt.AscendingOrder)
        except Exception:
            pass

    def _configurar_tabla_basica(self, table: QTableView) -> None:
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.setSortingEnabled(True)
        try:
            table.horizontalHeader().setStretchLastSection(True)
        except Exception:
            pass

    # -----------------------------------------------------------------
    # Navegación
    # -----------------------------------------------------------------
    def _conectar_navegacion(self) -> None:
        ui = self.view.ui

        ui.actionInicio.triggered.connect(lambda: self._mostrar_pagina(ui.page_resumen))
        ui.actionParticipantes.triggered.connect(lambda: self._mostrar_pagina(ui.page_participantes))
        ui.actionEquipos.triggered.connect(lambda: self._mostrar_pagina(ui.page_equipos))
        ui.actionPartidos.triggered.connect(lambda: self._mostrar_pagina(ui.page_partidos))
        ui.actionAyuda.triggered.connect(lambda: self._mostrar_pagina(ui.page_ayuda))
        ui.actionCreditos.triggered.connect(lambda: self._mostrar_pagina(ui.page_creditos))
        ui.actionSalir.triggered.connect(self.view.close)

        # Acción «Informes» en el menú principal.
        # La añadimos en runtime (sin tocar el .ui) para mantener
        # la separación entre diseño visual y lógica de negocio.
        self._agregar_accion_informes()

    def _agregar_accion_informes(self) -> None:
        """Añade la acción 'Informes PDF' al menú principal en runtime.

        Se inserta justo antes del separador de Ayuda para que quede
        en una posición lógica:
            Inicio | Participantes | Equipos | Partidos | Informes | --- | Ayuda | ...
        """
        from PySide6.QtGui import QAction

        ui = self.view.ui
        menu = getattr(ui, "menuPrincipal", None)
        if menu is None:
            return

        # Creamos la acción con icono y texto.
        action_informes = QAction(
            QCoreApplication.translate("App", "Informes PDF"), self.view
        )
        action_informes.setObjectName("actionInformesPDF")

        # La conectamos al controlador de informes.
        action_informes.triggered.connect(
            self.controlador_informes.abrir_dialogo_informes
        )

        # Insertamos antes de actionAyuda (para que quede en orden lógico).
        action_ayuda = getattr(ui, "actionAyuda", None)
        if action_ayuda is not None:
            # Buscamos la acción de ayuda en el menú para insertar antes.
            acciones = menu.actions()
            idx_ayuda = None
            for i, a in enumerate(acciones):
                if a is action_ayuda or (a.isSeparator() and i + 1 < len(acciones) and acciones[i + 1] is action_ayuda):
                    idx_ayuda = i
                    break
            if idx_ayuda is not None:
                menu.insertAction(acciones[idx_ayuda], action_informes)
            else:
                menu.addAction(action_informes)
        else:
            menu.addAction(action_informes)

        self._action_informes = action_informes

    def _mostrar_pagina(self, page) -> None:
        self.view.ui.stackedWidget.setCurrentWidget(page)
        if page is self.view.ui.page_resumen:
            self._refrescar_estado_campeonato()

    def _submit_or_show_error(self, model, title: str) -> bool:
        if model.submitAll():
            return True
        QMessageBox.critical(self.view, title, model.lastError().text())
        model.revertAll()
        return False

    # -----------------------------------------------------------------
    # Inicio: cuadro de eliminatorias (solo UI)
    # -----------------------------------------------------------------
    def _conectar_refrescos(self) -> None:
        # Cuando cambian equipos o partidos, vuelvo a pintar el cuadro.
        try:
            self.model_partidos.modelReset.connect(self._refrescar_estado_campeonato)
            self.model_partidos.dataChanged.connect(lambda *_: self._refrescar_estado_campeonato())
            self.model_partidos.rowsInserted.connect(lambda *_: self._refrescar_estado_campeonato())
            self.model_partidos.rowsRemoved.connect(lambda *_: self._refrescar_estado_campeonato())
        except Exception:
            pass

        try:
            self.model_equipos.modelReset.connect(self._refrescar_estado_campeonato)
            self.model_equipos.dataChanged.connect(lambda *_: self._refrescar_estado_campeonato())
        except Exception:
            pass

    def _labels_ronda(self) -> dict[str, list[QLabel]]:
        ui = self.view.ui
        return {
            "Octavos": [
                ui.lblOct1,
                ui.lblOct2,
                ui.lblOct3,
                ui.lblOct4,
                ui.lblOct5,
                ui.lblOct6,
                ui.lblOct7,
                ui.lblOct8,
            ],
            "Cuartos": [ui.lblCua1, ui.lblCua2, ui.lblCua3, ui.lblCua4],
            "Semis": [ui.lblSem1, ui.lblSem2],
            "Final": [ui.lblFin1],
        }

    def _refrescar_estado_campeonato(self) -> None:
        if self._refrescando_campeonato:
            return

        self._refrescando_campeonato = True
        try:
            equipos = self.controlador_partidos.equipos_validados()
            arbitro_id = self.controlador_partidos.get_arbitro_por_defecto_id()

            if len(equipos) < 16 or arbitro_id is None:
                labels = self._labels_ronda()
                self._render_ronda_labels(labels["Octavos"], [], expected=8)
                self._render_ronda_labels(labels["Cuartos"], [], expected=4)
                self._render_ronda_labels(labels["Semis"], [], expected=2)
                self._render_ronda_labels(labels["Final"], [], expected=1)
                return

            self.controlador_partidos.ensure_octavos(equipos[:16], arbitro_id)
            self.controlador_partidos.ensure_siguientes_rondas(arbitro_id)

            labels = self._labels_ronda()
            self._render_ronda_labels(
                labels["Octavos"],
                self.controlador_partidos.fetch_partidos_ronda("Octavos"),
                expected=8,
            )
            self._render_ronda_labels(
                labels["Cuartos"],
                self.controlador_partidos.fetch_partidos_ronda("Cuartos"),
                expected=4,
            )
            self._render_ronda_labels(
                labels["Semis"],
                self.controlador_partidos.fetch_partidos_ronda("Semis"),
                expected=2,
            )
            self._render_ronda_labels(
                labels["Final"],
                self.controlador_partidos.fetch_partidos_ronda("Final"),
                expected=1,
            )
        finally:
            self._refrescando_campeonato = False

    def _render_ronda_labels(self, labels: list[QLabel], partidos: list[dict[str, object]], expected: int) -> None:
        def _set_state(label: QLabel, state: str) -> None:
            label.setProperty("matchState", state)
            try:
                label.style().unpolish(label)
                label.style().polish(label)
            except Exception:
                pass
            label.update()

        for i in range(expected):
            if i >= len(labels):
                break
            if i >= len(partidos):
                labels[i].setText("—")
                _set_state(labels[i], "empty")
                continue

            p = partidos[i]
            local = str(p.get("equipo_local_nombre", ""))
            visit = str(p.get("equipo_visitante_nombre", ""))
            gl = int(p.get("goles_local", 0) or 0)
            gv = int(p.get("goles_visitante", 0) or 0)
            jugado = int(p.get("jugado", 0) or 0)

            if jugado == 1 and not (gl == 0 and gv == 0) and gl != gv:
                labels[i].setText(f"{local} {gl} - {gv} {visit}")
                _set_state(labels[i], "played")
            else:
                labels[i].setText(f"{local} vs {visit}")
                _set_state(labels[i], "pending")

    # -----------------------------------------------------------------
    # Extras
    # -----------------------------------------------------------------
    def _fs_root(self) -> Path:
        # Compatibilidad: histórico de código usa este root para paths relativos.
        # En modo empaquetado, preferimos que apunte al root de datos (escribible).
        return self._data_dir

    # _courses() eliminado: se usa models.schemas.constantes.CURSOS directamente.

    def _poblar_creditos(self) -> None:
        try:
            # Se construye desde la vista para que sea traducible y se refresque
            # en caliente al cambiar el idioma.
            build = getattr(self.view, "_build_credits_html", None)
            if callable(build):
                self.view.ui.txtCreditos.setHtml(build())
            else:
                self.view.ui.txtCreditos.setHtml(
                    "<h2>Créditos</h2>"
                    "<p><b>Autor:</b> Daniel del Campo</p>"
                    "<p><b>Curso:</b> 2º DAM (DI)</p>"
                )
        except Exception:
            pass
