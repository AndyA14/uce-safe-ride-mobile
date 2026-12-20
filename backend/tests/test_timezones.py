from datetime import UTC, datetime, timedelta, timezone

from fastapi.testclient import TestClient

from tests.conftest import World, auth, pass_pre_trip_check, schedule_trip

API = "/api/v1"
QUITO = timezone(timedelta(hours=-5))
EAST = timezone(timedelta(hours=5))


def parse(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def test_departure_with_offset_keeps_the_same_instant(client: TestClient, world: World) -> None:
    w = world
    departure = (datetime.now(UTC) + timedelta(minutes=45)).astimezone(QUITO).replace(microsecond=0)
    r = client.post(
        f"{API}/trips",
        headers=auth(w.admin),
        json={
            "route_id": w.route_id,
            "driver_id": w.driver_id,
            "vehicle_id": w.vehicle_id,
            "departure": departure.isoformat(),
        },
    )
    assert r.status_code == 201, r.text

    # Se vuelve a leer desde la base de datos, no desde el objeto en memoria.
    stored = client.get(f"{API}/trips/{r.json()['id']}", headers=auth(w.admin))
    assert stored.status_code == 200, stored.text
    assert parse(stored.json()["scheduled_departure"]) == departure


def test_position_with_positive_offset_is_readable(client: TestClient, world: World) -> None:
    w = world
    departure = (datetime.now(UTC) + timedelta(minutes=10)).isoformat()
    trip = client.post(
        f"{API}/trips",
        headers=auth(w.admin),
        json={"route_id": w.route_id, "driver_id": w.driver_id, "vehicle_id": w.vehicle_id, "departure": departure},
    )
    assert trip.status_code == 201, trip.text
    trip_id = trip.json()["id"]
    client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    pass_pre_trip_check(client, w.driver, trip_id)
    assert client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver)).status_code == 200

    recorded_at = datetime.now(UTC).astimezone(EAST).replace(microsecond=0)
    r = client.post(
        f"{API}/tracking/trips/{trip_id}/positions",
        headers=auth(w.driver),
        json={"location": {"latitude": -0.25, "longitude": -78.52}, "recorded_at": recorded_at.isoformat()},
    )
    assert r.status_code == 201, r.text

    latest = client.get(f"{API}/tracking/trips/{trip_id}/position", headers=auth(w.student))
    assert latest.status_code == 200, latest.text
    assert parse(latest.json()["recorded_at"]) == recorded_at


def test_trip_search_accepts_a_window_in_local_time(client: TestClient, world: World) -> None:
    w = world
    departure = (datetime.now(UTC) + timedelta(hours=2)).replace(second=0, microsecond=0)
    trip_id = schedule_trip(client, w, departure=departure)

    for zone in (UTC, QUITO):
        window = {
            "departure_from": (departure - timedelta(minutes=1)).astimezone(zone).isoformat(),
            "departure_to": (departure + timedelta(minutes=1)).astimezone(zone).isoformat(),
        }
        r = client.get(f"{API}/trips", headers=auth(w.admin), params=window)
        assert r.status_code == 200, r.text
        assert [t["id"] for t in r.json()] == [trip_id], zone
