from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.contexts.fleet.domain.model import (
    Driver,
    DriverStatus,
    NationalId,
    Plate,
    Vehicle,
    VehicleKind,
    VehicleStatus,
)
from app.contexts.fleet.domain.repository import DriverRepository, VehicleRepository
from app.contexts.fleet.infrastructure.orm import DriverRecord, VehicleRecord


def _vehicle(r: VehicleRecord) -> Vehicle:
    return Vehicle(
        id=r.id,
        plate=Plate(r.plate),
        kind=VehicleKind(r.kind),
        capacity=r.capacity,
        model=r.model,
        status=VehicleStatus(r.status),
    )


class SqlAlchemyVehicleRepository(VehicleRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, vehicle: Vehicle) -> None:
        record = self._session.get(VehicleRecord, vehicle.id) or VehicleRecord(id=vehicle.id)
        record.plate = vehicle.plate.value
        record.kind = vehicle.kind.value
        record.capacity = vehicle.capacity
        record.model = vehicle.model
        record.status = vehicle.status.value
        self._session.add(record)

    def get(self, vehicle_id: UUID) -> Vehicle | None:
        record = self._session.get(VehicleRecord, vehicle_id)
        return _vehicle(record) if record else None

    def get_by_plate(self, plate: Plate) -> Vehicle | None:
        record = self._session.scalar(select(VehicleRecord).where(VehicleRecord.plate == plate.value))
        return _vehicle(record) if record else None

    def list(self, status: VehicleStatus | None = None) -> list[Vehicle]:
        query = select(VehicleRecord).order_by(VehicleRecord.plate)
        if status is not None:
            query = query.where(VehicleRecord.status == status.value)
        return [_vehicle(r) for r in self._session.scalars(query)]


def _driver(r: DriverRecord) -> Driver:
    return Driver(
        id=r.id,
        user_id=r.user_id,
        full_name=r.full_name,
        national_id=NationalId(r.national_id),
        license_number=r.license_number,
        license_expires_on=r.license_expires_on,
        phone=r.phone,
        status=DriverStatus(r.status),
    )


class SqlAlchemyDriverRepository(DriverRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, driver: Driver) -> None:
        record = self._session.get(DriverRecord, driver.id) or DriverRecord(id=driver.id)
        record.user_id = driver.user_id
        record.full_name = driver.full_name
        record.national_id = driver.national_id.value
        record.license_number = driver.license_number
        record.license_expires_on = driver.license_expires_on
        record.phone = driver.phone
        record.status = driver.status.value
        self._session.add(record)

    def get(self, driver_id: UUID) -> Driver | None:
        record = self._session.get(DriverRecord, driver_id)
        return _driver(record) if record else None

    def get_by_user(self, user_id: UUID) -> Driver | None:
        record = self._session.scalar(select(DriverRecord).where(DriverRecord.user_id == user_id))
        return _driver(record) if record else None

    def find_conflict(
        self, national_id: NationalId, license_number: str, exclude_id: UUID | None = None
    ) -> Driver | None:
        query = select(DriverRecord).where(
            or_(
                DriverRecord.national_id == national_id.value,
                DriverRecord.license_number == license_number,
            )
        )
        if exclude_id is not None:
            query = query.where(DriverRecord.id != exclude_id)
        record = self._session.scalar(query.limit(1))
        return _driver(record) if record else None

    def list(self, status: DriverStatus | None = None) -> list[Driver]:
        query = select(DriverRecord).order_by(DriverRecord.full_name)
        if status is not None:
            query = query.where(DriverRecord.status == status.value)
        return [_driver(r) for r in self._session.scalars(query)]
