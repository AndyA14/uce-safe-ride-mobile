from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.riders.domain.model import (
    CustomRoute,
    FavouriteRoute,
    RiderProfile,
    RouteUsage,
)
from app.contexts.riders.domain.repository import RiderProfileRepository
from app.contexts.riders.infrastructure.orm import (
    CustomRouteRecord,
    FavouriteRecord,
    RiderProfileRecord,
    RouteUsageRecord,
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
