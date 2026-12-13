from typing import Protocol
from uuid import UUID

from app.shared.domain.roles import Role


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...

    def verify(self, password: str, password_hash: str) -> bool: ...


class TokenIssuer(Protocol):
    @property
    def expires_in_seconds(self) -> int: ...

    def issue(self, user_id: UUID, role: Role, email: str) -> str: ...
