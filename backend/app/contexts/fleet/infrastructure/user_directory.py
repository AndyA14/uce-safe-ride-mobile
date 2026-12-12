from uuid import UUID

from sqlalchemy.orm import Session

from app.contexts.identity.infrastructure.repository import SqlAlchemyUserRepository
from app.shared.domain.roles import Role


class IdentityUserDirectory:
    """Adaptador (capa anticorrupción) que consulta cuentas en el contexto identity."""

    def __init__(self, session: Session) -> None:
        self._users = SqlAlchemyUserRepository(session)

    def active_role_of(self, user_id: UUID) -> Role | None:
        user = self._users.get(user_id)
        return user.role if user and user.is_active else None
