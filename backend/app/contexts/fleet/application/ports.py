from typing import Protocol
from uuid import UUID

from app.shared.domain.roles import Role


class UserDirectory(Protocol):
    """Consulta a identity: rol de una cuenta activa (None si no existe o está inactiva)."""

    def active_role_of(self, user_id: UUID) -> Role | None: ...
