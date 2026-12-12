from typing import Protocol
from uuid import UUID


class DriverAccounts(Protocol):
    def user_id_of_driver(self, driver_id: UUID) -> UUID | None: ...


class RouteNames(Protocol):
    def name_of(self, route_id: UUID) -> str | None: ...
