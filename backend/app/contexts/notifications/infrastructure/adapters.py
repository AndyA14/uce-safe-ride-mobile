from uuid import UUID

from sqlalchemy.orm import Session

from app.contexts.fleet.infrastructure.repository import SqlAlchemyDriverRepository
from app.contexts.identity.infrastructure.repository import SqlAlchemyUserRepository
from app.contexts.riders.infrastructure.repository import SqlAlchemyRiderProfileRepository
from app.contexts.transit.infrastructure.repository import SqlAlchemyRouteRepository, SqlAlchemyStopRepository
from app.shared.domain.roles import Role


class FleetDriverAccounts:
    def __init__(self, session: Session) -> None:
        self._drivers = SqlAlchemyDriverRepository(session)

    def user_id_of_driver(self, driver_id: UUID) -> UUID | None:
        driver = self._drivers.get(driver_id)
        return driver.user_id if driver else None


class TransitRouteNames:
    def __init__(self, session: Session) -> None:
        self._routes = SqlAlchemyRouteRepository(session)

    def name_of(self, route_id: UUID) -> str | None:
        route = self._routes.get(route_id)
        return route.name if route else None


class IdentityAdminAccounts:
    """Lee de identity los administradores activos (la central de transporte)."""

    def __init__(self, session: Session) -> None:
        self._users = SqlAlchemyUserRepository(session)

    def active_admin_ids(self) -> list[UUID]:
        # Las cuentas desactivadas no reciben avisos.
        return [user.id for user in self._users.list(Role.ADMIN) if user.is_active]


class RidersRouteFollowers:
    """Lee de riders qué estudiantes tienen una ruta en favoritas."""

    def __init__(self, session: Session) -> None:
        self._profiles = SqlAlchemyRiderProfileRepository(session)

    def of_route(self, route_id: UUID) -> list[UUID]:
        return self._profiles.followers_of_route(route_id)


class TransitStopNames:
    """Lee de transit el nombre de una parada."""

    def __init__(self, session: Session) -> None:
        self._stops = SqlAlchemyStopRepository(session)

    def name_of(self, stop_id: UUID) -> str | None:
        stop = self._stops.get(stop_id)
        return stop.name if stop else None
