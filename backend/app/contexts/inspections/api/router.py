"""Endpoints del chequeo previo (prefijo /api/v1/inspections)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, status

from app.contexts.inspections.api.dependencies import PreTripCheckServiceDep
from app.contexts.inspections.api.schemas import PreTripCheckIn, PreTripCheckOut, PreTripCheckStatusOut
from app.contexts.inspections.domain.model import CheckResult
from app.contexts.inspections.domain.repository import CheckFilter
from app.shared.api.dependencies import CurrentUser, DriverUser, StaffReader

router = APIRouter(prefix="/inspections", tags=["inspections"])


@router.get("/trips/{trip_id}", response_model=PreTripCheckStatusOut)
def pre_trip_check_status(trip_id: UUID, user: CurrentUser, service: PreTripCheckServiceDep) -> PreTripCheckStatusOut:
    """Estado del chequeo del viaje: sensores en este momento y el último chequeo (conductor asignado o admin)."""
    sensors, latest = service.preview(user, trip_id)
    return PreTripCheckStatusOut.build(trip_id, sensors, latest)


@router.post("/trips/{trip_id}", response_model=PreTripCheckOut, status_code=status.HTTP_201_CREATED)
def perform_pre_trip_check(
    trip_id: UUID, payload: PreTripCheckIn, driver: DriverUser, service: PreTripCheckServiceDep
) -> PreTripCheckOut:
    """El conductor confirma la revisión visual. Con una falla queda rechazado y se avisa a la central.

    Se puede repetir (por ejemplo, después de cambiar una luz): cuenta el último.
    """
    return PreTripCheckOut.from_domain(service.perform(driver, trip_id, payload.failed_items(), payload.note))


@router.get("", response_model=list[PreTripCheckOut])
def list_pre_trip_checks(
    _: StaffReader,
    service: PreTripCheckServiceDep,
    vehicle_id: UUID | None = None,
    result: CheckResult | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[PreTripCheckOut]:
    """Historial de chequeos, del más reciente al más antiguo (``result=REJECTED`` para ver las fallas)."""
    checks = service.history(CheckFilter(vehicle_id=vehicle_id, result=result, limit=limit, offset=offset))
    return [PreTripCheckOut.from_domain(c) for c in checks]
