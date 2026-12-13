from dataclasses import dataclass
from uuid import UUID

from app.contexts.identity.application.ports import PasswordHasher, TokenIssuer
from app.contexts.identity.domain.model import Email, User
from app.contexts.identity.domain.repository import UserRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import AlreadyExists, AuthenticationFailed, NotFound
from app.shared.domain.roles import Role


@dataclass(frozen=True)
class AccessToken:
    token: str
    expires_in: int
    user: User


class IdentityService:
    def __init__(
        self,
        users: UserRepository,
        uow: UnitOfWork,
        hasher: PasswordHasher,
        tokens: TokenIssuer,
        institutional_domain: str,
    ) -> None:
        self._users = users
        self._uow = uow
        self._hasher = hasher
        self._tokens = tokens
        self._domain = institutional_domain

    def register_student(self, email: str, full_name: str, password: str) -> User:
        address = Email(email)
        self._ensure_email_free(address)
        user = User.register_student(
            email=address,
            full_name=full_name,
            password_hash=self._hasher.hash(password),
            institutional_domain=self._domain,
        )
        return self._persist_new(user)

    def create_user(self, email: str, full_name: str, password: str, role: Role) -> User:
        address = Email(email)
        self._ensure_email_free(address)
        user = User.create_by_admin(
            email=address, full_name=full_name, password_hash=self._hasher.hash(password), role=role
        )
        return self._persist_new(user)

    def login(self, email: str, password: str) -> AccessToken:
        user = self._users.get_by_email(Email(email))
        # Mismo mensaje en todos los casos para no revelar qué correos existen.
        if user is None or not self._hasher.verify(password, user.password_hash):
            raise AuthenticationFailed("Correo o contraseña incorrectos")
        if not user.is_active:
            raise AuthenticationFailed("La cuenta está desactivada")
        token = self._tokens.issue(user.id, user.role, user.email.value)
        return AccessToken(token=token, expires_in=self._tokens.expires_in_seconds, user=user)

    def change_password(self, user_id: UUID, current_password: str, new_password: str) -> None:
        user = self.get(user_id)
        if not self._hasher.verify(current_password, user.password_hash):
            raise AuthenticationFailed("La contraseña actual no es correcta")
        user.change_password(self._hasher.hash(new_password))
        self._users.save(user)
        self._uow.commit()

    def set_active(self, user_id: UUID, active: bool) -> User:
        user = self.get(user_id)
        user.activate() if active else user.deactivate()
        self._users.save(user)
        self._uow.commit()
        return user

    def get(self, user_id: UUID) -> User:
        user = self._users.get(user_id)
        if user is None:
            raise NotFound("Usuario no encontrado")
        return user

    def list(self, role: Role | None = None) -> list[User]:
        return self._users.list(role)

    def ensure_bootstrap_admin(self, email: str, full_name: str, password: str) -> bool:
        """Crea el primer administrador si todavía no existe ninguno."""
        if self._users.exists_with_role(Role.ADMIN):
            return False
        self.create_user(email, full_name, password, Role.ADMIN)
        return True

    def _ensure_email_free(self, email: Email) -> None:
        if self._users.get_by_email(email) is not None:
            raise AlreadyExists("Ya existe una cuenta con ese correo")

    def _persist_new(self, user: User) -> User:
        self._users.add(user)
        self._uow.track(user)
        self._uow.commit()
        return user
