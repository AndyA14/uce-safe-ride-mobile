"""Adaptadores hacia otros contextos (capa anticorrupción).

Leen con la misma sesión de la petición y solo devuelven lo que safety necesita: ids del
viaje y una coordenada. Así safety no depende de los modelos internos de trips o tracking.
"""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.fleet.infrastructure.orm import DriverRecord, VehicleRecord
from app.contexts.fleet.infrastructure.repository import SqlAlchemyDriverRepository
from app.contexts.identity.infrastructure.orm import UserRecord
from app.contexts.safety.application.ports import SharedTripView
from app.contexts.safety.domain.model import TripSnapshot
from app.contexts.tracking.infrastructure.repository import SqlAlchemyPositionRepository
from app.contexts.transit.infrastructure.orm import RouteRecord
from app.contexts.trips.application.services import STALE_SCHEDULED_TRIP
from app.contexts.trips.domain.model import Trip, TripStatus
from app.contexts.trips.domain.repository import TripFilter
from app.contexts.trips.infrastructure.repository import SqlAlchemyTripRepository
from app.shared.domain.geo import GeoPoint
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now


def _snapshot(trip: Trip | None) -> TripSnapshot | None:
    """Copia de un viaje de trips solo con los ids que guarda la incidencia."""
    if trip is None:
        return None
    return TripSnapshot(trip_id=trip.id, route_id=trip.route_id, vehicle_id=trip.vehicle_id)


class TripsTripLocator:
    """Busca el viaje actual de quien reporta en el contexto trips."""

    def __init__(self, session: Session) -> None:
        self._trips = SqlAlchemyTripRepository(session)
        # Un conductor de fleet está ligado a una cuenta de usuario de identity.
        self._drivers = SqlAlchemyDriverRepository(session)

    def current_trip_of(self, user_id: UUID, role: Role) -> TripSnapshot | None:
        if role == Role.DRIVER:
            return self._driver_trip(user_id)
        if role == Role.STUDENT:
            # Viaje en curso o próximo con reserva activa; ignora reservas de viajes vencidos
            # con el mismo criterio que usa trips.
            trip = self._trips.with_active_reservation_of(user_id, scheduled_since=utc_now() - STALE_SCHEDULED_TRIP)
            return _snapshot(trip)
        return None

    def _driver_trip(self, user_id: UUID) -> TripSnapshot | None:
        """Viaje en curso del conductor (si todavía no arrancó, no se asocia ninguno)."""
        driver = self._drivers.get_by_user(user_id)
        if driver is None:
            return None
        trips = self._trips.find(TripFilter(driver_id=driver.id, statuses=(TripStatus.IN_PROGRESS,), limit=1))
        return _snapshot(trips[0] if trips else None)


class TrackingLastKnownPosition:
    """Última posición GPS registrada para un viaje en el contexto tracking."""

    def __init__(self, session: Session) -> None:
        self._positions = SqlAlchemyPositionRepository(session)

    def of_trip(self, trip_id: UUID) -> GeoPoint | None:
        report = self._positions.latest_for_trip(trip_id)
        return report.location if report else None


class TripsShareableTrips:
    """Arma la vista del viaje compartido con datos de trips, transit, fleet y tracking."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self._trips = SqlAlchemyTripRepository(session)
        self._positions = SqlAlchemyPositionRepository(session)

    def view_of(self, trip_id: UUID) -> SharedTripView | None:
        trip = self._trips.get(trip_id)
        if trip is None:
            return None
        route_name = self._session.scalar(select(RouteRecord.name).where(RouteRecord.id == trip.route_id))
        vehicle = self._session.execute(
            select(VehicleRecord.plate, VehicleRecord.model).where(VehicleRecord.id == trip.vehicle_id)
        ).first()
        driver_name = self._session.scalar(select(DriverRecord.full_name).where(DriverRecord.id == trip.driver_id))
        latest = self._positions.latest_for_trip(trip_id)
        return SharedTripView(
            trip_id=trip.id,
            status=trip.status.value,
            departure=trip.scheduled_departure,
            route_name=route_name or "Ruta UCE",
            vehicle_plate=vehicle[0] if vehicle else "sin placa",
            vehicle_model=vehicle[1] if vehicle else None,
            driver_name=driver_name or "Conductor UCE",
            riders={r.student_id: r.status.value for r in trip.reservations},
            last_location=latest.location if latest else None,
            last_position_at=latest.received_at if latest else None,
        )


class IdentityStudentNames:
    """Nombre completo del estudiante en identity."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def name_of(self, user_id: UUID) -> str | None:
        return self._session.scalar(select(UserRecord.full_name).where(UserRecord.id == user_id))
