"""Pruebas de objetos perdidos y encontrados."""

from datetime import timedelta

from fastapi.testclient import TestClient

from app.shared.domain.time import LOCAL_TZ, utc_now
from tests.conftest import World, auth, register_student

# Prefijo de la API y de soporte.
API = "/api/v1"
SUPPORT = f"{API}/support"


def today(days: int = 0) -> str:
    """Fecha local de hoy (o de hace ``-days`` días) en formato ISO."""
    return (utc_now().astimezone(LOCAL_TZ).date() + timedelta(days=days)).isoformat()


def report_lost(client: TestClient, token: str, category: str = "BAG", lost_on: str | None = None):
    body = {
        "category": category,
        "description": "Mochila azul con un cuaderno de cálculo",
        "lost_on": lost_on or today(),
    }
    return client.post(f"{SUPPORT}/lost-items", headers=auth(token), json=body)


def register_found(client: TestClient, token: str, category: str = "BAG", found_on: str | None = None):
    body = {"category": category, "description": "Mochila azul en el asiento 12", "found_on": found_on or today()}
    return client.post(f"{SUPPORT}/found-items", headers=auth(token), json=body)


def latest_notice(client: TestClient, token: str) -> dict:
    return client.get(f"{API}/notifications/me", headers=auth(token)).json()["items"][0]


def test_from_lost_to_returned(client: TestClient, world: World) -> None:
    report = report_lost(client, world.student)
    assert report.status_code == 201, report.text
    report_id = report.json()["id"]
    assert report.json()["category_label"] == "Mochila o bolso"

    # El conductor registra lo que encontró en el bus.
    found = register_found(client, world.driver, found_on=today(-1))
    assert found.status_code == 201, found.text

    # La central ve el objeto como posible coincidencia y lo une al reporte.
    candidates = client.get(f"{SUPPORT}/lost-items/{report_id}/candidates", headers=auth(world.admin)).json()
    assert [c["id"] for c in candidates] == [found.json()["id"]]
    matched = client.post(
        f"{SUPPORT}/lost-items/{report_id}/match",
        headers=auth(world.admin),
        json={"found_item_id": found.json()["id"], "pickup_place": "Oficina de Transporte, 08:00 a 16:00"},
    )
    assert matched.status_code == 200, matched.text
    assert matched.json()["status"] == "FOUND"

    # La estudiante recibe el aviso con el lugar de retiro.
    notice = latest_notice(client, world.student)
    assert notice["kind"] == "LOST_ITEM_FOUND"
    assert "Oficina de Transporte" in notice["body"]
    assert client.get(f"{SUPPORT}/lost-items/me", headers=auth(world.student)).json()[0]["pickup_place"]

    # El objeto ya no aparece como candidato para otros reportes.
    other, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    other_report = report_lost(client, other).json()["id"]
    assert client.get(f"{SUPPORT}/lost-items/{other_report}/candidates", headers=auth(world.admin)).json() == []

    done = client.post(f"{SUPPORT}/lost-items/{report_id}/returned", headers=auth(world.admin))
    assert done.json()["status"] == "RETURNED"
    item = client.get(f"{SUPPORT}/found-items", headers=auth(world.admin)).json()[0]
    assert item["status"] == "RETURNED"


def test_candidates_need_same_category_and_close_dates(client: TestClient, world: World) -> None:
    report_id = report_lost(client, world.student, lost_on=today(-10)).json()["id"]
    register_found(client, world.driver, category="PHONE", found_on=today(-10))
    register_found(client, world.driver, found_on=today(-2))
    near = register_found(client, world.driver, found_on=today(-8)).json()["id"]
    candidates = client.get(f"{SUPPORT}/lost-items/{report_id}/candidates", headers=auth(world.admin)).json()
    assert [c["id"] for c in candidates] == [near]


def test_dates_and_permissions(client: TestClient, world: World) -> None:
    assert report_lost(client, world.student, lost_on=today(1)).status_code == 422
    assert report_lost(client, world.student, lost_on=today(-31)).status_code == 422
    assert register_found(client, world.driver, found_on=today(1)).status_code == 422
    # Los estudiantes no registran hallazgos ni ven los reportes de otros.
    assert register_found(client, world.student).status_code == 403
    assert client.get(f"{SUPPORT}/lost-items", headers=auth(world.student)).status_code == 403
    assert report_lost(client, world.driver).status_code == 403


def test_cancel_and_close_search(client: TestClient, world: World) -> None:
    first = report_lost(client, world.student).json()["id"]
    cancelled = client.post(f"{SUPPORT}/lost-items/{first}/cancel", headers=auth(world.student))
    assert cancelled.json()["status"] == "CLOSED"
    # Nadie más puede cancelar un reporte ajeno.
    second = report_lost(client, world.student).json()["id"]
    other, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    assert client.post(f"{SUPPORT}/lost-items/{second}/cancel", headers=auth(other)).status_code == 404

    closed = client.post(f"{SUPPORT}/lost-items/{second}/close", headers=auth(world.admin))
    assert closed.json()["status"] == "CLOSED"
    assert latest_notice(client, world.student)["kind"] == "LOST_ITEM_NOT_FOUND"
    # Un reporte cerrado ya no se une con nada.
    item = register_found(client, world.driver).json()["id"]
    late = client.post(
        f"{SUPPORT}/lost-items/{second}/match",
        headers=auth(world.admin),
        json={"found_item_id": item, "pickup_place": "Oficina de Transporte"},
    )
    assert late.status_code == 409


def test_cannot_match_other_category_or_claimed_item(client: TestClient, world: World) -> None:
    report_id = report_lost(client, world.student).json()["id"]
    phone = register_found(client, world.driver, category="PHONE").json()["id"]
    wrong = client.post(
        f"{SUPPORT}/lost-items/{report_id}/match",
        headers=auth(world.admin),
        json={"found_item_id": phone, "pickup_place": "Oficina de Transporte"},
    )
    assert wrong.status_code == 409

    bag = register_found(client, world.driver).json()["id"]
    pickup = {"found_item_id": bag, "pickup_place": "Oficina de Transporte"}
    assert (
        client.post(f"{SUPPORT}/lost-items/{report_id}/match", headers=auth(world.admin), json=pickup).status_code
        == 200
    )
    other, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    other_report = report_lost(client, other).json()["id"]
    taken = client.post(f"{SUPPORT}/lost-items/{other_report}/match", headers=auth(world.admin), json=pickup)
    assert taken.status_code == 409
