"""Endpoints de reportes de pasajeros, suspensiones y apelaciones (prefijo /api/v1/conduct)."""

from uuid import UUID

from fastapi import APIRouter, status

from app.contexts.conduct.api.dependencies import ConductServiceDep
from app.contexts.conduct.api.schemas import (
    AccountStatusOut,
    AppealDecisionIn,
    AppealIn,
    AppealOut,
    DecisionIn,
    OverviewOut,
    PassengerCardOut,
    ReportIn,
    ReportOut,
    SuspendIn,
)
from app.contexts.conduct.domain.model import AppealStatus, ReportStatus
from app.shared.api.dependencies import AdminUser, DriverUser, StaffReader, StudentUser

router = APIRouter(prefix="/conduct", tags=["conduct"])


# ---------- Conductor ----------
@router.get("/trips/{trip_id}/passengers/{student_id}", response_model=PassengerCardOut)
def passenger_card(trip_id: UUID, student_id: UUID, user: DriverUser, service: ConductServiceDep) -> PassengerCardOut:
    """Tarjeta del pasajero (nombre, asiento y reportes previos) antes de decidir si sube."""
    return PassengerCardOut.from_card(service.passenger_card(user.user_id, trip_id, student_id))


@router.post("/trips/{trip_id}/reports", response_model=ReportOut, status_code=status.HTTP_201_CREATED)
def report_passenger(trip_id: UUID, payload: ReportIn, user: DriverUser, service: ConductServiceDep) -> ReportOut:
    """El conductor reporta a un pasajero de su viaje. La imagen de la cámara nunca se envía."""
    report = service.report(
        user.user_id,
        trip_id,
        payload.student_id,
        payload.reason,
        payload.note,
        payload.ai_suggestion,
        payload.ai_confidence,
        payload.boarding_denied,
    )
    return ReportOut.from_details(service.details(report))


# ---------- Seguridad (administrador) ----------
@router.get("/overview", response_model=OverviewOut)
def overview(_: StaffReader, service: ConductServiceDep) -> OverviewOut:
    pending, active = service.overview()
    return OverviewOut(pending_reports=pending, active_suspensions=active)


@router.get("/reports", response_model=list[ReportOut])
def list_reports(
    _: StaffReader, service: ConductServiceDep, status_filter: ReportStatus | None = None
) -> list[ReportOut]:
    """Reportes, los más recientes primero. ``status_filter=PENDING`` muestra los por revisar."""
    return [ReportOut.from_details(d) for d in service.reports(status_filter)]


@router.post("/reports/{report_id}/warn", response_model=ReportOut)
def warn(report_id: UUID, payload: DecisionIn, user: AdminUser, service: ConductServiceDep) -> ReportOut:
    """Advierte al estudiante sin suspenderlo."""
    return ReportOut.from_details(service.details(service.warn(user.user_id, report_id, payload.note)))


@router.post("/reports/{report_id}/suspend", response_model=ReportOut)
def suspend(report_id: UUID, payload: SuspendIn, user: AdminUser, service: ConductServiceDep) -> ReportOut:
    """Suspende la cuenta ``days`` días: no podrá reservar. Se avisa al estudiante."""
    report = service.suspend(user.user_id, report_id, payload.days, payload.note)
    return ReportOut.from_details(service.details(report))


@router.post("/reports/{report_id}/dismiss", response_model=ReportOut)
def dismiss(report_id: UUID, payload: DecisionIn, user: AdminUser, service: ConductServiceDep) -> ReportOut:
    """Descarta el reporte."""
    return ReportOut.from_details(service.details(service.dismiss(user.user_id, report_id, payload.note)))


@router.get("/appeals", response_model=list[AppealOut])
def list_appeals(
    _: StaffReader, service: ConductServiceDep, status_filter: AppealStatus | None = None
) -> list[AppealOut]:
    """Apelaciones, las más antiguas primero."""
    return [AppealOut.from_domain(a) for a in service.appeals(status_filter)]


@router.post("/appeals/{appeal_id}/resolve", response_model=AppealOut)
def resolve_appeal(
    appeal_id: UUID, payload: AppealDecisionIn, user: AdminUser, service: ConductServiceDep
) -> AppealOut:
    """Acepta (levanta la suspensión) o rechaza la apelación."""
    return AppealOut.from_domain(service.resolve_appeal(user.user_id, appeal_id, payload.accepted, payload.response))


# ---------- Estudiante ----------
@router.get("/me", response_model=AccountStatusOut)
def my_status(user: StudentUser, service: ConductServiceDep) -> AccountStatusOut:
    """Estado de la cuenta: si está suspendida, hasta cuándo, por qué y la apelación."""
    return AccountStatusOut.from_status(service.my_status(user.user_id))


@router.post("/me/appeal", response_model=AppealOut, status_code=status.HTTP_201_CREATED)
def appeal(payload: AppealIn, user: StudentUser, service: ConductServiceDep) -> AppealOut:
    """Apela la suspensión vigente. Una persona la revisa en 48 horas como máximo."""
    return AppealOut.from_domain(service.appeal(user.user_id, payload.text))
