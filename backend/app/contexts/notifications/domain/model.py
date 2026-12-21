import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import InvalidValue
from app.shared.domain.time import utc_now


class NotificationKind(StrEnum):
    TRIP_ASSIGNED = "TRIP_ASSIGNED"
    SEAT_RESERVED = "SEAT_RESERVED"
    TRIP_STARTED = "TRIP_STARTED"
    TRIP_CANCELLED = "TRIP_CANCELLED"
    TRIP_MISSED = "TRIP_MISSED"
    # Para quien sigue una ruta (favorita): salió un bus de esa ruta.
    ROUTE_DEPARTED = "ROUTE_DEPARTED"
    # Para el estudiante con reserva: su bus está a 5 minutos o menos de su parada.
    BUS_APPROACHING = "BUS_APPROACHING"
    # Aviso del conductor a la ruta (salida en 5 min, retraso, llegada a la UCE, último viaje).
    DRIVER_ANNOUNCEMENT = "DRIVER_ANNOUNCEMENT"
    # Para la central (administradores): llegó una incidencia o un SOS, o se canceló.
    SAFETY_ALERT = "SAFETY_ALERT"
    # Para quien reportó: la central atendió o cerró su incidencia.
    INCIDENT_UPDATE = "INCIDENT_UPDATE"
    # Para la central: el sistema detectó un problema en un bus (velocidad, GPS, batería).
    VEHICLE_ALERT = "VEHICLE_ALERT"
    # Para la central: un bus no pasó el chequeo previo y no puede salir.
    PRE_TRIP_CHECK_FAILED = "PRE_TRIP_CHECK_FAILED"
    # Para el estudiante: llegó la hora de su recordatorio de viaje.
    TRIP_REMINDER = "TRIP_REMINDER"
    # Para el estudiante: terminó su viaje, puede calificarlo.
    RATE_TRIP = "RATE_TRIP"
    # Para la central: un conductor reportó a un pasajero.
    PASSENGER_REPORTED = "PASSENGER_REPORTED"
    # Para el estudiante: Seguridad lo advirtió por un reporte.
    CONDUCT_WARNING = "CONDUCT_WARNING"
    # Para el estudiante: su cuenta fue suspendida.
    ACCOUNT_SUSPENDED = "ACCOUNT_SUSPENDED"
    # Para la central: un estudiante apeló su suspensión.
    APPEAL_SUBMITTED = "APPEAL_SUBMITTED"
    # Para el estudiante: se resolvió su apelación.
    APPEAL_RESOLVED = "APPEAL_RESOLVED"
    # Para la central: alguien escribió a soporte.
    SUPPORT_TICKET_OPENED = "SUPPORT_TICKET_OPENED"
    # Para quien escribió: la central respondió o cerró la conversación.
    SUPPORT_REPLY = "SUPPORT_REPLY"
    SUPPORT_CLOSED = "SUPPORT_CLOSED"
    # Para el estudiante: apareció su objeto perdido, o la central dejó de buscarlo.
    LOST_ITEM_FOUND = "LOST_ITEM_FOUND"
    LOST_ITEM_NOT_FOUND = "LOST_ITEM_NOT_FOUND"
    # Para el estudiante suscrito a un horario: no se pudo reservar solo su asiento.
    AUTO_RESERVE_FAILED = "AUTO_RESERVE_FAILED"
    GENERAL = "GENERAL"


@dataclass(kw_only=True, eq=False)
class Notification(AggregateRoot):
    """Aviso dentro de la app para un usuario (bandeja de entrada)."""

    recipient_id: UUID
    kind: NotificationKind
    title: str
    body: str
    data: dict[str, str] = field(default_factory=dict)
    created_at: datetime = field(default_factory=utc_now)
    read_at: datetime | None = None

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise InvalidValue("El aviso necesita un título")
        if len(self.title) > 120:
            raise InvalidValue("El título del aviso es demasiado largo")

    @property
    def is_read(self) -> bool:
        return self.read_at is not None

    def mark_read(self, when: datetime | None = None) -> None:
        if self.read_at is None:
            self.read_at = when or utc_now()


# ---------------------------------------------------------------------------
# Dispositivos para notificaciones push
# ---------------------------------------------------------------------------

# Formato de los tokens que entrega Expo en el teléfono, por ejemplo
# "ExponentPushToken[xxxxxxxxxxxxxxxxxxxxxx]" (los SDK nuevos usan "ExpoPushToken[...]").
EXPO_PUSH_TOKEN_PATTERN = re.compile(r"^(ExponentPushToken|ExpoPushToken)\[[A-Za-z0-9_-]+\]$")

# Longitud máxima del token que se acepta (los reales tienen ~41 caracteres).
MAX_PUSH_TOKEN_LENGTH = 255


class DevicePlatform(StrEnum):
    """Sistema operativo del teléfono que registra el token."""

    ANDROID = "android"
    IOS = "ios"


@dataclass(kw_only=True, eq=False)
class PushDevice(AggregateRoot):
    """Teléfono de un usuario que puede recibir notificaciones push mediante Expo.

    Un usuario puede tener varios teléfonos y cada token pertenece a un solo usuario:
    si otra persona inicia sesión en el mismo teléfono, el token pasa a ser suyo.
    """

    # Usuario dueño del teléfono (cuenta de identity).
    user_id: UUID
    # Token que genera Expo para enviar notificaciones a este teléfono.
    token: str
    # Android o iOS (sirve para estadísticas y para depurar envíos).
    platform: DevicePlatform
    # Fecha en que se registró el token por primera vez.
    registered_at: datetime = field(default_factory=utc_now)
    # Última vez que la app volvió a registrar el token (al abrirla o iniciar sesión).
    last_seen_at: datetime = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        """Valida el token al crear el dispositivo."""
        self.token = self.token.strip()
        if len(self.token) > MAX_PUSH_TOKEN_LENGTH or not EXPO_PUSH_TOKEN_PATTERN.match(self.token):
            raise InvalidValue("El token de notificaciones no tiene el formato de Expo")

    def refresh(self, user_id: UUID, platform: DevicePlatform, when: datetime | None = None) -> None:
        """Actualiza el dispositivo cuando la app vuelve a registrar el mismo token.

        Si quien inicia sesión es otro usuario, el teléfono pasa a ser suyo para que
        los avisos del dueño anterior no le lleguen a la persona nueva.
        """
        self.user_id = user_id
        self.platform = platform
        self.last_seen_at = when or utc_now()
