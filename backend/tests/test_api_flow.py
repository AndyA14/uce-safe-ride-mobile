import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from tests.conftest import (
    World,
    auth,
    create_driver,
    pass_pre_trip_check,
    register_student,
    schedule_trip,
    valid_cedula,
)

API = "/api/v1"


def test_full_trip_flow_with_live_tracking(client: TestClient, world: World) -> None:
    w = world
    trip_id = schedule_trip(client, w)

    # El conductor recibe el aviso del viaje asignado.
    inbox = client.get(f"{API}/notifications/me", headers=auth(w.driver)).json()
    assert inbox["unread"] == 1 and inbox["items"][0]["kind"] == "TRIP_ASSIGNED"

    # El estudiante ve el viaje y reserva en una parada de la ruta.
    upcoming = client.get(f"{API}/trips/upcoming", headers=auth(w.student)).json()
    assert [t["id"] for t in upcoming] == [trip_id]
    r = client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(w.student), json={"stop_id": w.stop_ids[1]})
    assert r.status_code == 201, r.text
    detail = client.get(f"{API}/trips/{trip_id}", headers=auth(w.student)).json()
    assert detail["my_reservation"]["status"] == "RESERVED"

    # El conductor se conecta e inicia el viaje.
    assert (
        client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True}).status_code == 200
    )
    with client.websocket_connect(f"{API}/tracking/trips/{trip_id}/live?token={w.student}") as ws:
        pass_pre_trip_check(client, w.driver, trip_id)
        r = client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver))
        assert r.status_code == 200, r.text
        status_message = ws.receive_json()
        assert status_message["type"] == "trip_status"
        assert status_message["data"]["trip_id"] == trip_id
        assert status_message["data"]["status"] == "IN_PROGRESS"

        r = client.post(
            f"{API}/tracking/trips/{trip_id}/positions",
            headers=auth(w.driver),
            json={"location": {"latitude": -0.25, "longitude": -78.52}, "speed_kmh": 30},
        )
        assert r.status_code == 201, r.text
        message = ws.receive_json()
        assert message["type"] == "position"
        assert message["data"]["location"] == {"latitude": -0.25, "longitude": -78.52}
        assert message["data"]["trip_id"] == trip_id

    # Aviso de inicio para el estudiante que esperaba.
    kinds = [n["kind"] for n in client.get(f"{API}/notifications/me", headers=auth(w.student)).json()["items"]]
    assert "TRIP_STARTED" in kinds and "SEAT_RESERVED" in kinds

    eta = client.get(f"{API}/tracking/trips/{trip_id}/eta", params={"stop_id": w.stop_ids[2]}, headers=auth(w.student))
    assert eta.status_code == 200, eta.text
    assert eta.json()["eta_seconds"] > 0

    # Abordaje, bajada y fin del viaje.
    assert client.post(f"{API}/trips/{trip_id}/board", headers=auth(w.student)).status_code == 200
    assert client.post(f"{API}/trips/{trip_id}/alight", headers=auth(w.student)).status_code == 200
    r = client.post(f"{API}/trips/{trip_id}/complete", headers=auth(w.driver))
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "COMPLETED"

    # El viaje cuenta en las estadísticas del estudiante.
    usage = client.get(f"{API}/riders/me/usage", headers=auth(w.student)).json()
    assert usage[0]["route_id"] == w.route_id and usage[0]["trips"] == 1

    # El conductor y el bus quedan libres.
    me = client.get(f"{API}/drivers/me", headers=auth(w.driver)).json()
    assert me["status"] == "AVAILABLE"
    vehicle = client.get(f"{API}/vehicles/{w.vehicle_id}", headers=auth(w.admin)).json()
    assert vehicle["status"] == "AVAILABLE"


def test_self_registration_is_always_student_and_institutional(client: TestClient) -> None:
    r = client.post(
        f"{API}/auth/register",
        json={"email": "intruso@uce.edu.ec", "full_name": "Intruso", "password": "Clave12345", "role": "ADMIN"},
    )
    assert r.status_code == 201
    assert r.json()["role"] == "STUDENT"
    r = client.post(
        f"{API}/auth/register",
        json={"email": "alguien@gmail.com", "full_name": "Externo", "password": "Clave12345"},
    )
    assert r.status_code == 409 and r.json()["error"] == "business_rule_violation"
    r = client.post(
        f"{API}/auth/register",
        json={"email": "intruso@uce.edu.ec", "full_name": "Otra vez", "password": "Clave12345"},
    )
    assert r.status_code == 409


