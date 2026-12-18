"""Eventos de dominio del contexto de seguridad.

Se publican después de confirmar la transacción. El contexto de avisos los escucha para
notificar a la central (administradores) y a quien reportó.
"""

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID

from app.shared.domain.domain_event import DomainEvent
from app.shared.domain.roles import Role


@dataclass(frozen=True, kw_only=True)
class IncidentReported(DomainEvent):
    """Alguien envió una incidencia o una alerta SOS."""

    # Incidencia creada.
    incident_id: UUID
    # Tipo (SOS, tráfico...). Es un IncidentKind; se tipa como StrEnum para no crear
    # una importación circular con model.py.
    kind: StrEnum
    # Quién reportó y con qué rol (conductor o estudiante).
    reporter_id: UUID
    reporter_role: Role
    # Viaje y ruta donde ocurrió, si quien reportó estaba en uno.
    trip_id: UUID | None = None
    route_id: UUID | None = None


@dataclass(frozen=True, kw_only=True)
class IncidentAcknowledged(DomainEvent):
    """La central tomó la incidencia."""

    incident_id: UUID
    kind: StrEnum
    # A quién avisar que ya la están atendiendo.
    reporter_id: UUID


@dataclass(frozen=True, kw_only=True)
class IncidentResolved(DomainEvent):
    """La central cerró la incidencia."""

    incident_id: UUID
    kind: StrEnum
    reporter_id: UUID
    # Lo que escribió la central al cerrarla (se incluye en el aviso).
    note: str


@dataclass(frozen=True, kw_only=True)
class IncidentCancelled(DomainEvent):
    """Quien reportó canceló la incidencia."""

    incident_id: UUID
    kind: StrEnum
    reporter_id: UUID
