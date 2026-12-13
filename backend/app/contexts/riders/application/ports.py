from typing import Protocol
from uuid import UUID


class StudentDirectory(Protocol):
    def full_name_of_student(self, user_id: UUID) -> str | None:
        """Nombre del estudiante si la cuenta existe y es STUDENT."""
        ...


class RouteChecker(Protocol):
    def is_active_route(self, route_id: UUID) -> bool: ...
