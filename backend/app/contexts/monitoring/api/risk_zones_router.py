"""Endpoints de zonas de riesgo (prefijo /api/v1/risk-zones)."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field

from app.contexts.monitoring.application.risk_zones import RiskZoneService
from app.contexts.monitoring.domain.risk_zones import (
    MAX_DESCRIPTION_LENGTH,
    MAX_NAME_LENGTH,
    MAX_RADIUS_M,
    MIN_RADIUS_M,
    RiskLevel,
    RiskZone,
)
from app.contexts.monitoring.infrastructure.repository import SqlAlchemyRiskZoneRepository
from app.shared.api.dependencies import AdminUser, UowDep, require_roles
from app.shared.api.schemas import GeoPointSchema
from app.shared.domain.roles import Role
from app.shared.security.tokens import TokenClaims

router = APIRouter(prefix="/risk-zones", tags=["monitoring"])

# Ven las zonas la central, soporte y los conductores (para el mapa); los estudiantes no.
ZoneReader = Annotated[TokenClaims, Depends(require_roles(Role.ADMIN, Role.SUPPORT, Role.DRIVER))]


def get_risk_zone_service(uow: UowDep) -> RiskZoneService:
    """Arma el servicio de zonas con la sesión de la petición."""
    return RiskZoneService(SqlAlchemyRiskZoneRepository(uow.session), uow)


# Atajo para inyectar el servicio de zonas.
RiskZoneServiceDep = Annotated[RiskZoneService, Depends(get_risk_zone_service)]


class RiskZoneIn(BaseModel):
    name: str = Field(min_length=1, max_length=MAX_NAME_LENGTH)
    center: GeoPointSchema
    radius_m: int = Field(ge=MIN_RADIUS_M, le=MAX_RADIUS_M)
    level: RiskLevel
    description: str | None = Field(default=None, max_length=MAX_DESCRIPTION_LENGTH)


class RiskZoneUpdateIn(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=MAX_NAME_LENGTH)
    center: GeoPointSchema | None = None
    radius_m: int | None = Field(default=None, ge=MIN_RADIUS_M, le=MAX_RADIUS_M)
    level: RiskLevel | None = None
    description: str | None = Field(default=None, max_length=MAX_DESCRIPTION_LENGTH)


class RiskZoneStatusIn(BaseModel):
    active: bool


class RiskZoneOut(BaseModel):
    id: UUID
    name: str
    description: str | None
    center: GeoPointSchema
    radius_m: int
    level: RiskLevel
    # "Riesgo alto".
    level_label: str
    active: bool
    created_at: datetime

    @classmethod
    def from_domain(cls, z: RiskZone) -> "RiskZoneOut":
        return cls(
            id=z.id,
            name=z.name,
            description=z.description,
            center=GeoPointSchema.from_domain(z.center),
            radius_m=z.radius_m,
            level=z.level,
            level_label=f"Riesgo {z.level.label}",
            active=z.active,
            created_at=z.created_at,
        )


@router.get("", response_model=list[RiskZoneOut])
def list_zones(_: ZoneReader, service: RiskZoneServiceDep, include_inactive: bool = False) -> list[RiskZoneOut]:
    """Zonas para pintar en el mapa (por defecto solo las activas)."""
    return [RiskZoneOut.from_domain(z) for z in service.zones(include_inactive)]


@router.post("", response_model=RiskZoneOut, status_code=status.HTTP_201_CREATED)
def draw_zone(payload: RiskZoneIn, admin: AdminUser, service: RiskZoneServiceDep) -> RiskZoneOut:
    """Dibuja una zona: los buses en viaje que entren abren la alerta RISK_ZONE."""
    zone = service.draw(
        admin.user_id,
        payload.name,
        payload.center.to_domain(),
        payload.radius_m,
        payload.level,
        payload.description,
    )
    return RiskZoneOut.from_domain(zone)


@router.get("/{zone_id}", response_model=RiskZoneOut)
def get_zone(zone_id: UUID, _: ZoneReader, service: RiskZoneServiceDep) -> RiskZoneOut:
    return RiskZoneOut.from_domain(service.get(zone_id))


@router.patch("/{zone_id}", response_model=RiskZoneOut)
def update_zone(zone_id: UUID, payload: RiskZoneUpdateIn, _: AdminUser, service: RiskZoneServiceDep) -> RiskZoneOut:
    zone = service.change(
        zone_id,
        name=payload.name,
        center=payload.center.to_domain() if payload.center else None,
        radius_m=payload.radius_m,
        level=payload.level,
        description=payload.description,
    )
    return RiskZoneOut.from_domain(zone)


@router.put("/{zone_id}/status", response_model=RiskZoneOut)
def set_zone_status(zone_id: UUID, payload: RiskZoneStatusIn, _: AdminUser, service: RiskZoneServiceDep) -> RiskZoneOut:
    """Activa o desactiva la zona (409 si ya estaba así)."""
    return RiskZoneOut.from_domain(service.set_active(zone_id, payload.active))
