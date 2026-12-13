from typing import Annotated

from fastapi import Depends, Request

from app.contexts.tracking.application.services import TrackingService
from app.contexts.tracking.infrastructure.adapters import (
    TransitStopLocator,
    TripsDirectoryAdapter,
)
from app.contexts.tracking.infrastructure.live_hub import LiveTripHub
from app.contexts.tracking.infrastructure.repository import SqlAlchemyPositionRepository
from app.shared.api.dependencies import UowDep


def get_tracking_service(uow: UowDep) -> TrackingService:
    return TrackingService(
        positions=SqlAlchemyPositionRepository(uow.session),
        trips=TripsDirectoryAdapter(uow.session),
        stops=TransitStopLocator(uow.session),
        uow=uow,
    )


def get_live_hub(request: Request) -> LiveTripHub:
    return request.app.state.live_hub


TrackingServiceDep = Annotated[TrackingService, Depends(get_tracking_service)]
LiveHubDep = Annotated[LiveTripHub, Depends(get_live_hub)]
