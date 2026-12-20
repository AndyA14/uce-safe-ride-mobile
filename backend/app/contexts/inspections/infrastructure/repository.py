"""Repositorio de chequeos previos con SQLAlchemy."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.inspections.domain.model import (
    CheckResult,
    PreTripCheck,
    SensorKind,
    SensorReading,
    SensorStatus,
    VisualItem,
)
from app.contexts.inspections.domain.repository import CheckFilter, PreTripCheckRepository
from app.contexts.inspections.infrastructure.orm import PreTripCheckRecord
from app.shared.domain.time import as_utc


def _sensor_to_json(s: SensorReading) -> dict:
    """Un sensor como diccionario para la columna JSON (fecha en ISO 8601)."""
    return {
        "kind": s.kind.value,
        "status": s.status.value,
        "last_seen_at": s.last_seen_at.isoformat() if s.last_seen_at else None,
    }


def _sensor_from_json(data: dict) -> SensorReading:
    seen = data.get("last_seen_at")
    return SensorReading(
        kind=SensorKind(data["kind"]),
        status=SensorStatus(data["status"]),
        last_seen_at=as_utc(datetime.fromisoformat(seen)) if seen else None,
    )


def _to_domain(r: PreTripCheckRecord) -> PreTripCheck:
    """Convierte una fila en el objeto de dominio PreTripCheck."""
    return PreTripCheck(
        id=r.id,
        trip_id=r.trip_id,
        vehicle_id=r.vehicle_id,
        driver_id=r.driver_id,
        sensors=[_sensor_from_json(s) for s in r.sensors],
        failed_items=frozenset(VisualItem(i) for i in r.failed_items),
        note=r.note,
        result=CheckResult(r.result),
        performed_at=as_utc(r.performed_at),
    )


class SqlAlchemyPreTripCheckRepository(PreTripCheckRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, check: PreTripCheck) -> None:
        # Un chequeo no cambia después de hecho: solo se agregan nuevos.
        self._session.add(
            PreTripCheckRecord(
                id=check.id,
                trip_id=check.trip_id,
                vehicle_id=check.vehicle_id,
                driver_id=check.driver_id,
                sensors=[_sensor_to_json(s) for s in check.sensors],
                failed_items=[i.value for i in VisualItem if i in check.failed_items],
                note=check.note,
                result=check.result.value,
                performed_at=check.performed_at,
            )
        )

    def latest_for_trip(self, trip_id: UUID) -> PreTripCheck | None:
        row = self._session.scalars(
            select(PreTripCheckRecord)
            .where(PreTripCheckRecord.trip_id == trip_id)
            .order_by(PreTripCheckRecord.performed_at.desc())
            .limit(1)
        ).first()
        return _to_domain(row) if row else None

    def find(self, criteria: CheckFilter) -> list[PreTripCheck]:
        query = select(PreTripCheckRecord)
        if criteria.vehicle_id is not None:
            query = query.where(PreTripCheckRecord.vehicle_id == criteria.vehicle_id)
        if criteria.result is not None:
            query = query.where(PreTripCheckRecord.result == criteria.result.value)
        query = query.order_by(PreTripCheckRecord.performed_at.desc()).limit(criteria.limit).offset(criteria.offset)
        return [_to_domain(r) for r in self._session.scalars(query)]
