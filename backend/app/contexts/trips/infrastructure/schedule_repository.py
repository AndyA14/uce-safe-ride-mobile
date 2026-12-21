"""Repositorios de horarios semanales con SQLAlchemy."""

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.contexts.trips.domain.model import TripStatus
from app.contexts.trips.domain.schedule_repository import (
    ScheduledRun,
    ScheduleRunRepository,
    ScheduleSubscriptionRepository,
    WeeklyScheduleRepository,
)
from app.contexts.trips.domain.schedules import ScheduleSubscription, WeeklySchedule
from app.contexts.trips.infrastructure.orm import (
    ScheduleRunRecord,
    ScheduleSubscriptionRecord,
    TripRecord,
    WeeklyScheduleRecord,
)
from app.shared.domain.time import as_utc


def _schedule(r: WeeklyScheduleRecord) -> WeeklySchedule:
    return WeeklySchedule(
        id=r.id,
        route_id=r.route_id,
        driver_id=r.driver_id,
        vehicle_id=r.vehicle_id,
        weekdays=frozenset(int(d) for d in r.weekdays.split(",") if d),
        departure_time=r.departure_time,
        capacity=r.capacity,
        active=r.active,
        created_by=r.created_by,
        created_at=as_utc(r.created_at),
    )


def _subscription(r: ScheduleSubscriptionRecord) -> ScheduleSubscription:
    return ScheduleSubscription(
        id=r.id,
        schedule_id=r.schedule_id,
        student_id=r.student_id,
        stop_id=r.stop_id,
        active=r.active,
        created_at=as_utc(r.created_at),
        last_trip_id=r.last_trip_id,
    )


class SqlAlchemyWeeklyScheduleRepository(WeeklyScheduleRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, schedule: WeeklySchedule) -> None:
        record = self._session.get(WeeklyScheduleRecord, schedule.id)
        if record is None:
            record = WeeklyScheduleRecord(id=schedule.id)
            self._session.add(record)
        record.route_id = schedule.route_id
        record.driver_id = schedule.driver_id
        record.vehicle_id = schedule.vehicle_id
        record.weekdays = ",".join(str(d) for d in sorted(schedule.weekdays))
        record.departure_time = schedule.departure_time
        record.capacity = schedule.capacity
        record.active = schedule.active
        record.created_by = schedule.created_by
        record.created_at = schedule.created_at

    def get(self, schedule_id: UUID) -> WeeklySchedule | None:
        record = self._session.get(WeeklyScheduleRecord, schedule_id)
        return _schedule(record) if record else None

    def list(self, active_only: bool = False, route_id: UUID | None = None) -> list[WeeklySchedule]:
        query = select(WeeklyScheduleRecord).order_by(WeeklyScheduleRecord.departure_time)
        if active_only:
            query = query.where(WeeklyScheduleRecord.active.is_(True))
        if route_id is not None:
            query = query.where(WeeklyScheduleRecord.route_id == route_id)
        return [_schedule(r) for r in self._session.scalars(query)]


class SqlAlchemyScheduleRunRepository(ScheduleRunRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def exists(self, schedule_id: UUID, day: date) -> bool:
        query = select(ScheduleRunRecord.id).where(
            ScheduleRunRecord.schedule_id == schedule_id, ScheduleRunRecord.day == day
        )
        return self._session.scalar(query) is not None

    def add(self, schedule_id: UUID, day: date, trip_id: UUID) -> None:
        self._session.add(ScheduleRunRecord(schedule_id=schedule_id, day=day, trip_id=trip_id))

    def open_departing_between(self, start: datetime, end: datetime) -> list[ScheduledRun]:
        query = (
            select(ScheduleRunRecord.schedule_id, TripRecord.id, TripRecord.scheduled_departure)
            .join(TripRecord, TripRecord.id == ScheduleRunRecord.trip_id)
            .where(
                TripRecord.status == TripStatus.SCHEDULED.value,
                TripRecord.scheduled_departure >= start,
                TripRecord.scheduled_departure <= end,
            )
            .order_by(TripRecord.scheduled_departure)
        )
        return [ScheduledRun(s, t, as_utc(d)) for s, t, d in self._session.execute(query)]


class SqlAlchemyScheduleSubscriptionRepository(ScheduleSubscriptionRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, subscription: ScheduleSubscription) -> None:
        record = self._session.get(ScheduleSubscriptionRecord, subscription.id)
        if record is None:
            record = ScheduleSubscriptionRecord(id=subscription.id)
            self._session.add(record)
        record.schedule_id = subscription.schedule_id
        record.student_id = subscription.student_id
        record.stop_id = subscription.stop_id
        record.active = subscription.active
        record.created_at = subscription.created_at
        record.last_trip_id = subscription.last_trip_id

    def get(self, schedule_id: UUID, student_id: UUID) -> ScheduleSubscription | None:
        query = select(ScheduleSubscriptionRecord).where(
            ScheduleSubscriptionRecord.schedule_id == schedule_id,
            ScheduleSubscriptionRecord.student_id == student_id,
        )
        record = self._session.scalar(query)
        return _subscription(record) if record else None

    def active_of_schedule(self, schedule_id: UUID) -> list[ScheduleSubscription]:
        query = select(ScheduleSubscriptionRecord).where(
            ScheduleSubscriptionRecord.schedule_id == schedule_id, ScheduleSubscriptionRecord.active.is_(True)
        )
        return [_subscription(r) for r in self._session.scalars(query)]

    def active_of_student(self, student_id: UUID) -> list[ScheduleSubscription]:
        query = select(ScheduleSubscriptionRecord).where(
            ScheduleSubscriptionRecord.student_id == student_id, ScheduleSubscriptionRecord.active.is_(True)
        )
        return [_subscription(r) for r in self._session.scalars(query)]

    def count_active(self) -> dict[UUID, int]:
        query = (
            select(ScheduleSubscriptionRecord.schedule_id, func.count(ScheduleSubscriptionRecord.id))
            .where(ScheduleSubscriptionRecord.active.is_(True))
            .group_by(ScheduleSubscriptionRecord.schedule_id)
        )
        return dict(self._session.execute(query).all())
