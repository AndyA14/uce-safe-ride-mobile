from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from app.contexts.notifications.domain.model import DevicePlatform, Notification, NotificationKind, PushDevice
from app.contexts.notifications.domain.push_receipts import PushTicket
from app.contexts.notifications.domain.repository import (
    MessageTemplateRepository,
    NotificationRepository,
    PushDeviceRepository,
    PushTicketRepository,
)
from app.contexts.notifications.domain.templates import MessageTemplate
from app.contexts.notifications.infrastructure.orm import (
    MessageTemplateRecord,
    NotificationRecord,
    PushDeviceRecord,
    PushTicketRecord,
)
from app.shared.domain.time import as_utc, utc_now


def _to_domain(r: NotificationRecord) -> Notification:
    return Notification(
        id=r.id,
        recipient_id=r.recipient_id,
        kind=NotificationKind(r.kind),
        title=r.title,
        body=r.body,
        data=dict(r.data or {}),
        created_at=as_utc(r.created_at),
        read_at=as_utc(r.read_at) if r.read_at else None,
    )


def _apply(record: NotificationRecord, n: Notification) -> NotificationRecord:
    record.recipient_id = n.recipient_id
    record.kind = n.kind.value
    record.title = n.title
    record.body = n.body
    record.data = dict(n.data)
    record.created_at = n.created_at
    record.read_at = n.read_at
    return record


