from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import update

from app.contexts.trips.infrastructure.orm import TripRecord
from tests.conftest import World, auth, schedule_trip

API = "/api/v1"


def move_departure(client: TestClient, trip_id: str, departure: datetime) -> None:
    """Simula el paso del tiempo: el dominio no permite programar viajes en el pasado."""
    with client.app.state.database.session_factory() as session:
        session.execute(update(TripRecord).where(TripRecord.id == UUID(trip_id)).values(scheduled_departure=departure))
        session.commit()


def test_reservation_on_stale_trip_does_not_block_a_new_one(client: TestClient, world: World) -> None:
    w = world
    stale_trip = schedule_trip(client, w)
    r = client.post(f"{API}/trips/{stale_trip}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 201, r.text

    # El viaje nunca se inició ni se canceló y su salida fue hace 4 horas.
    move_departure(client, stale_trip, datetime.now(UTC) - timedelta(hours=4))

    new_trip = schedule_trip(client, w, minutes_ahead=60)
    r = client.post(f"{API}/trips/{new_trip}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 201, r.text


def test_reservation_on_recently_delayed_trip_still_blocks(client: TestClient, world: World) -> None:
    w = world
    delayed_trip = schedule_trip(client, w)
    client.post(f"{API}/trips/{delayed_trip}/reservations", headers=auth(w.student), json={})

    # Salida hace 1 hora: el viaje sigue vigente (puede ir con retraso).
    move_departure(client, delayed_trip, datetime.now(UTC) - timedelta(hours=1))

    new_trip = schedule_trip(client, w, minutes_ahead=60)
    r = client.post(f"{API}/trips/{new_trip}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 409, r.text
