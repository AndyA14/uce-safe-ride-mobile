"""Esquemas de entrada y salida del chequeo previo."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.inspections.domain.model import (
    CHECK_VALIDITY,
    MAX_NOTE_LENGTH,
    CheckResult,
    PreTripCheck,
    SensorKind,
    SensorReading,
    SensorStatus,
    VisualItem,
)

# Nombre de cada sensor como aparece en la pantalla.
SENSOR_LABELS = {
    SensorKind.GPS: "GPS",
    SensorKind.CAMERA: "Cámara de cabina",
    SensorKind.SPEED_SENSOR: "Sensor de velocidad",
    SensorKind.CONNECTIVITY: "Conectividad 4G",
}


class PreTripCheckIn(BaseModel):
    """Revisión visual que confirma el conductor: true = está bien, false = tiene falla."""

    brakes_ok: bool
    lights_ok: bool
    tires_ok: bool
    # Observación, por ejemplo "Luz de freno izquierda quemada".
    note: str | None = Field(default=None, max_length=MAX_NOTE_LENGTH)

    def failed_items(self) -> set[VisualItem]:
        """Elementos marcados con falla."""
        answers = {
            VisualItem.BRAKES: self.brakes_ok,
            VisualItem.LIGHTS: self.lights_ok,
            VisualItem.TIRES: self.tires_ok,
        }
        return {item for item, ok in answers.items() if not ok}


class SensorOut(BaseModel):
    """Una fila de sensor en la pantalla ("GPS · OK")."""

    kind: SensorKind
    label: str
    status: SensorStatus
    last_seen_at: datetime | None

    @classmethod
    def from_domain(cls, s: SensorReading) -> "SensorOut":
        return cls(kind=s.kind, label=SENSOR_LABELS[s.kind], status=s.status, last_seen_at=s.last_seen_at)


class PreTripCheckOut(BaseModel):
    """Un chequeo previo ya hecho."""

    id: UUID
    trip_id: UUID
    vehicle_id: UUID
    driver_id: UUID
    result: CheckResult
    failed_items: list[VisualItem]
    note: str | None
    # Sensores tal como estaban al hacer el chequeo.
    sensors: list[SensorOut]
    # Sensores instalados sin señal: se muestran como advertencia, no impiden salir.
    warnings: list[SensorKind]
    performed_at: datetime
    # Hasta cuándo sirve para iniciar el viaje.
    valid_until: datetime
    # true si con este chequeo el viaje puede iniciar ahora.
    allows_departure: bool

    @classmethod
    def from_domain(cls, c: PreTripCheck) -> "PreTripCheckOut":
        return cls(
            id=c.id,
            trip_id=c.trip_id,
            vehicle_id=c.vehicle_id,
            driver_id=c.driver_id,
            result=c.result,
            failed_items=[item for item in VisualItem if item in c.failed_items],
            note=c.note,
            sensors=[SensorOut.from_domain(s) for s in c.sensors],
            warnings=c.warnings,
            performed_at=c.performed_at,
            valid_until=c.performed_at + CHECK_VALIDITY,
            allows_departure=c.allows_departure(),
        )


class PreTripCheckStatusOut(BaseModel):
    """Lo que muestra la pantalla al abrirse ("4 de 5 listos")."""

    trip_id: UUID
    # Sensores en este momento.
    sensors: list[SensorOut]
    # Elementos listos: sensores con señal más la revisión visual aprobada y vigente.
    ready: int
    # Total de elementos: sensores instalados más la revisión visual.
    total: int
    # Último chequeo del viaje (null si todavía no se hizo).
    latest_check: PreTripCheckOut | None
    # true si el viaje ya puede iniciar ("Desliza para iniciar viaje").
    can_start: bool

    @classmethod
    def build(cls, trip_id: UUID, sensors: list[SensorReading], latest: PreTripCheck | None) -> "PreTripCheckStatusOut":
        installed = [s for s in sensors if s.status is not SensorStatus.NOT_INSTALLED]
        can_start = latest is not None and latest.allows_departure()
        return cls(
            trip_id=trip_id,
            sensors=[SensorOut.from_domain(s) for s in sensors],
            ready=sum(s.status is SensorStatus.OK for s in installed) + int(can_start),
            total=len(installed) + 1,
            latest_check=PreTripCheckOut.from_domain(latest) if latest else None,
            can_start=can_start,
        )
