"""Lo que el contexto de conducta necesita de otros contextos."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class TripContext:
    """Datos del viaje donde ocurrió el reporte (contextos trips, transit y fleet)."""

    # Usuario del conductor asignado.
    driver_user_id: UUID
    route_id: UUID
    route_name: str
    vehicle_id: UUID
    plate: str


class TripPassengers(Protocol):
    def trip_context(self, trip_id: UUID) -> TripContext | None:
        """El viaje con su conductor, ruta y bus; None si no existe."""
        ...

    def has_reservation(self, trip_id: UUID, student_id: UUID) -> bool:
        """Si el estudiante tiene (o tuvo) una reserva en ese viaje."""
        ...

    def seat_of(self, trip_id: UUID, student_id: UUID) -> int | None:
        """Asiento asignado al estudiante en ese viaje."""
        ...


class PeopleDirectory(Protocol):
    def name_of(self, user_id: UUID) -> str | None:
        """Nombre completo de la cuenta (estudiante o conductor)."""
        ...

    def plate_of(self, vehicle_id: UUID) -> str | None:
        """Placa del bus."""
        ...
