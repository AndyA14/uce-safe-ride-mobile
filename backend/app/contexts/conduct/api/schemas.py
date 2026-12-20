"""Esquemas de entrada y salida de la API de conducta."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.conduct.application.services import AccountStatus, PassengerCard, ReportDetails
from app.contexts.conduct.domain.model import (
    SUSPENSION_DAYS_RANGE,
    AiConfidence,
    Appeal,
    AppealStatus,
    ReportReason,
    ReportStatus,
)
from app.shared.domain.time import LOCAL_TZ

# Meses en español para los textos ("17 de diciembre").
_MONTHS = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]


def _local_day(moment: datetime) -> str:
    """ "17 de diciembre" en hora de Ecuador."""
    local = moment.astimezone(LOCAL_TZ)
    return f"{local.day} de {_MONTHS[local.month - 1]}"


class PassengerCardOut(BaseModel):
    """Tarjeta del pasajero en "Reportar pasajero"."""

    student_id: UUID
    name: str
    route_name: str
    seat: int | None
    previous_reports: int
    suspended_until: datetime | None
    # "Ruta Norte · asiento 9 · sin reportes previos".
    summary: str

    @classmethod
    def from_card(cls, c: PassengerCard) -> "PassengerCardOut":
        parts = [c.route_name]
        if c.seat:
            parts.append(f"asiento {c.seat}")
        if c.previous_reports == 0:
            parts.append("sin reportes previos")
        else:
            plural = "s" if c.previous_reports > 1 else ""
            parts.append(f"{c.previous_reports} reporte{plural} previo{plural}")
        return cls(**c.__dict__, summary=" · ".join(parts))


class ReportIn(BaseModel):
    """Reporte del conductor."""

    student_id: UUID
    reason: ReportReason
    note: str | None = Field(default=None, max_length=500)
    # Lo que sugirió la IA del celular (la imagen se queda en el teléfono).
    ai_suggestion: ReportReason | None = None
    ai_confidence: AiConfidence | None = None
    # True = "No permitir el abordaje y reportar".
    boarding_denied: bool = True


class ReportOut(BaseModel):
    id: UUID
    student_id: UUID
    student_name: str
    trip_id: UUID
    reason: ReportReason
    reason_label: str
    note: str | None
    boarding_denied: bool
    reported_at: datetime
    status: ReportStatus
    resolution_note: str | None
    # "Pedro Lema · Estado etílico".
    title: str
    # "Bus PBA-1234 · Carlos Patiño · 06:31".
    detail: str
    # "IA: confianza media · primer reporte".
    context: str

    @classmethod
    def from_details(cls, d: ReportDetails) -> "ReportOut":
        r = d.report
        when = r.reported_at.astimezone(LOCAL_TZ).strftime("%d/%m %H:%M")
        ai = f"IA: confianza {r.ai_confidence.label}" if r.ai_confidence else "sin IA"
        history = "primer reporte" if d.student_reports <= 1 else f"{d.student_reports} reportes"
        return cls(
            id=r.id,
            student_id=r.student_id,
            student_name=d.student_name,
            trip_id=r.trip_id,
            reason=r.reason,
            reason_label=r.reason.label,
            note=r.note,
            boarding_denied=r.boarding_denied,
            reported_at=r.reported_at,
            status=r.status,
            resolution_note=r.resolution_note,
            title=f"{d.student_name} · {r.reason.label}",
            detail=f"Bus {d.plate} · {d.driver_name} · {when}",
            context=f"{ai} · {history}",
        )


class OverviewOut(BaseModel):
    """Tarjetas superiores de "Reportes de pasajeros"."""

    pending_reports: int
    active_suspensions: int


class DecisionIn(BaseModel):
    """Nota opcional de la persona de Seguridad que decide."""

    note: str | None = Field(default=None, max_length=500)


class SuspendIn(DecisionIn):
    days: int = Field(default=7, ge=SUSPENSION_DAYS_RANGE[0], le=SUSPENSION_DAYS_RANGE[1])


class AppealIn(BaseModel):
    text: str = Field(min_length=20, max_length=1000)


class AppealDecisionIn(BaseModel):
    accepted: bool
    response: str | None = Field(default=None, max_length=500)


class AppealOut(BaseModel):
    id: UUID
    suspension_id: UUID
    student_id: UUID
    text: str
    submitted_at: datetime
    # Hasta cuándo debe revisarse (48 horas).
    review_due_at: datetime
    status: AppealStatus
    response: str | None

    @classmethod
    def from_domain(cls, a: Appeal) -> "AppealOut":
        return cls(
            id=a.id,
            suspension_id=a.suspension_id,
            student_id=a.student_id,
            text=a.text,
            submitted_at=a.submitted_at,
            review_due_at=a.review_due_at,
            status=a.status,
            response=a.response,
        )


class AccountStatusOut(BaseModel):
    """Pantalla "Tu cuenta" del estudiante."""

    suspended: bool
    ends_at: datetime | None = None
    days: int | None = None
    # "Tu cuenta está suspendida 7 días".
    headline: str | None = None
    # "Hasta el 24 de diciembre puedes ver rutas y horarios, pero no reservar.".
    explanation: str | None = None
    # "Reporte del 17 de diciembre" / "Estado etílico al abordar · Bus PBA-1234 · revisado por Seguridad UCE".
    report_title: str | None = None
    report_detail: str | None = None
    appeal: AppealOut | None = None
    # Si todavía puede apelar.
    can_appeal: bool = False

    @classmethod
    def from_status(cls, s: AccountStatus) -> "AccountStatusOut":
        if s.suspension is None:
            return cls(suspended=False)
        sus = s.suspension
        title = detail = None
        if s.report:
            title = f"Reporte del {_local_day(s.report.reported_at)}"
            detail = f"{s.report.reason.label} al abordar · Bus {s.plate or ''} · revisado por Seguridad UCE"
        return cls(
            suspended=True,
            ends_at=sus.ends_at,
            days=sus.days,
            headline=f"Tu cuenta está suspendida {sus.days} día{'s' if sus.days > 1 else ''}",
            explanation=f"Hasta el {_local_day(sus.ends_at)} puedes ver rutas y horarios, pero no reservar.",
            report_title=title,
            report_detail=detail,
            appeal=AppealOut.from_domain(s.appeal) if s.appeal else None,
            can_appeal=s.appeal is None,
        )
