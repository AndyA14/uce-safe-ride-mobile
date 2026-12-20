"""Puertos de persistencia del contexto de conducta."""

from abc import ABC, abstractmethod
from datetime import datetime
from uuid import UUID

from app.contexts.conduct.domain.model import Appeal, AppealStatus, PassengerReport, ReportStatus, Suspension


class PassengerReportRepository(ABC):
    @abstractmethod
    def save(self, report: PassengerReport) -> None: ...

    @abstractmethod
    def get(self, report_id: UUID) -> PassengerReport | None: ...

    @abstractmethod
    def find(self, trip_id: UUID, student_id: UUID) -> PassengerReport | None:
        """El reporte de ese pasajero en ese viaje, si ya existe (uno por viaje)."""

    @abstractmethod
    def list(self, status: ReportStatus | None) -> list[PassengerReport]:
        """Reportes, los más recientes primero."""

    @abstractmethod
    def count_of_student(self, student_id: UUID) -> int:
        """Reportes que ha recibido el estudiante (para "primer reporte")."""

    @abstractmethod
    def count_pending(self) -> int: ...


class SuspensionRepository(ABC):
    @abstractmethod
    def save(self, suspension: Suspension) -> None: ...

    @abstractmethod
    def get(self, suspension_id: UUID) -> Suspension | None: ...

    @abstractmethod
    def active_of(self, student_id: UUID, now: datetime) -> Suspension | None:
        """La suspensión vigente del estudiante, si tiene."""

    @abstractmethod
    def count_active(self, now: datetime) -> int: ...


class AppealRepository(ABC):
    @abstractmethod
    def save(self, appeal: Appeal) -> None: ...

    @abstractmethod
    def get(self, appeal_id: UUID) -> Appeal | None: ...

    @abstractmethod
    def of_suspension(self, suspension_id: UUID) -> Appeal | None: ...

    @abstractmethod
    def list(self, status: AppealStatus | None) -> list[Appeal]:
        """Apelaciones, las más antiguas primero (se atienden en orden de llegada)."""
