"""Pruebas de *Ayuda y soporte*: conversaciones con la central y preguntas frecuentes."""

from fastapi.testclient import TestClient

from tests.conftest import World, auth, create_driver, login, register_student, valid_cedula

# Prefijo de la API y de soporte.
API = "/api/v1"
SUPPORT = f"{API}/support"


def open_ticket(client: TestClient, token: str, subject: str = "No me llega el QR", **extra):
    body = {"category": "RESERVATION", "subject": subject, "message": "Reservé y no veo el boleto.", **extra}
    return client.post(f"{SUPPORT}/tickets", headers=auth(token), json=body)


def support_agent(client: TestClient, admin: str) -> str:
    """Crea una cuenta de Soporte (personal de la central) y devuelve su token."""
    user = {"email": "mesa@uce.edu.ec", "full_name": "Mesa de Ayuda", "password": "Clave12345", "role": "SUPPORT"}
    assert client.post(f"{API}/users", headers=auth(admin), json=user).status_code == 201
    return login(client, "mesa@uce.edu.ec", "Clave12345")


def inbox_of(client: TestClient, token: str) -> list[dict]:
    return client.get(f"{API}/notifications/me", headers=auth(token)).json()["items"]


def test_faq_search_ignores_accents(client: TestClient) -> None:
    everything = client.get(f"{SUPPORT}/faq").json()
    assert len(everything) >= 10
    found = client.get(f"{SUPPORT}/faq", params={"q": "contrasena olvide"}).json()
    assert [e["question"] for e in found] == ["Olvidé mi contraseña"]
    assert client.get(f"{SUPPORT}/faq", params={"q": "xyz"}).json() == []


def test_conversation_with_the_central(client: TestClient, world: World) -> None:
    agent = support_agent(client, world.admin)
    r = open_ticket(client, world.student)
    assert r.status_code == 201, r.text
    ticket = r.json()
    assert ticket["status"] == "OPEN"
    assert ticket["messages"][0]["author_name"] == "Ana Pérez"
    # La central se entera de la consulta nueva.
    assert inbox_of(client, world.admin)[0]["kind"] == "SUPPORT_TICKET_OPENED"

    # En la bandeja de la central aparece sin leer, con el nombre de quien escribió.
    staff_inbox = client.get(f"{SUPPORT}/tickets", headers=auth(agent)).json()
    assert staff_inbox[0]["unread"] == 1
    assert staff_inbox[0]["requester_name"] == "Ana Pérez"

    reply = client.post(
        f"{SUPPORT}/tickets/{ticket['id']}/messages",
        headers=auth(agent),
        json={"message": "Revisa Mis viajes: el boleto está ahí."},
    )
    assert reply.status_code == 200, reply.text
    assert reply.json()["status"] == "ANSWERED"
    assert reply.json()["messages"][-1]["author_name"] == "Central UCE"

    # La estudiante recibe el aviso y ve la respuesta sin leer hasta abrirla.
    assert inbox_of(client, world.student)[0]["kind"] == "SUPPORT_REPLY"
    mine = client.get(f"{SUPPORT}/tickets/me", headers=auth(world.student)).json()
    assert mine[0]["unread"] == 1
    client.get(f"{SUPPORT}/tickets/{ticket['id']}", headers=auth(world.student))
    assert client.get(f"{SUPPORT}/tickets/me", headers=auth(world.student)).json()[0]["unread"] == 0

    # Si vuelve a escribir, la consulta regresa a la fila de la central.
    again = client.post(
        f"{SUPPORT}/tickets/{ticket['id']}/messages",
        headers=auth(world.student),
        json={"message": "Ya lo vi, gracias."},
    )
    assert again.json()["status"] == "OPEN"

    closed = client.post(f"{SUPPORT}/tickets/{ticket['id']}/close", headers=auth(agent))
    assert closed.json()["status"] == "CLOSED"
    assert inbox_of(client, world.student)[0]["kind"] == "SUPPORT_CLOSED"
    # Cerrada ya no recibe mensajes.
    late = client.post(
        f"{SUPPORT}/tickets/{ticket['id']}/messages", headers=auth(world.student), json={"message": "Una cosa más"}
    )
    assert late.status_code == 409


def test_staff_inbox_puts_waiting_conversations_first(client: TestClient, world: World) -> None:
    first = open_ticket(client, world.student, "Primera consulta").json()
    open_ticket(client, world.student, "Segunda consulta")
    client.post(f"{SUPPORT}/tickets/{first['id']}/messages", headers=auth(world.admin), json={"message": "Listo."})
    subjects = [t["subject"] for t in client.get(f"{SUPPORT}/tickets", headers=auth(world.admin)).json()]
    assert subjects == ["Segunda consulta", "Primera consulta"]
    answered = client.get(f"{SUPPORT}/tickets", headers=auth(world.admin), params={"status": "ANSWERED"}).json()
    assert [t["subject"] for t in answered] == ["Primera consulta"]


def test_people_only_see_their_own_conversations(client: TestClient, world: World) -> None:
    ticket = open_ticket(client, world.student).json()
    other, _ = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    assert client.get(f"{SUPPORT}/tickets/{ticket['id']}", headers=auth(other)).status_code == 404
    reply = client.post(f"{SUPPORT}/tickets/{ticket['id']}/messages", headers=auth(other), json={"message": "Hola"})
    assert reply.status_code == 404
    assert client.get(f"{SUPPORT}/tickets/me", headers=auth(other)).json() == []
    assert client.get(f"{SUPPORT}/tickets", headers=auth(other)).status_code == 403


def test_drivers_can_write_and_open_tickets_are_limited(client: TestClient, world: World) -> None:
    _, _, driver = create_driver(client, world.admin, "chofer2@uce.edu.ec", valid_cedula("171003407"), "LIC-77")
    assert open_ticket(client, driver, "El bus PBA-1234 hace ruido").status_code == 201
    for n in range(2):
        assert open_ticket(client, world.student, f"Consulta número {n}").status_code == 201
    assert open_ticket(client, world.student, "Consulta número 2").status_code == 201
    # La cuarta abierta a la vez se rechaza.
    assert open_ticket(client, world.student, "Consulta número 3").status_code == 409
    # El personal no abre consultas: responde.
    assert open_ticket(client, world.admin, "Prueba del admin").status_code == 403


def test_validates_subject_and_message(client: TestClient, world: World) -> None:
    assert open_ticket(client, world.student, "Hola").status_code == 422
    blank = {"category": "APP", "subject": "La app se cierra", "message": "   "}
    assert client.post(f"{SUPPORT}/tickets", headers=auth(world.student), json=blank).status_code == 422
