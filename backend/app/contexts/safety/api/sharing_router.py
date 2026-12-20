"""Endpoints del Centro de seguridad (prefijo /api/v1/safety)."""

from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Request, status

from app.contexts.safety.api.dependencies import ContactMessengerDep, SharingServiceDep
from app.contexts.safety.api.sharing_schemas import (
    ContactIn,
    ContactOut,
    ContactPatchIn,
    SafetyCenterOut,
    SharedTripOut,
    ShareIn,
    ShareOut,
)
from app.contexts.safety.application.sharing import deliver
from app.shared.api.dependencies import StudentUser

router = APIRouter(prefix="/safety", tags=["safety"])


@router.get("/center", response_model=SafetyCenterOut)
def safety_center(user: StudentUser, service: SharingServiceDep, request: Request) -> SafetyCenterOut:
    """Datos de la pantalla: bus a verificar antes de subir, enlace vigente, contactos y teléfono de la central."""
    return SafetyCenterOut.build(service.center(user.user_id), request.app.state.settings.central_phone or None)


# ---------- Contactos de confianza ----------
@router.get("/contacts", response_model=list[ContactOut])
def list_contacts(user: StudentUser, service: SharingServiceDep) -> list[ContactOut]:
    return [ContactOut.from_domain(c) for c in service.contacts_of(user.user_id)]


@router.post("/contacts", response_model=ContactOut, status_code=status.HTTP_201_CREATED)
def add_contact(payload: ContactIn, user: StudentUser, service: SharingServiceDep) -> ContactOut:
    """Agrega un contacto (máximo 5; el celular no se repite)."""
    contact = service.add_contact(
        user.user_id, payload.name, payload.phone, payload.relationship, payload.notify_on_sos
    )
    return ContactOut.from_domain(contact)


@router.patch("/contacts/{contact_id}", response_model=ContactOut)
def update_contact(
    contact_id: UUID, payload: ContactPatchIn, user: StudentUser, service: SharingServiceDep
) -> ContactOut:
    changes = payload.model_dump(exclude_unset=True)
    return ContactOut.from_domain(service.update_contact(user.user_id, contact_id, **changes))


@router.delete("/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(contact_id: UUID, user: StudentUser, service: SharingServiceDep) -> None:
    service.delete_contact(user.user_id, contact_id)


# ---------- Viaje compartido ----------
@router.post("/trips/{trip_id}/share", response_model=ShareOut, status_code=status.HTTP_201_CREATED)
def share_trip(
    trip_id: UUID,
    payload: ShareIn,
    user: StudentUser,
    service: SharingServiceDep,
    messenger: ContactMessengerDep,
    background: BackgroundTasks,
) -> ShareOut:
    """Crea el enlace "Compartir viaje en vivo" (reemplaza al anterior) y, si se pide, lo envía a los contactos."""
    share, token, messages = service.share_trip(user.user_id, trip_id, payload.notify_contacts)
    # Los mensajes salen después de responder: la app muestra "Viaje compartido con tus contactos" al instante.
    background.add_task(deliver, messenger, messages)
    return ShareOut.from_domain(share, url=service.link_of(token), notified=len(messages))


@router.delete("/trips/{trip_id}/share", status_code=status.HTTP_204_NO_CONTENT)
def stop_sharing(trip_id: UUID, user: StudentUser, service: SharingServiceDep) -> None:
    """Deja de compartir: el enlace deja de funcionar de inmediato."""
    service.stop_sharing(user.user_id, trip_id)


@router.get("/shared/{token}", response_model=SharedTripOut)
def shared_trip(token: str, service: SharingServiceDep) -> SharedTripOut:
    """Vista pública del viaje para la familia (sin cuenta). 404 si el enlace no existe, venció o se cortó."""
    return SharedTripOut.build(*service.shared_view(token))
