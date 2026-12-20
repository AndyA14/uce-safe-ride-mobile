"""Casos de uso del chequeo previo."""

from datetime import datetime
from uuid import UUID

from app.contexts.inspections.application.ports import CheckTrip, CheckTrips, VehicleDevices
from app.contexts.inspections.domain.model import (
    PreTripCheck,
    SensorKind,
    SensorReading,
    VisualItem,
    sensor_status,
)
from app.contexts.inspections.domain.repository import CheckFilter, PreTripCheckRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import BusinessRuleViolation, NotFound, PermissionDenied
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now
from app.shared.security.tokens import TokenClaims

# Qué tipo de equipo IoT responde por cada sensor de la pantalla.
DEVICE_FOR_SENSOR = {
    SensorKind.GPS: "GPS_TRACKER",
    SensorKind.CAMERA: "CAMERA",
    SensorKind.SPEED_SENSOR: "SPEED_SENSOR",
    SensorKind.CONNECTIVITY: "GATEWAY",
}


class PreTripCheckService:
    def __init__(
        self,
        checks: PreTripCheckRepository,
        trips: CheckTrips,
        devices: VehicleDevices,
        uow: UnitOfWork,
    ) -> None:
        self._checks = checks
        self._trips = trips
        self._devices = devices
        self._uow = uow

    def preview(self, actor: TokenClaims, trip_id: UUID) -> tuple[list[SensorReading], PreTripCheck | None]:
        """Lo que muestra la pantalla al abrirse: sensores en este momento y el último chequeo."""
        trip = self._trip(trip_id)
        if actor.role != Role.ADMIN:
            self._ensure_assigned_driver(actor, trip)
        return self.sensors_of(trip.vehicle_id), self._checks.latest_for_trip(trip_id)

    def perform(
        self, actor: TokenClaims, trip_id: UUID, failed_items: set[VisualItem], note: str | None
    ) -> PreTripCheck:
        """El conductor confirma la revisión visual; los sensores se toman solos."""
        trip = self._trip(trip_id)
        self._ensure_assigned_driver(actor, trip)
        if trip.status != "SCHEDULED":
            raise BusinessRuleViolation("El chequeo previo se hace antes de iniciar el viaje")
        check = PreTripCheck.perform(
            trip_id=trip.trip_id,
            vehicle_id=trip.vehicle_id,
            driver_id=trip.driver_id,
            sensors=self.sensors_of(trip.vehicle_id),
            failed_items=failed_items,
            note=note,
        )
        self._checks.save(check)
        self._uow.track(check)
        self._uow.commit()
        return check

    def history(self, criteria: CheckFilter) -> list[PreTripCheck]:
        """Historial de chequeos para la central."""
        return self._checks.find(criteria)

    def sensors_of(self, vehicle_id: UUID, now: datetime | None = None) -> list[SensorReading]:
        """Estado de cada sensor del bus según la última señal de sus equipos."""
        now = now or utc_now()
        signals = self._devices.last_signals(vehicle_id)
        readings = []
        for kind in SensorKind:
            status, last_seen = sensor_status(signals.get(DEVICE_FOR_SENSOR[kind], []), now)
            readings.append(SensorReading(kind=kind, status=status, last_seen_at=last_seen))
        return readings

    def _trip(self, trip_id: UUID) -> CheckTrip:
        trip = self._trips.trip_for_check(trip_id)
        if trip is None:
            raise NotFound("Viaje no encontrado")
        return trip

    @staticmethod
    def _ensure_assigned_driver(actor: TokenClaims, trip: CheckTrip) -> None:
        if actor.user_id != trip.driver_user_id:
            raise PermissionDenied("Solo el conductor asignado puede hacer el chequeo previo")
