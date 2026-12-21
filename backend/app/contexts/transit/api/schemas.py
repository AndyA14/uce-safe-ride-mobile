from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.transit.application.services import RouteDetail
from app.contexts.transit.domain.model import Stop
from app.shared.api.schemas import GeoPointSchema


class StopIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    location: GeoPointSchema
    reference: str | None = Field(default=None, max_length=255)


class StopUpdateIn(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    location: GeoPointSchema | None = None
    reference: str | None = Field(default=None, max_length=255)


class StopOut(BaseModel):
    id: UUID
    name: str
    location: GeoPointSchema
    reference: str | None
    active: bool

    @classmethod
    def from_domain(cls, stop: Stop) -> "StopOut":
        return cls(
            id=stop.id,
            name=stop.name,
            location=GeoPointSchema.from_domain(stop.location),
            reference=stop.reference,
            active=stop.active,
        )


class RouteIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    origin: str = Field(min_length=2, max_length=120)
    destination: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    polyline: str | None = None
    stop_ids: list[UUID] = Field(default_factory=list, description="Paradas en orden de recorrido")


class RouteUpdateIn(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    origin: str | None = Field(default=None, min_length=2, max_length=120)
    destination: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    polyline: str | None = None
    stop_ids: list[UUID] | None = None


class RouteStatusIn(BaseModel):
    active: bool


class RouteOut(BaseModel):
    id: UUID
    name: str
    origin: str
    destination: str
    description: str | None
    polyline: str | None
    active: bool
    operable: bool
    stops: list[StopOut]

    @classmethod
    def from_detail(cls, detail: RouteDetail) -> "RouteOut":
        route = detail.route
        return cls(
            id=route.id,
            name=route.name,
            origin=route.origin,
            destination=route.destination,
            description=route.description,
            polyline=route.polyline,
            active=route.active,
            operable=route.is_operable,
            stops=[StopOut.from_domain(s) for s in detail.stops],
        )


class RouteRefOut(BaseModel):
    id: UUID
    name: str


class NearbyStopOut(BaseModel):
    """Parada cercana: distancia, minutos caminando y rutas que pasan por ella."""

    stop: StopOut
    distance_m: int
    walk_minutes: int
    routes: list[RouteRefOut]
