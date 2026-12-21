"""Pruebas de incidencias y alertas SOS (contexto safety).

Cubren las reglas del dominio, los endpoints y los avisos que reciben la central y quien
reportó (en la bandeja y por push).
"""

from collections.abc import Iterator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.contexts.notifications.application.ports import PushMessage
from app.contexts.safety.domain.model import Incident, IncidentKind, IncidentStatus
from app.main import create_app
from app.shared.config import Settings
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue, PermissionDenied
from app.shared.domain.roles import Role
from tests.conftest import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD,
    World,
    auth,
    pass_pre_trip_check,
    register_student,
    running,
    schedule_trip,
)

# Prefijo de la API.
API = "/api/v1"
# Ubicación que envía el teléfono en las pruebas (Av. América, Quito).
PHONE_LOCATION = {"latitude": -0.2, "longitude": -78.5}
# Última posición GPS que reporta el bus en las pruebas.
BUS_LOCATION = {"latitude": -0.25, "longitude": -78.52}
# Token de Expo del teléfono del administrador.
ADMIN_PHONE = "ExponentPushToken[central-uce]"


# ---------------------------------------------------------------------------
# Dobles de prueba y fixtures
# ---------------------------------------------------------------------------


class FakePushGateway:
    """Reemplaza el envío a Expo y guarda los mensajes para revisarlos en las pruebas."""

    def __init__(self) -> None:
        # Mensajes que la API intentó enviar, en orden.
        self.sent: list[PushMessage] = []

    def push(self, messages: list[PushMessage]) -> None:
        self.sent.extend(messages)

    def close(self) -> None:
        """No hay conexiones que cerrar."""


@pytest.fixture
def push() -> FakePushGateway:
    """Canal push falso compartido por la app y la prueba."""
    return FakePushGateway()


@pytest.fixture
def client(push: FakePushGateway, database_url: str) -> Iterator[TestClient]:
    """Igual que el ``client`` de conftest, pero con el envío push simulado.

    Al llamarse igual, reemplaza al de conftest en este archivo (y la fixture ``world`` lo usa).
    """
    settings = Settings(
        database_url=database_url,
        jwt_secret_key="test-secret-key-with-at-least-32-bytes!!",
        bootstrap_admin_email=ADMIN_EMAIL,
        bootstrap_admin_password=ADMIN_PASSWORD,
        _env_file=None,
    )
    with running(create_app(settings, push_gateway=push)) as test_client:
        yield test_client


def start_trip_with_student(client: TestClient, w: World) -> str:
    """Programa un viaje, reserva al estudiante, lo arranca y envía una posición GPS del bus."""
    trip_id = schedule_trip(client, w, minutes_ahead=10)
    r = client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(w.student), json={"stop_id": w.stop_ids[1]})
    assert r.status_code == 201, r.text
    r = client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    assert r.status_code == 200, r.text
    pass_pre_trip_check(client, w.driver, trip_id)
    r = client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver))
    assert r.status_code == 200, r.text
    r = client.post(
        f"{API}/tracking/trips/{trip_id}/positions", headers=auth(w.driver), json={"location": BUS_LOCATION}
    )
    assert r.status_code == 201, r.text
    return trip_id


def report(client: TestClient, token: str, **body) -> dict:
    """Envía una incidencia y devuelve la respuesta completa (código y cuerpo)."""
    r = client.post(f"{API}/safety/incidents", headers=auth(token), json=body)
    return {"status": r.status_code, "body": r.json()}


def inbox_kinds(client: TestClient, token: str) -> list[str]:
    """Tipos de los avisos en la bandeja del usuario."""
    r = client.get(f"{API}/notifications/me", headers=auth(token))
    assert r.status_code == 200, r.text
    return [item["kind"] for item in r.json()["items"]]


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


def test_student_can_only_send_sos() -> None:
    """Los demás tipos describen la operación del bus y los reporta el conductor."""
    with pytest.raises(PermissionDenied):
        Incident.report(reporter_id=uuid4(), reporter_role=Role.STUDENT, kind=IncidentKind.TRAFFIC, description="x")


def test_admin_cannot_report() -> None:
    """La central atiende incidencias; no las reporta."""
    with pytest.raises(PermissionDenied):
        Incident.report(reporter_id=uuid4(), reporter_role=Role.ADMIN, kind=IncidentKind.SOS)


def test_non_sos_needs_description() -> None:
    """Fuera del SOS la central necesita saber qué pasa."""
    with pytest.raises(InvalidValue):
        Incident.report(reporter_id=uuid4(), reporter_role=Role.DRIVER, kind=IncidentKind.MECHANICAL, description=" ")


def test_lifecycle_rules() -> None:
    """Atender solo si está abierta; cerrar con nota; no cambiar una cerrada."""
    reporter, admin = uuid4(), uuid4()
    incident = Incident.report(reporter_id=reporter, reporter_role=Role.STUDENT, kind=IncidentKind.SOS)
    incident.acknowledge(admin)
    with pytest.raises(BusinessRuleViolation):
        incident.acknowledge(admin)
    with pytest.raises(InvalidValue):
        incident.resolve(admin, "   ")
    incident.resolve(admin, "Se envió una patrulla")
    assert incident.status == IncidentStatus.RESOLVED
    with pytest.raises(BusinessRuleViolation):
        incident.cancel(reporter)


