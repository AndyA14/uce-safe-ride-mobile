"""Inyección de dependencias de la API de seguridad."""

from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.contexts.safety.application.ports import ContactMessenger
from app.contexts.safety.application.services import SafetyService
from app.contexts.safety.application.sharing import SharingService
from app.contexts.safety.infrastructure.adapters import (
    IdentityStudentNames,
    TrackingLastKnownPosition,
    TripsShareableTrips,
    TripsTripLocator,
)
from app.contexts.safety.infrastructure.repository import (
    SqlAlchemyIncidentRepository,
    SqlAlchemyTripShareRepository,
    SqlAlchemyTrustedContactRepository,
)
from app.shared.api.dependencies import UowDep, require_roles
from app.shared.application.unit_of_work import UnitOfWork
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


def get_sharing_service(uow: UowDep, request: Request) -> SharingService:
    """Arma el servicio del Centro de seguridad con la sesión de la petición."""
    return build_sharing_service(uow.session, uow, request.app.state.settings.trip_share_url)


def build_sharing_service(session: Session, uow: UnitOfWork, share_url: str) -> SharingService:
    """También lo usan los manejadores de eventos (aviso a los contactos con un SOS)."""
    return SharingService(
        contacts=SqlAlchemyTrustedContactRepository(session),
        shares=SqlAlchemyTripShareRepository(session),
        trips=TripsShareableTrips(session),
        locator=TripsTripLocator(session),
        names=IdentityStudentNames(session),
        uow=uow,
        share_url=share_url,
    )


def get_contact_messenger(request: Request) -> ContactMessenger:
    """Canal de mensajes a los contactos (en las pruebas se reemplaza)."""
    return request.app.state.contact_messenger


# Atajos para inyectar el servicio y el canal de mensajes.
SharingServiceDep = Annotated[SharingService, Depends(get_sharing_service)]
ContactMessengerDep = Annotated[ContactMessenger, Depends(get_contact_messenger)]
