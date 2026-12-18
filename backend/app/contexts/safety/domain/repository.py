"""Puerto de persistencia de las incidencias (la implementación está en infrastructure)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID

from app.contexts.safety.domain.model import Incident, IncidentKind, IncidentStatus


@dataclass(frozen=True)
class IncidentFilter:
    """Criterios para listar incidencias en el panel de la central."""

    # Solo estos estados (vacío = todos).
    statuses: tuple[IncidentStatus, ...] = ()
    # Solo estos tipos (vacío = todos).
    kinds: tuple[IncidentKind, ...] = ()
    # Solo las de este viaje.
    trip_id: UUID | None = None
    # Paginación.
    limit: int = 50
    offset: int = 0


class IncidentRepository(ABC):
    """Guarda y consulta incidencias."""

    @abstractmethod
    def save(self, incident: Incident) -> None:
        """Crea o actualiza la incidencia."""

    @abstractmethod
    def get(self, incident_id: UUID, for_update: bool = False) -> Incident | None:
        """Busca una incidencia por id. ``for_update`` la bloquea para cambiar su estado sin
        que otro administrador la cambie al mismo tiempo."""

    @abstractmethod
    def find(self, criteria: IncidentFilter) -> list[Incident]:
        """Lista incidencias: primero los SOS activos, luego las demás de la más nueva a la más vieja."""

    @abstractmethod
    def of_reporter(self, reporter_id: UUID, limit: int = 50) -> list[Incident]:
        """Incidencias que envió un usuario, de la más nueva a la más vieja."""

    @abstractmethod
    def active_sos_of(self, reporter_id: UUID) -> Incident | None:
        """Alerta SOS todavía activa del usuario, si tiene una."""
