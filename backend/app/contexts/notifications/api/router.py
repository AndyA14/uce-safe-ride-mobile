from uuid import UUID

from fastapi import APIRouter, Response, status

from app.contexts.notifications.api.dependencies import NotificationServiceDep, PushDeviceServiceDep
from app.contexts.notifications.api.schemas import (
    InboxOut,
    MarkedOut,
    NotificationOut,
    PushDeviceIn,
    PushDeviceOut,
)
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


# ---- Teléfonos para notificaciones push ----


@router.post("/me/devices", response_model=PushDeviceOut, status_code=status.HTTP_201_CREATED)
def register_device(body: PushDeviceIn, user: CurrentUser, service: PushDeviceServiceDep) -> PushDeviceOut:
    """Registra el teléfono del usuario para recibir push. Repetirlo con el mismo token no lo duplica."""
    return PushDeviceOut.from_domain(service.register(user.user_id, body.token, body.platform))


@router.get("/me/devices", response_model=list[PushDeviceOut])
def my_devices(user: CurrentUser, service: PushDeviceServiceDep) -> list[PushDeviceOut]:
    """Lista los teléfonos del usuario que reciben push."""
    return [PushDeviceOut.from_domain(d) for d in service.my_devices(user.user_id)]


@router.delete("/me/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def unregister_device(device_id: UUID, user: CurrentUser, service: PushDeviceServiceDep) -> Response:
    """Quita un teléfono (la app lo llama al cerrar sesión para que no le lleguen más push)."""
    service.unregister(user.user_id, device_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
