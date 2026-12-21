"""Casos de uso de *Ayuda y soporte*."""

from collections.abc import Callable
from datetime import datetime
from uuid import UUID

from app.contexts.support.domain.model import (
    MAX_OPEN_TICKETS,
    SupportTicket,
    TicketCategory,
    TicketStatus,
)
from app.contexts.support.domain.repository import SupportTicketRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import BusinessRuleViolation, NotFound
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now

# Roles del personal de la central.
STAFF_ROLES = frozenset({Role.ADMIN, Role.SUPPORT})
# Roles que pueden escribir a la central.
REQUESTER_ROLES = frozenset({Role.STUDENT, Role.DRIVER})
# Orden de la bandeja de la central: primero lo que espera respuesta.
_STATUS_ORDER = {TicketStatus.OPEN: 0, TicketStatus.ANSWERED: 1, TicketStatus.CLOSED: 2}


class SupportService:
    def __init__(
        self,
        tickets: SupportTicketRepository,
        uow: UnitOfWork,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._tickets = tickets
        self._uow = uow
        self._clock = clock

    def open(
        self,
        requester_id: UUID,
        category: TicketCategory,
        subject: str,
        body: str,
        trip_id: UUID | None = None,
    ) -> SupportTicket:
        if self._tickets.count_open_of(requester_id) >= MAX_OPEN_TICKETS:
            raise BusinessRuleViolation(
                f"Ya tienes {MAX_OPEN_TICKETS} conversaciones abiertas: continúa en una de ellas"
            )
        ticket = SupportTicket.open(requester_id, category, subject, body, trip_id, self._clock())
        self._tickets.add(ticket)
        self._uow.track(ticket)
        self._uow.commit()
        return ticket

    def mine(self, requester_id: UUID) -> list[SupportTicket]:
        return self._tickets.of_requester(requester_id)

    def inbox(
        self, status: TicketStatus | None = None, category: TicketCategory | None = None, limit: int = 100
    ) -> list[SupportTicket]:
        """Bandeja de la central: primero lo que espera respuesta, luego lo más reciente."""
        tickets = self._tickets.list(status, category, limit)
        return sorted(tickets, key=lambda t: (_STATUS_ORDER[t.status], -t.last_message_at.timestamp()))

    def view(self, ticket_id: UUID, user_id: UUID, role: Role) -> SupportTicket:
        """Abre la conversación y marca como leído lo que había del otro lado."""
        ticket = self._visible(ticket_id, user_id, role)
        ticket.mark_read(by_staff=role in STAFF_ROLES, now=self._clock())
        self._save(ticket)
        return ticket

    def reply(self, ticket_id: UUID, user_id: UUID, role: Role, body: str) -> SupportTicket:
        ticket = self._visible(ticket_id, user_id, role)
        if role in STAFF_ROLES:
            ticket.reply_from_staff(user_id, body, self._clock())
        else:
            ticket.reply_from_requester(body, self._clock())
        self._save(ticket)
        return ticket

    def close(self, ticket_id: UUID, user_id: UUID, role: Role) -> SupportTicket:
        ticket = self._visible(ticket_id, user_id, role)
        ticket.close(user_id, by_staff=role in STAFF_ROLES, now=self._clock())
        self._save(ticket)
        return ticket

    def _visible(self, ticket_id: UUID, user_id: UUID, role: Role) -> SupportTicket:
        """La central ve todas; cada persona, solo las suyas (las ajenas dan 404)."""
        ticket = self._tickets.get(ticket_id)
        if ticket is None or (role not in STAFF_ROLES and ticket.requester_id != user_id):
            raise NotFound("Conversación no encontrada")
        return ticket

    def _save(self, ticket: SupportTicket) -> None:
        self._tickets.save(ticket)
        self._uow.track(ticket)
        self._uow.commit()
