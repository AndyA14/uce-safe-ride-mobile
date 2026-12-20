from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from tests.conftest import World, auth, create_driver, pass_pre_trip_check, schedule_trip, valid_cedula

API = "/api/v1"


def _trip_with_other_driver(client: TestClient, w: World) -> tuple[str, str]:
    """Viaje en curso con otro conductor y otro vehículo; devuelve (trip_id, token del conductor)."""
    driver_id, _, driver = create_driver(
        client, w.admin, "otro.conductor@uce.edu.ec", valid_cedula("171003407"), "LIC-99999"
    )
    vehicle = client.post(f"{API}/vehicles", headers=auth(w.admin), json={"plate": "PBB-5678", "capacity": 2})
    assert vehicle.status_code == 201, vehicle.text
    r = client.post(
        f"{API}/trips",
        headers=auth(w.admin),
        json={
            "route_id": w.route_id,
            "driver_id": driver_id,
            "vehicle_id": vehicle.json()["id"],
            "departure": (datetime.now(UTC) + timedelta(minutes=10)).isoformat(),
        },
    )
    assert r.status_code == 201, r.text
    trip_id = r.json()["id"]
    client.put(f"{API}/drivers/me/availability", headers=auth(driver), json={"online": True})
    pass_pre_trip_check(client, driver, trip_id)
    r = client.post(f"{API}/trips/{trip_id}/start", headers=auth(driver))
    assert r.status_code == 200, r.text
    return trip_id, driver


def test_driver_cannot_board_student_reserved_on_another_trip(client: TestClient, world: World) -> None:
    w = world
    reserved_trip = schedule_trip(client, w)
    r = client.post(f"{API}/trips/{reserved_trip}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 201, r.text

    other_trip, other_driver = _trip_with_other_driver(client, w)
    r = client.post(f"{API}/trips/{other_trip}/passengers/{w.student_id}/board", headers=auth(other_driver))
    assert r.status_code == 409, r.text
    assert "otro viaje" in r.json()["detail"]

    # El viaje reservado conserva el asiento del estudiante.
    trip = client.get(f"{API}/trips/{reserved_trip}", headers=auth(w.admin)).json()
    assert trip["occupied_seats"] == 1


def test_driver_can_board_student_after_other_reservation_is_cancelled(client: TestClient, world: World) -> None:
    w = world
    reserved_trip = schedule_trip(client, w)
    client.post(f"{API}/trips/{reserved_trip}/reservations", headers=auth(w.student), json={})
    assert client.delete(f"{API}/trips/{reserved_trip}/reservations/me", headers=auth(w.student)).status_code == 204

    other_trip, other_driver = _trip_with_other_driver(client, w)
    r = client.post(f"{API}/trips/{other_trip}/passengers/{w.student_id}/board", headers=auth(other_driver))
    assert r.status_code == 200, r.text
