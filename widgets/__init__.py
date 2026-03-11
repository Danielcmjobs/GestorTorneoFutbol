"""Widgets reutilizables (componentes UI).

Yo agrupo aquí componentes PySide6 independientes para reutilizarlos en distintas vistas.

Regla: este paquete NO debe importar nada de controladores/modelos/vistas.
"""

__all__ = ["RelojDigital"]


def __getattr__(name: str):
    # Yo hago imports perezosos para evitar efectos colaterales al ejecutar módulos
    # con `python -m ...`.
    if name == "RelojDigital":
        from .reloj_digital import RelojDigital

        return RelojDigital
    raise AttributeError(name)


def __dir__():
    return sorted(__all__)
