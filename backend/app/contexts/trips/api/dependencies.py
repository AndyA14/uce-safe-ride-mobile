from typing import Annotated

from fastapi import Depends

from app.contexts.trips.application.services import TripService
from app.contexts.trips.infrastructure.adapters import (
    ConductRiderEligibility,
    FleetOperationsAdapter,
    InspectionsDepartureClearance,
    TransitRouteCatalog,
)
from app.contexts.trips.infrastructure.repository import SqlAlchemyTripRepository
from app.shared.api.dependencies import UowDep


def get_trip_service(uow: UowDep) -> TripService:
    return TripService(
        trips=SqlAlchemyTripRepository(uow.session),
        routes=TransitRouteCatalog(uow.session),
        fleet=FleetOperationsAdapter(uow.session),
        uow=uow,
        clearance=InspectionsDepartureClearance(uow.session),
        eligibility=ConductRiderEligibility(uow.session),
    )


TripServiceDep = Annotated[TripService, Depends(get_trip_service)]
