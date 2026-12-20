"""Casos de uso del Centro de seguridad: contactos de confianza y viaje compartido."""

import logging
from dataclasses import dataclass
from uuid import UUID

from app.contexts.safety.application.ports import (
    ContactMessenger,
    ShareableTrips,
    SharedTripView,
    StudentNames,
    TripLocator,
)
from app.contexts.safety.domain.repository import TripShareRepository, TrustedContactRepository
from app.contexts.safety.domain.sharing import TripShare, TrustedContact, hash_share_token
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import BusinessRuleViolation, NotFound
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now

logger = logging.getLogger(__name__)

# Estados del viaje en los que tiene sentido compartirlo.
_SHAREABLE_TRIP = {"SCHEDULED", "IN_PROGRESS"}
# Reservas que dan derecho a compartir el viaje (el estudiante va o irá en ese bus).
_ACTIVE_RESERVATION = {"RESERVED", "BOARDED"}


@dataclass(frozen=True)
class SafetyCenter:
    """Datos de la pantalla "Centro de seguridad"."""

    trip: SharedTripView | None
    share: TripShare | None
    contacts: list[TrustedContact]


@dataclass(frozen=True)
class OutgoingMessage:
    """Mensaje listo para enviar a un contacto (se envía después de responder)."""

    phone: str
    text: str


