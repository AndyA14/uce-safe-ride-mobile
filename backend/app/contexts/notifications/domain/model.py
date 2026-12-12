from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import InvalidValue
from app.shared.domain.time import utc_now


class NotificationKind(StrEnum):
    TRIP_ASSIGNED = "TRIP_ASSIGNED"
    SEAT_RESERVED = "SEAT_RESERVED"
    TRIP_STARTED = "TRIP_STARTED"
    TRIP_CANCELLED = "TRIP_CANCELLED"
    TRIP_MISSED = "TRIP_MISSED"
    GENERAL = "GENERAL"


@dataclass(kw_only=True, eq=False)
class Notification(AggregateRoot):
    """Aviso dentro de la app para un usuario (bandeja de entrada)."""

    recipient_id: UUID
    kind: NotificationKind
    title: str
    body: str
    data: dict[str, str] = field(default_factory=dict)
    created_at: datetime = field(default_factory=utc_now)
    read_at: datetime | None = None

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise InvalidValue("El aviso necesita un título")
        if len(self.title) > 120:
            raise InvalidValue("El título del aviso es demasiado largo")

    @property
    def is_read(self) -> bool:
        return self.read_at is not None

    def mark_read(self, when: datetime | None = None) -> None:
        if self.read_at is None:
            self.read_at = when or utc_now()
