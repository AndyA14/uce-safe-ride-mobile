"""Tablas del contexto de chequeo previo."""

import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Index, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.database import Base


class PreTripCheckRecord(Base):
    """Chequeos previos que hicieron los conductores (se guardan todos, también los repetidos)."""

    __tablename__ = "inspections_pre_trip_checks"
    __table_args__ = (
        # El último chequeo de un viaje es el que se busca al iniciarlo.
        Index("ix_pre_trip_checks_trip_performed", "trip_id", "performed_at"),
        # Historial de un bus para la central.
        Index("ix_pre_trip_checks_vehicle_performed", "vehicle_id", "performed_at"),
    )

    # Identificador del chequeo.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Viaje, bus y conductor que lo hizo.
    trip_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    vehicle_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    driver_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    # Foto de los sensores en ese momento: [{"kind", "status", "last_seen_at"}].
    sensors: Mapped[list] = mapped_column(JSON, default=list)
    # Elementos de la revisión visual con falla, por ejemplo ["BRAKES"].
    failed_items: Mapped[list] = mapped_column(JSON, default=list)
    # Observación del conductor.
    note: Mapped[str | None] = mapped_column(Text)
    # APPROVED o REJECTED.
    result: Mapped[str] = mapped_column(String(10))
    # Cuándo se hizo.
    performed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
