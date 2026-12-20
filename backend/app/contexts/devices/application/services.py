from uuid import UUID

from app.contexts.devices.application.ports import TelemetrySink, VehicleRegistry
from app.contexts.devices.domain.model import Device, DeviceKind, hash_api_key
from app.contexts.devices.domain.repository import DeviceRepository
from app.contexts.tracking.application.services import PositionInput
from app.contexts.tracking.domain.model import PositionReport
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import AlreadyExists, AuthenticationFailed, NotFound
from app.shared.domain.time import utc_now


class DeviceService:
    def __init__(
        self,
        devices: DeviceRepository,
        vehicles: VehicleRegistry,
        telemetry: TelemetrySink,
        uow: UnitOfWork,
    ) -> None:
        self._devices = devices
        self._vehicles = vehicles
        self._telemetry = telemetry
        self._uow = uow

    def register(self, serial_number: str, kind: DeviceKind, vehicle_id: UUID | None) -> tuple[Device, str]:
        if self._devices.get_by_serial(serial_number.strip().upper()):
            raise AlreadyExists("Ya existe un dispositivo con ese número de serie")
        self._ensure_vehicle(vehicle_id)
        device, api_key = Device.register(serial_number=serial_number, kind=kind, vehicle_id=vehicle_id)
        self._devices.save(device)
        self._uow.commit()
        return device, api_key

    def install(self, device_id: UUID, vehicle_id: UUID | None) -> Device:
        device = self.get(device_id)
        self._ensure_vehicle(vehicle_id)
        device.install_on(vehicle_id)
        return self._save(device)

    def set_enabled(self, device_id: UUID, enabled: bool) -> Device:
        device = self.get(device_id)
        device.enable() if enabled else device.disable()
        return self._save(device)

    def rotate_key(self, device_id: UUID) -> tuple[Device, str]:
        device = self.get(device_id)
        api_key = device.rotate_key()
        self._save(device)
        return device, api_key

    def get(self, device_id: UUID) -> Device:
        device = self._devices.get(device_id)
        if device is None:
            raise NotFound("Dispositivo no encontrado")
        return device

    def list(self, vehicle_id: UUID | None = None) -> list[Device]:
        return self._devices.list(vehicle_id)

    def authenticate(self, api_key: str) -> Device:
        device = self._devices.get_by_key_hash(hash_api_key(api_key))
        if device is None:
            raise AuthenticationFailed("Clave de dispositivo inválida")
        return device

    def heartbeat(self, api_key: str) -> None:
        """Registra la señal de vida de un equipo IoT."""
        device = self.authenticate(api_key)
        device.heartbeat(utc_now())
        self._save(device)

    def ingest_location(self, api_key: str, data: PositionInput) -> PositionReport:
        device = self.authenticate(api_key)
        vehicle_id = device.accept_location_report(utc_now())
        self._devices.save(device)
        # TrackingService confirma la transacción (incluye last_seen_at del dispositivo).
        return self._telemetry.record_vehicle_position(vehicle_id, data)

    def _ensure_vehicle(self, vehicle_id: UUID | None) -> None:
        if vehicle_id is not None and not self._vehicles.exists(vehicle_id):
            raise NotFound("Vehículo no encontrado")

    def _save(self, device: Device) -> Device:
        self._devices.save(device)
        self._uow.commit()
        return device
