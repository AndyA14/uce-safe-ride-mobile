"""Casos de uso de las zonas de riesgo (las dibuja la central)."""

from uuid import UUID

from app.contexts.monitoring.domain.repository import RiskZoneRepository
from app.contexts.monitoring.domain.risk_zones import RiskLevel, RiskZone
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import NotFound
from app.shared.domain.geo import GeoPoint


class RiskZoneService:
    def __init__(self, zones: RiskZoneRepository, uow: UnitOfWork) -> None:
        self._zones = zones
        self._uow = uow

    def draw(
        self,
        admin_id: UUID,
        name: str,
        center: GeoPoint,
        radius_m: int,
        level: RiskLevel,
        description: str | None,
    ) -> RiskZone:
        """Crea una zona; desde la siguiente posición ya se revisa."""
        zone = RiskZone.draw(
            name=name, center=center, radius_m=radius_m, level=level, description=description, created_by=admin_id
        )
        self._zones.save(zone)
        self._uow.commit()
        return zone

    def change(self, zone_id: UUID, **changes) -> RiskZone:
        zone = self.get(zone_id)
        zone.change(**changes)
        self._zones.save(zone)
        self._uow.commit()
        return zone

    def set_active(self, zone_id: UUID, active: bool) -> RiskZone:
        """Activa o desactiva la zona. Una desactivada no abre alertas nuevas."""
        zone = self.get(zone_id)
        zone.activate() if active else zone.deactivate()
        self._zones.save(zone)
        self._uow.commit()
        return zone

    def get(self, zone_id: UUID) -> RiskZone:
        zone = self._zones.get(zone_id)
        if zone is None:
            raise NotFound("Zona de riesgo no encontrada")
        return zone

    def zones(self, include_inactive: bool = False) -> list[RiskZone]:
        return self._zones.zones(include_inactive)
