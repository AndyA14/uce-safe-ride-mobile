from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import (
    AlreadyExists,
    BusinessRuleViolation,
    InvalidValue,
    NotFound,
)
from app.shared.domain.geo import GeoPoint

MAX_FAVOURITES = 10
MAX_CUSTOM_ROUTES = 20


@dataclass(frozen=True)
class FavouriteRoute:
    route_id: UUID
    alias: str | None = None


@dataclass(frozen=True)
class CustomRoute:
    """Trayecto personal del estudiante (p. ej. "Casa → Facultad")."""

    id: UUID
    name: str
    origin: GeoPoint
    destination: GeoPoint


@dataclass(frozen=True)
class RouteUsage:
    route_id: UUID
    trips: int
    last_used_at: datetime


@dataclass(kw_only=True, eq=False)
class RiderProfile(AggregateRoot):
    """Perfil del estudiante como pasajero: preferencias y estadísticas de uso."""

    user_id: UUID
    full_name: str
    phone: str | None = None
    faculty: str | None = None
    favourites: list[FavouriteRoute] = field(default_factory=list)
    custom_routes: list[CustomRoute] = field(default_factory=list)
    usage: dict[UUID, RouteUsage] = field(default_factory=dict)

    def update_contact(self, *, full_name: str | None, phone: str | None, faculty: str | None) -> None:
        if full_name is not None:
            if len(full_name.strip()) < 3:
                raise InvalidValue("El nombre debe tener al menos 3 caracteres")
            self.full_name = full_name.strip()
        if phone is not None:
            self.phone = phone.strip() or None
        if faculty is not None:
            self.faculty = faculty.strip() or None

    # ---- Favoritos ----
    def add_favourite(self, route_id: UUID, alias: str | None) -> FavouriteRoute:
        if any(f.route_id == route_id for f in self.favourites):
            raise AlreadyExists("La ruta ya está en tus favoritos")
        if len(self.favourites) >= MAX_FAVOURITES:
            raise BusinessRuleViolation(f"Puedes tener hasta {MAX_FAVOURITES} rutas favoritas")
        favourite = FavouriteRoute(route_id=route_id, alias=(alias or "").strip() or None)
        self.favourites.append(favourite)
        return favourite

    def remove_favourite(self, route_id: UUID) -> None:
        before = len(self.favourites)
        self.favourites = [f for f in self.favourites if f.route_id != route_id]
        if len(self.favourites) == before:
            raise NotFound("La ruta no está en tus favoritos")

    # ---- Trayectos personales ----
    def add_custom_route(self, name: str, origin: GeoPoint, destination: GeoPoint) -> CustomRoute:
        if len(self.custom_routes) >= MAX_CUSTOM_ROUTES:
            raise BusinessRuleViolation(f"Puedes guardar hasta {MAX_CUSTOM_ROUTES} trayectos")
        route = CustomRoute(id=uuid4(), name=self._route_name(name), origin=origin, destination=destination)
        self.custom_routes.append(route)
        return route

    def update_custom_route(
        self,
        route_id: UUID,
        *,
        name: str | None = None,
        origin: GeoPoint | None = None,
        destination: GeoPoint | None = None,
    ) -> CustomRoute:
        current = self._custom_route(route_id)
        updated = CustomRoute(
            id=current.id,
            name=self._route_name(name) if name is not None else current.name,
            origin=origin or current.origin,
            destination=destination or current.destination,
        )
        self.custom_routes = [updated if r.id == route_id else r for r in self.custom_routes]
        return updated

    def remove_custom_route(self, route_id: UUID) -> None:
        self._custom_route(route_id)
        self.custom_routes = [r for r in self.custom_routes if r.id != route_id]

    # ---- Uso ----
    def register_trip_on(self, route_id: UUID, when: datetime) -> RouteUsage:
        previous = self.usage.get(route_id)
        usage = RouteUsage(route_id=route_id, trips=(previous.trips if previous else 0) + 1, last_used_at=when)
        self.usage[route_id] = usage
        return usage

    def most_used_routes(self, limit: int = 5) -> list[RouteUsage]:
        return sorted(self.usage.values(), key=lambda u: (-u.trips, u.last_used_at))[:limit]

    @staticmethod
    def _route_name(name: str) -> str:
        clean = name.strip()
        if len(clean) < 2:
            raise InvalidValue("El nombre del trayecto es obligatorio")
        return clean

    def _custom_route(self, route_id: UUID) -> CustomRoute:
        for route in self.custom_routes:
            if route.id == route_id:
                return route
        raise NotFound("Trayecto no encontrado")
