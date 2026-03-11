"""Demo standalone del componente RelojDigital.

Uso:
  python demo_reloj.py
  python demo_reloj.py --modo reloj
  python demo_reloj.py --modo cronometro --autostart
  python demo_reloj.py --modo temporizador --minutos 10 --autostart

Nota: esta demo existe como evidencia de reutilización del componente.
"""

from __future__ import annotations

import argparse
import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from widgets.reloj_digital import RelojDigital


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Demo standalone de RelojDigital")
    parser.add_argument(
        "--modo",
        default="reloj",
        choices=["reloj", "cronometro", "temporizador"],
        help="Modo de funcionamiento",
    )
    parser.add_argument("--minutos", type=int, default=10, help="Duración en minutos (solo temporizador)")
    parser.add_argument("--segundos", type=int, default=None, help="Duración en segundos (prioridad sobre --minutos)")
    parser.add_argument("--autostart", action="store_true", help="Arranca automáticamente cronómetro/temporizador")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = _parse_args(argv)

    app = QApplication([])

    reloj = RelojDigital()
    reloj.setWindowTitle("RelojDigital (demo standalone)")
    reloj.resize(360, 140)

    def on_finished() -> None:
        QMessageBox.information(reloj, "Temporizador", "¡Tiempo!")

    reloj.finished.connect(on_finished)

    reloj.set_mode(args.modo)

    if args.modo == "temporizador":
        seconds = args.segundos if args.segundos is not None else int(args.minutos) * 60
        reloj.set_duration(seconds)

    if args.autostart and args.modo in ("cronometro", "temporizador"):
        reloj.start()

    reloj.show()
    return int(app.exec())


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
