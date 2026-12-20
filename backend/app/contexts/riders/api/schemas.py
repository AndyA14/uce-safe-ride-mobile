from datetime import datetime, time
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.riders.domain.model import (
    CustomRoute,
    FavouriteRoute,
    RiderProfile,
    RouteUsage,
)
from app.contexts.riders.domain.reminders import DEFAULT_LEAD_MINUTES, Direction, TripReminder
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


class ReminderIn(BaseModel):
    """Nuevo recordatorio de viaje (pantalla "Programar recordatorio")."""

    route_id: UUID
    stop_id: UUID
    direction: Direction
    # Hora local (Ecuador) del bus, por ejemplo "07:25".
    at: time
    repeat_weekly: bool = True
    # 0 = lunes ... 6 = domingo. Por defecto, lunes a viernes.
    weekdays: set[int] | None = None
    lead_minutes: int = Field(default=DEFAULT_LEAD_MINUTES, ge=5, le=60)


class ReminderUpdateIn(BaseModel):
    """Cambios a un recordatorio (solo los campos enviados)."""

    direction: Direction | None = None
    at: time | None = None
    repeat_weekly: bool | None = None
    weekdays: set[int] | None = None
    lead_minutes: int | None = Field(default=None, ge=5, le=60)
    # false apaga el recordatorio sin borrarlo.
    active: bool | None = None


class ReminderOut(BaseModel):
    id: UUID
    route_id: UUID
    route_name: str
    stop_id: UUID
    stop_name: str
    direction: Direction
    at: str
    repeat_weekly: bool
    weekdays: list[int]
    lead_minutes: int
    active: bool
    # Texto listo para la tarjeta: "Lunes a viernes · aviso 10 min antes".
    summary: str

    @classmethod
    def build(cls, r: TripReminder, names: tuple[str, str]) -> "ReminderOut":
        return cls(
            id=r.id,
            route_id=r.route_id,
            route_name=names[0],
            stop_id=r.stop_id,
            stop_name=names[1],
            direction=r.direction,
            at=r.at.strftime("%H:%M"),
            repeat_weekly=r.repeat_weekly,
            weekdays=sorted(r.weekdays),
            lead_minutes=r.lead_minutes,
            active=r.active,
            summary=f"{_days_label(r)} · aviso {r.lead_minutes} min antes",
        )


# Nombre corto de cada día para el resumen.
_DAY_NAMES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def _days_label(r: TripReminder) -> str:
    """ "Lunes a viernes", "Todos los días", "Lunes, miércoles" o "Una sola vez"."""
    if not r.repeat_weekly:
        return "Una sola vez"
    days = sorted(r.weekdays)
    if days == list(range(7)):
        return "Todos los días"
    if days == list(range(days[0], days[-1] + 1)) and len(days) > 2:
        return f"{_DAY_NAMES[days[0]].capitalize()} a {_DAY_NAMES[days[-1]]}"
    return ", ".join(_DAY_NAMES[d] for d in days).capitalize()
