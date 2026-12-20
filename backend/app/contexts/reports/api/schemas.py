"""Esquemas de salida de la API de reportes."""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel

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
