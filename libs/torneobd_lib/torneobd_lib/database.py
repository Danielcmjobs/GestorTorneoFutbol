"""Capa de base de datos (SQLite) usando QtSql.

Decisiones del esquema (según requisitos):
- SQLite en archivo local `torneo.db`.
- Integridad referencial real: `PRAGMA foreign_keys = ON`.
- Relaciones entre tablas con FKs y restricciones.
"""

from __future__ import annotations

from PySide6.QtSql import QSqlDatabase, QSqlQuery

from .paths import storage_root


def _ensure_equipos_estado_column(db: QSqlDatabase) -> None:
    query = QSqlQuery(db)
    if not query.exec("PRAGMA table_info(equipos);"):
        raise RuntimeError(f"No se pudo inspeccionar equipos: {query.lastError().text()}")

    while query.next():
        if str(query.value(1)) == "estado":
            return

    if not query.exec("ALTER TABLE equipos ADD COLUMN estado TEXT NOT NULL DEFAULT 'BORRADOR';"):
        raise RuntimeError(f"No se pudo migrar equipos.estado: {query.lastError().text()}")


def _ensure_equipos_num_jugadores_column(db: QSqlDatabase) -> None:
    query = QSqlQuery(db)
    if not query.exec("PRAGMA table_info(equipos);"):
        raise RuntimeError(f"No se pudo inspeccionar equipos: {query.lastError().text()}")

    while query.next():
        if str(query.value(1)) == "num_jugadores":
            return

    if not query.exec("ALTER TABLE equipos ADD COLUMN num_jugadores INTEGER NOT NULL DEFAULT 0;"):
        raise RuntimeError(f"No se pudo migrar equipos.num_jugadores: {query.lastError().text()}")


def _ensure_partidos_jugado_column(db: QSqlDatabase) -> None:
    query = QSqlQuery(db)
    if not query.exec("PRAGMA table_info(partidos);"):
        raise RuntimeError(f"No se pudo inspeccionar partidos: {query.lastError().text()}")

    while query.next():
        if str(query.value(1)) == "jugado":
            return

    alter = "ALTER TABLE partidos ADD COLUMN jugado INTEGER NOT NULL DEFAULT 0 CHECK (jugado IN (0, 1));"
    if not query.exec(alter):
        raise RuntimeError(f"No se pudo migrar partidos.jugado: {query.lastError().text()}")


def _ensure_triggers_num_jugadores(db: QSqlDatabase) -> None:
    query = QSqlQuery(db)
    statements = [
        """
        CREATE TRIGGER IF NOT EXISTS trg_jugadores_ai_update_num
        AFTER INSERT ON jugadores
        WHEN NEW.equipo_id IS NOT NULL
        BEGIN
            UPDATE equipos
            SET num_jugadores = (SELECT COUNT(*) FROM jugadores WHERE equipo_id = NEW.equipo_id)
            WHERE id = NEW.equipo_id;
        END;
        """.strip(),
        """
        CREATE TRIGGER IF NOT EXISTS trg_jugadores_ad_update_num
        AFTER DELETE ON jugadores
        WHEN OLD.equipo_id IS NOT NULL
        BEGIN
            UPDATE equipos
            SET num_jugadores = (SELECT COUNT(*) FROM jugadores WHERE equipo_id = OLD.equipo_id)
            WHERE id = OLD.equipo_id;
        END;
        """.strip(),
        """
        CREATE TRIGGER IF NOT EXISTS trg_jugadores_au_equipo_update_num
        AFTER UPDATE OF equipo_id ON jugadores
        BEGIN
            UPDATE equipos
            SET num_jugadores = (SELECT COUNT(*) FROM jugadores WHERE equipo_id = OLD.equipo_id)
            WHERE OLD.equipo_id IS NOT NULL AND id = OLD.equipo_id;

            UPDATE equipos
            SET num_jugadores = (SELECT COUNT(*) FROM jugadores WHERE equipo_id = NEW.equipo_id)
            WHERE NEW.equipo_id IS NOT NULL AND id = NEW.equipo_id;
        END;
        """.strip(),
    ]

    for stmt in statements:
        if not query.exec(stmt):
            raise RuntimeError(f"Error creando triggers: {query.lastError().text()}\nSQL: {stmt}")