class SqlAlchemyNotificationRepository(NotificationRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add_many(self, notifications: list[Notification]) -> None:
        self._session.add_all([_apply(NotificationRecord(id=n.id), n) for n in notifications])

    def save(self, notification: Notification) -> None:
        record = self._session.get(NotificationRecord, notification.id) or NotificationRecord(id=notification.id)
        self._session.add(_apply(record, notification))

    def get(self, notification_id: UUID) -> Notification | None:
        record = self._session.get(NotificationRecord, notification_id)
        return _to_domain(record) if record else None

    def list_for(self, recipient_id: UUID, unread_only: bool = False, limit: int = 50) -> list[Notification]:
        query = select(NotificationRecord).where(NotificationRecord.recipient_id == recipient_id)
        if unread_only:
            query = query.where(NotificationRecord.read_at.is_(None))
        query = query.order_by(NotificationRecord.created_at.desc()).limit(limit)
        return [_to_domain(r) for r in self._session.scalars(query)]

    def unread_count(self, recipient_id: UUID) -> int:
        return (
            self._session.scalar(
                select(func.count())
                .select_from(NotificationRecord)
                .where(NotificationRecord.recipient_id == recipient_id, NotificationRecord.read_at.is_(None))
            )
            or 0
        )

    def mark_all_read(self, recipient_id: UUID) -> int:
        result = self._session.execute(
            update(NotificationRecord)
            .where(NotificationRecord.recipient_id == recipient_id, NotificationRecord.read_at.is_(None))
            .values(read_at=utc_now())
        )
        return result.rowcount or 0


def _device_to_domain(r: PushDeviceRecord) -> PushDevice:
    """Convierte una fila de la tabla en el objeto de dominio PushDevice."""
    return PushDevice(
        id=r.id,
        user_id=r.user_id,
        token=r.token,
        platform=DevicePlatform(r.platform),
        registered_at=as_utc(r.registered_at),
        last_seen_at=as_utc(r.last_seen_at),
    )


def _apply_device(record: PushDeviceRecord, d: PushDevice) -> PushDeviceRecord:
    """Copia los datos del objeto de dominio en la fila de la tabla."""
    record.user_id = d.user_id
    record.token = d.token
    record.platform = d.platform.value
    record.registered_at = d.registered_at
    record.last_seen_at = d.last_seen_at
    return record


class SqlAlchemyPushDeviceRepository(PushDeviceRepository):
    """Implementación con SQLAlchemy del repositorio de dispositivos push."""

    def __init__(self, session: Session) -> None:
        # Sesión de la petición; el commit lo hace la unidad de trabajo.
        self._session = session

    def get(self, device_id: UUID) -> PushDevice | None:
        record = self._session.get(PushDeviceRecord, device_id)
        return _device_to_domain(record) if record else None

    def get_by_token(self, token: str) -> PushDevice | None:
        record = self._session.scalar(select(PushDeviceRecord).where(PushDeviceRecord.token == token))
        return _device_to_domain(record) if record else None

    def save(self, device: PushDevice) -> None:
        # Si la fila ya existe se actualiza; si no, se crea con el mismo id.
        record = self._session.get(PushDeviceRecord, device.id) or PushDeviceRecord(id=device.id)
        self._session.add(_apply_device(record, device))

    def delete(self, device_id: UUID) -> None:
        self._session.execute(delete(PushDeviceRecord).where(PushDeviceRecord.id == device_id))

    def list_for(self, user_id: UUID) -> list[PushDevice]:
        query = (
            select(PushDeviceRecord)
            .where(PushDeviceRecord.user_id == user_id)
            .order_by(PushDeviceRecord.last_seen_at.desc())
        )
        return [_device_to_domain(r) for r in self._session.scalars(query)]

    def tokens_of(self, user_ids: list[UUID]) -> dict[UUID, list[str]]:
        if not user_ids:
            return {}
        rows = self._session.execute(
            select(PushDeviceRecord.user_id, PushDeviceRecord.token).where(PushDeviceRecord.user_id.in_(user_ids))
        )
        # Agrupa los tokens por usuario: {usuario: [token1, token2, ...]}.
        tokens: dict[UUID, list[str]] = {}
        for user_id, token in rows:
            tokens.setdefault(user_id, []).append(token)
        return tokens

    def delete_tokens(self, tokens: list[str]) -> int:
        if not tokens:
            return 0
        result = self._session.execute(delete(PushDeviceRecord).where(PushDeviceRecord.token.in_(tokens)))
        return result.rowcount or 0


def _template_to_domain(r: MessageTemplateRecord) -> MessageTemplate:
    """Convierte una fila de la tabla en la plantilla del dominio."""
    return MessageTemplate(
        kind=NotificationKind(r.kind),
        draft_title=r.draft_title,
        draft_body=r.draft_body,
        published_title=r.published_title,
        published_body=r.published_body,
        published_at=as_utc(r.published_at) if r.published_at else None,
        updated_by=r.updated_by,
        updated_at=as_utc(r.updated_at),
    )


class SqlAlchemyMessageTemplateRepository(MessageTemplateRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, kind: NotificationKind) -> MessageTemplate | None:
        record = self._session.get(MessageTemplateRecord, kind.value)
        return _template_to_domain(record) if record else None

    def all(self) -> list[MessageTemplate]:
        return [_template_to_domain(r) for r in self._session.scalars(select(MessageTemplateRecord))]

    def save(self, template: MessageTemplate) -> None:
        record = self._session.get(MessageTemplateRecord, template.kind.value)
        if record is None:
            record = MessageTemplateRecord(kind=template.kind.value)
            self._session.add(record)
        record.draft_title = template.draft_title
        record.draft_body = template.draft_body
        record.published_title = template.published_title
        record.published_body = template.published_body
        record.published_at = template.published_at
        record.updated_by = template.updated_by
        record.updated_at = template.updated_at


class SqlAlchemyPushTicketRepository(PushTicketRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add_many(self, tickets: list[PushTicket]) -> None:
        self._session.add_all(
            PushTicketRecord(ticket_id=t.ticket_id, token=t.token, sent_at=t.sent_at) for t in tickets
        )

    def sent_before(self, moment: datetime, limit: int) -> list[PushTicket]:
        rows = self._session.scalars(
            select(PushTicketRecord)
            .where(PushTicketRecord.sent_at < moment)
            .order_by(PushTicketRecord.sent_at)
            .limit(limit)
        )
        return [PushTicket(r.ticket_id, r.token, as_utc(r.sent_at)) for r in rows]

    def delete(self, ticket_ids: list[str]) -> None:
        if ticket_ids:
            self._session.execute(delete(PushTicketRecord).where(PushTicketRecord.ticket_id.in_(ticket_ids)))
