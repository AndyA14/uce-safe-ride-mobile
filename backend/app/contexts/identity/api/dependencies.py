from typing import Annotated

from fastapi import Depends, Request

from app.contexts.identity.application.ports import PasswordResetMailer
from app.contexts.identity.application.services import IdentityService, PasswordRecoveryService
from app.contexts.identity.infrastructure.repository import (
    SqlAlchemyPasswordResetRepository,
    SqlAlchemyUserRepository,
)
from app.shared.api.dependencies import UowDep
from app.shared.security.passwords import BcryptPasswordHasher


def get_identity_service(request: Request, uow: UowDep) -> IdentityService:
    return IdentityService(
        users=SqlAlchemyUserRepository(uow.session),
        uow=uow,
        hasher=BcryptPasswordHasher(),
        tokens=request.app.state.token_service,
        institutional_domain=request.app.state.settings.uce_email_domain,
    )


IdentityServiceDep = Annotated[IdentityService, Depends(get_identity_service)]


def get_recovery_service(request: Request, uow: UowDep) -> PasswordRecoveryService:
    """Arma el servicio para recuperar la contraseña con la sesión de la petición."""
    return PasswordRecoveryService(
        users=SqlAlchemyUserRepository(uow.session),
        resets=SqlAlchemyPasswordResetRepository(uow.session),
        uow=uow,
        hasher=BcryptPasswordHasher(),
        reset_url=request.app.state.settings.password_reset_url,
    )


def get_mailer(request: Request) -> PasswordResetMailer:
    """Envío de correos configurado al crear la aplicación (SMTP, log o uno falso en pruebas)."""
    return request.app.state.mailer


# Atajos para inyectar el servicio de recuperación y el envío de correos.
RecoveryServiceDep = Annotated[PasswordRecoveryService, Depends(get_recovery_service)]
MailerDep = Annotated[PasswordResetMailer, Depends(get_mailer)]
