from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.notifications.domain.model import Notification


class NotificationRepository(ABC):
    @abstractmethod
    def add_many(self, notifications: list[Notification]) -> None: ...

    @abstractmethod
    def save(self, notification: Notification) -> None: ...

    @abstractmethod
    def get(self, notification_id: UUID) -> Notification | None: ...

    @abstractmethod
    def list_for(self, recipient_id: UUID, unread_only: bool = False, limit: int = 50) -> list[Notification]: ...

    @abstractmethod
    def unread_count(self, recipient_id: UUID) -> int: ...

    @abstractmethod
    def mark_all_read(self, recipient_id: UUID) -> int: ...
