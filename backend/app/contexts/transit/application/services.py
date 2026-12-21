from dataclasses import dataclass
from uuid import UUID

from app.contexts.transit.domain.model import Route, Stop
from app.contexts.transit.domain.repository import RouteRepository, StopRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import BusinessRuleViolation, NotFound
from app.shared.domain.geo import GeoPoint

# Radio por defecto y máximo de "Paradas cercanas", en metros.
DEFAULT_NEARBY_RADIUS_M = 800
MAX_NEARBY_RADIUS_M = 3000
# Paso promedio al caminar (unos 4,8 km/h), para estimar los minutos hasta la parada.
WALKING_METERS_PER_MINUTE = 80


@dataclass(frozen=True)
class NearbyStop:
    """Parada cerca de una ubicación, con las rutas activas que pasan por ella."""

    stop: Stop
    distance_m: int
    walk_minutes: int
    # (id, nombre) de cada ruta activa que para ahí.
    routes: list[tuple[UUID, str]]


@dataclass(frozen=True)
class RouteDetail:
    route: Route
    stops: list[Stop]


class TransitService:
    def __init__(self, stops: StopRepository, routes: RouteRepository, uow: UnitOfWork) -> None:
        self._stops = stops
        self._routes = routes
        self._uow = uow

    # ---- Paradas ----
    def create_stop(self, name: str, location: GeoPoint, reference: str | None) -> Stop:
        stop = Stop(name=name, location=location, reference=reference)
        self._stops.save(stop)
        self._uow.commit()
        return stop

    def update_stop(
        self,
        stop_id: UUID,
        name: str | None = None,
        location: GeoPoint | None = None,
        reference: str | None = None,
    ) -> Stop:
        stop = self.get_stop(stop_id)
        stop.update(name=name, location=location, reference=reference)
        self._stops.save(stop)
        self._uow.commit()
        return stop

    def deactivate_stop(self, stop_id: UUID) -> None:
        stop = self.get_stop(stop_id)
        in_use = [r.name for r in self._routes.list() if r.has_stop(stop_id)]
        if in_use:
            raise BusinessRuleViolation("La parada se usa en rutas activas: " + ", ".join(sorted(in_use)))
        stop.deactivate()
        self._stops.save(stop)
        self._uow.commit()

    def get_stop(self, stop_id: UUID) -> Stop:
        stop = self._stops.get(stop_id)
        if stop is None:
            raise NotFound("Parada no encontrada")
        return stop

    def list_stops(self, include_inactive: bool = False) -> list[Stop]:
        return self._stops.list(include_inactive)

    def nearby_stops(
        self, point: GeoPoint, radius_m: int = DEFAULT_NEARBY_RADIUS_M, limit: int = 10
    ) -> list[NearbyStop]:
        """Paradas activas dentro del radio, de la más cercana a la más lejana.

        Solo se muestran las paradas por donde pasa al menos una ruta activa: una parada sin
        rutas no le sirve al estudiante.
        """
        radius_m = max(50, min(radius_m, MAX_NEARBY_RADIUS_M))
        routes_by_stop: dict[UUID, list[tuple[UUID, str]]] = {}
        for route in self._routes.list(include_inactive=False):
            for stop_id in route.stop_ids:
                routes_by_stop.setdefault(stop_id, []).append((route.id, route.name))
        found = []
        for stop in self._stops.list(include_inactive=False):
            routes = routes_by_stop.get(stop.id)
            if not routes:
                continue
            distance = point.distance_to(stop.location)
            if distance <= radius_m:
                found.append(
                    NearbyStop(
                        stop=stop,
                        distance_m=round(distance),
                        walk_minutes=max(1, -(-round(distance) // WALKING_METERS_PER_MINUTE)),
                        routes=sorted(routes, key=lambda r: r[1]),
                    )
                )
        return sorted(found, key=lambda n: n.distance_m)[:limit]

    # ---- Rutas ----
    def create_route(
        self,
        name: str,
        origin: str,
        destination: str,
        stop_ids: list[UUID],
        description: str | None = None,
        polyline: str | None = None,
    ) -> RouteDetail:
        route = Route(
            name=name,
            origin=origin,
            destination=destination,
            description=description,
            polyline=polyline,
        )
        self._assign_stops(route, stop_ids)
        self._routes.save(route)
        self._uow.commit()
        return self._detail(route)

    def update_route(self, route_id: UUID, stop_ids: list[UUID] | None = None, **changes) -> RouteDetail:
        route = self._get_route(route_id)
        route.update(**changes)
        if stop_ids is not None:
            self._assign_stops(route, stop_ids)
        self._routes.save(route)
        self._uow.commit()
        return self._detail(route)

    def set_route_active(self, route_id: UUID, active: bool) -> RouteDetail:
        route = self._get_route(route_id)
        if active:
            # Mientras la ruta estuvo inactiva se pudieron desactivar sus paradas
            # (deactivate_stop solo revisa rutas activas): no se reactiva con ellas.
            stops = self._stops.get_many(route.stop_ids)
            inactive = [stops[sid].name for sid in route.stop_ids if sid in stops and not stops[sid].active]
            if inactive:
                raise BusinessRuleViolation(
                    "No se puede activar la ruta: tiene paradas inactivas: " + ", ".join(inactive)
                )
            route.activate()
        else:
            route.deactivate()
        self._routes.save(route)
        self._uow.commit()
        return self._detail(route)

    def get_route(self, route_id: UUID) -> RouteDetail:
        return self._detail(self._get_route(route_id))

    def list_routes(self, include_inactive: bool = False) -> list[RouteDetail]:
        routes = self._routes.list(include_inactive)
        all_ids = list({sid for r in routes for sid in r.stop_ids})
        stops = self._stops.get_many(all_ids)
        return [RouteDetail(r, [stops[sid] for sid in r.stop_ids if sid in stops]) for r in routes]

    def _assign_stops(self, route: Route, stop_ids: list[UUID]) -> None:
        found = self._stops.get_many(stop_ids)
        missing = [str(sid) for sid in stop_ids if sid not in found or not found[sid].active]
        if missing:
            raise NotFound("Paradas inexistentes o inactivas: " + ", ".join(missing))
        route.define_stops(stop_ids)

    def _get_route(self, route_id: UUID) -> Route:
        route = self._routes.get(route_id)
        if route is None:
            raise NotFound("Ruta no encontrada")
        return route

    def _detail(self, route: Route) -> RouteDetail:
        stops = self._stops.get_many(route.stop_ids)
        return RouteDetail(route, [stops[sid] for sid in route.stop_ids if sid in stops])
