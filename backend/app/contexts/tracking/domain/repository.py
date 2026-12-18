from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.tracking.domain.model import ArrivalAlert, PositionReport


class PositionRepository(ABC):
    @abstractmethod
    def add(self, report: PositionReport) -> None: ...

    @abstractmethod
    def latest_for_trip(self, trip_id: UUID) -> PositionReport | None: ...

    @abstractmethod
    def latest_for_vehicle(self, vehicle_id: UUID) -> PositionReport | None: ...

    @abstractmethod
    def history_for_trip(self, trip_id: UUID, limit: int) -> list[PositionReport]: ...


class ArrivalAlertRepository(ABC):
    """Avisos de "tu bus está por llegar" ya enviados (para no repetirlos)."""

    @abstractmethod
    def add(self, alert: ArrivalAlert) -> None:
        """Guarda un aviso nuevo."""

    @abstractmethod
    def students_alerted(self, trip_id: UUID) -> set[UUID]:
        """Estudiantes que ya recibieron el aviso en este viaje."""
