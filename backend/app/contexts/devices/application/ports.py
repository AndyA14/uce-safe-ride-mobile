from typing import Protocol
from uuid import UUID

from app.contexts.tracking.application.services import PositionInput
from app.contexts.tracking.domain.model import PositionReport


class VehicleRegistry(Protocol):
    def exists(self, vehicle_id: UUID) -> bool: ...


class TelemetrySink(Protocol):
    """Destino de la telemetría de ubicación (contexto tracking)."""

    def record_vehicle_position(self, vehicle_id: UUID, data: PositionInput) -> PositionReport: ...
