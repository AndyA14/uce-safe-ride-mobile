import uuid

from sqlalchemy import (
    Boolean,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.shared.infrastructure.database import Base


class StopRecord(Base):
    __tablename__ = "transit_stops"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), index=True)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    reference: Mapped[str | None] = mapped_column(String(255))
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class RouteRecord(Base):
    __tablename__ = "transit_routes"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    origin: Mapped[str] = mapped_column(String(120))
    destination: Mapped[str] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(String(500))
    polyline: Mapped[str | None] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    stops: Mapped[list["RouteStopRecord"]] = relationship(
        cascade="all, delete-orphan", order_by="RouteStopRecord.sequence", lazy="selectin"
    )


class RouteStopRecord(Base):
    __tablename__ = "transit_route_stops"
    __table_args__ = (UniqueConstraint("route_id", "stop_id", name="uq_route_stop"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    route_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("transit_routes.id", ondelete="CASCADE"), index=True)
    stop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("transit_stops.id"))
    sequence: Mapped[int] = mapped_column(Integer)
