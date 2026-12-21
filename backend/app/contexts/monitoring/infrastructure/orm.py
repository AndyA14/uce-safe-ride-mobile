"""Tablas del contexto de monitoreo."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Index, Integer, String, Text, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.database import Base

# Nombre del índice que impide dos alertas abiertas del mismo tipo para un bus.
OPEN_ALERT_INDEX = "uq_vehicle_alerts_open_kind"


class VehicleAlertRecord(Base):
    """Alertas automáticas de los buses."""

    __tablename__ = "monitoring_vehicle_alerts"
    __table_args__ = (
        # Una sola alerta abierta por bus y tipo, aunque lleguen dos posiciones a la vez.
        Index(
            OPEN_ALERT_INDEX,
            "vehicle_id",
            "kind",
            unique=True,
            postgresql_where=text("status = 'OPEN'"),
            sqlite_where=text("status = 'OPEN'"),
        ),
        # Pestañas Abiertas / Resueltas ordenadas por fecha.
        Index("ix_vehicle_alerts_status_opened", "status", "opened_at"),
    )

    # Identificador de la alerta.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Bus y viaje (el viaje puede faltar).
    vehicle_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    trip_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    # Tipo (SPEEDING, GPS_LOST, LOW_BATTERY) y estado (OPEN, RESOLVED).
    kind: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20))
    # Peor valor visto: km/h, minutos sin GPS o % de batería.
    value: Mapped[float] = mapped_column(Float)
    # Última ubicación conocida (ambas nulas si no hay).
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    # Cuándo se abrió y cuándo se volvió a ver el problema.
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Cuándo y quién la cerró (sin administrador = se cerró sola), con su nota.
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    resolved_by: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    resolution_note: Mapped[str | None] = mapped_column(Text)
    # Zona de riesgo de las alertas RISK_ZONE.
    zone_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)


class RiskZoneRecord(Base):
    """Zonas de riesgo dibujadas por la central."""

    __tablename__ = "monitoring_risk_zones"

    # Identificador de la zona.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Nombre visible y descripción del riesgo.
    name: Mapped[str] = mapped_column(String(80))
    description: Mapped[str | None] = mapped_column(Text)
    # Centro y radio del círculo.
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    radius_m: Mapped[int] = mapped_column(Integer)
    # LOW, MEDIUM o HIGH.
    level: Mapped[str] = mapped_column(String(10))
    # Las desactivadas no abren alertas.
    active: Mapped[bool] = mapped_column(Boolean, index=True)
    # Quién la creó y cuándo.
    created_by: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
