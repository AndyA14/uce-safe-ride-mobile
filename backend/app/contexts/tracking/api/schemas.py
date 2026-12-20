from datetime import datetime
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, Field

from app.contexts.tracking.application.services import PositionInput
from app.contexts.tracking.domain.model import Eta, PositionReport, PositionSource
from app.shared.api.schemas import GeoPointSchema


class PositionIn(BaseModel):
    location: GeoPointSchema
    speed_kmh: float | None = Field(default=None, ge=0, le=160)
    heading: float | None = Field(default=None, ge=0, lt=360)
    recorded_at: AwareDatetime | None = Field(default=None, description="Hora del GPS; por defecto, ahora")
    battery_pct: int | None = Field(default=None, ge=0, le=100, description="Batería del equipo que envía (0 a 100)")

    def to_input(self) -> PositionInput:
        return PositionInput(
            location=self.location.to_domain(),
            speed_kmh=self.speed_kmh,
            heading=self.heading,
            recorded_at=self.recorded_at,
            battery_pct=self.battery_pct,
        )


class PositionOut(BaseModel):
    id: UUID
    vehicle_id: UUID
    trip_id: UUID | None
    location: GeoPointSchema
    speed_kmh: float | None
    heading: float | None
    source: PositionSource
    recorded_at: datetime

    @classmethod
    def from_domain(cls, r: PositionReport) -> "PositionOut":
        return cls(
            id=r.id,
            vehicle_id=r.vehicle_id,
            trip_id=r.trip_id,
            location=GeoPointSchema.from_domain(r.location),
            speed_kmh=r.speed_kmh,
            heading=r.heading,
            source=r.source,
            recorded_at=r.recorded_at,
        )


class EtaOut(BaseModel):
    trip_id: UUID
    stop_id: UUID
    distance_m: float
    eta_seconds: int
    assumed_speed_kmh: float

    @classmethod
    def from_domain(cls, trip_id: UUID, stop_id: UUID, eta: Eta) -> "EtaOut":
        return cls(
            trip_id=trip_id,
            stop_id=stop_id,
            distance_m=eta.distance_m,
            eta_seconds=eta.seconds,
            assumed_speed_kmh=eta.assumed_speed_kmh,
        )


def live_position_message(report: PositionReport) -> dict:
    return {"type": "position", "data": PositionOut.from_domain(report).model_dump(mode="json")}
