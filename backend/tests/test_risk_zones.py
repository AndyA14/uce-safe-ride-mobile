"""Pruebas de las zonas de riesgo y de la alerta automática al entrar en una."""

from fastapi.testclient import TestClient

from tests.conftest import World, auth
from tests.test_fleet_alerts import admin_inbox, alerts, start

# Prefijos de la API.
API = "/api/v1"
ZONES = f"{API}/risk-zones"
# Centro de la zona de prueba (cerca de El Ejido, Quito).
CENTER = {"latitude": -0.2085, "longitude": -78.4995}
# Punto dentro del círculo de 300 m (a unos 110 m del centro).
INSIDE = {"latitude": -0.2075, "longitude": -78.4995}
# Punto en el borde: fuera del círculo pero dentro del margen de salida (a unos 320 m).
EDGE = {"latitude": -0.2056, "longitude": -78.4995}
# Punto lejos de la zona (más de 1 km).
FAR = {"latitude": -0.1950, "longitude": -78.4995}


def draw(client: TestClient, w: World, **extra) -> dict:
    """La central dibuja una zona de 300 m de riesgo alto."""
    body = {"name": "Parque El Ejido", "center": CENTER, "radius_m": 300, "level": "HIGH", **extra}
    r = client.post(ZONES, headers=auth(w.admin), json=body)
    assert r.status_code == 201, r.text
    return r.json()


def send(client: TestClient, w: World, trip_id: str, location: dict) -> None:
    """El conductor envía su posición."""
    r = client.post(f"{API}/tracking/trips/{trip_id}/positions", headers=auth(w.driver), json={"location": location})
    assert r.status_code == 201, r.text


def zone_alerts(client: TestClient, w: World, **params) -> list[dict]:
    return alerts(client, w, kind="RISK_ZONE", **params)


def test_entering_a_zone_opens_one_alert_and_notifies(client: TestClient, world: World) -> None:
    zone = draw(client, world, description="Asaltos frecuentes en la noche")
    assert zone["level_label"] == "Riesgo alto"
    trip_id = start(client, world)

    send(client, world, trip_id, FAR)
    assert zone_alerts(client, world) == []

    send(client, world, trip_id, INSIDE)
    send(client, world, trip_id, INSIDE)
    opened = zone_alerts(client, world, status="OPEN")
    assert len(opened) == 1
    assert opened[0]["zone_id"] == zone["id"]
    assert opened[0]["value"] == 3
    assert opened[0]["title"].endswith("· en zona de riesgo")
    notices = [n for n in admin_inbox(client, world) if n["title"] == "Bus en zona de riesgo"]
    assert len(notices) == 1
    assert "«Parque El Ejido»" in notices[0]["body"]
    assert "riesgo alto" in notices[0]["body"]


def test_alert_closes_only_after_leaving_with_margin(client: TestClient, world: World) -> None:
    draw(client, world)
    trip_id = start(client, world)
    send(client, world, trip_id, INSIDE)
    # En el borde (fuera del círculo, pero sin pasar el margen) la alerta sigue abierta.
    send(client, world, trip_id, EDGE)
    assert len(zone_alerts(client, world, status="OPEN")) == 1
    send(client, world, trip_id, FAR)
    assert zone_alerts(client, world, status="OPEN") == []
    resolved = zone_alerts(client, world, status="RESOLVED")
    assert resolved[0]["resolved_automatically"] is True


def test_overlapping_zones_keep_the_highest_level(client: TestClient, world: World) -> None:
    # Se llama "Avenida…" para que salga primera en la lista (orden por nombre).
    low = draw(client, world, name="Avenida amplia", radius_m=2000, level="LOW")
    high = draw(client, world, name="Parque El Ejido")
    trip_id = start(client, world)
    # Primero solo en la zona amplia (riesgo bajo), luego también en la alta.
    send(client, world, trip_id, FAR)
    first = zone_alerts(client, world, status="OPEN")
    assert (first[0]["zone_id"], first[0]["value"]) == (low["id"], 1)
    send(client, world, trip_id, INSIDE)
    now = zone_alerts(client, world, status="OPEN")
    assert len(now) == 1
    assert (now[0]["zone_id"], now[0]["value"]) == (high["id"], 3)


def test_inactive_zones_do_not_alert(client: TestClient, world: World) -> None:
    zone = draw(client, world)
    off = client.put(f"{ZONES}/{zone['id']}/status", headers=auth(world.admin), json={"active": False})
    assert off.json()["active"] is False
    again = client.put(f"{ZONES}/{zone['id']}/status", headers=auth(world.admin), json={"active": False})
    assert again.status_code == 409
    trip_id = start(client, world)
    send(client, world, trip_id, INSIDE)
    assert zone_alerts(client, world) == []
    assert client.get(ZONES, headers=auth(world.admin)).json() == []
    assert len(client.get(ZONES, headers=auth(world.admin), params={"include_inactive": True}).json()) == 1


def test_edit_validation_and_permissions(client: TestClient, world: World) -> None:
    zone = draw(client, world)
    path = f"{ZONES}/{zone['id']}"
    edited = client.patch(path, headers=auth(world.admin), json={"radius_m": 500, "level": "MEDIUM"})
    assert (edited.json()["radius_m"], edited.json()["level_label"]) == (500, "Riesgo medio")
    assert client.patch(path, headers=auth(world.admin), json={"radius_m": 10}).status_code == 422
    assert client.patch(path, headers=auth(world.admin), json={"name": "   "}).status_code == 422
    # El conductor ve las zonas en su mapa, pero no las edita; el estudiante no las ve.
    assert client.get(ZONES, headers=auth(world.driver)).status_code == 200
    assert client.patch(path, headers=auth(world.driver), json={"level": "LOW"}).status_code == 403
    assert client.get(ZONES, headers=auth(world.student)).status_code == 403
    missing = client.get(f"{ZONES}/00000000-0000-0000-0000-000000000001", headers=auth(world.admin))
    assert missing.status_code == 404
