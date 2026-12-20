from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, status

from app.contexts.trips.api.dependencies import TripServiceDep
from app.contexts.trips.api.schemas import (
    AnnouncementIn,
    BoardingOut,
    BoardWithCodeIn,
    BusStatusIn,
    CancelTripIn,
    MyTripOut,
    ReservationOut,
    ReserveIn,
    ScheduleTripIn,
    TicketOut,
    TripDetailOut,
    TripOut,
)
from app.contexts.trips.domain.model import TripStatus
from app.contexts.trips.domain.repository import TripFilter
from app.shared.api.dependencies import AdminUser, CurrentUser, DriverUser, StaffReader, StudentUser
from app.shared.domain.roles import Role

router = APIRouter(prefix="/trips", tags=["trips"])


# ---------- Administración ----------
@router.post("", response_model=TripDetailOut, status_code=status.HTTP_201_CREATED)
def schedule_trip(payload: ScheduleTripIn, _: AdminUser, service: TripServiceDep):
    trip = service.schedule(**payload.model_dump())
    return TripDetailOut.from_domain(trip)


@router.get("", response_model=list[TripOut])
def search_trips(
    _: StaffReader,
    service: TripServiceDep,
    route_id: UUID | None = None,
    driver_id: UUID | None = None,
    vehicle_id: UUID | None = None,
    status: Annotated[list[TripStatus] | None, Query()] = None,
    departure_from: datetime | None = None,
    departure_to: datetime | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    criteria = TripFilter(
        route_id=route_id,
        driver_id=driver_id,
        vehicle_id=vehicle_id,
        statuses=tuple(status or ()),
        departure_from=departure_from,
        departure_to=departure_to,
        limit=limit,
        offset=offset,
    )
    return [TripOut.from_domain(t) for t in service.search(criteria)]


# ---------- Consultas por rol ----------
@router.get("/upcoming", response_model=list[TripOut])
def upcoming_trips(
    _: CurrentUser,
    service: TripServiceDep,
    route_id: UUID | None = None,
    hours_ahead: int = Query(default=24, ge=1, le=168),
):
    """Viajes programados o en curso, para que el estudiante elija dónde reservar."""
    return [TripOut.from_domain(t) for t in service.upcoming(route_id, hours_ahead)]


@router.get("/me/student", response_model=list[MyTripOut])
def my_trips_as_student(user: StudentUser, service: TripServiceDep):
    return [MyTripOut.for_student(t, user.user_id) for t in service.trips_of_student(user.user_id)]


@router.get("/me/driver", response_model=list[TripDetailOut])
def my_trips_as_driver(user: DriverUser, service: TripServiceDep, only_open: bool = True):
    trips = service.trips_of_driver_user(user.user_id, only_open)
    return [TripDetailOut.from_domain(t) for t in trips]


@router.get("/{trip_id}", response_model=TripDetailOut | MyTripOut)
def get_trip(trip_id: UUID, user: CurrentUser, service: TripServiceDep):
    """Estudiantes ven el viaje con su reserva; conductor asignado y admin, con pasajeros."""
    trip = service.get_visible_to(user, trip_id)
    if user.role == Role.STUDENT:
        return MyTripOut.for_student(trip, user.user_id)
    return TripDetailOut.from_domain(trip)


# ---------- Estudiante ----------
@router.post("/{trip_id}/reservations", response_model=ReservationOut, status_code=status.HTTP_201_CREATED)
def reserve_seat(trip_id: UUID, payload: ReserveIn, user: StudentUser, service: TripServiceDep):
    return ReservationOut.from_domain(service.reserve(user.user_id, trip_id, payload.stop_id))


@router.delete("/{trip_id}/reservations/me", status_code=status.HTTP_204_NO_CONTENT)
def cancel_my_reservation(trip_id: UUID, user: StudentUser, service: TripServiceDep) -> None:
    service.cancel_reservation(user.user_id, trip_id)


@router.post("/{trip_id}/board", response_model=ReservationOut)
def board_myself(trip_id: UUID, user: StudentUser, service: TripServiceDep):
    """El estudiante confirma que subió (p. ej. al escanear el código QR del bus)."""
    return ReservationOut.from_domain(service.board(user, trip_id, user.user_id))


@router.get("/{trip_id}/ticket", response_model=TicketOut)
def my_ticket(trip_id: UUID, user: StudentUser, service: TripServiceDep):
    """Boleto del estudiante: asiento, parada, código de 6 dígitos y texto del QR."""
    trip, reservation = service.ticket(user.user_id, trip_id)
    return TicketOut.from_domain(trip, reservation)


@router.post("/{trip_id}/alight", response_model=MyTripOut)
def alight_myself(trip_id: UUID, user: StudentUser, service: TripServiceDep):
    trip = service.alight(user, trip_id, user.user_id)
    return MyTripOut.for_student(trip, user.user_id)


# ---------- Conductor ----------
@router.post("/{trip_id}/start", response_model=TripDetailOut)
def start_trip(trip_id: UUID, user: DriverUser, service: TripServiceDep):
    return TripDetailOut.from_domain(service.start(user, trip_id))


@router.post("/{trip_id}/complete", response_model=TripDetailOut)
def complete_trip(trip_id: UUID, user: CurrentUser, service: TripServiceDep):
    return TripDetailOut.from_domain(service.complete(user, trip_id))


@router.post("/{trip_id}/cancel", response_model=TripDetailOut)
def cancel_trip(trip_id: UUID, payload: CancelTripIn, user: CurrentUser, service: TripServiceDep):
    return TripDetailOut.from_domain(service.cancel(user, trip_id, payload.reason))


@router.put("/{trip_id}/bus-status", response_model=TripDetailOut)
def update_bus_status(trip_id: UUID, payload: BusStatusIn, user: DriverUser, service: TripServiceDep):
    """El conductor marca el estado del bus (Saliendo, En ruta, Casi lleno, Lleno, En la UCE).

    Los estudiantes conectados al canal en vivo reciben ``{"type": "bus_status", ...}``.
    """
    return TripDetailOut.from_domain(service.update_bus_status(user, trip_id, payload.status))


@router.post("/{trip_id}/announcements", response_model=TripDetailOut)
def announce(trip_id: UUID, payload: AnnouncementIn, user: DriverUser, service: TripServiceDep):
    """El conductor avisa a los estudiantes con reserva y a quienes siguen la ruta.

    ``DEPARTING_SOON`` (antes de iniciar), ``DELAYED`` (con ``delay_minutes``),
    ``ARRIVED_UCE`` (en curso) y ``LAST_TRIP``. El mismo aviso no se repite antes de 2 minutos.
    """
    trip = service.announce(user, trip_id, payload.kind, payload.delay_minutes, payload.reason)
    return TripDetailOut.from_domain(trip)


@router.post("/{trip_id}/board-by-code", response_model=BoardingOut)
def board_by_code(trip_id: UUID, payload: BoardWithCodeIn, user: DriverUser, service: TripServiceDep):
    """El conductor valida el boleto escaneando el QR o tecleando el código de 6 dígitos.

    409 si el boleto es de otro viaje o el estudiante ya está a bordo; 404 si el código no
    corresponde a ninguna reserva activa del viaje.
    """
    trip, reservation = service.board_with_code(user, trip_id, payload.code)
    return BoardingOut(
        reservation=ReservationOut.from_domain(reservation),
        boarded_count=trip.boarded_count,
        capacity=trip.capacity,
    )


@router.post("/{trip_id}/passengers/{student_id}/board", response_model=ReservationOut)
def board_passenger(trip_id: UUID, student_id: UUID, user: DriverUser, service: TripServiceDep):
    return ReservationOut.from_domain(service.board(user, trip_id, student_id))


@router.post("/{trip_id}/passengers/{student_id}/alight", response_model=TripDetailOut)
def alight_passenger(trip_id: UUID, student_id: UUID, user: DriverUser, service: TripServiceDep):
    return TripDetailOut.from_domain(service.alight(user, trip_id, student_id))
