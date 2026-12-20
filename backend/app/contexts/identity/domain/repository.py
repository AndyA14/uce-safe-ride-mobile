from abc import ABC, abstractmethod
from datetime import datetime
from uuid import UUID

from app.contexts.identity.domain.access_log import AccessEvent, AccessLogEntry
from app.contexts.identity.domain.model import Email, PasswordReset, User
from app.contexts.identity.domain.sessions import LoginThrottle, RefreshToken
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

    @abstractmethod
    def count_by_role(self) -> dict[Role, int]:
        """Cuántas cuentas activas hay de cada rol."""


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


class LoginThrottleRepository(ABC):
    @abstractmethod
    def get(self, email: str) -> LoginThrottle | None: ...

    @abstractmethod
    def save(self, throttle: LoginThrottle) -> None: ...


class RefreshTokenRepository(ABC):
    @abstractmethod
    def save(self, token: RefreshToken) -> None: ...

    @abstractmethod
    def by_token_hash(self, token_hash: str, for_update: bool = False) -> RefreshToken | None: ...

    @abstractmethod
    def revoke_family(self, family_id: UUID, now: datetime) -> None:
        """Corta todos los tokens vigentes de una sesión."""

    @abstractmethod
    def revoke_all_of(self, user_id: UUID, now: datetime) -> None:
        """Corta todas las sesiones de un usuario (cambio de contraseña, cuenta desactivada)."""


class AccessLogRepository(ABC):
    @abstractmethod
    def append(self, entry: AccessLogEntry) -> None: ...

    @abstractmethod
    def list(
        self,
        *,
        user_id: UUID | None = None,
        email: str | None = None,
        event: AccessEvent | None = None,
        limit: int = 100,
    ) -> list[AccessLogEntry]:
        """Entradas filtradas, las más recientes primero."""
