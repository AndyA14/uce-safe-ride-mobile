"""Eventos de dominio del contexto de rastreo."""

from dataclasses import dataclass
from uuid import UUID

from app.shared.domain.domain_event import DomainEvent
from app.shared.domain.geo import GeoPoint


@dataclass(frozen=True, kw_only=True)
class PositionRecorded(DomainEvent):
    """Se guardó una posición GPS de un bus que está haciendo un viaje.

    Solo se publica si la posición pertenece a un viaje (las lecturas sueltas de un sensor
    sin viaje en curso no interesan a nadie más).
    """

    # Viaje, ruta y bus de la posición.
    trip_id: UUID
    route_id: UUID
    vehicle_id: UUID
    # Dónde estaba el bus y a qué velocidad iba (km/h, puede faltar).
    location: GeoPoint
    speed_kmh: float | None = None
    # Batería del equipo que envió la posición (0 a 100), si la informó.
    battery_pct: int | None = None


@dataclass(frozen=True, kw_only=True)
class BusApproachingStop(DomainEvent):
    """El bus está a pocos minutos de la parada donde espera un estudiante."""

    trip_id: UUID
    route_id: UUID
    # Estudiante con reserva que espera en la parada.
    student_id: UUID
    stop_id: UUID
    # Tiempo estimado de llegada, en segundos.
    eta_seconds: int
