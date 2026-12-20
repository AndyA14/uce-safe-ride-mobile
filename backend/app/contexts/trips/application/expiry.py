"""Cierre de los viajes programados que nunca iniciaron."""

import logging
from datetime import datetime

from app.contexts.trips.application.services import STALE_SCHEDULED_TRIP
from app.contexts.trips.domain.repository import TripRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.time import utc_now

logger = logging.getLogger(__name__)


class StaleTripSweep:
    """Cancela los viajes que siguen programados pasado el margen de vencimiento (3 horas)
    y libera sus reservas, para que no queden pendientes para siempre."""

    def __init__(self, trips: TripRepository, uow: UnitOfWork, batch_size: int = 100) -> None:
        self._trips = trips
        self._uow = uow
        self._batch_size = batch_size

    def run(self, now: datetime | None = None) -> int:
        """Devuelve cuántos viajes cerró."""
        now = now or utc_now()
        closed = 0
        while True:
            stale = self._trips.stale_scheduled(scheduled_before=now - STALE_SCHEDULED_TRIP, limit=self._batch_size)
            for trip in stale:
                trip.expire(now)
                self._trips.save(trip)
            if not stale:
                break
            self._uow.commit()
            closed += len(stale)
            if len(stale) < self._batch_size:
                break
        if closed:
            logger.info("Viajes programados vencidos cerrados: %d", closed)
        return closed
