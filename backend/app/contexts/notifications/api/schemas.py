from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.contexts.notifications.domain.model import Notification, NotificationKind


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
