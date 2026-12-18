"""Inyección de dependencias de la API de seguridad."""

from typing import Annotated

from fastapi import Depends

from app.contexts.safety.application.services import SafetyService
from app.contexts.safety.infrastructure.adapters import TrackingLastKnownPosition, TripsTripLocator
from app.contexts.safety.infrastructure.repository import SqlAlchemyIncidentRepository
from app.shared.api.dependencies import UowDep, require_roles
from app.shared.domain.roles import Role
from app.shared.security.tokens import TokenClaims


def get_safety_service(uow: UowDep) -> SafetyService:
    """Arma el servicio de seguridad con la sesión de la petición."""
    return SafetyService(
        incidents=SqlAlchemyIncidentRepository(uow.session),
        uow=uow,
        trips=TripsTripLocator(uow.session),
        positions=TrackingLastKnownPosition(uow.session),
    )


# Atajo para inyectar el servicio en los endpoints.
SafetyServiceDep = Annotated[SafetyService, Depends(get_safety_service)]

# Usuario que puede reportar: conductor o estudiante (los administradores atienden, no reportan).
ReporterUser = Annotated[TokenClaims, Depends(require_roles(Role.DRIVER, Role.STUDENT))]
