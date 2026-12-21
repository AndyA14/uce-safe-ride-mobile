"""Puerto de persistencia de las alertas automáticas."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID

from app.contexts.monitoring.domain.model import AlertKind, AlertStatus, VehicleAlert
from app.contexts.monitoring.domain.risk_zones import RiskZone


@dataclass(frozen=True)
class AlertFilter:
    """Criterios de la lista de alertas (pestañas Abiertas / Resueltas)."""

    status: AlertStatus | None = None
    kind: AlertKind | None = None
    vehicle_id: UUID | None = None
    limit: int = 50
    offset: int = 0


class VehicleAlertRepository(ABC):
    """Guarda y consulta alertas automáticas."""

    @abstractmethod
    def save(self, alert: VehicleAlert) -> None:
        """Crea o actualiza la alerta. La base admite una sola abierta por bus y tipo."""

    @abstractmethod
    def get(self, alert_id: UUID, for_update: bool = False) -> VehicleAlert | None:
        """Busca una alerta por id."""

    @abstractmethod
    def open_of(self, vehicle_id: UUID) -> dict[AlertKind, VehicleAlert]:
        """Alertas abiertas del bus, una por tipo."""

    @abstractmethod
    def open_of_kind(self, kind: AlertKind) -> list[VehicleAlert]:
        """Alertas abiertas de un tipo en toda la flota."""

    @abstractmethod
    def find(self, criteria: AlertFilter) -> list[VehicleAlert]:
        """Lista alertas de la más reciente a la más antigua."""


class RiskZoneRepository(ABC):
    """Guarda y consulta las zonas de riesgo."""

    @abstractmethod
    def save(self, zone: RiskZone) -> None:
        """Crea o actualiza la zona."""

    @abstractmethod
    def get(self, zone_id: UUID) -> RiskZone | None:
        """Busca una zona por id."""

    @abstractmethod
    def zones(self, include_inactive: bool = False) -> list[RiskZone]:
        """Zonas ordenadas por nombre."""

    def active(self) -> list[RiskZone]:
        """Zonas activas (las que se revisan con cada posición)."""
        return self.zones(include_inactive=False)
