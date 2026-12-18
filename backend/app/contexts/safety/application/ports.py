"""Puertos del contexto de seguridad: lo que necesita de otros contextos."""

from typing import Protocol
from uuid import UUID

from app.contexts.safety.domain.model import TripSnapshot
from app.shared.domain.geo import GeoPoint
from app.shared.domain.roles import Role


class TripLocator(Protocol):
    """Encuentra el viaje en el que está quien reporta (contexto trips).

    Así la app no tiene que enviar el id del viaje: el backend lo deduce y nadie puede
    reportar en nombre de un bus en el que no viaja.
    """

    def current_trip_of(self, user_id: UUID, role: Role) -> TripSnapshot | None:
        """Conductor: su viaje en curso. Estudiante: el viaje donde tiene una reserva activa."""
        ...


class LastKnownPosition(Protocol):
    """Última ubicación conocida del bus de un viaje (contexto tracking).

    Sirve de respaldo cuando el teléfono no envía la ubicación (permiso denegado o sin GPS):
    la central igual sabe dónde está el bus.
    """

    def of_trip(self, trip_id: UUID) -> GeoPoint | None: ...