def test_only_reporter_can_cancel() -> None:
    """Nadie más puede anular la alerta de otra persona."""
    incident = Incident.report(reporter_id=uuid4(), reporter_role=Role.STUDENT, kind=IncidentKind.SOS)
    with pytest.raises(PermissionDenied):
        incident.cancel(uuid4())


# ---------------------------------------------------------------------------
# Reportar (conductor y estudiante)
# ---------------------------------------------------------------------------


def test_driver_reports_incident_linked_to_current_trip(client: TestClient, world: World) -> None:
    """El viaje en curso, la ruta y el bus se deducen del conductor."""
    trip_id = start_trip_with_student(client, world)
    result = report(
        client,
        world.driver,
        kind="TRAFFIC",
        description="Congestión en Av. América por choque",
        location=PHONE_LOCATION,
    )
    assert result["status"] == 201
    body = result["body"]
    assert body["kind"] == "TRAFFIC"
    assert body["status"] == "OPEN"
    assert body["reporter_role"] == "DRIVER"
    assert body["trip_id"] == trip_id
    assert body["route_id"] == world.route_id
    assert body["vehicle_id"] == world.vehicle_id
    # Con ubicación del teléfono se usa esa, no la del bus.
    assert body["location"] == PHONE_LOCATION


def test_driver_without_trip_reports_without_trip(client: TestClient, world: World) -> None:
    """Fuera de un viaje en curso la incidencia queda sin viaje asociado."""
    result = report(client, world.driver, kind="MECHANICAL", description="Llanta baja en la base")
    assert result["status"] == 201
    assert result["body"]["trip_id"] is None
    assert result["body"]["location"] is None


def test_student_sos_uses_last_bus_position_without_phone_location(client: TestClient, world: World) -> None:
    """Sin permiso de ubicación, la central recibe la última posición GPS del bus."""
    trip_id = start_trip_with_student(client, world)
    result = report(client, world.student, kind="SOS")
    assert result["status"] == 201
    assert result["body"]["trip_id"] == trip_id
    assert result["body"]["location"] == BUS_LOCATION


def test_student_cannot_send_other_kinds(client: TestClient, world: World) -> None:
    result = report(client, world.student, kind="TRAFFIC", description="Mucho tráfico")
    assert result["status"] == 403


def test_admin_cannot_report_through_api(client: TestClient, world: World) -> None:
    assert report(client, world.admin, kind="SOS")["status"] == 403


def test_non_sos_without_description_is_rejected(client: TestClient, world: World) -> None:
    assert report(client, world.driver, kind="ACCIDENT")["status"] == 422


def test_repeated_sos_returns_the_active_one(client: TestClient, world: World) -> None:
    """Pulsar SOS varias veces no crea varias alertas; tras cancelarla sí se puede crear otra."""
    first = report(client, world.student, kind="SOS", location=PHONE_LOCATION)
    again = report(client, world.student, kind="SOS", location=PHONE_LOCATION)
    assert first["status"] == 201
    assert again["status"] == 200
    assert again["body"]["id"] == first["body"]["id"]

    r = client.post(f"{API}/safety/incidents/{first['body']['id']}/cancel", headers=auth(world.student))
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "CANCELLED"
    new = report(client, world.student, kind="SOS")
    assert new["status"] == 201
    assert new["body"]["id"] != first["body"]["id"]


def test_my_incidents_lists_only_my_reports(client: TestClient, world: World) -> None:
    report(client, world.student, kind="SOS")
    report(client, world.driver, kind="WEATHER", description="Granizo en la vía")
    r = client.get(f"{API}/safety/incidents/me", headers=auth(world.student))
    assert r.status_code == 200, r.text
    assert [i["kind"] for i in r.json()] == ["SOS"]


# ---------------------------------------------------------------------------
# Central de transporte (administradores)
# ---------------------------------------------------------------------------


def test_panel_lists_active_sos_first_and_filters_by_status(client: TestClient, world: World) -> None:
    """Un SOS activo va arriba aunque haya reportes más nuevos."""
    sos = report(client, world.student, kind="SOS")["body"]
    traffic = report(client, world.driver, kind="TRAFFIC", description="Desvío por obras")["body"]

    r = client.get(f"{API}/safety/incidents", headers=auth(world.admin))
    assert r.status_code == 200, r.text
    assert [i["id"] for i in r.json()] == [sos["id"], traffic["id"]]

    client.post(f"{API}/safety/incidents/{traffic['id']}/resolve", headers=auth(world.admin), json={"note": "Pasó"})
    r = client.get(f"{API}/safety/incidents", headers=auth(world.admin), params={"status": ["OPEN"]})
    assert [i["id"] for i in r.json()] == [sos["id"]]
    r = client.get(f"{API}/safety/incidents", headers=auth(world.admin), params={"kind": ["TRAFFIC"]})
    assert [i["id"] for i in r.json()] == [traffic["id"]]


