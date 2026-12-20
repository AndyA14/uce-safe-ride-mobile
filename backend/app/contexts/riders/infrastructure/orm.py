import uuid
from datetime import date, datetime, time

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Time,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.shared.infrastructure.database import Base


class RiderProfileRecord(Base):
    __tablename__ = "riders_profiles"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150))
    phone: Mapped[str | None] = mapped_column(String(20))
    faculty: Mapped[str | None] = mapped_column(String(150))

    favourites: Mapped[list["FavouriteRecord"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin", order_by="FavouriteRecord.position"
    )
    custom_routes: Mapped[list["CustomRouteRecord"]] = relationship(
        cascade="all, delete-orphan", lazy="selectin", order_by="CustomRouteRecord.position"
    )
    usage: Mapped[list["RouteUsageRecord"]] = relationship(cascade="all, delete-orphan", lazy="selectin")


class FavouriteRecord(Base):
    __tablename__ = "riders_favourites"
    __table_args__ = (UniqueConstraint("profile_id", "route_id", name="uq_favourite_route"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profile_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("riders_profiles.id", ondelete="CASCADE"))
    route_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    alias: Mapped[str | None] = mapped_column(String(60))
    position: Mapped[int] = mapped_column(Integer)


class CustomRouteRecord(Base):
    __tablename__ = "riders_custom_routes"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    profile_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("riders_profiles.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    origin_lat: Mapped[float] = mapped_column(Float)
    origin_lng: Mapped[float] = mapped_column(Float)
    destination_lat: Mapped[float] = mapped_column(Float)
    destination_lng: Mapped[float] = mapped_column(Float)
    position: Mapped[int] = mapped_column(Integer)


class RouteUsageRecord(Base):
    __tablename__ = "riders_route_usage"
    __table_args__ = (UniqueConstraint("profile_id", "route_id", name="uq_usage_route"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profile_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("riders_profiles.id", ondelete="CASCADE"))
    route_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    trips: Mapped[int] = mapped_column(Integer)
    last_used_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class TripReminderRecord(Base):
    """Recordatorios de viaje de los estudiantes."""

    __tablename__ = "riders_trip_reminders"

    # Identificador del recordatorio.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Estudiante dueño.
    owner_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    # Ruta y parada donde toma el bus.
    route_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    stop_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    # TO_UCE o FROM_UCE.
    direction: Mapped[str] = mapped_column(String(10))
    # Hora local del bus.
    at: Mapped[time] = mapped_column(Time)
    repeat_weekly: Mapped[bool] = mapped_column(Boolean)
    # Días separados por coma: "0,1,2,3,4" = lunes a viernes.
    weekdays: Mapped[str] = mapped_column(String(20))
    lead_minutes: Mapped[int] = mapped_column(Integer)
    # Encendido (la tarea de cada minuto solo revisa los encendidos).
    active: Mapped[bool] = mapped_column(Boolean, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Último día en que se avisó.
    last_sent_on: Mapped[date | None] = mapped_column(Date)
