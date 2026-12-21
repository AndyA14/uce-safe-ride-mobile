"""Pruebas de las notificaciones push con Expo.

Cubren el registro de teléfonos por la API, el envío de push al crear avisos, el cliente
de Expo (con un servidor simulado, sin salir a internet) y el despachador en segundo plano.
"""

from collections.abc import Callable, Iterator
from concurrent.futures import Executor, Future
from typing import Any
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

from app.contexts.notifications.application.ports import PushMessage
from app.contexts.notifications.domain.model import DevicePlatform, PushDevice
from app.contexts.notifications.infrastructure.expo_push import EXPO_PUSH_URL, ExpoPushClient
from app.contexts.notifications.infrastructure.push_dispatcher import BackgroundPushDispatcher
from app.contexts.notifications.infrastructure.repository import SqlAlchemyPushDeviceRepository
from app.main import create_app
from app.shared.config import Settings
from app.shared.domain.errors import InvalidValue
from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD, World, auth, register_student, running, schedule_trip

# Prefijo de la API y endpoint de dispositivos.
API = "/api/v1"
DEVICES = f"{API}/notifications/me/devices"

# Tokens con el formato de Expo para las pruebas.
TOKEN_ANA = "ExponentPushToken[ana-telefono-0001]"
TOKEN_LUIS = "ExponentPushToken[luis-telefono-002]"


# ---------------------------------------------------------------------------
# Dobles de prueba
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


class ImmediateExecutor(Executor):
    """Ejecuta la tarea en el momento (en lugar de en otro hilo) para que la prueba sea determinista."""

    def submit(self, fn: Callable[..., Any], /, *args: Any, **kwargs: Any) -> Future:
        future: Future = Future()
        future.set_result(fn(*args, **kwargs))
        return future


