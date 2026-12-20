from typing import Annotated

from fastapi import Depends

from app.contexts.riders.application.reminders import ReminderService
from app.contexts.riders.application.services import RiderService
from app.contexts.riders.infrastructure.adapters import (
    IdentityStudentDirectory,
    TransitRouteChecker,
    TransitRouteStopNames,
)
from app.contexts.riders.infrastructure.repository import (
    SqlAlchemyRiderProfileRepository,
    SqlAlchemyTripReminderRepository,
)
from app.shared.api.dependencies import UowDep


def get_rider_service(uow: UowDep) -> RiderService:
    return RiderService(
        profiles=SqlAlchemyRiderProfileRepository(uow.session),
        students=IdentityStudentDirectory(uow.session),
        routes=TransitRouteChecker(uow.session),
        uow=uow,
    )


RiderServiceDep = Annotated[RiderService, Depends(get_rider_service)]


def get_reminder_service(uow: UowDep) -> ReminderService:
    """Arma el servicio de recordatorios con la sesión de la petición."""
    return ReminderService(
        reminders=SqlAlchemyTripReminderRepository(uow.session),
        stops=TransitRouteStopNames(uow.session),
        uow=uow,
    )


ReminderServiceDep = Annotated[ReminderService, Depends(get_reminder_service)]
