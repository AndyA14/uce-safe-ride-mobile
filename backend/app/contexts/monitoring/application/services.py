"""Casos de uso del monitoreo de la flota."""

import logging
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.contexts.monitoring.application.ports import ActiveTrips, VehiclePlates
from app.contexts.monitoring.domain.model import (
    AlertKind,
    VehicleAlert,
    battery_recovered,
    is_low_battery,
    is_speeding,
    silent_minutes,
    speed_back_to_normal,
)
from app.contexts.monitoring.domain.repository import AlertFilter, RiskZoneRepository, VehicleAlertRepository
from app.contexts.monitoring.domain.risk_zones import worst_zone_at
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import ConcurrentWriteConflict, NotFound
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import utc_now

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PositionReading:
    """Lo que interesa de una posición GPS recién guardada."""

    vehicle_id: UUID
    trip_id: UUID | None
    location: GeoPoint
    speed_kmh: float | None
    battery_pct: int | None


class AlertDetector:
    """Revisa cada posición que llega y abre, actualiza o cierra las alertas del bus."""

    def __init__(
        self, alerts: VehicleAlertRepository, uow: UnitOfWork, zones: RiskZoneRepository | None = None
    ) -> None:
        self._alerts = alerts
        self._uow = uow
        # Zonas de riesgo (sin repositorio no se revisan).
        self._zones = zones

    def check(self, reading: PositionReading, now: datetime | None = None) -> None:
        now = now or utc_now()
        open_alerts = self._alerts.open_of(reading.vehicle_id)
        changed: list[VehicleAlert] = []

        # Llegó una posición: si el GPS estaba sin señal, ya volvió.
        if gps := open_alerts.get(AlertKind.GPS_LOST):
            gps.resolve_automatically(now)
            changed.append(gps)

        if is_speeding(reading.speed_kmh):
            changed.append(self._raise_or_observe(open_alerts, AlertKind.SPEEDING, reading.speed_kmh, reading, now))
        elif speed_back_to_normal(reading.speed_kmh) and (speeding := open_alerts.get(AlertKind.SPEEDING)):
            speeding.resolve_automatically(now)
            changed.append(speeding)

        if is_low_battery(reading.battery_pct):
            changed.append(
                self._raise_or_observe(open_alerts, AlertKind.LOW_BATTERY, reading.battery_pct, reading, now)
            )
        elif battery_recovered(reading.battery_pct) and (battery := open_alerts.get(AlertKind.LOW_BATTERY)):
            battery.resolve_automatically(now)
            changed.append(battery)

        if self._zones is not None and reading.trip_id is not None:
            if zone_alert := self._check_zones(open_alerts.get(AlertKind.RISK_ZONE), reading, now):
                changed.append(zone_alert)

        if changed:
            _persist(self._alerts, self._uow, changed)

    def _check_zones(
        self, current: VehicleAlert | None, reading: PositionReading, now: datetime
    ) -> VehicleAlert | None:
        """Abre, actualiza o cierra la alerta de zona de riesgo del bus. Devuelve la que cambió."""
        zones = self._zones.active()
        zone = worst_zone_at(zones, reading.location)
        if zone is not None:
            if current is not None:
                current.enter_zone(zone.id, zone.level.rank, reading.location, now)
                return current
            return VehicleAlert.raise_new(
                vehicle_id=reading.vehicle_id,
                trip_id=reading.trip_id,
                kind=AlertKind.RISK_ZONE,
                value=zone.level.rank,
                location=reading.location,
                now=now,
                zone_id=zone.id,
                zone_name=zone.name,
            )
        if current is None:
            return None
        # Fuera de toda zona: se cierra solo si ya se alejó del borde de las zonas activas.
        if all(z.has_left(reading.location) for z in zones):
            current.resolve_automatically(now)
            return current
        return None

    @staticmethod
    def _raise_or_observe(
        open_alerts: dict[AlertKind, VehicleAlert],
        kind: AlertKind,
        value: float,
        reading: PositionReading,
        now: datetime,
    ) -> VehicleAlert:
        """Actualiza la alerta abierta de ese tipo o abre una nueva."""
        alert = open_alerts.get(kind)
        if alert is not None:
            alert.observe(value, reading.location, now)
            return alert
        return VehicleAlert.raise_new(
            vehicle_id=reading.vehicle_id,
            trip_id=reading.trip_id,
            kind=kind,
            value=value,
            location=reading.location,
            now=now,
        )


