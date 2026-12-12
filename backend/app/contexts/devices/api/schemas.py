from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.devices.domain.model import Device, DeviceKind


class DeviceIn(BaseModel):
    serial_number: str = Field(min_length=4, max_length=64)
    kind: DeviceKind = DeviceKind.GPS_TRACKER
    vehicle_id: UUID | None = None


class DeviceInstallIn(BaseModel):
    vehicle_id: UUID | None = Field(description="null para desinstalar")


class DeviceStatusIn(BaseModel):
    enabled: bool


class DeviceOut(BaseModel):
    id: UUID
    serial_number: str
    kind: DeviceKind
    vehicle_id: UUID | None
    enabled: bool
    last_seen_at: datetime | None

    @classmethod
    def from_domain(cls, d: Device) -> "DeviceOut":
        return cls(
            id=d.id,
            serial_number=d.serial_number,
            kind=d.kind,
            vehicle_id=d.vehicle_id,
            enabled=d.enabled,
            last_seen_at=d.last_seen_at,
        )


class DeviceWithKeyOut(DeviceOut):
    api_key: str = Field(description="Se muestra una sola vez; guárdala en el dispositivo")
