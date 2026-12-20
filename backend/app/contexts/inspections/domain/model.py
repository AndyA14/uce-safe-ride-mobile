"""Modelo del chequeo previo del bus.

Antes de salir, el conductor revisa la unidad desde la app:

- **Sensores** (automático): GPS, cámara de cabina, sensor de velocidad y conectividad 4G.
  Cada uno está ``OK`` si su equipo IoT dio señal en los últimos 10 minutos. Si el bus no
  tiene ese equipo, queda ``NOT_INSTALLED``. Un sensor caído es una advertencia y no
  impide salir: el celular del conductor también envía la posición.
- **Revisión visual** (la confirma el conductor): frenos, luces y llantas. Si falla una,
  el chequeo queda rechazado, el viaje no puede iniciar y se avisa a la central.

Un chequeo aprobado vale por 60 minutos: si el bus sale más tarde, hay que repetirlo.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from app.contexts.inspections.domain.events import PreTripCheckFailed
from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import InvalidValue
from app.shared.domain.time import utc_now

# Un equipo que no dio señal en este tiempo se considera desconectado.
SENSOR_FRESHNESS = timedelta(minutes=10)
# Tiempo que vale un chequeo aprobado para iniciar el viaje.
CHECK_VALIDITY = timedelta(minutes=60)
# Largo máximo de la observación del conductor.
MAX_NOTE_LENGTH = 500


class SensorKind(StrEnum):
    """Sensores que se revisan solos (filas de la pantalla)."""

    GPS = "GPS"
    CAMERA = "CAMERA"
    SPEED_SENSOR = "SPEED_SENSOR"
    # Conectividad 4G: el gateway (router) del bus.
    CONNECTIVITY = "CONNECTIVITY"


class SensorStatus(StrEnum):
    OK = "OK"
    # El bus tiene el equipo, pero no dio señal en los últimos 10 minutos.
    OFFLINE = "OFFLINE"
    # El bus no tiene ese equipo instalado (o está deshabilitado).
    NOT_INSTALLED = "NOT_INSTALLED"


class VisualItem(StrEnum):
    """Lo que el conductor revisa a simple vista ("Frenos, luces y llantas")."""

    BRAKES = "BRAKES"
    LIGHTS = "LIGHTS"
    TIRES = "TIRES"


class CheckResult(StrEnum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


@dataclass(frozen=True)
class SensorReading:
    """Estado de un sensor en el momento del chequeo."""

    kind: SensorKind
    status: SensorStatus
    # Última señal del equipo (None si nunca envió o no está instalado).
    last_seen_at: datetime | None = None


def sensor_status(last_signals: list[datetime | None], now: datetime) -> tuple[SensorStatus, datetime | None]:
    """Estado de un sensor a partir de la última señal de cada equipo de ese tipo.

    Basta con que un equipo esté al día (un bus puede tener dos cámaras).
    """
    if not last_signals:
        return SensorStatus.NOT_INSTALLED, None
    seen = [signal for signal in last_signals if signal is not None]
    latest = max(seen) if seen else None
    if latest is not None and now - latest <= SENSOR_FRESHNESS:
        return SensorStatus.OK, latest
    return SensorStatus.OFFLINE, latest


@dataclass(kw_only=True, eq=False)
class PreTripCheck(AggregateRoot):
    """Un chequeo previo hecho por el conductor para un viaje."""

    trip_id: UUID
    vehicle_id: UUID
    driver_id: UUID
    sensors: list[SensorReading]
    # Elementos de la revisión visual que el conductor marcó con falla.
    failed_items: frozenset[VisualItem] = frozenset()
    note: str | None = None
    result: CheckResult = CheckResult.APPROVED
    performed_at: datetime = field(default_factory=utc_now)

    @classmethod
    def perform(
        cls,
        *,
        trip_id: UUID,
        vehicle_id: UUID,
        driver_id: UUID,
        sensors: list[SensorReading],
        failed_items: set[VisualItem],
        note: str | None = None,
        now: datetime | None = None,
    ) -> "PreTripCheck":
        """Registra el chequeo. Con una falla visual queda rechazado y avisa a la central."""
        note = (note or "").strip() or None
        if note is not None and len(note) > MAX_NOTE_LENGTH:
            raise InvalidValue(f"La observación no puede pasar de {MAX_NOTE_LENGTH} caracteres")
        check = cls(
            trip_id=trip_id,
            vehicle_id=vehicle_id,
            driver_id=driver_id,
            sensors=list(sensors),
            failed_items=frozenset(failed_items),
            note=note,
            result=CheckResult.REJECTED if failed_items else CheckResult.APPROVED,
            performed_at=now or utc_now(),
        )
        if check.result is CheckResult.REJECTED:
            check.record(
                PreTripCheckFailed(
                    check_id=check.id,
                    trip_id=trip_id,
                    vehicle_id=vehicle_id,
                    # Orden fijo para que el aviso sea siempre igual.
                    failed_items=tuple(item.value for item in VisualItem if item in check.failed_items),
                )
            )
        return check

    @property
    def warnings(self) -> list[SensorKind]:
        """Sensores instalados que no dieron señal (no impiden salir)."""
        return [s.kind for s in self.sensors if s.status is SensorStatus.OFFLINE]

    def allows_departure(self, now: datetime | None = None) -> bool:
        """True si el chequeo está aprobado y todavía vigente."""
        now = now or utc_now()
        return self.result is CheckResult.APPROVED and now - self.performed_at <= CHECK_VALIDITY
