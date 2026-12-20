"""Adaptadores hacia otros contextos (capa anticorrupción).

Leen con la misma sesión y solo devuelven lo que monitoring necesita, así este contexto
no depende de los modelos internos de trips, tracking o fleet.
"""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.fleet.infrastructure.orm import VehicleRecord
from app.contexts.monitoring.application.ports import ActiveTrip
from app.contexts.tracking.infrastructure.repository import SqlAlchemyPositionRepository
from app.contexts.trips.domain.model import TripStatus
from app.contexts.trips.infrastructure.orm import TripRecord
from app.shared.domain.time import as_utc


class TripsActiveTrips:
    """Viajes en curso (trips) con su última posición (tracking)."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self._positions = SqlAlchemyPositionRepository(session)

    def in_progress(self) -> list[ActiveTrip]:
        rows = self._session.execute(
            select(TripRecord.id, TripRecord.vehicle_id, TripRecord.started_at).where(
                TripRecord.status == TripStatus.IN_PROGRESS.value, TripRecord.started_at.is_not(None)
            )
        ).all()
        trips = []
        # Una consulta por viaje en curso: son pocos a la vez (uno por bus en ruta).
        for trip_id, vehicle_id, started_at in rows:
            latest = self._positions.latest_for_trip(trip_id)
            trips.append(
                ActiveTrip(
                    trip_id=trip_id,
                    vehicle_id=vehicle_id,
                    started_at=as_utc(started_at),
                    # Hora del servidor al recibirla: la del GPS puede venir desfasada.
                    last_signal_at=latest.received_at if latest else None,
                    last_location=latest.location if latest else None,
                )
            )
        return trips


class FleetVehiclePlates:
    """Placas de los buses leídas de fleet."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def plates_of(self, vehicle_ids: set[UUID]) -> dict[UUID, str]:
        if not vehicle_ids:
            return {}
        rows = self._session.execute(
            select(VehicleRecord.id, VehicleRecord.plate).where(VehicleRecord.id.in_(vehicle_ids))
        ).all()
        return dict(rows)
