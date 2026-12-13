from typing import Annotated

from fastapi import Depends

from app.contexts.notifications.application.services import NotificationService
from app.contexts.notifications.infrastructure.repository import (
    SqlAlchemyNotificationRepository,
)
from app.shared.api.dependencies import UowDep


def get_notification_service(uow: UowDep) -> NotificationService:
    return NotificationService(SqlAlchemyNotificationRepository(uow.session), uow)


NotificationServiceDep = Annotated[NotificationService, Depends(get_notification_service)]
