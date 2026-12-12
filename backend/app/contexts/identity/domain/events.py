from dataclasses import dataclass
from uuid import UUID

from app.shared.domain.domain_event import DomainEvent
from app.shared.domain.roles import Role


@dataclass(frozen=True, kw_only=True)
class UserRegistered(DomainEvent):
    user_id: UUID
    email: str
    full_name: str
    role: Role
