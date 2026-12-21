"""Esquemas de entrada y salida de la API de monitoreo."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.monitoring.domain.model import MAX_NOTE_LENGTH, AlertKind, AlertStatus, VehicleAlert
from app.shared.api.schemas import GeoPointSchema

# Título y unidad de cada tipo de alerta, como en la pantalla ("Bus 7 · exceso de velocidad").
_TITLES = {
    AlertKind.SPEEDING: ("exceso de velocidad", "km/h"),
    AlertKind.GPS_LOST: ("GPS sin señal", "min sin posición"),
    AlertKind.LOW_BATTERY: ("GPS con batería baja", "% de batería"),
    AlertKind.RISK_ZONE: ("en zona de riesgo", "nivel (1 bajo, 2 medio, 3 alto)"),
}


class ResolveAlertIn(BaseModel):
    """Cierre manual de una alerta por la central."""

    note: str | None = Field(default=None, max_length=MAX_NOTE_LENGTH)


class AlertOut(BaseModel):
    """Una tarjeta de la pantalla "Admin/Alertas"."""

    id: UUID
    vehicle_id: UUID
    # Placa del bus (null si el bus ya no existe).
    vehicle_plate: str | None
    trip_id: UUID | None
    kind: AlertKind
    status: AlertStatus
    # "Bus PBZ-9087 · exceso de velocidad".
    title: str
    # Peor valor visto y su unidad: 64 "km/h", 12 "min sin posición", 15 "% de batería".
    value: float
    unit: str
    location: GeoPointSchema | None
    opened_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    # true si se cerró sola ("Resuelta automáticamente").
    resolved_automatically: bool
    resolved_by: UUID | None
    resolution_note: str | None
    # Zona de riesgo (solo en las alertas RISK_ZONE).
    zone_id: UUID | None = None

    @classmethod
    def from_domain(cls, a: VehicleAlert, plates: dict[UUID, str]) -> "AlertOut":
        label, unit = _TITLES[a.kind]
        plate = plates.get(a.vehicle_id)
        return cls(
            id=a.id,
            vehicle_id=a.vehicle_id,
            vehicle_plate=plate,
            trip_id=a.trip_id,
            kind=a.kind,
            status=a.status,
            title=f"Bus {plate or 'sin placa'} · {label}",
            value=a.value,
            unit=unit,
            location=GeoPointSchema.from_domain(a.location) if a.location else None,
            opened_at=a.opened_at,
            updated_at=a.updated_at,
            resolved_at=a.resolved_at,
            resolved_automatically=a.resolved_automatically,
            resolved_by=a.resolved_by,
            resolution_note=a.resolution_note,
            zone_id=a.zone_id,
        )
