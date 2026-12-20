from uuid import UUID

from fastapi import APIRouter, status

from app.contexts.fleet.api.dependencies import FleetServiceDep
from app.contexts.fleet.api.schemas import (
    DriverAvailabilityIn,
    DriverIn,
    DriverOut,
    DriverUpdateIn,
    MyDriverContactIn,
    VehicleIn,
    VehicleOut,
    VehicleStatusIn,
    VehicleUpdateIn,
)
from app.contexts.fleet.domain.model import DriverStatus, VehicleStatus
from app.shared.api.dependencies import AdminUser, CurrentUser, DriverUser, StaffReader

vehicles_router = APIRouter(prefix="/vehicles", tags=["fleet"])
drivers_router = APIRouter(prefix="/drivers", tags=["fleet"])


@vehicles_router.get("", response_model=list[VehicleOut])
def list_vehicles(_: CurrentUser, service: FleetServiceDep, status: VehicleStatus | None = None):
    return [VehicleOut.from_domain(v) for v in service.list_vehicles(status)]


@vehicles_router.post("", response_model=VehicleOut, status_code=status.HTTP_201_CREATED)
def register_vehicle(payload: VehicleIn, _: AdminUser, service: FleetServiceDep) -> VehicleOut:
    vehicle = service.register_vehicle(payload.plate, payload.kind, payload.capacity, payload.model)
    return VehicleOut.from_domain(vehicle)


@vehicles_router.get("/{vehicle_id}", response_model=VehicleOut)
def get_vehicle(vehicle_id: UUID, _: CurrentUser, service: FleetServiceDep) -> VehicleOut:
    return VehicleOut.from_domain(service.get_vehicle(vehicle_id))


@vehicles_router.patch("/{vehicle_id}", response_model=VehicleOut)
def update_vehicle(vehicle_id: UUID, payload: VehicleUpdateIn, _: AdminUser, service: FleetServiceDep) -> VehicleOut:
    vehicle = service.update_vehicle(vehicle_id, **payload.model_dump(exclude_unset=True))
    return VehicleOut.from_domain(vehicle)


@vehicles_router.patch("/{vehicle_id}/status", response_model=VehicleOut)
def change_vehicle_status(
    vehicle_id: UUID, payload: VehicleStatusIn, _: AdminUser, service: FleetServiceDep
) -> VehicleOut:
    return VehicleOut.from_domain(service.change_vehicle_status(vehicle_id, payload.status))


@drivers_router.get("/me", response_model=DriverOut)
def my_driver_profile(user: DriverUser, service: FleetServiceDep) -> DriverOut:
    return DriverOut.from_domain(service.driver_for_user(user.user_id))


@drivers_router.patch("/me", response_model=DriverOut)
def update_my_contact(payload: MyDriverContactIn, user: DriverUser, service: FleetServiceDep) -> DriverOut:
    return DriverOut.from_domain(service.update_my_contact(user.user_id, payload.phone))


@drivers_router.put("/me/availability", response_model=DriverOut)
def set_my_availability(payload: DriverAvailabilityIn, user: DriverUser, service: FleetServiceDep) -> DriverOut:
    """El conductor se conecta (AVAILABLE) o desconecta (OFFLINE)."""
    return DriverOut.from_domain(service.set_driver_availability(user.user_id, payload.online))


@drivers_router.get("", response_model=list[DriverOut])
def list_drivers(_: StaffReader, service: FleetServiceDep, status: DriverStatus | None = None):
    return [DriverOut.from_domain(d) for d in service.list_drivers(status)]


@drivers_router.post("", response_model=DriverOut, status_code=status.HTTP_201_CREATED)
def register_driver(payload: DriverIn, _: AdminUser, service: FleetServiceDep) -> DriverOut:
    return DriverOut.from_domain(service.register_driver(**payload.model_dump()))


@drivers_router.get("/{driver_id}", response_model=DriverOut)
def get_driver(driver_id: UUID, _: StaffReader, service: FleetServiceDep) -> DriverOut:
    return DriverOut.from_domain(service.get_driver(driver_id))


@drivers_router.patch("/{driver_id}", response_model=DriverOut)
def update_driver(driver_id: UUID, payload: DriverUpdateIn, _: AdminUser, service: FleetServiceDep) -> DriverOut:
    driver = service.update_driver(driver_id, **payload.model_dump(exclude_unset=True))
    return DriverOut.from_domain(driver)
