from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.riders.domain.model import (
    CustomRoute,
    FavouriteRoute,
    RiderProfile,
    RouteUsage,
)
from app.shared.api.schemas import GeoPointSchema


class FavouriteIn(BaseModel):
    route_id: UUID
    alias: str | None = Field(default=None, max_length=60)


class FavouriteOut(BaseModel):
    route_id: UUID
    alias: str | None

    @classmethod
    def from_domain(cls, f: FavouriteRoute) -> "FavouriteOut":
        return cls(route_id=f.route_id, alias=f.alias)


class CustomRouteIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    origin: GeoPointSchema
    destination: GeoPointSchema


class CustomRouteUpdateIn(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    origin: GeoPointSchema | None = None
    destination: GeoPointSchema | None = None


class CustomRouteOut(BaseModel):
    id: UUID
    name: str
    origin: GeoPointSchema
    destination: GeoPointSchema
    distance_km: float

    @classmethod
    def from_domain(cls, r: CustomRoute) -> "CustomRouteOut":
        return cls(
            id=r.id,
            name=r.name,
            origin=GeoPointSchema.from_domain(r.origin),
            destination=GeoPointSchema.from_domain(r.destination),
            distance_km=round(r.origin.distance_to(r.destination) / 1000, 2),
        )


class UsageOut(BaseModel):
    route_id: UUID
    trips: int
    last_used_at: datetime

    @classmethod
    def from_domain(cls, u: RouteUsage) -> "UsageOut":
        return cls(route_id=u.route_id, trips=u.trips, last_used_at=u.last_used_at)


class ProfileUpdateIn(BaseModel):
    full_name: str | None = Field(default=None, min_length=3, max_length=150)
    phone: str | None = Field(default=None, max_length=20)
    faculty: str | None = Field(default=None, max_length=150)


class ProfileOut(BaseModel):
    user_id: UUID
    full_name: str
    phone: str | None
    faculty: str | None
    favourites: list[FavouriteOut]
    custom_routes: list[CustomRouteOut]
    most_used_routes: list[UsageOut]

    @classmethod
    def from_domain(cls, p: RiderProfile) -> "ProfileOut":
        return cls(
            user_id=p.user_id,
            full_name=p.full_name,
            phone=p.phone,
            faculty=p.faculty,
            favourites=[FavouriteOut.from_domain(f) for f in p.favourites],
            custom_routes=[CustomRouteOut.from_domain(r) for r in p.custom_routes],
            most_used_routes=[UsageOut.from_domain(u) for u in p.most_used_routes()],
        )
