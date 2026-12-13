from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.riders.domain.model import RiderProfile


class RiderProfileRepository(ABC):
    @abstractmethod
    def save(self, profile: RiderProfile) -> None: ...

    @abstractmethod
    def get_by_user(self, user_id: UUID) -> RiderProfile | None: ...
