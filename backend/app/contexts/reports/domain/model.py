"""Modelo de los reportes del administrador (pantallas "Admin/Panel" y "Admin/Reportes").

Este contexto no guarda nada: junta cifras que ya existen en los demás contextos. Aquí
están las reglas para calcularlas (qué es "hoy", qué es un viaje puntual, cómo se mide la
tendencia), separadas de las consultas a la base.
"""

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta, timezone
from enum import StrEnum
from uuid import UUID

# Hora de Ecuador continental (UTC-5, sin horario de verano). Los días de los reportes se
# cuentan en esta zona: un viaje de las 20:00 del lunes en Quito es del lunes, aunque en UTC
# ya sea martes. Se usa un desfase fijo para no depender de la base de zonas horarias del
# servidor (las imágenes Docker mínimas no la traen).
LOCAL_TZ = timezone(timedelta(hours=-5), "ECT")
# Un viaje es puntual si arrancó como máximo 5 minutos después de su hora programada.
PUNCTUALITY_TOLERANCE = timedelta(minutes=5)


class ReportPeriod(StrEnum):
    """Pestañas "Semana" y "Mes" de la pantalla de reportes."""

    WEEK = "WEEK"
    MONTH = "MONTH"

    @property
    def days(self) -> int:
        """Días que cubre: los últimos 7 o los últimos 30, contando hoy."""
        return 7 if self is ReportPeriod.WEEK else 30


def local_today(now: datetime) -> date:
    """Fecha de hoy en Ecuador."""
    return now.astimezone(LOCAL_TZ).date()


def local_date_of(moment: datetime) -> date:
    """Fecha en Ecuador de un instante guardado en UTC."""
    return moment.astimezone(LOCAL_TZ).date()


def day_range_utc(first: date, last: date) -> tuple[datetime, datetime]:
    """Desde las 00:00 del primer día hasta las 00:00 del día siguiente al último, en UTC.

    El fin no se incluye, así ``start <= x < end`` cubre los días completos.
    """
    start = datetime.combine(first, time.min, LOCAL_TZ)
    end = datetime.combine(last + timedelta(days=1), time.min, LOCAL_TZ)
    return start.astimezone(UTC), end.astimezone(UTC)


def period_days(period: ReportPeriod, today: date) -> list[date]:
    """Días del periodo, del más antiguo a hoy."""
    return [today - timedelta(days=offset) for offset in range(period.days - 1, -1, -1)]


def is_punctual(scheduled: datetime, started: datetime) -> bool:
    """Si el viaje arrancó a tiempo (antes o dentro de la tolerancia)."""
    return started <= scheduled + PUNCTUALITY_TOLERANCE


def percentage(part: int, total: int) -> float | None:
    """Porcentaje con un decimal; None si no hay nada que medir (evita mostrar un 0 % falso)."""
    return round(part * 100 / total, 1) if total else None


def trend(current: int, previous: int) -> float | None:
    """Variación porcentual frente al periodo anterior ("+12 %"); None si antes no hubo viajes."""
    return round((current - previous) * 100 / previous, 1) if previous else None


@dataclass(frozen=True)
class CompletedTrip:
    """Viaje terminado, con lo justo para medir la puntualidad y agruparlo por día."""

    scheduled_departure: datetime
    started_at: datetime


@dataclass(frozen=True)
class LatestAlert:
    """Alerta activa más reciente (tarjeta roja del panel)."""

    incident_id: UUID
    # Tipo de incidencia (SOS, TRAFFIC, MECHANICAL...).
    kind: str
    description: str
    vehicle_id: UUID | None
    reported_at: datetime


@dataclass(frozen=True)
class Dashboard:
    """Cifras del "Centro de control"."""

    # Viajes programados para hoy (sin contar los cancelados).
    trips_today: int
    # Buses con un viaje en curso / buses que pueden operar (no retirados).
    buses_on_route: int
    buses_total: int
    # Cuentas activas.
    active_users: int
    # Incidencias y SOS sin cerrar, y la más reciente.
    active_alerts: int
    latest_alert: LatestAlert | None
    generated_at: datetime


@dataclass(frozen=True)
class DailyCount:
    """Viajes terminados en un día (una barra del gráfico)."""

    day: date
    trips: int


@dataclass(frozen=True)
class PeriodReport:
    """Reporte de la semana o del mes."""

    period: ReportPeriod
    first_day: date
    last_day: date
    # Viajes terminados por día, incluidos los días sin viajes.
    trips_per_day: list[DailyCount]
    total_trips: int
    # Variación de viajes frente al periodo anterior del mismo largo.
    trend_pct: float | None
    # Porcentaje de viajes que arrancaron a tiempo.
    punctuality_pct: float | None
    # Promedio de estrellas de las calificaciones del periodo y cuántas fueron.
    satisfaction: float | None
    ratings_count: int
    # Estudiantes que hicieron el viaje completo.
    passengers: int
