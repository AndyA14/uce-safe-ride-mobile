from typing import Annotated

from fastapi import Depends

from app.contexts.riders.application.services import RiderService
from app.contexts.riders.infrastructure.adapters import (
    IdentityStudentDirectory,
    TransitRouteChecker,
)
from app.contexts.riders.infrastructure.repository import (
    SqlAlchemyRiderProfileRepository,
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
