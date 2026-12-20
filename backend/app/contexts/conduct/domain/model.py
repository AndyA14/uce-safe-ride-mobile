"""Reglas de los reportes de pasajeros, las suspensiones y las apelaciones.

Pantallas: *Conductor/Reportar pasajero*, *Admin/Reportes de pasajeros* y
*Estudiante/Cuenta suspendida*.

Principios del prototipo:
- La IA del celular del conductor solo sugiere un motivo; la imagen nunca sale del teléfono.
  Aquí solo llega la sugerencia y su confianza.
- El conductor decide si el pasajero sube.
- Ninguna suspensión es automática: la decide una persona de Seguridad UCE, se notifica al
  estudiante y este puede apelar. Una persona revisa la apelación en 48 horas como máximo.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from app.contexts.conduct.domain.events import (
    AppealResolved,
    AppealSubmitted,
    PassengerReported,
    StudentSuspended,
    StudentWarned,
)
from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.time import utc_now

# Duración permitida de una suspensión, en días.
SUSPENSION_DAYS_RANGE = (1, 30)
# Plazo para revisar una apelación.
APPEAL_REVIEW_TIME = timedelta(hours=48)
# Largo de los textos libres.
MAX_NOTE = 500
APPEAL_TEXT_RANGE = (20, 1000)


class ReportReason(StrEnum):
    """Motivos de la pantalla "Reportar pasajero"."""

    DRUNK = "DRUNK"
    AGGRESSION = "AGGRESSION"
    HARASSMENT = "HARASSMENT"
    DAMAGE = "DAMAGE"
    OTHER = "OTHER"

    @property
    def label(self) -> str:
        """Nombre en español para las pantallas y los avisos."""
        return {
            "DRUNK": "Estado etílico",
            "AGGRESSION": "Agresión",
            "HARASSMENT": "Acoso",
            "DAMAGE": "Daños",
            "OTHER": "Otro",
        }[self.value]


class AiConfidence(StrEnum):
    """Confianza de la sugerencia de la IA del celular."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

    @property
    def label(self) -> str:
        return {"LOW": "baja", "MEDIUM": "media", "HIGH": "alta"}[self.value]


class ReportStatus(StrEnum):
    """Estado del reporte: por revisar o la decisión que tomó Seguridad."""

    PENDING = "PENDING"
    WARNED = "WARNED"
    SUSPENDED = "SUSPENDED"
    DISMISSED = "DISMISSED"


