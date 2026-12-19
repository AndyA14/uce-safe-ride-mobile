"""Puerto de persistencia de las calificaciones (la implementación está en infrastructure)."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.ratings.domain.model import DriverRatingSummary, TripRating


class RatingRepository(ABC):
    """Guarda y consulta calificaciones."""

    @abstractmethod
    def add(self, rating: TripRating) -> None:
        """Guarda una calificación nueva. La base rechaza una segunda del mismo estudiante y viaje."""

    @abstractmethod
    def of_student_trip(self, student_id: UUID, trip_id: UUID) -> TripRating | None:
        """Calificación que el estudiante dio a ese viaje, si ya lo calificó."""

    @abstractmethod
    def summary_of_driver(self, driver_id: UUID) -> DriverRatingSummary:
        """Promedio, cantidad, estrellas y destacados de todas las calificaciones del conductor."""

    @abstractmethod
    def recent_of_driver(self, driver_id: UUID, limit: int = 20) -> list[TripRating]:
        """Últimas calificaciones del conductor, de la más nueva a la más vieja."""
