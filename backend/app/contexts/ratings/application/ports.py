"""Puertos del contexto de calificaciones: lo que necesita de otros contextos."""

from typing import Protocol
from uuid import UUID

from app.contexts.ratings.domain.model import RiddenTrip


class RideHistory(Protocol):
    """Viajes que hizo un estudiante (contexto trips)."""

    def ridden_trip(self, student_id: UUID, trip_id: UUID) -> RiddenTrip | None:
        """El viaje, si el estudiante subió al bus y su viaje ya terminó; si no, None."""
        ...


class DriverDirectory(Protocol):
    """Conductores registrados (contexto fleet)."""

    def exists(self, driver_id: UUID) -> bool:
        """Si existe un conductor con ese id."""
        ...

    def driver_id_of_user(self, user_id: UUID) -> UUID | None:
        """Perfil de conductor ligado a una cuenta de usuario, si tiene uno."""
        ...
