from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from app.contexts.trips.domain.events import (
    PassengerAlighted,
    PassengerBoarded,
    ReservationCancelled,
    SeatReserved,
    TripCancelled,
    TripCompleted,
    TripScheduled,
    TripStarted,
)
from app.shared.domain.entity import AggregateRoot, Entity
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue, NotFound
from app.shared.domain.time import as_utc, utc_now

# Un viaje puede iniciarse desde esta ventana antes de la hora programada.
EARLY_START_WINDOW = timedelta(minutes=60)
# Margen para programar un viaje "ahora mismo".
SCHEDULING_GRACE = timedelta(minutes=5)


class TripStatus(StrEnum):
    SCHEDULED = "SCHEDULED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


OPEN_STATUSES = (TripStatus.SCHEDULED, TripStatus.IN_PROGRESS)


class ReservationStatus(StrEnum):
    RESERVED = "RESERVED"
    BOARDED = "BOARDED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    NO_SHOW = "NO_SHOW"


@dataclass(kw_only=True, eq=False)
class Reservation(Entity):
    """Lugar de un estudiante en un viaje (entidad interna del agregado Trip)."""

    student_id: UUID
    stop_id: UUID | None = None
    status: ReservationStatus = ReservationStatus.RESERVED
    reserved_at: datetime = field(default_factory=utc_now)
    boarded_at: datetime | None = None
    finished_at: datetime | None = None

    @property
    def occupies_seat(self) -> bool:
        return self.status in (ReservationStatus.RESERVED, ReservationStatus.BOARDED)


