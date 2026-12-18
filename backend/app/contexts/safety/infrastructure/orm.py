"""Tablas del contexto de seguridad."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, Index, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.database import Base


class IncidentRecord(Base):
    """Tabla de incidencias y alertas SOS enviadas a la central."""

    __tablename__ = "safety_incidents"
    __table_args__ = (
        # Panel de la central: filtra por estado y ordena por fecha.
        Index("ix_safety_incidents_status_reported", "status", "reported_at"),
        # "Mis reportes" y la búsqueda del SOS activo de un usuario.
        Index("ix_safety_incidents_reporter_reported", "reporter_id", "reported_at"),
    )

    # Identificador de la incidencia.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Usuario que reportó y su rol (DRIVER o STUDENT).
    reporter_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    reporter_role: Mapped[str] = mapped_column(String(20))
    # Tipo (SOS, TRAFFIC, MECHANICAL, PASSENGER, ACCIDENT, WEATHER).
    kind: Mapped[str] = mapped_column(String(20))
    # Texto de quien reporta (puede estar vacío en un SOS).
    description: Mapped[str] = mapped_column(Text)
    # Ubicación del reporte; ambas columnas son nulas si no hubo ubicación.
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    # Viaje, ruta y bus del momento del reporte (nulos si no estaba en un viaje).
    trip_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, index=True)
    route_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    vehicle_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    # Estado en la central (OPEN, ACKNOWLEDGED, RESOLVED, CANCELLED).
    status: Mapped[str] = mapped_column(String(20))
    # Fecha del reporte.
    reported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Quién y cuándo la atendió.
    acknowledged_by: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Quién, cuándo y con qué nota la cerró.
    resolved_by: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    resolution_note: Mapped[str | None] = mapped_column(Text)
    # Cuándo la canceló quien la reportó.
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
