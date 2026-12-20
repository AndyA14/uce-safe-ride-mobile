"""Casos de uso de los recordatorios de viaje."""

import logging
from datetime import datetime, time
from uuid import UUID

from app.contexts.riders.application.ports import RouteStopNames
from app.contexts.riders.domain.reminders import Direction, TripReminder
from app.contexts.riders.domain.repository import TripReminderRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import InvalidValue, NotFound
from app.shared.domain.time import utc_now

logger = logging.getLogger(__name__)


class ReminderService:
    """Lo que hace el estudiante con sus recordatorios."""

    def __init__(self, reminders: TripReminderRepository, stops: RouteStopNames, uow: UnitOfWork) -> None:
        self._reminders = reminders
        self._stops = stops
        self._uow = uow

    def list(self, owner_id: UUID) -> list[TripReminder]:
        return self._reminders.of_owner(owner_id)

    def names_of(self, reminder: TripReminder) -> tuple[str, str]:
        """(ruta, parada) para mostrar "Ruta Norte · parada La Prensa"."""
        return self._stops.names_on_route(reminder.route_id, reminder.stop_id) or ("Ruta", "Parada")

    def create(
        self,
        owner_id: UUID,
        route_id: UUID,
        stop_id: UUID,
        direction: Direction,
        at: time,
        repeat_weekly: bool,
        weekdays: set[int] | None,
        lead_minutes: int,
    ) -> TripReminder:
        self._ensure_stop_on_route(route_id, stop_id)
        data = {
            "owner_id": owner_id,
            "route_id": route_id,
            "stop_id": stop_id,
            "direction": direction,
            "at": at.replace(second=0, microsecond=0, tzinfo=None),
            "repeat_weekly": repeat_weekly,
            "lead_minutes": lead_minutes,
        }
        if weekdays is not None:
            data["weekdays"] = frozenset(weekdays)
        reminder = TripReminder.schedule(existing=len(self._reminders.of_owner(owner_id)), **data)
        self._reminders.save(reminder)
        self._uow.commit()
        return reminder

    def update(self, owner_id: UUID, reminder_id: UUID, **changes) -> TripReminder:
        reminder = self._own(owner_id, reminder_id)
        if changes.get("at") is not None:
            changes["at"] = changes["at"].replace(second=0, microsecond=0, tzinfo=None)
        reminder.change(**changes)
        self._reminders.save(reminder)
        self._uow.commit()
        return reminder

    def delete(self, owner_id: UUID, reminder_id: UUID) -> None:
        self._reminders.delete(self._own(owner_id, reminder_id))
        self._uow.commit()

    def _own(self, owner_id: UUID, reminder_id: UUID) -> TripReminder:
        reminder = self._reminders.get(reminder_id)
        # Uno ajeno responde igual que uno inexistente.
        if reminder is None or reminder.owner_id != owner_id:
            raise NotFound("Recordatorio no encontrado")
        return reminder

    def _ensure_stop_on_route(self, route_id: UUID, stop_id: UUID) -> None:
        if self._stops.names_on_route(route_id, stop_id) is None:
            raise InvalidValue("La parada no pertenece a esa ruta")


class ReminderSweep:
    """Revisa cada minuto qué recordatorios tocan y dispara sus avisos (evento TripReminderDue)."""

    def __init__(self, reminders: TripReminderRepository, uow: UnitOfWork) -> None:
        self._reminders = reminders
        self._uow = uow

    def run(self, now: datetime | None = None) -> int:
        """Devuelve cuántos avisos salieron."""
        now = now or utc_now()
        due = [r for r in self._reminders.active() if r.is_due(now)]
        for reminder in due:
            reminder.mark_sent(now)
            self._reminders.save(reminder)
            self._uow.track(reminder)
        if due:
            self._uow.commit()
            logger.info("Recordatorios de viaje enviados: %d", len(due))
        return len(due)
