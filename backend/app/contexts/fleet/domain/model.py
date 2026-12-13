import re
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from uuid import UUID

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue

_PLATE_RE = re.compile(r"^([A-Z]{3})-?(\d{3,4})$")
MAX_CAPACITY = 90


@dataclass(frozen=True)
class Plate:
    """Placa vehicular ecuatoriana: tres letras y tres o cuatro dígitos (ABC-1234)."""

    value: str

    def __post_init__(self) -> None:
        match = _PLATE_RE.match(self.value.strip().upper().replace(" ", ""))
        if not match:
            raise InvalidValue("Placa inválida (formato esperado: ABC-1234)")
        object.__setattr__(self, "value", f"{match.group(1)}-{match.group(2)}")


@dataclass(frozen=True)
class NationalId:
    """Cédula ecuatoriana de 10 dígitos validada con el algoritmo módulo 10."""

    value: str

    def __post_init__(self) -> None:
        digits = self.value.strip()
        if not (len(digits) == 10 and digits.isdigit()):
            raise InvalidValue("La cédula debe tener 10 dígitos")
        province = int(digits[:2])
        if not (1 <= province <= 24 or province == 30) or int(digits[2]) >= 6:
            raise InvalidValue("Cédula inválida")
        total = 0
        for index, char in enumerate(digits[:9]):
            product = int(char) * (2 if index % 2 == 0 else 1)
            total += product - 9 if product > 9 else product
        check = (10 - total % 10) % 10
        if check != int(digits[9]):
            raise InvalidValue("Cédula inválida")
        object.__setattr__(self, "value", digits)


class VehicleKind(StrEnum):
    BUS = "BUS"
    MINIBUS = "MINIBUS"


class VehicleStatus(StrEnum):
    AVAILABLE = "AVAILABLE"
    IN_SERVICE = "IN_SERVICE"
    MAINTENANCE = "MAINTENANCE"
    RETIRED = "RETIRED"


@dataclass(kw_only=True, eq=False)
class Vehicle(AggregateRoot):
    plate: Plate
    kind: VehicleKind
    capacity: int
    model: str | None = None
    status: VehicleStatus = VehicleStatus.AVAILABLE

    def __post_init__(self) -> None:
        self._validate_capacity(self.capacity)

    @staticmethod
    def _validate_capacity(capacity: int) -> None:
        if not 1 <= capacity <= MAX_CAPACITY:
            raise InvalidValue(f"La capacidad debe estar entre 1 y {MAX_CAPACITY}")

    def update(
        self,
        *,
        plate: Plate | None = None,
        kind: VehicleKind | None = None,
        capacity: int | None = None,
        model: str | None = None,
    ) -> None:
        if capacity is not None and capacity != self.capacity:
            if self.status == VehicleStatus.IN_SERVICE:
                raise BusinessRuleViolation("No se puede cambiar la capacidad durante un viaje")
            self._validate_capacity(capacity)
            self.capacity = capacity
        if plate is not None:
            self.plate = plate
        if kind is not None:
            self.kind = kind
        if model is not None:
            self.model = model or None

    def change_status(self, status: VehicleStatus) -> None:
        """Cambio administrativo de estado. IN_SERVICE solo lo asigna un viaje."""
        if self.status == VehicleStatus.IN_SERVICE:
            raise BusinessRuleViolation("El vehículo está en un viaje; finalízalo primero")
        if status == VehicleStatus.IN_SERVICE:
            raise BusinessRuleViolation("El estado IN_SERVICE lo asigna el inicio de un viaje")
        self.status = status

    def ensure_schedulable(self) -> None:
        if self.status in (VehicleStatus.MAINTENANCE, VehicleStatus.RETIRED):
            raise BusinessRuleViolation(f"El vehículo {self.plate.value} no está disponible")

    def put_in_service(self) -> None:
        if self.status != VehicleStatus.AVAILABLE:
            raise BusinessRuleViolation(f"El vehículo {self.plate.value} no está disponible (estado: {self.status})")
        self.status = VehicleStatus.IN_SERVICE

    def release(self) -> None:
        if self.status == VehicleStatus.IN_SERVICE:
            self.status = VehicleStatus.AVAILABLE


class DriverStatus(StrEnum):
    OFFLINE = "OFFLINE"
    AVAILABLE = "AVAILABLE"
    ON_ROUTE = "ON_ROUTE"


@dataclass(kw_only=True, eq=False)
class Driver(AggregateRoot):
    """Perfil operativo de un conductor. ``user_id`` enlaza con su cuenta (identity)."""

    user_id: UUID
    full_name: str
    national_id: NationalId
    license_number: str
    license_expires_on: date
    phone: str | None = None
    status: DriverStatus = DriverStatus.OFFLINE

    def __post_init__(self) -> None:
        self.license_number = self.license_number.strip().upper()
        if len(self.license_number) < 5:
            raise InvalidValue("Número de licencia inválido")

    def license_valid_on(self, day: date) -> bool:
        return self.license_expires_on >= day

    def update(
        self,
        *,
        full_name: str | None = None,
        phone: str | None = None,
        license_number: str | None = None,
        license_expires_on: date | None = None,
    ) -> None:
        if full_name is not None:
            self.full_name = full_name.strip()
        if phone is not None:
            self.phone = phone.strip() or None
        if license_number is not None:
            self.license_number = license_number.strip().upper()
        if license_expires_on is not None:
            self.license_expires_on = license_expires_on

    def go_online(self, today: date) -> None:
        if not self.license_valid_on(today):
            raise BusinessRuleViolation("La licencia de conducir está vencida")
        if self.status == DriverStatus.ON_ROUTE:
            raise BusinessRuleViolation("El conductor está en ruta")
        self.status = DriverStatus.AVAILABLE

    def go_offline(self) -> None:
        if self.status == DriverStatus.ON_ROUTE:
            raise BusinessRuleViolation("Finaliza el viaje antes de desconectarte")
        self.status = DriverStatus.OFFLINE

    def start_route(self, today: date) -> None:
        if not self.license_valid_on(today):
            raise BusinessRuleViolation("La licencia de conducir está vencida")
        if self.status == DriverStatus.ON_ROUTE:
            raise BusinessRuleViolation("El conductor ya tiene un viaje en curso")
        self.status = DriverStatus.ON_ROUTE

    def finish_route(self) -> None:
        if self.status == DriverStatus.ON_ROUTE:
            self.status = DriverStatus.AVAILABLE
