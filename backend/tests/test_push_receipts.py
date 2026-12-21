"""Pruebas de los recibos de Expo: confirmar la entrega y olvidar teléfonos sin la app."""

import json
from datetime import timedelta

import httpx
from fastapi.testclient import TestClient

from app.background_jobs import check_push_receipts_once
from app.contexts.notifications.application.ports import PushMessage
from app.contexts.notifications.domain.push_receipts import PushTicket, ReceiptOutcome, outcome_of
from app.contexts.notifications.infrastructure.expo_push import EXPO_RECEIPTS_URL, ExpoPushClient
from app.contexts.notifications.infrastructure.repository import SqlAlchemyPushTicketRepository
from app.shared.domain.time import utc_now
from tests.conftest import World, auth

# Prefijo de la API y endpoint de los teléfonos registrados.
API = "/api/v1"
DEVICES = f"{API}/notifications/me/devices"
# Tokens con el formato de Expo.
TOKEN_OK = "ExponentPushToken[telefono-que-recibe]"
TOKEN_GONE = "ExponentPushToken[telefono-sin-la-app]"


def add_tickets(client: TestClient, *tickets: PushTicket) -> None:
    """Guarda tickets como si Expo los hubiera aceptado."""
    session = client.app.state.database.session_factory()
    try:
        SqlAlchemyPushTicketRepository(session).add_many(list(tickets))
        session.commit()
    finally:
        session.close()


def pending_ids(client: TestClient) -> list[str]:
    """Tickets que siguen esperando su recibo."""
    session = client.app.state.database.session_factory()
    try:
        tickets = SqlAlchemyPushTicketRepository(session).sent_before(utc_now() + timedelta(days=1), limit=100)
        return sorted(t.ticket_id for t in tickets)
    finally:
        session.close()


def test_send_keeps_tickets_of_accepted_messages() -> None:
    """Expo devuelve un ticket por notificación aceptada; solo esos se guardan."""

    def respond(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "data": [
                    {"status": "ok", "id": "ticket-1"},
                    {"status": "error", "message": "no", "details": {"error": "DeviceNotRegistered"}},
                ]
            },
        )

    kept: list[list[PushTicket]] = []
    sender = ExpoPushClient(transport=httpx.MockTransport(respond), ticket_sink=kept.append)
    messages = [PushMessage(to=TOKEN_OK, title="Hola", body="x"), PushMessage(to=TOKEN_GONE, title="Hola", body="x")]
    assert sender.send(messages) == [TOKEN_GONE]
    assert [(t.ticket_id, t.token) for t in kept[0]] == [("ticket-1", TOKEN_OK)]


def test_receipts_request_and_network_failure() -> None:
    """Los recibos se piden por id; si Expo no responde, no se decide nada (None)."""
    asked: list[dict] = []

    def respond(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == EXPO_RECEIPTS_URL
        asked.append(json.loads(request.content))
        return httpx.Response(200, json={"data": {"a": {"status": "ok"}}})

    assert ExpoPushClient(transport=httpx.MockTransport(respond)).receipts(["a", "b"]) == {"a": {"status": "ok"}}
    assert asked == [{"ids": ["a", "b"]}]

    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("sin red")

    assert ExpoPushClient(transport=httpx.MockTransport(down)).receipts(["a"]) is None


def test_outcome_of_each_receipt() -> None:
    now = utc_now()
    fresh = PushTicket("t", TOKEN_OK, now - timedelta(minutes=20))
    old = PushTicket("t", TOKEN_OK, now - timedelta(hours=25))
    assert outcome_of(fresh, {"status": "ok"}, now) is ReceiptOutcome.DELIVERED
    gone = {"status": "error", "details": {"error": "DeviceNotRegistered"}}
    assert outcome_of(fresh, gone, now) is ReceiptOutcome.DEVICE_GONE
    assert outcome_of(fresh, {"status": "error", "details": {"error": "MessageTooBig"}}, now) is ReceiptOutcome.FAILED
    assert outcome_of(fresh, None, now) is ReceiptOutcome.PENDING
    assert outcome_of(old, None, now) is ReceiptOutcome.EXPIRED


def test_check_removes_finished_tickets_and_forgets_uninstalled_phones(client: TestClient, world: World) -> None:
    for token in (TOKEN_OK, TOKEN_GONE):
        r = client.post(DEVICES, headers=auth(world.student), json={"token": token, "platform": "android"})
        assert r.status_code == 201, r.text
    now = utc_now()
    add_tickets(
        client,
        PushTicket("entregado", TOKEN_OK, now - timedelta(minutes=20)),
        PushTicket("sin-app", TOKEN_GONE, now - timedelta(minutes=20)),
        PushTicket("sin-recibo", TOKEN_OK, now - timedelta(minutes=20)),
        PushTicket("vencido", TOKEN_OK, now - timedelta(hours=25)),
        # Enviado hace 5 minutos: todavía no se pregunta por él.
        PushTicket("reciente", TOKEN_OK, now - timedelta(minutes=5)),
    )
    asked: list[list[str]] = []

    def fetch(ids: list[str]) -> dict[str, dict]:
        asked.append(sorted(ids))
        return {
            "entregado": {"status": "ok"},
            "sin-app": {"status": "error", "message": "no", "details": {"error": "DeviceNotRegistered"}},
        }

    check_push_receipts_once(client.app.state.database, fetch)
    assert asked == [["entregado", "sin-app", "sin-recibo", "vencido"]]
    # Quedan el que aún no tiene recibo y el reciente.
    assert pending_ids(client) == ["reciente", "sin-recibo"]
    devices = client.get(DEVICES, headers=auth(world.student)).json()
    assert len(devices) == 1


def test_check_changes_nothing_when_expo_does_not_answer(client: TestClient, world: World) -> None:
    add_tickets(client, PushTicket("t1", TOKEN_OK, utc_now() - timedelta(hours=30)))
    check_push_receipts_once(client.app.state.database, lambda _ids: None)
    assert pending_ids(client) == ["t1"]
