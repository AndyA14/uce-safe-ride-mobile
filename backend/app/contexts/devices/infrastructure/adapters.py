from uuid import UUID

from sqlalchemy.orm import Session

from app.contexts.fleet.infrastructure.repository import SqlAlchemyVehicleRepository
from app.contexts.tracking.application.services import PositionInput, TrackingService
from app.contexts.tracking.domain.model import PositionReport


class FleetVehicleRegistry:
    def __init__(self, session: Session) -> None:
        self._vehicles = SqlAlchemyVehicleRepository(session)

    def exists(self, vehicle_id: UUID) -> bool:
        return self._vehicles.get(vehicle_id) is not None


class TrackingTelemetrySink:
    def __init__(self, tracking: TrackingService) -> None:
        self._tracking = tracking

    def record_vehicle_position(self, vehicle_id: UUID, data: PositionInput) -> PositionReport:
        return self._tracking.record_from_vehicle(vehicle_id, data)
