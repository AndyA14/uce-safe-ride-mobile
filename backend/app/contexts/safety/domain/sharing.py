"""Contactos de confianza y viaje compartido en vivo (pantalla "Centro de seguridad").

- **Contactos de confianza:** hasta 5 personas (familia, amigos) por estudiante. Las que
  tienen ``notify_on_sos`` reciben un mensaje automático si el estudiante envía un SOS.
- **Viaje compartido:** el estudiante genera un enlace para que su familia vea el bus en
  tiempo real sin tener cuenta. El enlace lleva un token aleatorio del que solo se guarda
  el hash; vale como máximo 4 horas, deja de mostrar el bus cuando el viaje termina y el
  estudiante lo puede cortar cuando quiera.
"""

import hashlib
import re
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from uuid import UUID

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.time import utc_now

# Máximo de contactos de confianza por estudiante.
MAX_CONTACTS = 5
# Largo del nombre y de la relación ("Mamá", "Hermano") de un contacto.
NAME_LENGTH = (2, 80)
MAX_RELATIONSHIP_LENGTH = 30
# Tiempo máximo que vale un enlace de viaje compartido.
SHARE_LIFETIME = timedelta(hours=4)

# Celular de Ecuador: 09XXXXXXXX, 5939XXXXXXXX o +5939XXXXXXXX (se permiten espacios y guiones).
_MOBILE = re.compile(r"^(?:\+?593|0)(9\d{8})$")


def normalize_mobile(raw: str) -> str:
    """Devuelve el celular en formato internacional (+5939XXXXXXXX) o lanza InvalidValue."""
    digits = re.sub(r"[\s\-()]", "", raw or "")
    match = _MOBILE.match(digits)
    if not match:
        raise InvalidValue("Ingresa un celular de Ecuador, por ejemplo 0991234567")
    return "+593" + match.group(1)


def hash_share_token(token: str) -> str:
    """Hash del token del enlace: en la base nunca se guarda el token en claro."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


@dataclass(kw_only=True, eq=False)
class TrustedContact(AggregateRoot):
    """Persona de confianza de un estudiante."""

    owner_id: UUID
    name: str
    phone: str
    relationship: str | None = None
    # Recibe un mensaje automático si el estudiante envía un SOS.
    notify_on_sos: bool = True
    created_at: datetime = field(default_factory=utc_now)

    @classmethod
    def add(
        cls,
        *,
        owner_id: UUID,
        name: str,
        phone: str,
        relationship: str | None = None,
        notify_on_sos: bool = True,
        existing: list["TrustedContact"],
    ) -> "TrustedContact":
        """Agrega un contacto validando el máximo y que el celular no esté repetido."""
        if len(existing) >= MAX_CONTACTS:
            raise BusinessRuleViolation(f"Puedes tener hasta {MAX_CONTACTS} contactos de confianza")
        contact = cls(owner_id=owner_id, name="", phone="")
        contact.update(name=name, phone=phone, relationship=relationship, notify_on_sos=notify_on_sos)
        contact._ensure_unique_phone(existing)
        return contact

    def update(
        self,
        *,
        name: str | None = None,
        phone: str | None = None,
        relationship: str | None = None,
        notify_on_sos: bool | None = None,
        existing: list["TrustedContact"] | None = None,
    ) -> None:
        """Cambia los datos indicados (los que llegan en None no se tocan)."""
        if name is not None:
            name = " ".join(name.split())
            if not NAME_LENGTH[0] <= len(name) <= NAME_LENGTH[1]:
                raise InvalidValue(f"El nombre debe tener entre {NAME_LENGTH[0]} y {NAME_LENGTH[1]} caracteres")
            self.name = name
        if phone is not None:
            self.phone = normalize_mobile(phone)
            if existing is not None:
                self._ensure_unique_phone(existing)
        if relationship is not None:
            relationship = relationship.strip() or None
            if relationship and len(relationship) > MAX_RELATIONSHIP_LENGTH:
                raise InvalidValue(f"La relación no puede pasar de {MAX_RELATIONSHIP_LENGTH} caracteres")
            self.relationship = relationship
        if notify_on_sos is not None:
            self.notify_on_sos = notify_on_sos

    def _ensure_unique_phone(self, existing: list["TrustedContact"]) -> None:
        if any(other.phone == self.phone and other.id != self.id for other in existing):
            raise BusinessRuleViolation("Ese celular ya está en tus contactos de confianza")


@dataclass(kw_only=True, eq=False)
class TripShare(AggregateRoot):
    """Enlace para que otras personas vean el viaje de un estudiante en vivo."""

    owner_id: UUID
    trip_id: UUID
    token_hash: str
    created_at: datetime
    expires_at: datetime
    revoked_at: datetime | None = None
    # True si lo creó solo el sistema al enviar un SOS.
    created_by_sos: bool = False

    @classmethod
    def create(
        cls, *, owner_id: UUID, trip_id: UUID, now: datetime | None = None, created_by_sos: bool = False
    ) -> tuple["TripShare", str]:
        """Devuelve el enlace y su token en claro (solo se conoce en este momento)."""
        now = now or utc_now()
        token = secrets.token_urlsafe(24)
        share = cls(
            owner_id=owner_id,
            trip_id=trip_id,
            token_hash=hash_share_token(token),
            created_at=now,
            expires_at=now + SHARE_LIFETIME,
            created_by_sos=created_by_sos,
        )
        return share, token

    def is_active(self, now: datetime | None = None) -> bool:
        """True si no se cortó ni venció."""
        now = now or utc_now()
        return self.revoked_at is None and now < self.expires_at

    def revoke(self, now: datetime | None = None) -> None:
        """El estudiante deja de compartir (o se reemplaza por un enlace nuevo)."""
        if self.revoked_at is None:
            self.revoked_at = now or utc_now()
