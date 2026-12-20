from datetime import datetime
from uuid import UUID

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.contexts.trips.domain.model import (
    OPEN_STATUSES,
    AnnouncementKind,
    BusStatus,
    Reservation,
    ReservationStatus,
    Trip,
    TripStatus,
)
from app.contexts.trips.domain.repository import TripFilter, TripRepository
from app.contexts.trips.infrastructure.orm import ReservationRecord, TripRecord
from app.shared.domain.time import as_utc

_ACTIVE_RESERVATION = (ReservationStatus.RESERVED.value, ReservationStatus.BOARDED.value)
_OPEN = tuple(s.value for s in OPEN_STATUSES)


def _opt(value: datetime | None) -> datetime | None:
    return as_utc(value) if value else None


def _reservation(r: ReservationRecord) -> Reservation:
    return Reservation(
        id=r.id,
        student_id=r.student_id,
        stop_id=r.stop_id,
        status=ReservationStatus(r.status),
        reserved_at=as_utc(r.reserved_at),
        boarded_at=_opt(r.boarded_at),
        finished_at=_opt(r.finished_at),
        seat_number=r.seat_number,
        boarding_code=r.boarding_code,
    )


def _trip(r: TripRecord) -> Trip:
    return Trip(
        id=r.id,
        route_id=r.route_id,
        driver_id=r.driver_id,
        vehicle_id=r.vehicle_id,
        capacity=r.capacity,
        scheduled_departure=as_utc(r.scheduled_departure),
        status=TripStatus(r.status),
        started_at=_opt(r.started_at),
        ended_at=_opt(r.ended_at),
        cancel_reason=r.cancel_reason,
        reservations=[_reservation(x) for x in r.reservations],
        created_at=as_utc(r.created_at),
        bus_status=BusStatus(r.bus_status) if r.bus_status else None,
        bus_status_at=_opt(r.bus_status_at),
        last_announcement=AnnouncementKind(r.last_announcement) if r.last_announcement else None,
        last_announcement_at=_opt(r.last_announcement_at),
    )


