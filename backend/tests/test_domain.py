from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.contexts.fleet.domain.model import NationalId, Plate
from app.contexts.identity.domain.model import Email
from app.contexts.riders.domain.model import RiderProfile
from app.contexts.tracking.domain.model import EtaEstimator, PositionReport, PositionSource
from app.contexts.transit.domain.model import Route
from app.contexts.trips.domain.events import PassengerBoarded, TripCompleted, TripStarted
from app.contexts.trips.domain.model import ReservationStatus, Trip, TripStatus
from app.shared.domain.errors import AlreadyExists, BusinessRuleViolation, InvalidValue
from app.shared.domain.geo import GeoPoint
from tests.conftest import valid_cedula

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=UTC)


def make_trip(capacity: int = 2) -> Trip:
    return Trip.schedule(
        route_id=uuid4(),
        driver_id=uuid4(),
        vehicle_id=uuid4(),
        capacity=capacity,
        departure=NOW + timedelta(minutes=30),
        now=NOW,
    )


def test_trip_full_lifecycle_counts_seats_and_no_shows() -> None:
    trip = make_trip(capacity=2)
    ana, luis, pedro = uuid4(), uuid4(), uuid4()
    trip.reserve(ana, None, [])
    trip.reserve(luis, None, [])
    with pytest.raises(BusinessRuleViolation):
        trip.reserve(pedro, None, [])
    trip.start(now=NOW)
    trip.board(ana, now=NOW)
    trip.complete(now=NOW + timedelta(minutes=40))

    assert trip.status == TripStatus.COMPLETED
    statuses = {r.student_id: r.status for r in trip.reservations}
    assert statuses == {ana: ReservationStatus.COMPLETED, luis: ReservationStatus.NO_SHOW}
    events = trip.pull_events()
    started = next(e for e in events if isinstance(e, TripStarted))
    completed = next(e for e in events if isinstance(e, TripCompleted))
    assert set(started.waiting_students) == {ana, luis}
    assert completed.no_show_students == (luis,) and completed.passengers_transported == 1
    assert any(isinstance(e, PassengerBoarded) for e in events)


def test_trip_cannot_start_too_early_or_twice() -> None:
    trip = Trip.schedule(
        route_id=uuid4(),
        driver_id=uuid4(),
        vehicle_id=uuid4(),
        capacity=10,
        departure=NOW + timedelta(hours=3),
        now=NOW,
    )
    with pytest.raises(BusinessRuleViolation):
        trip.start(now=NOW)
    trip.start(now=NOW + timedelta(hours=2, minutes=30))
    with pytest.raises(BusinessRuleViolation):
        trip.start(now=NOW + timedelta(hours=3))


def test_trip_rejects_past_departure_and_cancelled_trip_frees_seats() -> None:
    with pytest.raises(BusinessRuleViolation):
        Trip.schedule(
            route_id=uuid4(),
            driver_id=uuid4(),
            vehicle_id=uuid4(),
            capacity=5,
            departure=NOW - timedelta(days=1),
            now=NOW,
        )
    trip = make_trip()
    trip.reserve(uuid4(), None, [])
    trip.cancel("Bus averiado", now=NOW)
    assert trip.occupied_seats == 0
    with pytest.raises(BusinessRuleViolation):
        trip.reserve(uuid4(), None, [])


def test_walk_on_boarding_needs_free_seat() -> None:
    trip = make_trip(capacity=1)
    trip.start(now=NOW)
    trip.board(uuid4(), now=NOW)
    with pytest.raises(BusinessRuleViolation):
        trip.board(uuid4(), now=NOW)


def test_reservation_stop_must_belong_to_route() -> None:
    trip = make_trip()
    with pytest.raises(BusinessRuleViolation):
        trip.reserve(uuid4(), uuid4(), [uuid4()])


def test_national_id_and_plate_validation() -> None:
    assert NationalId(valid_cedula()).value == valid_cedula()
    with pytest.raises(InvalidValue):
        NationalId("1710034060" if valid_cedula()[-1] != "0" else "1710034061")
    with pytest.raises(InvalidValue):
        NationalId("9910034065")
    assert Plate("pba-1234").value == "PBA-1234"
    with pytest.raises(InvalidValue):
        Plate("1234-PBA")


def test_email_is_normalized() -> None:
    assert Email("  Ana.Perez@UCE.edu.ec ").value == "ana.perez@uce.edu.ec"
    with pytest.raises(InvalidValue):
        Email("no-es-correo")


def test_route_needs_two_stops_to_operate() -> None:
    route = Route(name="Norte", origin="Carcelén", destination="UCE")
    assert not route.is_operable
    with pytest.raises(BusinessRuleViolation):
        route.ensure_operable()
    route.define_stops([uuid4(), uuid4()])
    assert route.is_operable


def test_eta_uses_speed_or_fallback() -> None:
    target = GeoPoint(-0.1990, -78.5040)

    def report(speed: float | None) -> PositionReport:
        return PositionReport(
            vehicle_id=uuid4(),
            trip_id=None,
            location=GeoPoint(-0.2085, -78.4995),
            recorded_at=datetime.now(UTC),
            source=PositionSource.DRIVER_APP,
            speed_kmh=speed,
        )

    fast = EtaEstimator().estimate(report(40), target)
    slow = EtaEstimator().estimate(report(None), target)
    assert 0 < fast.seconds < slow.seconds
    assert fast.distance_m > 1000


def test_rider_profile_rules() -> None:
    profile = RiderProfile(user_id=uuid4(), full_name="Ana Pérez")
    route_id = uuid4()
    profile.add_favourite(route_id, "Casa")
    with pytest.raises(AlreadyExists):
        profile.add_favourite(route_id, None)
    custom = profile.add_custom_route("Casa - FICFM", GeoPoint(-0.29, -78.55), GeoPoint(-0.199, -78.504))
    profile.update_custom_route(custom.id, name="Casa - Facultad")
    assert profile.custom_routes[0].name == "Casa - Facultad"
    profile.register_trip_on(route_id, NOW)
    profile.register_trip_on(route_id, NOW + timedelta(days=1))
    assert profile.most_used_routes()[0].trips == 2


def test_geo_point_validation() -> None:
    with pytest.raises(InvalidValue):
        GeoPoint(100, 0)
    assert GeoPoint(0, 0).distance_to(GeoPoint(0, 1)) == pytest.approx(111_195, rel=0.01)