class SharingService:
    def __init__(
        self,
        contacts: TrustedContactRepository,
        shares: TripShareRepository,
        trips: ShareableTrips,
        locator: TripLocator,
        names: StudentNames,
        uow: UnitOfWork,
        share_url: str,
    ) -> None:
        self._contacts = contacts
        self._shares = shares
        self._trips = trips
        self._locator = locator
        self._names = names
        self._uow = uow
        # Dirección base del enlace: se le agrega "/<token>".
        self._share_url = share_url.rstrip("/")

    # ---------- Contactos de confianza ----------
    def contacts_of(self, owner_id: UUID) -> list[TrustedContact]:
        return self._contacts.of_owner(owner_id)

    def add_contact(
        self, owner_id: UUID, name: str, phone: str, relationship: str | None, notify_on_sos: bool
    ) -> TrustedContact:
        contact = TrustedContact.add(
            owner_id=owner_id,
            name=name,
            phone=phone,
            relationship=relationship,
            notify_on_sos=notify_on_sos,
            existing=self._contacts.of_owner(owner_id),
        )
        self._contacts.save(contact)
        self._uow.commit()
        return contact

    def update_contact(self, owner_id: UUID, contact_id: UUID, **changes: object) -> TrustedContact:
        contact = self._own_contact(owner_id, contact_id)
        contact.update(**changes, existing=self._contacts.of_owner(owner_id))  # type: ignore[arg-type]
        self._contacts.save(contact)
        self._uow.commit()
        return contact

    def delete_contact(self, owner_id: UUID, contact_id: UUID) -> None:
        self._contacts.delete(self._own_contact(owner_id, contact_id))
        self._uow.commit()

    # ---------- Viaje compartido ----------
    def share_trip(
        self, owner_id: UUID, trip_id: UUID, notify_contacts: bool
    ) -> tuple[TripShare, str, list[OutgoingMessage]]:
        """Crea el enlace del viaje (reemplaza al anterior) y prepara los mensajes a los contactos."""
        view = self._trips.view_of(trip_id)
        if view is None:
            raise NotFound("Viaje no encontrado")
        if view.riders.get(owner_id) not in _ACTIVE_RESERVATION:
            raise BusinessRuleViolation("Solo puedes compartir un viaje en el que tienes una reserva activa")
        if view.status not in _SHAREABLE_TRIP:
            raise BusinessRuleViolation("El viaje ya terminó")
        share, token = self._replace_share(owner_id, trip_id, created_by_sos=False)
        self._uow.commit()
        messages = []
        if notify_contacts:
            text = (
                f"{self._first_name(owner_id)} compartió contigo su viaje en el bus {view.vehicle_plate} "
                f"({view.route_name}). Míralo en vivo: {self.link_of(token)}"
            )
            messages = [OutgoingMessage(c.phone, text) for c in self._contacts.of_owner(owner_id)]
        return share, token, messages

    def stop_sharing(self, owner_id: UUID, trip_id: UUID) -> None:
        """Corta todos los enlaces vigentes del estudiante para ese viaje."""
        now = utc_now()
        for share in self._shares.active_of(owner_id, trip_id, now):
            share.revoke(now)
            self._shares.save(share)
        self._uow.commit()

    def shared_view(self, token: str) -> tuple[TripShare, SharedTripView, str | None]:
        """Lo que ve quien abre el enlace. Enlace inválido, vencido o cortado: 404 (sin pistas)."""
        share = self._shares.by_token_hash(hash_share_token(token))
        view = self._trips.view_of(share.trip_id) if share else None
        if share is None or view is None or not share.is_active():
            raise NotFound("Este enlace ya no está disponible")
        return share, view, self._first_name(share.owner_id)

    def link_of(self, token: str) -> str:
        return f"{self._share_url}/{token}"

    # ---------- Centro de seguridad ----------
    def center(self, owner_id: UUID) -> SafetyCenter:
        """Viaje actual del estudiante, su enlace vigente y sus contactos."""
        snapshot = self._locator.current_trip_of(owner_id, Role.STUDENT)
        view = self._trips.view_of(snapshot.trip_id) if snapshot else None
        share = None
        if view is not None:
            active = self._shares.active_of(owner_id, view.trip_id, utc_now())
            share = max(active, key=lambda s: s.created_at) if active else None
        return SafetyCenter(trip=view, share=share, contacts=self._contacts.of_owner(owner_id))

    # ---------- SOS ----------
    def sos_messages(self, owner_id: UUID, trip_id: UUID | None) -> list[OutgoingMessage]:
        """Al enviar un SOS: comparte el viaje solo y prepara el aviso a los contactos marcados."""
        recipients = [c for c in self._contacts.of_owner(owner_id) if c.notify_on_sos]
        if not recipients:
            return []
        name = self._first_name(owner_id)
        view = self._trips.view_of(trip_id) if trip_id else None
        if view is None or view.status not in _SHAREABLE_TRIP:
            text = f"{name} envió una alerta SOS desde UCE Safe Ride. La central de transporte UCE ya fue avisada."
        else:
            _, token = self._replace_share(owner_id, view.trip_id, created_by_sos=True)
            self._uow.commit()
            text = (
                f"{name} envió una alerta SOS desde el bus {view.vehicle_plate} ({view.route_name}). "
                f"La central de transporte UCE ya fue avisada. Sigue el bus en vivo: {self.link_of(token)}"
            )
        return [OutgoingMessage(c.phone, text) for c in recipients]

    # ---------- Ayudantes ----------
    def _replace_share(self, owner_id: UUID, trip_id: UUID, created_by_sos: bool) -> tuple[TripShare, str]:
        """Corta los enlaces anteriores y crea uno nuevo: solo uno vigente por viaje."""
        now = utc_now()
        for old in self._shares.active_of(owner_id, trip_id, now):
            old.revoke(now)
            self._shares.save(old)
        share, token = TripShare.create(owner_id=owner_id, trip_id=trip_id, now=now, created_by_sos=created_by_sos)
        self._shares.save(share)
        return share, token

    def _own_contact(self, owner_id: UUID, contact_id: UUID) -> TrustedContact:
        contact = self._contacts.get(contact_id)
        # Un contacto ajeno responde igual que uno inexistente.
        if contact is None or contact.owner_id != owner_id:
            raise NotFound("Contacto no encontrado")
        return contact

    def _first_name(self, user_id: UUID) -> str:
        """Primer nombre del estudiante para los mensajes (privacidad: sin apellido)."""
        full = self._names.name_of(user_id) or ""
        return full.split()[0] if full.split() else "Un estudiante"


def deliver(messenger: ContactMessenger, messages: list[OutgoingMessage]) -> None:
    """Envía los mensajes; si uno falla, sigue con los demás."""
    for message in messages:
        try:
            messenger.send(message.phone, message.text)
        except Exception:
            logger.exception("No se pudo enviar el mensaje a un contacto de confianza")
