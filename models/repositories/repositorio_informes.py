# ──────────────────────────────────────────────────────────────────────
# repositorio_informes.py
# ──────────────────────────────────────────────────────────────────────
# Capa de DATOS (Modelo) del patrón MVC para los informes PDF.
#
# Este módulo proporciona consultas auxiliares que necesita el
# diálogo de informes (nombres de equipos, rondas disponibles).
#
# La generación del PDF se delega íntegramente a JasperReports
# (vía pyreportjasper), que consulta la BD directamente con JDBC.
# ──────────────────────────────────────────────────────────────────────

from __future__ import annotations

from PySide6.QtSql import QSqlDatabase, QSqlQuery


class RepositorioInformes:
    """Repositorio de datos exclusivo para la generación de informes.

    Recibe la conexión a la base de datos (QSqlDatabase) y expone métodos
    que devuelven listas/dicts ya procesados, listos para que el generador
    de PDF los consuma sin preocuparse de SQL.
    """

    def __init__(self, db: QSqlDatabase) -> None:
        # Guardamos la referencia a la conexión compartida de la app.
        self.db = db

    # =================================================================
    # ══ Listas auxiliares (filtros del diálogo de informes) ══════════
    # =================================================================

    def obtener_nombres_equipos(self) -> list[tuple[int, str]]:
        """Lista de (id, nombre) de todos los equipos para los combos de filtro."""
        q = QSqlQuery(self.db)
        if not q.exec("SELECT id, nombre FROM equipos ORDER BY nombre;"):
            return []

        resultado: list[tuple[int, str]] = []
        while q.next():
            resultado.append((int(q.value(0)), str(q.value(1))))
        return resultado

    def obtener_rondas_disponibles(self) -> list[str]:
        """Rondas que tienen al menos un partido registrado.

        Se usa para rellenar el combo de filtro por ronda.
        """
        q = QSqlQuery(self.db)
        if not q.exec("SELECT DISTINCT ronda FROM partidos ORDER BY ronda;"):
            return []

        rondas: list[str] = []
        while q.next():
            rondas.append(str(q.value(0)))
        return rondas
