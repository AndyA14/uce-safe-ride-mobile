"""Horarios semanales y suscripciones (pantallas *Admin/Horarios* y *Mis horarios*).

- **Horario semanal:** la central define una salida que se repite (ruta, conductor, bus,
  días de la semana y hora local). Un proceso crea los viajes de los próximos 7 días, uno por
  día y horario, sin duplicarlos.
- **Suscripción:** el estudiante se suscribe a un horario con su parada. Como cada persona
  solo puede tener una reserva activa, el asiento no se aparta para toda la semana: se
  reserva solo, 2 horas antes de cada salida, si el estudiante está libre. Si no se puede
  (bus lleno, suspensión, otra reserva), se le avisa el motivo.
"""

from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from uuid import UUID

from app.contexts.trips.domain.events import SubscriptionReservationFailed
from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.time import LOCAL_TZ, utc_now

# Cuántos días hacia adelante se crean los viajes de los horarios.
GENERATION_DAYS = 7
# Con cuánta anticipación se reserva solo el asiento de los suscritos.
AUTO_RESERVE_AHEAD = timedelta(hours=2)
# Nombres cortos de los días (0 = lunes), para mostrar "Lun, Mié, Vie".
WEEKDAY_NAMES = ("Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom")


@dataclass(kw_only=True, eq=False)
class WeeklySchedule(AggregateRoot):
    route_id: UUID
    driver_id: UUID
    vehicle_id: UUID
    # Días en que sale (0 = lunes ... 6 = domingo).
    weekdays: frozenset[int]
    # Hora local de salida (Quito).
    departure_time: time
    # Asientos ofrecidos; None usa la capacidad del bus.
    capacity: int | None = None
    active: bool = True
    created_by: UUID | None = None
    created_at: datetime = field(default_factory=utc_now)

    @classmethod
    def create(
        cls,
        route_id: UUID,
        driver_id: UUID,
        vehicle_id: UUID,
        weekdays: set[int],
        departure_time: time,
        capacity: int | None,
        created_by: UUID,
    ) -> "WeeklySchedule":
        if not weekdays:
            raise InvalidValue("Elige al menos un día de la semana")
        if any(d not in range(7) for d in weekdays):
            raise InvalidValue("Los días van de 0 (lunes) a 6 (domingo)")
        if capacity is not None and capacity < 1:
            raise InvalidValue("La capacidad debe ser mayor a cero")
        return cls(
            route_id=route_id,
            driver_id=driver_id,
            vehicle_id=vehicle_id,
            weekdays=frozenset(weekdays),
            departure_time=departure_time.replace(second=0, microsecond=0, tzinfo=None),
            capacity=capacity,
            created_by=created_by,
        )

    @property
    def days_label(self) -> str:
        """ "Lun, Mié, Vie"."""
        return ", ".join(WEEKDAY_NAMES[d] for d in sorted(self.weekdays))

    def runs_on(self, day: date) -> bool:
        return self.active and day.weekday() in self.weekdays

    def departure_on(self, day: date) -> datetime:
        """Salida de ese día, en UTC."""
        return datetime.combine(day, self.departure_time, tzinfo=LOCAL_TZ).astimezone(UTC)

    def deactivate(self) -> None:
        """Deja de crear viajes nuevos (los ya creados siguen en pie)."""
        if not self.active:
            raise BusinessRuleViolation("El horario ya está desactivado")
        self.active = False


@dataclass(kw_only=True, eq=False)
class ScheduleSubscription(AggregateRoot):
    schedule_id: UUID
    student_id: UUID
    # Parada donde sube; None si sube en la primera.
    stop_id: UUID | None = None
    active: bool = True
    created_at: datetime = field(default_factory=utc_now)
    # Último viaje en que se intentó reservar (para no intentarlo dos veces).
    last_trip_id: UUID | None = None

    def resubscribe(self, stop_id: UUID | None) -> None:
        self.active = True
        self.stop_id = stop_id

    def unsubscribe(self) -> None:
        if not self.active:
            raise BusinessRuleViolation("No estás suscrito a este horario")
        self.active = False

    def already_tried(self, trip_id: UUID) -> bool:
        return self.last_trip_id == trip_id

    def tried(self, trip_id: UUID, failure: str | None = None) -> None:
        """Anota el intento; si falló, avisa al estudiante el motivo."""
        self.last_trip_id = trip_id
        if failure is not None:
            self.record(
                SubscriptionReservationFailed(
                    student_id=self.student_id, schedule_id=self.schedule_id, trip_id=trip_id, reason=failure
                )
            )
