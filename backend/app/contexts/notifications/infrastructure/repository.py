from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.contexts.notifications.domain.model import Notification, NotificationKind
from app.contexts.notifications.domain.repository import NotificationRepository
from app.contexts.notifications.infrastructure.orm import NotificationRecord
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
