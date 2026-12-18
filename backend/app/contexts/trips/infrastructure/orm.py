import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.shared.infrastructure.database import Base

ACTIVE_RESERVATION_INDEX = "uq_reservations_active_student"


class TripRecord(Base):
    __tablename__ = "trips_trips"
    __table_args__ = (
        Index("ix_trips_driver_status", "driver_id", "status"),
        Index("ix_trips_vehicle_status", "vehicle_id", "status"),
        Index("ix_trips_route_departure", "route_id", "scheduled_departure"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    route_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    driver_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    vehicle_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    capacity: Mapped[int] = mapped_column(Integer)
    scheduled_departure: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), index=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancel_reason: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Estado del bus que marcó el conductor (BusStatus) y cuándo.
    bus_status: Mapped[str | None] = mapped_column(String(20))
    bus_status_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Último aviso del conductor (AnnouncementKind) y cuándo; sirve para no repetirlo seguido.
    last_announcement: Mapped[str | None] = mapped_column(String(20))
    last_announcement_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    reservations: Mapped[list["ReservationRecord"]] = relationship(
        cascade="all, delete-orphan", order_by="ReservationRecord.reserved_at", lazy="selectin"
    )


class ReservationRecord(Base):
    __tablename__ = "trips_reservations"
    __table_args__ = (
        Index("ix_reservations_student_status", "student_id", "status"),
        # Una sola reserva activa por estudiante, aunque lleguen dos reservas a la vez.
        Index(
            ACTIVE_RESERVATION_INDEX,
            "student_id",
            unique=True,
            postgresql_where=text("status IN ('RESERVED', 'BOARDED')"),
            sqlite_where=text("status IN ('RESERVED', 'BOARDED')"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    trip_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("trips_trips.id", ondelete="CASCADE"), index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    stop_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    status: Mapped[str] = mapped_column(String(20))
    reserved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    boarded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
