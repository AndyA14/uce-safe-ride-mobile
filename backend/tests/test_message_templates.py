"""Pruebas de las plantillas de avisos (*Admin/Plantillas* y *Editar plantilla*)."""

from fastapi.testclient import TestClient

from tests.conftest import World, auth, schedule_trip

# Prefijo de la API y de las plantillas.
API = "/api/v1"
TEMPLATES = f"{API}/notifications/templates"


def edit(client: TestClient, token: str, kind: str, title: str, body: str):
    return client.put(f"{TEMPLATES}/{kind}", headers=auth(token), json={"title": title, "body": body})


def reserve_and_read_notice(client: TestClient, w: World) -> dict:
    """Reserva un asiento como el estudiante y devuelve el aviso de reserva que recibió."""
    trip_id = schedule_trip(client, w)
    r = client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(w.student), json={})
    assert r.status_code == 201, r.text
    inbox = client.get(f"{API}/notifications/me", headers=auth(w.student)).json()["items"]
    return next(n for n in inbox if n["kind"] == "SEAT_RESERVED")


def test_list_shows_editable_notices_with_default_text(client: TestClient, world: World) -> None:
    items = client.get(TEMPLATES, headers=auth(world.admin)).json()
    kinds = [t["kind"] for t in items]
    assert "BUS_APPROACHING" in kinds and "TRIP_REMINDER" in kinds
    # Solo avisos para estudiantes: las alertas de la central no se editan.
    assert "SAFETY_ALERT" not in kinds
    bus = next(t for t in items if t["kind"] == "BUS_APPROACHING")
    assert bus["status"] == "DRAFT"
    assert bus["current_title"] == "Tu bus está a {minutos} min"
    assert bus["updated_at"] is None

    detail = client.get(f"{TEMPLATES}/BUS_APPROACHING", headers=auth(world.admin)).json()
    assert [v["name"] for v in detail["variables"]] == ["ruta", "parada", "minutos"]
    assert detail["preview_title"] == "Tu bus está a 4 min"
    assert client.get(f"{TEMPLATES}/SAFETY_ALERT", headers=auth(world.admin)).status_code == 422


def test_edit_does_not_change_what_is_sent_until_published(client: TestClient, world: World) -> None:
    r = edit(client, world.admin, "SEAT_RESERVED", "¡Listo, {ruta}!", "Te esperamos a las {hora}. Llega 5 min antes.")
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "DRAFT"
    assert r.json()["has_unpublished_changes"] is True
    assert r.json()["preview_title"] == "¡Listo, Norte – La Prensa!"

    # Sin publicar: el estudiante recibe el texto de siempre.
    assert reserve_and_read_notice(client, world)["title"] == "Reserva confirmada"


def test_published_template_is_what_students_receive(client: TestClient, world: World) -> None:
    edit(client, world.admin, "SEAT_RESERVED", "Asiento listo en {ruta}", "Sales a las {hora}. Llega 5 min antes.")
    published = client.post(f"{TEMPLATES}/SEAT_RESERVED/publish", headers=auth(world.admin)).json()
    assert published["status"] == "ACTIVE"
    assert published["has_unpublished_changes"] is False
    # Publicar sin cambios nuevos no tiene sentido.
    assert client.post(f"{TEMPLATES}/SEAT_RESERVED/publish", headers=auth(world.admin)).status_code == 409

    notice = reserve_and_read_notice(client, world)
    assert notice["title"].startswith("Asiento listo en ")
    assert "{" not in notice["title"] + notice["body"]
    assert notice["body"].endswith("Llega 5 min antes.")


def test_unpublish_goes_back_to_default_text(client: TestClient, world: World) -> None:
    edit(client, world.admin, "SEAT_RESERVED", "Otro título", "Otro mensaje para {ruta}.")
    client.post(f"{TEMPLATES}/SEAT_RESERVED/publish", headers=auth(world.admin))
    r = client.post(f"{TEMPLATES}/SEAT_RESERVED/unpublish", headers=auth(world.admin))
    assert r.json()["status"] == "DRAFT"
    # El borrador se conserva para volver a publicarlo.
    assert r.json()["draft_title"] == "Otro título"
    assert reserve_and_read_notice(client, world)["title"] == "Reserva confirmada"


def test_rejects_unknown_variables_and_long_texts(client: TestClient, world: World) -> None:
    r = edit(client, world.admin, "TRIP_STARTED", "Salió {bus}", "Ruta {ruta}.")
    assert r.status_code == 422
    assert "{bus}" in r.text and "{ruta}" in r.text
    assert edit(client, world.admin, "TRIP_STARTED", "   ", "Ruta {ruta}.").status_code == 422
    assert edit(client, world.admin, "TRIP_STARTED", "Título", "x" * 181).status_code == 422


def test_preview_and_test_send(client: TestClient, world: World) -> None:
    r = client.post(
        f"{TEMPLATES}/TRIP_REMINDER/preview",
        headers=auth(world.admin),
        json={"title": "A las {hora}", "body": "{ruta} pasa por {parada} ({sentido})."},
    )
    assert r.json() == {"title": "A las 06:40", "body": "Norte – La Prensa pasa por La Y (rumbo a la UCE)."}
    # La vista previa no guarda nada.
    assert client.get(f"{TEMPLATES}/TRIP_REMINDER", headers=auth(world.admin)).json()["draft_title"] != "A las {hora}"

    edit(client, world.admin, "TRIP_REMINDER", "Sale a las {hora}", "Ruta {ruta} por {parada}.")
    sent = client.post(f"{TEMPLATES}/TRIP_REMINDER/test", headers=auth(world.admin)).json()
    assert sent["title"] == "[Prueba] Sale a las 06:40"
    inbox = client.get(f"{API}/notifications/me", headers=auth(world.admin)).json()["items"]
    assert inbox[0]["title"] == "[Prueba] Sale a las 06:40"
    assert inbox[0]["data"]["test"] == "true"


def test_only_admins_change_templates(client: TestClient, world: World) -> None:
    assert edit(client, world.student, "RATE_TRIP", "Hola", "Ruta {ruta}").status_code == 403
    assert client.get(TEMPLATES, headers=auth(world.student)).status_code == 403
    assert client.post(f"{TEMPLATES}/RATE_TRIP/test", headers=auth(world.student)).status_code == 403
    assert client.post(f"{TEMPLATES}/RATE_TRIP/unpublish", headers=auth(world.admin)).status_code == 409
