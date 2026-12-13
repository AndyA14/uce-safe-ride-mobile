from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from app.shared.domain.geo import GeoPoint


@dataclass(frozen=True)
class TripSnapshot:
    trip_id: UUID
    route_id: UUID
    vehicle_id: UUID
    driver_user_id: UUID | None
    in_progress: bool


class TripDirectory(Protocol):
    def snapshot(self, trip_id: UUID) -> TripSnapshot | None: ...

    def in_progress_for_vehicle(self, vehicle_id: UUID) -> TripSnapshot | None: ...


class StopLocator(Protocol):
    def location_of(self, stop_id: UUID) -> GeoPoint | None: ...
