"""Endpoints de objetos perdidos y encontrados (prefijo /api/v1/support)."""

from datetime import date, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from app.contexts.support.application.lost_and_found import LostAndFoundService
from app.contexts.support.domain.lost_and_found import (
    DESCRIPTION_RANGE,
    PICKUP_RANGE,
    FoundItem,
    FoundStatus,
    ItemCategory,
    LostItemReport,
    LostStatus,
)
from app.contexts.support.infrastructure.repository import (
    SqlAlchemyFoundItemRepository,
    SqlAlchemyLostItemRepository,
)
from app.shared.api.dependencies import StaffReader, StudentUser, UowDep, require_roles
from app.shared.domain.roles import Role
from app.shared.security.tokens import TokenClaims

router = APIRouter(prefix="/support", tags=["support"])

# Quienes registran objetos encontrados: el conductor del bus y el personal de la central.
Finder = Annotated[TokenClaims, Depends(require_roles(Role.DRIVER, Role.ADMIN, Role.SUPPORT))]


def get_service(uow: UowDep) -> LostAndFoundService:
    """Arma el servicio con la sesión de la petición."""
    return LostAndFoundService(
        SqlAlchemyLostItemRepository(uow.session), SqlAlchemyFoundItemRepository(uow.session), uow
    )


# Atajo para inyectar el servicio.
ServiceDep = Annotated[LostAndFoundService, Depends(get_service)]


class LostItemIn(BaseModel):
    category: ItemCategory
    description: str = Field(min_length=DESCRIPTION_RANGE[0], max_length=DESCRIPTION_RANGE[1])
    lost_on: date
    trip_id: UUID | None = None
    route_id: UUID | None = None


class FoundItemIn(BaseModel):
    category: ItemCategory
    description: str = Field(min_length=DESCRIPTION_RANGE[0], max_length=DESCRIPTION_RANGE[1])
    # Por defecto, hoy.
    found_on: date | None = None
    trip_id: UUID | None = None


class MatchIn(BaseModel):
    found_item_id: UUID
    # Dónde retirarlo: "Oficina de Transporte, edificio administrativo, 08:00 a 16:00".
    pickup_place: str = Field(min_length=PICKUP_RANGE[0], max_length=PICKUP_RANGE[1])


class LostItemOut(BaseModel):
    id: UUID
    student_id: UUID
    category: ItemCategory
    category_label: str
    description: str
    lost_on: date
    trip_id: UUID | None
    route_id: UUID | None
    status: LostStatus
    reported_at: datetime
    found_item_id: UUID | None
    pickup_place: str | None
    closed_at: datetime | None

    @classmethod
    def of(cls, r: LostItemReport) -> "LostItemOut":
        return cls(
            **{name: getattr(r, name) for name in cls.model_fields if name != "category_label"},
            category_label=r.category.label,
        )


class FoundItemOut(BaseModel):
    id: UUID
    category: ItemCategory
    category_label: str
    description: str
    found_on: date
    trip_id: UUID | None
    status: FoundStatus
    registered_by: UUID
    registered_at: datetime
    report_id: UUID | None
    returned_at: datetime | None

    @classmethod
    def of(cls, i: FoundItem) -> "FoundItemOut":
        return cls(
            **{name: getattr(i, name) for name in cls.model_fields if name != "category_label"},
            category_label=i.category.label,
        )


# ---- Estudiante ----
@router.post("/lost-items", response_model=LostItemOut, status_code=status.HTTP_201_CREATED)
def report_lost(payload: LostItemIn, user: StudentUser, service: ServiceDep) -> LostItemOut:
    """Reporta un objeto perdido en el bus (de los últimos 30 días)."""
    report = service.report_lost(
        user.user_id, payload.category, payload.description, payload.lost_on, payload.trip_id, payload.route_id
    )
    return LostItemOut.of(report)


@router.get("/lost-items/me", response_model=list[LostItemOut])
def my_lost_items(user: StudentUser, service: ServiceDep) -> list[LostItemOut]:
    """Mis reportes, el más reciente primero; si apareció, dice dónde retirarlo."""
    return [LostItemOut.of(r) for r in service.my_reports(user.user_id)]


@router.post("/lost-items/{report_id}/cancel", response_model=LostItemOut)
def cancel_lost_item(report_id: UUID, user: StudentUser, service: ServiceDep) -> LostItemOut:
    """Ya no lo busco."""
    return LostItemOut.of(service.cancel(report_id, user.user_id))


# ---- Conductor y central ----
@router.post("/found-items", response_model=FoundItemOut, status_code=status.HTTP_201_CREATED)
def register_found(payload: FoundItemIn, user: Finder, service: ServiceDep) -> FoundItemOut:
    """Registra un objeto encontrado en el bus (conductor o central)."""
    item = service.register_found(
        payload.category, payload.description, payload.found_on, user.user_id, payload.trip_id
    )
    return FoundItemOut.of(item)


@router.get("/found-items", response_model=list[FoundItemOut])
def list_found(
    _: StaffReader,
    service: ServiceDep,
    status_filter: Annotated[FoundStatus | None, Query(alias="status")] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
) -> list[FoundItemOut]:
    """Objetos encontrados; ``status=STORED`` son los que siguen sin dueño."""
    return [FoundItemOut.of(i) for i in service.found_items(status_filter, limit)]


@router.get("/lost-items", response_model=list[LostItemOut])
def list_lost(
    _: StaffReader,
    service: ServiceDep,
    status_filter: Annotated[LostStatus | None, Query(alias="status")] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
) -> list[LostItemOut]:
    """Reportes de objetos perdidos, el más reciente primero."""
    return [LostItemOut.of(r) for r in service.reports(status_filter, limit)]


@router.get("/lost-items/{report_id}/candidates", response_model=list[FoundItemOut])
def candidates(report_id: UUID, _: StaffReader, service: ServiceDep) -> list[FoundItemOut]:
    """Objetos guardados que podrían ser el perdido: misma categoría y hasta 3 días de diferencia."""
    return [FoundItemOut.of(i) for i in service.candidates(report_id)]


@router.post("/lost-items/{report_id}/match", response_model=LostItemOut)
def match(report_id: UUID, payload: MatchIn, _: StaffReader, service: ServiceDep) -> LostItemOut:
    """Une el reporte con el objeto encontrado y avisa al estudiante dónde retirarlo."""
    return LostItemOut.of(service.match(report_id, payload.found_item_id, payload.pickup_place))


@router.post("/lost-items/{report_id}/returned", response_model=LostItemOut)
def returned(report_id: UUID, _: StaffReader, service: ServiceDep) -> LostItemOut:
    """El estudiante retiró su objeto."""
    return LostItemOut.of(service.mark_returned(report_id))


@router.post("/lost-items/{report_id}/close", response_model=LostItemOut)
def close_search(report_id: UUID, _: StaffReader, service: ServiceDep) -> LostItemOut:
    """No apareció: se cierra la búsqueda y se avisa al estudiante."""
    return LostItemOut.of(service.close_search(report_id))
