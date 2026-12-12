from uuid import UUID

from fastapi import APIRouter

from app.contexts.notifications.api.dependencies import NotificationServiceDep
from app.contexts.notifications.api.schemas import InboxOut, MarkedOut, NotificationOut
from app.shared.api.dependencies import CurrentUser

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/me", response_model=InboxOut)
def my_inbox(
    user: CurrentUser, service: NotificationServiceDep, unread_only: bool = False, limit: int = 50
) -> InboxOut:
    items = service.inbox(user.user_id, unread_only, limit)
    return InboxOut(
        unread=service.unread_count(user.user_id),
        items=[NotificationOut.from_domain(n) for n in items],
    )


@router.post("/me/read-all", response_model=MarkedOut)
def read_all(user: CurrentUser, service: NotificationServiceDep) -> MarkedOut:
    return MarkedOut(updated=service.mark_all_read(user.user_id))


@router.post("/{notification_id}/read", response_model=NotificationOut)
def mark_read(notification_id: UUID, user: CurrentUser, service: NotificationServiceDep) -> NotificationOut:
    return NotificationOut.from_domain(service.mark_read(user.user_id, notification_id))
