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


@dataclass(frozen=True, kw_only=True)
class TripCancelled(DomainEvent):
    trip_id: UUID
    route_id: UUID
    reason: str
    affected_students: tuple[UUID, ...] = field(default_factory=tuple)
