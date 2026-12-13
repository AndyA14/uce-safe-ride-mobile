from uuid import UUID

from fastapi import APIRouter, status

from app.contexts.transit.api.dependencies import TransitServiceDep
from app.contexts.transit.api.schemas import (
    RouteIn,
    RouteOut,
    RouteStatusIn,
    RouteUpdateIn,
    StopIn,
    StopOut,
    StopUpdateIn,
)
from app.shared.api.dependencies import AdminUser, CurrentUser

stops_router = APIRouter(prefix="/stops", tags=["transit"])
routes_router = APIRouter(prefix="/routes", tags=["transit"])


@stops_router.get("", response_model=list[StopOut])
def list_stops(_: CurrentUser, service: TransitServiceDep, include_inactive: bool = False):
    return [StopOut.from_domain(s) for s in service.list_stops(include_inactive)]


@stops_router.post("", response_model=StopOut, status_code=status.HTTP_201_CREATED)
def create_stop(payload: StopIn, _: AdminUser, service: TransitServiceDep) -> StopOut:
    stop = service.create_stop(payload.name, payload.location.to_domain(), payload.reference)
    return StopOut.from_domain(stop)


@stops_router.get("/{stop_id}", response_model=StopOut)
def get_stop(stop_id: UUID, _: CurrentUser, service: TransitServiceDep) -> StopOut:
    return StopOut.from_domain(service.get_stop(stop_id))


@stops_router.patch("/{stop_id}", response_model=StopOut)
def update_stop(stop_id: UUID, payload: StopUpdateIn, _: AdminUser, service: TransitServiceDep) -> StopOut:
    stop = service.update_stop(
        stop_id,
        name=payload.name,
        location=payload.location.to_domain() if payload.location else None,
        reference=payload.reference,
    )
    return StopOut.from_domain(stop)


@stops_router.delete("/{stop_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_stop(stop_id: UUID, _: AdminUser, service: TransitServiceDep) -> None:
    service.deactivate_stop(stop_id)


@routes_router.get("", response_model=list[RouteOut])
def list_routes(_: CurrentUser, service: TransitServiceDep, include_inactive: bool = False):
    return [RouteOut.from_detail(d) for d in service.list_routes(include_inactive)]


@routes_router.post("", response_model=RouteOut, status_code=status.HTTP_201_CREATED)
def create_route(payload: RouteIn, _: AdminUser, service: TransitServiceDep) -> RouteOut:
    detail = service.create_route(**payload.model_dump())
    return RouteOut.from_detail(detail)


@routes_router.get("/{route_id}", response_model=RouteOut)
def get_route(route_id: UUID, _: CurrentUser, service: TransitServiceDep) -> RouteOut:
    return RouteOut.from_detail(service.get_route(route_id))


@routes_router.patch("/{route_id}", response_model=RouteOut)
def update_route(route_id: UUID, payload: RouteUpdateIn, _: AdminUser, service: TransitServiceDep) -> RouteOut:
    changes = payload.model_dump(exclude_unset=True)
    return RouteOut.from_detail(service.update_route(route_id, **changes))


@routes_router.patch("/{route_id}/status", response_model=RouteOut)
def set_route_status(route_id: UUID, payload: RouteStatusIn, _: AdminUser, service: TransitServiceDep) -> RouteOut:
    return RouteOut.from_detail(service.set_route_active(route_id, payload.active))
