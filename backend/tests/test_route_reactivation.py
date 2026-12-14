"""Una ruta no se reactiva si alguna de sus paradas se desactivó mientras estaba inactiva (USR-36)."""

from fastapi.testclient import TestClient

from tests.conftest import World, auth

API = "/api/v1"


def set_route_active(client: TestClient, w: World, active: bool):
    return client.patch(f"{API}/routes/{w.route_id}/status", headers=auth(w.admin), json={"active": active})


def test_route_with_a_deactivated_stop_cannot_be_reactivated(client: TestClient, world: World) -> None:
    w = world
    assert set_route_active(client, w, False).status_code == 200

    # Con la ruta inactiva se permite desactivar una de sus paradas.
    r = client.delete(f"{API}/stops/{w.stop_ids[1]}", headers=auth(w.admin))
    assert r.status_code == 204, r.text

    r = set_route_active(client, w, True)
    assert r.status_code == 409, r.text
    assert "El Ejido" in r.json()["detail"]

    r = client.get(f"{API}/routes/{w.route_id}", headers=auth(w.admin))
    assert r.json()["active"] is False


def test_route_with_active_stops_is_reactivated(client: TestClient, world: World) -> None:
    w = world
    assert set_route_active(client, w, False).status_code == 200

    r = set_route_active(client, w, True)
    assert r.status_code == 200, r.text
    assert r.json()["active"] is True
