"""Endpoints de horarios semanales y suscripciones (prefijo /api/v1/schedules)."""

from datetime import date, time
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from app.contexts.trips.api.dependencies import get_trip_service
from app.contexts.trips.application.schedules import ScheduleService
from app.contexts.trips.application.services import TripService
from app.contexts.trips.domain.schedules import GENERATION_DAYS, ScheduleSubscription, WeeklySchedule
from app.contexts.trips.infrastructure.adapters import TransitRouteCatalog
from app.contexts.trips.infrastructure.schedule_repository import (
    SqlAlchemyScheduleRunRepository,
    SqlAlchemyScheduleSubscriptionRepository,
    SqlAlchemyWeeklyScheduleRepository,
)
from app.shared.api.dependencies import AdminUser, CurrentUser, StudentUser, UowDep
from app.shared.domain.roles import Role

router = APIRouter(prefix="/schedules", tags=["schedules"])


def get_schedule_service(uow: UowDep, trips: Annotated[TripService, Depends(get_trip_service)]) -> ScheduleService:
    """Arma el servicio de horarios con la sesión de la petición."""
    session = uow.session
    return ScheduleService(
        SqlAlchemyWeeklyScheduleRepository(session),
        SqlAlchemyScheduleRunRepository(session),
        SqlAlchemyScheduleSubscriptionRepository(session),
        trips,
        TransitRouteCatalog(session),
        uow,
    )


def get_route_names(uow: UowDep) -> TransitRouteCatalog:
    return TransitRouteCatalog(uow.session)


# Atajos para inyectar el servicio y los nombres de las rutas.
ScheduleServiceDep = Annotated[ScheduleService, Depends(get_schedule_service)]
RoutesDep = Annotated[TransitRouteCatalog, Depends(get_route_names)]


class ScheduleIn(BaseModel):
    route_id: UUID
    driver_id: UUID
    vehicle_id: UUID
    # 0 = lunes ... 6 = domingo.
    weekdays: list[int] = Field(min_length=1, max_length=7)
    # Hora local de salida, por ejemplo "06:40".
    departure_time: time
    capacity: int | None = Field(default=None, ge=1)


class ScheduleOut(BaseModel):
    id: UUID
    route_id: UUID
    route_name: str | None
    driver_id: UUID
    vehicle_id: UUID
    weekdays: list[int]
    # "Lun, Mié, Vie".
    days_label: str
    departure_time: str
    capacity: int | None
    active: bool
    subscribers: int


class SubscriptionIn(BaseModel):
    # Parada donde sube (opcional).
    stop_id: UUID | None = None


class SubscriptionOut(BaseModel):
    schedule: ScheduleOut
    stop_id: UUID | None


class SkippedOut(BaseModel):
    schedule_id: UUID
    day: date
    reason: str


class GenerationOut(BaseModel):
    created: int
    skipped: list[SkippedOut]


def _out(s: WeeklySchedule, routes: TransitRouteCatalog, counts: dict[UUID, int]) -> ScheduleOut:
    return ScheduleOut(
        id=s.id,
        route_id=s.route_id,
        route_name=routes.name_of(s.route_id),
        driver_id=s.driver_id,
        vehicle_id=s.vehicle_id,
        weekdays=sorted(s.weekdays),
        days_label=s.days_label,
        departure_time=s.departure_time.strftime("%H:%M"),
        capacity=s.capacity,
        active=s.active,
        subscribers=counts.get(s.id, 0),
    )


@router.post("", response_model=ScheduleOut, status_code=status.HTTP_201_CREATED)
def create_schedule(
    payload: ScheduleIn, admin: AdminUser, service: ScheduleServiceDep, routes: RoutesDep
) -> ScheduleOut:
    """Crea una salida que se repite cada semana."""
    schedule = service.create(
        payload.route_id,
        payload.driver_id,
        payload.vehicle_id,
        set(payload.weekdays),
        payload.departure_time,
        payload.capacity,
        admin.user_id,
    )
    return _out(schedule, routes, {})


@router.get("", response_model=list[ScheduleOut])
def list_schedules(
    user: CurrentUser,
    service: ScheduleServiceDep,
    routes: RoutesDep,
    route_id: UUID | None = None,
    include_inactive: bool = False,
) -> list[ScheduleOut]:
    """Horarios activos (el personal puede pedir también los desactivados)."""
    staff = user.role in (Role.ADMIN, Role.SUPPORT)
    counts = service.subscriber_counts()
    schedules = service.schedules(active_only=not (staff and include_inactive), route_id=route_id)
    return [_out(s, routes, counts) for s in schedules]


@router.get("/me", response_model=list[SubscriptionOut])
def my_subscriptions(user: StudentUser, service: ScheduleServiceDep, routes: RoutesDep) -> list[SubscriptionOut]:
    """Horarios a los que estoy suscrito."""
    counts = service.subscriber_counts()
    return [
        SubscriptionOut(schedule=_out(schedule, routes, counts), stop_id=sub.stop_id)
        for sub, schedule in service.my_subscriptions(user.user_id)
    ]


@router.post("/generate", response_model=GenerationOut)
def generate(
    _: AdminUser, service: ScheduleServiceDep, days: Annotated[int, Query(ge=1, le=14)] = GENERATION_DAYS
) -> GenerationOut:
    """Crea ya los viajes de los próximos días (el proceso automático lo hace cada hora)."""
    result = service.generate(days)
    return GenerationOut(
        created=len(result.created),
        skipped=[SkippedOut(schedule_id=s, day=d, reason=r) for s, d, r in result.skipped],
    )


@router.post("/{schedule_id}/deactivate", response_model=ScheduleOut)
def deactivate(schedule_id: UUID, _: AdminUser, service: ScheduleServiceDep, routes: RoutesDep) -> ScheduleOut:
    """Deja de crear viajes nuevos con este horario."""
    return _out(service.deactivate(schedule_id), routes, service.subscriber_counts())


@router.put("/{schedule_id}/subscription", response_model=SubscriptionOut)
def subscribe(
    schedule_id: UUID, payload: SubscriptionIn, user: StudentUser, service: ScheduleServiceDep, routes: RoutesDep
) -> SubscriptionOut:
    """Me suscribo: mi asiento se reserva solo 2 horas antes de cada salida."""
    sub: ScheduleSubscription = service.subscribe(schedule_id, user.user_id, payload.stop_id)
    return SubscriptionOut(
        schedule=_out(service.get(schedule_id), routes, service.subscriber_counts()), stop_id=sub.stop_id
    )


@router.delete("/{schedule_id}/subscription", status_code=status.HTTP_204_NO_CONTENT)
def unsubscribe(schedule_id: UUID, user: StudentUser, service: ScheduleServiceDep) -> None:
    """Dejo de suscribirme (las reservas ya hechas siguen en pie)."""
    service.unsubscribe(schedule_id, user.user_id)
