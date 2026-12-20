"""Esquemas del Centro de seguridad: contactos, viaje compartido y vista pública."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.safety.application.ports import SharedTripView
from app.contexts.safety.application.sharing import SafetyCenter
from app.contexts.safety.domain.sharing import MAX_CONTACTS, TripShare, TrustedContact
from app.shared.api.schemas import GeoPointSchema


class ContactIn(BaseModel):
    """Nuevo contacto de confianza."""

    name: str = Field(min_length=2, max_length=80)
    # Celular de Ecuador: 0991234567 o +593991234567.
    phone: str = Field(min_length=9, max_length=20)
    relationship: str | None = Field(default=None, max_length=30)
    notify_on_sos: bool = True


class ContactPatchIn(BaseModel):
    """Cambios a un contacto (solo los campos enviados)."""

    name: str | None = Field(default=None, min_length=2, max_length=80)
    phone: str | None = Field(default=None, min_length=9, max_length=20)
    relationship: str | None = Field(default=None, max_length=30)
    notify_on_sos: bool | None = None


class ContactOut(BaseModel):
    id: UUID
    name: str
    phone: str
    relationship: str | None
    notify_on_sos: bool

    @classmethod
    def from_domain(cls, c: TrustedContact) -> "ContactOut":
        return cls(id=c.id, name=c.name, phone=c.phone, relationship=c.relationship, notify_on_sos=c.notify_on_sos)


class ShareIn(BaseModel):
    # true: además envía el enlace a todos los contactos de confianza.
    notify_contacts: bool = True


class ShareOut(BaseModel):
    """Enlace del viaje compartido."""

    trip_id: UUID
    # Solo se muestra al crearlo: después no se puede recuperar (se guarda el hash).
    url: str | None = None
    created_at: datetime
    expires_at: datetime
    # Contactos a los que se les envió el enlace.
    notified_contacts: int = 0

    @classmethod
    def from_domain(cls, s: TripShare, url: str | None = None, notified: int = 0) -> "ShareOut":
        return cls(
            trip_id=s.trip_id, url=url, created_at=s.created_at, expires_at=s.expires_at, notified_contacts=notified
        )


class CenterTripOut(BaseModel):
    """Bloque "Verifica antes de subir"."""

    trip_id: UUID
    status: str
    route_name: str
    vehicle_plate: str
    vehicle_model: str | None
    driver_name: str
    departure: datetime


class SafetyCenterOut(BaseModel):
    """Pantalla "Centro de seguridad"."""

    # Viaje actual del estudiante (null si no tiene uno).
    trip: CenterTripOut | None
    # Enlace vigente del viaje (sin la URL, que solo se ve al crearlo).
    share: ShareOut | None
    contacts_count: int
    # Contactos que reciben aviso automático con un SOS ("2 contactos reciben avisos automáticos").
    auto_notify_count: int
    max_contacts: int = MAX_CONTACTS
    # Teléfono de la central de transporte (null si no se configuró).
    central_phone: str | None

    @classmethod
    def build(cls, center: SafetyCenter, central_phone: str | None) -> "SafetyCenterOut":
        t = center.trip
        return cls(
            trip=CenterTripOut(
                trip_id=t.trip_id,
                status=t.status,
                route_name=t.route_name,
                vehicle_plate=t.vehicle_plate,
                vehicle_model=t.vehicle_model,
                driver_name=t.driver_name,
                departure=t.departure,
            )
            if t
            else None,
            share=ShareOut.from_domain(center.share) if center.share else None,
            contacts_count=len(center.contacts),
            auto_notify_count=sum(c.notify_on_sos for c in center.contacts),
            central_phone=central_phone,
        )


class SharedTripOut(BaseModel):
    """Lo que ve la familia al abrir el enlace (sin cuenta)."""

    # Primer nombre de quien compartió ("Ana comparte su viaje").
    shared_by: str | None
    trip_status: str
    # El estudiante ya subió al bus.
    on_board: bool
    route_name: str
    vehicle_plate: str
    vehicle_model: str | None
    driver_name: str
    departure: datetime
    # Última posición del bus (null si el viaje terminó o todavía no envía).
    location: GeoPointSchema | None
    location_at: datetime | None
    expires_at: datetime

    @classmethod
    def build(cls, share: TripShare, view: SharedTripView, shared_by: str | None) -> "SharedTripOut":
        # Cuando el viaje terminó ya no se muestra dónde está el bus.
        live = view.status in {"SCHEDULED", "IN_PROGRESS"}
        return cls(
            shared_by=shared_by,
            trip_status=view.status,
            on_board=view.riders.get(share.owner_id) == "BOARDED",
            route_name=view.route_name,
            vehicle_plate=view.vehicle_plate,
            vehicle_model=view.vehicle_model,
            driver_name=view.driver_name,
            departure=view.departure,
            location=GeoPointSchema.from_domain(view.last_location) if live and view.last_location else None,
            location_at=view.last_position_at if live else None,
            expires_at=share.expires_at,
        )
