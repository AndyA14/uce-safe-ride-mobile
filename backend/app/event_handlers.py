"""Conecta los eventos de dominio de un contexto con las reacciones de otros.

Cada manejador abre su propia sesión porque corre después de que la transacción
que originó el evento ya se confirmó.
"""

from collections.abc import Callable, Iterator
from contextlib import contextmanager

from sqlalchemy.orm import Session

from app.contexts.conduct.domain.events import (
    AppealResolved,
    AppealSubmitted,
    PassengerReported,
    StudentSuspended,
    StudentWarned,
)
from app.contexts.inspections.domain.events import PreTripCheckFailed
from app.contexts.monitoring.application.services import AlertDetector, PositionReading
from app.contexts.monitoring.domain.events import VehicleAlertRaised
from app.contexts.monitoring.infrastructure.repository import (
    SqlAlchemyRiskZoneRepository,
    SqlAlchemyVehicleAlertRepository,
)
from app.contexts.notifications.application.ports import PushGateway
from app.contexts.notifications.application.services import NotificationService
from app.contexts.notifications.infrastructure.adapters import (
    FleetDriverAccounts,
    IdentityAdminAccounts,
    RidersRouteFollowers,
    TransitRouteNames,
    TransitStopNames,
)
from app.contexts.notifications.infrastructure.repository import (
    SqlAlchemyMessageTemplateRepository,
    SqlAlchemyNotificationRepository,
    SqlAlchemyPushDeviceRepository,
)
from app.contexts.riders.application.services import RiderService
from app.contexts.riders.domain.events import TripReminderDue
from app.contexts.riders.infrastructure.adapters import (
    IdentityStudentDirectory,
    TransitRouteChecker,
)
from app.contexts.riders.infrastructure.repository import (
    SqlAlchemyRiderProfileRepository,
)
from app.contexts.safety.api.dependencies import build_sharing_service
from app.contexts.safety.application.ports import ContactMessenger
from app.contexts.safety.application.sharing import deliver
from app.contexts.safety.domain.events import (
    IncidentAcknowledged,
    IncidentCancelled,
    IncidentReported,
    IncidentResolved,
)
from app.contexts.support.domain.events import (
    LostItemFound,
    LostItemSearchClosed,
    SupportReplied,
    SupportTicketClosed,
    SupportTicketOpened,
)
from app.contexts.tracking.application.services import ArrivalWatcher
from app.contexts.tracking.domain.events import BusApproachingStop, PositionRecorded
from app.contexts.tracking.infrastructure.adapters import TransitStopLocator, TripsDirectoryAdapter
from app.contexts.tracking.infrastructure.live_hub import LiveTripHub
from app.contexts.tracking.infrastructure.repository import SqlAlchemyArrivalAlertRepository
from app.contexts.trips.domain.events import (
    BusStatusChanged,
    DriverAnnounced,
    PassengerBoarded,
    SeatReserved,
    SubscriptionReservationFailed,
    TripCancelled,
    TripCompleted,
    TripScheduled,
    TripStarted,
)
from app.shared.domain.roles import Role
from app.shared.infrastructure.database import Database
from app.shared.infrastructure.event_bus import InMemoryEventBus
from app.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


