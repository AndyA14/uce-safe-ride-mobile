from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from app.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class TripScheduled(DomainEvent):
    trip_id: UUID
    route_id: UUID
    driver_id: UUID
    vehicle_id: UUID
    departure: datetime


@dataclass(frozen=True, kw_only=True)
class SeatReserved(DomainEvent):
    trip_id: UUID
    route_id: UUID
    student_id: UUID
    departure: datetime


@dataclass(frozen=True, kw_only=True)
class ReservationCancelled(DomainEvent):
    trip_id: UUID
    student_id: UUID


@dataclass(frozen=True, kw_only=True)
class TripStarted(DomainEvent):
    trip_id: UUID
    route_id: UUID
    vehicle_id: UUID
    driver_id: UUID
    waiting_students: tuple[UUID, ...] = field(default_factory=tuple)


@dataclass(frozen=True, kw_only=True)
class PassengerBoarded(DomainEvent):
    trip_id: UUID
    route_id: UUID
    student_id: UUID


@dataclass(frozen=True, kw_only=True)
class PassengerAlighted(DomainEvent):
    trip_id: UUID
    student_id: UUID


@dataclass(frozen=True, kw_only=True)
class TripCompleted(DomainEvent):
    trip_id: UUID
    route_id: UUID
    vehicle_id: UUID
    driver_id: UUID
    passengers_transported: int
    no_show_students: tuple[UUID, ...] = field(default_factory=tuple)
    # Estudiantes que hicieron el viaje completo (reciben el aviso para calificarlo).
    riders: tuple[UUID, ...] = field(default_factory=tuple)


@dataclass(frozen=True, kw_only=True)
class TripCancelled(DomainEvent):
    trip_id: UUID
    route_id: UUID
    reason: str
    affected_students: tuple[UUID, ...] = field(default_factory=tuple)


@dataclass(frozen=True, kw_only=True)
class BusStatusChanged(DomainEvent):
    """El conductor cambió el estado del bus (Saliendo, En ruta, Casi lleno, Lleno, En la UCE)."""

    trip_id: UUID
    # Valor de BusStatus (se guarda como texto para no importar el modelo aquí).
    status: str


@dataclass(frozen=True, kw_only=True)
class DriverAnnounced(DomainEvent):
    """El conductor envió un aviso a los estudiantes de la ruta ("Salida en 5 minutos"...)."""

    trip_id: UUID
    route_id: UUID
    # Valor de AnnouncementKind.
    kind: str
    # Solo en retrasos: minutos estimados y motivo opcional.
    delay_minutes: int | None = None
    reason: str | None = None
    # Estudiantes con reserva activa (esperando o a bordo) en el momento del aviso.
    passengers: tuple[UUID, ...] = field(default_factory=tuple)


@dataclass(frozen=True, kw_only=True)
class SubscriptionReservationFailed(DomainEvent):
    """No se pudo reservar solo el asiento de un suscrito (bus lleno, suspensión, otra reserva)."""

    student_id: UUID
    schedule_id: UUID
    trip_id: UUID
    reason: str
