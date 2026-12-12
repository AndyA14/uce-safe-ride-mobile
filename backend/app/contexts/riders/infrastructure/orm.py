import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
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
