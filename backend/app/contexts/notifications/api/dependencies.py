from typing import Annotated

from fastapi import Depends

from app.contexts.notifications.application.services import NotificationService, PushDeviceService
from app.contexts.notifications.infrastructure.repository import (
    SqlAlchemyNotificationRepository,
    SqlAlchemyPushDeviceRepository,
)
from app.shared.api.dependencies import UowDep


def get_notification_service(uow: UowDep) -> NotificationService:
    return NotificationService(SqlAlchemyNotificationRepository(uow.session), uow)


NotificationServiceDep = Annotated[NotificationService, Depends(get_notification_service)]


def get_push_device_service(uow: UowDep) -> PushDeviceService:
    """Arma el servicio de dispositivos push con la sesión de la petición."""
    return PushDeviceService(SqlAlchemyPushDeviceRepository(uow.session), uow)


# Atajo para inyectar el servicio en los endpoints.
PushDeviceServiceDep = Annotated[PushDeviceService, Depends(get_push_device_service)]
