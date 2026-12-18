from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from app.shared.domain.geo import GeoPoint


@dataclass(frozen=True)
class TripSnapshot:
    trip_id: UUID
    route_id: UUID
    vehicle_id: UUID
    driver_user_id: UUID | None
    in_progress: bool


@dataclass(frozen=True)
class WaitingPassenger:
    """Estudiante con reserva que todavía no sube al bus."""

    # Cuenta del estudiante.
    student_id: UUID
    # Parada donde lo espera.
    stop_id: UUID


class TripDirectory(Protocol):
    def snapshot(self, trip_id: UUID) -> TripSnapshot | None: ...

    def in_progress_for_vehicle(self, vehicle_id: UUID) -> TripSnapshot | None: ...

    def waiting_passengers(self, trip_id: UUID) -> list[WaitingPassenger]:
        """Reservas del viaje que siguen esperando en una parada (no han abordado)."""
        ...


class StopLocator(Protocol):
    def location_of(self, stop_id: UUID) -> GeoPoint | None: ...
