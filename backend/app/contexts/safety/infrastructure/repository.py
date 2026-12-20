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
from app.contexts.safety.domain.repository import (
    IncidentFilter,
    IncidentRepository,
    TripShareRepository,
    TrustedContactRepository,
)
from app.contexts.safety.domain.sharing import TripShare, TrustedContact
from app.contexts.safety.infrastructure.orm import IncidentRecord, TripShareRecord, TrustedContactRecord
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


def _contact(r: TrustedContactRecord) -> TrustedContact:
    """Fila de la tabla convertida en TrustedContact."""
    return TrustedContact(
        id=r.id,
        owner_id=r.owner_id,
        name=r.name,
        phone=r.phone,
        relationship=r.relationship,
        notify_on_sos=r.notify_on_sos,
        created_at=as_utc(r.created_at),
    )


class SqlAlchemyTrustedContactRepository(TrustedContactRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, contact: TrustedContact) -> None:
        record = self._session.get(TrustedContactRecord, contact.id)
        if record is None:
            record = TrustedContactRecord(id=contact.id, owner_id=contact.owner_id, created_at=contact.created_at)
            self._session.add(record)
        record.name = contact.name
        record.phone = contact.phone
        record.relationship = contact.relationship
        record.notify_on_sos = contact.notify_on_sos

    def delete(self, contact: TrustedContact) -> None:
        record = self._session.get(TrustedContactRecord, contact.id)
        if record is not None:
            self._session.delete(record)

    def get(self, contact_id: UUID) -> TrustedContact | None:
        record = self._session.get(TrustedContactRecord, contact_id)
        return _contact(record) if record else None

    def of_owner(self, owner_id: UUID) -> list[TrustedContact]:
        rows = self._session.scalars(
            select(TrustedContactRecord)
            .where(TrustedContactRecord.owner_id == owner_id)
            .order_by(TrustedContactRecord.created_at, TrustedContactRecord.id)
        )
        return [_contact(r) for r in rows]


def _share(r: TripShareRecord) -> TripShare:
    """Fila de la tabla convertida en TripShare."""
    return TripShare(
        id=r.id,
        owner_id=r.owner_id,
        trip_id=r.trip_id,
        token_hash=r.token_hash,
        created_at=as_utc(r.created_at),
        expires_at=as_utc(r.expires_at),
        revoked_at=as_utc(r.revoked_at) if r.revoked_at else None,
        created_by_sos=r.created_by_sos,
    )


class SqlAlchemyTripShareRepository(TripShareRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, share: TripShare) -> None:
        record = self._session.get(TripShareRecord, share.id)
        if record is None:
            record = TripShareRecord(
                id=share.id,
                owner_id=share.owner_id,
                trip_id=share.trip_id,
                token_hash=share.token_hash,
                created_at=share.created_at,
                expires_at=share.expires_at,
                created_by_sos=share.created_by_sos,
            )
            self._session.add(record)
        # Lo único que cambia después de crearlo es el corte.
        record.revoked_at = share.revoked_at

    def by_token_hash(self, token_hash: str) -> TripShare | None:
        record = self._session.scalars(select(TripShareRecord).where(TripShareRecord.token_hash == token_hash)).first()
        return _share(record) if record else None

    def active_of(self, owner_id: UUID, trip_id: UUID, now: datetime) -> list[TripShare]:
        rows = self._session.scalars(
            select(TripShareRecord).where(
                TripShareRecord.owner_id == owner_id,
                TripShareRecord.trip_id == trip_id,
                TripShareRecord.revoked_at.is_(None),
                TripShareRecord.expires_at > now,
            )
        )
        return [_share(r) for r in rows]
