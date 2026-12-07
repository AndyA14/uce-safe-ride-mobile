from dataclasses import dataclass, field
from uuid import UUID, uuid4


@dataclass(kw_only=True)
class Entity:
    """Base class for domain entities: identity defines equality."""

    id: UUID = field(default_factory=uuid4)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, type(self)) and other.id == self.id

    def __hash__(self) -> int:
        return hash(self.id)
