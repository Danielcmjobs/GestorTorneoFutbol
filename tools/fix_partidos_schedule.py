from __future__ import annotations

import argparse
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path


MORNING_TIME = "10:00"
AFTERNOON_TIME = "17:00"


@dataclass(frozen=True)
class Partido:
    id: int
    ronda: str
    equipo_local_id: int
    equipo_visitante_id: int


def _project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _db_path() -> Path:
    return _project_root() / "data" / "torneo.db"


def _connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def _fetch_arbitro_ids(conn: sqlite3.Connection) -> list[int]:
    return [int(r[0]) for r in conn.execute("SELECT id FROM arbitros ORDER BY id;").fetchall()]


def _fetch_partidos(conn: sqlite3.Connection) -> list[Partido]:
    rows = conn.execute(
        """
        SELECT id, ronda, equipo_local_id, equipo_visitante_id
        FROM partidos
        ORDER BY
            CASE ronda
                WHEN 'Octavos' THEN 1
                WHEN 'Cuartos' THEN 2
                WHEN 'Semis' THEN 3
                WHEN 'Final' THEN 4
                ELSE 99
            END,
            id;
        """
    ).fetchall()
    return [
        Partido(
            id=int(r["id"]),
            ronda=str(r["ronda"]),
            equipo_local_id=int(r["equipo_local_id"]),
            equipo_visitante_id=int(r["equipo_visitante_id"]),
        )
        for r in rows
    ]


def _iso(dt: datetime) -> str:
    # ISO compatible con Qt.ISODate (sin zona horaria)
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


def fix_schedule(
    conn: sqlite3.Connection,
    *,
    start_date: datetime,
) -> tuple[int, int]:
    arbitros = _fetch_arbitro_ids(conn)
    partidos = _fetch_partidos(conn)

    if not partidos:
        return 0, 0

    if not arbitros:
        raise RuntimeError("No hay árbitros en la BD.")

    # Reglas:
    # - Máx 2 partidos por día: uno por la mañana y otro por la tarde.
    # - Un árbitro no puede arbitrar 2 veces el mismo día.
    # Estrategia: asignar partidos secuencialmente buscando el primer hueco válido.

    used_slot_by_day: dict[str, set[str]] = {}
    used_arbitro_by_day: dict[str, set[int]] = {}

    updated = 0

    # Si hay solo 1 árbitro, forzamos 1 partido por día (solo mañana), para no romper la regla.
    max_slots_per_day = 2 if len(arbitros) >= 2 else 1

    slot_order = ["M", "T"] if max_slots_per_day == 2 else ["M"]

    def slot_time(slot: str) -> str:
        return MORNING_TIME if slot == "M" else AFTERNOON_TIME

    arb_cursor = 0

    for p in partidos:
        placed = False
        for day_offset in range(0, 365):
            d = (start_date + timedelta(days=day_offset)).date().isoformat()
            used_slot_by_day.setdefault(d, set())
            used_arbitro_by_day.setdefault(d, set())

            for slot in slot_order:
                if slot in used_slot_by_day[d]:
                    continue

                # Buscar un árbitro disponible ese día
                for _ in range(len(arbitros)):
                    arb_id = arbitros[arb_cursor % len(arbitros)]
                    arb_cursor += 1
                    if arb_id in used_arbitro_by_day[d]:
                        continue

                    dt = datetime.fromisoformat(f"{d}T{slot_time(slot)}:00")

                    conn.execute(
                        "UPDATE partidos SET fecha_hora = ?, arbitro_id = ? WHERE id = ?;",
                        (_iso(dt), arb_id, p.id),
                    )
                    used_slot_by_day[d].add(slot)
                    used_arbitro_by_day[d].add(arb_id)
                    updated += 1
                    placed = True
                    break

                if placed:
                    break

            if placed:
                break

        if not placed:
            raise RuntimeError(f"No se pudo asignar fecha/árbitro para partido id={p.id}")

    # Quick stats
    total = conn.execute("SELECT COUNT(*) FROM partidos;").fetchone()[0]
    return updated, int(total)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reprograma y reasigna árbitros a los partidos existentes para cumplir reglas (2/día mañana+tarde y árbitro no repite día)."
    )
    parser.add_argument(
        "--start",
        default=None,
        help="Fecha de inicio (YYYY-MM-DD). Por defecto: mañana.",
    )
    args = parser.parse_args()

    db_path = _db_path()
    if not db_path.exists():
        raise SystemExit(f"No existe {db_path}. Ejecuta la app al menos una vez.")

    if args.start:
        start_dt = datetime.fromisoformat(args.start)
    else:
        start_dt = datetime.now() + timedelta(days=1)

    conn = _connect(db_path)
    try:
        with conn:
            updated, total = fix_schedule(conn, start_date=start_dt)
        print(f"DB: {db_path}")
        print(f"Partidos actualizados: {updated}/{total}")

        # Validaciones rápidas (informativas)
        dup_slot = conn.execute(
            """
            SELECT date(fecha_hora) AS d,
                   CASE WHEN time(fecha_hora) < '14:00:00' THEN 'M' ELSE 'T' END AS slot,
                   COUNT(*) AS c
            FROM partidos
            GROUP BY d, slot
            HAVING c > 1;
            """
        ).fetchall()
        dup_arb = conn.execute(
            """
            SELECT date(fecha_hora) AS d, arbitro_id, COUNT(*) AS c
            FROM partidos
            GROUP BY d, arbitro_id
            HAVING c > 1;
            """
        ).fetchall()

        print(f"Conflictos por franja (debería ser 0): {len(dup_slot)}")
        print(f"Conflictos por árbitro/día (debería ser 0): {len(dup_arb)}")

        sample = conn.execute(
            """
            SELECT id, ronda, fecha_hora, arbitro_id
            FROM partidos
            ORDER BY date(fecha_hora), time(fecha_hora), id
            LIMIT 10;
            """
        ).fetchall()
        if sample:
            print("Muestra (primeros 10):")
            for r in sample:
                print(f"- id={r['id']} ronda={r['ronda']} fecha={r['fecha_hora']} arbitro_id={r['arbitro_id']}")

        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
