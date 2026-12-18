from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.riders.domain.model import RiderProfile


class RiderProfileRepository(ABC):
    @abstractmethod
    def save(self, profile: RiderProfile) -> None: ...

    @abstractmethod
    def get_by_user(self, user_id: UUID) -> RiderProfile | None: ...

    @abstractmethod
    def followers_of_route(self, route_id: UUID) -> list[UUID]:
        """Usuarios (estudiantes) que tienen la ruta en sus favoritas.

        Son los "suscriptores" que reciben los avisos de salida de la ruta.
        """
