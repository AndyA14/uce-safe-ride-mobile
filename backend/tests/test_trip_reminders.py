"""Pruebas de los recordatorios de viaje y del aviso para calificar el viaje."""

from datetime import datetime, time
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.contexts.riders.application.reminders import ReminderSweep
from app.contexts.riders.domain.reminders import Direction, TripReminder
from app.contexts.riders.infrastructure.repository import SqlAlchemyTripReminderRepository
from app.shared.domain.errors import InvalidValue
from app.shared.domain.time import LOCAL_TZ
from app.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork
from tests.conftest import World, auth, pass_pre_trip_check, register_student, schedule_trip

# Prefijo de la API.
API = "/api/v1"
# Lunes 21 y sábado 26 de diciembre de 2026, hora de Ecuador.
MONDAY = datetime(2026, 12, 21, tzinfo=LOCAL_TZ)
SATURDAY = datetime(2026, 12, 26, tzinfo=LOCAL_TZ)


def at(day: datetime, hour: int, minute: int) -> datetime:
    return day.replace(hour=hour, minute=minute)


def reminder(**data) -> TripReminder:
    base = {"owner_id": uuid4(), "route_id": uuid4(), "stop_id": uuid4(), "direction": Direction.TO_UCE}
    return TripReminder(**{**base, "at": time(7, 25), **data})


def create(client: TestClient, w: World, **data):
    body = {"route_id": w.route_id, "stop_id": w.stop_ids[1], "direction": "TO_UCE", "at": "07:25", **data}
    return client.post(f"{API}/riders/me/reminders", headers=auth(w.student), json=body)


def sweep(client: TestClient, now: datetime) -> int:
    """Ejecuta la revisión de cada minuto como si fuera ``now``."""
    session = client.app.state.database.session_factory()
    try:
        repo = SqlAlchemyTripReminderRepository(session)
        return ReminderSweep(repo, SqlAlchemyUnitOfWork(session, client.app.state.event_bus)).run(now)
    finally:
        session.close()


def inbox(client: TestClient, token: str, kind: str) -> list[dict]:
    items = client.get(f"{API}/notifications/me", headers=auth(token)).json()["items"]
    return [item for item in items if item["kind"] == kind]


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


def test_weekly_reminder_window() -> None:
    r = reminder()
    # Aviso 10 minutos antes: de 07:15 hasta que pasa el bus (07:25).
    assert not r.is_due(at(MONDAY, 7, 14))
    assert r.is_due(at(MONDAY, 7, 15))
    assert r.is_due(at(MONDAY, 7, 24))
    assert not r.is_due(at(MONDAY, 7, 25))
    # Lunes a viernes por defecto: el sábado no avisa.
    assert not r.is_due(at(SATURDAY, 7, 20))


def test_reminder_sent_once_per_day_and_one_off_turns_off() -> None:
    weekly = reminder()
    weekly.mark_sent(at(MONDAY, 7, 15))
    assert not weekly.is_due(at(MONDAY, 7, 16))
    assert weekly.active
    once = reminder(repeat_weekly=False)
    # De una sola vez: avisa también en fin de semana y después se apaga.
    assert once.is_due(at(SATURDAY, 7, 20))
    once.mark_sent(at(SATURDAY, 7, 20))
    assert not once.active


def test_reminder_validation() -> None:
    with pytest.raises(InvalidValue):
        reminder(lead_minutes=2)
    with pytest.raises(InvalidValue):
        reminder(weekdays=frozenset())
    with pytest.raises(InvalidValue):
        reminder(weekdays=frozenset({7}))


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------


def test_reminder_crud(client: TestClient, world: World) -> None:
    r = create(client, world)
    assert r.status_code == 201, r.text
    body = r.json()
    assert (body["at"], body["weekdays"], body["lead_minutes"]) == ("07:25", [0, 1, 2, 3, 4], 10)
    assert body["summary"] == "Lunes a viernes · aviso 10 min antes"
    assert body["stop_name"]

    url = f"{API}/riders/me/reminders/{body['id']}"
    r = client.patch(url, headers=auth(world.student), json={"weekdays": [0, 2], "lead_minutes": 15, "at": "18:05"})
    assert r.status_code == 200, r.text
    assert r.json()["summary"] == "Lunes, miércoles · aviso 15 min antes"
    assert r.json()["at"] == "18:05"

    other, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    assert client.get(f"{API}/riders/me/reminders", headers=auth(other)).json() == []
    assert client.delete(url, headers=auth(other)).status_code == 404
    assert client.delete(url, headers=auth(world.student)).status_code == 204


def test_stop_must_belong_to_route(client: TestClient, world: World) -> None:
    assert create(client, world, stop_id=str(uuid4())).status_code == 422
    assert create(client, world, lead_minutes=90).status_code == 422
    assert create(client, world).status_code == 201
    assert client.post(f"{API}/riders/me/reminders", headers=auth(world.driver), json={}).status_code == 403


def test_sweep_sends_reminder_notification(client: TestClient, world: World) -> None:
    create(client, world)
    assert sweep(client, at(MONDAY, 7, 10)) == 0
    assert sweep(client, at(MONDAY, 7, 16)) == 1
    # El siguiente minuto no se repite.
    assert sweep(client, at(MONDAY, 7, 17)) == 0
    notices = inbox(client, world.student, "TRIP_REMINDER")
    assert len(notices) == 1
    assert notices[0]["title"] == "Tu bus sale pronto"
    assert "a las 07:25 (rumbo a la UCE)" in notices[0]["body"]


def test_turned_off_reminder_is_not_sent(client: TestClient, world: World) -> None:
    reminder_id = create(client, world).json()["id"]
    url = f"{API}/riders/me/reminders/{reminder_id}"
    assert client.patch(url, headers=auth(world.student), json={"active": False}).json()["active"] is False
    assert sweep(client, at(MONDAY, 7, 16)) == 0


# ---------------------------------------------------------------------------
# Aviso para calificar
# ---------------------------------------------------------------------------


def test_riders_are_invited_to_rate_after_trip(client: TestClient, world: World) -> None:
    other, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    for token in (world.student, other):
        client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(token), json={})
    client.put(f"{API}/drivers/me/availability", headers=auth(world.driver), json={"online": True})
    pass_pre_trip_check(client, world.driver, trip_id)
    assert client.post(f"{API}/trips/{trip_id}/start", headers=auth(world.driver)).status_code == 200
    # Solo Ana sube; Luis no aborda.
    assert client.post(f"{API}/trips/{trip_id}/board", headers=auth(world.student)).status_code == 200
    assert client.post(f"{API}/trips/{trip_id}/complete", headers=auth(world.driver)).status_code == 200

    invite = inbox(client, world.student, "RATE_TRIP")
    assert [(n["title"], n["data"]["trip_id"]) for n in invite] == [("¿Cómo estuvo tu viaje?", trip_id)]
    assert inbox(client, other, "RATE_TRIP") == []
