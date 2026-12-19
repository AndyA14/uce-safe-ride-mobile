from dataclasses import dataclass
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


@dataclass(frozen=True)
class PasswordResetMail:
    """Correo con el enlace para elegir una contraseña nueva."""

    # Destinatario y su nombre (para el saludo).
    to: str
    full_name: str
    # Enlace que abre la app en la pantalla de nueva contraseña (incluye el token).
    link: str
    # Minutos que dura el enlace (se muestran en el correo).
    expires_in_minutes: int


class PasswordResetMailer(Protocol):
    """Envía el correo de recuperación (SMTP en producción; las pruebas usan uno falso)."""

    def send(self, mail: PasswordResetMail) -> None: ...
