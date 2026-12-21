"""Repositorio de conversaciones con SQLAlchemy."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.contexts.support.domain.model import SupportMessage, SupportTicket, TicketCategory, TicketStatus
from app.contexts.support.domain.repository import SupportTicketRepository
from app.contexts.support.infrastructure.orm import SupportMessageRecord, SupportTicketRecord
from app.shared.domain.time import as_utc


def _optional(value):
    """Fecha opcional en UTC."""
    return as_utc(value) if value else None


class SqlAlchemySupportTicketRepository(SupportTicketRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, ticket: SupportTicket) -> None:
        record = SupportTicketRecord(id=ticket.id)
        self._fill(record, ticket)
        self._session.add(record)
        # La conversación se escribe antes que sus mensajes: PostgreSQL revisa la llave foránea
        # y SQLAlchemy no sabe el orden porque los modelos no declaran la relación.
        self._session.flush()
        self._add_new_messages(ticket, stored=set())

    def save(self, ticket: SupportTicket) -> None:
        record = self._session.get(SupportTicketRecord, ticket.id)
        self._fill(record, ticket)
        stored = set(
            self._session.scalars(select(SupportMessageRecord.id).where(SupportMessageRecord.ticket_id == ticket.id))
        )
        self._add_new_messages(ticket, stored)

    @staticmethod
    def _fill(record: SupportTicketRecord, ticket: SupportTicket) -> None:
        """Copia los datos de la conversación a la fila."""
        record.requester_id = ticket.requester_id
        record.category = ticket.category.value
        record.subject = ticket.subject
        record.trip_id = ticket.trip_id
        record.status = ticket.status.value
        record.created_at = ticket.created_at
        record.last_message_at = ticket.last_message_at
        record.requester_read_at = ticket.requester_read_at
        record.staff_read_at = ticket.staff_read_at
        record.closed_at = ticket.closed_at
        record.closed_by = ticket.closed_by

    def _add_new_messages(self, ticket: SupportTicket, stored: set[UUID]) -> None:
        """Los mensajes no se editan: solo se agregan los que faltan."""
        for m in ticket.messages:
            if m.id not in stored:
                self._session.add(
                    SupportMessageRecord(
                        id=m.id,
                        ticket_id=ticket.id,
                        author_id=m.author_id,
                        from_staff=m.from_staff,
                        body=m.body,
                        sent_at=m.sent_at,
                    )
                )

    def get(self, ticket_id: UUID) -> SupportTicket | None:
        record = self._session.get(SupportTicketRecord, ticket_id)
        return self._to_domain(record) if record else None

    def of_requester(self, requester_id: UUID) -> list[SupportTicket]:
        query = (
            select(SupportTicketRecord)
            .where(SupportTicketRecord.requester_id == requester_id)
            .order_by(SupportTicketRecord.last_message_at.desc())
        )
        return [self._to_domain(r) for r in self._session.scalars(query)]

    def count_open_of(self, requester_id: UUID) -> int:
        query = select(func.count(SupportTicketRecord.id)).where(
            SupportTicketRecord.requester_id == requester_id,
            SupportTicketRecord.status != TicketStatus.CLOSED.value,
        )
        return self._session.scalar(query) or 0

    def list(
        self, status: TicketStatus | None = None, category: TicketCategory | None = None, limit: int = 100
    ) -> list[SupportTicket]:
        query = select(SupportTicketRecord).order_by(SupportTicketRecord.last_message_at.desc()).limit(limit)
        if status is not None:
            query = query.where(SupportTicketRecord.status == status.value)
        if category is not None:
            query = query.where(SupportTicketRecord.category == category.value)
        return [self._to_domain(r) for r in self._session.scalars(query)]

    def _to_domain(self, r: SupportTicketRecord) -> SupportTicket:
        messages = self._session.scalars(
            select(SupportMessageRecord)
            .where(SupportMessageRecord.ticket_id == r.id)
            .order_by(SupportMessageRecord.sent_at)
        )
        return SupportTicket(
            id=r.id,
            requester_id=r.requester_id,
            category=TicketCategory(r.category),
            subject=r.subject,
            trip_id=r.trip_id,
            status=TicketStatus(r.status),
            messages=[
                SupportMessage(
                    id=m.id, author_id=m.author_id, from_staff=m.from_staff, body=m.body, sent_at=as_utc(m.sent_at)
                )
                for m in messages
            ],
            created_at=as_utc(r.created_at),
            requester_read_at=_optional(r.requester_read_at),
            staff_read_at=_optional(r.staff_read_at),
            closed_at=_optional(r.closed_at),
            closed_by=r.closed_by,
        )
