from itertools import pairwise

import pytest
from fastapi.testclient import TestClient

from scripts.gps_simulator import SimulatorError, distance_m, route_path, simulate, track
from tests.conftest import World, auth, pass_pre_trip_check, schedule_trip

API = "/api/v1"
ROUTE = "Sur - UCE"


def register_gps(client: TestClient, w: World) -> str:
    r = client.post(
        f"{API}/devices",
        headers=auth(w.admin),
        json={"serial_number": "GPS-SIM-001", "kind": "GPS_TRACKER", "vehicle_id": w.vehicle_id},
    )
    assert r.status_code == 201, r.text
    return r.json()["api_key"]


def start_trip(client: TestClient, w: World) -> str:
    trip_id = schedule_trip(client, w, minutes_ahead=10)
    client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    pass_pre_trip_check(client, w.driver, trip_id)
    assert client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver)).status_code == 200
    return trip_id


def test_track_goes_from_the_first_to_the_last_stop_in_even_steps():
    path = route_path(ROUTE)

    fixes = list(track(path, step_m=500))

    assert (fixes[0].latitude, fixes[0].longitude) == path[0]
    assert (fixes[-1].latitude, fixes[-1].longitude) == pytest.approx(path[-1])
    steps = [distance_m((a.latitude, a.longitude), (b.latitude, b.longitude)) for a, b in pairwise(fixes)]
    assert max(steps) <= 500
    assert all(0 <= fix.heading < 360 for fix in fixes)


def test_track_heads_north_when_going_from_south_to_north():
    fixes = list(track([(-0.30, -78.50), (-0.20, -78.50)], step_m=1000))

    assert all(fix.heading == pytest.approx(0) for fix in fixes)


def test_unknown_route_lists_the_available_ones():
    with pytest.raises(SimulatorError, match="Norte - UCE"):
        route_path("Valle - UCE")


def test_simulated_positions_reach_the_live_trip(client: TestClient, world: World):
    key = register_gps(client, world)
    trip_id = start_trip(client, world)

    with client.websocket_connect(f"{API}/tracking/trips/{trip_id}/live?token={world.student}") as ws:
        sent = simulate(client, key, ROUTE, speed_kmh=36, interval_s=10, max_reports=2, sleep=lambda _: None)
        messages = [ws.receive_json() for _ in range(sent)]

    first_stop = route_path(ROUTE)[0]
    assert sent == 2
    assert [m["type"] for m in messages] == ["position", "position"]
    assert all(m["data"]["trip_id"] == trip_id for m in messages)
    assert messages[0]["data"]["location"] == {"latitude": first_stop[0], "longitude": first_stop[1]}
    assert messages[1]["data"]["speed_kmh"] == 36


def test_the_bus_stops_at_the_last_stop(client: TestClient, world: World):
    key = register_gps(client, world)
    reports: list[dict] = []

    sent = simulate(client, key, ROUTE, speed_kmh=160, interval_s=60, sleep=lambda _: None, on_report=reports.append)

    assert sent == len(reports) > 1
    assert reports[-1]["speed_kmh"] == 0
    assert all(report["trip_id"] is None for report in reports)  # el bus no tiene viaje en curso


def test_an_invalid_key_stops_the_simulator(client: TestClient):
    with pytest.raises(SimulatorError, match="clave del GPS"):
        simulate(client, "clave-falsa", ROUTE, max_reports=1, sleep=lambda _: None)
