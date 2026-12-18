"""Modelo de dominio de seguridad: incidencias del viaje y alertas SOS.

Una incidencia es un reporte que llega a la central de transporte UCE. Puede enviarla el
conductor (tráfico, falla mecánica, problema con un pasajero, accidente, clima o SOS) o un
estudiante (solo SOS, desde el "Centro de seguridad" de la app).

Ciclo de vida de una incidencia:

    OPEN ──(la central la atiende)──> ACKNOWLEDGED ──(la central la cierra)──> RESOLVED
      │                                    │
      └──────(quien reportó: "Estoy bien")─┴──> CANCELLED
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.contexts.safety.domain.events import (
    IncidentAcknowledged,
    IncidentCancelled,
    IncidentReported,
    IncidentResolved,
)
from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue, PermissionDenied
from app.shared.domain.geo import GeoPoint
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now

# Largo máximo del texto que escribe quien reporta (lo que cabe en el campo "Descripción").
MAX_DESCRIPTION_LENGTH = 500

# Largo máximo de la nota con la que la central cierra la incidencia.
MAX_RESOLUTION_NOTE_LENGTH = 500


class IncidentKind(StrEnum):
    """Tipo de incidencia. Coincide con los botones de la pantalla "Reportar incidencia"."""

    # Emergencia: botón rojo "Emergencia SOS" (conductor) o "Enviar alerta SOS" (estudiante).
    SOS = "SOS"
    # Congestión, vía cerrada o desvío.
    TRAFFIC = "TRAFFIC"
    # Falla del bus: frenos, llanta, motor...
    MECHANICAL = "MECHANICAL"
    # Problema con un pasajero a bordo.
    PASSENGER = "PASSENGER"
    # Choque o accidente en la vía.
    ACCIDENT = "ACCIDENT"
    # Lluvia fuerte, granizo, neblina u otro problema del clima.
    WEATHER = "WEATHER"


class IncidentStatus(StrEnum):
    """Estado de la incidencia en la central."""

    # Recién enviada; nadie de la central la ha tomado todavía.
    OPEN = "OPEN"
    # Un administrador la vio y la está atendiendo.
    ACKNOWLEDGED = "ACKNOWLEDGED"
    # La central la cerró (con una nota de lo que se hizo).
    RESOLVED = "RESOLVED"
    # Quien la reportó la anuló (por ejemplo, "Estoy bien · cancelar alerta").
    CANCELLED = "CANCELLED"


# Estados en los que la incidencia sigue pendiente para la central.
ACTIVE_STATUSES = (IncidentStatus.OPEN, IncidentStatus.ACKNOWLEDGED)

# Roles que pueden reportar incidencias (los administradores las atienden, no las reportan).
REPORTER_ROLES = (Role.DRIVER, Role.STUDENT)

# Tipos que puede enviar un estudiante. Los demás describen la operación del bus y los
# reporta el conductor.
STUDENT_KINDS = (IncidentKind.SOS,)


@dataclass(frozen=True, kw_only=True)
class TripSnapshot:
    """Datos del viaje en el que ocurrió la incidencia (copiados del contexto trips).

    Se guardan como copia para que la central sepa en qué bus y ruta pasó, aunque el viaje
    cambie o termine después.
    """

    # Viaje en curso o reservado de quien reporta.
    trip_id: UUID
    # Ruta del viaje (para mostrar "Ruta Norte").
    route_id: UUID
    # Bus del viaje (para mostrar "Bus 12" y su placa).
    vehicle_id: UUID


@dataclass(kw_only=True, eq=False)
class Incident(AggregateRoot):
    """Incidencia o alerta SOS enviada a la central de transporte UCE."""

    # Usuario que reportó (cuenta de identity).
    reporter_id: UUID
    # Rol de quien reportó: DRIVER o STUDENT.
    reporter_role: Role
    # Tipo de incidencia (SOS, tráfico, mecánica...).
    kind: IncidentKind
    # Texto libre de quien reporta; puede quedar vacío (en un SOS no hay tiempo de escribir).
    description: str = ""
    # Dónde ocurrió. Puede faltar si el teléfono no dio permiso de ubicación.
    location: GeoPoint | None = None
    # Viaje relacionado, si quien reporta estaba en uno.
    trip: TripSnapshot | None = None
    # Estado en la central.
    status: IncidentStatus = IncidentStatus.OPEN
    # Momento del reporte.
    reported_at: datetime = field(default_factory=utc_now)
    # Administrador que la atendió y cuándo.
    acknowledged_by: UUID | None = None
    acknowledged_at: datetime | None = None
    # Administrador que la cerró, cuándo y con qué nota.
    resolved_by: UUID | None = None
    resolved_at: datetime | None = None
    resolution_note: str | None = None
    # Momento en que quien reportó la canceló.
    cancelled_at: datetime | None = None

    def __post_init__(self) -> None:
        """Limpia y valida la descripción al crear la incidencia."""
        self.description = self.description.strip()
        if len(self.description) > MAX_DESCRIPTION_LENGTH:
            raise InvalidValue(f"La descripción admite hasta {MAX_DESCRIPTION_LENGTH} caracteres")

    # ---- Creación ----
    @classmethod
    def report(
        cls,
        *,
        reporter_id: UUID,
        reporter_role: Role,
        kind: IncidentKind,
        description: str = "",
        location: GeoPoint | None = None,
        trip: TripSnapshot | None = None,
    ) -> "Incident":
        """Crea una incidencia nueva aplicando las reglas de quién puede reportar qué.

        - Solo conductores y estudiantes reportan.
        - El estudiante solo envía SOS; el resto de tipos los reporta el conductor.
        - Fuera del SOS hace falta una descripción para que la central sepa qué pasa.
        """
        if reporter_role not in REPORTER_ROLES:
            raise PermissionDenied("Solo conductores y estudiantes pueden reportar incidencias")
        if reporter_role == Role.STUDENT and kind not in STUDENT_KINDS:
            raise PermissionDenied("Los estudiantes solo pueden enviar alertas SOS")
        if kind != IncidentKind.SOS and not description.strip():
            raise InvalidValue("Describe brevemente la incidencia")
        incident = cls(
            reporter_id=reporter_id,
            reporter_role=reporter_role,
            kind=kind,
            description=description,
            location=location,
            trip=trip,
        )
        # Avisa a los demás contextos (notificaciones a la central).
        incident.record(
            IncidentReported(
                incident_id=incident.id,
                kind=incident.kind,
                reporter_id=reporter_id,
                reporter_role=reporter_role,
                trip_id=trip.trip_id if trip else None,
                route_id=trip.route_id if trip else None,
            )
        )
        return incident

    # ---- Consultas ----
    @property
    def is_sos(self) -> bool:
        """True si es una alerta de emergencia."""
        return self.kind == IncidentKind.SOS

    @property
    def is_active(self) -> bool:
        """True mientras la central todavía tenga que atenderla."""
        return self.status in ACTIVE_STATUSES

    # ---- Cambios de estado ----
    def acknowledge(self, admin_id: UUID, when: datetime | None = None) -> None:
        """La central toma la incidencia ("la estamos atendiendo")."""
        if self.status != IncidentStatus.OPEN:
            raise BusinessRuleViolation("Solo se puede atender una incidencia abierta")
        self.status = IncidentStatus.ACKNOWLEDGED
        self.acknowledged_by = admin_id
        self.acknowledged_at = when or utc_now()
        # Avisa a quien reportó que la central ya la vio.
        self.record(IncidentAcknowledged(incident_id=self.id, kind=self.kind, reporter_id=self.reporter_id))

    def resolve(self, admin_id: UUID, note: str, when: datetime | None = None) -> None:
        """La central cierra la incidencia con una nota de lo que se hizo.

        Se puede cerrar directamente desde OPEN (por ejemplo, un reporte de tráfico que ya
        pasó) o después de atenderla.
        """
        if not self.is_active:
            raise BusinessRuleViolation("La incidencia ya está cerrada")
        note = note.strip()
        if not note:
            raise InvalidValue("Escribe qué se hizo para cerrar la incidencia")
        if len(note) > MAX_RESOLUTION_NOTE_LENGTH:
            raise InvalidValue(f"La nota admite hasta {MAX_RESOLUTION_NOTE_LENGTH} caracteres")
        self.status = IncidentStatus.RESOLVED
        self.resolved_by = admin_id
        self.resolved_at = when or utc_now()
        self.resolution_note = note
        # Avisa a quien reportó cómo terminó.
        self.record(IncidentResolved(incident_id=self.id, kind=self.kind, reporter_id=self.reporter_id, note=note))

    def cancel(self, user_id: UUID, when: datetime | None = None) -> None:
        """Quien reportó anula la incidencia (botón "Estoy bien · cancelar alerta")."""
        if user_id != self.reporter_id:
            raise PermissionDenied("Solo quien reportó puede cancelar la incidencia")
        if not self.is_active:
            raise BusinessRuleViolation("La incidencia ya está cerrada")
        self.status = IncidentStatus.CANCELLED
        self.cancelled_at = when or utc_now()
        # Avisa a la central para que deje de atenderla.
        self.record(IncidentCancelled(incident_id=self.id, kind=self.kind, reporter_id=self.reporter_id))
