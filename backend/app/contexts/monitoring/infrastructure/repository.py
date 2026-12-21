"""Repositorio de alertas automáticas con SQLAlchemy."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.monitoring.domain.model import AlertKind, AlertStatus, VehicleAlert
from app.contexts.monitoring.domain.repository import AlertFilter, RiskZoneRepository, VehicleAlertRepository
from app.contexts.monitoring.domain.risk_zones import RiskLevel, RiskZone
from app.contexts.monitoring.infrastructure.orm import RiskZoneRecord, VehicleAlertRecord
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import as_utc


def _to_domain(r: VehicleAlertRecord) -> VehicleAlert:
    """Convierte una fila de la tabla en el objeto de dominio VehicleAlert."""
    location = GeoPoint(r.latitude, r.longitude) if r.latitude is not None and r.longitude is not None else None
    return VehicleAlert(
        id=r.id,
        vehicle_id=r.vehicle_id,
        trip_id=r.trip_id,
        kind=AlertKind(r.kind),
        value=r.value,
        location=location,
        status=AlertStatus(r.status),
        opened_at=as_utc(r.opened_at),
        updated_at=as_utc(r.updated_at),
        resolved_at=as_utc(r.resolved_at) if r.resolved_at else None,
        resolved_by=r.resolved_by,
        resolution_note=r.resolution_note,
        zone_id=r.zone_id,
    )


def _apply(alert: VehicleAlert, r: VehicleAlertRecord) -> None:
    """Copia el estado de la alerta a la fila."""
    r.vehicle_id = alert.vehicle_id
    r.trip_id = alert.trip_id
    r.kind = alert.kind.value
    r.status = alert.status.value
    r.value = alert.value
    r.latitude = alert.location.latitude if alert.location else None
    r.longitude = alert.location.longitude if alert.location else None
    r.opened_at = alert.opened_at
    r.updated_at = alert.updated_at
    r.resolved_at = alert.resolved_at
    r.resolved_by = alert.resolved_by
    r.resolution_note = alert.resolution_note
    r.zone_id = alert.zone_id


class SqlAlchemyVehicleAlertRepository(VehicleAlertRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, alert: VehicleAlert) -> None:
        record = self._session.get(VehicleAlertRecord, alert.id)
        if record is None:
            record = VehicleAlertRecord(id=alert.id)
            self._session.add(record)
        _apply(alert, record)

    def get(self, alert_id: UUID, for_update: bool = False) -> VehicleAlert | None:
        query = select(VehicleAlertRecord).where(VehicleAlertRecord.id == alert_id)
        if for_update:
            # Bloqueo de fila en PostgreSQL: dos administradores no la cierran a la vez.
            query = query.with_for_update()
        record = self._session.scalar(query)
        return _to_domain(record) if record else None

    def open_of(self, vehicle_id: UUID) -> dict[AlertKind, VehicleAlert]:
        rows = self._session.scalars(
            select(VehicleAlertRecord).where(
                VehicleAlertRecord.vehicle_id == vehicle_id, VehicleAlertRecord.status == AlertStatus.OPEN.value
            )
        )
        return {alert.kind: alert for alert in map(_to_domain, rows)}

    def open_of_kind(self, kind: AlertKind) -> list[VehicleAlert]:
        rows = self._session.scalars(
            select(VehicleAlertRecord).where(
                VehicleAlertRecord.kind == kind.value, VehicleAlertRecord.status == AlertStatus.OPEN.value
            )
        )
        return [_to_domain(r) for r in rows]

    def find(self, criteria: AlertFilter) -> list[VehicleAlert]:
        query = select(VehicleAlertRecord)
        if criteria.status is not None:
            query = query.where(VehicleAlertRecord.status == criteria.status.value)
        if criteria.kind is not None:
            query = query.where(VehicleAlertRecord.kind == criteria.kind.value)
        if criteria.vehicle_id is not None:
            query = query.where(VehicleAlertRecord.vehicle_id == criteria.vehicle_id)
        query = query.order_by(VehicleAlertRecord.opened_at.desc()).limit(criteria.limit).offset(criteria.offset)
        return [_to_domain(r) for r in self._session.scalars(query)]


class SqlAlchemyRiskZoneRepository(RiskZoneRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, zone: RiskZone) -> None:
        record = self._session.get(RiskZoneRecord, zone.id)
        if record is None:
            record = RiskZoneRecord(id=zone.id, created_by=zone.created_by, created_at=zone.created_at)
            self._session.add(record)
        record.name = zone.name
        record.description = zone.description
        record.latitude = zone.center.latitude
        record.longitude = zone.center.longitude
        record.radius_m = zone.radius_m
        record.level = zone.level.value
        record.active = zone.active

    def get(self, zone_id: UUID) -> RiskZone | None:
        record = self._session.get(RiskZoneRecord, zone_id)
        return _zone(record) if record else None

    def zones(self, include_inactive: bool = False) -> list[RiskZone]:
        query = select(RiskZoneRecord).order_by(RiskZoneRecord.name)
        if not include_inactive:
            query = query.where(RiskZoneRecord.active.is_(True))
        return [_zone(r) for r in self._session.scalars(query)]


def _zone(r: RiskZoneRecord) -> RiskZone:
    """Convierte una fila en el objeto de dominio RiskZone."""
    return RiskZone(
        id=r.id,
        name=r.name,
        description=r.description,
        center=GeoPoint(r.latitude, r.longitude),
        radius_m=r.radius_m,
        level=RiskLevel(r.level),
        active=r.active,
        created_by=r.created_by,
        created_at=as_utc(r.created_at),
    )
