from abc import ABC, abstractmethod
from uuid import UUID

from app.contexts.devices.domain.model import Device


class DeviceRepository(ABC):
    @abstractmethod
    def save(self, device: Device) -> None: ...

    @abstractmethod
    def get(self, device_id: UUID) -> Device | None: ...

    @abstractmethod
    def get_by_serial(self, serial_number: str) -> Device | None: ...

    @abstractmethod
    def get_by_key_hash(self, key_hash: str) -> Device | None: ...

    @abstractmethod
    def list(self, vehicle_id: UUID | None = None) -> list[Device]: ...
