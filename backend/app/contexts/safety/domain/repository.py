"""Puertos de persistencia del contexto de seguridad (la implementación está en infrastructure)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.contexts.safety.domain.model import Incident, IncidentKind, IncidentStatus
from app.contexts.safety.domain.sharing import TripShare, TrustedContact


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


class TrustedContactRepository(ABC):
    @abstractmethod
    def save(self, contact: TrustedContact) -> None: ...

    @abstractmethod
    def delete(self, contact: TrustedContact) -> None: ...

    @abstractmethod
    def get(self, contact_id: UUID) -> TrustedContact | None: ...

    @abstractmethod
    def of_owner(self, owner_id: UUID) -> list[TrustedContact]:
        """Contactos del estudiante en el orden en que los agregó."""


class TripShareRepository(ABC):
    @abstractmethod
    def save(self, share: TripShare) -> None: ...

    @abstractmethod
    def by_token_hash(self, token_hash: str) -> TripShare | None: ...

    @abstractmethod
    def active_of(self, owner_id: UUID, trip_id: UUID, now: datetime) -> list[TripShare]:
        """Enlaces sin cortar ni vencer del estudiante para ese viaje."""
