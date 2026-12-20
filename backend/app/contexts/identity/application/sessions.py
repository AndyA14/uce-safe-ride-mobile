"""Casos de uso de la sesión: iniciar, renovar y cerrar."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from app.contexts.identity.application.ports import PasswordHasher, TokenIssuer
from app.contexts.identity.domain.access_log import AccessEvent, AccessLogEntry, ClientInfo
from app.contexts.identity.domain.model import Email, User
from app.contexts.identity.domain.repository import (
    AccessLogRepository,
    LoginThrottleRepository,
    RefreshTokenRepository,
    UserRepository,
)
from app.contexts.identity.domain.sessions import LoginThrottle, RefreshToken, hash_refresh_token
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import AuthenticationFailed, ConcurrentWriteConflict, TooManyAttempts
from app.shared.domain.time import utc_now


@dataclass(frozen=True)
class SessionTokens:
    """Lo que recibe la app al iniciar sesión o renovarla."""

    access_token: str
    # Segundos de vida del token de acceso (15 minutos por defecto).
    expires_in: int
    refresh_token: str
    # Segundos de vida del token de renovación (30 días por defecto).
    refresh_expires_in: int
    user: User


class SessionService:
    def __init__(
        self,
        users: UserRepository,
        throttles: LoginThrottleRepository,
        refresh_tokens: RefreshTokenRepository,
        uow: UnitOfWork,
        hasher: PasswordHasher,
        tokens: TokenIssuer,
        refresh_lifetime: timedelta,
        access_log: AccessLogRepository,
        client: ClientInfo | None = None,
    ) -> None:
        self._users = users
        self._throttles = throttles
        self._refresh_tokens = refresh_tokens
        self._uow = uow
        self._hasher = hasher
        self._tokens = tokens
        self._refresh_lifetime = refresh_lifetime
        # Registro de accesos y desde dónde llegó la petición (IP y navegador o app).
        self._access_log = access_log
        self._client = client or ClientInfo()

    def login(self, email: str, password: str, now: datetime | None = None) -> SessionTokens:
        """Inicia sesión. Cinco contraseñas incorrectas seguidas bloquean el correo 15 minutos."""
        now = now or utc_now()
        address = Email(email)
        throttle = self._throttles.get(address.value) or LoginThrottle(email=address.value)
        user = self._users.get_by_email(address)
        user_id = user.id if user else None
        try:
            throttle.ensure_not_locked(now)
        except TooManyAttempts:
            self._log(AccessEvent.LOGIN_BLOCKED, address.value, user_id, now, commit=True)
            raise
        # Mismo mensaje en todos los casos para no revelar qué correos existen.
        if user is None or not self._hasher.verify(password, user.password_hash):
            locked = throttle.register_failure(now)
            event = AccessEvent.LOGIN_BLOCKED if locked else AccessEvent.LOGIN_FAILED
            self._log(event, address.value, user_id, now)
            self._save_throttle(throttle)
            if locked:
                # Este fallo completó los 5: la respuesta ya avisa del bloqueo.
                throttle.ensure_not_locked(now)
            raise AuthenticationFailed("Correo o contraseña incorrectos")
        if not user.is_active:
            self._log(AccessEvent.LOGIN_FAILED, address.value, user_id, now, commit=True)
            raise AuthenticationFailed("La cuenta está desactivada")
        if throttle.failed_count or throttle.locked_until:
            throttle.reset()
            self._throttles.save(throttle)
        refresh, refresh_token = RefreshToken.issue(user_id=user.id, lifetime=self._refresh_lifetime, now=now)
        self._refresh_tokens.save(refresh)
        self._log(AccessEvent.LOGIN_SUCCEEDED, address.value, user.id, now)
        self._uow.commit()
        return self._tokens_for(user, refresh_token)

    def refresh(self, refresh_token: str, now: datetime | None = None) -> SessionTokens:
        """Canjea un token de renovación por un par nuevo (el usado deja de servir)."""
        now = now or utc_now()
        expired = AuthenticationFailed("La sesión venció. Inicia sesión de nuevo.")
        current = self._refresh_tokens.by_token_hash(hash_refresh_token(refresh_token), for_update=True)
        if current is None:
            raise expired
        if current.was_reused() and current.revoked_at is None:
            # Alguien usó un token ya canjeado: se corta toda la sesión, también para el dueño.
            self._refresh_tokens.revoke_family(current.family_id, now)
            self._log(AccessEvent.SESSION_REUSE_DETECTED, None, current.user_id, now)
            self._uow.commit()
            raise expired
        user = self._users.get(current.user_id)
        if not current.is_usable(now) or user is None or not user.is_active:
            raise expired
        current.mark_used(now)
        following, following_token = RefreshToken.issue(
            user_id=user.id, family_id=current.family_id, lifetime=self._refresh_lifetime, now=now
        )
        self._refresh_tokens.save(current)
        self._refresh_tokens.save(following)
        self._uow.commit()
        return self._tokens_for(user, following_token)

    def logout(self, refresh_token: str, now: datetime | None = None) -> None:
        """Cierra la sesión del teléfono: su token de renovación y los que salieron de él dejan de servir."""
        now = now or utc_now()
        current = self._refresh_tokens.by_token_hash(hash_refresh_token(refresh_token))
        if current is not None:
            self._refresh_tokens.revoke_family(current.family_id, now)
            self._log(AccessEvent.LOGOUT, None, current.user_id, now)
            self._uow.commit()

    def _tokens_for(self, user: User, refresh_token: str) -> SessionTokens:
        return SessionTokens(
            access_token=self._tokens.issue(user.id, user.role, user.email.value),
            expires_in=self._tokens.expires_in_seconds,
            refresh_token=refresh_token,
            refresh_expires_in=int(self._refresh_lifetime.total_seconds()),
            user=user,
        )

    def _log(
        self, event: AccessEvent, email: str | None, user_id: UUID | None, now: datetime, *, commit: bool = False
    ) -> None:
        """Anota el acceso; con ``commit`` lo guarda ya (cuando la petición termina en error)."""
        self._access_log.append(AccessLogEntry.of(event, self._client, email=email, user_id=user_id, now=now))
        if commit:
            self._uow.commit()

    def _save_throttle(self, throttle: LoginThrottle) -> None:
        """Guarda el fallo aunque la petición termine en error."""
        self._throttles.save(throttle)
        try:
            self._uow.commit()
        except ConcurrentWriteConflict:
            # Dos fallos simultáneos del mismo correo nuevo: uno de los dos ya quedó guardado.
            pass
