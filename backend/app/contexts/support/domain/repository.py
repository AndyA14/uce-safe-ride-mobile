"""Puertos de persistencia del contexto de soporte."""

from abc import ABC, abstractmethod
from uuid import UUID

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
