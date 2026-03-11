"""Aplicación de Torneo de Fútbol con PySide6."""

import logging
import os
import sys
from pathlib import Path

from PySide6.QtCore import qInstallMessageHandler
from PySide6.QtWidgets import QApplication

from controllers.controlador_ventana_principal import MainWindowController
from torneobd_lib.paths import resource_root


def _configurar_java_home() -> None:
    """Configura JAVA_HOME automáticamente si no está definido.

    JPype (usado por pyreportjasper) necesita localizar jvm.dll a
    través de JAVA_HOME.  En muchos entornos Windows la variable no
    está configurada, así que la buscamos en ubicaciones habituales.
    """
    if os.environ.get("JAVA_HOME"):
        return  # Ya definida, no tocar.

    # Ubicaciones habituales en Windows donde se instalan JDKs.
    candidatos: list[Path] = []

    # 1) ~/.jdks  (IntelliJ / JetBrains Toolbox / sdkman)
    jdks_dir = Path.home() / ".jdks"
    if jdks_dir.is_dir():
        # Tomamos las subdirectorias ordenadas de mayor a menor
        # para preferir la versión más reciente.
        candidatos.extend(
            sorted(jdks_dir.iterdir(), reverse=True)
        )

    # 2) Carpetas del sistema: Program Files\Java\*
    for pf in ("PROGRAMFILES", "PROGRAMFILES(X86)"):
        java_dir = Path(os.environ.get(pf, "")) / "Java"
        if java_dir.is_dir():
            candidatos.extend(
                sorted(java_dir.iterdir(), reverse=True)
            )

    # 3) Verificamos cuál contiene jvm.dll
    for candidato in candidatos:
        jvm = candidato / "bin" / "server" / "jvm.dll"
        if jvm.exists():
            os.environ["JAVA_HOME"] = str(candidato)
            return

logger = logging.getLogger(__name__)


def _qt_message_handler(_msg_type, _context, message: str) -> None:
    # Qt avisa cuando un SVG tiene datos de path no soportados o mal formados.
    # No rompe la app, pero ensucia la consola. Yo filtro SOLO este warning.
    if "Invalid path data; path truncated" in message:
        return
    try:
        sys.stderr.write(message + "\n")
    except Exception:
        logger.debug("Error escribiendo mensaje Qt a stderr: %s", message)


def main():
    # Auto-detectar JAVA_HOME ANTES de cualquier import de JPype/pyreportjasper.
    _configurar_java_home()

    # Configuración centralizada de logging.
    logging.basicConfig(
        level=logging.WARNING,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    app = QApplication(sys.argv)

    # Instalo el handler lo antes posible para que también filtre warnings en el arranque.
    qInstallMessageHandler(_qt_message_handler)

    # Base consistente en Windows (mejor con QSS que el estilo nativo)
    app.setStyle("Fusion")

    qss_path = resource_root() / "resources" / "style.qss"
    if qss_path.exists():
        app.setStyleSheet(qss_path.read_text(encoding="utf-8"))
    
    controller = MainWindowController()
    controller.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
