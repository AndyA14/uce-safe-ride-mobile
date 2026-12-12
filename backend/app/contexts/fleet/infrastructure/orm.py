import uuid
from datetime import date

from sqlalchemy import Date, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.database import Base


class VehicleRecord(Base):
    __tablename__ = "fleet_vehicles"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    plate: Mapped[str] = mapped_column(String(10), unique=True, index=True)
    kind: Mapped[str] = mapped_column(String(20))
    capacity: Mapped[int] = mapped_column(Integer)
    model: Mapped[str | None] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), index=True)


class DriverRecord(Base):
    __tablename__ = "fleet_drivers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150))
    national_id: Mapped[str] = mapped_column(String(10), unique=True)
    license_number: Mapped[str] = mapped_column(String(30), unique=True)
    license_expires_on: Mapped[date] = mapped_column(Date)
    phone: Mapped[str | None] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20), index=True)
