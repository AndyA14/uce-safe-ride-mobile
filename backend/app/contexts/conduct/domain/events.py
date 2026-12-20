"""Eventos de dominio del contexto de conducta."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class PassengerReported(DomainEvent):
    """Un conductor reportó a un pasajero: Seguridad UCE tiene que revisarlo."""

    report_id: UUID
    student_id: UUID
    reason: str
    boarding_denied: bool


@dataclass(frozen=True, kw_only=True)
class StudentWarned(DomainEvent):
    """Seguridad revisó el reporte y decidió advertir al estudiante (sin suspensión)."""

    report_id: UUID
    student_id: UUID
    reason: str


@dataclass(frozen=True, kw_only=True)
class StudentSuspended(DomainEvent):
    """Seguridad suspendió la cuenta del estudiante: no puede reservar hasta ``ends_at``."""

    suspension_id: UUID
    student_id: UUID
    reason: str
    ends_at: datetime


@dataclass(frozen=True, kw_only=True)
class AppealSubmitted(DomainEvent):
    """El estudiante apeló su suspensión: alguien debe revisarla en 48 horas."""

    appeal_id: UUID
    student_id: UUID


@dataclass(frozen=True, kw_only=True)
class AppealResolved(DomainEvent):
    """Se resolvió la apelación; si se aceptó, la suspensión se levantó."""

    appeal_id: UUID
    student_id: UUID
    accepted: bool
