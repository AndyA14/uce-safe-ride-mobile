"""Endpoints de incidencias y alertas SOS (prefijo /api/v1/safety)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Response, status

from app.contexts.safety.api.dependencies import ReporterUser, SafetyServiceDep
from app.contexts.safety.api.schemas import IncidentOut, ReportIncidentIn, ResolveIncidentIn
from app.contexts.safety.domain.model import IncidentKind, IncidentStatus
from app.contexts.safety.domain.repository import IncidentFilter
from app.shared.api.dependencies import AdminUser, CurrentUser, StaffReader

router = APIRouter(prefix="/safety", tags=["safety"])


# ---------- Conductor y estudiante ----------
@router.post(
    "/incidents",
    response_model=IncidentOut,
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_200_OK: {"description": "Ya había un SOS activo: se devuelve ese mismo"}},
)
def report_incident(
    payload: ReportIncidentIn, user: ReporterUser, service: SafetyServiceDep, response: Response
) -> IncidentOut:
    """Envía una incidencia o una alerta SOS a la central.

    El viaje y el bus se deducen del usuario. Si ya tenía un SOS activo responde 200 con ese
    mismo SOS en lugar de crear otro (201).
    """
    incident, created = service.report(
        user.user_id,
        user.role,
        payload.kind,
        payload.description,
        payload.location.to_domain() if payload.location else None,
    )
    if not created:
        response.status_code = status.HTTP_200_OK
    return IncidentOut.from_domain(incident)


@router.get("/incidents/me", response_model=list[IncidentOut])
def my_incidents(
    user: ReporterUser, service: SafetyServiceDep, limit: int = Query(default=50, ge=1, le=100)
) -> list[IncidentOut]:
    """Incidencias que envió el usuario (para ver si la central ya las atendió)."""
    return [IncidentOut.from_domain(i) for i in service.my_incidents(user.user_id, limit)]


@router.post("/incidents/{incident_id}/cancel", response_model=IncidentOut)
def cancel_incident(incident_id: UUID, user: ReporterUser, service: SafetyServiceDep) -> IncidentOut:
    """Quien reportó cancela la incidencia (botón "Estoy bien · cancelar alerta")."""
    return IncidentOut.from_domain(service.cancel(incident_id, user.user_id))


# ---------- Central de transporte (administradores) ----------
@router.get("/incidents", response_model=list[IncidentOut])
def search_incidents(
    _: StaffReader,
    service: SafetyServiceDep,
    status: Annotated[list[IncidentStatus] | None, Query()] = None,
    kind: Annotated[list[IncidentKind] | None, Query()] = None,
    trip_id: UUID | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[IncidentOut]:
    """Panel de la central. Primero los SOS activos y luego lo más reciente.

    Ejemplo: ``?status=OPEN&status=ACKNOWLEDGED`` para ver solo lo pendiente.
    """
    criteria = IncidentFilter(
        statuses=tuple(status or ()),
        kinds=tuple(kind or ()),
        trip_id=trip_id,
        limit=limit,
        offset=offset,
    )
    return [IncidentOut.from_domain(i) for i in service.search(criteria)]


@router.post("/incidents/{incident_id}/acknowledge", response_model=IncidentOut)
def acknowledge_incident(incident_id: UUID, admin: AdminUser, service: SafetyServiceDep) -> IncidentOut:
    """La central toma la incidencia; quien reportó recibe un aviso."""
    return IncidentOut.from_domain(service.acknowledge(incident_id, admin.user_id))


@router.post("/incidents/{incident_id}/resolve", response_model=IncidentOut)
def resolve_incident(
    incident_id: UUID, payload: ResolveIncidentIn, admin: AdminUser, service: SafetyServiceDep
) -> IncidentOut:
    """La central cierra la incidencia con una nota; quien reportó recibe un aviso."""
    return IncidentOut.from_domain(service.resolve(incident_id, admin.user_id, payload.note))


# ---------- Detalle (administradores y quien reportó) ----------
@router.get("/incidents/{incident_id}", response_model=IncidentOut)
def get_incident(incident_id: UUID, user: CurrentUser, service: SafetyServiceDep) -> IncidentOut:
    """Detalle de una incidencia."""
    return IncidentOut.from_domain(service.get(incident_id, user.user_id, user.role))
