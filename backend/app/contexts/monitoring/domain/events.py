"""Eventos de dominio del contexto de monitoreo."""

from dataclasses import dataclass
from uuid import UUID

from app.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class VehicleAlertRaised(DomainEvent):
    """Se abrió una alerta automática de un bus; la central debe enterarse."""

    alert_id: UUID
    vehicle_id: UUID
    trip_id: UUID | None
    # Tipo de alerta (AlertKind) y su valor: km/h, minutos sin GPS o % de batería.
    kind: str
    value: float
    # Nombre de la zona, solo en las alertas RISK_ZONE.
    zone_name: str | None = None
