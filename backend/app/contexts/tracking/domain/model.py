from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from app.contexts.tracking.domain.events import BusApproachingStop, PositionRecorded
from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import InvalidValue
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import as_utc, utc_now

MAX_SPEED_KMH = 160
MAX_CLOCK_SKEW = timedelta(minutes=2)
MAX_REPORT_AGE = timedelta(hours=24)
# Con cuánta anticipación se avisa al estudiante que su bus llega ("Tu bus está a 5 minutos").
ARRIVAL_ALERT_THRESHOLD = timedelta(minutes=5)


class PositionSource(StrEnum):
    DRIVER_APP = "DRIVER_APP"
    DEVICE = "DEVICE"


@dataclass(kw_only=True, eq=False)
class PositionReport(AggregateRoot):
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
        return self.estimate_from(current.location, current.speed_kmh, target)

    def estimate_from(self, origin: GeoPoint, speed_kmh: float | None, target: GeoPoint) -> Eta:
        """Estima la llegada desde un punto y una velocidad (sin necesitar una lectura guardada)."""
        distance = origin.distance_to(target) * self.ROAD_FACTOR
        speed = speed_kmh or 0.0
        if speed < self.MIN_MOVING_SPEED_KMH:
            speed = self.AVERAGE_URBAN_SPEED_KMH
        seconds = int(distance / (speed * 1000 / 3600))
        return Eta(distance_m=round(distance, 1), seconds=seconds, assumed_speed_kmh=speed)


@dataclass(kw_only=True, eq=False)
class ArrivalAlert(AggregateRoot):
    """Registro de que ya se avisó a un estudiante que su bus está por llegar.

    Hay como máximo uno por estudiante y viaje (la base lo garantiza con un índice único):
    el GPS llega cada pocos segundos y el estudiante debe recibir un solo aviso.
    """

    # Viaje y ruta del bus que se acerca.
    trip_id: UUID
    route_id: UUID
    # Estudiante avisado y su parada.
    student_id: UUID
    stop_id: UUID
    # Llegada estimada en el momento del aviso, en segundos.
    eta_seconds: int
    # Cuándo se avisó.
    created_at: datetime = field(default_factory=utc_now)

    @classmethod
    def issue(cls, *, trip_id: UUID, route_id: UUID, student_id: UUID, stop_id: UUID, eta: Eta) -> "ArrivalAlert":
        """Crea el aviso y publica el evento para que notifications lo envíe."""
        alert = cls(trip_id=trip_id, route_id=route_id, student_id=student_id, stop_id=stop_id, eta_seconds=eta.seconds)
        alert.record(
            BusApproachingStop(
                trip_id=trip_id, route_id=route_id, student_id=student_id, stop_id=stop_id, eta_seconds=eta.seconds
            )
        )
        return alert


def is_close_enough(eta: Eta) -> bool:
    """True si el bus llega dentro del margen de aviso (5 minutos o menos)."""
    return eta.seconds <= ARRIVAL_ALERT_THRESHOLD.total_seconds()


def position_recorded(report: PositionReport, route_id: UUID, battery_pct: int | None = None) -> PositionRecorded:
    """Evento de una posición guardada dentro de un viaje (con la batería del equipo, si la envió)."""
    assert report.trip_id is not None
    return PositionRecorded(
        trip_id=report.trip_id,
        route_id=route_id,
        vehicle_id=report.vehicle_id,
        location=report.location,
        speed_kmh=report.speed_kmh,
        battery_pct=battery_pct,
    )