def register_event_handlers(
    bus: InMemoryEventBus,
    database: Database,
    hub: LiveTripHub,
    push: PushGateway,
    messenger: ContactMessenger,
    trip_share_url: str,
) -> None:
    """Suscribe al bus las reacciones de cada contexto.

    ``push`` es el canal de notificaciones push: cada aviso nuevo se envía también a los
    teléfonos registrados de sus destinatarios. ``messenger`` escribe a los contactos de
    confianza de un estudiante cuando envía un SOS, con el enlace ``trip_share_url``.
    """

    @contextmanager
    def scope() -> Iterator[tuple[Session, SqlAlchemyUnitOfWork]]:
        session = database.session_factory()
        try:
            yield session, SqlAlchemyUnitOfWork(session, bus)
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def with_notifications(action: Callable[[NotificationService], None]) -> None:
        with scope() as (session, uow):
            service = NotificationService(
                SqlAlchemyNotificationRepository(session),
                uow,
                drivers=FleetDriverAccounts(session),
                routes=TransitRouteNames(session),
                devices=SqlAlchemyPushDeviceRepository(session),
                push=push,
                # Administradores activos: reciben los avisos de incidencias y SOS.
                admins=IdentityAdminAccounts(session),
                # Seguidores de cada ruta: reciben el aviso de salida.
                followers=RidersRouteFollowers(session),
                # Nombres de las paradas para el aviso de llegada.
                stops=TransitStopNames(session),
                # Textos que la central personalizó.
                templates=SqlAlchemyMessageTemplateRepository(session),
            )
            action(service)

    # ---- Avisos ----
    # Ayuda y soporte: la central se entera de cada consulta; quien escribió, de cada respuesta.
    bus.subscribe(
        SupportTicketOpened,
        lambda e: with_notifications(lambda s: s.notify_support_ticket_opened(e.ticket_id, e.subject)),
    )
    bus.subscribe(
        SupportReplied,
        lambda e: with_notifications(lambda s: s.notify_support_reply(e.requester_id, e.ticket_id, e.subject)),
    )
    bus.subscribe(
        SupportTicketClosed,
        lambda e: with_notifications(lambda s: s.notify_support_closed(e.requester_id, e.ticket_id, e.subject)),
    )
    # Horarios semanales: el suscrito se entera si no se pudo reservar su asiento.
    bus.subscribe(
        SubscriptionReservationFailed,
        lambda e: with_notifications(lambda s: s.notify_auto_reserve_failed(e.student_id, e.trip_id, e.reason)),
    )
    # Objetos perdidos: el estudiante se entera si apareció o si se dejó de buscar.
    bus.subscribe(
        LostItemFound,
        lambda e: with_notifications(
            lambda s: s.notify_lost_item_found(e.student_id, e.report_id, e.description, e.pickup_place)
        ),
    )
    bus.subscribe(
        LostItemSearchClosed,
        lambda e: with_notifications(lambda s: s.notify_lost_item_not_found(e.student_id, e.report_id, e.description)),
    )
    bus.subscribe(
        TripScheduled,
        lambda e: with_notifications(lambda s: s.notify_trip_assigned(e.driver_id, e.trip_id, e.route_id, e.departure)),
    )
    bus.subscribe(
        SeatReserved,
        lambda e: with_notifications(
            lambda s: s.notify_seat_reserved(e.student_id, e.trip_id, e.route_id, e.departure)
        ),
    )
    bus.subscribe(
        TripStarted,
        lambda e: with_notifications(lambda s: s.notify_trip_started(e.waiting_students, e.trip_id, e.route_id)),
    )
    # La misma salida, para quienes tienen la ruta en favoritas y no reservaron.
    bus.subscribe(
        TripStarted,
        lambda e: with_notifications(lambda s: s.notify_route_departed(e.trip_id, e.route_id, e.waiting_students)),
    )
    bus.subscribe(
        TripCancelled,
        lambda e: with_notifications(
            lambda s: s.notify_trip_cancelled(e.affected_students, e.trip_id, e.route_id, e.reason)
        ),
    )
    bus.subscribe(
        TripCompleted,
        lambda e: with_notifications(lambda s: s.notify_missed_trip(e.no_show_students, e.trip_id, e.route_id)),
    )
    # Quienes hicieron el viaje completo: invitación a calificarlo.
    bus.subscribe(
        TripCompleted,
        lambda e: with_notifications(lambda s: s.notify_rate_trip(e.riders, e.trip_id, e.route_id)),
    )
    # Llegó la hora de un recordatorio de viaje.
    bus.subscribe(
        TripReminderDue,
        lambda e: with_notifications(
            lambda s: s.notify_trip_reminder(e.student_id, e.reminder_id, e.route_id, e.stop_id, e.direction, e.at)
        ),
    )

    # Avisos del conductor: a quienes tienen reserva y a quienes siguen la ruta.
    bus.subscribe(
        DriverAnnounced,
        lambda e: with_notifications(
            lambda s: s.notify_driver_announcement(
                e.trip_id, e.route_id, e.kind, e.passengers, e.delay_minutes, e.reason
            )
        ),
    )

    # ---- Incidencias y alertas SOS ----
    # Nueva incidencia o SOS: aviso (y push) a todos los administradores de la central.
    bus.subscribe(
        IncidentReported,
        lambda e: with_notifications(
            lambda s: s.notify_incident_reported(e.incident_id, e.kind, e.reporter_role, e.route_id, e.trip_id)
        ),
    )

    def on_sos_contacts(event: IncidentReported) -> None:
        """SOS de un estudiante: comparte su viaje solo y avisa a sus contactos de confianza."""
        if event.kind != "SOS" or event.reporter_role != Role.STUDENT:
            return
        with scope() as (session, uow):
            messages = build_sharing_service(session, uow, trip_share_url).sos_messages(
                event.reporter_id, event.trip_id
            )
        deliver(messenger, messages)

    bus.subscribe(IncidentReported, on_sos_contacts)
    # Quien reportó la canceló: la central deja de atenderla.
    bus.subscribe(
        IncidentCancelled,
        lambda e: with_notifications(lambda s: s.notify_incident_cancelled(e.incident_id, e.kind)),
    )
    # La central la tomó: se avisa a quien reportó.
    bus.subscribe(
        IncidentAcknowledged,
        lambda e: with_notifications(lambda s: s.notify_incident_acknowledged(e.reporter_id, e.incident_id, e.kind)),
    )
    # La central la cerró: se avisa a quien reportó con la nota de cierre.
    bus.subscribe(
        IncidentResolved,
        lambda e: with_notifications(
            lambda s: s.notify_incident_resolved(e.reporter_id, e.incident_id, e.kind, e.note)
        ),
    )

    # ---- Bus por llegar a la parada ----
    def on_position(event: PositionRecorded) -> None:
        """Con cada posición del bus revisa si está a 5 minutos de algún estudiante que espera."""
        with scope() as (session, uow):
            ArrivalWatcher(
                SqlAlchemyArrivalAlertRepository(session),
                TripsDirectoryAdapter(session),
                TransitStopLocator(session),
                uow,
            ).check(event)

    bus.subscribe(PositionRecorded, on_position)

    # ---- Alertas automáticas de la flota ----
    def on_position_alerts(event: PositionRecorded) -> None:
        """Con cada posición revisa la velocidad, la batería y si el GPS volvió."""
        with scope() as (session, uow):
            AlertDetector(SqlAlchemyVehicleAlertRepository(session), uow, SqlAlchemyRiskZoneRepository(session)).check(
                PositionReading(
                    vehicle_id=event.vehicle_id,
                    trip_id=event.trip_id,
                    location=event.location,
                    speed_kmh=event.speed_kmh,
                    battery_pct=event.battery_pct,
                )
            )

    bus.subscribe(PositionRecorded, on_position_alerts)
    # Un bus que no pasó el chequeo previo: la central debe buscar otra unidad.
    # Conducta: reportes de pasajeros, decisiones de Seguridad y apelaciones.
    bus.subscribe(
        PassengerReported,
        lambda e: with_notifications(lambda s: s.notify_passenger_reported(e.report_id, e.reason, e.boarding_denied)),
    )
    bus.subscribe(
        StudentWarned,
        lambda e: with_notifications(lambda s: s.notify_conduct_warning(e.student_id, e.report_id, e.reason)),
    )
    bus.subscribe(
        StudentSuspended,
        lambda e: with_notifications(
            lambda s: s.notify_account_suspended(e.student_id, e.suspension_id, e.reason, e.ends_at)
        ),
    )
    bus.subscribe(AppealSubmitted, lambda e: with_notifications(lambda s: s.notify_appeal_submitted(e.appeal_id)))
    bus.subscribe(
        AppealResolved,
        lambda e: with_notifications(lambda s: s.notify_appeal_resolved(e.student_id, e.appeal_id, e.accepted)),
    )
    bus.subscribe(
        PreTripCheckFailed,
        lambda e: with_notifications(
            lambda s: s.notify_pre_trip_check_failed(e.check_id, e.trip_id, e.vehicle_id, e.failed_items)
        ),
    )
    # Cada alerta nueva llega a la central (bandeja y push de los administradores).
    bus.subscribe(
        VehicleAlertRaised,
        lambda e: with_notifications(
            lambda s: s.notify_vehicle_alert(e.alert_id, e.vehicle_id, e.trip_id, e.kind, e.value, e.zone_name)
        ),
    )
    # El aviso de llegada se guarda en la bandeja del estudiante y se envía por push.
    bus.subscribe(
        BusApproachingStop,
        lambda e: with_notifications(
            lambda s: s.notify_bus_approaching(e.student_id, e.trip_id, e.route_id, e.stop_id, e.eta_seconds)
        ),
    )

    # ---- Estadísticas del estudiante ----
    def on_boarded(event: PassengerBoarded) -> None:
        with scope() as (session, uow):
            RiderService(
                SqlAlchemyRiderProfileRepository(session),
                IdentityStudentDirectory(session),
                TransitRouteChecker(session),
                uow,
            ).register_trip(event.student_id, event.route_id, event.occurred_at)

    bus.subscribe(PassengerBoarded, on_boarded)

    # ---- Estado del viaje en vivo ----
    def status_message(event, status: str) -> None:
        hub.publish_threadsafe(
            event.trip_id,
            {
                "type": "trip_status",
                "data": {"trip_id": str(event.trip_id), "status": status, "at": event.occurred_at.isoformat()},
            },
        )

    bus.subscribe(TripStarted, lambda e: status_message(e, "IN_PROGRESS"))
    bus.subscribe(TripCompleted, lambda e: status_message(e, "COMPLETED"))
    bus.subscribe(TripCancelled, lambda e: status_message(e, "CANCELLED"))

    # Estado del bus marcado por el conductor ("Lleno", "En la UCE"...).
    bus.subscribe(
        BusStatusChanged,
        lambda e: hub.publish_threadsafe(
            e.trip_id,
            {
                "type": "bus_status",
                "data": {"trip_id": str(e.trip_id), "status": e.status, "at": e.occurred_at.isoformat()},
            },
        ),
    )
    # Aviso del conductor, también en el mapa de quien sigue el viaje en vivo.
    bus.subscribe(
        DriverAnnounced,
        lambda e: hub.publish_threadsafe(
            e.trip_id,
            {
                "type": "announcement",
                "data": {
                    "trip_id": str(e.trip_id),
                    "kind": e.kind,
                    "delay_minutes": e.delay_minutes,
                    "reason": e.reason,
                    "at": e.occurred_at.isoformat(),
                },
            },
        ),
    )
