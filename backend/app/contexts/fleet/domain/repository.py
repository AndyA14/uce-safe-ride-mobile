from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.fleet.domain.model import (
    Driver,
    DriverStatus,
    NationalId,
    Plate,
    Vehicle,
    VehicleStatus,
)


class VehicleRepository(ABC):
    @abstractmethod
    def save(self, vehicle: Vehicle) -> None: ...

    @abstractmethod
    def get(self, vehicle_id: UUID) -> Vehicle | None: ...

    @abstractmethod
    def get_by_plate(self, plate: Plate) -> Vehicle | None: ...

    @abstractmethod
    def list(self, status: VehicleStatus | None = None) -> list[Vehicle]: ...


class DriverRepository(ABC):
    @abstractmethod
    def save(self, driver: Driver) -> None: ...

    @abstractmethod
    def get(self, driver_id: UUID) -> Driver | None: ...

    @abstractmethod
    def get_by_user(self, user_id: UUID) -> Driver | None: ...

    @abstractmethod
    def find_conflict(
        self, national_id: NationalId, license_number: str, exclude_id: UUID | None = None
    ) -> Driver | None: ...

    @abstractmethod
    def list(self, status: DriverStatus | None = None) -> list[Driver]: ...
