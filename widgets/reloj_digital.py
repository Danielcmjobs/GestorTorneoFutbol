from __future__ import annotations

"""Widget `RelojDigital`.

implemento un componente de UI reutilizable para mostrar tiempo.
En esta iteración tengo:
- modo "reloj": muestro la hora actual.
- modo "cronometro": cronómetro básico.
- modo "temporizador": cuenta atrás (básico).

Contrato del componente:
- No conozco BD, ni partidos, ni controladores, ni vistas.
- Yo solo expongo una API pública pequeña y señales.
"""

import logging
import sys
from enum import IntEnum
from pathlib import Path

logger = logging.getLogger(__name__)

from PySide6.QtCore import Property, QDate, QTime, QTimer, Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QWidget

try:
    from widgets.ui_compiled.reloj_digital_ui import Ui_RelojDigitalWidget
except ModuleNotFoundError:
    # Permite ejecutar este archivo como script: `python widgets/reloj_digital.py`
    # añadiendo la raíz del proyecto a sys.path.
    project_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(project_root))
    from widgets.ui_compiled.reloj_digital_ui import Ui_RelojDigitalWidget


class RelojDigital(QWidget):
    """Reloj digital reutilizable.

    Modos previstos:
    - "reloj": hora actual.
    - "cronometro": cuenta hacia arriba desde 00:00.
    - "temporizador": cuenta atrás desde una duración.
    """

    class Mode(IntEnum):
        CLOCK = 0
        TIMER = 1

    class TimerDirection(IntEnum):
        COUNT_UP = 0
        COUNT_DOWN = 1

    modeChanged = Signal(int)
    timerDirectionChanged = Signal(int)
    use24HourFormatChanged = Signal(bool)
    alarmEnabledChanged = Signal(bool)
    alarmHourChanged = Signal(int)
    alarmMinuteChanged = Signal(int)
    alarmMessageChanged = Signal(str)
    durationSecondsChanged = Signal(int)

    tick = Signal(str)
    timerFinished = Signal()
    alarmTriggered = Signal(str)

    # Compatibilidad con versiones anteriores
    finished = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self._ui = Ui_RelojDigitalWidget()
        self._ui.setupUi(self)

        self._mode: RelojDigital.Mode = RelojDigital.Mode.CLOCK
        self._timer_direction: RelojDigital.TimerDirection = RelojDigital.TimerDirection.COUNT_DOWN
        self._use_24h: bool = True

        # Alarma (solo en modo reloj)
        self._alarm_enabled: bool = False
        self._alarm_hour: int = 8
        self._alarm_minute: int = 0
        self._alarm_message: str = "¡Alarma!"
        self._last_alarm_key: str | None = None

        self.lbl = self._ui.lblRelojDigital
        self.lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        font = QFont()
        font.setPointSize(36)
        font.setBold(True)
        self.lbl.setFont(font)

        # Estado cronómetro
        self._elapsed_ms: int = 0
        self._running: bool = False

        # Estado temporizador (cuenta atrás)
        self._duration_ms: int = 0
        self._remaining_ms: int = 0

        self._timer = QTimer(self)
        self._timer.setInterval(1000)  # reloj: 1s; cronómetro: 1s de momento
        self._timer.timeout.connect(self._on_tick)
        self._timer.start()

        self._on_tick()

    # -----------------------------------------------------------------
    # API pública
    # -----------------------------------------------------------------
    def set_mode(self, mode: str) -> None:
        """Compatibilidad: API simple por string.

        - "reloj" -> mode=CLOCK
        - "cronometro" -> mode=TIMER + COUNT_UP
        - "temporizador" -> mode=TIMER + COUNT_DOWN
        """

        raw = (mode or "").strip().lower()
        if raw in ("reloj", "clock"):
            self.setMode(int(RelojDigital.Mode.CLOCK))
            return

        if raw in ("cronometro", "stopwatch"):
            self.setMode(int(RelojDigital.Mode.TIMER))
            self.setTimerDirection(int(RelojDigital.TimerDirection.COUNT_UP))
            return

        if raw in ("temporizador", "timer", "cuenta_atras", "cuenta-atras"):
            self.setMode(int(RelojDigital.Mode.TIMER))
            self.setTimerDirection(int(RelojDigital.TimerDirection.COUNT_DOWN))
            return

    def mode_str(self) -> str:
        if self._mode == RelojDigital.Mode.CLOCK:
            return "reloj"
        if self._timer_direction == RelojDigital.TimerDirection.COUNT_UP:
            return "cronometro"
        return "temporizador"

    # Temporizador: configuración
    def set_duration(self, seconds: int) -> None:
        """Defino la duración del temporizador (en segundos).

        Yo guardo la duración y reinicio el tiempo restante a esa duración.
        """

        if seconds is None:
            return

        seconds = int(seconds)

        # Validación suave: si me pasan <= 0, dejo el valor anterior.
        if seconds <= 0:
            return

        self.setDurationSeconds(int(seconds))

    # Cronómetro: controles
    def start(self) -> None:
        if self._mode != RelojDigital.Mode.TIMER:
            self.setMode(int(RelojDigital.Mode.TIMER))
            self.setTimerDirection(int(RelojDigital.TimerDirection.COUNT_UP))

        if self._timer_direction == RelojDigital.TimerDirection.COUNT_DOWN:
            if self._duration_ms <= 0:
                self._running = False
                return
            if self._remaining_ms <= 0:
                self._remaining_ms = self._duration_ms

        self._running = True

    def pause(self) -> None:
        self._running = False

    def reset(self) -> None:
        self._running = False

        if self._mode == RelojDigital.Mode.TIMER:
            if self._timer_direction == RelojDigital.TimerDirection.COUNT_UP:
                self._elapsed_ms = 0
            else:
                self._remaining_ms = self._duration_ms

        self._on_tick()

    # -----------------------------------------------------------------
    # Propiedades Qt (para configuración desde fuera y para integración)
    # -----------------------------------------------------------------
    def getMode(self) -> int:
        return int(self._mode)

    def setMode(self, value: int) -> None:
        try:
            new_mode = RelojDigital.Mode(int(value))
        except Exception:
            logger.debug("Valor de modo inválido: %s", value)
            return

        if new_mode == self._mode:
            return

        self._mode = new_mode
        if self._mode == RelojDigital.Mode.CLOCK:
            self._running = False

        self.modeChanged.emit(int(self._mode))
        self._on_tick()

    mode = Property(int, getMode, setMode, notify=modeChanged)

    def getTimerDirection(self) -> int:
        return int(self._timer_direction)

    def setTimerDirection(self, value: int) -> None:
        try:
            new_dir = RelojDigital.TimerDirection(int(value))
        except Exception:
            logger.debug("Valor de dirección inválido: %s", value)
            return

        if new_dir == self._timer_direction:
            return

        self._timer_direction = new_dir
        self.timerDirectionChanged.emit(int(self._timer_direction))
        self._on_tick()

    timerDirection = Property(int, getTimerDirection, setTimerDirection, notify=timerDirectionChanged)

    def getUse24HourFormat(self) -> bool:
        return bool(self._use_24h)

    def setUse24HourFormat(self, value: bool) -> None:
        new_value = bool(value)
        if new_value == self._use_24h:
            return
        self._use_24h = new_value
        self.use24HourFormatChanged.emit(self._use_24h)
        self._on_tick()

    use24HourFormat = Property(bool, getUse24HourFormat, setUse24HourFormat, notify=use24HourFormatChanged)

    def getAlarmEnabled(self) -> bool:
        return bool(self._alarm_enabled)

    def setAlarmEnabled(self, value: bool) -> None:
        new_value = bool(value)
        if new_value == self._alarm_enabled:
            return
        self._alarm_enabled = new_value
        self._last_alarm_key = None
        self.alarmEnabledChanged.emit(self._alarm_enabled)

    alarmEnabled = Property(bool, getAlarmEnabled, setAlarmEnabled, notify=alarmEnabledChanged)

    def getAlarmHour(self) -> int:
        return int(self._alarm_hour)

    def setAlarmHour(self, value: int) -> None:
        try:
            hour = int(value)
        except Exception:
            logger.debug("Valor de hora de alarma inválido: %s", value)
            return
        if hour < 0 or hour > 23:
            return
        if hour == self._alarm_hour:
            return
        self._alarm_hour = hour
        self._last_alarm_key = None
        self.alarmHourChanged.emit(self._alarm_hour)

    alarmHour = Property(int, getAlarmHour, setAlarmHour, notify=alarmHourChanged)

    def getAlarmMinute(self) -> int:
        return int(self._alarm_minute)

    def setAlarmMinute(self, value: int) -> None:
        try:
            minute = int(value)
        except Exception:
            logger.debug("Valor de minuto de alarma inválido: %s", value)
            return
        if minute < 0 or minute > 59:
            return
        if minute == self._alarm_minute:
            return
        self._alarm_minute = minute
        self._last_alarm_key = None
        self.alarmMinuteChanged.emit(self._alarm_minute)

    alarmMinute = Property(int, getAlarmMinute, setAlarmMinute, notify=alarmMinuteChanged)

    def getAlarmMessage(self) -> str:
        return str(self._alarm_message)

    def setAlarmMessage(self, value: str) -> None:
        text = "" if value is None else str(value)
        if text == self._alarm_message:
            return
        self._alarm_message = text
        self.alarmMessageChanged.emit(self._alarm_message)

    alarmMessage = Property(str, getAlarmMessage, setAlarmMessage, notify=alarmMessageChanged)

    def getDurationSeconds(self) -> int:
        return int(self._duration_ms // 1000)

    def setDurationSeconds(self, seconds: int) -> None:
        try:
            seconds = int(seconds)
        except Exception:
            logger.debug("Valor de duración inválido: %s", seconds)
            return
        if seconds <= 0:
            return
        new_ms = seconds * 1000
        if new_ms == self._duration_ms:
            return
        self._duration_ms = new_ms
        self._remaining_ms = self._duration_ms
        self._running = False
        self.durationSecondsChanged.emit(int(seconds))
        self._on_tick()

    durationSeconds = Property(int, getDurationSeconds, setDurationSeconds, notify=durationSecondsChanged)

    # -----------------------------------------------------------------
    # Interno
    # -----------------------------------------------------------------
    def _on_tick(self) -> None:
        if self._mode == RelojDigital.Mode.CLOCK:
            now = QTime.currentTime()
            fmt = "HH:mm:ss" if self._use_24h else "hh:mm:ss AP"
            text = now.toString(fmt)
            self.lbl.setText(text)
            self.tick.emit(text)

            if self._alarm_enabled:
                self._check_alarm(now)
            return

        if self._mode != RelojDigital.Mode.TIMER:
            return

        if self._timer_direction == RelojDigital.TimerDirection.COUNT_UP:
            if self._running:
                self._elapsed_ms += 1000

            total_seconds = self._elapsed_ms // 1000
            minutes = (total_seconds // 60) % 60
            seconds = total_seconds % 60
            hours = total_seconds // 3600

            # Si llega a 1 hora, muestro HH:MM:SS; si no, MM:SS.
            text = f"{hours:02d}:{minutes:02d}:{seconds:02d}" if hours > 0 else f"{minutes:02d}:{seconds:02d}"
            self.lbl.setText(text)
            self.tick.emit(text)
            return

        # COUNT_DOWN
        if self._duration_ms <= 0:
            self._running = False
            text = "--:--"
            self.lbl.setText(text)
            self.tick.emit(text)
            return

        previous_remaining_ms = self._remaining_ms

        if self._running and self._remaining_ms > 0:
            self._remaining_ms -= 1000
            if self._remaining_ms < 0:
                self._remaining_ms = 0

        total_seconds = self._remaining_ms // 1000
        minutes = (total_seconds // 60) % 60
        seconds = total_seconds % 60
        hours = total_seconds // 3600

        text = f"{hours:02d}:{minutes:02d}:{seconds:02d}" if hours > 0 else f"{minutes:02d}:{seconds:02d}"
        self.lbl.setText(text)
        self.tick.emit(text)

        # Evento de fin: solo cuando cruzo a 0 desde un valor >0.
        if previous_remaining_ms > 0 and self._remaining_ms == 0:
            self._running = False
            self.timerFinished.emit()
            self.finished.emit()

        return

    def _check_alarm(self, now: QTime) -> None:
        # Disparo SOLO una vez por día a la hora/minuto exactos.
        if now.hour() != int(self._alarm_hour) or now.minute() != int(self._alarm_minute):
            return
        if now.second() != 0:
            return

        today = QDate.currentDate().toString("yyyyMMdd")
        key = f"{today}-{self._alarm_hour:02d}{self._alarm_minute:02d}"
        if self._last_alarm_key == key:
            return
        self._last_alarm_key = key
        self.alarmTriggered.emit(self._alarm_message)

    def closeEvent(self, event) -> None:  # type: ignore[override]
        try:
            self._timer.stop()
        except Exception:
            logger.debug("Error deteniendo timer en closeEvent", exc_info=True)
        super().closeEvent(event)


if __name__ == "__main__":
    # Yo me lanzo como demo para poder ver el widget aislado.
    import sys

    from PySide6.QtWidgets import QApplication, QMessageBox

    app = QApplication(sys.argv)

    reloj = RelojDigital()

    def on_finished() -> None:
        QMessageBox.information(reloj, "Temporizador", "¡Tiempo!")

    reloj.timerFinished.connect(on_finished)

    # Prueba rápida del cronómetro:
    # reloj.set_mode("cronometro")
    # reloj.start()

    # Prueba rápida del temporizador:
    # reloj.set_mode("temporizador")
    # reloj.set_duration(10)
    # reloj.start()
    reloj.setWindowTitle("RelojDigital (demo)")
    reloj.resize(360, 140)
    reloj.show()

    raise SystemExit(app.exec())
