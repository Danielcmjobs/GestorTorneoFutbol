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


@dataclass(frozen=True)
class EquipoSeed:
    nombre: str
    curso: str
    color_camiseta: str


def _project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _project_db_path() -> Path:
    return _project_root() / "data" / "torneo.db"


def _localappdata_db_path(app_name: str = "TorneoFutbol") -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        # Fallback raro, pero mejor que explotar sin contexto.
        return Path.home() / f".{app_name}" / "data" / "torneo.db"
    return Path(base) / app_name / "data" / "torneo.db"


def _connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    # Timeout corto para no “quedarnos colgados” si el EXE tiene la BD abierta.
    conn = sqlite3.connect(db_path, timeout=1.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA busy_timeout = 2000;")
    return conn


def _table_has_column(conn: sqlite3.Connection, table: str, column: str) -> bool:
    rows = conn.execute(f"PRAGMA table_info({table});").fetchall()
    return any(r["name"] == column for r in rows)


def _ensure_schema_compatible(conn: sqlite3.Connection) -> None:
    # El esquema lo crea la app, pero aquí aseguramos que existe la columna estado.
    if not _table_has_column(conn, "equipos", "estado"):
        conn.execute("ALTER TABLE equipos ADD COLUMN estado TEXT NOT NULL DEFAULT 'BORRADOR';")


def _existing_team_names(conn: sqlite3.Connection) -> set[str]:
    return {row[0] for row in conn.execute("SELECT nombre FROM equipos;").fetchall()}


def _existing_arbitro_names(conn: sqlite3.Connection) -> set[str]:
    return {row[0] for row in conn.execute("SELECT nombre FROM arbitros;").fetchall()}


def _random_birthdate(rng: random.Random, year_min: int, year_max: int) -> str:
    year = rng.randint(year_min, year_max)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    return date(year, month, day).isoformat()


def _seed_players_for_team(
    conn: sqlite3.Connection,
    *,
    rng: random.Random,
    equipo_id: int,
    curso: str,
    used_names: set[str],
    surname_pool: list[str],
    name_pool: list[str],
) -> None:
    # 9 jugadores: 1 P, 3 D, 3 C, 2 DL
    posiciones = [
        "Portero",
        "Defensa",
        "Defensa",
        "Defensa",
        "Centrocampista",
        "Centrocampista",
        "Centrocampista",
        "Delantero",
        "Delantero",
    ]

    for pos in posiciones:
        # Nombre realista (sin duplicar demasiado)
        for _ in range(200):
            nombre = f"{rng.choice(name_pool)} {rng.choice(surname_pool)} {rng.choice(surname_pool)}"
            if nombre not in used_names:
                used_names.add(nombre)
                break
        else:
            nombre = f"{rng.choice(name_pool)} {rng.choice(surname_pool)}"

        fecha = _random_birthdate(rng, 2006, 2009)

        if pos == "Delantero":
            goles = rng.randint(0, 7)
        elif pos == "Centrocampista":
            goles = rng.randint(0, 4)
        elif pos == "Defensa":
            goles = rng.randint(0, 2)
        else:
            goles = rng.randint(0, 1)

        amarillas = rng.randint(0, 2)
        rojas = rng.choice([0, 0, 0, 1])

        conn.execute(
            """
            INSERT INTO jugadores (
                nombre, fecha_nacimiento, curso, posicion,
                goles, tarjetas_amarillas, tarjetas_rojas,
                equipo_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (nombre, fecha, curso, pos, goles, amarillas, rojas, equipo_id),
        )


def _seed_incomplete_players_for_team(
    conn: sqlite3.Connection,
    *,
    rng: random.Random,
    equipo_id: int,
    curso: str,
    used_names: set[str],
    surname_pool: list[str],
    name_pool: list[str],
    target_players: int = 8,
) -> None:
    if target_players <= 0:
        return

    # 8 jugadores: 1 P, 3 D, 3 C, 1 DL (equipo incompleto)
    posiciones_base = [
        "Portero",
        "Defensa",
        "Defensa",
        "Defensa",
        "Centrocampista",
        "Centrocampista",
        "Centrocampista",
        "Delantero",
    ]
    posiciones = posiciones_base[:target_players]

    for pos in posiciones:
        for _ in range(200):
            nombre = f"{rng.choice(name_pool)} {rng.choice(surname_pool)} {rng.choice(surname_pool)}"
            if nombre not in used_names:
                used_names.add(nombre)
                break
        else:
            nombre = f"{rng.choice(name_pool)} {rng.choice(surname_pool)}"

        fecha = _random_birthdate(rng, 2006, 2009)
        if pos == "Delantero":
            goles = rng.randint(0, 5)
        elif pos == "Centrocampista":
            goles = rng.randint(0, 3)
        elif pos == "Defensa":
            goles = rng.randint(0, 2)
        else:
            goles = rng.randint(0, 1)

        amarillas = rng.randint(0, 2)
        rojas = rng.choice([0, 0, 0, 1])

        conn.execute(
            """
            INSERT INTO jugadores (
                nombre, fecha_nacimiento, curso, posicion,
                goles, tarjetas_amarillas, tarjetas_rojas,
                equipo_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (nombre, fecha, curso, pos, goles, amarillas, rojas, equipo_id),
        )


def _seed_arbitros(conn: sqlite3.Connection, *, target_total: int = 9, seed: int = 2026) -> int:
    if target_total <= 0:
        return 0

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
    current_total = len(existing)
    to_insert = max(0, int(target_total) - int(current_total))
    inserted = 0

    while inserted < to_insert:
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


def seed_16_equipos_y_jugadores(conn: sqlite3.Connection, *, target_teams: int = 16) -> tuple[int, int]:
    rng = random.Random(1337)

    equipos_seed: list[EquipoSeed] = [
        EquipoSeed("IES Alborán", "1º DAM", "Azul"),
        EquipoSeed("IES Alborán", "2º DAM", "Azul"),
        EquipoSeed("IES Costa Sur", "1º DAW", "Rojo"),
        EquipoSeed("IES Costa Sur", "2º DAW", "Rojo"),
        EquipoSeed("IES Sierra Blanca", "1º ASIR", "Verde"),
        EquipoSeed("IES Sierra Blanca", "2º ASIR", "Verde"),
        EquipoSeed("IES Bahía", "1º DAM", "Negro"),
        EquipoSeed("IES Bahía", "2º DAW", "Blanco"),
        EquipoSeed("IES Mirador", "1º DAW", "Amarillo"),
        EquipoSeed("IES Mirador", "2º DAM", "Morado"),
        EquipoSeed("IES Alameda", "1º ASIR", "Naranja"),
        EquipoSeed("IES Alameda", "2º ASIR", "Gris"),
        EquipoSeed("IES Atlántico", "1º DAM", "Granate"),
        EquipoSeed("IES Atlántico", "2º DAM", "Turquesa"),
        EquipoSeed("IES Nuevo Horizonte", "1º DAW", "Azul marino"),
        EquipoSeed("IES Nuevo Horizonte", "2º DAW", "Verde lima"),
    ]

    # Ajuste de nombres para que sean únicos por DB (nombre UNIQUE)
    existing = _existing_team_names(conn)

    def unique_team_name(base: str, curso: str) -> str:
        # Mantenerlo realista: añadir sufijo del curso al nombre.
        return f"{base} ({curso})"

    equipos_to_insert: list[EquipoSeed] = []
    for e in equipos_seed:
        nombre = unique_team_name(e.nombre, e.curso)
        if nombre in existing:
            continue
        equipos_to_insert.append(EquipoSeed(nombre, e.curso, e.color_camiseta))

    # Si ya había algunos, completar con equipos adicionales (también realistas)
    extra_bases = [
        "IES Torre del Mar",
        "IES Vega",
        "IES La Paloma",
        "IES Los Pinos",
        "IES Guadalmar",
        "IES La Ribera",
        "IES Las Dunas",
        "IES Campo Verde",
    ]

    while len(equipos_to_insert) + len(existing) < target_teams:
        base = rng.choice(extra_bases)
        curso = rng.choice(CURSOS)
        nombre = unique_team_name(base, curso)
        if nombre in existing or any(x.nombre == nombre for x in equipos_to_insert):
            continue
        color = rng.choice(["Azul", "Rojo", "Verde", "Negro", "Blanco", "Amarillo", "Morado", "Naranja"])
        equipos_to_insert.append(EquipoSeed(nombre, curso, color))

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

    used_names: set[str] = set()

    inserted_teams = 0
    inserted_players = 0

    for equipo in equipos_to_insert:
        cur = conn.execute(
            "INSERT INTO equipos (nombre, curso, color_camiseta, logo, estado) VALUES (?, ?, ?, NULL, 'VALIDADO');",
            (equipo.nombre, equipo.curso, equipo.color_camiseta),
        )
        equipo_id = int(cur.lastrowid)
        inserted_teams += 1

        before = conn.execute("SELECT COUNT(*) FROM jugadores;").fetchone()[0]
        _seed_players_for_team(
            conn,
            rng=rng,
            equipo_id=equipo_id,
            curso=equipo.curso,
            used_names=used_names,
            surname_pool=surname_pool,
            name_pool=name_pool,
        )
        after = conn.execute("SELECT COUNT(*) FROM jugadores;").fetchone()[0]
        inserted_players += int(after - before)

    return inserted_teams, inserted_players


def seed_incomplete_team(conn: sqlite3.Connection, *, team_name: str, curso: str, target_players: int = 8) -> tuple[int, int]:
    existing = _existing_team_names(conn)
    if team_name in existing:
        return 0, 0

    rng = random.Random(404)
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
    used_names: set[str] = set()

    cur = conn.execute(
        "INSERT INTO equipos (nombre, curso, color_camiseta, logo, estado) VALUES (?, ?, ?, NULL, 'BORRADOR');",
        (team_name, curso, "Gris"),
    )
    equipo_id = int(cur.lastrowid)

    before = conn.execute("SELECT COUNT(*) FROM jugadores;").fetchone()[0]
    _seed_incomplete_players_for_team(
        conn,
        rng=rng,
        equipo_id=equipo_id,
        curso=curso,
        used_names=used_names,
        surname_pool=surname_pool,
        name_pool=name_pool,
        target_players=target_players,
    )
    after = conn.execute("SELECT COUNT(*) FROM jugadores;").fetchone()[0]
    return 1, int(after - before)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Seed demo completo (1 comando): 16 equipos completos (9 jugadores), "
            "1 equipo incompleto (8 jugadores) y 9 árbitros."
        )
    )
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
    parser.add_argument(
        "--target-teams",
        type=int,
        default=16,
        help="Número total objetivo de equipos completos (VALIDADO) tras el seed (por defecto 16).",
    )
    parser.add_argument(
        "--include-incomplete-team",
        action="store_true",
        default=True,
        help="Añadir un equipo BORRADOR con 8 jugadores (por defecto: activado).",
    )
    parser.add_argument(
        "--incomplete-players",
        type=int,
        default=8,
        help="Número de jugadores del equipo incompleto (por defecto 8).",
    )
    parser.add_argument(
        "--target-arbitros",
        type=int,
        default=9,
        help="Número total objetivo de árbitros en la BD (por defecto 9).",
    )
    parser.add_argument(
        "--arbitros-seed",
        type=int,
        default=2026,
        help="Semilla aleatoria para generación de árbitros (por defecto 2026).",
    )
    args = parser.parse_args()

    if args.db is not None and args.localappdata:
        raise SystemExit("Usa solo una opción: --db o --localappdata")

    db_path = args.db if args.db is not None else (_localappdata_db_path() if args.localappdata else _project_db_path())
    if not db_path.exists():
        raise SystemExit(
            f"No existe {db_path}. Ejecuta la app al menos una vez para que cree el esquema."
        )

    try:
        conn = _connect(db_path)
    except sqlite3.OperationalError as e:
        raise SystemExit(
            f"No se pudo abrir la BD: {db_path}\n\n"
            f"Detalle: {e}\n\n"
            "Si pone 'database is locked', cierra la app (.exe o main.py) y vuelve a ejecutar el seed."
        )
    try:
        _ensure_schema_compatible(conn)
        try:
            with conn:
                teams, players = seed_16_equipos_y_jugadores(conn, target_teams=args.target_teams)
                incomplete_teams = 0
                incomplete_players = 0
                if args.include_incomplete_team:
                    incomplete_teams, incomplete_players = seed_incomplete_team(
                        conn,
                        team_name="Equipo Incompleto (Demo)",
                        curso="2º DAM",
                        target_players=args.incomplete_players,
                    )

                arbitros_inserted = _seed_arbitros(
                    conn,
                    target_total=args.target_arbitros,
                    seed=args.arbitros_seed,
                )
        except sqlite3.OperationalError as e:
            raise SystemExit(
                f"Error escribiendo en la BD: {db_path}\n\n"
                f"Detalle: {e}\n\n"
                "Si pone 'database is locked', cierra la app y vuelve a ejecutar el seed."
            )
        print(f"DB: {db_path}")
        print(f"Equipos insertados: {teams}")
        print(f"Jugadores insertados: {players}")
        if args.include_incomplete_team:
            print(f"Equipo incompleto insertado: {incomplete_teams}")
            print(f"Jugadores del equipo incompleto insertados: {incomplete_players}")
        print(f"Árbitros insertados: {arbitros_inserted}")
        total_equipos = conn.execute("SELECT COUNT(*) FROM equipos;").fetchone()[0]
        total_jugadores = conn.execute("SELECT COUNT(*) FROM jugadores;").fetchone()[0]
        total_arbitros = conn.execute("SELECT COUNT(*) FROM arbitros;").fetchone()[0]
        total_porteros = conn.execute(
            "SELECT COUNT(*) FROM jugadores WHERE posicion = 'Portero';"
        ).fetchone()[0]
        print(f"Total equipos: {total_equipos}")
        print(f"Total jugadores: {total_jugadores}")
        print(f"Total árbitros: {total_arbitros}")
        print(f"Total porteros: {total_porteros}")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
