from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

from PySide6.QtWidgets import QDialog, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from torneobd_lib.paths import resource_root
from views.ui_compiled.dialog_equipo_ui import Ui_DialogEquipo


class DialogEquipoView(QDialog):
    def __init__(
        self,
        parent=None,
        *,
        cursos: list[str],
        catalog_escudos: list[str] | None = None,
        initial: dict | None = None,
    ):
        super().__init__(parent)
        self.ui = Ui_DialogEquipo()
        self.ui.setupUi(self)

        self._data: dict[str, object] = {}
        self._project_root = resource_root()

        self._logo_relpath: str | None = None
        self._logo_upload_source: str | None = None

        # Cursos (índice 0 = placeholder)
        self.ui.cmbCurso.clear()
        self.ui.cmbCurso.addItem("-- Selecciona curso --")
        self.ui.cmbCurso.addItems(cursos)

        if initial:
            self.ui.txtNombre.setText(str(initial.get("nombre", "")))
            curso = str(initial.get("curso", ""))
            idx = self.ui.cmbCurso.findText(curso)
            if idx >= 0:
                self.ui.cmbCurso.setCurrentIndex(idx)
            self.ui.txtColor.setText(str(initial.get("color_camiseta", "") or ""))
            self._logo_relpath = str(initial.get("logo", "") or "") or None

        self._init_logo_picker(catalog_escudos=catalog_escudos or [])

        self.ui.buttonBox.accepted.connect(self._validar_y_aceptar)
        self.ui.buttonBox.rejected.connect(self.reject)

    def _init_logo_picker(self, *, catalog_escudos: list[str]) -> None:
        """Reemplaza el txtLogo por un selector: catálogo SVG + subida SVG + preview."""

        # Ajustar etiqueta
        try:
            self.ui.lblLogo.setText("Escudo / Logo (SVG)")
        except Exception:
            logger.debug("No se pudo renombrar lblLogo", exc_info=True)

        # Ocultar el campo antiguo (no editamos el .ui)
        self.ui.txtLogo.setVisible(False)

        container = QWidget(self)
        container.setObjectName("logoPickerContainer")
        v = QVBoxLayout(container)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)

        top = QWidget(container)
        h = QHBoxLayout(top)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(6)

        self.cmbEscudo = QComboBox(top)
        self.cmbEscudo.setObjectName("cmbEscudo")
        self.cmbEscudo.addItem("-- Sin escudo --", None)
        for relpath in catalog_escudos:
            # Mostrar solo el nombre del fichero
            name = Path(relpath).name
            self.cmbEscudo.addItem(name, relpath)

        self.btnSubirLogo = QPushButton("Subir SVG…", top)
        self.btnSubirLogo.setObjectName("btnSubirLogo")

        self.btnQuitarLogo = QPushButton("Quitar", top)
        self.btnQuitarLogo.setObjectName("btnQuitarLogo")

        h.addWidget(self.cmbEscudo, 1)
        h.addWidget(self.btnSubirLogo)
        h.addWidget(self.btnQuitarLogo)

        v.addWidget(top)

        self.lblLogoInfo = QLabel("", container)
        self.lblLogoInfo.setObjectName("lblLogoInfo")
        self.lblLogoInfo.setWordWrap(True)
        self.lblLogoInfo.setVisible(False)
        v.addWidget(self.lblLogoInfo)

        self.lblLogoPreview = QLabel(container)
        self.lblLogoPreview.setObjectName("lblLogoPreview")
        self.lblLogoPreview.setFixedSize(72, 72)
        self.lblLogoPreview.setAlignment(Qt.AlignCenter)
        v.addWidget(self.lblLogoPreview, 0, Qt.AlignLeft)

        # Pinchar el widget en el formLayout (reemplazamos el antiguo txtLogo)
        try:
            self.ui.formLayout.replaceWidget(self.ui.txtLogo, container)
        except Exception:
            # Fallback si no está disponible replaceWidget
            logger.debug("replaceWidget no disponible, usando fallback", exc_info=True)
            self.ui.formLayout.setWidget(3, QFormLayout.FieldRole, container)

        self.cmbEscudo.currentIndexChanged.connect(self._on_catalog_changed)
        self.btnSubirLogo.clicked.connect(self._on_upload_clicked)
        self.btnQuitarLogo.clicked.connect(self._on_clear_logo)

        # Estado inicial
        self._apply_logo_to_ui()

    def _abs_from_rel(self, relpath: str) -> Path:
        return (self._project_root / relpath).resolve()

    def _render_svg(self, svg_path: Path, size: int = 72) -> QPixmap | None:
        if not svg_path.exists():
            return None
        renderer = QSvgRenderer(str(svg_path))
        if not renderer.isValid():
            return None
        pix = QPixmap(size, size)
        pix.fill(Qt.transparent)
        painter = QPainter(pix)
        renderer.render(painter)
        painter.end()
        return pix

    def _apply_logo_to_ui(self) -> None:
        # Preview
        pix: QPixmap | None = None
        info = ""

        if self._logo_upload_source:
            p = Path(self._logo_upload_source)
            info = f"Subido: {p.name}"
            pix = self._render_svg(p)
        elif self._logo_relpath:
            rel = self._logo_relpath
            info = f"Actual: {Path(rel).name}"
            pix = self._render_svg(self._abs_from_rel(rel))

        if pix is None:
            self.lblLogoPreview.setPixmap(QPixmap())
        else:
            self.lblLogoPreview.setPixmap(pix)

        self.lblLogoInfo.setVisible(bool(info))
        self.lblLogoInfo.setText(info)

        # Si el logo actual es de catálogo, seleccionar el item
        if self._logo_relpath and self._logo_relpath.startswith("resources/escudos/"):
            idx = self.cmbEscudo.findData(self._logo_relpath)
            if idx >= 0 and self.cmbEscudo.currentIndex() != idx:
                self.cmbEscudo.setCurrentIndex(idx)
        else:
            # Mantener en "Sin escudo" si es personalizado o None
            if self.cmbEscudo.currentIndex() != 0:
                self.cmbEscudo.setCurrentIndex(0)

    def _on_catalog_changed(self) -> None:
        rel = self.cmbEscudo.currentData()
        if rel is None:
            # No selecciona catálogo
            if self._logo_upload_source is None:
                self._logo_relpath = self._logo_relpath if self._logo_relpath and self._logo_relpath.startswith("data/") else None
        else:
            self._logo_relpath = str(rel)
            self._logo_upload_source = None
        self._apply_logo_to_ui()

    def _on_upload_clicked(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar logo (SVG)",
            "",
            "SVG (*.svg)",
        )
        if not path:
            return
        if not path.lower().endswith(".svg"):
            QMessageBox.warning(self, "Logo", "Solo se permiten archivos SVG (*.svg).")
            return
        self._logo_upload_source = path
        # Al subir, dejamos catálogo en "Sin escudo"
        if self.cmbEscudo.currentIndex() != 0:
            self.cmbEscudo.setCurrentIndex(0)
        self._apply_logo_to_ui()

    def _on_clear_logo(self) -> None:
        self._logo_relpath = None
        self._logo_upload_source = None
        self.cmbEscudo.setCurrentIndex(0)
        self._apply_logo_to_ui()

    def _validar_y_aceptar(self) -> None:
        nombre = self.ui.txtNombre.text().strip()
        if not nombre:
            QMessageBox.warning(self, "Campo obligatorio", "El nombre del equipo es obligatorio.")
            self.ui.txtNombre.setFocus()
            return

        if self.ui.cmbCurso.currentIndex() == 0:
            QMessageBox.warning(self, "Campo obligatorio", "Debe seleccionar un curso.")
            self.ui.cmbCurso.setFocus()
            return

        # Logo: solo SVG. Catálogo => relpath; Subida => source (para copiar en controlador)
        logo_rel = self._logo_relpath
        logo_upload = self._logo_upload_source

        if logo_rel and not str(logo_rel).lower().endswith(".svg"):
            QMessageBox.warning(self, "Logo", "El escudo del catálogo debe ser un SVG (*.svg).")
            return
        if logo_upload and not str(logo_upload).lower().endswith(".svg"):
            QMessageBox.warning(self, "Logo", "Solo se permiten archivos SVG (*.svg).")
            return

        self._data = {
            "nombre": nombre,
            "curso": self.ui.cmbCurso.currentText(),
            "color_camiseta": self.ui.txtColor.text().strip(),
            "logo": logo_rel,
            "logo_upload_source": logo_upload,
        }
        self.accept()

    def get_data(self) -> dict[str, object]:
        return self._data
