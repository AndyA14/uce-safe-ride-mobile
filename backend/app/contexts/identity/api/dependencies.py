from datetime import timedelta
from typing import Annotated

from fastapi import Depends, Request

from app.contexts.identity.application.ports import PasswordResetMailer
from app.contexts.identity.application.services import IdentityService, PasswordRecoveryService
from app.contexts.identity.application.sessions import SessionService
from app.contexts.identity.domain.access_log import ClientInfo
from app.contexts.identity.infrastructure.repository import (
    SqlAlchemyAccessLogRepository,
    SqlAlchemyLoginThrottleRepository,
    SqlAlchemyPasswordResetRepository,
    SqlAlchemyRefreshTokenRepository,
    SqlAlchemyUserRepository,
)
from app.shared.api.dependencies import UowDep
from app.shared.security.passwords import BcryptPasswordHasher


def get_identity_service(request: Request, uow: UowDep) -> IdentityService:
    return IdentityService(
        users=SqlAlchemyUserRepository(uow.session),
        uow=uow,
        hasher=BcryptPasswordHasher(),
        institutional_domain=request.app.state.settings.uce_email_domain,
        refresh_tokens=SqlAlchemyRefreshTokenRepository(uow.session),
    )


IdentityServiceDep = Annotated[IdentityService, Depends(get_identity_service)]


def get_session_service(request: Request, uow: UowDep) -> SessionService:
    """Arma el servicio de sesiones (iniciar, renovar y cerrar) con la sesión de la petición."""
    return SessionService(
        users=SqlAlchemyUserRepository(uow.session),
        throttles=SqlAlchemyLoginThrottleRepository(uow.session),
        refresh_tokens=SqlAlchemyRefreshTokenRepository(uow.session),
        uow=uow,
        hasher=BcryptPasswordHasher(),
        tokens=request.app.state.token_service,
        refresh_lifetime=timedelta(days=request.app.state.settings.refresh_token_expire_days),
        access_log=SqlAlchemyAccessLogRepository(uow.session),
        # IP de la conexión (no se usa X-Forwarded-For: cualquiera puede inventarlo).
        client=ClientInfo(
            ip=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        ),
    )


SessionServiceDep = Annotated[SessionService, Depends(get_session_service)]


def get_recovery_service(request: Request, uow: UowDep) -> PasswordRecoveryService:
    """Arma el servicio para recuperar la contraseña con la sesión de la petición."""
    return PasswordRecoveryService(
        users=SqlAlchemyUserRepository(uow.session),
        resets=SqlAlchemyPasswordResetRepository(uow.session),
        uow=uow,
        hasher=BcryptPasswordHasher(),
        reset_url=request.app.state.settings.password_reset_url,
        refresh_tokens=SqlAlchemyRefreshTokenRepository(uow.session),
        throttles=SqlAlchemyLoginThrottleRepository(uow.session),
    )


def get_mailer(request: Request) -> PasswordResetMailer:
    """Envío de correos configurado al crear la aplicación (SMTP, log o uno falso en pruebas)."""
    return request.app.state.mailer


# Atajos para inyectar el servicio de recuperación y el envío de correos.
RecoveryServiceDep = Annotated[PasswordRecoveryService, Depends(get_recovery_service)]
MailerDep = Annotated[PasswordResetMailer, Depends(get_mailer)]
