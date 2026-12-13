from dataclasses import dataclass, field
from uuid import UUID

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.geo import GeoPoint

MIN_STOPS_PER_ROUTE = 2


def _clean_name(value: str, what: str) -> str:
    name = value.strip()
    if len(name) < 2:
        raise InvalidValue(f"El nombre de la {what} es obligatorio")
    return name


@dataclass(kw_only=True, eq=False)
class Stop(AggregateRoot):
    """Parada física donde el bus recoge o deja estudiantes."""

    name: str
    location: GeoPoint
    reference: str | None = None
    active: bool = True

    def __post_init__(self) -> None:
        self.name = _clean_name(self.name, "parada")

    def update(self, *, name: str | None, location: GeoPoint | None, reference: str | None) -> None:
        if name is not None:
            self.name = _clean_name(name, "parada")
        if location is not None:
            self.location = location
        if reference is not None:
            self.reference = reference or None

    def deactivate(self) -> None:
        self.active = False


@dataclass(kw_only=True, eq=False)
class Route(AggregateRoot):
    """Recorrido con paradas ordenadas. Es la plantilla de cada viaje (trips)."""

    name: str
    origin: str
    destination: str
    description: str | None = None
    polyline: str | None = None
    stop_ids: list[UUID] = field(default_factory=list)
    active: bool = True

    def __post_init__(self) -> None:
        self.name = _clean_name(self.name, "ruta")
        self.origin = _clean_name(self.origin, "ruta (origen)")
        self.destination = _clean_name(self.destination, "ruta (destino)")

    def define_stops(self, stop_ids: list[UUID]) -> None:
        """Reemplaza la secuencia de paradas (el orden de la lista es el recorrido)."""
        if len(set(stop_ids)) != len(stop_ids):
            raise InvalidValue("Una parada no puede repetirse en la misma ruta")
        self.stop_ids = list(stop_ids)

    def update(
        self,
        *,
        name: str | None = None,
        origin: str | None = None,
        destination: str | None = None,
        description: str | None = None,
        polyline: str | None = None,
    ) -> None:
        if name is not None:
            self.name = _clean_name(name, "ruta")
        if origin is not None:
            self.origin = _clean_name(origin, "ruta (origen)")
        if destination is not None:
            self.destination = _clean_name(destination, "ruta (destino)")
        if description is not None:
            self.description = description or None
        if polyline is not None:
            self.polyline = polyline or None

    @property
    def is_operable(self) -> bool:
        return self.active and len(self.stop_ids) >= MIN_STOPS_PER_ROUTE

    def ensure_operable(self) -> None:
        if not self.active:
            raise BusinessRuleViolation("La ruta está desactivada")
        if len(self.stop_ids) < MIN_STOPS_PER_ROUTE:
            raise BusinessRuleViolation(f"La ruta necesita al menos {MIN_STOPS_PER_ROUTE} paradas para operar")

    def has_stop(self, stop_id: UUID) -> bool:
        return stop_id in self.stop_ids

    def deactivate(self) -> None:
        self.active = False

    def activate(self) -> None:
        self.active = True
