from datetime import datetime
from uuid import UUID

from app.contexts.identity.application.ports import PasswordHasher, PasswordResetMail
from app.contexts.identity.domain.model import (
    MAX_RESET_REQUESTS,
    PASSWORD_RESET_TTL,
    Email,
    PasswordReset,
    User,
    hash_reset_token,
)
from app.contexts.identity.domain.repository import (
    LoginThrottleRepository,
    PasswordResetRepository,
    RefreshTokenRepository,
    UserRepository,
)
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import AlreadyExists, AuthenticationFailed, InvalidValue, NotFound
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now


class IdentityService:
    def __init__(
        self,
        users: UserRepository,
        uow: UnitOfWork,
        hasher: PasswordHasher,
        institutional_domain: str,
        refresh_tokens: RefreshTokenRepository,
    ) -> None:
        self._users = users
        self._uow = uow
        self._hasher = hasher
        self._domain = institutional_domain
        # Sesiones abiertas: se cortan al cambiar la contraseña o desactivar la cuenta.
        self._refresh_tokens = refresh_tokens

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

    def change_password(self, user_id: UUID, current_password: str, new_password: str) -> None:
        user = self.get(user_id)
        if not self._hasher.verify(current_password, user.password_hash):
            raise AuthenticationFailed("La contraseña actual no es correcta")
        user.change_password(self._hasher.hash(new_password))
        self._users.save(user)
        # Cierra las sesiones de los demás teléfonos: quien tenía la contraseña vieja queda fuera.
        self._refresh_tokens.revoke_all_of(user.id, utc_now())
        self._uow.commit()

    def set_active(self, user_id: UUID, active: bool) -> User:
        user = self.get(user_id)
        user.activate() if active else user.deactivate()
        self._users.save(user)
        if not active:
            self._refresh_tokens.revoke_all_of(user.id, utc_now())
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


class PasswordRecoveryService:
    """Recuperar el acceso sin conocer la contraseña (pantalla "Auth/Recuperar contraseña").

    1. ``request_reset``: arma el correo con un enlace de un solo uso que vence en 15 minutos.
    2. ``reset_password``: con el token del enlace se elige una contraseña nueva.
    """

    def __init__(
        self,
        users: UserRepository,
        resets: PasswordResetRepository,
        uow: UnitOfWork,
        hasher: PasswordHasher,
        reset_url: str,
        refresh_tokens: RefreshTokenRepository,
        throttles: LoginThrottleRepository,
    ) -> None:
        self._users = users
        self._resets = resets
        self._uow = uow
        self._hasher = hasher
        self._reset_url = reset_url
        # Al restablecer la contraseña se cortan las sesiones y se levanta el bloqueo del correo.
        self._refresh_tokens = refresh_tokens
        self._throttles = throttles

    def request_reset(self, email: str, now: datetime | None = None) -> PasswordResetMail | None:
        """Prepara el correo de recuperación; devuelve None si no corresponde enviar nada.

        No envía el correo: lo hace la API en segundo plano, así la respuesta tarda lo mismo
        exista o no la cuenta. Tampoco avisa si la cuenta no existe, está desactivada o pidió
        demasiados enlaces: la respuesta al usuario es siempre la misma, para no revelar qué
        correos están registrados.
        """
        now = now or utc_now()
        user = self._users.get_by_email(Email(email))
        if user is None or not user.is_active:
            return None
        if self._resets.count_since(user.id, now - PASSWORD_RESET_TTL) >= MAX_RESET_REQUESTS:
            return None
        # Solo el último enlace enviado sirve: los anteriores se anulan.
        for previous in self._resets.open_of(user.id):
            previous.revoke(now)
            self._resets.save(previous)
        reset, token = PasswordReset.issue(user.id, now)
        self._resets.add(reset)
        self._uow.commit()
        return PasswordResetMail(
            to=user.email.value,
            full_name=user.full_name,
            link=self._link(token),
            expires_in_minutes=int(PASSWORD_RESET_TTL.total_seconds() // 60),
        )

    def reset_password(self, token: str, new_password: str, now: datetime | None = None) -> None:
        """Cambia la contraseña con el token del enlace. El enlace queda usado."""
        now = now or utc_now()
        reset = self._resets.by_token_hash(hash_reset_token(token), for_update=True)
        invalid = InvalidValue("El enlace no es válido o ya venció. Pide uno nuevo.")
        if reset is None:
            raise invalid
        user = self._users.get(reset.user_id)
        if user is None or not user.is_active:
            raise invalid
        reset.use(now)
        user.change_password(self._hasher.hash(new_password))
        self._resets.save(reset)
        self._users.save(user)
        self._refresh_tokens.revoke_all_of(user.id, now)
        throttle = self._throttles.get(user.email.value)
        if throttle is not None:
            throttle.reset()
            self._throttles.save(throttle)
        self._uow.commit()

    def _link(self, token: str) -> str:
        """Agrega el token al enlace configurado (respeta si ya trae otros parámetros)."""
        separator = "&" if "?" in self._reset_url else "?"
        return f"{self._reset_url}{separator}token={token}"
