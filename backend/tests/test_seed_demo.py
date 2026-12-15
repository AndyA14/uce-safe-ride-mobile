from fastapi.testclient import TestClient

from scripts.seed_demo import DEFAULT_PASSWORD, DRIVERS, STUDENTS, seed
from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD, auth, login


def _admin_get(client: TestClient, path: str) -> list[dict]:
    token = login(client, ADMIN_EMAIL, ADMIN_PASSWORD)
    response = client.get(f"/api/v1{path}", headers=auth(token))
    assert response.status_code == 200, response.text
    return response.json()


def test_seed_creates_a_usable_demo_world(client: TestClient):
    report = seed(client, ADMIN_EMAIL, ADMIN_PASSWORD, days=2)

    assert report.created == {
        "paradas": 7,
        "rutas": 2,
        "buses": 2,
        "cuentas de conductor": 2,
        "conductores": 2,
        "estudiantes": 3,
        "GPS": 2,
        "viajes": 8,
    }
    assert report.warnings == []
    assert set(report.device_keys) == {"GPS-PCA-1234", "GPS-PCB-5678"}
    assert all(route["operable"] for route in _admin_get(client, "/routes"))
    for account in [*DRIVERS, *STUDENTS]:
        login(client, account["email"], DEFAULT_PASSWORD)


def test_seed_twice_does_not_duplicate_anything(client: TestClient):
    seed(client, ADMIN_EMAIL, ADMIN_PASSWORD, days=2)
    counts = {path: len(_admin_get(client, path)) for path in ("/stops", "/routes", "/vehicles", "/drivers", "/users")}

    again = seed(client, ADMIN_EMAIL, ADMIN_PASSWORD, days=2)

    assert again.created == {}
    assert again.device_keys == {}
    assert {path: len(_admin_get(client, path)) for path in counts} == counts
    assert len(_admin_get(client, "/trips")) == 8


def test_seed_can_rotate_the_gps_keys(client: TestClient):
    first = seed(client, ADMIN_EMAIL, ADMIN_PASSWORD, days=1)

    rotated = seed(client, ADMIN_EMAIL, ADMIN_PASSWORD, days=1, rotate_keys=True)

    assert set(rotated.device_keys) == set(first.device_keys)
    assert all(rotated.device_keys[serial] != key for serial, key in first.device_keys.items())
