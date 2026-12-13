import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.database import Base


class DeviceRecord(Base):
    __tablename__ = "devices_devices"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    serial_number: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    kind: Mapped[str] = mapped_column(String(20))
    api_key_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    vehicle_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, index=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
