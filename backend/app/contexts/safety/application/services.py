"""Casos de uso de seguridad: reportar, atender, cerrar y cancelar incidencias."""

from uuid import UUID

from app.contexts.safety.application.ports import LastKnownPosition, TripLocator
from app.contexts.safety.domain.model import Incident, IncidentKind
from app.contexts.safety.domain.repository import IncidentFilter, IncidentRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import NotFound, PermissionDenied
from app.shared.domain.geo import GeoPoint
from app.shared.domain.roles import Role

# Máximo de incidencias por página en los listados.
MAX_PAGE_SIZE = 100


class SafetyService:
    """Casos de uso del contexto de seguridad."""

    def __init__(
        self,
        incidents: IncidentRepository,
        uow: UnitOfWork,
        trips: TripLocator,
        positions: LastKnownPosition,
    ) -> None:
        # Repositorio de incidencias y unidad de trabajo (confirma y publica eventos).
        self._incidents = incidents
        self._uow = uow
        # Adaptadores hacia trips y tracking.
        self._trips = trips
        self._positions = positions

    # ---- Quien reporta (conductor o estudiante) ----
    def report(
        self,
        user_id: UUID,
        role: Role,
        kind: IncidentKind,
        description: str = "",
        location: GeoPoint | None = None,
    ) -> tuple[Incident, bool]:
        """Registra una incidencia y devuelve ``(incidencia, creada)``.

        Si es un SOS y la persona ya tiene uno activo, devuelve ese mismo con ``creada=False``
        en vez de duplicarlo: en una emergencia es normal pulsar el botón varias veces y la
        central no debe recibir diez alertas iguales.
        """
        if kind == IncidentKind.SOS:
            existing = self._incidents.active_sos_of(user_id)
            if existing is not None:
                return existing, False
        # El viaje se deduce en el servidor (la app no lo envía).
        trip = self._trips.current_trip_of(user_id, role)
        # Sin ubicación del teléfono se usa la última posición conocida del bus.
        if location is None and trip is not None:
            location = self._positions.of_trip(trip.trip_id)
        incident = Incident.report(
            reporter_id=user_id,
            reporter_role=role,
            kind=kind,
            description=description,
            location=location,
            trip=trip,
        )
        self._incidents.save(incident)
        self._uow.track(incident)
        self._uow.commit()
        return incident, True

    def my_incidents(self, user_id: UUID, limit: int = 50) -> list[Incident]:
        """Incidencias que envió el usuario (de la más nueva a la más vieja)."""
        return self._incidents.of_reporter(user_id, _page(limit))

    def cancel(self, incident_id: UUID, user_id: UUID) -> Incident:
        """Quien reportó anula la incidencia ("Estoy bien · cancelar alerta")."""
        incident = self._get(incident_id, for_update=True)
        incident.cancel(user_id)
        return self._store(incident)

    # ---- Consulta compartida ----
    def get(self, incident_id: UUID, user_id: UUID, role: Role) -> Incident:
        """Detalle de una incidencia. La ven los administradores y quien la reportó."""
        incident = self._get(incident_id)
        if role != Role.ADMIN and incident.reporter_id != user_id:
            raise PermissionDenied("Esta incidencia no es tuya")
        return incident

    # ---- Central de transporte (administradores) ----
    def search(self, criteria: IncidentFilter) -> list[Incident]:
        """Lista para el panel de la central: primero los SOS activos."""
        return self._incidents.find(
            IncidentFilter(
                statuses=criteria.statuses,
                kinds=criteria.kinds,
                trip_id=criteria.trip_id,
                limit=_page(criteria.limit),
                offset=max(0, criteria.offset),
            )
        )

    def acknowledge(self, incident_id: UUID, admin_id: UUID) -> Incident:
        """Un administrador toma la incidencia."""
        incident = self._get(incident_id, for_update=True)
        incident.acknowledge(admin_id)
        return self._store(incident)

    def resolve(self, incident_id: UUID, admin_id: UUID, note: str) -> Incident:
        """Un administrador cierra la incidencia con una nota."""
        incident = self._get(incident_id, for_update=True)
        incident.resolve(admin_id, note)
        return self._store(incident)

    # ---- Ayudantes ----
    def _get(self, incident_id: UUID, for_update: bool = False) -> Incident:
        """Busca la incidencia o lanza NotFound (la API responde 404)."""
        incident = self._incidents.get(incident_id, for_update=for_update)
        if incident is None:
            raise NotFound("Incidencia no encontrada")
        return incident

    def _store(self, incident: Incident) -> Incident:
        """Guarda el cambio de estado, confirma y publica sus eventos."""
        self._incidents.save(incident)
        self._uow.track(incident)
        self._uow.commit()
        return incident


def _page(limit: int) -> int:
    """Limita el tamaño de página entre 1 y MAX_PAGE_SIZE."""
    return max(1, min(limit, MAX_PAGE_SIZE))
