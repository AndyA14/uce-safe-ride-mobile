"""Pruebas del resumen del día del conductor."""

from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.contexts.reports.domain.driver_day import (
    DriverDaySummary,
    DriverTrip,
    day_label,
    timing_label,
    traveled_meters,
)
from app.contexts.reports.domain.model import LOCAL_TZ
from app.shared.domain.geo import GeoPoint
from tests.conftest import World, auth, create_driver, pass_pre_trip_check, schedule_trip, valid_cedula

# Prefijo de la API.
API = "/api/v1"
# Dos puntos de la Av. 10 de Agosto separados unos 1,1 km.
POINT_A = {"latitude": -0.2000, "longitude": -78.4950}
POINT_B = {"latitude": -0.2100, "longitude": -78.4950}


def trip(status: str = "COMPLETED", hour: int = 6, **data) -> DriverTrip:
    departure = datetime(2026, 12, 7, hour, 30, tzinfo=LOCAL_TZ).astimezone(UTC)
    base = {
        "trip_id": uuid4(),
        "route_name": "Ruta Norte",
        "status": status,
        "scheduled_departure": departure,
        "started_at": departure + timedelta(minutes=2),
        "ended_at": departure + timedelta(minutes=25) if status == "COMPLETED" else None,
        "passengers": 20,
        "distance_m": 12_000,
    }
    return DriverTrip(**{**base, **data})


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


def test_distance_ignores_gps_jumps() -> None:
    a, b = GeoPoint(-0.2000, -78.4950), GeoPoint(-0.2100, -78.4950)
    far = GeoPoint(-0.3000, -78.4950)
    assert round(traveled_meters([a, b])) == 1112
    # El salto a 10 km de distancia es un error del GPS y no suma.
    assert round(traveled_meters([a, b, far])) == 1112
    assert traveled_meters([a]) == 0


def test_summary_totals_and_shift() -> None:
    summary = DriverDaySummary(
        driver_name="Carlos Andrade",
        day=date(2026, 12, 7),
        trips=[trip(), trip(hour=12, passengers=21)],
        incidents=0,
    )
    assert (summary.passengers, summary.distance_km, summary.shift_name) == (41, 24.0, "mañana")
    assert summary.finished
    assert summary.shift_end == trip(hour=12).ended_at
    assert day_label(date(2026, 12, 7)) == "Lunes 7 de diciembre"


def test_shift_still_open_while_a_trip_is_pending() -> None:
    summary = DriverDaySummary(
        driver_name="Carlos",
        day=date(2026, 12, 7),
        trips=[trip(hour=14), trip("SCHEDULED", hour=17)],
        incidents=0,
    )
    assert not summary.finished
    assert summary.shift_end is None
    assert summary.shift_name == "tarde"
    # Los programados no cuentan como pasajeros llevados.
    assert summary.passengers == 20


def test_timing_label() -> None:
    assert [timing_label(d) for d in (0, 3, -2, None)] == ["a tiempo", "3 min tarde", "2 min antes", None]


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------


@pytest.fixture
def not_near_midnight() -> None:
    """Los viajes se programan a 10 minutos; cerca de la medianoche caerían en otro día."""
    now = datetime.now(LOCAL_TZ)
    if now.hour == 23 and now.minute >= 40:
        pytest.skip("Muy cerca de la medianoche en Ecuador")


@pytest.mark.usefixtures("not_near_midnight")
def test_driver_day_summary_after_a_trip(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(world.student), json={})
    client.put(f"{API}/drivers/me/availability", headers=auth(world.driver), json={"online": True})
    pass_pre_trip_check(client, world.driver, trip_id)
    assert client.post(f"{API}/trips/{trip_id}/start", headers=auth(world.driver)).status_code == 200
    for point in (POINT_A, POINT_B):
        r = client.post(
            f"{API}/tracking/trips/{trip_id}/positions", headers=auth(world.driver), json={"location": point}
        )
        assert r.status_code in (200, 201, 202), r.text
    assert client.post(f"{API}/trips/{trip_id}/board", headers=auth(world.student)).status_code == 200
    r = client.post(f"{API}/safety/incidents", headers=auth(world.student), json={"kind": "SOS"})
    assert r.status_code == 201, r.text

    during = client.get(f"{API}/drivers/me/summary", headers=auth(world.driver)).json()
    assert during["shift_finished"] is False
    assert during["trips"][0]["detail"] == "En curso"

    assert client.post(f"{API}/trips/{trip_id}/complete", headers=auth(world.driver)).status_code == 200
    r = client.get(f"{API}/drivers/me/summary", headers=auth(world.driver))
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["greeting"].startswith("¡Buen trabajo, ")
    assert body["shift_finished"] is True
    assert body["shift_label"].endswith("finalizado")
    assert (body["trips_completed"], body["passengers"], body["incidents"]) == (1, 1, 1)
    assert body["distance_km"] == 1.1
    row = body["trips"][0]
    assert row["trip_id"] == trip_id
    assert row["detail"].startswith("1 pasajero · llegó ")
    assert body["shift_start"] and body["shift_end"]


def test_driver_day_summary_rules(client: TestClient, world: World) -> None:
    url = f"{API}/drivers/me/summary"
    empty = client.get(url, headers=auth(world.driver)).json()
    assert (empty["trips_completed"], empty["shift_label"], empty["trips"]) == (0, None, [])
    tomorrow = (datetime.now(LOCAL_TZ).date() + timedelta(days=1)).isoformat()
    assert client.get(url, params={"day": tomorrow}, headers=auth(world.driver)).status_code == 422
    old = (datetime.now(LOCAL_TZ).date() - timedelta(days=40)).isoformat()
    assert client.get(url, params={"day": old}, headers=auth(world.driver)).status_code == 422
    assert client.get(url, headers=auth(world.student)).status_code == 403


@pytest.mark.usefixtures("not_near_midnight")
def test_driver_only_sees_own_trips(client: TestClient, world: World) -> None:
    schedule_trip(client, world, minutes_ahead=10)
    _, _, other = create_driver(
        client, world.admin, "otro.conductor@uce.edu.ec", valid_cedula("171234567"), "LIC-998877"
    )
    mine = client.get(f"{API}/drivers/me/summary", headers=auth(world.driver)).json()
    assert [t["detail"] for t in mine["trips"]] == ["Programado"]
    assert client.get(f"{API}/drivers/me/summary", headers=auth(other)).json()["trips"] == []
