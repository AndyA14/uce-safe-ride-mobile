"""Una sola reserva activa por estudiante, garantizada también por la base (USR-34)."""

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.contexts.trips.infrastructure.orm import ReservationRecord
from app.contexts.trips.infrastructure.repository import SqlAlchemyTripRepository
from tests.conftest import World, auth, schedule_trip
from tests.test_stale_reservations import move_departure

API = "/api/v1"


def reservation_status(client: TestClient, trip_id: str, student_id: str) -> str:
    with client.app.state.database.session_factory() as session:
        return session.scalar(
            select(ReservationRecord.status).where(
                ReservationRecord.trip_id == UUID(trip_id),
                ReservationRecord.student_id == UUID(student_id),
            )
        )


def test_database_rejects_a_second_active_reservation(client: TestClient, world: World) -> None:
    w = world
    first_trip, second_trip = schedule_trip(client, w), schedule_trip(client, w, minutes_ahead=120)
    r = client.post(f"{API}/trips/{first_trip}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 201, r.text

    with client.app.state.database.session_factory() as session:
        session.add(
            ReservationRecord(
                id=uuid4(),
                trip_id=UUID(second_trip),
                student_id=UUID(w.student_id),
                status="RESERVED",
                reserved_at=datetime.now(UTC),
            )
        )
        with pytest.raises(IntegrityError):
            session.commit()


def test_simultaneous_reservations_answer_409(
    client: TestClient, world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    w = world
    first_trip, second_trip = schedule_trip(client, w), schedule_trip(client, w, minutes_ahead=120)
    r = client.post(f"{API}/trips/{first_trip}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 201, r.text

    # Simula la carrera: la segunda petición verificó antes de que la primera se confirmara,
    # así que no vio ninguna reserva activa. Solo la base puede frenarla.
    monkeypatch.setattr(SqlAlchemyTripRepository, "with_active_reservation_of", lambda *_, **__: None)

    r = client.post(f"{API}/trips/{second_trip}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 409, r.text
    assert r.json()["detail"] == "Ya tienes una reserva activa en otro viaje"
    assert reservation_status(client, second_trip, w.student_id) is None


def test_reserving_again_closes_the_reservation_of_an_expired_trip(client: TestClient, world: World) -> None:
    w = world
    expired_trip = schedule_trip(client, w)
    r = client.post(f"{API}/trips/{expired_trip}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 201, r.text
    move_departure(client, expired_trip, datetime.now(UTC) - timedelta(hours=4))

    new_trip = schedule_trip(client, w, minutes_ahead=60)
    r = client.post(f"{API}/trips/{new_trip}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 201, r.text

    assert reservation_status(client, expired_trip, w.student_id) == "NO_SHOW"
    assert reservation_status(client, new_trip, w.student_id) == "RESERVED"
