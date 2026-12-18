from datetime import datetime
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, Field

from app.contexts.trips.domain.model import (
    MAX_DELAY_MINUTES,
    MAX_DELAY_REASON_LENGTH,
    AnnouncementKind,
    BusStatus,
    Reservation,
    ReservationStatus,
    Trip,
    TripStatus,
)


class ScheduleTripIn(BaseModel):
    route_id: UUID
    driver_id: UUID = Field(description="Id del perfil de conductor (fleet)")
    vehicle_id: UUID
    departure: AwareDatetime = Field(examples=["2026-12-15T07:00:00-05:00"])
    capacity: int | None = Field(default=None, ge=1, le=90, description="Por defecto, la del vehículo")


class ReserveIn(BaseModel):
    stop_id: UUID | None = Field(default=None, description="Parada donde subirá el estudiante")


class CancelTripIn(BaseModel):
    reason: str = Field(min_length=3, max_length=255)


class BusStatusIn(BaseModel):
    """Estado del bus elegido en la pantalla "Estado y avisos" del conductor."""

    status: BusStatus


class AnnouncementIn(BaseModel):
    """Aviso rápido del conductor a los estudiantes de la ruta."""

    kind: AnnouncementKind
    # Solo para DELAYED: minutos estimados de retraso.
    delay_minutes: int | None = Field(default=None, ge=1, le=MAX_DELAY_MINUTES)
    # Solo para DELAYED: motivo opcional ("Choque en Av. América").
    reason: str | None = Field(default=None, max_length=MAX_DELAY_REASON_LENGTH)


class ReservationOut(BaseModel):
    id: UUID
    student_id: UUID
    stop_id: UUID | None
    status: ReservationStatus
    reserved_at: datetime
    boarded_at: datetime | None
    finished_at: datetime | None

    @classmethod
    def from_domain(cls, r: Reservation) -> "ReservationOut":
        return cls(
            id=r.id,
            student_id=r.student_id,
            stop_id=r.stop_id,
            status=r.status,
            reserved_at=r.reserved_at,
            boarded_at=r.boarded_at,
            finished_at=r.finished_at,
        )


class TripOut(BaseModel):
    id: UUID
    route_id: UUID
    driver_id: UUID
    vehicle_id: UUID
    status: TripStatus
    scheduled_departure: datetime
    started_at: datetime | None
    ended_at: datetime | None
    cancel_reason: str | None
    capacity: int
    occupied_seats: int
    available_seats: int
    boarded_count: int
    # Estado del bus que marcó el conductor (nulo si todavía no marcó ninguno) y cuándo.
    bus_status: BusStatus | None
    bus_status_at: datetime | None

    @classmethod
    def from_domain(cls, t: Trip) -> "TripOut":
        return cls(
            id=t.id,
            route_id=t.route_id,
            driver_id=t.driver_id,
            vehicle_id=t.vehicle_id,
            status=t.status,
            scheduled_departure=t.scheduled_departure,
            started_at=t.started_at,
            ended_at=t.ended_at,
            cancel_reason=t.cancel_reason,
            capacity=t.capacity,
            occupied_seats=t.occupied_seats,
            available_seats=t.available_seats,
            boarded_count=t.boarded_count,
            bus_status=t.bus_status,
            bus_status_at=t.bus_status_at,
        )


class TripDetailOut(TripOut):
    """Vista del conductor/administrador: incluye la lista de pasajeros."""

    reservations: list[ReservationOut]

    @classmethod
    def from_domain(cls, t: Trip) -> "TripDetailOut":
        base = TripOut.from_domain(t).model_dump()
        return cls(**base, reservations=[ReservationOut.from_domain(r) for r in t.reservations])


class MyTripOut(TripOut):
    """Vista del estudiante: el viaje con su propia reserva."""

    my_reservation: ReservationOut | None

    @classmethod
    def for_student(cls, t: Trip, student_id: UUID) -> "MyTripOut":
        mine = [r for r in t.reservations if r.student_id == student_id]
        latest = max(mine, key=lambda r: r.reserved_at) if mine else None
        return cls(
            **TripOut.from_domain(t).model_dump(),
            my_reservation=ReservationOut.from_domain(latest) if latest else None,
        )
