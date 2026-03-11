import logging

from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QPushButton

from views.ui_compiled.MainWindowFutbol_ui import Ui_MainWindow

logger = logging.getLogger(__name__)

try:
    from widgets.reloj_digital import RelojDigital
except Exception:  # pragma: no cover
    RelojDigital = None  # type: ignore[assignment]
    logger.debug("RelojDigital no disponible; temporizador desactivado")


class MainWindowView(QMainWindow):
    """Vista (UI) de la ventana principal.

    Responsabilidad:
    - Montar la UI generada por Qt Designer (setupUi).
    - Exponer `self.ui` para que el controlador conecte señales y gestione lógica.

    Nota: aquí NO se inicializa BD ni modelos. Eso es del controlador.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # Widget auxiliar (runtime): temporizador en la página de Partidos.
        # No forma parte del .ui para mantenerlo desacoplado y reusable.
        self.reloj_partidos = None
        self._init_partidos_temporizador()

        # Manual de ayuda (se establece en runtime para no editar .ui a mano).
        try:
            self.ui.txtAyuda.setHtml(self._build_help_html())
        except Exception:
            logger.warning("No se pudo establecer el HTML de ayuda", exc_info=True)

        # Créditos (runtime, para poder traducir sin tocar el .ui).
        try:
            self.ui.txtCreditos.setHtml(self._build_credits_html())
        except Exception:
            logger.warning("No se pudo establecer el HTML de créditos", exc_info=True)

        # Estado visual inicial: arrancamos en la página de resumen.
        self.ui.stackedWidget.setCurrentWidget(self.ui.page_resumen)

    def changeEvent(self, event) -> None:  # type: ignore[override]
        if event is not None and event.type() == QEvent.LanguageChange:
            try:
                self.ui.retranslateUi(self)
            except Exception:
                logger.warning("Error en retranslateUi", exc_info=True)

            # Refresco de contenidos HTML (no forman parte del .ui).
            try:
                self.ui.txtAyuda.setHtml(self._build_help_html())
            except Exception:
                logger.warning("Error refrescando ayuda tras cambio de idioma", exc_info=True)
            try:
                self.ui.txtCreditos.setHtml(self._build_credits_html())
            except Exception:
                logger.warning("Error refrescando créditos tras cambio de idioma", exc_info=True)

            self._retranslate_runtime_ui()
        super().changeEvent(event)

    def _tr(self, text: str) -> str:
        return QCoreApplication.translate("MainWindowView", text)

    def _tr_help(self, text: str) -> str:
        return QCoreApplication.translate("Help", text)

    def _tr_credits(self, text: str) -> str:
        return QCoreApplication.translate("Credits", text)

    def _retranslate_runtime_ui(self) -> None:
        ui = self.ui
        btn_config = getattr(ui, "btnConfigTemporizadorPartidos", None)
        btn_start = getattr(ui, "btnStartTemporizadorPartidos", None)
        btn_pause = getattr(ui, "btnPauseTemporizadorPartidos", None)
        btn_reset = getattr(ui, "btnResetTemporizadorPartidos", None)

        if btn_config is not None:
            btn_config.setText(self._tr("Duración…"))
            btn_config.setToolTip(self._tr("Configurar duración del temporizador"))
        if btn_start is not None:
            btn_start.setText(self._tr("Iniciar"))
            btn_start.setToolTip(self._tr("Iniciar temporizador"))
        if btn_pause is not None:
            btn_pause.setText(self._tr("Pausar"))
            btn_pause.setToolTip(self._tr("Pausar temporizador"))
        if btn_reset is not None:
            btn_reset.setText(self._tr("Reset"))
            btn_reset.setToolTip(self._tr("Reiniciar temporizador"))

    def _init_partidos_temporizador(self) -> None:
        if RelojDigital is None:
            return

        ui = self.ui

        reloj = RelojDigital(ui.page_partidos)
        reloj.set_mode("temporizador")
        self.reloj_partidos = reloj

        # Lo pongo entre el título y la tabla.
        try:
            row = QHBoxLayout()
            row.addStretch(1)
            row.addWidget(reloj)
            row.addStretch(1)
            ui.layoutPartidos.insertLayout(1, row)
        except Exception:
            # Si falla por cambios en el layout del .ui, no rompo la app.
            logger.warning("No se pudo insertar el reloj en layoutPartidos", exc_info=True)

        # Controles mínimos en la barra inferior (lado izquierdo).
        btn_config = QPushButton(ui.page_partidos)
        btn_config.setObjectName("btnConfigTemporizadorPartidos")
        btn_config.setText(self._tr("Duración…"))
        btn_config.setToolTip(self._tr("Configurar duración del temporizador"))

        btn_start = QPushButton(ui.page_partidos)
        btn_start.setObjectName("btnStartTemporizadorPartidos")
        btn_start.setText(self._tr("Iniciar"))
        btn_start.setToolTip(self._tr("Iniciar temporizador"))
        btn_start.setEnabled(False)

        btn_pause = QPushButton(ui.page_partidos)
        btn_pause.setObjectName("btnPauseTemporizadorPartidos")
        btn_pause.setText(self._tr("Pausar"))
        btn_pause.setToolTip(self._tr("Pausar temporizador"))
        btn_pause.setEnabled(False)

        btn_reset = QPushButton(ui.page_partidos)
        btn_reset.setObjectName("btnResetTemporizadorPartidos")
        btn_reset.setText(self._tr("Reset"))
        btn_reset.setToolTip(self._tr("Reiniciar temporizador"))
        btn_reset.setEnabled(False)

        try:
            ui.layoutBotonesPartidos.insertWidget(0, btn_reset)
            ui.layoutBotonesPartidos.insertWidget(0, btn_pause)
            ui.layoutBotonesPartidos.insertWidget(0, btn_start)
            ui.layoutBotonesPartidos.insertWidget(0, btn_config)
        except Exception:
            logger.warning("No se pudieron insertar botones de temporizador", exc_info=True)

        # Expongo los controles para el controlador.
        ui.btnConfigTemporizadorPartidos = btn_config  # type: ignore[attr-defined]
        ui.btnStartTemporizadorPartidos = btn_start  # type: ignore[attr-defined]
        ui.btnPauseTemporizadorPartidos = btn_pause  # type: ignore[attr-defined]
        ui.btnResetTemporizadorPartidos = btn_reset  # type: ignore[attr-defined]

    def _build_help_html(self) -> str:
        t = self._tr_help
        return (
            "<!DOCTYPE html>"
            "<html><head><meta charset='utf-8'>"
            "<style>"
            "body{font-family:Segoe UI, Arial, sans-serif;font-size:10pt;}"
            "h2{margin:14px 0 8px 0;}"
            "h3{margin:12px 0 6px 0;}"
            "p{margin:6px 0;}"
            "li{margin:4px 0;}"
            "code{font-family:Consolas, monospace;}"
            "</style></head><body>"

            f"<h2>{t('Manual de uso')}</h2>"
            f"<p>{t('Esta aplicación gestiona un torneo por eliminatorias (Octavos → Cuartos → Semis → Final). La navegación se realiza desde el menú superior.')}</p>"

            f"<h3>{t('1) Navegación')}</h3>"
            "<ul>"
            f"<li><b>{t('Inicio/Resumen')}</b>: {t('muestra el cuadro y los resultados.')}</li>"
            f"<li><b>{t('Participantes')}</b>: {t('gestión de Jugadores y Árbitros.')}</li>"
            f"<li><b>{t('Equipos')}</b>: {t('alta/edición, validación y gestión de jugadores por equipo.')}</li>"
            f"<li><b>{t('Partidos')}</b>: {t('creación/edición/borrado de partidos.')}</li>"
            "</ul>"

            f"<h3>{t('2) Participantes (Jugadores y Árbitros)')}</h3>"
            "<ul>"
            f"<li>{t('Usa Añadir, Editar y Eliminar en la tabla correspondiente.')}</li>"
            f"<li><b>{t('Regla')}</b>: {t('un jugador no puede ser árbitro (se valida por nombre + fecha de nacimiento + curso).')}</li>"
            "</ul>"

            f"<h3>{t('3) Equipos')}</h3>"
            "<ul>"
            f"<li>{t('Crea equipos y usa Gestionar jugadores para asignar/quitar jugadores.')}</li>"
            f"<li><b>{t('Validación')}</b>: {t('solo los equipos VALIDADO pueden competir y aparecer en eliminatorias.')}</li>"
            "</ul>"

            f"<h3>{t('4) Partidos')}</h3>"
            f"<p>{t('Al crear/editar un partido debes seleccionar ronda, fecha/hora, equipos y árbitro.')}</p>"
            "<ul>"
            f"<li><b>{t('Equipo local')}</b> {t('y')} <b>{t('visitante')}</b> {t('no pueden ser el mismo.')}</li>"
            f"<li>{t('No se admiten empates (excepto 0-0 como marcador pendiente).')}</li>"
            f"<li><b>{t('Jugado')}</b>: {t('si está marcado, el marcador no puede ser 0-0 y el partido cuenta para elegir ganadores.')}</li>"
            f"<li>{t('En Cuartos/Semis/Final solo se pueden elegir ganadores de la ronda anterior.')}</li>"
            f"<li>{t('Fechas: una ronda no puede programarse antes de que termine la anterior (p.ej. Cuartos ≥ último Octavos).')}</li>"
            "</ul>"

            f"<h3>{t('5) Cómo avanza el torneo')}</h3>"
            "<ul>"
            f"<li>{t('Cuando un partido está marcado como Jugado y tiene resultado válido, se determina un ganador.')}</li>"
            f"<li>{t('Los ganadores se vuelven elegibles para la siguiente ronda.')}</li>"
            f"<li>{t('El resumen muestra los emparejamientos y resultados: si está pendiente se ve como “vs”.')}</li>"
            "</ul>"

            f"<h3>{t('6) Temporizador en Partidos')}</h3>"
            f"<p>{t('En la pantalla de Partidos tienes un temporizador (reloj digital) para entrenamientos o control de tiempo.')}</p>"
            "<ul>"
            f"<li>{t('Pulsa “Duración…” para elegir minutos.')}</li>"
            f"<li>{t('Luego usa Iniciar / Pausar / Reset.')}</li>"
            f"<li>{t('Cuando termina, se muestra un aviso de “¡Tiempo!”.')}</li>"
            "</ul>"

            f"<h3>{t('7) Idioma (Español / Inglés)')}</h3>"
            f"<p>{t('Puedes cambiar el idioma desde el menú “Idioma” de la barra superior sin reiniciar la aplicación.')}</p>"

            f"<h3>{t('8) Datos y base de datos')}</h3>"
            "<ul>"
            f"<li>{t('En desarrollo, la base de datos suele estar en la carpeta data del proyecto.')}</li>"
            f"<li>{t('En el ejecutable (EXE), la base de datos se guarda en la carpeta LocalAppData del usuario para que sea escribible.')}</li>"
            f"<li>{t('En el primer arranque del EXE puede generarse una demo automáticamente si la BD está vacía.')}</li>"
            "</ul>"

            f"<h3>{t('Consejos rápidos')}</h3>"
            "<ul>"
            f"<li>{t('Si no aparecen equipos en una ronda, revisa que la ronda anterior tenga partidos Jugado y sin empate.')}</li>"
            f"<li>{t('Si un botón está deshabilitado, normalmente es porque faltan datos válidos para esa acción.')}</li>"
            "</ul>"
            "</body></html>"
        )

    def _build_credits_html(self) -> str:
        t = self._tr_credits
        return (
            "<!DOCTYPE html>"
            "<html><head><meta charset='utf-8'></head><body>"
            f"<h2>{t('Créditos')}</h2>"
            f"<p><b>{t('Autor:')}</b> Daniel del Campo</p>"
            f"<p><b>{t('Curso:')}</b> 2º DAM (DI)</p>"
            "</body></html>"
        )