def test_permissions_between_roles(client: TestClient, world: World) -> None:
    w = world
    trip_id = schedule_trip(client, w)
    assert client.get(f"{API}/users", headers=auth(w.student)).status_code == 403
    assert client.post(f"{API}/stops", headers=auth(w.driver), json={}).status_code in (403, 422)
    assert client.get(f"{API}/trips/upcoming").status_code == 401

    _, _, other_driver = create_driver(
        client, w.admin, "otro.conductor@uce.edu.ec", valid_cedula("171003407"), "LIC-99999"
    )
    client.put(f"{API}/drivers/me/availability", headers=auth(other_driver), json={"online": True})
    r = client.post(f"{API}/trips/{trip_id}/start", headers=auth(other_driver))
    assert r.status_code == 403
    assert client.get(f"{API}/trips/{trip_id}", headers=auth(other_driver)).status_code == 403

    _, other_id = register_student(client, "luis@uce.edu.ec", "Luis Mora")
    client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    pass_pre_trip_check(client, w.driver, trip_id)
    client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver))
    r = client.post(f"{API}/trips/{trip_id}/passengers/{other_id}/board", headers=auth(w.student))
    assert r.status_code == 403
    r = client.post(f"{API}/trips/{trip_id}/passengers/{other_id}/board", headers=auth(w.driver))
    assert r.status_code == 200, r.text


def test_deactivated_account_token_is_rejected(client: TestClient, world: World) -> None:
    w = world
    trip_id = schedule_trip(client, w)
    assert client.get(f"{API}/auth/me", headers=auth(w.student)).status_code == 200

    r = client.patch(f"{API}/users/{w.student_id}/status", headers=auth(w.admin), json={"is_active": False})
    assert r.status_code == 200, r.text

    # El token emitido antes de la desactivación deja de servir.
    assert client.get(f"{API}/auth/me", headers=auth(w.student)).status_code == 401
    r = client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 401
    with pytest.raises(WebSocketDisconnect) as closed:
        with client.websocket_connect(f"{API}/tracking/trips/{trip_id}/live?token={w.student}"):
            pass
    assert closed.value.code == 1008

    # Al reactivarla, el mismo token vuelve a funcionar.
    client.patch(f"{API}/users/{w.student_id}/status", headers=auth(w.admin), json={"is_active": True})
    assert client.get(f"{API}/auth/me", headers=auth(w.student)).status_code == 200


def test_capacity_and_single_active_reservation(client: TestClient, world: World) -> None:
    w = world
    trip_id = schedule_trip(client, w)
    second_trip = schedule_trip(client, w, minutes_ahead=180)  # capacidad del bus: 2
    luis, _ = register_student(client, "luis@uce.edu.ec", "Luis Mora")
    sara, _ = register_student(client, "sara@uce.edu.ec", "Sara Ruiz")

    assert client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(w.student), json={}).status_code == 201
    assert client.post(f"{API}/trips/{second_trip}/reservations", headers=auth(w.student), json={}).status_code == 409
    assert client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(luis), json={}).status_code == 201
    full = client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(sara), json={})
    assert full.status_code == 409 and "lleno" in full.json()["detail"]

    assert client.delete(f"{API}/trips/{trip_id}/reservations/me", headers=auth(luis)).status_code == 204
    assert client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(sara), json={}).status_code == 201


def test_driver_cannot_get_overlapping_trips(client: TestClient, world: World) -> None:
    schedule_trip(client, world, minutes_ahead=60)
    from datetime import UTC, datetime, timedelta

    r = client.post(
        f"{API}/trips",
        headers=auth(world.admin),
        json={
            "route_id": world.route_id,
            "driver_id": world.driver_id,
            "vehicle_id": world.vehicle_id,
            "departure": (datetime.now(UTC) + timedelta(minutes=80)).isoformat(),
        },
    )
    assert r.status_code == 409


