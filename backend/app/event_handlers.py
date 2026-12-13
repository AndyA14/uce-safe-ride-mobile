"""Conecta los eventos de dominio de un contexto con las reacciones de otros.

Cada manejador abre su propia sesión porque corre después de que la transacción
que originó el evento ya se confirmó.
"""

from collections.abc import Callable, Iterator
from contextlib import contextmanager

from sqlalchemy.orm import Session

from app.contexts.notifications.application.ports import PushGateway
from app.contexts.notifications.application.services import NotificationService
from app.contexts.notifications.infrastructure.adapters import (
    FleetDriverAccounts,
    TransitRouteNames,
)
from app.contexts.notifications.infrastructure.repository import (
    SqlAlchemyNotificationRepository,
    SqlAlchemyPushDeviceRepository,
)
from app.contexts.riders.application.services import RiderService
from app.contexts.riders.infrastructure.adapters import (
    IdentityStudentDirectory,
    TransitRouteChecker,
)
from app.contexts.riders.infrastructure.repository import (
    SqlAlchemyRiderProfileRepository,
)
from app.contexts.tracking.infrastructure.live_hub import LiveTripHub
from app.contexts.trips.domain.events import (
    PassengerBoarded,
    SeatReserved,
    TripCancelled,
    TripCompleted,
    TripScheduled,
    TripStarted,
)
from app.shared.infrastructure.database import Database
from app.shared.infrastructure.event_bus import InMemoryEventBus
from app.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


def register_event_handlers(bus: InMemoryEventBus, database: Database, hub: LiveTripHub, push: PushGateway) -> None:
    """Suscribe al bus las reacciones de cada contexto.

    ``push`` es el canal de notificaciones push: cada aviso nuevo se envía también a los
    teléfonos registrados de sus destinatarios.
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
            )
            action(service)

    # ---- Avisos ----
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
