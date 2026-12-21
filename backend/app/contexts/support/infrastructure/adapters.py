"""Lectura de otros contextos que necesita soporte."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.identity.infrastructure.orm import UserRecord


class IdentityNames:
    """Nombre y rol de cada cuenta, para la bandeja de la central."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def of(self, user_ids: set[UUID]) -> dict[UUID, tuple[str, str]]:
        """(nombre, rol) de cada cuenta pedida."""
        if not user_ids:
            return {}
        rows = self._session.execute(
            select(UserRecord.id, UserRecord.full_name, UserRecord.role).where(UserRecord.id.in_(user_ids))
        )
        return {user_id: (name, role) for user_id, name, role in rows}
