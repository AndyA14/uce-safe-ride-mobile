"""Pruebas de los horarios semanales y las suscripciones con reserva automática."""

from datetime import timedelta

from fastapi.testclient import TestClient

from app.background_jobs import run_schedules_once
from app.shared.domain.time import LOCAL_TZ, utc_now
from tests.conftest import World, auth, register_student

# Prefijo de la API y de los horarios.
API = "/api/v1"
SCHEDULES = f"{API}/schedules"


def soon(minutes: int = 60):
    """Fecha y hora local dentro de ``minutes`` minutos."""
    return utc_now().astimezone(LOCAL_TZ) + timedelta(minutes=minutes)


def create_schedule(client: TestClient, w: World, minutes: int = 60, **extra) -> dict:
    """Horario que sale el día y a la hora de dentro de ``minutes`` minutos."""
    when = soon(minutes)
    body = {
        "route_id": w.route_id,
        "driver_id": w.driver_id,
        "vehicle_id": w.vehicle_id,
        "weekdays": [when.weekday()],
        "departure_time": when.strftime("%H:%M"),
        **extra,
    }
    r = client.post(SCHEDULES, headers=auth(w.admin), json=body)
    assert r.status_code == 201, r.text
    return r.json()


def run_jobs(client: TestClient) -> None:
    """Una vuelta del proceso automático (crear viajes y reservar a los suscritos)."""
    run_schedules_once(client.app.state.database, client.app.state.event_bus)


def my_trips(client: TestClient, token: str) -> list[dict]:
    return client.get(f"{API}/trips/me/student", headers=auth(token)).json()


def test_generate_creates_each_trip_once(client: TestClient, world: World) -> None:
    schedule = create_schedule(client, world)
    assert schedule["days_label"] in {"Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"}
    first = client.post(f"{SCHEDULES}/generate", headers=auth(world.admin)).json()
    assert first == {"created": 1, "skipped": []}
    # Volver a generar no duplica el viaje.
    assert client.post(f"{SCHEDULES}/generate", headers=auth(world.admin)).json() == {"created": 0, "skipped": []}
    trips = client.get(f"{API}/trips", headers=auth(world.admin)).json()
    assert len(trips) == 1


def test_clash_with_another_trip_is_reported(client: TestClient, world: World) -> None:
    create_schedule(client, world)
    # Otro horario del mismo conductor y bus diez minutos después choca con el primero.
    create_schedule(client, world, minutes=70)
    result = client.post(f"{SCHEDULES}/generate", headers=auth(world.admin)).json()
    assert result["created"] == 1
    assert len(result["skipped"]) == 1
    assert "cerca de esa hora" in result["skipped"][0]["reason"]


def test_subscribers_get_their_seat_two_hours_before(client: TestClient, world: World) -> None:
    schedule = create_schedule(client, world)
    r = client.put(
        f"{SCHEDULES}/{schedule['id']}/subscription", headers=auth(world.student), json={"stop_id": world.stop_ids[1]}
    )
    assert r.status_code == 200, r.text
    assert r.json()["schedule"]["subscribers"] == 1

    run_jobs(client)
    trips = my_trips(client, world.student)
    assert len(trips) == 1
    inbox = client.get(f"{API}/notifications/me", headers=auth(world.student)).json()["items"]
    assert inbox[0]["kind"] == "SEAT_RESERVED"

    # Una segunda vuelta no intenta reservar de nuevo ni manda avisos repetidos.
    run_jobs(client)
    again = client.get(f"{API}/notifications/me", headers=auth(world.student)).json()["items"]
    assert len(again) == len(inbox)


def test_trips_far_ahead_are_not_reserved_yet(client: TestClient, world: World) -> None:
    schedule = create_schedule(client, world, minutes=180)
    client.put(f"{SCHEDULES}/{schedule['id']}/subscription", headers=auth(world.student), json={})
    run_jobs(client)
    # El viaje ya existe, pero falta más de 2 horas: todavía no se reserva.
    assert len(client.get(f"{API}/trips", headers=auth(world.admin)).json()) == 1
    assert my_trips(client, world.student) == []


def test_failed_auto_reservation_tells_the_student_why(client: TestClient, world: World) -> None:
    schedule = create_schedule(client, world, capacity=1)
    other, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    client.post(f"{SCHEDULES}/generate", headers=auth(world.admin))
    trip_id = client.get(f"{API}/trips", headers=auth(world.admin)).json()[0]["id"]
    # Otra persona toma el único asiento antes de la reserva automática.
    assert client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(other), json={}).status_code == 201
    client.put(f"{SCHEDULES}/{schedule['id']}/subscription", headers=auth(world.student), json={})

    run_jobs(client)
    notice = client.get(f"{API}/notifications/me", headers=auth(world.student)).json()["items"][0]
    assert notice["kind"] == "AUTO_RESERVE_FAILED"
    assert notice["data"]["trip_id"] == trip_id
    # La siguiente vuelta no vuelve a intentarlo ni repite el aviso.
    run_jobs(client)
    inbox = client.get(f"{API}/notifications/me", headers=auth(world.student)).json()["items"]
    assert [n["kind"] for n in inbox].count("AUTO_RESERVE_FAILED") == 1


def test_subscription_management(client: TestClient, world: World) -> None:
    schedule = create_schedule(client, world)
    path = f"{SCHEDULES}/{schedule['id']}/subscription"
    # La parada tiene que ser de la ruta del horario.
    bad = client.put(path, headers=auth(world.student), json={"stop_id": "00000000-0000-0000-0000-000000000001"})
    assert bad.status_code == 409
    client.put(path, headers=auth(world.student), json={})
    mine = client.get(f"{SCHEDULES}/me", headers=auth(world.student)).json()
    assert [m["schedule"]["id"] for m in mine] == [schedule["id"]]

    assert client.delete(path, headers=auth(world.student)).status_code == 204
    assert client.get(f"{SCHEDULES}/me", headers=auth(world.student)).json() == []
    run_jobs(client)
    assert my_trips(client, world.student) == []

    # Un horario desactivado no crea viajes ni acepta suscripciones.
    off = client.post(f"{SCHEDULES}/{schedule['id']}/deactivate", headers=auth(world.admin))
    assert off.json()["active"] is False
    assert client.put(path, headers=auth(world.student), json={}).status_code == 409
    assert client.get(SCHEDULES, headers=auth(world.student)).json() == []
    assert len(client.get(SCHEDULES, headers=auth(world.admin), params={"include_inactive": True}).json()) == 1


def test_validation_and_permissions(client: TestClient, world: World) -> None:
    body = {
        "route_id": world.route_id,
        "driver_id": world.driver_id,
        "vehicle_id": world.vehicle_id,
        "weekdays": [7],
        "departure_time": "06:40",
    }
    assert client.post(SCHEDULES, headers=auth(world.admin), json=body).status_code == 422
    body["weekdays"] = [0]
    assert client.post(SCHEDULES, headers=auth(world.student), json=body).status_code == 403
    assert client.post(f"{SCHEDULES}/generate", headers=auth(world.student)).status_code == 403
    # La capacidad no puede superar la del bus.
    body["capacity"] = 999
    assert client.post(SCHEDULES, headers=auth(world.admin), json=body).status_code == 422
