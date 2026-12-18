"""Esquemas de entrada y salida de la API de seguridad."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.safety.domain.model import (
    MAX_DESCRIPTION_LENGTH,
    MAX_RESOLUTION_NOTE_LENGTH,
    Incident,
    IncidentKind,
    IncidentStatus,
)
from app.shared.api.schemas import GeoPointSchema
from app.shared.domain.roles import Role


class ReportIncidentIn(BaseModel):
    """Lo que envía la app al pulsar "Enviar reporte" o el botón SOS."""

    # Tipo elegido en la pantalla (el estudiante solo puede enviar SOS).
    kind: IncidentKind
    # Texto del campo "Descripción". Obligatorio salvo en SOS.
    description: str = Field(default="", max_length=MAX_DESCRIPTION_LENGTH)
    # Ubicación del teléfono (interruptor "Ubicación automática"). Si falta, se usa la
    # última posición GPS del bus.
    location: GeoPointSchema | None = None


class ResolveIncidentIn(BaseModel):
    """Nota con la que la central cierra la incidencia."""

    note: str = Field(min_length=1, max_length=MAX_RESOLUTION_NOTE_LENGTH)


class IncidentOut(BaseModel):
    """Incidencia tal como la ve la app (quien reportó) y el panel de la central."""

    id: UUID
    kind: IncidentKind
    status: IncidentStatus
    # Quién reportó y con qué rol.
    reporter_id: UUID
    reporter_role: Role
    description: str
    # Ubicación del reporte (nula si no hubo GPS del teléfono ni del bus).
    location: GeoPointSchema | None
    # Viaje, ruta y bus del momento del reporte (nulos si no estaba en un viaje).
    trip_id: UUID | None
    route_id: UUID | None
    vehicle_id: UUID | None
    reported_at: datetime
    acknowledged_by: UUID | None
    acknowledged_at: datetime | None
    resolved_by: UUID | None
    resolved_at: datetime | None
    resolution_note: str | None
    cancelled_at: datetime | None

    @classmethod
    def from_domain(cls, i: Incident) -> "IncidentOut":
        """Convierte la incidencia del dominio en la respuesta de la API."""
        return cls(
            id=i.id,
            kind=i.kind,
            status=i.status,
            reporter_id=i.reporter_id,
            reporter_role=i.reporter_role,
            description=i.description,
            location=GeoPointSchema.from_domain(i.location) if i.location else None,
            trip_id=i.trip.trip_id if i.trip else None,
            route_id=i.trip.route_id if i.trip else None,
            vehicle_id=i.trip.vehicle_id if i.trip else None,
            reported_at=i.reported_at,
            acknowledged_by=i.acknowledged_by,
            acknowledged_at=i.acknowledged_at,
            resolved_by=i.resolved_by,
            resolved_at=i.resolved_at,
            resolution_note=i.resolution_note,
            cancelled_at=i.cancelled_at,
        )
