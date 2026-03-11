from __future__ import annotations

import argparse
import os
import random
import sqlite3
from dataclasses import dataclass
from datetime import date
from pathlib import Path


from models.schemas.constantes import CURSOS


@dataclass(frozen=True)
class ArbitroSeed:
    nombre: str
    fecha_nacimiento: str
    curso: str
    nivel: str | None
    observaciones: str | None


def _project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _project_db_path() -> Path:
    return _project_root() / "data" / "torneo.db"


def _localappdata_db_path(app_name: str = "TorneoFutbol") -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        return Path.home() / f".{app_name}" / "data" / "torneo.db"
    return Path(base) / app_name / "data" / "torneo.db"


def _connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def _random_birthdate(rng: random.Random, year_min: int, year_max: int) -> str:
    year = rng.randint(year_min, year_max)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    return date(year, month, day).isoformat()


def _existing_arbitro_names(conn: sqlite3.Connection) -> set[str]:
    return {row[0] for row in conn.execute("SELECT nombre FROM arbitros;").fetchall()}


def add_arbitros(conn: sqlite3.Connection, *, n: int, seed: int = 2026) -> int:
    rng = random.Random(seed)

    name_pool = [
        "Alejandro",
        "Daniel",
        "Pablo",
        "Mario",
        "Javier",
        "Sergio",
        "Adrián",
        "Iván",
        "Álvaro",
        "Hugo",
        "Diego",
        "Lucas",
        "Carlos",
        "Miguel",
        "Marcos",
        "Rubén",
        "Raúl",
        "David",
        "Nicolás",
        "Gonzalo",
        "Víctor",
        "Manuel",
        "José",
        "Antonio",
        "Francisco",
    ]
    surname_pool = [
        "García",
        "Martínez",
        "López",
        "Sánchez",
        "Pérez",
        "Gómez",
        "Fernández",
        "Ruiz",
        "Díaz",
        "Moreno",
        "Muñoz",
        "Álvarez",
        "Romero",
        "Alonso",
        "Navarro",
        "Torres",
        "Domínguez",
        "Vargas",
        "Castillo",
        "Ortega",
    ]

    nivel_pool = [None, "Básico", "Intermedio", "Avanzado", "Federado"]

    existing = _existing_arbitro_names(conn)
    inserted = 0

    while inserted < n:
        nombre = f"{rng.choice(name_pool)} {rng.choice(surname_pool)} {rng.choice(surname_pool)}"
        if nombre in existing:
            continue
        existing.add(nombre)

        arbitro = ArbitroSeed(
            nombre=nombre,
            fecha_nacimiento=_random_birthdate(rng, 1980, 2004),
            curso=rng.choice(CURSOS),
            nivel=rng.choice(nivel_pool),
            observaciones=rng.choice(
                [
                    None,
                    "",
                    "Sin observaciones.",
                    "Buen control del partido.",
                    "Correcto manejo de ventajas.",
                ]
            ),
        )

        conn.execute(
            """
            INSERT INTO arbitros (nombre, fecha_nacimiento, curso, nivel, observaciones)
            VALUES (?, ?, ?, ?, ?);
            """,
            (arbitro.nombre, arbitro.fecha_nacimiento, arbitro.curso, arbitro.nivel, arbitro.observaciones),
        )
        inserted += 1

    return inserted


def main() -> int:
    parser = argparse.ArgumentParser(description="Añadir árbitros demo a la BD.")
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help=(
            "Ruta de la base de datos objetivo. Si no se indica, usa data/torneo.db del proyecto. "
            "Ejemplo (EXE): %LOCALAPPDATA%\\TorneoFutbol\\data\\torneo.db"
        ),
    )
    parser.add_argument(
        "--localappdata",
        action="store_true",
        help="Usar la BD persistente del EXE en %LOCALAPPDATA%/TorneoFutbol/data/torneo.db.",
    )
    parser.add_argument("-n", "--num", type=int, default=15, help="Número de árbitros a insertar (por defecto 15).")
    parser.add_argument("--seed", type=int, default=2026, help="Semilla aleatoria (por defecto 2026).")
    args = parser.parse_args()

    if args.db is not None and args.localappdata:
        raise SystemExit("Usa solo una opción: --db o --localappdata")

    db_path = args.db if args.db is not None else (_localappdata_db_path() if args.localappdata else _project_db_path())
    if not db_path.exists():
        raise SystemExit(
            f"No existe {db_path}. Ejecuta la app al menos una vez para que cree el esquema."
        )

    conn = _connect(db_path)
    try:
        before = conn.execute("SELECT COUNT(*) FROM arbitros;").fetchone()[0]
        with conn:
            inserted = add_arbitros(conn, n=args.num, seed=args.seed)
        after = conn.execute("SELECT COUNT(*) FROM arbitros;").fetchone()[0]
        print(f"DB: {db_path}")
        print(f"Árbitros insertados: {inserted}")
        print(f"Total árbitros: {after} (antes {before})")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
