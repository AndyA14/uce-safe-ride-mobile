from collections.abc import Callable, Iterator
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.shared.domain.errors import AuthenticationFailed, PermissionDenied
from app.shared.domain.roles import Role
from app.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork
from app.shared.security.tokens import JwtTokenService, TokenClaims


def get_db_session(request: Request) -> Iterator[Session]:
    yield from request.app.state.database.session()


SessionDep = Annotated[Session, Depends(get_db_session)]


def get_uow(request: Request, session: SessionDep) -> SqlAlchemyUnitOfWork:
    return SqlAlchemyUnitOfWork(session, request.app.state.event_bus)


UowDep = Annotated[SqlAlchemyUnitOfWork, Depends(get_uow)]


def get_token_service(request: Request) -> JwtTokenService:
    return request.app.state.token_service


_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    request: Request,
    session: SessionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> TokenClaims:
    if credentials is None:
        raise AuthenticationFailed("Se requiere un token de acceso")
    claims = get_token_service(request).decode(credentials.credentials)
    if not request.app.state.account_status(session, claims.user_id):
        raise AuthenticationFailed("La cuenta no existe o está desactivada")
    return claims


CurrentUser = Annotated[TokenClaims, Depends(get_current_user)]


def require_roles(*roles: Role) -> Callable[[TokenClaims], TokenClaims]:
    allowed = set(roles)

    def guard(user: CurrentUser) -> TokenClaims:
        if user.role not in allowed:
            raise PermissionDenied("No tienes permiso para esta operación")
        return user

    return guard


AdminUser = Annotated[TokenClaims, Depends(require_roles(Role.ADMIN))]
# Lectura del panel: administradores y Soporte (que solo consulta, no modifica).
StaffReader = Annotated[TokenClaims, Depends(require_roles(Role.ADMIN, Role.SUPPORT))]
StudentUser = Annotated[TokenClaims, Depends(require_roles(Role.STUDENT))]
DriverUser = Annotated[TokenClaims, Depends(require_roles(Role.DRIVER))]
