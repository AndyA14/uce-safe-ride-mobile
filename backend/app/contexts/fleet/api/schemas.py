from datetime import date
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.fleet.domain.model import (
    Driver,
    DriverStatus,
    Vehicle,
    VehicleKind,
    VehicleStatus,
)


class VehicleIn(BaseModel):
    plate: str = Field(examples=["PBA-1234"])
    kind: VehicleKind = VehicleKind.BUS
    capacity: int = Field(ge=1, le=90)
    model: str | None = Field(default=None, max_length=100)


class VehicleUpdateIn(BaseModel):
    plate: str | None = None
    kind: VehicleKind | None = None
    capacity: int | None = Field(default=None, ge=1, le=90)
    model: str | None = Field(default=None, max_length=100)


class VehicleStatusIn(BaseModel):
    status: VehicleStatus


class VehicleOut(BaseModel):
    id: UUID
    plate: str
    kind: VehicleKind
    capacity: int
    model: str | None
    status: VehicleStatus

    @classmethod
    def from_domain(cls, v: Vehicle) -> "VehicleOut":
        return cls(id=v.id, plate=v.plate.value, kind=v.kind, capacity=v.capacity, model=v.model, status=v.status)


class DriverIn(BaseModel):
    user_id: UUID = Field(description="Cuenta con rol DRIVER creada en /users")
    full_name: str = Field(min_length=3, max_length=150)
    national_id: str = Field(min_length=10, max_length=10, description="Cédula ecuatoriana")
    license_number: str = Field(min_length=5, max_length=30)
    license_expires_on: date
    phone: str | None = Field(default=None, max_length=20)


class DriverUpdateIn(BaseModel):
    full_name: str | None = Field(default=None, min_length=3, max_length=150)
    license_number: str | None = Field(default=None, min_length=5, max_length=30)
    license_expires_on: date | None = None
    phone: str | None = Field(default=None, max_length=20)


class MyDriverContactIn(BaseModel):
    phone: str | None = Field(default=None, max_length=20)


class DriverAvailabilityIn(BaseModel):
    online: bool


class DriverOut(BaseModel):
    id: UUID
    user_id: UUID
    full_name: str
    national_id: str
    license_number: str
    license_expires_on: date
    phone: str | None
    status: DriverStatus

    @classmethod
    def from_domain(cls, d: Driver) -> "DriverOut":
        return cls(
            id=d.id,
            user_id=d.user_id,
            full_name=d.full_name,
            national_id=d.national_id.value,
            license_number=d.license_number,
            license_expires_on=d.license_expires_on,
            phone=d.phone,
            status=d.status,
        )
