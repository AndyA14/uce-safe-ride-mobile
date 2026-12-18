from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.tracking.domain.model import ArrivalAlert, PositionReport, PositionSource
from app.contexts.tracking.domain.repository import ArrivalAlertRepository, PositionRepository
from app.contexts.tracking.infrastructure.orm import ArrivalAlertRecord, PositionRecord
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import as_utc


def _report(r: PositionRecord) -> PositionReport:
    return PositionReport(
        id=r.id,
        vehicle_id=r.vehicle_id,
        trip_id=r.trip_id,
        location=GeoPoint(r.latitude, r.longitude),
        speed_kmh=r.speed_kmh,
        heading=r.heading,
        source=PositionSource(r.source),
        recorded_at=as_utc(r.recorded_at),
        received_at=as_utc(r.received_at),
    )


class SqlAlchemyPositionRepository(PositionRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, report: PositionReport) -> None:
        self._session.add(
            PositionRecord(
                id=report.id,
                vehicle_id=report.vehicle_id,
                trip_id=report.trip_id,
                latitude=report.location.latitude,
                longitude=report.location.longitude,
                speed_kmh=report.speed_kmh,
                heading=report.heading,
                source=report.source.value,
                recorded_at=report.recorded_at,
                received_at=report.received_at,
            )
        )

    def latest_for_trip(self, trip_id: UUID) -> PositionReport | None:
        query = (
            select(PositionRecord)
            .where(PositionRecord.trip_id == trip_id)
            .order_by(PositionRecord.recorded_at.desc())
            .limit(1)
        )
        record = self._session.scalar(query)
        return _report(record) if record else None

    def latest_for_vehicle(self, vehicle_id: UUID) -> PositionReport | None:
        query = (
            select(PositionRecord)
            .where(PositionRecord.vehicle_id == vehicle_id)
            .order_by(PositionRecord.recorded_at.desc())
            .limit(1)
        )
        record = self._session.scalar(query)
        return _report(record) if record else None

    def history_for_trip(self, trip_id: UUID, limit: int) -> list[PositionReport]:
        query = (
            select(PositionRecord)
            .where(PositionRecord.trip_id == trip_id)
            .order_by(PositionRecord.recorded_at.desc())
            .limit(limit)
        )
        return list(reversed([_report(r) for r in self._session.scalars(query)]))


class SqlAlchemyArrivalAlertRepository(ArrivalAlertRepository):
    """Implementación con SQLAlchemy de los avisos de llegada."""

    def __init__(self, session: Session) -> None:
        # Sesión del manejador del evento; el commit lo hace la unidad de trabajo.
        self._session = session

    def add(self, alert: ArrivalAlert) -> None:
        self._session.add(
            ArrivalAlertRecord(
                id=alert.id,
                trip_id=alert.trip_id,
                route_id=alert.route_id,
                student_id=alert.student_id,
                stop_id=alert.stop_id,
                eta_seconds=alert.eta_seconds,
                created_at=alert.created_at,
            )
        )

    def students_alerted(self, trip_id: UUID) -> set[UUID]:
        query = select(ArrivalAlertRecord.student_id).where(ArrivalAlertRecord.trip_id == trip_id)
        return set(self._session.scalars(query))
