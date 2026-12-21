"""Eventos de dominio del contexto de soporte."""

from dataclasses import dataclass
from uuid import UUID

from app.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class SupportTicketOpened(DomainEvent):
    """Un estudiante o conductor escribió a la central."""

    ticket_id: UUID
    requester_id: UUID
    subject: str


@dataclass(frozen=True, kw_only=True)
class SupportReplied(DomainEvent):
    """La central respondió: se avisa a quien escribió."""

    ticket_id: UUID
    requester_id: UUID
    subject: str


@dataclass(frozen=True, kw_only=True)
class SupportTicketClosed(DomainEvent):
    """La central dio por resuelta la conversación."""

    ticket_id: UUID
    requester_id: UUID
    subject: str


@dataclass(frozen=True, kw_only=True)
class LostItemFound(DomainEvent):
    """Apareció el objeto que un estudiante reportó: se le avisa dónde retirarlo."""

    report_id: UUID
    student_id: UUID
    description: str
    pickup_place: str


@dataclass(frozen=True, kw_only=True)
class LostItemSearchClosed(DomainEvent):
    """La central dejó de buscar el objeto (no apareció)."""

    report_id: UUID
    student_id: UUID
    description: str
