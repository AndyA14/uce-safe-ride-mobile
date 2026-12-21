"""Zonas de riesgo: lugares del recorrido donde la central quiere enterarse si pasa un bus.

La central dibuja en el mapa un círculo (centro y radio) con un nombre, un nivel de riesgo
y una descripción ("asaltos frecuentes en la noche", "calle sin iluminación").

Cuando un bus en viaje entra en una zona activa, se abre la alerta automática
``RISK_ZONE`` y la central recibe el aviso. Mientras el bus siga dentro, se actualiza la misma
alerta. Cuando sale (con un margen, para que no abra y cierre alertas en el borde), la alerta
se cierra sola.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.geo import GeoPoint
from app.shared.domain.time import utc_now

# Radio mínimo y máximo de una zona, en metros.
MIN_RADIUS_M = 50
MAX_RADIUS_M = 5000
# El bus tiene que alejarse esto más allá del borde para que la alerta se cierre sola.
EXIT_MARGIN_M = 50
# Largos máximos del nombre y la descripción.
MAX_NAME_LENGTH = 80
MAX_DESCRIPTION_LENGTH = 500


class RiskLevel(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

    @property
    def rank(self) -> int:
        """1 = bajo, 2 = medio, 3 = alto. Es el valor que guarda la alerta."""
        return {RiskLevel.LOW: 1, RiskLevel.MEDIUM: 2, RiskLevel.HIGH: 3}[self]

    @property
    def label(self) -> str:
        return {RiskLevel.LOW: "bajo", RiskLevel.MEDIUM: "medio", RiskLevel.HIGH: "alto"}[self]


@dataclass(kw_only=True, eq=False)
class RiskZone(AggregateRoot):
    """Círculo del mapa con un nivel de riesgo."""

    name: str
    center: GeoPoint
    radius_m: int
    level: RiskLevel
    description: str | None = None
    active: bool = True
    created_by: UUID | None = None
    created_at: datetime = field(default_factory=utc_now)

    @classmethod
    def draw(
        cls,
        *,
        name: str,
        center: GeoPoint,
        radius_m: int,
        level: RiskLevel,
        description: str | None,
        created_by: UUID | None,
    ) -> "RiskZone":
        """Crea una zona validando nombre, radio y descripción."""
        zone = cls(name="", center=center, radius_m=MIN_RADIUS_M, level=level, created_by=created_by)
        zone.change(name=name, center=center, radius_m=radius_m, level=level, description=description)
        return zone

    def change(
        self,
        *,
        name: str | None = None,
        center: GeoPoint | None = None,
        radius_m: int | None = None,
        level: RiskLevel | None = None,
        description: str | None = None,
    ) -> None:
        """Edita los datos que lleguen (los None se dejan como están)."""
        if name is not None:
            name = name.strip()
            if not name or len(name) > MAX_NAME_LENGTH:
                raise InvalidValue(f"El nombre debe tener entre 1 y {MAX_NAME_LENGTH} caracteres")
            self.name = name
        if radius_m is not None:
            if not MIN_RADIUS_M <= radius_m <= MAX_RADIUS_M:
                raise InvalidValue(f"El radio debe estar entre {MIN_RADIUS_M} y {MAX_RADIUS_M} metros")
            self.radius_m = radius_m
        if description is not None:
            description = description.strip()
            if len(description) > MAX_DESCRIPTION_LENGTH:
                raise InvalidValue(f"La descripción admite hasta {MAX_DESCRIPTION_LENGTH} caracteres")
            self.description = description or None
        self.center = center or self.center
        self.level = level or self.level

    def deactivate(self) -> None:
        if not self.active:
            raise BusinessRuleViolation("La zona ya está desactivada")
        self.active = False

    def activate(self) -> None:
        if self.active:
            raise BusinessRuleViolation("La zona ya está activa")
        self.active = True

    def contains(self, point: GeoPoint) -> bool:
        """El punto está dentro del círculo."""
        return self.center.distance_to(point) <= self.radius_m

    def has_left(self, point: GeoPoint) -> bool:
        """El punto ya salió del círculo con el margen de salida."""
        return self.center.distance_to(point) > self.radius_m + EXIT_MARGIN_M


def worst_zone_at(zones: list[RiskZone], point: GeoPoint) -> RiskZone | None:
    """La zona activa de mayor riesgo que contiene el punto (None si no está en ninguna)."""
    inside = [z for z in zones if z.active and z.contains(point)]
    return max(inside, key=lambda z: z.level.rank, default=None)
