import os
import sqlite3


def main() -> int:
    db_path = os.path.join(
        os.environ.get("LOCALAPPDATA", ""), "TorneoFutbol", "data", "torneo.db"
    )
    if not os.path.exists(db_path):
        print(f"DB not found: {db_path}")
        return 2

    con = sqlite3.connect(db_path)
    try:
        cur = con.cursor()
        for table in ("equipos", "jugadores", "arbitros"):
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            print(f"{table}={cur.fetchone()[0]}")

        try:
            cur.execute("SELECT COUNT(*) FROM equipos WHERE estado='BORRADOR'")
            print(f"equipos_borrador={cur.fetchone()[0]}")
        except sqlite3.Error:
            print("equipos_borrador=N/A")
    finally:
        con.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
