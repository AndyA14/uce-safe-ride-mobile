"""Casos de uso de los horarios semanales y las suscripciones."""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from uuid import UUID

from app.contexts.trips.application.ports import RouteCatalog
from app.contexts.trips.application.services import TripService
from app.contexts.trips.domain.schedule_repository import (
    ScheduleRunRepository,
    ScheduleSubscriptionRepository,
    WeeklyScheduleRepository,
)
from app.contexts.trips.domain.schedules import (
    AUTO_RESERVE_AHEAD,
    GENERATION_DAYS,
    ScheduleSubscription,
    WeeklySchedule,
)
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import BusinessRuleViolation, DomainError, NotFound
from app.shared.domain.time import LOCAL_TZ, utc_now


@dataclass
class GenerationResult:
    """Qué viajes se crearon y cuáles no se pudieron crear (con el motivo)."""

    created: list[tuple[UUID, date, UUID]] = field(default_factory=list)
    skipped: list[tuple[UUID, date, str]] = field(default_factory=list)


@dataclass
class AutoReserveResult:
    reserved: int = 0
    failed: int = 0


class ScheduleService:
    def __init__(
        self,
        schedules: WeeklyScheduleRepository,
        runs: ScheduleRunRepository,
        subscriptions: ScheduleSubscriptionRepository,
        trips: TripService,
        routes: RouteCatalog,
        uow: UnitOfWork,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._schedules = schedules
        self._runs = runs
        self._subscriptions = subscriptions
        self._trips = trips
        self._routes = routes
        self._uow = uow
        self._clock = clock

    # ---- Central ----
    def create(
        self,
        route_id: UUID,
        driver_id: UUID,
        vehicle_id: UUID,
        weekdays: set[int],
        departure_time: time,
        capacity: int | None,
        created_by: UUID,
    ) -> WeeklySchedule:
        self._trips.check_assignment(route_id, driver_id, vehicle_id, capacity)
        schedule = WeeklySchedule.create(
            route_id, driver_id, vehicle_id, weekdays, departure_time, capacity, created_by
        )
        self._schedules.save(schedule)
        self._uow.commit()
        return schedule

    def deactivate(self, schedule_id: UUID) -> WeeklySchedule:
        schedule = self.get(schedule_id)
        schedule.deactivate()
        self._schedules.save(schedule)
        self._uow.commit()
        return schedule

    def schedules(self, active_only: bool = False, route_id: UUID | None = None) -> list[WeeklySchedule]:
        return self._schedules.list(active_only, route_id)

    def get(self, schedule_id: UUID) -> WeeklySchedule:
        schedule = self._schedules.get(schedule_id)
        if schedule is None:
            raise NotFound("Horario no encontrado")
        return schedule

    def subscriber_counts(self) -> dict[UUID, int]:
        return self._subscriptions.count_active()

    def generate(self, days: int = GENERATION_DAYS) -> GenerationResult:
        """Crea los viajes de los próximos ``days`` días; los que ya existen no se repiten.

        Si un viaje choca con otro del conductor o del bus, se salta y se informa el motivo.
        """
        now = self._clock()
        today = now.astimezone(LOCAL_TZ).date()
        result = GenerationResult()
        for schedule in self._schedules.list(active_only=True):
            for offset in range(days):
                day = today + timedelta(days=offset)
                if not schedule.runs_on(day) or self._runs.exists(schedule.id, day):
                    continue
                departure = schedule.departure_on(day)
                if departure <= now:
                    continue
                try:
                    trip = self._trips.schedule(
                        schedule.route_id, schedule.driver_id, schedule.vehicle_id, departure, schedule.capacity
                    )
                except DomainError as error:
                    self._uow.rollback()
                    result.skipped.append((schedule.id, day, str(error)))
                    continue
                self._runs.add(schedule.id, day, trip.id)
                self._uow.commit()
                result.created.append((schedule.id, day, trip.id))
        return result

    def auto_reserve(self) -> AutoReserveResult:
        """Reserva el asiento de los suscritos en los viajes de horarios que salen en las próximas 2 horas."""
        now = self._clock()
        result = AutoReserveResult()
        for run in self._runs.open_departing_between(now, now + AUTO_RESERVE_AHEAD):
            for subscription in self._subscriptions.active_of_schedule(run.schedule_id):
                if subscription.already_tried(run.trip_id):
                    continue
                failure = self._reserve_for(subscription, run.trip_id)
                if failure is None:
                    result.reserved += 1
                else:
                    result.failed += 1
                subscription.tried(run.trip_id, failure)
                self._subscriptions.save(subscription)
                self._uow.track(subscription)
                self._uow.commit()
        return result

    def _reserve_for(self, subscription: ScheduleSubscription, trip_id: UUID) -> str | None:
        """Intenta la reserva; devuelve el motivo si no se pudo (None si quedó reservado)."""
        trip = self._trips.get(trip_id)
        if trip.active_reservation_of(subscription.student_id):
            # Ya reservó por su cuenta: no hay nada que hacer ni que avisar.
            return None
        try:
            self._trips.reserve(subscription.student_id, trip_id, subscription.stop_id)
        except DomainError as error:
            self._uow.rollback()
            return str(error)
        return None

    # ---- Estudiante ----
    def subscribe(self, schedule_id: UUID, student_id: UUID, stop_id: UUID | None) -> ScheduleSubscription:
        schedule = self.get(schedule_id)
        if not schedule.active:
            raise BusinessRuleViolation("Este horario ya no está activo")
        if stop_id is not None and stop_id not in self._routes.stops_of_route(schedule.route_id):
            raise BusinessRuleViolation("La parada elegida no pertenece a la ruta del horario")
        subscription = self._subscriptions.get(schedule_id, student_id)
        if subscription is None:
            subscription = ScheduleSubscription(schedule_id=schedule_id, student_id=student_id, stop_id=stop_id)
        else:
            subscription.resubscribe(stop_id)
        self._subscriptions.save(subscription)
        self._uow.commit()
        return subscription

    def unsubscribe(self, schedule_id: UUID, student_id: UUID) -> None:
        subscription = self._subscriptions.get(schedule_id, student_id)
        if subscription is None:
            raise NotFound("No estás suscrito a este horario")
        subscription.unsubscribe()
        self._subscriptions.save(subscription)
        self._uow.commit()

    def my_subscriptions(self, student_id: UUID) -> list[tuple[ScheduleSubscription, WeeklySchedule]]:
        result = []
        for subscription in self._subscriptions.active_of_student(student_id):
            schedule = self._schedules.get(subscription.schedule_id)
            if schedule is not None:
                result.append((subscription, schedule))
        return result
