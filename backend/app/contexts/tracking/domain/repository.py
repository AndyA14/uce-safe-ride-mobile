from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.tracking.domain.model import PositionReport


class PositionRepository(ABC):
    @abstractmethod
    def add(self, report: PositionReport) -> None: ...

    @abstractmethod
    def latest_for_trip(self, trip_id: UUID) -> PositionReport | None: ...

    @abstractmethod
    def latest_for_vehicle(self, vehicle_id: UUID) -> PositionReport | None: ...

    @abstractmethod
    def history_for_trip(self, trip_id: UUID, limit: int) -> list[PositionReport]: ...
