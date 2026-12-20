"""Puertos del contexto de seguridad: lo que necesita de otros contextos."""

from dataclasses import dataclass
from datetime import datetime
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


@dataclass(frozen=True)
class SharedTripView:
    """Lo que ve la familia del viaje compartido (contextos trips, transit, fleet y tracking).

    Solo datos del bus y del viaje: nada de otros pasajeros.
    """

    trip_id: UUID
    # Estado del viaje: SCHEDULED, IN_PROGRESS, COMPLETED o CANCELLED.
    status: str
    departure: datetime
    route_name: str
    vehicle_plate: str
    vehicle_model: str | None
    driver_name: str
    # Estado de la reserva de cada estudiante del viaje (RESERVED, BOARDED...).
    riders: dict[UUID, str]
    # Última posición del bus y cuándo llegó (None si todavía no envió).
    last_location: GeoPoint | None
    last_position_at: datetime | None


class ShareableTrips(Protocol):
    def view_of(self, trip_id: UUID) -> SharedTripView | None: ...


class StudentNames(Protocol):
    """Nombre del estudiante (contexto identity) para los mensajes a sus contactos."""

    def name_of(self, user_id: UUID) -> str | None: ...


class ContactMessenger(Protocol):
    """Canal para escribir a los contactos de confianza (SMS o WhatsApp en producción)."""

    def send(self, phone: str, text: str) -> None: ...
