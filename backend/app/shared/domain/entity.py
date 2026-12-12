from dataclasses import dataclass, field
from uuid import UUID, uuid4

from app.shared.domain.domain_event import DomainEvent


@dataclass(kw_only=True, eq=False)
class Entity:
    """Clase base de entidades: la identidad define la igualdad.

    Las subclases deben declararse con ``@dataclass(eq=False)`` para conservar
    esta igualdad por identidad.
    """

    id: UUID = field(default_factory=uuid4)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, type(self)) and other.id == self.id

    def __hash__(self) -> int:
        return hash(self.id)


@dataclass(kw_only=True, eq=False)
class AggregateRoot(Entity):
    """Raíz de agregado: registra eventos de dominio que se publican al confirmar."""

    _events: list[DomainEvent] = field(default_factory=list, init=False, repr=False)

    def record(self, event: DomainEvent) -> None:
        self._events.append(event)

    def pull_events(self) -> list[DomainEvent]:
        events, self._events = self._events, []
        return events
