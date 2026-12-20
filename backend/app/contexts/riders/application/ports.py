from typing import Protocol
from uuid import UUID


class StudentDirectory(Protocol):
    def full_name_of_student(self, user_id: UUID) -> str | None:
        """Nombre del estudiante si la cuenta existe y es STUDENT."""
        ...


class RouteChecker(Protocol):
    def is_active_route(self, route_id: UUID) -> bool: ...


class RouteStopNames(Protocol):
    """Nombres de la ruta y de la parada (contexto transit) para validar el recordatorio."""

    def names_on_route(self, route_id: UUID, stop_id: UUID) -> tuple[str, str] | None:
        """(ruta, parada) si la parada pertenece a la ruta; None si no."""
        ...
