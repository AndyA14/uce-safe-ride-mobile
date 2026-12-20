"""Puertos del contexto de reportes: las cifras que pide a cada contexto.

Todas las fechas son instantes en UTC y los rangos van de ``start`` (incluido) a ``end``
(sin incluir).
"""

from datetime import datetime
from typing import Protocol

from app.contexts.reports.domain.model import CompletedTrip, LatestAlert


class TripStats(Protocol):
    """Cifras de viajes y reservas (contexto trips)."""

    def scheduled_between(self, start: datetime, end: datetime) -> int:
        """Viajes programados en el rango, sin contar los cancelados."""
        ...

    def vehicles_on_route(self) -> int:
        """Buses distintos con un viaje en curso ahora."""
        ...

    def completed_between(self, start: datetime, end: datetime) -> list[CompletedTrip]:
        """Viajes terminados cuya salida programada cae en el rango."""
        ...

    def passengers_between(self, start: datetime, end: datetime) -> int:
        """Estudiantes que completaron su viaje en el rango."""
        ...


class FleetStats(Protocol):
    """Cifras de la flota (contexto fleet)."""

    def vehicles_in_operation(self) -> int:
        """Buses que pueden operar (todos menos los retirados)."""
        ...


class UserStats(Protocol):
    """Cifras de las cuentas (contexto identity)."""

    def active_users(self) -> int:
        """Cuentas activas de cualquier rol."""
        ...


class SafetyStats(Protocol):
    """Cifras de incidencias (contexto safety)."""

    def active_alerts(self) -> int:
        """Incidencias y SOS que la central todavía no cerró."""
        ...

    def latest_active_alert(self) -> LatestAlert | None:
        """La incidencia activa más reciente."""
        ...


class RatingStats(Protocol):
    """Cifras de calificaciones (contexto ratings)."""

    def average_between(self, start: datetime, end: datetime) -> tuple[float | None, int]:
        """Promedio de estrellas (con un decimal) y cantidad de calificaciones del rango."""
        ...