class AppealStatus(StrEnum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


def _clean(text: str | None, limit: int, what: str) -> str | None:
    """Texto sin espacios de más; None si quedó vacío. Valida el largo."""
    text = (text or "").strip() or None
    if text and len(text) > limit:
        raise InvalidValue(f"{what} admite hasta {limit} caracteres")
    return text


@dataclass(kw_only=True, eq=False)
class Suspension(AggregateRoot):
    """Suspensión de la cuenta: el estudiante ve rutas y horarios, pero no puede reservar."""

    student_id: UUID
    report_id: UUID
    reason: ReportReason
    days: int
    decided_by: UUID
    starts_at: datetime = field(default_factory=utc_now)
    # Si una apelación se acepta, la suspensión se levanta antes de tiempo.
    lifted_at: datetime | None = None

    def __post_init__(self) -> None:
        low, high = SUSPENSION_DAYS_RANGE
        if not low <= self.days <= high:
            raise InvalidValue(f"La suspensión dura entre {low} y {high} días")

    @property
    def ends_at(self) -> datetime:
        return self.starts_at + timedelta(days=self.days)

    def is_active(self, now: datetime) -> bool:
        return self.lifted_at is None and self.starts_at <= now < self.ends_at

    def lift(self, now: datetime) -> None:
        self.lifted_at = now


@dataclass(kw_only=True, eq=False)
class PassengerReport(AggregateRoot):
    """Reporte de un conductor sobre un pasajero de su viaje."""

    student_id: UUID
    # Usuario (conductor) que reporta.
    reporter_id: UUID
    trip_id: UUID
    route_id: UUID
    vehicle_id: UUID
    reason: ReportReason
    note: str | None = None
    # Sugerencia de la IA del celular, si la hubo (la imagen no se envía ni se guarda).
    ai_suggestion: ReportReason | None = None
    ai_confidence: AiConfidence | None = None
    # Si el conductor no dejó subir al pasajero.
    boarding_denied: bool = False
    reported_at: datetime = field(default_factory=utc_now)
    status: ReportStatus = ReportStatus.PENDING
    reviewed_by: UUID | None = None
    reviewed_at: datetime | None = None
    resolution_note: str | None = None

    @classmethod
    def file(cls, **data) -> "PassengerReport":
        """Registra un reporte nuevo y avisa a Seguridad (evento PassengerReported)."""
        data["note"] = _clean(data.get("note"), MAX_NOTE, "La nota")
        if data.get("reason") == ReportReason.OTHER and not data["note"]:
            raise InvalidValue("Cuenta brevemente qué pasó cuando el motivo es «Otro»")
        if (data.get("ai_suggestion") is None) != (data.get("ai_confidence") is None):
            raise InvalidValue("La sugerencia de la IA va siempre con su nivel de confianza")
        report = cls(**data)
        report.record(
            PassengerReported(
                report_id=report.id,
                student_id=report.student_id,
                reason=report.reason.value,
                boarding_denied=report.boarding_denied,
            )
        )
        return report

    def warn(self, admin_id: UUID, note: str | None, now: datetime) -> None:
        """Advertencia: queda registrada y se avisa al estudiante, sin suspender."""
        self._review(ReportStatus.WARNED, admin_id, note, now)
        self.record(StudentWarned(report_id=self.id, student_id=self.student_id, reason=self.reason.value))

    def suspend(self, admin_id: UUID, days: int, note: str | None, now: datetime) -> Suspension:
        """Suspende la cuenta ``days`` días desde ahora."""
        suspension = Suspension(
            student_id=self.student_id,
            report_id=self.id,
            reason=self.reason,
            days=days,
            decided_by=admin_id,
            starts_at=now,
        )
        self._review(ReportStatus.SUSPENDED, admin_id, note, now)
        suspension.record(
            StudentSuspended(
                suspension_id=suspension.id,
                student_id=self.student_id,
                reason=self.reason.value,
                ends_at=suspension.ends_at,
            )
        )
        return suspension

    def dismiss(self, admin_id: UUID, note: str | None, now: datetime) -> None:
        """Descarta el reporte (no hubo falta). No se avisa al estudiante."""
        self._review(ReportStatus.DISMISSED, admin_id, note, now)

    def _review(self, status: ReportStatus, admin_id: UUID, note: str | None, now: datetime) -> None:
        if self.status != ReportStatus.PENDING:
            raise BusinessRuleViolation("Este reporte ya fue revisado")
        self.status = status
        self.reviewed_by = admin_id
        self.reviewed_at = now
        self.resolution_note = _clean(note, MAX_NOTE, "La nota")


@dataclass(kw_only=True, eq=False)
class Appeal(AggregateRoot):
    """Apelación del estudiante contra su suspensión (una por suspensión)."""

    suspension_id: UUID
    student_id: UUID
    text: str
    submitted_at: datetime = field(default_factory=utc_now)
    status: AppealStatus = AppealStatus.PENDING
    resolved_by: UUID | None = None
    resolved_at: datetime | None = None
    response: str | None = None

    @classmethod
    def submit(cls, suspension: Suspension, text: str, now: datetime) -> "Appeal":
        """Apela una suspensión vigente."""
        if not suspension.is_active(now):
            raise BusinessRuleViolation("La suspensión ya terminó: no hay nada que apelar")
        text = " ".join(text.split())
        low, high = APPEAL_TEXT_RANGE
        if not low <= len(text) <= high:
            raise InvalidValue(f"Explica tu caso en {low} a {high} caracteres")
        appeal = cls(suspension_id=suspension.id, student_id=suspension.student_id, text=text, submitted_at=now)
        appeal.record(AppealSubmitted(appeal_id=appeal.id, student_id=appeal.student_id))
        return appeal

    @property
    def review_due_at(self) -> datetime:
        """Hasta cuándo debe revisarse (48 horas)."""
        return self.submitted_at + APPEAL_REVIEW_TIME

    def resolve(
        self, suspension: Suspension, accepted: bool, admin_id: UUID, response: str | None, now: datetime
    ) -> None:
        """Acepta (levanta la suspensión) o rechaza la apelación."""
        if self.status != AppealStatus.PENDING:
            raise BusinessRuleViolation("Esta apelación ya fue resuelta")
        self.status = AppealStatus.ACCEPTED if accepted else AppealStatus.REJECTED
        self.resolved_by = admin_id
        self.resolved_at = now
        self.response = _clean(response, MAX_NOTE, "La respuesta")
        if accepted:
            suspension.lift(now)
        self.record(AppealResolved(appeal_id=self.id, student_id=self.student_id, accepted=accepted))
