from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.riders.domain.model import RiderProfile
from app.contexts.riders.domain.reminders import TripReminder


class RiderProfileRepository(ABC):
    @abstractmethod
    def save(self, profile: RiderProfile) -> None: ...

    @abstractmethod
    def get_by_user(self, user_id: UUID) -> RiderProfile | None: ...

    @abstractmethod
    def followers_of_route(self, route_id: UUID) -> list[UUID]:
        """Usuarios (estudiantes) que tienen la ruta en sus favoritas.

        Son los "suscriptores" que reciben los avisos de salida de la ruta.
        """


class TripReminderRepository(ABC):
    @abstractmethod
    def save(self, reminder: TripReminder) -> None: ...

    @abstractmethod
    def delete(self, reminder: TripReminder) -> None: ...

    @abstractmethod
    def get(self, reminder_id: UUID) -> TripReminder | None: ...

    @abstractmethod
    def of_owner(self, owner_id: UUID) -> list[TripReminder]: ...

    @abstractmethod
    def active(self) -> list[TripReminder]:
        """Recordatorios encendidos de todos los estudiantes (los revisa la tarea de cada minuto)."""
