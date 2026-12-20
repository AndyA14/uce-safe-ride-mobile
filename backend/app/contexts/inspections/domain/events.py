"""Eventos del chequeo previo."""

from dataclasses import dataclass
from uuid import UUID

from app.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class PreTripCheckFailed(DomainEvent):
    """El conductor encontró fallas en la revisión visual: el bus no puede salir."""

    check_id: UUID
    trip_id: UUID
    vehicle_id: UUID
    # Elementos con falla, por ejemplo ["BRAKES", "LIGHTS"].
    failed_items: tuple[str, ...]
