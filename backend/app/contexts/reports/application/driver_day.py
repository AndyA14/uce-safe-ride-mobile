"""Caso de uso del resumen del día del conductor."""

from datetime import date, datetime
from typing import Protocol
from uuid import UUID

from app.contexts.reports.domain.driver_day import HISTORY_DAYS, DriverDaySummary, DriverTrip
from app.contexts.reports.domain.model import day_range_utc, local_today
from app.shared.domain.errors import InvalidValue, NotFound
from app.shared.domain.time import utc_now


class DriverDayData(Protocol):
    """Datos de la jornada leídos de fleet, trips, tracking, transit y safety."""

    def driver_of_user(self, user_id: UUID) -> tuple[UUID, str] | None:
        """(id del conductor, nombre completo) de la cuenta; None si no tiene ficha."""
        ...

    def trips_of_driver(self, driver_id: UUID, start: datetime, end: datetime) -> list[DriverTrip]:
        """Viajes del conductor con salida programada en el rango, sin los cancelados."""
        ...

    def incidents_on_trips(self, trip_ids: list[UUID]) -> int:
        """Incidencias y SOS reportados en esos viajes."""
        ...


class DriverDayService:
    def __init__(self, data: DriverDayData) -> None:
        self._data = data

    def summary(self, user_id: UUID, day: date | None = None, now: datetime | None = None) -> DriverDaySummary:
        """Resumen del día pedido (hoy, hora de Ecuador, si no se indica)."""
        today = local_today(now or utc_now())
        day = day or today
        if day > today or day < today - HISTORY_DAYS:
            raise InvalidValue(f"Solo puedes ver los últimos {HISTORY_DAYS.days} días")
        driver = self._data.driver_of_user(user_id)
        if driver is None:
            raise NotFound("No tienes una ficha de conductor")
        driver_id, full_name = driver
        start, end = day_range_utc(day, day)
        trips = self._data.trips_of_driver(driver_id, start, end)
        incidents = self._data.incidents_on_trips([t.trip_id for t in trips]) if trips else 0
        return DriverDaySummary(driver_name=full_name, day=day, trips=trips, incidents=incidents)