def init_db(db_filename: str = "torneo.db", connection_name: str = "torneo") -> QSqlDatabase:
    """Inicializa la base de datos SQLite (crea esquema si no existe)."""

    base_root = storage_root("TorneoFutbol")
    data_dir = base_root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_path = data_dir / db_filename

    if QSqlDatabase.contains(connection_name):
        db = QSqlDatabase.database(connection_name)
    else:
        db = QSqlDatabase.addDatabase("QSQLITE", connection_name)

    db.setDatabaseName(str(db_path))

    if not db.isOpen():
        if not db.open():
            raise RuntimeError(f"No se pudo abrir la base de datos: {db.lastError().text()}")

    query = QSqlQuery(db)
    if not query.exec("PRAGMA foreign_keys = ON;"):
        raise RuntimeError(f"No se pudo activar foreign_keys: {query.lastError().text()}")

    statements = [
        """
        CREATE TABLE IF NOT EXISTS equipos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE,
            curso TEXT NOT NULL,
            color_camiseta TEXT,
            logo TEXT,
            estado TEXT NOT NULL DEFAULT 'BORRADOR' CHECK (estado IN ('BORRADOR', 'VALIDADO')),
            num_jugadores INTEGER NOT NULL DEFAULT 0 CHECK (num_jugadores >= 0)
        );
        """.strip(),
        """
        CREATE TABLE IF NOT EXISTS jugadores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            fecha_nacimiento TEXT NOT NULL,
            curso TEXT NOT NULL,
            posicion TEXT NOT NULL,
            goles INTEGER NOT NULL DEFAULT 0,
            tarjetas_amarillas INTEGER NOT NULL DEFAULT 0,
            tarjetas_rojas INTEGER NOT NULL DEFAULT 0,
            equipo_id INTEGER,
            FOREIGN KEY (equipo_id) REFERENCES equipos(id)
                ON DELETE SET NULL
                ON UPDATE CASCADE,
            CHECK (goles >= 0),
            CHECK (tarjetas_amarillas >= 0),
            CHECK (tarjetas_rojas >= 0)
        );
        """.strip(),
        """
        CREATE TABLE IF NOT EXISTS arbitros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            fecha_nacimiento TEXT NOT NULL,
            curso TEXT NOT NULL,
            nivel TEXT,
            observaciones TEXT
        );
        """.strip(),
        """
        CREATE TABLE IF NOT EXISTS partidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ronda TEXT NOT NULL,
            fecha_hora TEXT NOT NULL,
            equipo_local_id INTEGER NOT NULL,
            equipo_visitante_id INTEGER NOT NULL,
            arbitro_id INTEGER NOT NULL,
            goles_local INTEGER NOT NULL DEFAULT 0,
            goles_visitante INTEGER NOT NULL DEFAULT 0,
            jugado INTEGER NOT NULL DEFAULT 0 CHECK (jugado IN (0, 1)),
            FOREIGN KEY (equipo_local_id) REFERENCES equipos(id)
                ON DELETE RESTRICT
                ON UPDATE CASCADE,
            FOREIGN KEY (equipo_visitante_id) REFERENCES equipos(id)
                ON DELETE RESTRICT
                ON UPDATE CASCADE,
            FOREIGN KEY (arbitro_id) REFERENCES arbitros(id)
                ON DELETE RESTRICT
                ON UPDATE CASCADE,
            CHECK (goles_local >= 0),
            CHECK (goles_visitante >= 0),
            CHECK (ronda IN ('Octavos', 'Cuartos', 'Semis', 'Final'))
        );
        """.strip(),
        "CREATE INDEX IF NOT EXISTS idx_jugadores_equipo_id ON jugadores(equipo_id);",
        "CREATE INDEX IF NOT EXISTS idx_partidos_equipo_local_id ON partidos(equipo_local_id);",
        "CREATE INDEX IF NOT EXISTS idx_partidos_equipo_visitante_id ON partidos(equipo_visitante_id);",
        "CREATE INDEX IF NOT EXISTS idx_partidos_arbitro_id ON partidos(arbitro_id);",
    ]

    for stmt in statements:
        if not query.exec(stmt):
            raise RuntimeError(f"Error creando tablas/índices: {query.lastError().text()}\nSQL: {stmt}")

    _ensure_equipos_estado_column(db)
    _ensure_equipos_num_jugadores_column(db)
    _ensure_partidos_jugado_column(db)
    _ensure_triggers_num_jugadores(db)

    return db
