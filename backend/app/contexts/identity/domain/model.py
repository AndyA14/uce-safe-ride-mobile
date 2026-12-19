import hashlib
import re
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from uuid import UUID

from app.contexts.identity.domain.events import UserRegistered
from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class Email:
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if not _EMAIL_RE.match(normalized):
            raise InvalidValue("Correo electrónico inválido")
        object.__setattr__(self, "value", normalized)

    @property
    def domain(self) -> str:
        return self.value.rsplit("@", 1)[1]

    def belongs_to(self, domain: str) -> bool:
        domain = domain.lower().lstrip("@")
        return self.domain == domain or self.domain.endswith("." + domain)


@dataclass(kw_only=True, eq=False)
class User(AggregateRoot):
    email: Email
    full_name: str
    password_hash: str
    role: Role
    is_active: bool = True
    created_at: datetime = field(default_factory=utc_now)

    @classmethod
    def register_student(cls, *, email: Email, full_name: str, password_hash: str, institutional_domain: str) -> "User":
        """Autorregistro: solo estudiantes con correo institucional de la UCE."""
        if not email.belongs_to(institutional_domain):
            raise BusinessRuleViolation(f"El registro requiere un correo institucional (@{institutional_domain})")
        return cls._create(email, full_name, password_hash, Role.STUDENT)

    @classmethod
    def create_by_admin(cls, *, email: Email, full_name: str, password_hash: str, role: Role) -> "User":
        """Cuentas de conductores y administradores: solo las crea un administrador."""
        return cls._create(email, full_name, password_hash, role)

    @classmethod
    def _create(cls, email: Email, full_name: str, password_hash: str, role: Role) -> "User":
        name = full_name.strip()
        if len(name) < 3:
            raise InvalidValue("El nombre debe tener al menos 3 caracteres")
        user = cls(email=email, full_name=name, password_hash=password_hash, role=role)
        user.record(UserRegistered(user_id=user.id, email=email.value, role=role, full_name=name))
        return user

    def deactivate(self) -> None:
        self.is_active = False

    def activate(self) -> None:
        self.is_active = True

    def change_password(self, new_hash: str) -> None:
        self.password_hash = new_hash


# ---------------------------------------------------------------------------
# Recuperar contraseña (pantalla "Auth/Recuperar contraseña")
# ---------------------------------------------------------------------------

# Vigencia del enlace que llega por correo ("vence en 15 minutos").
PASSWORD_RESET_TTL = timedelta(minutes=15)
# Máximo de enlaces que se envían a una cuenta dentro de PASSWORD_RESET_TTL. Evita que
# alguien llene el buzón de otra persona pidiendo enlaces sin parar.
MAX_RESET_REQUESTS = 3
# Bytes aleatorios del token del enlace (32 bytes = 256 bits: imposible de adivinar).
RESET_TOKEN_BYTES = 32


def hash_reset_token(token: str) -> str:
    """Huella SHA-256 del token. En la base solo se guarda la huella, nunca el token.

    Si alguien lee la base no puede usar los enlaces pendientes. No hace falta bcrypt: el
    token ya es aleatorio y largo, así que no se puede adivinar probando.
    """
    return hashlib.sha256(token.encode()).hexdigest()


@dataclass(kw_only=True, eq=False)
class PasswordReset(AggregateRoot):
    """Enlace para elegir una contraseña nueva sin conocer la actual."""

    user_id: UUID
    # Huella del token que va en el enlace.
    token_hash: str
    created_at: datetime = field(default_factory=utc_now)
    expires_at: datetime
    # Cuándo se usó para cambiar la contraseña (un enlace sirve una sola vez).
    used_at: datetime | None = None
    # Cuándo quedó anulado porque se pidió otro enlace más nuevo.
    revoked_at: datetime | None = None

    @classmethod
    def issue(cls, user_id: UUID, now: datetime | None = None) -> tuple["PasswordReset", str]:
        """Crea el enlace. Devuelve el registro y el token en claro, que solo viaja por correo."""
        now = now or utc_now()
        token = secrets.token_urlsafe(RESET_TOKEN_BYTES)
        reset = cls(
            user_id=user_id,
            token_hash=hash_reset_token(token),
            created_at=now,
            expires_at=now + PASSWORD_RESET_TTL,
        )
        return reset, token

    def is_usable(self, now: datetime | None = None) -> bool:
        """Si todavía sirve: no se usó, no se anuló y no venció."""
        now = now or utc_now()
        return self.used_at is None and self.revoked_at is None and now < self.expires_at

    def use(self, now: datetime | None = None) -> None:
        """Marca el enlace como usado. Lanza InvalidValue si ya no sirve."""
        now = now or utc_now()
        if not self.is_usable(now):
            raise InvalidValue("El enlace no es válido o ya venció. Pide uno nuevo.")
        self.used_at = now

    def revoke(self, now: datetime | None = None) -> None:
        """Anula el enlace (se pidió uno más nuevo); solo el último enviado sirve."""
        if self.used_at is None and self.revoked_at is None:
            self.revoked_at = now or utc_now()
