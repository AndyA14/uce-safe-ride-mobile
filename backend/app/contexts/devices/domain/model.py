import hashlib
import secrets
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue


class DeviceKind(StrEnum):
    GPS_TRACKER = "GPS_TRACKER"
    SPEED_SENSOR = "SPEED_SENSOR"
    CAMERA = "CAMERA"
    GATEWAY = "GATEWAY"


# Tipos de dispositivo que pueden reportar ubicación.
LOCATION_CAPABLE = {DeviceKind.GPS_TRACKER, DeviceKind.GATEWAY}


def hash_api_key(api_key: str) -> str:
    # La clave es aleatoria de 256 bits, así que SHA-256 basta (no es una contraseña humana).
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


@dataclass(kw_only=True, eq=False)
class Device(AggregateRoot):
    """Dispositivo IoT instalado en un bus (GPS, sensor de velocidad, cámara...)."""

    serial_number: str
    kind: DeviceKind
    api_key_hash: str
    vehicle_id: UUID | None = None
    enabled: bool = True
    last_seen_at: datetime | None = None

    def __post_init__(self) -> None:
        self.serial_number = self.serial_number.strip().upper()
        if len(self.serial_number) < 4:
            raise InvalidValue("Número de serie inválido")

    @classmethod
    def register(cls, *, serial_number: str, kind: DeviceKind, vehicle_id: UUID | None) -> tuple["Device", str]:
        """Devuelve el dispositivo y su clave en texto plano (se muestra una sola vez)."""
        api_key = secrets.token_urlsafe(32)
        device = cls(
            serial_number=serial_number,
            kind=kind,
            api_key_hash=hash_api_key(api_key),
            vehicle_id=vehicle_id,
        )
        return device, api_key

    def rotate_key(self) -> str:
        api_key = secrets.token_urlsafe(32)
        self.api_key_hash = hash_api_key(api_key)
        return api_key

    def install_on(self, vehicle_id: UUID | None) -> None:
        self.vehicle_id = vehicle_id

    def disable(self) -> None:
        self.enabled = False

    def enable(self) -> None:
        self.enabled = True

    def heartbeat(self, now: datetime) -> None:
        """El equipo avisa que sigue encendido y conectado (lo usa el chequeo previo).

        Sirve para los equipos que no envían posición: cámara, sensor de velocidad y gateway.
        """
        if not self.enabled:
            raise BusinessRuleViolation("El dispositivo está deshabilitado")
        if self.vehicle_id is None:
            raise BusinessRuleViolation("El dispositivo no está instalado en ningún vehículo")
        self.last_seen_at = now

    def accept_location_report(self, now: datetime) -> UUID:
        """Valida que el dispositivo pueda reportar ubicación y devuelve su vehículo."""
        if not self.enabled:
            raise BusinessRuleViolation("El dispositivo está deshabilitado")
        if self.kind not in LOCATION_CAPABLE:
            raise BusinessRuleViolation("Este tipo de dispositivo no reporta ubicación")
        if self.vehicle_id is None:
            raise BusinessRuleViolation("El dispositivo no está instalado en ningún vehículo")
        self.last_seen_at = now
        return self.vehicle_id
