"""Cierre automático de los viajes programados que nunca iniciaron."""

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from app.contexts.trips.application.expiry import StaleTripSweep
from app.contexts.trips.domain.model import EXPIRED_TRIP_REASON
from app.contexts.trips.infrastructure.repository import SqlAlchemyTripRepository
from app.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork
from tests.conftest import World, auth, pass_pre_trip_check, schedule_trip
from tests.test_stale_reservations import move_departure

API = "/api/v1"


def sweep(client: TestClient, batch_size: int = 100) -> int:
    """Ejecuta una vuelta de la tarea periódica."""
    session = client.app.state.database.session_factory()
    try:
        repo = SqlAlchemyTripRepository(session)
        uow = SqlAlchemyUnitOfWork(session, client.app.state.event_bus)
        return StaleTripSweep(repo, uow, batch_size=batch_size).run()
    finally:
        session.close()


def trip(client: TestClient, w: World, trip_id: str) -> dict:
    response = client.get(f"{API}/trips/{trip_id}", headers=auth(w.student))
    assert response.status_code == 200, response.text
    return response.json()


def reserve(client: TestClient, w: World, trip_id: str) -> None:
    response = client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(w.student), json={})
    assert response.status_code == 201, response.text


def kinds(client: TestClient, token: str) -> list[str]:
    return [n["kind"] for n in client.get(f"{API}/notifications/me", headers=auth(token)).json()["items"]]


def test_a_trip_that_never_started_is_closed_and_frees_its_seats(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world)
    reserve(client, world, trip_id)
    move_departure(client, trip_id, datetime.now(UTC) - timedelta(hours=4))

    assert sweep(client) == 1

    closed = trip(client, world, trip_id)
    assert closed["status"] == "CANCELLED"
    assert closed["cancel_reason"] == EXPIRED_TRIP_REASON
    assert closed["occupied_seats"] == 0
    assert closed["my_reservation"]["status"] == "CANCELLED"
    # Sin avisos: llegarían horas después de la salida.
    assert "TRIP_CANCELLED" not in kinds(client, world.student)
    assert sweep(client) == 0


def test_delayed_running_and_future_trips_are_left_alone(client: TestClient, world: World) -> None:
    running = schedule_trip(client, world, minutes_ahead=10)
    client.put(f"{API}/drivers/me/availability", headers=auth(world.driver), json={"online": True})
    pass_pre_trip_check(client, world.driver, running)
    assert client.post(f"{API}/trips/{running}/start", headers=auth(world.driver)).status_code == 200
    move_departure(client, running, datetime.now(UTC) - timedelta(hours=5))
    delayed = schedule_trip(client, world, minutes_ahead=120)
    move_departure(client, delayed, datetime.now(UTC) - timedelta(hours=1))
    future = schedule_trip(client, world, minutes_ahead=240)

    assert sweep(client) == 0

    assert trip(client, world, running)["status"] == "IN_PROGRESS"
    assert trip(client, world, delayed)["status"] == "SCHEDULED"
    assert trip(client, world, future)["status"] == "SCHEDULED"


def test_many_stale_trips_are_closed_in_batches(client: TestClient, world: World) -> None:
    trip_ids = [schedule_trip(client, world, minutes_ahead=60 * (index + 1)) for index in range(3)]
    for index, trip_id in enumerate(trip_ids):
        move_departure(client, trip_id, datetime.now(UTC) - timedelta(hours=4 + index))

    assert sweep(client, batch_size=2) == 3

    assert {trip(client, world, trip_id)["status"] for trip_id in trip_ids} == {"CANCELLED"}
