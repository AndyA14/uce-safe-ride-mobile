"""Puertos del contexto de monitoreo: lo que necesita de otros contextos."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID

from app.shared.domain.geo import GeoPoint


@dataclass(frozen=True)
class ActiveTrip:
    """Viaje en curso con su última señal GPS (contextos trips y tracking)."""

    trip_id: UUID
    vehicle_id: UUID
    started_at: datetime
    # Cuándo llegó al servidor la última posición y dónde estaba (None si todavía no envió).
    last_signal_at: datetime | None
    last_location: GeoPoint | None


class ActiveTrips(Protocol):
    """Viajes que deberían estar enviando su posición."""

    def in_progress(self) -> list[ActiveTrip]: ...


class VehiclePlates(Protocol):
    """Placas de los buses (contexto fleet), para mostrar "Bus PBZ-9087" en la lista."""

    def plates_of(self, vehicle_ids: set[UUID]) -> dict[UUID, str]: ...
