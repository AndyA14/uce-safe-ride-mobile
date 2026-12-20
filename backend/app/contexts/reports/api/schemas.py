"""Esquemas de salida de la API de reportes."""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel

from app.contexts.reports.domain.driver_day import (
    DriverDaySummary,
    DriverTrip,
    day_label,
    first_name,
    local_hhmm,
    timing_label,
)
from app.contexts.reports.domain.model import Dashboard, LatestAlert, PeriodReport, ReportPeriod


class LatestAlertOut(BaseModel):
    """Tarjeta roja del panel con la alerta activa más reciente."""

    incident_id: UUID
    kind: str
    description: str
    vehicle_id: UUID | None
    reported_at: datetime

    @classmethod
    def from_domain(cls, a: LatestAlert) -> "LatestAlertOut":
        return cls(
            incident_id=a.incident_id,
            kind=a.kind,
            description=a.description,
            vehicle_id=a.vehicle_id,
            reported_at=a.reported_at,
        )


class DashboardOut(BaseModel):
    """Pantalla "Admin/Panel" (Centro de control)."""

    trips_today: int
    # "9/12 Buses en ruta".
    buses_on_route: int
    buses_total: int
    active_users: int
    active_alerts: int
    latest_alert: LatestAlertOut | None
    generated_at: datetime

    @classmethod
    def from_domain(cls, d: Dashboard) -> "DashboardOut":
        return cls(
            trips_today=d.trips_today,
            buses_on_route=d.buses_on_route,
            buses_total=d.buses_total,
            active_users=d.active_users,
            active_alerts=d.active_alerts,
            latest_alert=LatestAlertOut.from_domain(d.latest_alert) if d.latest_alert else None,
            generated_at=d.generated_at,
        )


class DailyCountOut(BaseModel):
    """Una barra del gráfico "Viajes por día"."""

    day: date
    trips: int


class PeriodReportOut(BaseModel):
    """Pantalla "Admin/Reportes" (pestañas Semana y Mes)."""

    period: ReportPeriod
    first_day: date
    last_day: date
    trips_per_day: list[DailyCountOut]
    total_trips: int
    # Variación frente al periodo anterior; null si antes no hubo viajes.
    trend_pct: float | None
    # Porcentaje de viajes que salieron a tiempo; null si no hubo viajes.
    punctuality_pct: float | None
    # Promedio de estrellas; null si no hubo calificaciones.
    satisfaction: float | None
    ratings_count: int
    passengers: int

    @classmethod
    def from_domain(cls, r: PeriodReport) -> "PeriodReportOut":
        return cls(
            period=r.period,
            first_day=r.first_day,
            last_day=r.last_day,
            trips_per_day=[DailyCountOut(day=d.day, trips=d.trips) for d in r.trips_per_day],
            total_trips=r.total_trips,
            trend_pct=r.trend_pct,
            punctuality_pct=r.punctuality_pct,
            satisfaction=r.satisfaction,
            ratings_count=r.ratings_count,
            passengers=r.passengers,
        )


class DriverTripOut(BaseModel):
    """Fila de "Viajes de hoy"."""

    trip_id: UUID
    route_name: str
    status: str
    # Hora local de salida programada, "06:30".
    departure: str
    passengers: int
    # Hora local de llegada; None si el viaje no terminó.
    arrived_at: str | None
    # Minutos de retraso al salir (negativo si salió antes); None si no salió.
    delay_minutes: int | None
    distance_km: float
    # Texto listo para la tarjeta: "28 pasajeros · llegó 06:55 (salió 2 min tarde)".
    detail: str

    @classmethod
    def from_domain(cls, t: DriverTrip) -> "DriverTripOut":
        arrived = local_hhmm(t.ended_at)
        timing = timing_label(t.delay_minutes)
        if arrived:
            riders = f"{t.passengers} pasajero" + ("" if t.passengers == 1 else "s")
            detail = f"{riders} · llegó {arrived}" + (f" (salió {timing})" if timing else "")
        elif t.status == "IN_PROGRESS":
            detail = "En curso"
        else:
            detail = "Programado"
        return cls(
            trip_id=t.trip_id,
            route_name=t.route_name,
            status=t.status,
            departure=local_hhmm(t.scheduled_departure) or "",
            passengers=t.passengers,
            arrived_at=arrived,
            delay_minutes=t.delay_minutes,
            distance_km=round(t.distance_m / 1000, 1),
            detail=detail,
        )


class DriverDayOut(BaseModel):
    """Pantalla "Conductor/Resumen del día"."""

    # Saludo: "¡Buen trabajo, Carlos!".
    greeting: str
    day: date
    # "Lunes 7 de diciembre".
    day_label: str
    # "Turno mañana finalizado", "Turno tarde en curso" o None si no hubo viajes.
    shift_label: str | None
    shift_finished: bool
    # Horas locales del primer arranque y del último fin ("06:00" – "14:02").
    shift_start: str | None
    shift_end: str | None
    trips_completed: int
    passengers: int
    distance_km: float
    incidents: int
    trips: list[DriverTripOut]

    @classmethod
    def from_domain(cls, s: DriverDaySummary) -> "DriverDayOut":
        name = first_name(s.driver_name)
        shift = None
        if s.shift_name:
            shift = f"Turno {s.shift_name} {'finalizado' if s.finished else 'en curso'}"
        return cls(
            greeting=f"¡Buen trabajo, {name}!" if s.finished else f"Hola, {name}",
            day=s.day,
            day_label=day_label(s.day),
            shift_label=shift,
            shift_finished=s.finished,
            shift_start=local_hhmm(s.shift_start),
            shift_end=local_hhmm(s.shift_end),
            trips_completed=len(s.done),
            passengers=s.passengers,
            distance_km=s.distance_km,
            incidents=s.incidents,
            trips=[DriverTripOut.from_domain(t) for t in s.trips],
        )
