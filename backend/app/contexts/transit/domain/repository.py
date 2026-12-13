from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.transit.domain.model import Route, Stop


class StopRepository(ABC):
    @abstractmethod
    def save(self, stop: Stop) -> None: ...

    @abstractmethod
    def get(self, stop_id: UUID) -> Stop | None: ...

    @abstractmethod
    def get_many(self, stop_ids: list[UUID]) -> dict[UUID, Stop]: ...

    @abstractmethod
    def list(self, include_inactive: bool = False) -> list[Stop]: ...


class RouteRepository(ABC):
    @abstractmethod
    def save(self, route: Route) -> None: ...

    @abstractmethod
    def get(self, route_id: UUID) -> Route | None: ...

    @abstractmethod
    def list(self, include_inactive: bool = False) -> list[Route]: ...
