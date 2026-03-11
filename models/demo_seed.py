from __future__ import annotations

import logging
import random
from dataclasses import dataclass
from datetime import date

logger = logging.getLogger(__name__)

from PySide6.QtSql import QSqlDatabase, QSqlQuery
from PySide6.QtSql import QSqlDriver


from models.schemas.constantes import CURSOS


@dataclass(frozen=True)
class EquipoSeed:
    nombre: str
    curso: str
    color_camiseta: str


@dataclass(frozen=True)
class ArbitroSeed:
    nombre: str
    fecha_nacimiento: str
    curso: str
    nivel: str | None
    observaciones: str | None


def _scalar_int(db: QSqlDatabase, sql: str) -> int:
    q = QSqlQuery(db)
    if not q.exec(sql):
        raise RuntimeError(q.lastError().text())
    if not q.next():
        return 0
    try:
        return int(q.value(0))
    except Exception:
        logger.debug("No se pudo convertir valor escalar a int", exc_info=True)
        return 0


def _random_birthdate(rng: random.Random, year_min: int, year_max: int) -> str:
    year = rng.randint(year_min, year_max)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    return date(year, month, day).isoformat()


def _exec_prepared(db: QSqlDatabase, sql: str, values: list[object]) -> int:
    q = QSqlQuery(db)
    q.prepare(sql)
    for v in values:
        q.addBindValue(v)
    if not q.exec():
        raise RuntimeError(f"{q.lastError().text()}\nSQL: {sql}")
    # lastInsertId puede venir como QVariant.
    try:
        return int(q.lastInsertId())
    except Exception:
        return -1


