"""Casos de uso de la pantalla *Admin/Roles y accesos*."""

from dataclasses import dataclass
from uuid import UUID

from app.contexts.identity.domain.access_log import AccessEvent, AccessLogEntry
from app.contexts.identity.domain.permissions import ROLE_NAMES, ROLE_PERMISSIONS, ROLE_SUMMARIES
from app.contexts.identity.domain.repository import AccessLogRepository, UserRepository
from app.contexts.identity.domain.sessions import LOCKOUT_DURATION, MAX_FAILED_LOGINS
from app.shared.domain.roles import Role

# Orden de las tarjetas en la pantalla.
ROLE_ORDER = (Role.STUDENT, Role.DRIVER, Role.ADMIN, Role.SUPPORT)


@dataclass(frozen=True)
class RoleSummary:
    role: Role
    name: str
    users: int
    summary: str
    permissions: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class SecurityPolicies:
    """Tarjeta "Políticas activas"."""

    access_token_minutes: int
    refresh_token_days: int
    max_failed_logins: int
    lockout_minutes: int
    student_email_domain: str


class SecurityService:
    def __init__(
        self,
        users: UserRepository,
        access_log: AccessLogRepository,
        access_token_minutes: int,
        refresh_token_days: int,
        student_email_domain: str,
    ) -> None:
        self._users = users
        self._access_log = access_log
        self._policies = SecurityPolicies(
            access_token_minutes=access_token_minutes,
            refresh_token_days=refresh_token_days,
            max_failed_logins=MAX_FAILED_LOGINS,
            lockout_minutes=int(LOCKOUT_DURATION.total_seconds() // 60),
            student_email_domain=student_email_domain,
        )

    def roles(self) -> list[RoleSummary]:
        """Cada rol con sus cuentas activas y sus permisos."""
        counts = self._users.count_by_role()
        return [
            RoleSummary(
                role=role,
                name=ROLE_NAMES[role],
                users=counts.get(role, 0),
                summary=ROLE_SUMMARIES[role],
                permissions=ROLE_PERMISSIONS[role],
            )
            for role in ROLE_ORDER
        ]

    def policies(self) -> SecurityPolicies:
        return self._policies

    def access_log(
        self, user_id: UUID | None, email: str | None, event: AccessEvent | None, limit: int
    ) -> list[AccessLogEntry]:
        return self._access_log.list(user_id=user_id, email=email, event=event, limit=limit)
