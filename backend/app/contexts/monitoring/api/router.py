"""Endpoints de las alertas automáticas (prefijo /api/v1/monitoring). Solo administradores."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.contexts.monitoring.api.dependencies import AlertServiceDep
from app.contexts.monitoring.api.schemas import AlertOut, ResolveAlertIn
from app.contexts.monitoring.domain.model import AlertKind, AlertStatus
from app.contexts.monitoring.domain.repository import AlertFilter
from app.shared.api.dependencies import AdminUser, StaffReader

router = APIRouter(prefix="/monitoring", tags=["monitoring"])


@router.get("/alerts", response_model=list[AlertOut])
def list_alerts(
    _: StaffReader,
    service: AlertServiceDep,
    status: AlertStatus | None = None,
    kind: AlertKind | None = None,
    vehicle_id: UUID | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[AlertOut]:
    """Alertas de la más reciente a la más antigua. ``status=OPEN`` es la pestaña "Abiertas"."""
    alerts, plates = service.list(
        AlertFilter(status=status, kind=kind, vehicle_id=vehicle_id, limit=limit, offset=offset)
    )
    return [AlertOut.from_domain(a, plates) for a in alerts]


@router.get("/alerts/{alert_id}", response_model=AlertOut)
def get_alert(alert_id: UUID, _: StaffReader, service: AlertServiceDep) -> AlertOut:
    return AlertOut.from_domain(*service.get(alert_id))


@router.post("/alerts/{alert_id}/resolve", response_model=AlertOut)
def resolve_alert(alert_id: UUID, payload: ResolveAlertIn, admin: AdminUser, service: AlertServiceDep) -> AlertOut:
    """La central cierra la alerta (por ejemplo, después de llamar al conductor). 409 si ya estaba resuelta."""
    return AlertOut.from_domain(*service.resolve(admin.user_id, alert_id, payload.note))
