"""Seguridad de la sesión: bloqueo por intentos fallidos y tokens de renovación.

- **Bloqueo:** 5 contraseñas incorrectas seguidas para un mismo correo (en una ventana de
  15 minutos) bloquean el inicio de sesión de ese correo por 15 minutos, aunque después se
  escriba la contraseña correcta. Se cuenta por correo, exista o no la cuenta, para no
  revelar qué correos están registrados.
- **Sesión corta con renovación:** el token de acceso dura 15 minutos. Junto con él se
  entrega un token de renovación (30 días) que la app canjea por un par nuevo sin pedir la
  contraseña. Cada token de renovación sirve una sola vez (rotación); si alguien reutiliza
  uno ya canjeado, se asume que fue robado y se corta toda la sesión (toda su "familia").
"""

import hashlib
import math
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID, uuid4

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import TooManyAttempts
from app.shared.domain.time import utc_now

# Contraseñas incorrectas seguidas que bloquean el correo.
MAX_FAILED_LOGINS = 5
# Ventana en la que se cuentan los intentos fallidos.
FAILED_LOGIN_WINDOW = timedelta(minutes=15)
# Tiempo que dura el bloqueo.
LOCKOUT_DURATION = timedelta(minutes=15)


def hash_refresh_token(token: str) -> str:
    """Hash del token de renovación: en la base nunca se guarda en claro."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


@dataclass(kw_only=True, eq=False)
class LoginThrottle(AggregateRoot):
    """Intentos fallidos de inicio de sesión de un correo."""

    # Correo en minúsculas (la clave del registro).
    email: str
    failed_count: int = 0
    # Desde cuándo se cuentan los fallos actuales (None si no hay fallos).
    window_started_at: datetime | None = None
    # Hasta cuándo está bloqueado (None si no lo está).
    locked_until: datetime | None = None

    def ensure_not_locked(self, now: datetime | None = None) -> None:
        """Lanza TooManyAttempts si el correo sigue bloqueado."""
        now = now or utc_now()
        if self.locked_until is not None and now < self.locked_until:
            # Redondeo hacia arriba: nunca decir "0 min" si todavía falta un poco.
            seconds = math.ceil((self.locked_until - now).total_seconds())
            minutes = math.ceil(seconds / 60)
            raise TooManyAttempts(
                f"Demasiados intentos fallidos. Intenta de nuevo en {minutes} min o recupera tu contraseña.",
                retry_after_seconds=seconds,
            )

    def register_failure(self, now: datetime | None = None) -> bool:
        """Suma un fallo. Devuelve True si con este fallo el correo quedó bloqueado."""
        now = now or utc_now()
        if self.window_started_at is None or now - self.window_started_at > FAILED_LOGIN_WINDOW:
            # Los fallos viejos ya no cuentan: empieza una ventana nueva.
            self.failed_count = 0
            self.window_started_at = now
        self.failed_count += 1
        if self.failed_count >= MAX_FAILED_LOGINS:
            self.locked_until = now + LOCKOUT_DURATION
            self.failed_count = 0
            self.window_started_at = None
            return True
        return False

    def reset(self) -> None:
        """Inicio de sesión correcto o contraseña restablecida: se olvidan los fallos."""
        self.failed_count = 0
        self.window_started_at = None
        self.locked_until = None


@dataclass(kw_only=True, eq=False)
class RefreshToken(AggregateRoot):
    """Token de renovación de una sesión (solo se guarda su hash)."""

    user_id: UUID
    # Todos los tokens que salen de un mismo inicio de sesión comparten familia.
    family_id: UUID
    token_hash: str
    created_at: datetime
    expires_at: datetime
    # Cuándo se canjeó por uno nuevo (un token sirve una sola vez).
    used_at: datetime | None = None
    # Cuándo se cortó (cerrar sesión, robo detectado o cambio de contraseña).
    revoked_at: datetime | None = None

    @classmethod
    def issue(
        cls, *, user_id: UUID, lifetime: timedelta, family_id: UUID | None = None, now: datetime | None = None
    ) -> tuple["RefreshToken", str]:
        """Crea un token y lo devuelve junto con su valor en claro (solo se conoce aquí)."""
        now = now or utc_now()
        token = secrets.token_urlsafe(32)
        refresh = cls(
            user_id=user_id,
            family_id=family_id or uuid4(),
            token_hash=hash_refresh_token(token),
            created_at=now,
            expires_at=now + lifetime,
        )
        return refresh, token

    def is_usable(self, now: datetime | None = None) -> bool:
        now = now or utc_now()
        return self.used_at is None and self.revoked_at is None and now < self.expires_at

    def was_reused(self) -> bool:
        """True si ya se había canjeado: señal de que alguien más tiene una copia."""
        return self.used_at is not None

    def mark_used(self, now: datetime | None = None) -> None:
        self.used_at = now or utc_now()

    def revoke(self, now: datetime | None = None) -> None:
        if self.revoked_at is None:
            self.revoked_at = now or utc_now()
