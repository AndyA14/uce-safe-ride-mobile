"""Tareas que corren solas en segundo plano mientras la API está encendida."""

import asyncio
import logging

from app.contexts.monitoring.application.services import GpsWatchdog
from app.contexts.monitoring.infrastructure.adapters import TripsActiveTrips
from app.contexts.monitoring.infrastructure.repository import SqlAlchemyVehicleAlertRepository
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


async def gps_watchdog_loop(database: Database, bus: InMemoryEventBus, interval_seconds: int) -> None:
    """Repite la revisión del GPS cada ``interval_seconds`` hasta que se apague la API.

    La consulta a la base es bloqueante, así que corre en un hilo aparte para no frenar las
    peticiones. Un error en una vuelta se registra y la siguiente vuelta lo intenta de nuevo.
    """
    while True:
        await asyncio.sleep(interval_seconds)
        try:
            await asyncio.to_thread(sweep_gps_once, database, bus)
        except Exception:
            logger.exception("Falló la revisión del GPS de la flota")
