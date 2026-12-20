from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.contexts.trips.domain.model import Trip, TripStatus


@dataclass(frozen=True)
class TripFilter:
    route_id: UUID | None = None
    driver_id: UUID | None = None
    vehicle_id: UUID | None = None
    statuses: tuple[TripStatus, ...] = ()
    departure_from: datetime | None = None
    departure_to: datetime | None = None
    limit: int = 50
    offset: int = 0


class TripRepository(ABC):
    @abstractmethod
    def save(self, trip: Trip) -> None: ...

    @abstractmethod
    def get(self, trip_id: UUID, for_update: bool = False) -> Trip | None: ...

    @abstractmethod
    def find(self, criteria: TripFilter) -> list[Trip]: ...

    @abstractmethod
    def open_trips_near(self, *, driver_id: UUID, vehicle_id: UUID, start: datetime, end: datetime) -> list[Trip]:
        """Viajes abiertos del conductor o del vehículo con salida en [start, end]."""

    @abstractmethod
    def open_trips_of_vehicle(self, vehicle_id: UUID) -> list[Trip]:
        """Todos los viajes programados o en curso del vehículo, bloqueados para actualizarlos."""

    @abstractmethod
    def in_progress_for_vehicle(self, vehicle_id: UUID) -> Trip | None: ...

    @abstractmethod
    def with_active_reservation_of(self, student_id: UUID, *, scheduled_since: datetime) -> Trip | None:
        """Viaje en curso, o programado con salida desde ``scheduled_since``, donde el
        estudiante tiene una reserva activa. Los programados más antiguos se consideran vencidos."""

    @abstractmethod
    def expired_with_reservation_of(self, student_id: UUID, *, scheduled_before: datetime) -> list[Trip]:
        """Viajes programados con salida anterior a ``scheduled_before`` (vencidos) donde el
        estudiante sigue con una reserva activa. Se bloquean para actualizarlos."""

    @abstractmethod
    def stale_scheduled(self, *, scheduled_before: datetime, limit: int = 100) -> list[Trip]:
        """Viajes que siguen programados con salida anterior a ``scheduled_before`` (nunca
        iniciaron). Se bloquean para cerrarlos."""

    @abstractmethod
    def trips_of_student(self, student_id: UUID, limit: int = 50) -> list[Trip]: ...
