"""Modelo de las alertas automáticas (pantalla "Admin/Alertas", Monitoreo 24/7).

Las alertas no las reporta una persona: el sistema las detecta con los datos del bus.
- Exceso de velocidad: la posición GPS trae una velocidad mayor al límite urbano.
- GPS sin señal: un bus en viaje dejó de enviar su posición.
- Batería baja: el equipo que envía la posición informa poca batería.

Hay como máximo una alerta abierta por bus y tipo: mientras dura el problema se actualiza
la misma alerta (por ejemplo, la velocidad máxima alcanzada) en lugar de llenar la lista.
Se cierra sola cuando el dato vuelve a la normalidad, o la cierra un administrador.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from app.contexts.monitoring.domain.events import VehicleAlertRaised
from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import utc_now

# Límite de velocidad en zona urbana en Ecuador (km/h).
SPEED_LIMIT_KMH = 50.0
# La alerta de velocidad se cierra cuando el bus baja de este valor. Es menor al límite para
# que una velocidad que oscila alrededor de 50 no abra y cierre alertas sin parar.
SPEED_RESUME_KMH = 45.0
# Minutos sin posición para considerar que el GPS de un bus en viaje perdió la señal.
GPS_SILENCE = timedelta(minutes=5)
# La alerta de batería se abre por debajo de este porcentaje...
LOW_BATTERY_PCT = 20
# ...y se cierra cuando vuelve a este (con margen, por la misma razón que la velocidad).
BATTERY_OK_PCT = 30
# Largo máximo de la nota del administrador al cerrar una alerta.
MAX_NOTE_LENGTH = 500


class AlertKind(StrEnum):
    # "Bus 7 · exceso de velocidad".
    SPEEDING = "SPEEDING"
    # "Bus 3 · GPS sin señal".
    GPS_LOST = "GPS_LOST"
    # "Bus 9 · GPS con batería baja".
    LOW_BATTERY = "LOW_BATTERY"
    # "Bus 4 · en zona de riesgo" (ver risk_zones.py).
    RISK_ZONE = "RISK_ZONE"


class AlertStatus(StrEnum):
    # Pestaña "Abiertas".
    OPEN = "OPEN"
    # Pestaña "Resueltas".
    RESOLVED = "RESOLVED"


# Cómo se combina un valor nuevo con el que ya tiene la alerta abierta: interesa lo peor.
# Velocidad: la máxima. Minutos sin GPS: los más recientes (siempre crecen). Batería: la mínima.
_WORST = {
    AlertKind.SPEEDING: max,
    AlertKind.GPS_LOST: lambda _old, new: new,
    AlertKind.LOW_BATTERY: min,
    # Nivel de la zona (1 a 3): el más alto por el que pasó.
    AlertKind.RISK_ZONE: max,
}


@dataclass(kw_only=True, eq=False)
class VehicleAlert(AggregateRoot):
    """Alerta automática de un bus."""

    vehicle_id: UUID
    # Viaje que hacía el bus cuando se detectó (puede no tener).
    trip_id: UUID | None
    kind: AlertKind
    # Valor que disparó la alerta, actualizado al peor visto: km/h, minutos sin GPS o % de batería.
    value: float
    # Última ubicación conocida del bus cuando se detectó o actualizó.
    location: GeoPoint | None = None
    status: AlertStatus = AlertStatus.OPEN
    opened_at: datetime = field(default_factory=utc_now)
    # Última vez que se volvió a ver el problema.
    updated_at: datetime = field(default_factory=utc_now)
    resolved_at: datetime | None = None
    # Administrador que la cerró; None con la alerta resuelta significa que se cerró sola.
    resolved_by: UUID | None = None
    resolution_note: str | None = None
    # Zona de riesgo de la alerta RISK_ZONE (la de mayor nivel por la que pasó el bus).
    zone_id: UUID | None = None

    @classmethod
    def raise_new(
        cls,
        *,
        vehicle_id: UUID,
        trip_id: UUID | None,
        kind: AlertKind,
        value: float,
        location: GeoPoint | None = None,
        now: datetime | None = None,
        zone_id: UUID | None = None,
        zone_name: str | None = None,
    ) -> "VehicleAlert":
        """Abre una alerta y avisa a la central (evento VehicleAlertRaised)."""
        now = now or utc_now()
        alert = cls(
            vehicle_id=vehicle_id,
            trip_id=trip_id,
            kind=kind,
            value=value,
            location=location,
            opened_at=now,
            updated_at=now,
            zone_id=zone_id,
        )
        alert.record(
            VehicleAlertRaised(
                alert_id=alert.id,
                vehicle_id=vehicle_id,
                trip_id=trip_id,
                kind=kind.value,
                value=value,
                zone_name=zone_name,
            )
        )
        return alert

    @property
    def is_open(self) -> bool:
        return self.status == AlertStatus.OPEN

    @property
    def resolved_automatically(self) -> bool:
        """Si se cerró sola porque el dato volvió a la normalidad ("Resuelta automáticamente")."""
        return self.status == AlertStatus.RESOLVED and self.resolved_by is None

    def observe(self, value: float, location: GeoPoint | None = None, now: datetime | None = None) -> None:
        """El problema sigue: guarda el peor valor y la última ubicación. No vuelve a avisar."""
        if not self.is_open:
            return
        self.value = _WORST[self.kind](self.value, value)
        self.location = location or self.location
        self.updated_at = now or utc_now()

    def enter_zone(self, zone_id: UUID, level_rank: int, location: GeoPoint, now: datetime | None = None) -> None:
        """El bus sigue en zona de riesgo: si esta es de mayor nivel, la alerta pasa a ser de ella."""
        if self.is_open and level_rank > self.value:
            self.zone_id = zone_id
        self.observe(level_rank, location, now)

    def resolve_automatically(self, now: datetime | None = None) -> None:
        """El dato volvió a la normalidad: la alerta se cierra sola."""
        if self.is_open:
            self.status = AlertStatus.RESOLVED
            self.resolved_at = now or utc_now()

    def resolve_by(self, admin_id: UUID, note: str | None = None, now: datetime | None = None) -> None:
        """Un administrador la cierra (por ejemplo, después de llamar al conductor)."""
        if not self.is_open:
            raise BusinessRuleViolation("La alerta ya está resuelta")
        note = (note or "").strip() or None
        if note is not None and len(note) > MAX_NOTE_LENGTH:
            raise InvalidValue(f"La nota admite hasta {MAX_NOTE_LENGTH} caracteres")
        self.status = AlertStatus.RESOLVED
        self.resolved_at = now or utc_now()
        self.resolved_by = admin_id
        self.resolution_note = note


def is_speeding(speed_kmh: float | None) -> bool:
    return speed_kmh is not None and speed_kmh > SPEED_LIMIT_KMH


def speed_back_to_normal(speed_kmh: float | None) -> bool:
    return speed_kmh is not None and speed_kmh <= SPEED_RESUME_KMH


def is_low_battery(battery_pct: int | None) -> bool:
    return battery_pct is not None and battery_pct < LOW_BATTERY_PCT


def battery_recovered(battery_pct: int | None) -> bool:
    return battery_pct is not None and battery_pct >= BATTERY_OK_PCT


def silent_minutes(last_signal: datetime, now: datetime) -> float | None:
    """Minutos sin posición (con un decimal) si ya pasó el umbral; None si el GPS está bien."""
    silence = now - last_signal
    if silence < GPS_SILENCE:
        return None
    return round(silence.total_seconds() / 60, 1)