def test_panel_is_only_for_admins(client: TestClient, world: World) -> None:
    assert client.get(f"{API}/safety/incidents", headers=auth(world.student)).status_code == 403
    assert client.get(f"{API}/safety/incidents", headers=auth(world.driver)).status_code == 403


def test_acknowledge_and_resolve(client: TestClient, world: World) -> None:
    """La central atiende y cierra; los cambios inválidos responden 409."""
    incident = report(client, world.student, kind="SOS")["body"]
    url = f"{API}/safety/incidents/{incident['id']}"

    r = client.post(f"{url}/acknowledge", headers=auth(world.admin))
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "ACKNOWLEDGED"
    assert r.json()["acknowledged_at"] is not None
    assert client.post(f"{url}/acknowledge", headers=auth(world.admin)).status_code == 409

    r = client.post(f"{url}/resolve", headers=auth(world.admin), json={"note": "Estudiante a salvo en la parada"})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "RESOLVED"
    assert r.json()["resolution_note"] == "Estudiante a salvo en la parada"
    assert client.post(f"{url}/resolve", headers=auth(world.admin), json={"note": "otra"}).status_code == 409
    assert client.post(f"{url}/cancel", headers=auth(world.student)).status_code == 409


def test_only_admins_change_the_status(client: TestClient, world: World) -> None:
    incident = report(client, world.student, kind="SOS")["body"]
    url = f"{API}/safety/incidents/{incident['id']}"
    assert client.post(f"{url}/acknowledge", headers=auth(world.student)).status_code == 403
    assert client.post(f"{url}/resolve", headers=auth(world.driver), json={"note": "x"}).status_code == 403
    # Otro usuario no puede cancelar una alerta ajena.
    assert client.post(f"{url}/cancel", headers=auth(world.driver)).status_code == 403


def test_detail_visible_to_reporter_and_admins_only(client: TestClient, world: World) -> None:
    incident = report(client, world.student, kind="SOS")["body"]
    url = f"{API}/safety/incidents/{incident['id']}"
    other, _ = register_student(client, "otro.estudiante@uce.edu.ec")
    assert client.get(url, headers=auth(world.student)).status_code == 200
    assert client.get(url, headers=auth(world.admin)).status_code == 200
    assert client.get(url, headers=auth(other)).status_code == 403


def test_unknown_incident_returns_404(client: TestClient, world: World) -> None:
    url = f"{API}/safety/incidents/{uuid4()}"
    assert client.get(url, headers=auth(world.admin)).status_code == 404
    assert client.post(f"{url}/acknowledge", headers=auth(world.admin)).status_code == 404


# ---------------------------------------------------------------------------
# Avisos a la central y a quien reportó
# ---------------------------------------------------------------------------


def test_sos_alerts_the_central_by_inbox_and_push(client: TestClient, world: World, push: FakePushGateway) -> None:
    """Un SOS llega a la bandeja de los administradores y a sus teléfonos."""
    r = client.post(
        f"{API}/notifications/me/devices", headers=auth(world.admin), json={"token": ADMIN_PHONE, "platform": "android"}
    )
    assert r.status_code == 201, r.text
    trip_id = start_trip_with_student(client, world)
    push.sent.clear()

    incident = report(client, world.student, kind="SOS")["body"]

    assert "SAFETY_ALERT" in inbox_kinds(client, world.admin)
    alert = next(m for m in push.sent if m.to == ADMIN_PHONE)
    assert alert.title == "Alerta SOS"
    assert "Sur - UCE" in alert.body
    assert alert.data == {"incident_id": incident["id"], "trip_id": trip_id, "kind": "SAFETY_ALERT"}


def test_reporter_is_told_when_central_acts(client: TestClient, world: World) -> None:
    """Quien reportó recibe un aviso al ser atendido y otro al cerrarse."""
    incident = report(client, world.driver, kind="MECHANICAL", description="Frenos fallando")["body"]
    url = f"{API}/safety/incidents/{incident['id']}"
    client.post(f"{url}/acknowledge", headers=auth(world.admin))
    client.post(f"{url}/resolve", headers=auth(world.admin), json={"note": "Se envió un bus de reemplazo"})

    r = client.get(f"{API}/notifications/me", headers=auth(world.driver))
    updates = [i for i in r.json()["items"] if i["kind"] == "INCIDENT_UPDATE"]
    assert len(updates) == 2
    assert any("bus de reemplazo" in i["body"] for i in updates)
    assert all(i["data"]["incident_id"] == incident["id"] for i in updates)


def test_cancelled_sos_tells_the_central(client: TestClient, world: World) -> None:
    incident = report(client, world.student, kind="SOS")["body"]
    client.post(f"{API}/safety/incidents/{incident['id']}/cancel", headers=auth(world.student))
    r = client.get(f"{API}/notifications/me", headers=auth(world.admin))
    titles = [i["title"] for i in r.json()["items"]]
    assert "Alerta SOS cancelada" in titles
