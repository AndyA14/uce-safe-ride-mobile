from pydantic import BaseModel, Field

from app.shared.domain.geo import GeoPoint


class GeoPointSchema(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    def to_domain(self) -> GeoPoint:
        return GeoPoint(self.latitude, self.longitude)

    @classmethod
    def from_domain(cls, point: GeoPoint) -> "GeoPointSchema":
        return cls(latitude=point.latitude, longitude=point.longitude)
