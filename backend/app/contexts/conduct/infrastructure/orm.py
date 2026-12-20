"""Tablas del contexto de conducta."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.database import Base


class PassengerReportRecord(Base):
    """Reportes de los conductores sobre pasajeros."""

    __tablename__ = "conduct_passenger_reports"
    # Un solo reporte por pasajero y viaje.
    __table_args__ = (UniqueConstraint("trip_id", "student_id", name="uq_conduct_report_trip_student"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Estudiante reportado y conductor (usuario) que reporta.
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    reporter_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    # Viaje, ruta y bus donde pasó.
    trip_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    route_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    vehicle_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    # Motivo (DRUNK, AGGRESSION, HARASSMENT, DAMAGE, OTHER) y nota opcional.
    reason: Mapped[str] = mapped_column(String(20))
    note: Mapped[str | None] = mapped_column(Text)
    # Sugerencia de la IA del celular y su confianza (la imagen no se guarda).
    ai_suggestion: Mapped[str | None] = mapped_column(String(20))
    ai_confidence: Mapped[str | None] = mapped_column(String(10))
    boarding_denied: Mapped[bool] = mapped_column(Boolean)
    reported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # PENDING, WARNED, SUSPENDED o DISMISSED, y quién lo revisó.
    status: Mapped[str] = mapped_column(String(20), index=True)
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    resolution_note: Mapped[str | None] = mapped_column(Text)


class SuspensionRecord(Base):
    """Suspensiones de cuentas de estudiantes."""

    __tablename__ = "conduct_suspensions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    # Reporte que la originó y su motivo.
    report_id: Mapped[uuid.UUID] = mapped_column(Uuid, unique=True)
    reason: Mapped[str] = mapped_column(String(20))
    days: Mapped[int] = mapped_column(Integer)
    # Persona de Seguridad que la decidió.
    decided_by: Mapped[uuid.UUID] = mapped_column(Uuid)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Fin calculado (inicio + días), guardado para consultar las vigentes.
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    # Cuándo se levantó por una apelación aceptada.
    lifted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AppealRecord(Base):
    """Apelaciones de los estudiantes (una por suspensión)."""

    __tablename__ = "conduct_appeals"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    suspension_id: Mapped[uuid.UUID] = mapped_column(Uuid, unique=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    text: Mapped[str] = mapped_column(Text)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # PENDING, ACCEPTED o REJECTED, y la respuesta de Seguridad.
    status: Mapped[str] = mapped_column(String(20), index=True)
    resolved_by: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    response: Mapped[str | None] = mapped_column(Text)
