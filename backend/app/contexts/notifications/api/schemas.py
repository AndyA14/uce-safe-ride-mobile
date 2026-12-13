from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.notifications.domain.model import (
    MAX_PUSH_TOKEN_LENGTH,
    DevicePlatform,
    Notification,
    NotificationKind,
    PushDevice,
)


class NotificationOut(BaseModel):
    id: UUID
    kind: NotificationKind
    title: str
    body: str
    data: dict[str, str]
    created_at: datetime
    read_at: datetime | None

    @classmethod
    def from_domain(cls, n: Notification) -> "NotificationOut":
        return cls(
            id=n.id,
            kind=n.kind,
            title=n.title,
            body=n.body,
            data=n.data,
            created_at=n.created_at,
            read_at=n.read_at,
        )


class InboxOut(BaseModel):
    unread: int
    items: list[NotificationOut]


class MarkedOut(BaseModel):
    updated: int


class PushDeviceIn(BaseModel):
    """Datos que envía la app para registrar el teléfono."""

    # Token que devuelve Notifications.getExpoPushTokenAsync() en la app.
    token: str = Field(
        min_length=1, max_length=MAX_PUSH_TOKEN_LENGTH, examples=["ExponentPushToken[xxxxxxxxxxxxxxxxxxxxxx]"]
    )
    # Platform.OS en React Native: "android" o "ios".
    platform: DevicePlatform


class PushDeviceOut(BaseModel):
    """Teléfono registrado. El token no se devuelve: solo lo necesita el servidor."""

    # La app guarda este id para darse de baja al cerrar sesión.
    id: UUID
    platform: DevicePlatform
    registered_at: datetime
    last_seen_at: datetime

    @classmethod
    def from_domain(cls, d: PushDevice) -> "PushDeviceOut":
        """Convierte el dispositivo del dominio en la respuesta de la API."""
        return cls(id=d.id, platform=d.platform, registered_at=d.registered_at, last_seen_at=d.last_seen_at)
