import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, Index, Integer, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.database import Base


class PositionRecord(Base):
    __tablename__ = "tracking_positions"
    __table_args__ = (
        Index("ix_positions_trip_time", "trip_id", "recorded_at"),
        Index("ix_positions_vehicle_time", "vehicle_id", "recorded_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    vehicle_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    trip_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    speed_kmh: Mapped[float | None] = mapped_column(Float)
    heading: Mapped[float | None] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(20))
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class ArrivalAlertRecord(Base):
    """Avisos de "tu bus está por llegar" ya enviados."""

    __tablename__ = "tracking_arrival_alerts"
    # Un solo aviso por estudiante y viaje, aunque lleguen varias posiciones a la vez.
    __table_args__ = (UniqueConstraint("trip_id", "student_id", name="uq_arrival_alert_trip_student"),)

    # Identificador del aviso.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Viaje y ruta del bus que se acercaba.
    trip_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    route_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    # Estudiante avisado y su parada.
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    stop_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    # Llegada estimada al momento del aviso (segundos).
    eta_seconds: Mapped[int] = mapped_column(Integer)
    # Cuándo se avisó.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
