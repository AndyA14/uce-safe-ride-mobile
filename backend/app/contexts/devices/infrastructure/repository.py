from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.devices.domain.model import Device, DeviceKind
from app.contexts.devices.domain.repository import DeviceRepository
from app.contexts.devices.infrastructure.orm import DeviceRecord
from app.shared.domain.time import as_utc


def _device(r: DeviceRecord) -> Device:
    return Device(
        id=r.id,
        serial_number=r.serial_number,
        kind=DeviceKind(r.kind),
        api_key_hash=r.api_key_hash,
        vehicle_id=r.vehicle_id,
        enabled=r.enabled,
        last_seen_at=as_utc(r.last_seen_at) if r.last_seen_at else None,
    )


class SqlAlchemyDeviceRepository(DeviceRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, device: Device) -> None:
        record = self._session.get(DeviceRecord, device.id) or DeviceRecord(id=device.id)
        record.serial_number = device.serial_number
        record.kind = device.kind.value
        record.api_key_hash = device.api_key_hash
        record.vehicle_id = device.vehicle_id
        record.enabled = device.enabled
        record.last_seen_at = device.last_seen_at
        self._session.add(record)

    def get(self, device_id: UUID) -> Device | None:
        record = self._session.get(DeviceRecord, device_id)
        return _device(record) if record else None

    def get_by_serial(self, serial_number: str) -> Device | None:
        query = select(DeviceRecord).where(DeviceRecord.serial_number == serial_number)
        record = self._session.scalar(query)
        return _device(record) if record else None

    def get_by_key_hash(self, key_hash: str) -> Device | None:
        record = self._session.scalar(select(DeviceRecord).where(DeviceRecord.api_key_hash == key_hash))
        return _device(record) if record else None

    def list(self, vehicle_id: UUID | None = None) -> list[Device]:
        query = select(DeviceRecord).order_by(DeviceRecord.serial_number)
        if vehicle_id is not None:
            query = query.where(DeviceRecord.vehicle_id == vehicle_id)
        return [_device(r) for r in self._session.scalars(query)]
