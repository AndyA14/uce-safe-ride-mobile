"""Eventos de dominio del contexto de estudiantes."""

from dataclasses import dataclass
from uuid import UUID

from app.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class TripReminderDue(DomainEvent):
    """Llegó la hora de un recordatorio de viaje: hay que avisar al estudiante."""

    reminder_id: UUID
    student_id: UUID
    route_id: UUID
    stop_id: UUID
    # TO_UCE o FROM_UCE.
    direction: str
    # Hora del bus, "07:25".
    at: str
