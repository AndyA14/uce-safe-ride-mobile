from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.identity.domain.model import Email, User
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
