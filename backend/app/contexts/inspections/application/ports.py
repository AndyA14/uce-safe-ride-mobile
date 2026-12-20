"""Puertos del chequeo previo: lo que necesita de otros contextos."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class CheckTrip:
    """El viaje que se va a revisar (contextos trips y fleet)."""

    trip_id: UUID
    vehicle_id: UUID
    driver_id: UUID
    # Usuario (cuenta) del conductor asignado, para saber si quien llama es él.
    driver_user_id: UUID
    # Estado del viaje: el chequeo solo se hace con el viaje programado (SCHEDULED).
    status: str


class CheckTrips(Protocol):
    def trip_for_check(self, trip_id: UUID) -> CheckTrip | None: ...


class VehicleDevices(Protocol):
    """Equipos IoT habilitados del bus (contexto devices)."""

    def last_signals(self, vehicle_id: UUID) -> dict[str, list[datetime | None]]:
        """Última señal de cada equipo, agrupada por tipo (GPS_TRACKER, CAMERA...)."""
        ...
