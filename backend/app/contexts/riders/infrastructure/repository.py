from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.riders.domain.model import (
    CustomRoute,
    FavouriteRoute,
    RiderProfile,
    RouteUsage,
)
from app.contexts.riders.domain.reminders import Direction, TripReminder
from app.contexts.riders.domain.repository import RiderProfileRepository, TripReminderRepository
from app.contexts.riders.infrastructure.orm import (
    CustomRouteRecord,
    FavouriteRecord,
    RiderProfileRecord,
    RouteUsageRecord,
    TripReminderRecord,
)
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import as_utc


def _profile(r: RiderProfileRecord) -> RiderProfile:
    return RiderProfile(
        id=r.id,
        user_id=r.user_id,
        full_name=r.full_name,
        phone=r.phone,
        faculty=r.faculty,
        favourites=[FavouriteRoute(route_id=f.route_id, alias=f.alias) for f in r.favourites],
        custom_routes=[
            CustomRoute(
                id=c.id,
                name=c.name,
                origin=GeoPoint(c.origin_lat, c.origin_lng),
                destination=GeoPoint(c.destination_lat, c.destination_lng),
            )
            for c in r.custom_routes
        ],
        usage={
            u.route_id: RouteUsage(route_id=u.route_id, trips=u.trips, last_used_at=as_utc(u.last_used_at))
            for u in r.usage
        },
    )


class SqlAlchemyRiderProfileRepository(RiderProfileRepository):
    """Sincroniza las colecciones del agregado por clave para no romper restricciones únicas."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, profile: RiderProfile) -> None:
        record = self._session.get(RiderProfileRecord, profile.id) or RiderProfileRecord(id=profile.id)
        record.user_id = profile.user_id
        record.full_name = profile.full_name
        record.phone = profile.phone
        record.faculty = profile.faculty
        self._sync_favourites(record, profile)
        self._sync_custom_routes(record, profile)
        self._sync_usage(record, profile)
        self._session.add(record)

    def get_by_user(self, user_id: UUID) -> RiderProfile | None:
        record = self._session.scalar(select(RiderProfileRecord).where(RiderProfileRecord.user_id == user_id))
        return _profile(record) if record else None

    def followers_of_route(self, route_id: UUID) -> list[UUID]:
        # Une favoritas con perfiles para devolver la cuenta de usuario de cada estudiante.
        query = (
            select(RiderProfileRecord.user_id)
            .join(FavouriteRecord, FavouriteRecord.profile_id == RiderProfileRecord.id)
            .where(FavouriteRecord.route_id == route_id)
            .order_by(RiderProfileRecord.user_id)
        )
        return list(self._session.scalars(query))

    @staticmethod
    def _sync_favourites(record: RiderProfileRecord, profile: RiderProfile) -> None:
        wanted = {f.route_id: (i, f) for i, f in enumerate(profile.favourites)}
        for row in list(record.favourites):
            if row.route_id not in wanted:
                record.favourites.remove(row)
        current = {row.route_id: row for row in record.favourites}
        for route_id, (position, fav) in wanted.items():
            row = current.get(route_id)
            if row is None:
                row = FavouriteRecord(route_id=route_id)
                record.favourites.append(row)
            row.alias = fav.alias
            row.position = position

    @staticmethod
    def _sync_custom_routes(record: RiderProfileRecord, profile: RiderProfile) -> None:
        wanted = {c.id: (i, c) for i, c in enumerate(profile.custom_routes)}
        for row in list(record.custom_routes):
            if row.id not in wanted:
                record.custom_routes.remove(row)
        current = {row.id: row for row in record.custom_routes}
        for route_id, (position, route) in wanted.items():
            row = current.get(route_id)
            if row is None:
                row = CustomRouteRecord(id=route_id)
                record.custom_routes.append(row)
            row.name = route.name
            row.origin_lat, row.origin_lng = route.origin.latitude, route.origin.longitude
            row.destination_lat = route.destination.latitude
            row.destination_lng = route.destination.longitude
            row.position = position

    @staticmethod
    def _sync_usage(record: RiderProfileRecord, profile: RiderProfile) -> None:
        current = {row.route_id: row for row in record.usage}
        for route_id, usage in profile.usage.items():
            row = current.get(route_id)
            if row is None:
                row = RouteUsageRecord(route_id=route_id)
                record.usage.append(row)
            row.trips = usage.trips
            row.last_used_at = usage.last_used_at


def _reminder(r: TripReminderRecord) -> TripReminder:
    """Fila de la tabla convertida en TripReminder."""
    return TripReminder(
        id=r.id,
        owner_id=r.owner_id,
        route_id=r.route_id,
        stop_id=r.stop_id,
        direction=Direction(r.direction),
        at=r.at,
        repeat_weekly=r.repeat_weekly,
        weekdays=frozenset(int(d) for d in r.weekdays.split(",") if d),
        lead_minutes=r.lead_minutes,
        active=r.active,
        created_at=as_utc(r.created_at),
        last_sent_on=r.last_sent_on,
    )


class SqlAlchemyTripReminderRepository(TripReminderRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, reminder: TripReminder) -> None:
        r = self._session.get(TripReminderRecord, reminder.id)
        if r is None:
            r = TripReminderRecord(id=reminder.id, owner_id=reminder.owner_id, created_at=reminder.created_at)
            self._session.add(r)
        r.route_id = reminder.route_id
        r.stop_id = reminder.stop_id
        r.direction = reminder.direction.value
        r.at = reminder.at
        r.repeat_weekly = reminder.repeat_weekly
        r.weekdays = ",".join(str(d) for d in sorted(reminder.weekdays))
        r.lead_minutes = reminder.lead_minutes
        r.active = reminder.active
        r.last_sent_on = reminder.last_sent_on

    def delete(self, reminder: TripReminder) -> None:
        r = self._session.get(TripReminderRecord, reminder.id)
        if r is not None:
            self._session.delete(r)

    def get(self, reminder_id: UUID) -> TripReminder | None:
        r = self._session.get(TripReminderRecord, reminder_id)
        return _reminder(r) if r else None

    def of_owner(self, owner_id: UUID) -> list[TripReminder]:
        rows = self._session.scalars(
            select(TripReminderRecord)
            .where(TripReminderRecord.owner_id == owner_id)
            .order_by(TripReminderRecord.at, TripReminderRecord.id)
        )
        return [_reminder(r) for r in rows]

    def active(self) -> list[TripReminder]:
        rows = self._session.scalars(select(TripReminderRecord).where(TripReminderRecord.active.is_(True)))
        return [_reminder(r) for r in rows]