def expo_server(handler: Callable[[list[dict]], httpx.Response]) -> tuple[httpx.MockTransport, list[list[dict]]]:
    """Simula el servidor de Expo: llama a ``handler`` con los mensajes recibidos en cada petición."""
    requests: list[list[dict]] = []

    def respond(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == EXPO_PUSH_URL
        body = httpx.Response(200, content=request.content).json()
        requests.append(body)
        return handler(body)

    return httpx.MockTransport(respond), requests


def all_ok(messages: list[dict]) -> httpx.Response:
    """Respuesta de Expo cuando acepta todos los mensajes."""
    return httpx.Response(200, json={"data": [{"status": "ok", "id": f"ticket-{i}"} for i in range(len(messages))]})


# ---------------------------------------------------------------------------
# Fixtures: la app con el envío push simulado
# ---------------------------------------------------------------------------


@pytest.fixture
def push() -> FakePushGateway:
    """Canal push falso compartido por la app y la prueba."""
    return FakePushGateway()


@pytest.fixture
def client(push: FakePushGateway, database_url: str) -> Iterator[TestClient]:
    """Igual que el ``client`` de conftest, pero con el envío push simulado.

    Al llamarse igual, reemplaza al de conftest en este archivo, así que la fixture ``world``
    también usa esta app.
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


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("token", ["ExponentPushToken[abc_DEF-123]", "ExpoPushToken[abc123]", "  ExpoPushToken[a]  "])
def test_accepts_expo_tokens(token: str) -> None:
    """Acepta los dos prefijos de Expo e ignora espacios alrededor."""
    device = PushDevice(user_id=uuid4(), token=token, platform=DevicePlatform.IOS)
    assert device.token == token.strip()


@pytest.mark.parametrize("token", ["", "abc", "ExponentPushToken[]", "ExponentPushToken[con espacio]", "fcm:123"])
def test_rejects_tokens_that_are_not_from_expo(token: str) -> None:
    """Rechaza tokens vacíos, de FCM/APNs directos o mal formados."""
    with pytest.raises(InvalidValue):
        PushDevice(user_id=uuid4(), token=token, platform=DevicePlatform.IOS)


# ---------------------------------------------------------------------------
# API de dispositivos
# ---------------------------------------------------------------------------


def test_register_list_and_remove_a_phone(client: TestClient, world: World) -> None:
    """Registrar devuelve el id (sin el token), repetirlo no duplica y borrar lo quita."""
    first = client.post(DEVICES, headers=auth(world.student), json={"token": TOKEN_ANA, "platform": "android"})
    assert first.status_code == 201, first.text
    assert "token" not in first.json()

    # La app vuelve a registrar el mismo token al abrirse: se actualiza, no se duplica.
    again = client.post(DEVICES, headers=auth(world.student), json={"token": TOKEN_ANA, "platform": "android"})
    assert again.json()["id"] == first.json()["id"]
    assert len(client.get(DEVICES, headers=auth(world.student)).json()) == 1

    removed = client.delete(f"{DEVICES}/{first.json()['id']}", headers=auth(world.student))
    assert removed.status_code == 204
    assert client.get(DEVICES, headers=auth(world.student)).json() == []


def test_invalid_token_is_rejected(client: TestClient, world: World) -> None:
    """Un token que no es de Expo responde 422 con el formato de error de la API."""
    r = client.post(DEVICES, headers=auth(world.student), json={"token": "no-es-un-token", "platform": "ios"})
    assert r.status_code == 422


def test_phone_moves_to_the_user_who_logs_in(client: TestClient, world: World) -> None:
    """Si otra persona inicia sesión en el mismo teléfono, el token pasa a su cuenta."""
    client.post(DEVICES, headers=auth(world.student), json={"token": TOKEN_ANA, "platform": "ios"})
    luis, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")

    client.post(DEVICES, headers=auth(luis), json={"token": TOKEN_ANA, "platform": "ios"})

    assert client.get(DEVICES, headers=auth(world.student)).json() == []
    assert len(client.get(DEVICES, headers=auth(luis)).json()) == 1


def test_cannot_remove_someone_elses_phone(client: TestClient, world: World) -> None:
    """Un usuario no puede dar de baja el teléfono de otro."""
    device = client.post(DEVICES, headers=auth(world.student), json={"token": TOKEN_ANA, "platform": "ios"}).json()
    luis, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")

    assert client.delete(f"{DEVICES}/{device['id']}", headers=auth(luis)).status_code == 403
    assert client.delete(f"{DEVICES}/{device['id']}", headers=auth(world.student)).status_code == 204
    assert client.delete(f"{DEVICES}/{device['id']}", headers=auth(world.student)).status_code == 404


def test_devices_require_login(client: TestClient) -> None:
    """Sin token de acceso no se puede registrar un teléfono."""
    assert client.post(DEVICES, json={"token": TOKEN_ANA, "platform": "ios"}).status_code == 401


# ---------------------------------------------------------------------------
# Envío de push al crear avisos
# ---------------------------------------------------------------------------


def test_reservation_sends_push_to_the_students_phones(client: TestClient, world: World, push: FakePushGateway) -> None:
    """Al reservar, el aviso "Reserva confirmada" llega a todos los teléfonos del estudiante."""
    for token in (TOKEN_ANA, TOKEN_LUIS):
        client.post(DEVICES, headers=auth(world.student), json={"token": token, "platform": "android"})
    trip_id = schedule_trip(client, world)
    push.sent.clear()

    r = client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(world.student), json={})
    assert r.status_code == 201, r.text

    assert {m.to for m in push.sent} == {TOKEN_ANA, TOKEN_LUIS}
    assert all(m.title == "Reserva confirmada" for m in push.sent)
    assert all(m.data == {"trip_id": trip_id, "kind": "SEAT_RESERVED"} for m in push.sent)


def test_users_without_phones_still_get_the_inbox_notice(
    client: TestClient, world: World, push: FakePushGateway
) -> None:
    """Sin teléfonos registrados no se envía push, pero el aviso sigue en la bandeja."""
    trip_id = schedule_trip(client, world)
    client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(world.student), json={})

    assert push.sent == []
    inbox = client.get(f"{API}/notifications/me", headers=auth(world.student)).json()
    assert inbox["unread"] == 1


# ---------------------------------------------------------------------------
# Cliente de Expo
# ---------------------------------------------------------------------------


def _messages(count: int) -> list[PushMessage]:
    """Crea ``count`` mensajes con tokens distintos."""
    return [PushMessage(to=f"ExponentPushToken[t{i}]", title="Hola", body="Prueba") for i in range(count)]


def test_expo_client_sends_in_groups_of_100() -> None:
    """150 mensajes se envían en dos peticiones (100 + 50), con el formato de Expo."""
    transport, requests = expo_server(all_ok)
    client = ExpoPushClient(transport=transport)

    assert client.send(_messages(150)) == []
    assert [len(r) for r in requests] == [100, 50]
    assert requests[0][0] == {
        "to": "ExponentPushToken[t0]",
        "title": "Hola",
        "body": "Prueba",
        "data": {},
        "sound": "default",
        "priority": "high",
    }


def test_expo_client_returns_tokens_of_uninstalled_apps() -> None:
    """Los tokens con DeviceNotRegistered se devuelven para borrarlos; otros errores no."""

    def respond(messages: list[dict]) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "data": [
                    {"status": "ok", "id": "a"},
                    {"status": "error", "message": "no", "details": {"error": "DeviceNotRegistered"}},
                    {"status": "error", "message": "muy grande", "details": {"error": "MessageTooBig"}},
                ]
            },
        )

    transport, _ = expo_server(respond)
    assert ExpoPushClient(transport=transport).send(_messages(3)) == ["ExponentPushToken[t1]"]


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(429, json={"errors": [{"code": "TOO_MANY_REQUESTS", "message": "lento"}]}),
        httpx.Response(500, text="error interno"),
        httpx.Response(200, text="esto no es json"),
    ],
)
def test_expo_client_never_raises_on_expo_errors(response: httpx.Response) -> None:
    """Si Expo falla, el cliente lo registra y no lanza excepción (el aviso ya está guardado)."""
    transport, _ = expo_server(lambda _messages: response)
    assert ExpoPushClient(transport=transport).send(_messages(2)) == []


def test_expo_client_never_raises_without_internet() -> None:
    """Un fallo de conexión tampoco lanza excepción."""

    def no_network(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("sin red", request=request)

    assert ExpoPushClient(transport=httpx.MockTransport(no_network)).send(_messages(1)) == []


def test_access_token_is_sent_when_configured() -> None:
    """Con EXPO_ACCESS_TOKEN la petición lleva la cabecera Authorization."""
    headers: list[str | None] = []

    def capture(request: httpx.Request) -> httpx.Response:
        headers.append(request.headers.get("Authorization"))
        return all_ok([{}])

    ExpoPushClient(access_token="secreto", transport=httpx.MockTransport(capture)).send(_messages(1))
    assert headers == ["Bearer secreto"]


# ---------------------------------------------------------------------------
# Despachador en segundo plano
# ---------------------------------------------------------------------------


class FakeSender:
    """Cliente de Expo falso: devuelve como inválidos los tokens indicados."""

    def __init__(self, invalid: list[str] | None = None, error: Exception | None = None) -> None:
        self.invalid = invalid or []
        self.error = error
        self.closed = False

    def send(self, messages: list[PushMessage]) -> list[str]:
        if self.error:
            raise self.error
        return self.invalid

    def close(self) -> None:
        self.closed = True


def test_dispatcher_forgets_invalid_tokens() -> None:
    """Los tokens que Expo rechaza se pasan a la función que los borra."""
    forgotten: list[list[str]] = []
    sender = FakeSender(invalid=["ExponentPushToken[t0]"])
    dispatcher = BackgroundPushDispatcher(sender, forgotten.append, ImmediateExecutor())

    dispatcher.push(_messages(2))
    dispatcher.close()

    assert forgotten == [["ExponentPushToken[t0]"]]
    assert sender.closed


def test_dispatcher_survives_sender_errors() -> None:
    """Un error inesperado en el envío no se propaga a la API."""
    dispatcher = BackgroundPushDispatcher(FakeSender(error=RuntimeError("boom")), lambda _t: None, ImmediateExecutor())
    dispatcher.push(_messages(1))


def test_invalid_tokens_are_deleted_from_the_database(client: TestClient, world: World) -> None:
    """El repositorio borra los tokens rechazados y deja los demás."""
    for token in (TOKEN_ANA, TOKEN_LUIS):
        client.post(DEVICES, headers=auth(world.student), json={"token": token, "platform": "android"})

    session = client.app.state.database.session_factory()
    try:
        deleted = SqlAlchemyPushDeviceRepository(session).delete_tokens([TOKEN_ANA, "ExponentPushToken[otro]"])
        session.commit()
    finally:
        session.close()

    assert deleted == 1
    remaining = client.get(DEVICES, headers=auth(world.student)).json()
    assert [d["platform"] for d in remaining] == [DevicePlatform.ANDROID.value]