class SqlAlchemyTripRepository(TripRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, trip: Trip) -> None:
        record = self._session.get(TripRecord, trip.id) or TripRecord(id=trip.id)
        record.route_id = trip.route_id
        record.driver_id = trip.driver_id
        record.vehicle_id = trip.vehicle_id
        record.capacity = trip.capacity
        record.scheduled_departure = trip.scheduled_departure
        record.status = trip.status.value
        record.started_at = trip.started_at
        record.ended_at = trip.ended_at
        record.cancel_reason = trip.cancel_reason
        record.created_at = trip.created_at
        record.bus_status = trip.bus_status.value if trip.bus_status else None
        record.bus_status_at = trip.bus_status_at
        record.last_announcement = trip.last_announcement.value if trip.last_announcement else None
        record.last_announcement_at = trip.last_announcement_at

        existing = {r.id: r for r in record.reservations}
        for reservation in trip.reservations:
            row = existing.get(reservation.id)
            if row is None:
                row = ReservationRecord(id=reservation.id)
                record.reservations.append(row)
            row.student_id = reservation.student_id
            row.stop_id = reservation.stop_id
            row.status = reservation.status.value
            row.reserved_at = reservation.reserved_at
            row.boarded_at = reservation.boarded_at
            row.finished_at = reservation.finished_at
            row.seat_number = reservation.seat_number
            row.boarding_code = reservation.boarding_code
        self._session.add(record)

    def get(self, trip_id: UUID, for_update: bool = False) -> Trip | None:
        query = select(TripRecord).where(TripRecord.id == trip_id)
        if for_update:
            # Bloqueo de fila en PostgreSQL: evita sobrevender cupos con reservas simultáneas.
            query = query.with_for_update()
        record = self._session.scalar(query)
        return _trip(record) if record else None

    def find(self, criteria: TripFilter) -> list[Trip]:
        query = select(TripRecord)
        if criteria.route_id:
            query = query.where(TripRecord.route_id == criteria.route_id)
        if criteria.driver_id:
            query = query.where(TripRecord.driver_id == criteria.driver_id)
        if criteria.vehicle_id:
            query = query.where(TripRecord.vehicle_id == criteria.vehicle_id)
        if criteria.statuses:
            query = query.where(TripRecord.status.in_([s.value for s in criteria.statuses]))
        # Las salidas se guardan en UTC; SQLite compara el texto y descartaría la zona del filtro.
        if criteria.departure_from:
            query = query.where(TripRecord.scheduled_departure >= as_utc(criteria.departure_from))
        if criteria.departure_to:
            query = query.where(TripRecord.scheduled_departure <= as_utc(criteria.departure_to))
        query = query.order_by(TripRecord.scheduled_departure).offset(criteria.offset).limit(criteria.limit)
        return [_trip(r) for r in self._session.scalars(query)]

    def open_trips_near(self, *, driver_id: UUID, vehicle_id: UUID, start: datetime, end: datetime) -> list[Trip]:
        query = select(TripRecord).where(
            TripRecord.status.in_(_OPEN),
            or_(TripRecord.driver_id == driver_id, TripRecord.vehicle_id == vehicle_id),
            TripRecord.scheduled_departure.between(start, end),
        )
        return [_trip(r) for r in self._session.scalars(query)]

    def open_trips_of_vehicle(self, vehicle_id: UUID) -> list[Trip]:
        query = (
            select(TripRecord)
            .where(TripRecord.vehicle_id == vehicle_id, TripRecord.status.in_(_OPEN))
            .order_by(TripRecord.scheduled_departure)
            .with_for_update()
        )
        return [_trip(r) for r in self._session.scalars(query)]

    def in_progress_for_vehicle(self, vehicle_id: UUID) -> Trip | None:
        query = select(TripRecord).where(
            TripRecord.vehicle_id == vehicle_id,
            TripRecord.status == TripStatus.IN_PROGRESS.value,
        )
        record = self._session.scalar(query.limit(1))
        return _trip(record) if record else None

    def with_active_reservation_of(self, student_id: UUID, *, scheduled_since: datetime) -> Trip | None:
        query = (
            select(TripRecord)
            .join(ReservationRecord)
            .where(
                ReservationRecord.student_id == student_id,
                ReservationRecord.status.in_(_ACTIVE_RESERVATION),
                or_(
                    TripRecord.status == TripStatus.IN_PROGRESS.value,
                    and_(
                        TripRecord.status == TripStatus.SCHEDULED.value,
                        TripRecord.scheduled_departure >= scheduled_since,
                    ),
                ),
            )
            .limit(1)
        )
        record = self._session.scalar(query)
        return _trip(record) if record else None

    def expired_with_reservation_of(self, student_id: UUID, *, scheduled_before: datetime) -> list[Trip]:
        query = (
            select(TripRecord)
            .join(ReservationRecord)
            .where(
                ReservationRecord.student_id == student_id,
                ReservationRecord.status.in_(_ACTIVE_RESERVATION),
                TripRecord.status == TripStatus.SCHEDULED.value,
                TripRecord.scheduled_departure < scheduled_before,
            )
            .with_for_update(of=TripRecord)
        )
        return [_trip(r) for r in self._session.scalars(query).unique()]

    def stale_scheduled(self, *, scheduled_before: datetime, limit: int = 100) -> list[Trip]:
        query = (
            select(TripRecord)
            .where(
                TripRecord.status == TripStatus.SCHEDULED.value,
                TripRecord.scheduled_departure < scheduled_before,
            )
            .order_by(TripRecord.scheduled_departure)
            .limit(limit)
            .with_for_update(of=TripRecord)
        )
        return [_trip(r) for r in self._session.scalars(query).unique()]

    def trips_of_student(self, student_id: UUID, limit: int = 50) -> list[Trip]:
        query = (
            select(TripRecord)
            .join(ReservationRecord)
            .where(ReservationRecord.student_id == student_id)
            .order_by(TripRecord.scheduled_departure.desc())
            .distinct()
            .limit(limit)
        )
        return [_trip(r) for r in self._session.scalars(query)]
