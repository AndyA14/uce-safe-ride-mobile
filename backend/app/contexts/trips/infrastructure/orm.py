import uuid
from datetime import date, datetime, time

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, String, Time, UniqueConstraint, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.shared.infrastructure.database import Base

ACTIVE_RESERVATION_INDEX = "uq_reservations_active_student"
# Condición de "reserva activa" (ocupa asiento) que usan los índices únicos parciales.
ACTIVE_CONDITION = "status IN ('RESERVED', 'BOARDED')"
# Dos reservas activas del mismo viaje no pueden tener el mismo asiento ni el mismo código.
ACTIVE_SEAT_INDEX = "uq_reservations_trip_seat_active"
ACTIVE_CODE_INDEX = "uq_reservations_trip_code_active"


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
        # Respaldo en la base de la regla del agregado: asiento y código únicos por viaje.
        Index(
            ACTIVE_SEAT_INDEX,
            "trip_id",
            "seat_number",
            unique=True,
            postgresql_where=text(ACTIVE_CONDITION),
            sqlite_where=text(ACTIVE_CONDITION),
        ),
        Index(
            ACTIVE_CODE_INDEX,
            "trip_id",
            "boarding_code",
            unique=True,
            postgresql_where=text(ACTIVE_CONDITION),
            sqlite_where=text(ACTIVE_CONDITION),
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
    # Asiento asignado y código de 6 dígitos del boleto (nulos en reservas antiguas ya cerradas).
    seat_number: Mapped[int | None] = mapped_column(Integer)
    boarding_code: Mapped[str | None] = mapped_column(String(6))


class WeeklyScheduleRecord(Base):
    """Horarios semanales: salidas que se repiten."""

    __tablename__ = "trips_weekly_schedules"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    route_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    driver_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    vehicle_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    # Días de salida como texto: "0,2,4" = lunes, miércoles y viernes.
    weekdays: Mapped[str] = mapped_column(String(13))
    # Hora local de salida.
    departure_time: Mapped[time] = mapped_column(Time)
    capacity: Mapped[int | None] = mapped_column(Integer)
    active: Mapped[bool] = mapped_column(Boolean, index=True)
    created_by: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class ScheduleRunRecord(Base):
    """Viaje que creó cada horario cada día (uno solo por horario y día)."""

    __tablename__ = "trips_schedule_runs"
    __table_args__ = (UniqueConstraint("schedule_id", "day", name="uq_trips_schedule_run_day"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    schedule_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    day: Mapped[date] = mapped_column(Date)
    trip_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)


class ScheduleSubscriptionRecord(Base):
    """Estudiantes suscritos a un horario (reserva automática)."""

    __tablename__ = "trips_schedule_subscriptions"
    __table_args__ = (UniqueConstraint("schedule_id", "student_id", name="uq_trips_subscription_student"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    schedule_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    stop_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    active: Mapped[bool] = mapped_column(Boolean)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_trip_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
