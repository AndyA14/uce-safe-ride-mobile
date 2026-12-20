"""Casos de uso de los reportes del administrador."""

from collections import Counter
from datetime import datetime, timedelta

from app.contexts.reports.application.ports import FleetStats, RatingStats, SafetyStats, TripStats, UserStats
from app.contexts.reports.domain.model import (
    DailyCount,
    Dashboard,
    PeriodReport,
    ReportPeriod,
    day_range_utc,
    is_punctual,
    local_date_of,
    local_today,
    percentage,
    period_days,
    trend,
)
from app.shared.domain.time import utc_now


class ReportService:
    def __init__(
        self,
        trips: TripStats,
        fleet: FleetStats,
        users: UserStats,
        safety: SafetyStats,
        ratings: RatingStats,
    ) -> None:
        self._trips = trips
        self._fleet = fleet
        self._users = users
        self._safety = safety
        self._ratings = ratings

    def dashboard(self, now: datetime | None = None) -> Dashboard:
        """Cifras del "Centro de control" en este momento."""
        now = now or utc_now()
        today = local_today(now)
        start, end = day_range_utc(today, today)
        return Dashboard(
            trips_today=self._trips.scheduled_between(start, end),
            buses_on_route=self._trips.vehicles_on_route(),
            buses_total=self._fleet.vehicles_in_operation(),
            active_users=self._users.active_users(),
            active_alerts=self._safety.active_alerts(),
            latest_alert=self._safety.latest_active_alert(),
            generated_at=now,
        )

    def period_report(self, period: ReportPeriod, now: datetime | None = None) -> PeriodReport:
        """Reporte de los últimos 7 o 30 días, contando hoy."""
        now = now or utc_now()
        days = period_days(period, local_today(now))
        start, end = day_range_utc(days[0], days[-1])
        completed = self._trips.completed_between(start, end)

        # Viajes por día: se agrupan por la fecha de Ecuador de su salida programada.
        per_day = Counter(local_date_of(trip.scheduled_departure) for trip in completed)
        trips_per_day = [DailyCount(day=day, trips=per_day.get(day, 0)) for day in days]

        # Periodo anterior del mismo largo, para la tendencia ("+12 %").
        previous_start, previous_end = start - timedelta(days=period.days), start
        previous_total = len(self._trips.completed_between(previous_start, previous_end))

        punctual = sum(1 for trip in completed if is_punctual(trip.scheduled_departure, trip.started_at))
        satisfaction, ratings_count = self._ratings.average_between(start, end)
        return PeriodReport(
            period=period,
            first_day=days[0],
            last_day=days[-1],
            trips_per_day=trips_per_day,
            total_trips=len(completed),
            trend_pct=trend(len(completed), previous_total),
            punctuality_pct=percentage(punctual, len(completed)),
            satisfaction=satisfaction,
            ratings_count=ratings_count,
            passengers=self._trips.passengers_between(start, end),
        )
