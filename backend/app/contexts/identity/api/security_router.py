"""Endpoints de *Admin/Roles y accesos* (prefijo /api/v1/security)."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel

from app.contexts.identity.application.security import SecurityService
from app.contexts.identity.domain.access_log import AccessEvent
from app.contexts.identity.infrastructure.repository import SqlAlchemyAccessLogRepository, SqlAlchemyUserRepository
from app.shared.api.dependencies import AdminUser, StaffReader, UowDep
from app.shared.domain.roles import Role
from app.shared.domain.time import LOCAL_TZ

router = APIRouter(prefix="/security", tags=["security"])


def get_security_service(request: Request, uow: UowDep) -> SecurityService:
    """Arma el servicio con la sesión de la petición y las políticas de la configuración."""
    settings = request.app.state.settings
    return SecurityService(
        users=SqlAlchemyUserRepository(uow.session),
        access_log=SqlAlchemyAccessLogRepository(uow.session),
        access_token_minutes=settings.access_token_expire_minutes,
        refresh_token_days=settings.refresh_token_expire_days,
        student_email_domain=settings.uce_email_domain,
    )


# Atajo para inyectar el servicio.
SecurityServiceDep = Annotated[SecurityService, Depends(get_security_service)]


class PermissionOut(BaseModel):
    code: str
    description: str


class RoleOut(BaseModel):
    role: Role
    name: str
    users: int
    permissions_count: int
    # "1.180 usuarios · ver rutas, reservar, check-in".
    summary: str
    permissions: list[PermissionOut]


class PoliciesOut(BaseModel):
    access_token_minutes: int
    refresh_token_days: int
    max_failed_logins: int
    lockout_minutes: int
    student_email_domain: str
    # "JWT 15 min · bloqueo tras 5 intentos · solo @uce.edu.ec para estudiantes."
    summary: str


class RolesOut(BaseModel):
    roles: list[RoleOut]
    policies: PoliciesOut


class AccessLogOut(BaseModel):
    id: UUID
    event: AccessEvent
    # "Inicio de sesión", "Contraseña incorrecta"...
    event_label: str
    email: str | None
    user_id: UUID | None
    ip: str | None
    user_agent: str | None
    occurred_at: datetime
    # Hora local para la lista: "19/12 22:41".
    local_time: str


def _users_label(count: int) -> str:
    """ "1.180 usuarios" con separador de miles al estilo de Ecuador."""
    return f"{count:,}".replace(",", ".") + (" usuario" if count == 1 else " usuarios")


@router.get("/roles", response_model=RolesOut)
def roles(_: StaffReader, service: SecurityServiceDep) -> RolesOut:
    """Roles con sus cuentas activas y permisos, y las políticas de seguridad activas."""
    p = service.policies()
    return RolesOut(
        roles=[
            RoleOut(
                role=r.role,
                name=r.name,
                users=r.users,
                permissions_count=len(r.permissions),
                summary=f"{_users_label(r.users)} · {r.summary}",
                permissions=[PermissionOut(code=c, description=d) for c, d in r.permissions],
            )
            for r in service.roles()
        ],
        policies=PoliciesOut(
            **p.__dict__,
            summary=(
                f"JWT {p.access_token_minutes} min · bloqueo tras {p.max_failed_logins} intentos · "
                f"solo @{p.student_email_domain} para estudiantes."
            ),
        ),
    )


@router.get("/access-log", response_model=list[AccessLogOut])
def access_log(
    _: AdminUser,
    service: SecurityServiceDep,
    user_id: UUID | None = None,
    email: str | None = None,
    event: AccessEvent | None = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[AccessLogOut]:
    """Registro de accesos, lo más reciente primero (solo administradores)."""
    return [
        AccessLogOut(
            id=e.id,
            event=e.event,
            event_label=e.event.label,
            email=e.email,
            user_id=e.user_id,
            ip=e.ip,
            user_agent=e.user_agent,
            occurred_at=e.occurred_at,
            local_time=e.occurred_at.astimezone(LOCAL_TZ).strftime("%d/%m %H:%M"),
        )
        for e in service.access_log(user_id, email, event, limit)
    ]
