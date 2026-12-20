"""Recordatorios de viaje (pantalla "Estudiante/Programar recordatorio").

El estudiante elige ruta, parada, sentido (ida a la UCE o salida de la UCE) y la hora a la
que suele tomar el bus. El sistema le avisa unos minutos antes (10 por defecto). Si lo
marca "Repetir cada semana", el aviso llega los días elegidos (lunes a viernes por
defecto); si no, llega una sola vez, en la próxima ocasión, y el recordatorio se apaga.
"""

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from enum import StrEnum
from uuid import UUID

from app.contexts.riders.domain.events import TripReminderDue
from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.time import LOCAL_TZ, utc_now

# Máximo de recordatorios por estudiante.
MAX_REMINDERS = 10
# Minutos de anticipación permitidos (y el valor por defecto de la pantalla).
LEAD_MINUTES_RANGE = (5, 60)
DEFAULT_LEAD_MINUTES = 10
# Días por defecto: lunes (0) a viernes (4).
WEEKDAYS = frozenset(range(5))


class Direction(StrEnum):
    """Sentido del viaje (pestañas de la pantalla)."""

    TO_UCE = "TO_UCE"
    FROM_UCE = "FROM_UCE"


@dataclass(kw_only=True, eq=False)
class TripReminder(AggregateRoot):
    owner_id: UUID
    route_id: UUID
    stop_id: UUID
    direction: Direction
    # Hora local (Ecuador) a la que el estudiante toma el bus.
    at: time
    repeat_weekly: bool = True
    # Días de la semana (0 = lunes ... 6 = domingo); solo cuentan si se repite.
    weekdays: frozenset[int] = WEEKDAYS
    lead_minutes: int = DEFAULT_LEAD_MINUTES
    active: bool = True
    created_at: datetime = field(default_factory=utc_now)
    # Último día (hora local) en que se envió el aviso, para no repetirlo.
    last_sent_on: date | None = None

    def __post_init__(self) -> None:
        self._validate()

    @classmethod
    def schedule(cls, *, existing: int, **data) -> "TripReminder":
        """Crea un recordatorio respetando el máximo por estudiante."""
        if existing >= MAX_REMINDERS:
            raise BusinessRuleViolation(f"Puedes tener hasta {MAX_REMINDERS} recordatorios")
        return cls(**data)

    def change(self, **changes) -> None:
        """Cambia los campos indicados (hora, días, anticipación, sentido o encendido)."""
        for name, value in changes.items():
            if value is not None:
                setattr(self, name, frozenset(value) if name == "weekdays" else value)
        if changes.get("active"):
            # Al volver a encenderlo, puede avisar hoy otra vez.
            self.last_sent_on = None
        self._validate()

    def notice_time(self, day: date) -> datetime:
        """Momento (hora local) en que debe llegar el aviso ese día."""
        return datetime.combine(day, self.at, tzinfo=LOCAL_TZ) - timedelta(minutes=self.lead_minutes)

    def is_due(self, now: datetime) -> bool:
        """True si ya es hora de avisar y todavía no se avisó hoy.

        El aviso vale desde la hora del aviso hasta la hora del bus: si el servidor estuvo
        apagado justo en ese minuto, avisa en cuanto vuelva, pero nunca después de que el bus
        ya pasó.
        """
        local = now.astimezone(LOCAL_TZ)
        today = local.date()
        if not self.active or self.last_sent_on == today:
            return False
        if self.repeat_weekly and today.weekday() not in self.weekdays:
            return False
        bus_time = datetime.combine(today, self.at, tzinfo=LOCAL_TZ)
        return self.notice_time(today) <= local < bus_time

    def mark_sent(self, now: datetime) -> None:
        """Registra el aviso (evento TripReminderDue). Uno de una sola vez se apaga."""
        self.last_sent_on = now.astimezone(LOCAL_TZ).date()
        if not self.repeat_weekly:
            self.active = False
        self.record(
            TripReminderDue(
                reminder_id=self.id,
                student_id=self.owner_id,
                route_id=self.route_id,
                stop_id=self.stop_id,
                direction=self.direction.value,
                at=self.at.strftime("%H:%M"),
            )
        )

    def _validate(self) -> None:
        low, high = LEAD_MINUTES_RANGE
        if not low <= self.lead_minutes <= high:
            raise InvalidValue(f"El aviso debe llegar entre {low} y {high} minutos antes")
        if any(day not in range(7) for day in self.weekdays):
            raise InvalidValue("Los días van de 0 (lunes) a 6 (domingo)")
        if self.repeat_weekly and not self.weekdays:
            raise InvalidValue("Elige al menos un día para repetir el recordatorio")
