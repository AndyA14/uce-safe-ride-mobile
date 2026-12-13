from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.transit.domain.model import Route, Stop
from app.contexts.transit.domain.repository import RouteRepository, StopRepository
from app.contexts.transit.infrastructure.orm import (
    RouteRecord,
    RouteStopRecord,
    StopRecord,
)
from app.shared.domain.geo import GeoPoint


def _stop_to_domain(r: StopRecord) -> Stop:
    return Stop(
        id=r.id,
        name=r.name,
        location=GeoPoint(r.latitude, r.longitude),
        reference=r.reference,
        active=r.active,
    )


class SqlAlchemyStopRepository(StopRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, stop: Stop) -> None:
        record = self._session.get(StopRecord, stop.id) or StopRecord(id=stop.id)
        record.name = stop.name
        record.latitude = stop.location.latitude
        record.longitude = stop.location.longitude
        record.reference = stop.reference
        record.active = stop.active
        self._session.add(record)

    def get(self, stop_id: UUID) -> Stop | None:
        record = self._session.get(StopRecord, stop_id)
        return _stop_to_domain(record) if record else None

    def get_many(self, stop_ids: list[UUID]) -> dict[UUID, Stop]:
        if not stop_ids:
            return {}
        records = self._session.scalars(select(StopRecord).where(StopRecord.id.in_(stop_ids)))
        return {r.id: _stop_to_domain(r) for r in records}

    def list(self, include_inactive: bool = False) -> list[Stop]:
        query = select(StopRecord).order_by(StopRecord.name)
        if not include_inactive:
            query = query.where(StopRecord.active.is_(True))
        return [_stop_to_domain(r) for r in self._session.scalars(query)]


def _route_to_domain(r: RouteRecord) -> Route:
    return Route(
        id=r.id,
        name=r.name,
        origin=r.origin,
        destination=r.destination,
        description=r.description,
        polyline=r.polyline,
        stop_ids=[s.stop_id for s in r.stops],
        active=r.active,
    )


class SqlAlchemyRouteRepository(RouteRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, route: Route) -> None:
        record = self._session.get(RouteRecord, route.id) or RouteRecord(id=route.id)
        record.name = route.name
        record.origin = route.origin
        record.destination = route.destination
        record.description = route.description
        record.polyline = route.polyline
        record.active = route.active
        current = [s.stop_id for s in record.stops]
        if current != route.stop_ids:
            record.stops.clear()
            if record in self._session:
                # Borra primero las filas antiguas para no chocar con uq_route_stop.
                self._session.flush()
            record.stops.extend(RouteStopRecord(stop_id=sid, sequence=i) for i, sid in enumerate(route.stop_ids))
        self._session.add(record)

    def get(self, route_id: UUID) -> Route | None:
        record = self._session.get(RouteRecord, route_id)
        return _route_to_domain(record) if record else None

    def list(self, include_inactive: bool = False) -> list[Route]:
        query = select(RouteRecord).order_by(RouteRecord.name)
        if not include_inactive:
            query = query.where(RouteRecord.active.is_(True))
        return [_route_to_domain(r) for r in self._session.scalars(query)]
