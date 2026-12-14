"""Bajar la capacidad de un bus no puede dejar viajes con más pasajeros que asientos (USR-37)."""

from fastapi.testclient import TestClient

from tests.conftest import World, auth, register_student, schedule_trip

API = "/api/v1"


def set_capacity(client: TestClient, w: World, capacity: int):
    return client.patch(f"{API}/vehicles/{w.vehicle_id}", headers=auth(w.admin), json={"capacity": capacity})


def trip_capacity(client: TestClient, w: World, trip_id: str) -> int:
    r = client.get(f"{API}/trips/{trip_id}", headers=auth(w.admin))
    assert r.status_code == 200, r.text
    return r.json()["capacity"]


def test_capacity_below_existing_reservations_is_rejected(client: TestClient, world: World) -> None:
    w = world
    trip = schedule_trip(client, w)
    other_student, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    for token in (w.student, other_student):
        r = client.post(f"{API}/trips/{trip}/reservations", headers=auth(token), json={})
        assert r.status_code == 201, r.text

    r = set_capacity(client, w, 1)
    assert r.status_code == 409, r.text
    assert "2 reservas" in r.json()["detail"]

    # Ni el vehículo ni el viaje cambiaron.
    r = client.get(f"{API}/vehicles/{w.vehicle_id}", headers=auth(w.admin))
    assert r.json()["capacity"] == 2
    assert trip_capacity(client, w, trip) == 2


def test_valid_reduction_is_applied_to_scheduled_trips(client: TestClient, world: World) -> None:
    w = world
    trip = schedule_trip(client, w)
    r = client.post(f"{API}/trips/{trip}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 201, r.text

    r = set_capacity(client, w, 1)
    assert r.status_code == 200, r.text
    assert r.json()["capacity"] == 1
    assert trip_capacity(client, w, trip) == 1

    # El viaje quedó lleno con la nueva capacidad: otro estudiante ya no cabe.
    other_student, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    r = client.post(f"{API}/trips/{trip}/reservations", headers=auth(other_student), json={})
    assert r.status_code == 409, r.text
