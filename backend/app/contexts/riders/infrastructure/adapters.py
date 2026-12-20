from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.identity.infrastructure.repository import SqlAlchemyUserRepository
from app.contexts.transit.infrastructure.orm import RouteRecord, RouteStopRecord, StopRecord
from app.contexts.transit.infrastructure.repository import SqlAlchemyRouteRepository
from app.shared.domain.roles import Role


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
