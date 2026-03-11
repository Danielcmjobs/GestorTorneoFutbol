import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from torneobd_lib.database import init_db
from PySide6.QtCore import QCoreApplication
from PySide6.QtSql import QSqlQuery


def main() -> None:
    _app = QCoreApplication.instance() or QCoreApplication([])
    db = init_db()
    print("DB:", db.databaseName())
    print("Open:", db.isOpen())

    q = QSqlQuery(db)
    if not q.exec("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"):
        raise SystemExit(q.lastError().text())

    print("Tables:")
    while q.next():
        print(" -", q.value(0))


if __name__ == "__main__":
    main()