def test_cancelled_trip_notifies_students(client: TestClient, world: World) -> None:
    w = world
    trip_id = schedule_trip(client, w)
    client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(w.student), json={})
    r = client.post(f"{API}/trips/{trip_id}/cancel", headers=auth(w.admin), json={"reason": "Bus averiado"})
    assert r.status_code == 200, r.text
    inbox = client.get(f"{API}/notifications/me", params={"unread_only": True}, headers=auth(w.student)).json()
    cancelled = [n for n in inbox["items"] if n["kind"] == "TRIP_CANCELLED"]
    assert cancelled and "Bus averiado" in cancelled[0]["body"]

    marked = client.post(f"{API}/notifications/me/read-all", headers=auth(w.student)).json()
    assert marked["updated"] == inbox["unread"]
    assert client.get(f"{API}/notifications/me", headers=auth(w.student)).json()["unread"] == 0


def test_rider_profile_favourites_and_custom_routes(client: TestClient, world: World) -> None:
    w = world
    profile = client.get(f"{API}/riders/me", headers=auth(w.student)).json()
    assert profile["full_name"] == "Ana Pérez" and profile["favourites"] == []

    r = client.post(
        f"{API}/riders/me/favourites", headers=auth(w.student), json={"route_id": w.route_id, "alias": "Ida"}
    )
    assert r.status_code == 201
    assert (
        client.post(f"{API}/riders/me/favourites", headers=auth(w.student), json={"route_id": w.route_id}).status_code
        == 409
    )

    r = client.post(
        f"{API}/riders/me/custom-routes",
        headers=auth(w.student),
        json={
            "name": "Casa - Facultad",
            "origin": {"latitude": -0.2985, "longitude": -78.5562},
            "destination": {"latitude": -0.1990, "longitude": -78.5040},
        },
    )
    assert r.status_code == 201, r.text
    custom_id = r.json()["id"]
    assert r.json()["distance_km"] > 10
    r = client.patch(
        f"{API}/riders/me/custom-routes/{custom_id}", headers=auth(w.student), json={"name": "Casa - FICFM"}
    )
    assert r.json()["name"] == "Casa - FICFM"
    r = client.patch(f"{API}/riders/me", headers=auth(w.student), json={"phone": "0991234567"})
    assert r.json()["phone"] == "0991234567"

    profile = client.get(f"{API}/riders/me", headers=auth(w.student)).json()
    assert len(profile["favourites"]) == 1 and profile["custom_routes"][0]["name"] == "Casa - FICFM"

    assert client.delete(f"{API}/riders/me/favourites/{w.route_id}", headers=auth(w.student)).status_code == 204
    assert client.delete(f"{API}/riders/me/custom-routes/{custom_id}", headers=auth(w.student)).status_code == 204
    assert client.get(f"{API}/riders/me", headers=auth(w.driver)).status_code == 403


def test_iot_device_reports_location_for_running_trip(client: TestClient, world: World) -> None:
    w = world
    r = client.post(
        f"{API}/devices",
        headers=auth(w.admin),
        json={"serial_number": "GPS-0001", "kind": "GPS_TRACKER", "vehicle_id": w.vehicle_id},
    )
    assert r.status_code == 201, r.text
    api_key = r.json()["api_key"]

    trip_id = schedule_trip(client, w)
    client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    pass_pre_trip_check(client, w.driver, trip_id)
    client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver))

    payload = {"location": {"latitude": -0.23, "longitude": -78.51}, "speed_kmh": 25}
    assert (
        client.post(
            f"{API}/devices/telemetry/location", headers={"X-Device-Key": "clave-falsa"}, json=payload
        ).status_code
        == 401
    )
    r = client.post(f"{API}/devices/telemetry/location", headers={"X-Device-Key": api_key}, json=payload)
    assert r.status_code == 201, r.text
    assert r.json()["trip_id"] == trip_id and r.json()["source"] == "DEVICE"

    position = client.get(f"{API}/tracking/trips/{trip_id}/position", headers=auth(w.student)).json()
    assert position["location"] == {"latitude": -0.23, "longitude": -78.51}
