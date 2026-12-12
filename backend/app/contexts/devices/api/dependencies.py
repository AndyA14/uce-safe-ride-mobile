from typing import Annotated

from fastapi import Depends

from app.contexts.devices.application.services import DeviceService
from app.contexts.devices.infrastructure.adapters import (
    FleetVehicleRegistry,
    TrackingTelemetrySink,
)
from app.contexts.devices.infrastructure.repository import SqlAlchemyDeviceRepository
from app.contexts.tracking.api.dependencies import TrackingServiceDep
from app.shared.api.dependencies import UowDep


def get_device_service(uow: UowDep, tracking: TrackingServiceDep) -> DeviceService:
    return DeviceService(
        devices=SqlAlchemyDeviceRepository(uow.session),
        vehicles=FleetVehicleRegistry(uow.session),
        telemetry=TrackingTelemetrySink(tracking),
        uow=uow,
    )


DeviceServiceDep = Annotated[DeviceService, Depends(get_device_service)]