class GpsWatchdog:
    """Busca buses en viaje que dejaron de enviar su posición (se ejecuta cada minuto)."""

    def __init__(self, alerts: VehicleAlertRepository, trips: ActiveTrips, uow: UnitOfWork) -> None:
        self._alerts = alerts
        self._trips = trips
        self._uow = uow

    def sweep(self, now: datetime | None = None) -> None:
        now = now or utc_now()
        open_gps = {alert.vehicle_id: alert for alert in self._alerts.open_of_kind(AlertKind.GPS_LOST)}
        changed: list[VehicleAlert] = []
        active_vehicles = set()
        for trip in self._trips.in_progress():
            active_vehicles.add(trip.vehicle_id)
            # Si nunca envió posición, se cuenta desde que arrancó el viaje.
            minutes = silent_minutes(trip.last_signal_at or trip.started_at, now)
            alert = open_gps.get(trip.vehicle_id)
            if minutes is None:
                continue
            if alert is not None:
                alert.observe(minutes, trip.last_location, now)
                changed.append(alert)
            else:
                changed.append(
                    VehicleAlert.raise_new(
                        vehicle_id=trip.vehicle_id,
                        trip_id=trip.trip_id,
                        kind=AlertKind.GPS_LOST,
                        value=minutes,
                        location=trip.last_location,
                        now=now,
                    )
                )
        # Un bus que terminó su viaje ya no tiene por qué enviar posición: la alerta se cierra.
        for vehicle_id, alert in open_gps.items():
            if vehicle_id not in active_vehicles:
                alert.resolve_automatically(now)
                changed.append(alert)
        if changed:
            _persist(self._alerts, self._uow, changed)


class AlertService:
    """Lo que hace la central con las alertas (pantalla "Admin/Alertas")."""

    def __init__(self, alerts: VehicleAlertRepository, plates: VehiclePlates, uow: UnitOfWork) -> None:
        self._alerts = alerts
        self._plates = plates
        self._uow = uow

    def list(self, criteria: AlertFilter) -> tuple[list[VehicleAlert], dict[UUID, str]]:
        """Alertas y las placas de sus buses."""
        alerts = self._alerts.find(criteria)
        return alerts, self._plates.plates_of({a.vehicle_id for a in alerts})

    def get(self, alert_id: UUID) -> tuple[VehicleAlert, dict[UUID, str]]:
        alert = self._alerts.get(alert_id)
        if alert is None:
            raise NotFound("Alerta no encontrada")
        return alert, self._plates.plates_of({alert.vehicle_id})

    def resolve(self, admin_id: UUID, alert_id: UUID, note: str | None) -> tuple[VehicleAlert, dict[UUID, str]]:
        """Un administrador cierra la alerta con una nota opcional."""
        alert = self._alerts.get(alert_id, for_update=True)
        if alert is None:
            raise NotFound("Alerta no encontrada")
        alert.resolve_by(admin_id, note)
        self._alerts.save(alert)
        self._uow.commit()
        return alert, self._plates.plates_of({alert.vehicle_id})


def _persist(alerts: VehicleAlertRepository, uow: UnitOfWork, changed: list[VehicleAlert]) -> None:
    """Guarda las alertas y publica sus eventos al confirmar."""
    for alert in changed:
        alerts.save(alert)
        uow.track(alert)
    try:
        uow.commit()
    except ConcurrentWriteConflict:
        # Otra posición del mismo bus abrió la misma alerta a la vez: ya quedó registrada.
        logger.info("Alerta duplicada descartada: otra posición del bus la abrió al mismo tiempo")
