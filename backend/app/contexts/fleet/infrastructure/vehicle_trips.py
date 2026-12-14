from uuid import UUID

from sqlalchemy.orm import Session

from app.contexts.trips.infrastructure.repository import SqlAlchemyTripRepository


class TripsVehicleTrips:
    """Adaptador (capa anticorrupción) hacia trips. Usa la misma sesión: el vehículo y sus
    viajes cambian de capacidad en una sola transacción."""

    def __init__(self, session: Session) -> None:
        self._trips = SqlAlchemyTripRepository(session)

    def limit_capacity_of_open_trips(self, vehicle_id: UUID, capacity: int) -> None:
        for trip in self._trips.open_trips_of_vehicle(vehicle_id):
            trip.limit_capacity(capacity)
            self._trips.save(trip)
