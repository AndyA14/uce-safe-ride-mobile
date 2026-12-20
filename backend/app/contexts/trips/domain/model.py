import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from app.contexts.trips.domain.events import (
    BusStatusChanged,
    DriverAnnounced,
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
# Tiempo mínimo entre dos avisos iguales del conductor (evita mandar el mismo aviso varias
# veces seguidas por tocar el botón de nuevo).
ANNOUNCEMENT_COOLDOWN = timedelta(minutes=2)
# Retraso máximo que se puede anunciar, en minutos.
MAX_DELAY_MINUTES = 120
# Largo máximo del motivo de un retraso ("Choque en Av. América").
MAX_DELAY_REASON_LENGTH = 140
# Cantidad de dígitos del código de abordaje (el que aparece bajo el QR del boleto).
BOARDING_CODE_DIGITS = 6
# Prefijo y versión del texto que lleva el QR del boleto: "UCESR1:<id del viaje>:<código>".
# Si algún día cambia el formato, se sube la versión (UCESR2) sin romper los boletos viejos.
QR_PREFIX = "UCESR1"


def new_boarding_code() -> str:
    """Código aleatorio de 6 dígitos (con ceros a la izquierda) para validar el abordaje.

    Usa ``secrets`` y no ``random`` porque el código funciona como un comprobante: no debe
    poder adivinarse a partir de otros códigos.
    """
    return f"{secrets.randbelow(10**BOARDING_CODE_DIGITS):0{BOARDING_CODE_DIGITS}d}"


def qr_payload(trip_id: UUID, code: str) -> str:
    """Texto que se dibuja en el QR del boleto."""
    return f"{QR_PREFIX}:{trip_id}:{code}"


def parse_boarding_input(value: str) -> tuple[UUID | None, str]:
    """Interpreta lo que envía el conductor: el texto del QR escaneado o el código tecleado.

    Devuelve ``(id del viaje del boleto o None si se tecleó, código)``. Lanza InvalidValue si
    no tiene ninguno de los dos formatos.
    """
    value = value.strip()
    if value.startswith(f"{QR_PREFIX}:"):
        parts = value.split(":")
        if len(parts) != 3:
            raise InvalidValue("El QR no es un boleto de UCE Safe Ride")
        try:
            trip_id = UUID(parts[1])
        except ValueError:
            raise InvalidValue("El QR no es un boleto de UCE Safe Ride") from None
        value, ticket_trip = parts[2], trip_id
    else:
        ticket_trip = None
    if len(value) != BOARDING_CODE_DIGITS or not value.isdigit():
        raise InvalidValue(f"El código de abordaje tiene {BOARDING_CODE_DIGITS} dígitos")
    return ticket_trip, value


class BusStatus(StrEnum):
    """Estado del bus que el conductor marca en la pantalla "Estado y avisos".

    Lo ven los estudiantes en el mapa (canal en vivo y detalle del viaje).
    """

    # A punto de salir de la terminal (se puede marcar antes de iniciar el viaje).
    DEPARTING = "DEPARTING"
    # Recorriendo la ruta.
    ON_ROUTE = "ON_ROUTE"
    # Quedan pocos asientos.
    ALMOST_FULL = "ALMOST_FULL"
    # Sin asientos libres.
    FULL = "FULL"
    # Llegó a la UCE.
    AT_UCE = "AT_UCE"


class AnnouncementKind(StrEnum):
    """Avisos rápidos del conductor a los estudiantes de la ruta."""

    # "Salida en 5 minutos".
    DEPARTING_SOON = "DEPARTING_SOON"
    # "Retraso por tráfico" (con minutos estimados y motivo).
    DELAYED = "DELAYED"
    # "Llegué a la UCE".
    ARRIVED_UCE = "ARRIVED_UCE"
    # "Último viaje de la noche".
    LAST_TRIP = "LAST_TRIP"


class TripStatus(StrEnum):
    SCHEDULED = "SCHEDULED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


OPEN_STATUSES = (TripStatus.SCHEDULED, TripStatus.IN_PROGRESS)
# Motivo con el que se cierran los viajes programados que nunca iniciaron.
EXPIRED_TRIP_REASON = "El viaje no inició a tiempo"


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
    # Asiento asignado (1 a la capacidad del viaje). Nulo solo en reservas anteriores a esta
    # función que ya terminaron.
    seat_number: int | None = None
    # Código de 6 dígitos del boleto; el conductor lo escanea (QR) o lo teclea para validar
    # el abordaje. Solo lo ve el estudiante.
    boarding_code: str | None = None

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
    # Estado del bus que marcó el conductor y cuándo (nulo hasta que marque uno).
    bus_status: BusStatus | None = None
    bus_status_at: datetime | None = None
    # Último aviso que envió el conductor y cuándo (para no repetirlo seguido).
    last_announcement: AnnouncementKind | None = None
    last_announcement_at: datetime | None = None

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
        reservation = Reservation(
            student_id=student_id,
            stop_id=stop_id,
            seat_number=self._next_free_seat(),
            boarding_code=self._new_unique_code(),
        )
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
        # Los pasajeros que tenían un asiento que ya no existe pasan a uno libre.
        for reservation in self.reservations:
            if reservation.occupies_seat and (reservation.seat_number or 0) > capacity:
                reservation.seat_number = self._next_free_seat()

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
            # Sube sin reserva: igual recibe asiento y código (por si se baja y vuelve a subir).
            reservation = Reservation(
                student_id=student_id,
                seat_number=self._next_free_seat(),
                boarding_code=self._new_unique_code(),
            )
            self.reservations.append(reservation)
        elif reservation.status == ReservationStatus.BOARDED:
            raise BusinessRuleViolation("El estudiante ya está a bordo")
        reservation.status = ReservationStatus.BOARDED
        reservation.boarded_at = now or utc_now()
        self.record(PassengerBoarded(trip_id=self.id, route_id=self.route_id, student_id=student_id))
        return reservation

    def board_with_code(self, code_or_qr: str, now: datetime | None = None) -> Reservation:
        """El conductor valida el boleto escaneando el QR o tecleando el código de 6 dígitos."""
        ticket_trip, code = parse_boarding_input(code_or_qr)
        if ticket_trip is not None and ticket_trip != self.id:
            raise BusinessRuleViolation("Este boleto es de otro viaje")
        reservation = next((r for r in self.reservations if r.occupies_seat and r.boarding_code == code), None)
        if reservation is None:
            raise NotFound("El código no corresponde a ninguna reserva de este viaje")
        return self.board(reservation.student_id, now)

    def ticket_of(self, student_id: UUID) -> Reservation:
        """Reserva activa del estudiante, para mostrar su boleto (asiento, parada y QR)."""
        reservation = self.active_reservation_of(student_id)
        if reservation is None:
            raise NotFound("No tienes una reserva activa en este viaje")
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
        riders: list[UUID] = []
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
                riders.append(reservation.student_id)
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
                riders=tuple(riders),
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

    def expire(self, now: datetime | None = None) -> None:
        """Cierra un viaje programado que nunca inició: queda cancelado y libera sus reservas.

        No publica eventos: los avisos llegarían horas después de la salida. Las reservas pasan a
        CANCELLED y no a NO_SHOW, porque el viaje no ocurrió y no es culpa del estudiante.
        """
        self._ensure_status((TripStatus.SCHEDULED,), "cerrar por vencido")
        now = now or utc_now()
        for reservation in self.reservations:
            if reservation.occupies_seat:
                reservation.status = ReservationStatus.CANCELLED
                reservation.finished_at = now
        self.status = TripStatus.CANCELLED
        self.ended_at = now
        self.cancel_reason = EXPIRED_TRIP_REASON

    # ---------- Estado del bus y avisos del conductor ----------
    def update_bus_status(self, status: BusStatus, now: datetime | None = None) -> None:
        """El conductor marca el estado del bus.

        Antes de iniciar el viaje solo tiene sentido "Saliendo"; el resto se marca en ruta.
        """
        if self.status == TripStatus.SCHEDULED:
            if status != BusStatus.DEPARTING:
                raise BusinessRuleViolation("Antes de iniciar el viaje solo puedes marcar que estás saliendo")
        else:
            self._ensure_status((TripStatus.IN_PROGRESS,), "cambiar el estado del bus")
        self.bus_status = status
        self.bus_status_at = now or utc_now()
        # Lo difunde el canal en vivo del viaje.
        self.record(BusStatusChanged(trip_id=self.id, status=status.value))

    def announce(
        self,
        kind: AnnouncementKind,
        delay_minutes: int | None = None,
        reason: str | None = None,
        now: datetime | None = None,
    ) -> None:
        """El conductor envía un aviso a los estudiantes de la ruta.

        - "Salida en 5 minutos" solo antes de iniciar el viaje.
        - "Llegué a la UCE" solo con el viaje en curso.
        - "Retraso" necesita los minutos estimados (1 a 120).
        - El mismo aviso no se puede repetir antes de 2 minutos.
        """
        now = now or utc_now()
        if kind == AnnouncementKind.DEPARTING_SOON:
            self._ensure_status((TripStatus.SCHEDULED,), "avisar la salida")
        elif kind == AnnouncementKind.ARRIVED_UCE:
            self._ensure_status((TripStatus.IN_PROGRESS,), "avisar la llegada")
        else:
            self._ensure_status(OPEN_STATUSES, "enviar avisos")
        if kind == AnnouncementKind.DELAYED:
            if delay_minutes is None or not 1 <= delay_minutes <= MAX_DELAY_MINUTES:
                raise InvalidValue(f"Indica los minutos de retraso (1 a {MAX_DELAY_MINUTES})")
            reason = (reason or "").strip() or None
            if reason and len(reason) > MAX_DELAY_REASON_LENGTH:
                raise InvalidValue(f"El motivo admite hasta {MAX_DELAY_REASON_LENGTH} caracteres")
        else:
            # Los minutos y el motivo solo aplican a los retrasos.
            delay_minutes, reason = None, None
        if (
            self.last_announcement == kind
            and self.last_announcement_at is not None
            and now - self.last_announcement_at < ANNOUNCEMENT_COOLDOWN
        ):
            raise BusinessRuleViolation("Ya enviaste este aviso hace un momento")
        self.last_announcement = kind
        self.last_announcement_at = now
        passengers = tuple(r.student_id for r in self.reservations if r.occupies_seat)
        self.record(
            DriverAnnounced(
                trip_id=self.id,
                route_id=self.route_id,
                kind=kind.value,
                delay_minutes=delay_minutes,
                reason=reason,
                passengers=passengers,
            )
        )

    # ---------- Invariantes ----------
    def _ensure_status(self, allowed: tuple[TripStatus, ...], action: str) -> None:
        if self.status not in allowed:
            raise BusinessRuleViolation(f"No se puede {action}: el viaje está {self.status.value}")

    def _next_free_seat(self) -> int:
        """Asiento libre con el número más bajo (se llama después de verificar que hay cupo)."""
        taken = {r.seat_number for r in self.reservations if r.occupies_seat}
        return next(seat for seat in range(1, self.capacity + 1) if seat not in taken)

    def _new_unique_code(self) -> str:
        """Código de abordaje que no repite el de otra reserva activa del viaje."""
        taken = {r.boarding_code for r in self.reservations if r.occupies_seat}
        while True:
            code = new_boarding_code()
            if code not in taken:
                return code

    def _ensure_seat_available(self) -> None:
        if self.available_seats <= 0:
            raise BusinessRuleViolation("El bus está lleno")
