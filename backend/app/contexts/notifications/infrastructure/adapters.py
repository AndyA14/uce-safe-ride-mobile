from uuid import UUID

from sqlalchemy.orm import Session

from app.contexts.fleet.infrastructure.repository import SqlAlchemyDriverRepository
from app.contexts.transit.infrastructure.repository import SqlAlchemyRouteRepository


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
