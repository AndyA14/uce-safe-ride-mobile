from uuid import UUID

from sqlalchemy.orm import Session

from app.contexts.identity.infrastructure.repository import SqlAlchemyUserRepository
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
