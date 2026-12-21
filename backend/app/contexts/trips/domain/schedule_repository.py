"""Puertos de persistencia de los horarios semanales."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

from app.contexts.trips.domain.schedules import ScheduleSubscription, WeeklySchedule


@dataclass(frozen=True)
class ScheduledRun:
    """Viaje creado por un horario, con su salida."""

    schedule_id: UUID
    trip_id: UUID
    departure: datetime


class WeeklyScheduleRepository(ABC):
    @abstractmethod
    def save(self, schedule: WeeklySchedule) -> None: ...

    @abstractmethod
    def get(self, schedule_id: UUID) -> WeeklySchedule | None: ...

    @abstractmethod
    def list(self, active_only: bool = False, route_id: UUID | None = None) -> list[WeeklySchedule]: ...


class ScheduleRunRepository(ABC):
    """Qué viaje creó cada horario cada día (evita duplicarlos)."""

    @abstractmethod
    def exists(self, schedule_id: UUID, day: date) -> bool: ...

    @abstractmethod
    def add(self, schedule_id: UUID, day: date, trip_id: UUID) -> None: ...

    @abstractmethod
    def open_departing_between(self, start: datetime, end: datetime) -> list[ScheduledRun]:
        """Viajes de horarios aún programados (sin iniciar) que salen en ese rango."""


class ScheduleSubscriptionRepository(ABC):
    @abstractmethod
    def save(self, subscription: ScheduleSubscription) -> None: ...

    @abstractmethod
    def get(self, schedule_id: UUID, student_id: UUID) -> ScheduleSubscription | None: ...

    @abstractmethod
    def active_of_schedule(self, schedule_id: UUID) -> list[ScheduleSubscription]: ...

    @abstractmethod
    def active_of_student(self, student_id: UUID) -> list[ScheduleSubscription]: ...

    @abstractmethod
    def count_active(self) -> dict[UUID, int]:
        """Suscritos activos por horario."""