def ensure_demo_seeded(db: QSqlDatabase) -> bool:
    """Inserta datos demo en una BD vacía.

    Objetivo (lo pedido para la entrega):
    - 16 equipos VALIDADO con 9 jugadores cada uno.
    - 1 equipo BORRADOR con 8 jugadores (incompleto).
    - 9 árbitros en total.

    Idempotente: si ya hay equipos o árbitros, no toca nada.

    Devuelve True si insertó datos, False si ya existían.
    """

    equipos = _scalar_int(db, "SELECT COUNT(*) FROM equipos;")
    arbitros = _scalar_int(db, "SELECT COUNT(*) FROM arbitros;")
    jugadores = _scalar_int(db, "SELECT COUNT(*) FROM jugadores;")

    # Regla conservadora: solo seed si está totalmente vacía.
    if equipos > 0 or arbitros > 0 or jugadores > 0:
        return False

    rng_teams = random.Random(1337)
    rng_players = random.Random(7331)
    rng_arbitros = random.Random(2026)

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

    def unique_team_name(base: str, curso: str) -> str:
        return f"{base} ({curso})"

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

    posiciones_full = [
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
    posiciones_incomplete = [
        "Portero",
        "Defensa",
        "Defensa",
        "Defensa",
        "Centrocampista",
        "Centrocampista",
        "Centrocampista",
        "Delantero",
    ]

    used_player_names: set[str] = set()

    # Nota: QSqlDatabase normalmente está en autocommit; forzamos transacción si se puede.
    started_tx = bool(db.transaction())

    try:
        # 16 equipos completos
        for equipo in equipos_seed:
            nombre = unique_team_name(equipo.nombre, equipo.curso)
            equipo_id = _exec_prepared(
                db,
                "INSERT INTO equipos (nombre, curso, color_camiseta, logo, estado) VALUES (?, ?, ?, NULL, 'VALIDADO');",
                [nombre, equipo.curso, equipo.color_camiseta],
            )

            for pos in posiciones_full:
                for _ in range(200):
                    jugador_nombre = (
                        f"{rng_players.choice(name_pool)} {rng_players.choice(surname_pool)} {rng_players.choice(surname_pool)}"
                    )
                    if jugador_nombre not in used_player_names:
                        used_player_names.add(jugador_nombre)
                        break
                else:
                    jugador_nombre = f"{rng_players.choice(name_pool)} {rng_players.choice(surname_pool)}"

                fecha = _random_birthdate(rng_players, 2006, 2009)
                if pos == "Delantero":
                    goles = rng_players.randint(0, 7)
                elif pos == "Centrocampista":
                    goles = rng_players.randint(0, 4)
                elif pos == "Defensa":
                    goles = rng_players.randint(0, 2)
                else:
                    goles = rng_players.randint(0, 1)

                amarillas = rng_players.randint(0, 2)
                rojas = rng_players.choice([0, 0, 0, 1])

                _exec_prepared(
                    db,
                    """
                    INSERT INTO jugadores (
                        nombre, fecha_nacimiento, curso, posicion,
                        goles, tarjetas_amarillas, tarjetas_rojas,
                        equipo_id
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                    """.strip(),
                    [
                        jugador_nombre,
                        fecha,
                        equipo.curso,
                        pos,
                        goles,
                        amarillas,
                        rojas,
                        equipo_id,
                    ],
                )

        # 1 equipo incompleto
        incomplete_team_name = "Equipo Incompleto (Demo)"
        incomplete_team_id = _exec_prepared(
            db,
            "INSERT INTO equipos (nombre, curso, color_camiseta, logo, estado) VALUES (?, ?, ?, NULL, 'BORRADOR');",
            [incomplete_team_name, "2º DAM", "Gris"],
        )

        for pos in posiciones_incomplete:
            for _ in range(200):
                jugador_nombre = (
                    f"{rng_teams.choice(name_pool)} {rng_teams.choice(surname_pool)} {rng_teams.choice(surname_pool)}"
                )
                if jugador_nombre not in used_player_names:
                    used_player_names.add(jugador_nombre)
                    break
            else:
                jugador_nombre = f"{rng_teams.choice(name_pool)} {rng_teams.choice(surname_pool)}"

            fecha = _random_birthdate(rng_teams, 2006, 2009)
            if pos == "Delantero":
                goles = rng_teams.randint(0, 5)
            elif pos == "Centrocampista":
                goles = rng_teams.randint(0, 3)
            elif pos == "Defensa":
                goles = rng_teams.randint(0, 2)
            else:
                goles = rng_teams.randint(0, 1)

            amarillas = rng_teams.randint(0, 2)
            rojas = rng_teams.choice([0, 0, 0, 1])

            _exec_prepared(
                db,
                """
                INSERT INTO jugadores (
                    nombre, fecha_nacimiento, curso, posicion,
                    goles, tarjetas_amarillas, tarjetas_rojas,
                    equipo_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """.strip(),
                [
                    jugador_nombre,
                    fecha,
                    "2º DAM",
                    pos,
                    goles,
                    amarillas,
                    rojas,
                    incomplete_team_id,
                ],
            )

        # 9 árbitros
        niveles = [None, "Básico", "Intermedio", "Avanzado", "Federado"]
        observaciones_pool = [
            None,
            "",
            "Sin observaciones.",
            "Buen control del partido.",
            "Correcto manejo de ventajas.",
        ]

        used_arbitro_names: set[str] = set()
        for _ in range(9):
            # Asegurar unicidad de nombre en el seed
            for __ in range(200):
                arbitro_nombre = (
                    f"{rng_arbitros.choice(name_pool)} {rng_arbitros.choice(surname_pool)} {rng_arbitros.choice(surname_pool)}"
                )
                if arbitro_nombre not in used_arbitro_names:
                    used_arbitro_names.add(arbitro_nombre)
                    break
            else:
                arbitro_nombre = f"{rng_arbitros.choice(name_pool)} {rng_arbitros.choice(surname_pool)}"

            arbitro = ArbitroSeed(
                nombre=arbitro_nombre,
                fecha_nacimiento=_random_birthdate(rng_arbitros, 1980, 2004),
                curso=rng_arbitros.choice(CURSOS),
                nivel=rng_arbitros.choice(niveles),
                observaciones=rng_arbitros.choice(observaciones_pool),
            )

            _exec_prepared(
                db,
                "INSERT INTO arbitros (nombre, fecha_nacimiento, curso, nivel, observaciones) VALUES (?, ?, ?, ?, ?);",
                [arbitro.nombre, arbitro.fecha_nacimiento, arbitro.curso, arbitro.nivel, arbitro.observaciones],
            )

        if started_tx:
            if not db.driver().hasFeature(QSqlDriver.DriverFeature.Transactions):
                # Por seguridad: si Qt dice que no hay transacciones, no intentamos commit.
                return True
            if not db.commit():
                raise RuntimeError("No se pudo hacer commit de la transacción de seed")

        return True
    except Exception:
        try:
            if started_tx:
                db.rollback()
        except Exception:
            pass
        raise
