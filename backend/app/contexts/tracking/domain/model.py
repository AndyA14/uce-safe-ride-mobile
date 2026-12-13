from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from app.shared.domain.entity import Entity
from app.shared.domain.errors import InvalidValue
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import as_utc, utc_now

MAX_SPEED_KMH = 160
MAX_CLOCK_SKEW = timedelta(minutes=2)
MAX_REPORT_AGE = timedelta(hours=24)


class PositionSource(StrEnum):
    DRIVER_APP = "DRIVER_APP"
    DEVICE = "DEVICE"


@dataclass(kw_only=True, eq=False)
class PositionReport(Entity):
    """Lectura de ubicación de un vehículo (GPS del celular del conductor o sensor IoT)."""

    vehicle_id: UUID
    trip_id: UUID | None
    location: GeoPoint
    recorded_at: datetime
    source: PositionSource
    speed_kmh: float | None = None
    heading: float | None = None
    received_at: datetime = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        if self.speed_kmh is not None and not 0 <= self.speed_kmh <= MAX_SPEED_KMH:
            raise InvalidValue(f"Velocidad fuera de rango (0-{MAX_SPEED_KMH} km/h)")
        if self.heading is not None and not 0 <= self.heading < 360:
            raise InvalidValue("El rumbo debe estar entre 0 y 359 grados")
        if self.recorded_at.tzinfo is None:
            raise InvalidValue("La hora de la lectura debe incluir zona horaria")
        # Se guarda en UTC: SQLite descarta el offset y la hora se leería desplazada.
        self.recorded_at = as_utc(self.recorded_at)
        if self.recorded_at > self.received_at + MAX_CLOCK_SKEW:
            raise InvalidValue("La hora de la lectura está en el futuro")
        if self.recorded_at < self.received_at - MAX_REPORT_AGE:
            raise InvalidValue("La lectura es demasiado antigua")


@dataclass(frozen=True)
class Eta:
    distance_m: float
    seconds: int
    assumed_speed_kmh: float


class EtaEstimator:
    """Servicio de dominio: estimación simple de llegada.

    Usa la distancia en línea recta corregida por un factor urbano y la velocidad
    reportada; si el bus está detenido o no hay velocidad, usa la velocidad media.
    """

    ROAD_FACTOR = 1.3
    AVERAGE_URBAN_SPEED_KMH = 20.0
    MIN_MOVING_SPEED_KMH = 5.0

    def estimate(self, current: PositionReport, target: GeoPoint) -> Eta:
        distance = current.location.distance_to(target) * self.ROAD_FACTOR
        speed = current.speed_kmh or 0.0
        if speed < self.MIN_MOVING_SPEED_KMH:
            speed = self.AVERAGE_URBAN_SPEED_KMH
        seconds = int(distance / (speed * 1000 / 3600))
        return Eta(distance_m=round(distance, 1), seconds=seconds, assumed_speed_kmh=speed)
