"""Repositorio de incidencias con SQLAlchemy."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import case, select
from sqlalchemy.orm import Session

from app.contexts.safety.domain.model import (
    ACTIVE_STATUSES,
    Incident,
    IncidentKind,
    IncidentStatus,
    TripSnapshot,
)
from app.contexts.safety.domain.repository import IncidentFilter, IncidentRepository
from app.contexts.safety.infrastructure.orm import IncidentRecord
from app.shared.domain.geo import GeoPoint
from app.shared.domain.roles import Role
from app.shared.domain.time import as_utc

# Valores de texto de los estados activos, para usarlos en las consultas.
_ACTIVE = tuple(s.value for s in ACTIVE_STATUSES)


def _opt(value: datetime | None) -> datetime | None:
    """Normaliza a UTC una fecha que puede ser nula (SQLite la devuelve sin zona horaria)."""
    return as_utc(value) if value else None


def _to_domain(r: IncidentRecord) -> Incident:
    """Convierte una fila de la tabla en el objeto de dominio Incident."""
    location = GeoPoint(r.latitude, r.longitude) if r.latitude is not None and r.longitude is not None else None
    # Los tres ids del viaje se guardan juntos: si hay trip_id, también hay ruta y bus.
    trip = (
        TripSnapshot(trip_id=r.trip_id, route_id=r.route_id, vehicle_id=r.vehicle_id)
        if r.trip_id and r.route_id and r.vehicle_id
        else None
    )
    return Incident(
        id=r.id,
        reporter_id=r.reporter_id,
        reporter_role=Role(r.reporter_role),
        kind=IncidentKind(r.kind),
        description=r.description,
        location=location,
        trip=trip,
        status=IncidentStatus(r.status),
        reported_at=as_utc(r.reported_at),
        acknowledged_by=r.acknowledged_by,
        acknowledged_at=_opt(r.acknowledged_at),
        resolved_by=r.resolved_by,
        resolved_at=_opt(r.resolved_at),
        resolution_note=r.resolution_note,
        cancelled_at=_opt(r.cancelled_at),
    )


def _apply(record: IncidentRecord, i: Incident) -> IncidentRecord:
    """Copia los datos del objeto de dominio en la fila de la tabla."""
    record.reporter_id = i.reporter_id
    record.reporter_role = i.reporter_role.value
    record.kind = i.kind.value
    record.description = i.description
    record.latitude = i.location.latitude if i.location else None
    record.longitude = i.location.longitude if i.location else None
    record.trip_id = i.trip.trip_id if i.trip else None
    record.route_id = i.trip.route_id if i.trip else None
    record.vehicle_id = i.trip.vehicle_id if i.trip else None
    record.status = i.status.value
    record.reported_at = i.reported_at
    record.acknowledged_by = i.acknowledged_by
    record.acknowledged_at = i.acknowledged_at
    record.resolved_by = i.resolved_by
    record.resolved_at = i.resolved_at
    record.resolution_note = i.resolution_note
    record.cancelled_at = i.cancelled_at
    return record


class SqlAlchemyIncidentRepository(IncidentRepository):
    """Implementación con SQLAlchemy del repositorio de incidencias."""

    def __init__(self, session: Session) -> None:
        # Sesión de la petición; el commit lo hace la unidad de trabajo.
        self._session = session

    def save(self, incident: Incident) -> None:
        # Si la fila ya existe se actualiza; si no, se crea con el mismo id.
        record = self._session.get(IncidentRecord, incident.id) or IncidentRecord(id=incident.id)
        self._session.add(_apply(record, incident))

    def get(self, incident_id: UUID, for_update: bool = False) -> Incident | None:
        query = select(IncidentRecord).where(IncidentRecord.id == incident_id)
        if for_update:
            # Bloqueo de fila en PostgreSQL: dos administradores no cambian el estado a la vez.
            query = query.with_for_update()
        record = self._session.scalar(query)
        return _to_domain(record) if record else None

    def find(self, criteria: IncidentFilter) -> list[Incident]:
        query = select(IncidentRecord)
        if criteria.statuses:
            query = query.where(IncidentRecord.status.in_([s.value for s in criteria.statuses]))
        if criteria.kinds:
            query = query.where(IncidentRecord.kind.in_([k.value for k in criteria.kinds]))
        if criteria.trip_id:
            query = query.where(IncidentRecord.trip_id == criteria.trip_id)
        # Orden del panel: 0 = SOS todavía activo (va arriba), 1 = todo lo demás.
        urgent_first = case(
            (
                (IncidentRecord.kind == IncidentKind.SOS.value) & IncidentRecord.status.in_(_ACTIVE),
                0,
            ),
            else_=1,
        )
        query = (
            query.order_by(urgent_first, IncidentRecord.reported_at.desc(), IncidentRecord.id)
            .limit(criteria.limit)
            .offset(criteria.offset)
        )
        return [_to_domain(r) for r in self._session.scalars(query)]

    def of_reporter(self, reporter_id: UUID, limit: int = 50) -> list[Incident]:
        query = (
            select(IncidentRecord)
            .where(IncidentRecord.reporter_id == reporter_id)
            .order_by(IncidentRecord.reported_at.desc())
            .limit(limit)
        )
        return [_to_domain(r) for r in self._session.scalars(query)]

    def active_sos_of(self, reporter_id: UUID) -> Incident | None:
        query = (
            select(IncidentRecord)
            .where(
                IncidentRecord.reporter_id == reporter_id,
                IncidentRecord.kind == IncidentKind.SOS.value,
                IncidentRecord.status.in_(_ACTIVE),
            )
            .order_by(IncidentRecord.reported_at.desc())
            .limit(1)
        )
        record = self._session.scalar(query)
        return _to_domain(record) if record else None
