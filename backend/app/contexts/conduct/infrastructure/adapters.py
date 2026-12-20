"""Adaptadores de solo lectura hacia trips, fleet, transit e identity."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.conduct.application.ports import TripContext
from app.contexts.fleet.infrastructure.orm import DriverRecord, VehicleRecord
from app.contexts.identity.infrastructure.orm import UserRecord
from app.contexts.transit.infrastructure.orm import RouteRecord
from app.contexts.trips.infrastructure.orm import ReservationRecord, TripRecord


class TripsPassengers:
    """Viaje, conductor y pasajeros, leídos de las tablas de trips, fleet y transit."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def trip_context(self, trip_id: UUID) -> TripContext | None:
        row = self._session.execute(
            select(
                DriverRecord.user_id, TripRecord.route_id, RouteRecord.name, TripRecord.vehicle_id, VehicleRecord.plate
            )
            .join(DriverRecord, DriverRecord.id == TripRecord.driver_id)
            .join(RouteRecord, RouteRecord.id == TripRecord.route_id)
            .join(VehicleRecord, VehicleRecord.id == TripRecord.vehicle_id)
            .where(TripRecord.id == trip_id)
        ).first()
        return TripContext(*row) if row else None

    def has_reservation(self, trip_id: UUID, student_id: UUID) -> bool:
        return self._reservation(trip_id, student_id) is not None

    def seat_of(self, trip_id: UUID, student_id: UUID) -> int | None:
        reservation = self._reservation(trip_id, student_id)
        return reservation.seat_number if reservation else None

    def _reservation(self, trip_id: UUID, student_id: UUID) -> ReservationRecord | None:
        return self._session.scalar(
            select(ReservationRecord)
            .where(ReservationRecord.trip_id == trip_id, ReservationRecord.student_id == student_id)
            .order_by(ReservationRecord.reserved_at.desc())
        )


class IdentityPeople:
    """Nombres de las cuentas (identity) y placas de los buses (fleet)."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def name_of(self, user_id: UUID) -> str | None:
        return self._session.scalar(select(UserRecord.full_name).where(UserRecord.id == user_id))

    def plate_of(self, vehicle_id: UUID) -> str | None:
        return self._session.scalar(select(VehicleRecord.plate).where(VehicleRecord.id == vehicle_id))
