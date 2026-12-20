"""Consultas de solo lectura sobre las tablas de los demás contextos.

Los reportes cuentan y promedian miles de filas: hacerlo cargando agregados completos
sería lento, así que estos adaptadores consultan las tablas directamente con funciones de
agregación (COUNT, AVG). Solo leen; nunca modifican datos de otro contexto.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import distinct, func, select
from sqlalchemy.orm import Session

from app.contexts.fleet.domain.model import VehicleStatus
from app.contexts.fleet.infrastructure.orm import DriverRecord, VehicleRecord
from app.contexts.identity.infrastructure.orm import UserRecord
from app.contexts.ratings.infrastructure.orm import TripRatingRecord
from app.contexts.reports.domain.driver_day import DriverTrip, traveled_meters
from app.contexts.reports.domain.model import CompletedTrip, LatestAlert
from app.contexts.safety.domain.model import ACTIVE_STATUSES
from app.contexts.safety.infrastructure.orm import IncidentRecord
from app.contexts.tracking.infrastructure.orm import PositionRecord
from app.contexts.transit.infrastructure.orm import RouteRecord
from app.contexts.trips.domain.model import ReservationStatus, TripStatus
from app.contexts.trips.infrastructure.orm import ReservationRecord, TripRecord
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import as_utc

# Valores de texto de los estados de incidencia activos, para las consultas.
_ACTIVE_INCIDENTS = tuple(s.value for s in ACTIVE_STATUSES)


class TripsStats:
    """Cifras de viajes leídas de las tablas de trips."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def scheduled_between(self, start: datetime, end: datetime) -> int:
        return self._session.scalar(
            select(func.count())
            .select_from(TripRecord)
            .where(
                TripRecord.scheduled_departure >= start,
                TripRecord.scheduled_departure < end,
                TripRecord.status != TripStatus.CANCELLED.value,
            )
        )

    def vehicles_on_route(self) -> int:
        return self._session.scalar(
            select(func.count(distinct(TripRecord.vehicle_id))).where(TripRecord.status == TripStatus.IN_PROGRESS.value)
        )

    def completed_between(self, start: datetime, end: datetime) -> list[CompletedTrip]:
        rows = self._session.execute(
            select(TripRecord.scheduled_departure, TripRecord.started_at).where(
                TripRecord.scheduled_departure >= start,
                TripRecord.scheduled_departure < end,
                TripRecord.status == TripStatus.COMPLETED.value,
                TripRecord.started_at.is_not(None),
            )
        ).all()
        return [CompletedTrip(scheduled_departure=as_utc(s), started_at=as_utc(b)) for s, b in rows]

    def passengers_between(self, start: datetime, end: datetime) -> int:
        return self._session.scalar(
            select(func.count())
            .select_from(ReservationRecord)
            .join(TripRecord, TripRecord.id == ReservationRecord.trip_id)
            .where(
                TripRecord.scheduled_departure >= start,
                TripRecord.scheduled_departure < end,
                ReservationRecord.status == ReservationStatus.COMPLETED.value,
            )
        )


class FleetStatsAdapter:
    """Cifras de la flota leídas de fleet."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def vehicles_in_operation(self) -> int:
        return self._session.scalar(
            select(func.count()).select_from(VehicleRecord).where(VehicleRecord.status != VehicleStatus.RETIRED.value)
        )


class IdentityUserStats:
    """Cifras de cuentas leídas de identity."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def active_users(self) -> int:
        return self._session.scalar(select(func.count()).select_from(UserRecord).where(UserRecord.is_active.is_(True)))


class SafetyAlertStats:
    """Cifras de incidencias leídas de safety."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def active_alerts(self) -> int:
        return self._session.scalar(
            select(func.count()).select_from(IncidentRecord).where(IncidentRecord.status.in_(_ACTIVE_INCIDENTS))
        )

    def latest_active_alert(self) -> LatestAlert | None:
        row = self._session.scalar(
            select(IncidentRecord)
            .where(IncidentRecord.status.in_(_ACTIVE_INCIDENTS))
            .order_by(IncidentRecord.reported_at.desc())
            .limit(1)
        )
        if row is None:
            return None
        return LatestAlert(
            incident_id=row.id,
            kind=row.kind,
            description=row.description,
            vehicle_id=row.vehicle_id,
            reported_at=as_utc(row.reported_at),
        )


class RatingsStats:
    """Cifras de calificaciones leídas de ratings."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def average_between(self, start: datetime, end: datetime) -> tuple[float | None, int]:
        average, count = self._session.execute(
            select(func.avg(TripRatingRecord.stars), func.count()).where(
                TripRatingRecord.created_at >= start, TripRatingRecord.created_at < end
            )
        ).one()
        return (round(float(average), 1) if count else None), count


class DriverDayAdapter:
    """Datos del resumen del día del conductor, leídos de varias tablas."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def driver_of_user(self, user_id: UUID) -> tuple[UUID, str] | None:
        row = self._session.execute(
            select(DriverRecord.id, DriverRecord.full_name).where(DriverRecord.user_id == user_id)
        ).first()
        return (row[0], row[1]) if row else None

    def trips_of_driver(self, driver_id: UUID, start: datetime, end: datetime) -> list[DriverTrip]:
        trips = self._session.scalars(
            select(TripRecord)
            .where(
                TripRecord.driver_id == driver_id,
                TripRecord.scheduled_departure >= start,
                TripRecord.scheduled_departure < end,
                TripRecord.status != TripStatus.CANCELLED.value,
            )
            .order_by(TripRecord.scheduled_departure)
        ).all()
        if not trips:
            return []
        ids = [t.id for t in trips]
        names = dict(
            self._session.execute(
                select(RouteRecord.id, RouteRecord.name).where(RouteRecord.id.in_({t.route_id for t in trips}))
            ).all()
        )
        riders = dict(
            self._session.execute(
                select(ReservationRecord.trip_id, func.count())
                .where(
                    ReservationRecord.trip_id.in_(ids),
                    ReservationRecord.status == ReservationStatus.COMPLETED.value,
                )
                .group_by(ReservationRecord.trip_id)
            ).all()
        )
        # Posiciones de todos los viajes en una sola consulta, en orden de tiempo.
        points: dict[UUID, list[GeoPoint]] = {trip_id: [] for trip_id in ids}
        for trip_id, lat, lng in self._session.execute(
            select(PositionRecord.trip_id, PositionRecord.latitude, PositionRecord.longitude)
            .where(PositionRecord.trip_id.in_(ids))
            .order_by(PositionRecord.trip_id, PositionRecord.recorded_at)
        ):
            points[trip_id].append(GeoPoint(lat, lng))
        return [
            DriverTrip(
                trip_id=t.id,
                route_name=names.get(t.route_id, "Ruta"),
                status=t.status,
                scheduled_departure=as_utc(t.scheduled_departure),
                started_at=as_utc(t.started_at) if t.started_at else None,
                ended_at=as_utc(t.ended_at) if t.ended_at else None,
                passengers=riders.get(t.id, 0),
                distance_m=traveled_meters(points[t.id]),
            )
            for t in trips
        ]

    def incidents_on_trips(self, trip_ids: list[UUID]) -> int:
        return (
            self._session.scalar(select(func.count(IncidentRecord.id)).where(IncidentRecord.trip_id.in_(trip_ids))) or 0
        )
