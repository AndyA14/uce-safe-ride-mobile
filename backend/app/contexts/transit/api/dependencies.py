from typing import Annotated

from fastapi import Depends

from app.contexts.transit.application.services import TransitService
from app.contexts.transit.infrastructure.repository import (
    SqlAlchemyRouteRepository,
    SqlAlchemyStopRepository,
)
from app.shared.api.dependencies import UowDep


def get_transit_service(uow: UowDep) -> TransitService:
    return TransitService(
        stops=SqlAlchemyStopRepository(uow.session),
        routes=SqlAlchemyRouteRepository(uow.session),
        uow=uow,
    )


TransitServiceDep = Annotated[TransitService, Depends(get_transit_service)]
