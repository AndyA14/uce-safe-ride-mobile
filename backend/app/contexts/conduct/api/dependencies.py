"""Inyección de dependencias de la API de conducta."""

from typing import Annotated

from fastapi import Depends

from app.contexts.conduct.application.services import ConductService
from app.contexts.conduct.infrastructure.adapters import IdentityPeople, TripsPassengers
from app.contexts.conduct.infrastructure.repository import (
    SqlAlchemyAppealRepository,
    SqlAlchemyPassengerReportRepository,
    SqlAlchemySuspensionRepository,
)
from app.shared.api.dependencies import UowDep


def get_conduct_service(uow: UowDep) -> ConductService:
    """Arma el servicio de conducta con la sesión de la petición."""
    session = uow.session
    return ConductService(
        reports=SqlAlchemyPassengerReportRepository(session),
        suspensions=SqlAlchemySuspensionRepository(session),
        appeals=SqlAlchemyAppealRepository(session),
        trips=TripsPassengers(session),
        people=IdentityPeople(session),
        uow=uow,
    )


# Atajo para inyectar el servicio en los endpoints.
ConductServiceDep = Annotated[ConductService, Depends(get_conduct_service)]
