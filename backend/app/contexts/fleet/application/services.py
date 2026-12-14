from datetime import date
from uuid import UUID

from app.contexts.fleet.application.ports import UserDirectory, VehicleTrips
from app.contexts.fleet.domain.model import (
    Driver,
    DriverStatus,
    NationalId,
    Plate,
    Vehicle,
    VehicleKind,
    VehicleStatus,
)
from app.contexts.fleet.domain.repository import DriverRepository, VehicleRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import AlreadyExists, BusinessRuleViolation, NotFound
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now


class FleetService:
    def __init__(
        self,
        vehicles: VehicleRepository,
        drivers: DriverRepository,
        users: UserDirectory,
        trips: VehicleTrips,
        uow: UnitOfWork,
    ) -> None:
        self._vehicles = vehicles
        self._drivers = drivers
        self._users = users
        self._trips = trips
        self._uow = uow

    # ---- Vehículos ----
    def register_vehicle(self, plate: str, kind: VehicleKind, capacity: int, model: str | None) -> Vehicle:
        plate_vo = Plate(plate)
        if self._vehicles.get_by_plate(plate_vo):
            raise AlreadyExists("Ya existe un vehículo con esa placa")
        vehicle = Vehicle(plate=plate_vo, kind=kind, capacity=capacity, model=model)
        self._vehicles.save(vehicle)
        self._uow.commit()
        return vehicle

    def update_vehicle(
        self,
        vehicle_id: UUID,
        plate: str | None = None,
        kind: VehicleKind | None = None,
        capacity: int | None = None,
        model: str | None = None,
    ) -> Vehicle:
        vehicle = self.get_vehicle(vehicle_id)
        plate_vo = Plate(plate) if plate else None
        if plate_vo and plate_vo != vehicle.plate and self._vehicles.get_by_plate(plate_vo):
            raise AlreadyExists("Ya existe un vehículo con esa placa")
        previous_capacity = vehicle.capacity
        vehicle.update(plate=plate_vo, kind=kind, capacity=capacity, model=model)
        if vehicle.capacity < previous_capacity:
            # Cada viaje copió la capacidad al programarse: no puede quedar con más asientos
            # (ni más pasajeros) que el bus. Si se aumenta, los viajes se dejan como están.
            self._trips.limit_capacity_of_open_trips(vehicle.id, vehicle.capacity)
        self._vehicles.save(vehicle)
        self._uow.commit()
        return vehicle

    def change_vehicle_status(self, vehicle_id: UUID, status: VehicleStatus) -> Vehicle:
        vehicle = self.get_vehicle(vehicle_id)
        vehicle.change_status(status)
        self._vehicles.save(vehicle)
        self._uow.commit()
        return vehicle

    def get_vehicle(self, vehicle_id: UUID) -> Vehicle:
        vehicle = self._vehicles.get(vehicle_id)
        if vehicle is None:
            raise NotFound("Vehículo no encontrado")
        return vehicle

    def list_vehicles(self, status: VehicleStatus | None = None) -> list[Vehicle]:
        return self._vehicles.list(status)

    # ---- Conductores ----
    def register_driver(
        self,
        user_id: UUID,
        full_name: str,
        national_id: str,
        license_number: str,
        license_expires_on: date,
        phone: str | None,
    ) -> Driver:
        if self._users.active_role_of(user_id) != Role.DRIVER:
            raise BusinessRuleViolation("La cuenta indicada no es una cuenta activa de conductor")
        if self._drivers.get_by_user(user_id):
            raise AlreadyExists("Esa cuenta ya tiene un perfil de conductor")
        nid = NationalId(national_id)
        self._ensure_unique(nid, license_number)
        driver = Driver(
            user_id=user_id,
            full_name=full_name,
            national_id=nid,
            license_number=license_number,
            license_expires_on=license_expires_on,
            phone=phone,
        )
        self._drivers.save(driver)
        self._uow.commit()
        return driver

    def update_driver(self, driver_id: UUID, **changes) -> Driver:
        driver = self.get_driver(driver_id)
        if changes.get("license_number"):
            self._ensure_unique(driver.national_id, changes["license_number"], exclude=driver.id)
        driver.update(**changes)
        self._drivers.save(driver)
        self._uow.commit()
        return driver

    def driver_for_user(self, user_id: UUID) -> Driver:
        driver = self._drivers.get_by_user(user_id)
        if driver is None:
            raise NotFound("No tienes un perfil de conductor; pídelo al administrador")
        return driver

    def set_driver_availability(self, user_id: UUID, online: bool) -> Driver:
        driver = self.driver_for_user(user_id)
        if online:
            driver.go_online(utc_now().date())
        else:
            driver.go_offline()
        self._drivers.save(driver)
        self._uow.commit()
        return driver

    def update_my_contact(self, user_id: UUID, phone: str | None) -> Driver:
        driver = self.driver_for_user(user_id)
        driver.update(phone=phone)
        self._drivers.save(driver)
        self._uow.commit()
        return driver

    def get_driver(self, driver_id: UUID) -> Driver:
        driver = self._drivers.get(driver_id)
        if driver is None:
            raise NotFound("Conductor no encontrado")
        return driver

    def list_drivers(self, status: DriverStatus | None = None) -> list[Driver]:
        return self._drivers.list(status)

    def _ensure_unique(self, national_id: NationalId, license_number: str, exclude: UUID | None = None) -> None:
        conflict = self._drivers.find_conflict(national_id, license_number.strip().upper(), exclude)
        if conflict:
            raise AlreadyExists("La cédula o la licencia ya están registradas en otro conductor")
