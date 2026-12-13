import re
from dataclasses import dataclass, field
from datetime import datetime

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
