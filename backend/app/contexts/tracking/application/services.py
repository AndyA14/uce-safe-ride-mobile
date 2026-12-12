from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.contexts.tracking.application.ports import StopLocator, TripDirectory
from app.contexts.tracking.domain.model import (
    Eta,
    EtaEstimator,
    PositionReport,
    PositionSource,
)
from app.contexts.tracking.domain.repository import PositionRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import BusinessRuleViolation, NotFound, PermissionDenied
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import utc_now


@dataclass(frozen=True)
class PositionInput:
    location: GeoPoint
    speed_kmh: float | None = None
    heading: float | None = None
    recorded_at: datetime | None = None


class TrackingService:
    def __init__(
        self,
        positions: PositionRepository,
        trips: TripDirectory,
        stops: StopLocator,
        uow: UnitOfWork,
        estimator: EtaEstimator | None = None,
    ) -> None:
        self._positions = positions
        self._trips = trips
        self._stops = stops
        self._uow = uow
        self._estimator = estimator or EtaEstimator()

    def record_from_driver(self, driver_user_id: UUID, trip_id: UUID, data: PositionInput) -> PositionReport:
        trip = self._trips.snapshot(trip_id)
        if trip is None:
            raise NotFound("Viaje no encontrado")
        if trip.driver_user_id != driver_user_id:
            raise PermissionDenied("Solo el conductor asignado envía la ubicación del viaje")
        if not trip.in_progress:
            raise BusinessRuleViolation("El viaje no está en curso")
        return self._store(trip.vehicle_id, trip.trip_id, data, PositionSource.DRIVER_APP)

    def record_from_vehicle(self, vehicle_id: UUID, data: PositionInput) -> PositionReport:
        """Lectura de un sensor IoT. Se asocia al viaje en curso del vehículo, si lo hay."""
        trip = self._trips.in_progress_for_vehicle(vehicle_id)
        return self._store(vehicle_id, trip.trip_id if trip else None, data, PositionSource.DEVICE)

    def latest_for_trip(self, trip_id: UUID) -> PositionReport:
        report = self._positions.latest_for_trip(trip_id)
        if report is None:
            raise NotFound("Todavía no hay ubicación para este viaje")
        return report

    def latest_for_vehicle(self, vehicle_id: UUID) -> PositionReport:
        report = self._positions.latest_for_vehicle(vehicle_id)
        if report is None:
            raise NotFound("Todavía no hay ubicación para este vehículo")
        return report

    def history(self, trip_id: UUID, limit: int = 200) -> list[PositionReport]:
        return self._positions.history_for_trip(trip_id, limit)

    def eta_to_stop(self, trip_id: UUID, stop_id: UUID) -> Eta:
        target = self._stops.location_of(stop_id)
        if target is None:
            raise NotFound("Parada no encontrada")
        return self._estimator.estimate(self.latest_for_trip(trip_id), target)

    def _store(
        self, vehicle_id: UUID, trip_id: UUID | None, data: PositionInput, source: PositionSource
    ) -> PositionReport:
        report = PositionReport(
            vehicle_id=vehicle_id,
            trip_id=trip_id,
            location=data.location,
            speed_kmh=data.speed_kmh,
            heading=data.heading,
            recorded_at=data.recorded_at or utc_now(),
            source=source,
        )
        self._positions.add(report)
        self._uow.commit()
        return report
