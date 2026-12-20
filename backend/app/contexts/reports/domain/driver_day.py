"""Reglas del resumen del día del conductor (pantalla "Conductor/Resumen del día").

Al terminar su jornada, el conductor ve cuántos viajes hizo, cuántos pasajeros llevó,
cuántos kilómetros recorrió y cuántas incidencias hubo, más la lista de sus viajes del día.
"""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from itertools import pairwise
from uuid import UUID

from app.contexts.reports.domain.model import LOCAL_TZ
from app.shared.domain.geo import GeoPoint

# Saltos mayores a esta distancia entre dos posiciones seguidas se descartan: son errores
# del GPS (un bus urbano no avanza 2 km entre dos reportes de pocos segundos).
MAX_GPS_JUMP_METERS = 2_000
# Días hacia atrás que el conductor puede consultar.
HISTORY_DAYS = timedelta(days=31)

# Nombres en español para el encabezado ("Lunes 7 de diciembre").
_WEEKDAYS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
_MONTHS = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]


@dataclass(frozen=True, kw_only=True)
class DriverTrip:
    """Un viaje del conductor en el día, con lo que hace falta para el resumen."""

    trip_id: UUID
    route_name: str
    # SCHEDULED, IN_PROGRESS, COMPLETED o CANCELLED.
    status: str
    scheduled_departure: datetime
    started_at: datetime | None
    ended_at: datetime | None
    # Estudiantes que hicieron el viaje completo.
    passengers: int
    # Metros recorridos según el GPS.
    distance_m: float

    @property
    def delay_minutes(self) -> int | None:
        """Minutos de retraso al salir (negativo si salió antes); None si no salió."""
        if self.started_at is None:
            return None
        return round((self.started_at - self.scheduled_departure).total_seconds() / 60)


@dataclass(frozen=True, kw_only=True)
class DriverDaySummary:
    """Resumen de la jornada de un conductor en un día."""

    driver_name: str
    day: date
    trips: list[DriverTrip]
    incidents: int

    @property
    def done(self) -> list[DriverTrip]:
        """Viajes terminados (los que cuentan en las cifras)."""
        return [t for t in self.trips if t.status == "COMPLETED"]

    @property
    def passengers(self) -> int:
        return sum(t.passengers for t in self.done)

    @property
    def distance_km(self) -> float:
        """Kilómetros recorridos en los viajes del día, con un decimal."""
        return round(sum(t.distance_m for t in self.trips) / 1000, 1)

    @property
    def shift_start(self) -> datetime | None:
        """Hora en que arrancó el primer viaje."""
        starts = [t.started_at for t in self.trips if t.started_at]
        return min(starts) if starts else None

    @property
    def shift_end(self) -> datetime | None:
        """Hora en que terminó el último viaje; None mientras el turno siga abierto."""
        if not self.finished:
            return None
        ends = [t.ended_at for t in self.trips if t.ended_at]
        return max(ends) if ends else None

    @property
    def finished(self) -> bool:
        """El turno terminó si hubo viajes y no queda ninguno programado ni en curso."""
        pending = {"SCHEDULED", "IN_PROGRESS"}
        return bool(self.done) and not any(t.status in pending for t in self.trips)

    @property
    def shift_name(self) -> str | None:
        """ "mañana", "tarde" o "noche" según la hora del primer viaje del día."""
        if not self.trips:
            return None
        hour = min(t.scheduled_departure for t in self.trips).astimezone(LOCAL_TZ).hour
        if hour < 12:
            return "mañana"
        return "tarde" if hour < 18 else "noche"


def first_name(full_name: str) -> str:
    """Primer nombre para el saludo ("¡Buen trabajo, Carlos!")."""
    return full_name.split()[0] if full_name.strip() else full_name


def day_label(day: date) -> str:
    """ "Lunes 7 de diciembre"."""
    return f"{_WEEKDAYS[day.weekday()]} {day.day} de {_MONTHS[day.month - 1]}"


def local_hhmm(moment: datetime | None) -> str | None:
    """Hora local "06:30" de un instante en UTC."""
    return moment.astimezone(LOCAL_TZ).strftime("%H:%M") if moment else None


def traveled_meters(points: list[GeoPoint]) -> float:
    """Distancia recorrida sumando los tramos entre posiciones seguidas, sin saltos del GPS."""
    total = 0.0
    for previous, current in pairwise(points):
        step = previous.distance_to(current)
        if step <= MAX_GPS_JUMP_METERS:
            total += step
    return total


def timing_label(delay: int | None) -> str | None:
    """ "a tiempo", "3 min tarde" o "2 min antes" según cómo salió el viaje."""
    if delay is None:
        return None
    if delay == 0:
        return "a tiempo"
    return f"{abs(delay)} min {'tarde' if delay > 0 else 'antes'}"
