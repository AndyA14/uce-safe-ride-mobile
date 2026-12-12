from typing import Annotated

from fastapi import Depends, Request

from app.contexts.identity.application.services import IdentityService
from app.contexts.identity.infrastructure.repository import SqlAlchemyUserRepository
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
