"""Registro de accesos (pestaña "Registro de accesos" de *Admin/Roles y accesos*).

Guarda cada inicio de sesión, exitoso o fallido, los bloqueos, los cierres de sesión y los
intentos de reusar un token de renovación ya canjeado (posible robo de sesión). Sirve para
investigar accesos sospechosos. Nunca guarda contraseñas ni tokens.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from app.shared.domain.time import utc_now

# Largo máximo guardado del navegador o app (User-Agent).
MAX_USER_AGENT = 200


class AccessEvent(StrEnum):
    LOGIN_SUCCEEDED = "LOGIN_SUCCEEDED"
    LOGIN_FAILED = "LOGIN_FAILED"
    # Intento con el correo bloqueado o el fallo que completó los 5.
    LOGIN_BLOCKED = "LOGIN_BLOCKED"
    LOGOUT = "LOGOUT"
    # Se reusó un token de renovación ya canjeado: se cortó toda la sesión.
    SESSION_REUSE_DETECTED = "SESSION_REUSE_DETECTED"

    @property
    def label(self) -> str:
        return {
            "LOGIN_SUCCEEDED": "Inicio de sesión",
            "LOGIN_FAILED": "Contraseña incorrecta",
            "LOGIN_BLOCKED": "Cuenta bloqueada por intentos",
            "LOGOUT": "Cierre de sesión",
            "SESSION_REUSE_DETECTED": "Sesión cortada por posible robo",
        }[self.value]


@dataclass(frozen=True)
class ClientInfo:
    """Desde dónde llegó la petición."""

    ip: str | None = None
    user_agent: str | None = None


@dataclass(frozen=True, kw_only=True)
class AccessLogEntry:
    """Una fila del registro."""

    id: UUID = field(default_factory=uuid4)
    event: AccessEvent
    # Correo con el que se intentó entrar (existe o no) y la cuenta, si se conoce.
    email: str | None = None
    user_id: UUID | None = None
    ip: str | None = None
    user_agent: str | None = None
    occurred_at: datetime = field(default_factory=utc_now)

    @classmethod
    def of(
        cls,
        event: AccessEvent,
        client: ClientInfo,
        *,
        email: str | None = None,
        user_id: UUID | None = None,
        now: datetime | None = None,
    ) -> "AccessLogEntry":
        agent = (client.user_agent or "")[:MAX_USER_AGENT] or None
        return cls(
            event=event,
            email=email,
            user_id=user_id,
            ip=client.ip,
            user_agent=agent,
            occurred_at=now or utc_now(),
        )
