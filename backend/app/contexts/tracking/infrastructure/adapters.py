from uuid import UUID

from sqlalchemy.orm import Session

from app.contexts.fleet.infrastructure.repository import SqlAlchemyDriverRepository
from app.contexts.tracking.application.ports import TripSnapshot, WaitingPassenger
from app.contexts.transit.infrastructure.repository import SqlAlchemyStopRepository
from app.contexts.trips.domain.model import ReservationStatus, Trip, TripStatus
from app.contexts.trips.infrastructure.repository import SqlAlchemyTripRepository
from app.shared.domain.geo import GeoPoint


class TripsDirectoryAdapter:
    def __init__(self, session: Session) -> None:
        self._trips = SqlAlchemyTripRepository(session)
        self._drivers = SqlAlchemyDriverRepository(session)

    def _snapshot(self, trip: Trip) -> TripSnapshot:
        driver = self._drivers.get(trip.driver_id)
        return TripSnapshot(
            trip_id=trip.id,
            route_id=trip.route_id,
            vehicle_id=trip.vehicle_id,
            driver_user_id=driver.user_id if driver else None,
            in_progress=trip.status == TripStatus.IN_PROGRESS,
        )

    def snapshot(self, trip_id: UUID) -> TripSnapshot | None:
        trip = self._trips.get(trip_id)
        return self._snapshot(trip) if trip else None

    def in_progress_for_vehicle(self, vehicle_id: UUID) -> TripSnapshot | None:
        trip = self._trips.in_progress_for_vehicle(vehicle_id)
        return self._snapshot(trip) if trip else None

    def waiting_passengers(self, trip_id: UUID) -> list[WaitingPassenger]:
        trip = self._trips.get(trip_id)
        if trip is None:
            return []
        # Solo reservas sin abordar y con parada elegida (sin parada no hay a dónde calcular).
        return [
            WaitingPassenger(student_id=r.student_id, stop_id=r.stop_id)
            for r in trip.reservations
            if r.status == ReservationStatus.RESERVED and r.stop_id is not None
        ]


class TransitStopLocator:
    def __init__(self, session: Session) -> None:
        self._stops = SqlAlchemyStopRepository(session)

    def location_of(self, stop_id: UUID) -> GeoPoint | None:
        stop = self._stops.get(stop_id)
        return stop.location if stop else None
