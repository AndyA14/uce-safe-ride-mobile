"""Sección "Para ti" de la pantalla de inicio del estudiante.

Junta en una sola lista las próximas salidas que más le pueden servir, cada una con el
motivo por el que se sugiere:

1. **Tu ruta favorita** (con su apodo, si le puso uno).
2. **Viajas seguido en esta ruta** (dos viajes o más).
3. **Pasa cerca de ti**, si el teléfono manda su ubicación: rutas con una parada a pocos
   minutos caminando.

De cada ruta se muestra solo la próxima salida con asientos libres en las próximas 12 horas,
ordenadas de la más próxima a la más lejana.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID

from app.contexts.riders.application.services import RiderService
from app.shared.domain.geo import GeoPoint

# Cuántas horas hacia adelante se buscan salidas.
HOURS_AHEAD = 12
# Viajes en una ruta para considerarla "frecuente".
FREQUENT_TRIPS = 2
# Radio para "pasa cerca de ti", en metros.
NEAR_RADIUS_M = 800
# Tarjetas como máximo.
MAX_SUGGESTIONS = 5


@dataclass(frozen=True)
class Departure:
    """Próxima salida de una ruta con asientos libres."""

    trip_id: UUID
    route_id: UUID
    route_name: str
    departure: datetime
    available_seats: int


@dataclass(frozen=True)
class NearbyRoute:
    route_id: UUID
    stop_id: UUID
    stop_name: str
    walk_minutes: int


class UpcomingDepartures(Protocol):
    def next_with_seats(self, route_ids: list[UUID], hours_ahead: int) -> dict[UUID, Departure]:
        """Próxima salida con asientos libres de cada ruta (las que no tienen, no aparecen)."""
        ...


class RoutesNearby(Protocol):
    def near(self, point: GeoPoint, radius_m: int) -> list[NearbyRoute]:
        """Rutas con una parada dentro del radio (la parada más cercana de cada una)."""
        ...


@dataclass(frozen=True)
class Suggestion:
    departure: Departure
    # FAVOURITE, FREQUENT o NEARBY.
    reason: str
    # "Tu ruta favorita «Casa»", "Viajas seguido en esta ruta (6 viajes)", "Pasa por La Y, a 4 min de ti".
    reason_text: str
    # Parada sugerida (la cercana, si la sugerencia es por ubicación).
    stop_id: UUID | None = None


class ForYouService:
    def __init__(self, riders: RiderService, departures: UpcomingDepartures, nearby: RoutesNearby) -> None:
        self._riders = riders
        self._departures = departures
        self._nearby = nearby

    def suggestions(self, student_id: UUID, location: GeoPoint | None = None) -> list[Suggestion]:
        profile = self._riders.profile(student_id)
        # Motivo de cada ruta; el primero que aplica gana (favorita > frecuente > cercana).
        reasons: dict[UUID, tuple[str, str, UUID | None]] = {}
        for fav in profile.favourites:
            text = f"Tu ruta favorita «{fav.alias}»" if fav.alias else "Tu ruta favorita"
            reasons.setdefault(fav.route_id, ("FAVOURITE", text, None))
        for usage in profile.most_used_routes(limit=10):
            if usage.trips >= FREQUENT_TRIPS:
                text = f"Viajas seguido en esta ruta ({usage.trips} viajes)"
                reasons.setdefault(usage.route_id, ("FREQUENT", text, None))
        if location is not None:
            for near in self._nearby.near(location, NEAR_RADIUS_M):
                text = f"Pasa por {near.stop_name}, a {near.walk_minutes} min de ti"
                reasons.setdefault(near.route_id, ("NEARBY", text, near.stop_id))
        if not reasons:
            return []
        departures = self._departures.next_with_seats(list(reasons), HOURS_AHEAD)
        cards = [
            Suggestion(departure=departures[route_id], reason=r, reason_text=t, stop_id=stop)
            for route_id, (r, t, stop) in reasons.items()
            if route_id in departures
        ]
        return sorted(cards, key=lambda c: c.departure.departure)[:MAX_SUGGESTIONS]
