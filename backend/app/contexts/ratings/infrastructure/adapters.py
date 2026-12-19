"""Adaptadores hacia otros contextos (capa anticorrupción).

Leen con la misma sesión de la petición y solo devuelven lo que ratings necesita, así este
contexto no depende de los modelos internos de trips o fleet.
"""

from uuid import UUID

from sqlalchemy.orm import Session

from app.contexts.fleet.infrastructure.repository import SqlAlchemyDriverRepository
from app.contexts.ratings.domain.model import RiddenTrip
from app.contexts.trips.domain.model import ReservationStatus
from app.contexts.trips.infrastructure.repository import SqlAlchemyTripRepository


class TripsRideHistory:
    """Busca en trips si el estudiante hizo el viaje."""

    def __init__(self, session: Session) -> None:
        self._trips = SqlAlchemyTripRepository(session)

    def ridden_trip(self, student_id: UUID, trip_id: UUID) -> RiddenTrip | None:
        trip = self._trips.get(trip_id)
        if trip is None:
            return None
        # COMPLETED: subió y se bajó, o seguía a bordo cuando el conductor finalizó el viaje.
        ride = next(
            (
                r
                for r in trip.reservations
                if r.student_id == student_id and r.status == ReservationStatus.COMPLETED and r.finished_at
            ),
            None,
        )
        if ride is None:
            return None
        return RiddenTrip(
            trip_id=trip.id,
            route_id=trip.route_id,
            vehicle_id=trip.vehicle_id,
            driver_id=trip.driver_id,
            finished_at=ride.finished_at,
        )


class FleetDriverDirectory:
    """Consulta los conductores en fleet."""

    def __init__(self, session: Session) -> None:
        self._drivers = SqlAlchemyDriverRepository(session)

    def exists(self, driver_id: UUID) -> bool:
        return self._drivers.get(driver_id) is not None

    def driver_id_of_user(self, user_id: UUID) -> UUID | None:
        driver = self._drivers.get_by_user(user_id)
        return driver.id if driver else None
