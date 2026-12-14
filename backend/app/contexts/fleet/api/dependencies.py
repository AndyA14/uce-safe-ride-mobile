from typing import Annotated

from fastapi import Depends

from app.contexts.fleet.application.services import FleetService
from app.contexts.fleet.infrastructure.repository import (
    SqlAlchemyDriverRepository,
    SqlAlchemyVehicleRepository,
)
from app.contexts.fleet.infrastructure.user_directory import IdentityUserDirectory
from app.contexts.fleet.infrastructure.vehicle_trips import TripsVehicleTrips
from app.shared.api.dependencies import UowDep


def get_fleet_service(uow: UowDep) -> FleetService:
    return FleetService(
        vehicles=SqlAlchemyVehicleRepository(uow.session),
        drivers=SqlAlchemyDriverRepository(uow.session),
        users=IdentityUserDirectory(uow.session),
        trips=TripsVehicleTrips(uow.session),
        uow=uow,
    )


FleetServiceDep = Annotated[FleetService, Depends(get_fleet_service)]
