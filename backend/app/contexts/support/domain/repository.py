"""Puertos de persistencia del contexto de soporte."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.support.domain.lost_and_found import FoundItem, FoundStatus, LostItemReport, LostStatus
from app.contexts.support.domain.model import SupportTicket, TicketCategory, TicketStatus


class SupportTicketRepository(ABC):
    @abstractmethod
    def add(self, ticket: SupportTicket) -> None: ...

    @abstractmethod
    def save(self, ticket: SupportTicket) -> None:
        """Guarda los cambios y los mensajes nuevos."""

    @abstractmethod
    def get(self, ticket_id: UUID) -> SupportTicket | None: ...

    @abstractmethod
    def of_requester(self, requester_id: UUID) -> list[SupportTicket]:
        """Conversaciones de una persona, la más reciente primero."""

    @abstractmethod
    def count_open_of(self, requester_id: UUID) -> int:
        """Conversaciones no cerradas de una persona."""

    @abstractmethod
    def list(
        self, status: TicketStatus | None = None, category: TicketCategory | None = None, limit: int = 100
    ) -> list[SupportTicket]:
        """Bandeja de la central."""


class LostItemRepository(ABC):
    @abstractmethod
    def add(self, report: LostItemReport) -> None: ...

    @abstractmethod
    def save(self, report: LostItemReport) -> None: ...

    @abstractmethod
    def get(self, report_id: UUID) -> LostItemReport | None: ...

    @abstractmethod
    def of_student(self, student_id: UUID) -> list[LostItemReport]: ...

    @abstractmethod
    def list(self, status: LostStatus | None = None, limit: int = 100) -> list[LostItemReport]: ...


class FoundItemRepository(ABC):
    @abstractmethod
    def add(self, item: FoundItem) -> None: ...

    @abstractmethod
    def save(self, item: FoundItem) -> None: ...

    @abstractmethod
    def get(self, item_id: UUID) -> FoundItem | None: ...

    @abstractmethod
    def list(self, status: FoundStatus | None = None, limit: int = 100) -> list[FoundItem]: ...
