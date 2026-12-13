import math
from dataclasses import dataclass

from app.shared.domain.errors import InvalidValue

EARTH_RADIUS_M = 6_371_000


@dataclass(frozen=True)
class GeoPoint:
    """Coordenada WGS84 (value object)."""

    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        if not -90 <= self.latitude <= 90:
            raise InvalidValue("La latitud debe estar entre -90 y 90")
        if not -180 <= self.longitude <= 180:
            raise InvalidValue("La longitud debe estar entre -180 y 180")

    def distance_to(self, other: "GeoPoint") -> float:
        """Distancia en metros (fórmula de haversine)."""
        lat1, lat2 = math.radians(self.latitude), math.radians(other.latitude)
        d_lat = lat2 - lat1
        d_lng = math.radians(other.longitude - self.longitude)
        a = math.sin(d_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(d_lng / 2) ** 2
        return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))
