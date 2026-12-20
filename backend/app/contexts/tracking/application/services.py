from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.contexts.tracking.application.ports import StopLocator, TripDirectory, TripSnapshot
from app.contexts.tracking.domain.events import PositionRecorded
from app.contexts.tracking.domain.model import (
    ArrivalAlert,
    Eta,
    EtaEstimator,
    PositionReport,
    PositionSource,
    is_close_enough,
    position_recorded,
)
from app.contexts.tracking.domain.repository import ArrivalAlertRepository, PositionRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import BusinessRuleViolation, ConcurrentWriteConflict, NotFound, PermissionDenied
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import utc_now


@dataclass(frozen=True)
class PositionInput:
    location: GeoPoint
    speed_kmh: float | None = None
    heading: float | None = None
    recorded_at: datetime | None = None
    # Batería del equipo que envía (sensor GPS o celular del conductor), de 0 a 100. No se
    # guarda con la posición: solo viaja en el evento para las alertas de batería baja.
    battery_pct: int | None = None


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
        return self._store(trip.vehicle_id, trip, data, PositionSource.DRIVER_APP)

    def record_from_vehicle(self, vehicle_id: UUID, data: PositionInput) -> PositionReport:
        """Lectura de un sensor IoT. Se asocia al viaje en curso del vehículo, si lo hay."""
        trip = self._trips.in_progress_for_vehicle(vehicle_id)
        return self._store(vehicle_id, trip, data, PositionSource.DEVICE)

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
        self, vehicle_id: UUID, trip: TripSnapshot | None, data: PositionInput, source: PositionSource
    ) -> PositionReport:
        report = PositionReport(
            vehicle_id=vehicle_id,
            trip_id=trip.trip_id if trip else None,
            location=data.location,
            speed_kmh=data.speed_kmh,
            heading=data.heading,
            recorded_at=data.recorded_at or utc_now(),
            source=source,
        )
        self._positions.add(report)
        if trip is not None:
            # Al confirmar se publica el evento: así se revisa si el bus está por llegar a
            # alguna parada (ArrivalWatcher) sin retrasar esta respuesta si eso falla.
            report.record(position_recorded(report, trip.route_id, data.battery_pct))
            self._uow.track(report)
        self._uow.commit()
        return report


class ArrivalWatcher:
    """Avisa a cada estudiante cuando su bus está a 5 minutos o menos de su parada.

    Se ejecuta con cada posición de un viaje en curso (evento PositionRecorded). Cada
    estudiante recibe el aviso una sola vez por viaje.
    """

    def __init__(
        self,
        alerts: ArrivalAlertRepository,
        trips: TripDirectory,
        stops: StopLocator,
        uow: UnitOfWork,
        estimator: EtaEstimator | None = None,
    ) -> None:
        # Avisos ya enviados, reservas del viaje y ubicación de las paradas.
        self._alerts = alerts
        self._trips = trips
        self._stops = stops
        self._uow = uow
        # Mismo cálculo de llegada que GET /tracking/trips/{id}/eta.
        self._estimator = estimator or EtaEstimator()

    def check(self, event: PositionRecorded) -> list[ArrivalAlert]:
        """Revisa la nueva posición y crea los avisos que correspondan. Devuelve los creados."""
        waiting = self._trips.waiting_passengers(event.trip_id)
        if not waiting:
            return []
        already = self._alerts.students_alerted(event.trip_id)
        created: list[ArrivalAlert] = []
        for passenger in waiting:
            if passenger.student_id in already:
                continue
            target = self._stops.location_of(passenger.stop_id)
            if target is None:
                continue
            eta = self._estimator.estimate_from(event.location, event.speed_kmh, target)
            if not is_close_enough(eta):
                continue
            alert = ArrivalAlert.issue(
                trip_id=event.trip_id,
                route_id=event.route_id,
                student_id=passenger.student_id,
                stop_id=passenger.stop_id,
                eta=eta,
            )
            self._alerts.add(alert)
            self._uow.track(alert)
            created.append(alert)
        if not created:
            return []
        try:
            self._uow.commit()
        except ConcurrentWriteConflict:
            # Otra posición del mismo bus, procesada al mismo tiempo, ya guardó el aviso:
            # el índice único evitó el duplicado y no hay nada más que hacer.
            return []
        return created
