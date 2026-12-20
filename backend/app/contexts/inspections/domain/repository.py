"""Repositorio de los chequeos previos."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID

from app.contexts.inspections.domain.model import CheckResult, PreTripCheck


@dataclass(frozen=True)
class CheckFilter:
    """Filtros del historial de chequeos que ve la central."""

    vehicle_id: UUID | None = None
    result: CheckResult | None = None
    limit: int = 50
    offset: int = 0


class PreTripCheckRepository(ABC):
    @abstractmethod
    def save(self, check: PreTripCheck) -> None: ...

    @abstractmethod
    def latest_for_trip(self, trip_id: UUID) -> PreTripCheck | None:
        """El último chequeo del viaje: es el que cuenta para iniciar."""

    @abstractmethod
    def find(self, criteria: CheckFilter) -> list[PreTripCheck]:
        """Chequeos del más reciente al más antiguo."""
