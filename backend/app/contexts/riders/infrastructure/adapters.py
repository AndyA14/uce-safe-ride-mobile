from datetime import timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.identity.infrastructure.repository import SqlAlchemyUserRepository
from app.contexts.riders.application.for_you import Departure, NearbyRoute
from app.contexts.transit.application.services import TransitService
from app.contexts.transit.infrastructure.orm import RouteRecord, RouteStopRecord, StopRecord
from app.contexts.transit.infrastructure.repository import SqlAlchemyRouteRepository, SqlAlchemyStopRepository
from app.contexts.trips.domain.model import TripStatus
from app.contexts.trips.domain.repository import TripFilter
from app.contexts.trips.infrastructure.repository import SqlAlchemyTripRepository
from app.shared.domain.geo import GeoPoint
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now
from app.shared.infrastructure.event_bus import InMemoryEventBus
from app.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class IdentityStudentDirectory:
    def __init__(self, session: Session) -> None:
        self._users = SqlAlchemyUserRepository(session)

    def full_name_of_student(self, user_id: UUID) -> str | None:
        user = self._users.get(user_id)
        return user.full_name if user and user.role == Role.STUDENT else None


class TransitRouteChecker:
    def __init__(self, session: Session) -> None:
        self._routes = SqlAlchemyRouteRepository(session)

    def is_active_route(self, route_id: UUID) -> bool:
        route = self._routes.get(route_id)
        return route is not None and route.active


class TransitRouteStopNames:
    """Nombres de ruta y parada, solo si la parada está en la ruta (transit)."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def names_on_route(self, route_id: UUID, stop_id: UUID) -> tuple[str, str] | None:
        row = self._session.execute(
            select(RouteRecord.name, StopRecord.name)
            .join(RouteStopRecord, RouteStopRecord.route_id == RouteRecord.id)
            .join(StopRecord, StopRecord.id == RouteStopRecord.stop_id)
            .where(RouteRecord.id == route_id, StopRecord.id == stop_id)
        ).first()
        return (row[0], row[1]) if row else None


class TripsUpcomingDepartures:
    """Próximas salidas con asientos libres (lee trips y los nombres de transit)."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def next_with_seats(self, route_ids: list[UUID], hours_ahead: int) -> dict[UUID, Departure]:
        if not route_ids:
            return {}
        now = utc_now()
        trips = SqlAlchemyTripRepository(self._session).find(
            TripFilter(
                statuses=(TripStatus.SCHEDULED,),
                departure_from=now,
                departure_to=now + timedelta(hours=hours_ahead),
                limit=500,
            )
        )
        wanted = set(route_ids)
        names = dict(
            self._session.execute(select(RouteRecord.id, RouteRecord.name).where(RouteRecord.id.in_(wanted))).all()
        )
        result: dict[UUID, Departure] = {}
        for trip in sorted(trips, key=lambda t: t.scheduled_departure):
            if trip.route_id in wanted and trip.route_id not in result and trip.available_seats > 0:
                result[trip.route_id] = Departure(
                    trip_id=trip.id,
                    route_id=trip.route_id,
                    route_name=names.get(trip.route_id, "Ruta"),
                    departure=trip.scheduled_departure,
                    available_seats=trip.available_seats,
                )
        return result


class TransitRoutesNearby:
    """Rutas que pasan cerca, usando las paradas cercanas de transit."""

    def __init__(self, session: Session) -> None:
        # Solo lee: la unidad de trabajo nunca confirma, así que su bus de eventos queda vacío.
        self._transit = TransitService(
            SqlAlchemyStopRepository(session),
            SqlAlchemyRouteRepository(session),
            SqlAlchemyUnitOfWork(session, InMemoryEventBus()),
        )

    def near(self, point: GeoPoint, radius_m: int) -> list[NearbyRoute]:
        result: dict[UUID, NearbyRoute] = {}
        # Las paradas llegan de la más cercana a la más lejana: la primera de cada ruta gana.
        for nearby in self._transit.nearby_stops(point, radius_m, limit=30):
            for route_id, _name in nearby.routes:
                result.setdefault(
                    route_id, NearbyRoute(route_id, nearby.stop.id, nearby.stop.name, nearby.walk_minutes)
                )
        return list(result.values())
