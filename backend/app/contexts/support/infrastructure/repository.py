"""Repositorio de conversaciones con SQLAlchemy."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.contexts.support.domain.lost_and_found import (
    FoundItem,
    FoundStatus,
    ItemCategory,
    LostItemReport,
    LostStatus,
)
from app.contexts.support.domain.model import SupportMessage, SupportTicket, TicketCategory, TicketStatus
from app.contexts.support.domain.repository import FoundItemRepository, LostItemRepository, SupportTicketRepository
from app.contexts.support.infrastructure.orm import (
    FoundItemRecord,
    LostItemRecord,
    SupportMessageRecord,
    SupportTicketRecord,
)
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


def _report_to_domain(r: LostItemRecord) -> LostItemReport:
    return LostItemReport(
        id=r.id,
        student_id=r.student_id,
        category=ItemCategory(r.category),
        description=r.description,
        lost_on=r.lost_on,
        trip_id=r.trip_id,
        route_id=r.route_id,
        status=LostStatus(r.status),
        reported_at=as_utc(r.reported_at),
        found_item_id=r.found_item_id,
        pickup_place=r.pickup_place,
        closed_at=_optional(r.closed_at),
    )


def _item_to_domain(r: FoundItemRecord) -> FoundItem:
    return FoundItem(
        id=r.id,
        category=ItemCategory(r.category),
        description=r.description,
        found_on=r.found_on,
        registered_by=r.registered_by,
        trip_id=r.trip_id,
        status=FoundStatus(r.status),
        registered_at=as_utc(r.registered_at),
        report_id=r.report_id,
        returned_at=_optional(r.returned_at),
    )


class SqlAlchemyLostItemRepository(LostItemRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, report: LostItemReport) -> None:
        record = LostItemRecord(id=report.id)
        self._fill(record, report)
        self._session.add(record)

    def save(self, report: LostItemReport) -> None:
        self._fill(self._session.get(LostItemRecord, report.id), report)

    @staticmethod
    def _fill(record: LostItemRecord, report: LostItemReport) -> None:
        record.student_id = report.student_id
        record.category = report.category.value
        record.description = report.description
        record.lost_on = report.lost_on
        record.trip_id = report.trip_id
        record.route_id = report.route_id
        record.status = report.status.value
        record.reported_at = report.reported_at
        record.found_item_id = report.found_item_id
        record.pickup_place = report.pickup_place
        record.closed_at = report.closed_at

    def get(self, report_id: UUID) -> LostItemReport | None:
        record = self._session.get(LostItemRecord, report_id)
        return _report_to_domain(record) if record else None

    def of_student(self, student_id: UUID) -> list[LostItemReport]:
        query = (
            select(LostItemRecord)
            .where(LostItemRecord.student_id == student_id)
            .order_by(LostItemRecord.reported_at.desc())
        )
        return [_report_to_domain(r) for r in self._session.scalars(query)]

    def list(self, status: LostStatus | None = None, limit: int = 100) -> list[LostItemReport]:
        query = select(LostItemRecord).order_by(LostItemRecord.reported_at.desc()).limit(limit)
        if status is not None:
            query = query.where(LostItemRecord.status == status.value)
        return [_report_to_domain(r) for r in self._session.scalars(query)]


class SqlAlchemyFoundItemRepository(FoundItemRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, item: FoundItem) -> None:
        record = FoundItemRecord(id=item.id)
        self._fill(record, item)
        self._session.add(record)

    def save(self, item: FoundItem) -> None:
        self._fill(self._session.get(FoundItemRecord, item.id), item)

    @staticmethod
    def _fill(record: FoundItemRecord, item: FoundItem) -> None:
        record.category = item.category.value
        record.description = item.description
        record.found_on = item.found_on
        record.registered_by = item.registered_by
        record.trip_id = item.trip_id
        record.status = item.status.value
        record.registered_at = item.registered_at
        record.report_id = item.report_id
        record.returned_at = item.returned_at

    def get(self, item_id: UUID) -> FoundItem | None:
        record = self._session.get(FoundItemRecord, item_id)
        return _item_to_domain(record) if record else None

    def list(self, status: FoundStatus | None = None, limit: int = 100) -> list[FoundItem]:
        query = select(FoundItemRecord).order_by(FoundItemRecord.registered_at.desc()).limit(limit)
        if status is not None:
            query = query.where(FoundItemRecord.status == status.value)
        return [_item_to_domain(r) for r in self._session.scalars(query)]