@dataclass(kw_only=True, eq=False)
class Trip(AggregateRoot):
    """Ejecución concreta de una ruta con un conductor y un vehículo.

    Es la raíz de consistencia para el cupo: todas las reservas y abordajes
    pasan por aquí, así el contador de pasajeros nunca se desincroniza.
    """

    route_id: UUID
    driver_id: UUID
    vehicle_id: UUID
    capacity: int
    scheduled_departure: datetime
    status: TripStatus = TripStatus.SCHEDULED
    started_at: datetime | None = None
    ended_at: datetime | None = None
    cancel_reason: str | None = None
    reservations: list[Reservation] = field(default_factory=list)
    created_at: datetime = field(default_factory=utc_now)

    # ---------- Creación ----------
    @classmethod
    def schedule(
        cls,
        *,
        route_id: UUID,
        driver_id: UUID,
        vehicle_id: UUID,
        capacity: int,
        departure: datetime,
        now: datetime | None = None,
    ) -> "Trip":
        now = now or utc_now()
        if departure.tzinfo is None:
            raise InvalidValue("La hora de salida debe incluir zona horaria")
        # Se guarda en UTC: SQLite descarta el offset y la hora se leería desplazada.
        departure = as_utc(departure)
        if departure < now - SCHEDULING_GRACE:
            raise BusinessRuleViolation("No se puede programar un viaje en el pasado")
        if capacity < 1:
            raise InvalidValue("La capacidad del viaje debe ser mayor a cero")
        trip = cls(
            route_id=route_id,
            driver_id=driver_id,
            vehicle_id=vehicle_id,
            capacity=capacity,
            scheduled_departure=departure,
        )
        trip.record(
            TripScheduled(
                trip_id=trip.id,
                route_id=route_id,
                driver_id=driver_id,
                vehicle_id=vehicle_id,
                departure=departure,
            )
        )
        return trip

    # ---------- Consultas ----------
    @property
    def occupied_seats(self) -> int:
        return sum(1 for r in self.reservations if r.occupies_seat)

    @property
    def available_seats(self) -> int:
        return max(0, self.capacity - self.occupied_seats)

    @property
    def boarded_count(self) -> int:
        return sum(1 for r in self.reservations if r.status == ReservationStatus.BOARDED)

    @property
    def is_open(self) -> bool:
        return self.status in OPEN_STATUSES

    def active_reservation_of(self, student_id: UUID) -> Reservation | None:
        return next((r for r in self.reservations if r.student_id == student_id and r.occupies_seat), None)

    # ---------- Reservas ----------
    def reserve(self, student_id: UUID, stop_id: UUID | None, route_stop_ids: list[UUID]) -> Reservation:
        self._ensure_status(OPEN_STATUSES, "reservar")
        if self.active_reservation_of(student_id):
            raise BusinessRuleViolation("Ya tienes un puesto en este viaje")
        if stop_id is not None and stop_id not in route_stop_ids:
            raise BusinessRuleViolation("La parada elegida no pertenece a la ruta del viaje")
        self._ensure_seat_available()
        reservation = Reservation(student_id=student_id, stop_id=stop_id)
        self.reservations.append(reservation)
        self.record(
            SeatReserved(
                trip_id=self.id,
                route_id=self.route_id,
                student_id=student_id,
                departure=self.scheduled_departure,
            )
        )
        return reservation

    def cancel_reservation(self, student_id: UUID, now: datetime | None = None) -> None:
        reservation = self.active_reservation_of(student_id)
        if reservation is None:
            raise NotFound("No tienes una reserva activa en este viaje")
        if reservation.status != ReservationStatus.RESERVED:
            raise BusinessRuleViolation("Ya abordaste el bus; usa la opción de bajarte")
        reservation.status = ReservationStatus.CANCELLED
        reservation.finished_at = now or utc_now()
        self.record(ReservationCancelled(trip_id=self.id, student_id=student_id))

    def release_expired_reservation(self, student_id: UUID, now: datetime | None = None) -> None:
        """Cierra como NO_SHOW la reserva de un viaje programado que nunca arrancó.

        No publica eventos: el viaje no ocurrió, así que no se avisa "No abordaste tu viaje".
        Libera al estudiante para que la regla de una sola reserva activa no lo bloquee.
        """
        self._ensure_status((TripStatus.SCHEDULED,), "liberar reservas de")
        reservation = self.active_reservation_of(student_id)
        if reservation is None or reservation.status != ReservationStatus.RESERVED:
            return
        reservation.status = ReservationStatus.NO_SHOW
        reservation.finished_at = now or utc_now()

    def limit_capacity(self, capacity: int) -> None:
        """Baja la capacidad del viaje cuando el bus pierde asientos.

        Rechaza el cambio si ya hay más pasajeros que los nuevos asientos.
        """
        if self.capacity <= capacity:
            return
        if self.occupied_seats > capacity:
            departure = self.scheduled_departure.strftime("%d/%m %H:%M UTC")
            raise BusinessRuleViolation(
                f"El viaje del {departure} ya tiene {self.occupied_seats} reservas; "
                f"no se puede bajar la capacidad a {capacity}"
            )
        self.capacity = capacity

    # ---------- Ciclo de vida ----------
    def start(self, now: datetime | None = None) -> None:
        now = now or utc_now()
        self._ensure_status((TripStatus.SCHEDULED,), "iniciar")
        if now < self.scheduled_departure - EARLY_START_WINDOW:
            raise BusinessRuleViolation("Todavía es muy pronto para iniciar este viaje")
        self.status = TripStatus.IN_PROGRESS
        self.started_at = now
        waiting = tuple(r.student_id for r in self.reservations if r.status == ReservationStatus.RESERVED)
        self.record(
            TripStarted(
                trip_id=self.id,
                route_id=self.route_id,
                vehicle_id=self.vehicle_id,
                driver_id=self.driver_id,
                waiting_students=waiting,
            )
        )

    def board(self, student_id: UUID, now: datetime | None = None) -> Reservation:
        """Abordaje. Si el estudiante no reservó y hay cupo, sube igual (walk-on)."""
        self._ensure_status((TripStatus.IN_PROGRESS,), "abordar")
        reservation = self.active_reservation_of(student_id)
        if reservation is None:
            self._ensure_seat_available()
            reservation = Reservation(student_id=student_id)
            self.reservations.append(reservation)
        elif reservation.status == ReservationStatus.BOARDED:
            raise BusinessRuleViolation("El estudiante ya está a bordo")
        reservation.status = ReservationStatus.BOARDED
        reservation.boarded_at = now or utc_now()
        self.record(PassengerBoarded(trip_id=self.id, route_id=self.route_id, student_id=student_id))
        return reservation

    def alight(self, student_id: UUID, now: datetime | None = None) -> None:
        reservation = self.active_reservation_of(student_id)
        if reservation is None or reservation.status != ReservationStatus.BOARDED:
            raise BusinessRuleViolation("El estudiante no está a bordo")
        reservation.status = ReservationStatus.COMPLETED
        reservation.finished_at = now or utc_now()
        self.record(PassengerAlighted(trip_id=self.id, student_id=student_id))

    def complete(self, now: datetime | None = None) -> None:
        now = now or utc_now()
        self._ensure_status((TripStatus.IN_PROGRESS,), "finalizar")
        no_shows: list[UUID] = []
        transported = 0
        for reservation in self.reservations:
            if reservation.status == ReservationStatus.BOARDED:
                reservation.status = ReservationStatus.COMPLETED
                reservation.finished_at = now
            elif reservation.status == ReservationStatus.RESERVED:
                reservation.status = ReservationStatus.NO_SHOW
                reservation.finished_at = now
                no_shows.append(reservation.student_id)
            if reservation.status == ReservationStatus.COMPLETED:
                transported += 1
        self.status = TripStatus.COMPLETED
        self.ended_at = now
        self.record(
            TripCompleted(
                trip_id=self.id,
                route_id=self.route_id,
                vehicle_id=self.vehicle_id,
                driver_id=self.driver_id,
                passengers_transported=transported,
                no_show_students=tuple(no_shows),
            )
        )

    def cancel(self, reason: str, now: datetime | None = None) -> None:
        now = now or utc_now()
        self._ensure_status(OPEN_STATUSES, "cancelar")
        reason = reason.strip()
        if len(reason) < 3:
            raise InvalidValue("Indica el motivo de la cancelación")
        affected = []
        for reservation in self.reservations:
            if reservation.occupies_seat:
                reservation.status = ReservationStatus.CANCELLED
                reservation.finished_at = now
                affected.append(reservation.student_id)
        self.status = TripStatus.CANCELLED
        self.ended_at = now
        self.cancel_reason = reason
        self.record(
            TripCancelled(
                trip_id=self.id,
                route_id=self.route_id,
                reason=reason,
                affected_students=tuple(affected),
            )
        )

    # ---------- Invariantes ----------
    def _ensure_status(self, allowed: tuple[TripStatus, ...], action: str) -> None:
        if self.status not in allowed:
            raise BusinessRuleViolation(f"No se puede {action}: el viaje está {self.status.value}")

    def _ensure_seat_available(self) -> None:
        if self.available_seats <= 0:
            raise BusinessRuleViolation("El bus está lleno")
