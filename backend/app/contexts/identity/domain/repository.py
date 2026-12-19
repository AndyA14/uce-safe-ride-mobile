from abc import ABC, abstractmethod
from datetime import datetime
from uuid import UUID

from app.contexts.identity.domain.model import Email, PasswordReset, User
from app.shared.domain.roles import Role


class UserRepository(ABC):
    @abstractmethod
    def add(self, user: User) -> None: ...

    @abstractmethod
    def save(self, user: User) -> None: ...

    @abstractmethod
    def get(self, user_id: UUID) -> User | None: ...

    @abstractmethod
    def get_by_email(self, email: Email) -> User | None: ...

    @abstractmethod
    def list(self, role: Role | None = None) -> list[User]: ...

    @abstractmethod
    def exists_with_role(self, role: Role) -> bool: ...


class PasswordResetRepository(ABC):
    """Guarda y consulta los enlaces para recuperar la contraseña."""

    @abstractmethod
    def add(self, reset: PasswordReset) -> None:
        """Guarda un enlace nuevo."""

    @abstractmethod
    def save(self, reset: PasswordReset) -> None:
        """Guarda los cambios de un enlace (usado o anulado)."""

    @abstractmethod
    def by_token_hash(self, token_hash: str, for_update: bool = False) -> PasswordReset | None:
        """Busca el enlace por la huella de su token. ``for_update`` evita que se use dos veces a la vez."""

    @abstractmethod
    def open_of(self, user_id: UUID) -> list[PasswordReset]:
        """Enlaces de la cuenta que todavía no se usaron ni se anularon."""

    @abstractmethod
    def count_since(self, user_id: UUID, since: datetime) -> int:
        """Cuántos enlaces se pidieron para la cuenta desde esa fecha."""
