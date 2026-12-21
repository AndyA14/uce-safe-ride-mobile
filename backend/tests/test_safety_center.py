"""Pruebas del Centro de seguridad: contactos de confianza y viaje compartido en vivo."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.contexts.safety.domain.sharing import normalize_mobile
from app.contexts.safety.infrastructure.messenger import mask_phone
from app.main import create_app
from app.shared.config import Settings
from app.shared.domain.errors import InvalidValue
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
# Dirección base del enlace compartido en las pruebas.
SHARE_URL = "https://saferide.test/viaje"
# Un punto de la Av. América, en Quito.
BUS_LOCATION = {"latitude": -0.2010, "longitude": -78.5050}


class FakeMessenger:
    """Guarda los mensajes en una lista en lugar de enviarlos."""

    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    def send(self, phone: str, text: str) -> None:
        self.sent.append((phone, text))


@pytest.fixture
def messenger() -> FakeMessenger:
    return FakeMessenger()


@pytest.fixture
def client(messenger: FakeMessenger, database_url: str) -> Iterator[TestClient]:
    """Igual que el ``client`` de conftest, pero con los mensajes a contactos simulados."""
    settings = Settings(
        database_url=database_url,
        jwt_secret_key="test-secret-key-with-at-least-32-bytes!!",
        bootstrap_admin_email=ADMIN_EMAIL,
        bootstrap_admin_password=ADMIN_PASSWORD,
        trip_share_url=SHARE_URL,
        central_phone="+593 2 000 0000",
        _env_file=None,
    )
    with running(create_app(settings, messenger=messenger)) as test_client:
        yield test_client


# ---------------------------------------------------------------------------
# Ayudantes
# ---------------------------------------------------------------------------


def add_contact(client: TestClient, token: str, **data):
    body = {"name": "María Pérez", "phone": "0991234567", "relationship": "Mamá", **data}
    return client.post(f"{API}/safety/contacts", headers=auth(token), json=body)


def reserved_trip(client: TestClient, w: World) -> str:
    """Viaje programado con reserva del estudiante."""
    trip_id = schedule_trip(client, w, minutes_ahead=10)
    r = client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(w.student), json={"stop_id": w.stop_ids[1]})
    assert r.status_code == 201, r.text
    return trip_id


def start_with_position(client: TestClient, w: World, trip_id: str) -> None:
    client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    pass_pre_trip_check(client, w.driver, trip_id)
    assert client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver)).status_code == 200
    r = client.post(
        f"{API}/tracking/trips/{trip_id}/positions", headers=auth(w.driver), json={"location": BUS_LOCATION}
    )
    assert r.status_code == 201, r.text


def share(client: TestClient, w: World, trip_id: str, notify: bool = True) -> dict:
    r = client.post(f"{API}/safety/trips/{trip_id}/share", headers=auth(w.student), json={"notify_contacts": notify})
    assert r.status_code == 201, r.text
    return r.json()


def token_of(url: str) -> str:
    return url.rsplit("/", 1)[1]


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


def test_mobile_numbers_are_normalized() -> None:
    assert normalize_mobile("099 123 4567") == "+593991234567"
    assert normalize_mobile("+593-99-123-4567") == "+593991234567"
    assert normalize_mobile("593991234567") == "+593991234567"
    for wrong in ("022345678", "+1 555 123 4567", "09912345"):
        with pytest.raises(InvalidValue):
            normalize_mobile(wrong)
    assert mask_phone("+593991234567") == "+593******567"


# ---------------------------------------------------------------------------
# Contactos de confianza
# ---------------------------------------------------------------------------


def test_contacts_crud(client: TestClient, world: World) -> None:
    r = add_contact(client, world.student)
    assert r.status_code == 201, r.text
    contact = r.json()
    assert contact["phone"] == "+593991234567"
    assert contact["notify_on_sos"] is True

    # El mismo celular escrito distinto sigue siendo repetido.
    assert add_contact(client, world.student, name="Otra", phone="+593 99 123 4567").status_code == 409
    assert add_contact(client, world.student, phone="12345").status_code == 422

    url = f"{API}/safety/contacts/{contact['id']}"
    r = client.patch(url, headers=auth(world.student), json={"notify_on_sos": False, "relationship": "Madre"})
    assert r.status_code == 200, r.text
    assert (r.json()["notify_on_sos"], r.json()["relationship"], r.json()["name"]) == (False, "Madre", "María Pérez")

    # Otro estudiante no ve ni toca los contactos ajenos.
    other, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    assert client.get(f"{API}/safety/contacts", headers=auth(other)).json() == []
    assert client.delete(url, headers=auth(other)).status_code == 404

    assert client.delete(url, headers=auth(world.student)).status_code == 204
    assert client.get(f"{API}/safety/contacts", headers=auth(world.student)).json() == []


def test_contacts_limit(client: TestClient, world: World) -> None:
    for i in range(5):
        assert add_contact(client, world.student, phone=f"09912345{i}0").status_code == 201
    r = add_contact(client, world.student, phone="0987654321")
    assert r.status_code == 409
    assert "5" in r.json()["detail"]


def test_only_students_manage_contacts(client: TestClient, world: World) -> None:
    assert add_contact(client, world.driver).status_code == 403
    assert client.get(f"{API}/safety/center", headers=auth(world.admin)).status_code == 403


# ---------------------------------------------------------------------------
# Viaje compartido
# ---------------------------------------------------------------------------


def test_share_trip_and_family_view(client: TestClient, world: World, messenger: FakeMessenger) -> None:
    add_contact(client, world.student)
    add_contact(client, world.student, name="Pedro Pérez", phone="0987654321", notify_on_sos=False)
    trip_id = reserved_trip(client, world)

    shared = share(client, world, trip_id)
    assert shared["url"].startswith(SHARE_URL + "/")
    assert shared["notified_contacts"] == 2
    # Al compartir se avisa a todos los contactos, con el enlace.
    assert [phone for phone, _ in messenger.sent] == ["+593991234567", "+593987654321"]
    assert "Ana compartió contigo su viaje en el bus PBA-1234" in messenger.sent[0][1]
    assert shared["url"] in messenger.sent[0][1]

    # La familia abre el enlace sin cuenta: antes de salir no hay posición.
    token = token_of(shared["url"])
    view = client.get(f"{API}/safety/shared/{token}")
    assert view.status_code == 200, view.text
    body = view.json()
    assert (body["shared_by"], body["vehicle_plate"], body["trip_status"]) == ("Ana", "PBA-1234", "SCHEDULED")
    assert body["location"] is None
    assert body["on_board"] is False

    start_with_position(client, world, trip_id)
    live = client.get(f"{API}/safety/shared/{token}").json()
    assert live["trip_status"] == "IN_PROGRESS"
    assert live["location"] == BUS_LOCATION

    # Al terminar el viaje el enlace sigue abriendo, pero ya no muestra dónde está el bus.
    assert client.post(f"{API}/trips/{trip_id}/complete", headers=auth(world.driver)).status_code == 200
    ended = client.get(f"{API}/safety/shared/{token}").json()
    assert (ended["trip_status"], ended["location"]) == ("COMPLETED", None)


def test_new_link_replaces_old_and_can_be_stopped(client: TestClient, world: World) -> None:
    trip_id = reserved_trip(client, world)
    first = token_of(share(client, world, trip_id, notify=False)["url"])
    second = token_of(share(client, world, trip_id, notify=False)["url"])
    assert client.get(f"{API}/safety/shared/{first}").status_code == 404
    assert client.get(f"{API}/safety/shared/{second}").status_code == 200

    r = client.delete(f"{API}/safety/trips/{trip_id}/share", headers=auth(world.student))
    assert r.status_code == 204
    assert client.get(f"{API}/safety/shared/{second}").status_code == 404
    assert client.get(f"{API}/safety/shared/token-inventado").status_code == 404


def test_cannot_share_someone_elses_trip(client: TestClient, world: World) -> None:
    trip_id = reserved_trip(client, world)
    other, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    r = client.post(f"{API}/safety/trips/{trip_id}/share", headers=auth(other), json={})
    assert r.status_code == 409


# ---------------------------------------------------------------------------
# Centro de seguridad y SOS
# ---------------------------------------------------------------------------


def test_safety_center_screen(client: TestClient, world: World) -> None:
    empty = client.get(f"{API}/safety/center", headers=auth(world.student)).json()
    assert empty["trip"] is None
    assert (empty["contacts_count"], empty["max_contacts"]) == (0, 5)
    assert empty["central_phone"] == "+593 2 000 0000"

    add_contact(client, world.student)
    add_contact(client, world.student, name="Pedro Pérez", phone="0987654321", notify_on_sos=False)
    trip_id = reserved_trip(client, world)
    share(client, world, trip_id, notify=False)

    center = client.get(f"{API}/safety/center", headers=auth(world.student)).json()
    assert center["trip"]["trip_id"] == trip_id
    assert center["trip"]["vehicle_plate"] == "PBA-1234"
    assert (center["contacts_count"], center["auto_notify_count"]) == (2, 1)
    # El enlace vigente aparece, pero sin la URL (solo se ve al crearlo).
    assert center["share"]["url"] is None


def test_sos_shares_trip_and_messages_contacts(client: TestClient, world: World, messenger: FakeMessenger) -> None:
    add_contact(client, world.student)
    add_contact(client, world.student, name="Pedro Pérez", phone="0987654321", notify_on_sos=False)
    trip_id = reserved_trip(client, world)
    start_with_position(client, world, trip_id)

    r = client.post(f"{API}/safety/incidents", headers=auth(world.student), json={"kind": "SOS"})
    assert r.status_code == 201, r.text
    # Solo recibe el aviso quien tiene activado notify_on_sos.
    assert [phone for phone, _ in messenger.sent] == ["+593991234567"]
    text = messenger.sent[0][1]
    assert "Ana envió una alerta SOS desde el bus PBA-1234" in text
    # El mensaje lleva un enlace que funciona para seguir el bus.
    link = next(word for word in text.split() if word.startswith(SHARE_URL))
    assert client.get(f"{API}/safety/shared/{token_of(link)}").json()["location"] == BUS_LOCATION


def test_sos_without_contacts_sends_nothing(client: TestClient, world: World, messenger: FakeMessenger) -> None:
    r = client.post(f"{API}/safety/incidents", headers=auth(world.student), json={"kind": "SOS"})
    assert r.status_code == 201, r.text
    assert messenger.sent == []
