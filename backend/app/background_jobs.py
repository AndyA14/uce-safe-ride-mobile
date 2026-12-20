"""Tareas que corren solas en segundo plano mientras la API está encendida."""

import asyncio
import logging
from collections.abc import Callable

from app.contexts.monitoring.application.services import GpsWatchdog
from app.contexts.monitoring.infrastructure.adapters import TripsActiveTrips
from app.contexts.monitoring.infrastructure.repository import SqlAlchemyVehicleAlertRepository
from app.contexts.riders.application.reminders import ReminderSweep
from app.contexts.riders.infrastructure.repository import SqlAlchemyTripReminderRepository
from app.contexts.trips.application.expiry import StaleTripSweep
from app.contexts.trips.infrastructure.repository import SqlAlchemyTripRepository
from app.shared.infrastructure.database import Database
from app.shared.infrastructure.event_bus import InMemoryEventBus
from app.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork

logger = logging.getLogger(__name__)


def sweep_gps_once(database: Database, bus: InMemoryEventBus) -> None:
    """Una revisión de los buses en viaje que dejaron de enviar su posición."""
    session = database.session_factory()
    try:
        GpsWatchdog(
            SqlAlchemyVehicleAlertRepository(session),
            TripsActiveTrips(session),
            SqlAlchemyUnitOfWork(session, bus),
        ).sweep()
    finally:
        session.close()


def send_due_reminders_once(database: Database, bus: InMemoryEventBus) -> None:
    """Una revisión de los recordatorios de viaje que tocan en este minuto."""
    session = database.session_factory()
    try:
        ReminderSweep(SqlAlchemyTripReminderRepository(session), SqlAlchemyUnitOfWork(session, bus)).run()
    finally:
        session.close()


def close_stale_trips_once(database: Database, bus: InMemoryEventBus) -> None:
    """Una revisión de los viajes programados que nunca iniciaron."""
    session = database.session_factory()
    try:
        StaleTripSweep(SqlAlchemyTripRepository(session), SqlAlchemyUnitOfWork(session, bus)).run()
    finally:
        session.close()


async def periodic_loop(
    name: str,
    job: Callable[[Database, InMemoryEventBus], None],
    database: Database,
    bus: InMemoryEventBus,
    interval_seconds: int,
) -> None:
    """Repite ``job`` cada ``interval_seconds`` hasta que se apague la API.

    La consulta a la base es bloqueante, así que corre en un hilo aparte para no frenar las
    peticiones. Un error en una vuelta se registra y la siguiente vuelta lo intenta de nuevo.
    """
    while True:
        await asyncio.sleep(interval_seconds)
        try:
            await asyncio.to_thread(job, database, bus)
        except Exception:
            logger.exception("Falló la tarea periódica: %s", name)


async def gps_watchdog_loop(database: Database, bus: InMemoryEventBus, interval_seconds: int) -> None:
    """Revisión del GPS de la flota (buses en viaje sin señal)."""
    await periodic_loop("GPS de la flota", sweep_gps_once, database, bus, interval_seconds)


async def reminders_loop(database: Database, bus: InMemoryEventBus, interval_seconds: int) -> None:
    """Envío de los recordatorios de viaje."""
    await periodic_loop("recordatorios de viaje", send_due_reminders_once, database, bus, interval_seconds)


async def stale_trips_loop(database: Database, bus: InMemoryEventBus, interval_seconds: int) -> None:
    """Cierre de los viajes programados vencidos."""
    await periodic_loop("viajes vencidos", close_stale_trips_once, database, bus, interval_seconds)
