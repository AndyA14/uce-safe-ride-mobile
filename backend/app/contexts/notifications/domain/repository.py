from abc import ABC, abstractmethod
from datetime import datetime
from uuid import UUID

from app.contexts.notifications.domain.model import Notification, NotificationKind, PushDevice
from app.contexts.notifications.domain.push_receipts import PushTicket
from app.contexts.notifications.domain.templates import MessageTemplate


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


class PushDeviceRepository(ABC):
    """Persistencia de los teléfonos registrados para recibir notificaciones push."""

    @abstractmethod
    def get(self, device_id: UUID) -> PushDevice | None:
        """Busca un dispositivo por su identificador."""

    @abstractmethod
    def get_by_token(self, token: str) -> PushDevice | None:
        """Busca el dispositivo que tiene este token de Expo (el token es único)."""

    @abstractmethod
    def save(self, device: PushDevice) -> None:
        """Crea o actualiza el dispositivo."""

    @abstractmethod
    def delete(self, device_id: UUID) -> None:
        """Borra el dispositivo (el usuario cerró sesión en ese teléfono)."""

    @abstractmethod
    def list_for(self, user_id: UUID) -> list[PushDevice]:
        """Devuelve los teléfonos de un usuario, del más reciente al más antiguo."""

    @abstractmethod
    def tokens_of(self, user_ids: list[UUID]) -> dict[UUID, list[str]]:
        """Devuelve los tokens de varios usuarios, agrupados por usuario."""

    @abstractmethod
    def delete_tokens(self, tokens: list[str]) -> int:
        """Borra los tokens que Expo dejó de aceptar y devuelve cuántos se borraron."""


class MessageTemplateRepository(ABC):
    """Plantillas guardadas (solo existen las que la central editó alguna vez)."""

    @abstractmethod
    def get(self, kind: NotificationKind) -> MessageTemplate | None: ...

    @abstractmethod
    def all(self) -> list[MessageTemplate]: ...

    @abstractmethod
    def save(self, template: MessageTemplate) -> None: ...


class PushTicketRepository(ABC):
    """Tickets de Expo cuyo recibo falta revisar."""

    @abstractmethod
    def add_many(self, tickets: list[PushTicket]) -> None:
        """Guarda los tickets de un envío."""

    @abstractmethod
    def sent_before(self, moment: datetime, limit: int) -> list[PushTicket]:
        """Tickets enviados antes de ``moment``, los más antiguos primero."""

    @abstractmethod
    def delete(self, ticket_ids: list[str]) -> None:
        """Borra los tickets ya revisados."""
