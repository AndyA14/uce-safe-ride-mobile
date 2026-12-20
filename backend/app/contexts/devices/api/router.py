from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, status

from app.contexts.devices.api.dependencies import DeviceServiceDep
from app.contexts.devices.api.schemas import (
    DeviceIn,
    DeviceInstallIn,
    DeviceOut,
    DeviceStatusIn,
    DeviceWithKeyOut,
)
from app.contexts.tracking.api.dependencies import LiveHubDep
from app.contexts.tracking.api.schemas import (
    PositionIn,
    PositionOut,
    live_position_message,
)
from app.shared.api.dependencies import AdminUser, StaffReader

router = APIRouter(prefix="/devices", tags=["devices (IoT)"])


@router.get("", response_model=list[DeviceOut])
def list_devices(_: StaffReader, service: DeviceServiceDep, vehicle_id: UUID | None = None):
    return [DeviceOut.from_domain(d) for d in service.list(vehicle_id)]


@router.post("", response_model=DeviceWithKeyOut, status_code=status.HTTP_201_CREATED)
def register_device(payload: DeviceIn, _: AdminUser, service: DeviceServiceDep):
    device, api_key = service.register(payload.serial_number, payload.kind, payload.vehicle_id)
    return DeviceWithKeyOut(**DeviceOut.from_domain(device).model_dump(), api_key=api_key)


@router.put("/{device_id}/vehicle", response_model=DeviceOut)
def install_device(device_id: UUID, payload: DeviceInstallIn, _: AdminUser, service: DeviceServiceDep):
    return DeviceOut.from_domain(service.install(device_id, payload.vehicle_id))


@router.patch("/{device_id}/status", response_model=DeviceOut)
def set_device_status(device_id: UUID, payload: DeviceStatusIn, _: AdminUser, service: DeviceServiceDep):
    return DeviceOut.from_domain(service.set_enabled(device_id, payload.enabled))


@router.post("/{device_id}/rotate-key", response_model=DeviceWithKeyOut)
def rotate_device_key(device_id: UUID, _: AdminUser, service: DeviceServiceDep):
    device, api_key = service.rotate_key(device_id)
    return DeviceWithKeyOut(**DeviceOut.from_domain(device).model_dump(), api_key=api_key)


@router.post("/telemetry/heartbeat", status_code=status.HTTP_204_NO_CONTENT)
def device_heartbeat(
    service: DeviceServiceDep,
    x_device_key: Annotated[str, Header(description="Clave del dispositivo")],
) -> None:
    """Señal de vida del equipo (cada pocos minutos). El chequeo previo la usa para saber qué sensores
    están conectados."""
    service.heartbeat(x_device_key)


@router.post("/telemetry/location", response_model=PositionOut, status_code=status.HTTP_201_CREATED)
def ingest_location(
    payload: PositionIn,
    service: DeviceServiceDep,
    hub: LiveHubDep,
    x_device_key: Annotated[str, Header(description="Clave del dispositivo")],
) -> PositionOut:
    """Ingesta de GPS desde el dispositivo IoT del bus (autenticado con su clave)."""
    report = service.ingest_location(x_device_key, payload.to_input())
    if report.trip_id is not None:
        hub.publish_threadsafe(report.trip_id, live_position_message(report))
    return PositionOut.from_domain(report)
