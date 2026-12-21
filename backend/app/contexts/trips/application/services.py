from datetime import datetime, timedelta
from uuid import UUID

from app.contexts.trips.application.ports import DepartureClearance, FleetOperations, RiderEligibility, RouteCatalog
from app.contexts.trips.domain.model import OPEN_STATUSES, AnnouncementKind, BusStatus, Reservation, Trip, TripStatus
from app.contexts.trips.domain.repository import TripFilter, TripRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import (
    BusinessRuleViolation,
    ConcurrentWriteConflict,
    InvalidValue,
    NotFound,
    PermissionDenied,
)
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now
from app.shared.security.tokens import TokenClaims

# Dos viajes del mismo conductor o vehículo deben estar separados al menos esto.
MIN_GAP_BETWEEN_TRIPS = timedelta(minutes=45)
# Un viaje programado que no arrancó pasado este margen se considera vencido: deja de
# mostrarse en /upcoming y su reserva ya no bloquea reservar otro viaje.
STALE_SCHEDULED_TRIP = timedelta(hours=3)


class TripService:
    def __init__(
        self,
        trips: TripRepository,
        routes: RouteCatalog,
        fleet: FleetOperations,
        uow: UnitOfWork,
        clearance: DepartureClearance,
        eligibility: RiderEligibility,
    ) -> None:
        self._trips = trips
        self._routes = routes
        self._fleet = fleet
        self._uow = uow
        # Chequeo previo: sin uno aprobado y vigente el viaje no inicia.
        self._clearance = clearance
        # Suspensiones: un estudiante suspendido no puede reservar.
        self._eligibility = eligibility

    # ---------- Administración ----------
    def schedule(
        self,
        route_id: UUID,
        driver_id: UUID,
        vehicle_id: UUID,
        departure: datetime,
        capacity: int | None = None,
    ) -> Trip:
        vehicle_capacity = self.check_assignment(route_id, driver_id, vehicle_id, capacity)
        clashes = self._trips.open_trips_near(
            driver_id=driver_id,
            vehicle_id=vehicle_id,
            start=departure - MIN_GAP_BETWEEN_TRIPS,
            end=departure + MIN_GAP_BETWEEN_TRIPS,
        )
        if clashes:
            raise BusinessRuleViolation("El conductor o el vehículo ya tienen otro viaje cerca de esa hora")
        trip = Trip.schedule(
            route_id=route_id,
            driver_id=driver_id,
            vehicle_id=vehicle_id,
            capacity=capacity or vehicle_capacity,
            departure=departure,
        )
        self._save(trip)
        return trip

    def check_assignment(self, route_id: UUID, driver_id: UUID, vehicle_id: UUID, capacity: int | None) -> int:
        """Revisa que la ruta opere, el conductor exista y la capacidad quepa en el bus.

        Devuelve la capacidad del vehículo. La usan también los horarios semanales al crearse.
        """
        self._routes.stops_of_operable_route(route_id)
        self._fleet.ensure_driver_exists(driver_id)
        vehicle_capacity = self._fleet.capacity_for_scheduling(vehicle_id)
        if capacity is not None and capacity > vehicle_capacity:
            raise InvalidValue(f"La capacidad no puede superar la del vehículo ({vehicle_capacity})")
        return vehicle_capacity

    # ---------- Estudiante ----------
    def reserve(self, student_id: UUID, trip_id: UUID, stop_id: UUID | None) -> Reservation:
        self._eligibility.ensure_can_reserve(student_id)
        other = self._active_trip_of(student_id)
        if other is not None and other.id != trip_id:
            raise BusinessRuleViolation("Ya tienes una reserva activa en otro viaje")
        self._release_expired_reservations(student_id)
        trip = self._get(trip_id, for_update=True)
        reservation = trip.reserve(student_id, stop_id, self._routes.stops_of_route(trip.route_id))
        try:
            self._save(trip)
        except ConcurrentWriteConflict:
            # Otra reserva del mismo estudiante se confirmó a la vez: la base solo admite una.
            raise BusinessRuleViolation("Ya tienes una reserva activa en otro viaje") from None
        return reservation

    def cancel_reservation(self, student_id: UUID, trip_id: UUID) -> Trip:
        trip = self._get(trip_id, for_update=True)
        trip.cancel_reservation(student_id)
        self._save(trip)
        return trip

    # ---------- Conductor ----------
    def start(self, actor: TokenClaims, trip_id: UUID) -> Trip:
        trip = self._get(trip_id, for_update=True)
        self._ensure_assigned_driver(actor, trip)
        trip.start()
        self._clearance.ensure_cleared(trip.id)
        self._fleet.begin_trip(trip.driver_id, trip.vehicle_id)
        self._save(trip)
        return trip

    def complete(self, actor: TokenClaims, trip_id: UUID) -> Trip:
        trip = self._get(trip_id, for_update=True)
        self._ensure_driver_or_admin(actor, trip)
        trip.complete()
        self._fleet.end_trip(trip.driver_id, trip.vehicle_id)
        self._save(trip)
        return trip

    def cancel(self, actor: TokenClaims, trip_id: UUID, reason: str) -> Trip:
        trip = self._get(trip_id, for_update=True)
        self._ensure_driver_or_admin(actor, trip)
        was_running = trip.status == TripStatus.IN_PROGRESS
        trip.cancel(reason)
        if was_running:
            self._fleet.end_trip(trip.driver_id, trip.vehicle_id)
        self._save(trip)
        return trip

    def board(self, actor: TokenClaims, trip_id: UUID, student_id: UUID) -> Reservation:
        """El estudiante aborda (p. ej. escaneando el QR del bus) o el conductor lo registra."""
        trip = self._get(trip_id, for_update=True)
        self._ensure_student_self_or_driver(actor, trip, student_id)
        # La regla vale para cualquiera que registre el abordaje: si el conductor sube a un
        # estudiante reservado en otro viaje, ese viaje pierde el asiento y luego lo marca NO_SHOW.
        if actor.role == Role.STUDENT:
            reserved_elsewhere = "Tienes una reserva activa en otro viaje"
        else:
            reserved_elsewhere = (
                "El estudiante tiene una reserva activa en otro viaje; debe cancelarla antes de abordar"
            )
        other = self._active_trip_of(student_id)
        if other is not None and other.id != trip_id:
            raise BusinessRuleViolation(reserved_elsewhere)
        self._release_expired_reservations(student_id)
        reservation = trip.board(student_id)
        try:
            self._save(trip)
        except ConcurrentWriteConflict:
            # La base solo admite una reserva activa: otra se confirmó al mismo tiempo.
            raise BusinessRuleViolation(reserved_elsewhere) from None
        return reservation

    def board_with_code(self, actor: TokenClaims, trip_id: UUID, code_or_qr: str) -> tuple[Trip, Reservation]:
        """El conductor asignado valida un boleto con el QR escaneado o el código de 6 dígitos.

        Devuelve el viaje (para mostrar "10/30 a bordo") y la reserva validada.
        """
        trip = self._get(trip_id, for_update=True)
        self._ensure_assigned_driver(actor, trip)
        reservation = trip.board_with_code(code_or_qr)
        self._save(trip)
        return trip, reservation

    def ticket(self, student_id: UUID, trip_id: UUID) -> tuple[Trip, Reservation]:
        """Boleto del estudiante en un viaje: asiento, parada y código para el QR."""
        trip = self._get(trip_id)
        return trip, trip.ticket_of(student_id)

    def alight(self, actor: TokenClaims, trip_id: UUID, student_id: UUID) -> Trip:
        trip = self._get(trip_id, for_update=True)
        self._ensure_student_self_or_driver(actor, trip, student_id)
        trip.alight(student_id)
        self._save(trip)
        return trip

    # ---------- Consultas ----------
    def get(self, trip_id: UUID) -> Trip:
        return self._get(trip_id)

    def get_visible_to(self, actor: TokenClaims, trip_id: UUID) -> Trip:
        trip = self._get(trip_id)
        if actor.role == Role.DRIVER and not self._is_assigned_driver(actor, trip):
            raise PermissionDenied("Este viaje no está asignado a ti")
        return trip

    def search(self, criteria: TripFilter) -> list[Trip]:
        return self._trips.find(criteria)

    def upcoming(self, route_id: UUID | None = None, hours_ahead: int = 24) -> list[Trip]:
        now = utc_now()
        return self._trips.find(
            TripFilter(
                route_id=route_id,
                statuses=OPEN_STATUSES,
                departure_from=now - STALE_SCHEDULED_TRIP,
                departure_to=now + timedelta(hours=hours_ahead),
                limit=100,
            )
        )

    def trips_of_student(self, student_id: UUID) -> list[Trip]:
        return self._trips.trips_of_student(student_id)

    def _active_trip_of(self, student_id: UUID) -> Trip | None:
        return self._trips.with_active_reservation_of(student_id, scheduled_since=utc_now() - STALE_SCHEDULED_TRIP)

    def _release_expired_reservations(self, student_id: UUID) -> None:
        """Cierra las reservas del estudiante en viajes vencidos. La base solo admite una
        reserva activa por estudiante, y esas reservas viejas la ocuparían para siempre.
        Se guardan sin confirmar: se confirman junto con la nueva reserva o abordaje."""
        now = utc_now()
        for trip in self._trips.expired_with_reservation_of(student_id, scheduled_before=now - STALE_SCHEDULED_TRIP):
            trip.release_expired_reservation(student_id, now)
            self._trips.save(trip)

    def trips_of_driver_user(self, user_id: UUID, only_open: bool = True) -> list[Trip]:
        driver_id = self._fleet.driver_id_of_user(user_id)
        if driver_id is None:
            raise NotFound("No tienes un perfil de conductor")
        statuses = OPEN_STATUSES if only_open else ()
        return self._trips.find(TripFilter(driver_id=driver_id, statuses=statuses, limit=100))

    # ---------- Auxiliares ----------
    # ---------- Estado del bus y avisos del conductor ----------
    def update_bus_status(self, actor: TokenClaims, trip_id: UUID, status: BusStatus) -> Trip:
        """El conductor asignado marca el estado del bus (se difunde por el canal en vivo)."""
        trip = self._get(trip_id, for_update=True)
        self._ensure_assigned_driver(actor, trip)
        trip.update_bus_status(status)
        self._save(trip)
        return trip

    def announce(
        self,
        actor: TokenClaims,
        trip_id: UUID,
        kind: AnnouncementKind,
        delay_minutes: int | None = None,
        reason: str | None = None,
    ) -> Trip:
        """El conductor asignado envía un aviso a los estudiantes de la ruta."""
        trip = self._get(trip_id, for_update=True)
        self._ensure_assigned_driver(actor, trip)
        trip.announce(kind, delay_minutes, reason)
        self._save(trip)
        return trip

    def _get(self, trip_id: UUID, for_update: bool = False) -> Trip:
        trip = self._trips.get(trip_id, for_update=for_update)
        if trip is None:
            raise NotFound("Viaje no encontrado")
        return trip

    def _save(self, trip: Trip) -> None:
        self._trips.save(trip)
        self._uow.track(trip)
        self._uow.commit()

    def _is_assigned_driver(self, actor: TokenClaims, trip: Trip) -> bool:
        return actor.role == Role.DRIVER and self._fleet.driver_id_of_user(actor.user_id) == trip.driver_id

    def _ensure_assigned_driver(self, actor: TokenClaims, trip: Trip) -> None:
        if not self._is_assigned_driver(actor, trip):
            raise PermissionDenied("Solo el conductor asignado puede hacer esto")

    def _ensure_driver_or_admin(self, actor: TokenClaims, trip: Trip) -> None:
        if actor.role != Role.ADMIN and not self._is_assigned_driver(actor, trip):
            raise PermissionDenied("Solo el conductor asignado o un administrador pueden hacer esto")

    def _ensure_student_self_or_driver(self, actor: TokenClaims, trip: Trip, student_id: UUID) -> None:
        if actor.role == Role.STUDENT and actor.user_id == student_id:
            return
        if self._is_assigned_driver(actor, trip):
            return
        raise PermissionDenied("No puedes registrar el abordaje de otra persona")
