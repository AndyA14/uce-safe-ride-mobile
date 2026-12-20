"""Pruebas de los avisos inteligentes.

- Salida de la ruta para quienes la tienen en favoritas.
- "Tu bus está a N min" cuando el bus se acerca a la parada del estudiante.
- Estado del bus y avisos del conductor (pantalla "Estado y avisos").
"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.contexts.tracking.domain.model import ARRIVAL_ALERT_THRESHOLD, Eta, is_close_enough
from app.contexts.trips.domain.model import AnnouncementKind, Trip
from app.shared.domain.errors import BusinessRuleViolation
from tests.conftest import (
    World,
    auth,
    create_driver,
    pass_pre_trip_check,
    register_student,
    schedule_trip,
    valid_cedula,
)

# Prefijo de la API.
API = "/api/v1"
# Posición lejana: la terminal Quitumbe (a más de 30 min de El Ejido).
FAR_FROM_STOP = {"latitude": -0.2985, "longitude": -78.5562}
# Posición a unos 170 m de la parada El Ejido (menos de 1 min).
NEAR_STOP = {"latitude": -0.2100, "longitude": -78.4995}


# ---------------------------------------------------------------------------
# Ayudantes
# ---------------------------------------------------------------------------


def reserve(client: TestClient, w: World, trip_id: str, token: str | None = None) -> None:
    """Reserva en la parada El Ejido (segunda parada de la ruta)."""
    r = client.post(
        f"{API}/trips/{trip_id}/reservations", headers=auth(token or w.student), json={"stop_id": w.stop_ids[1]}
    )
    assert r.status_code == 201, r.text


def start(client: TestClient, w: World, trip_id: str) -> None:
    """El conductor se conecta e inicia el viaje."""
    r = client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    assert r.status_code == 200, r.text
    pass_pre_trip_check(client, w.driver, trip_id)
    r = client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver))
    assert r.status_code == 200, r.text


def send_position(client: TestClient, w: World, trip_id: str, location: dict) -> None:
    """El celular del conductor envía una posición GPS."""
    r = client.post(f"{API}/tracking/trips/{trip_id}/positions", headers=auth(w.driver), json={"location": location})
    assert r.status_code == 201, r.text


def inbox(client: TestClient, token: str, kind: str) -> list[dict]:
    """Avisos de un tipo en la bandeja del usuario."""
    r = client.get(f"{API}/notifications/me", headers=auth(token))
    assert r.status_code == 200, r.text
    return [item for item in r.json()["items"] if item["kind"] == kind]


def follower(client: TestClient, w: World) -> str:
    """Crea un estudiante que tiene la ruta en favoritas (sin reservar) y devuelve su token."""
    token, _ = register_student(client, "seguidor@uce.edu.ec", "Seguidor de la Ruta")
    r = client.post(f"{API}/riders/me/favourites", headers=auth(token), json={"route_id": w.route_id})
    assert r.status_code == 201, r.text
    return token


def announce(client: TestClient, w: World, trip_id: str, **body):
    """El conductor envía un aviso a la ruta."""
    return client.post(f"{API}/trips/{trip_id}/announcements", headers=auth(w.driver), json=body)


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


def test_arrival_threshold_is_five_minutes() -> None:
    """Se avisa con 5 minutos o menos; con más todavía no."""
    limit = int(ARRIVAL_ALERT_THRESHOLD.total_seconds())
    assert is_close_enough(Eta(distance_m=100, seconds=limit, assumed_speed_kmh=20))
    assert not is_close_enough(Eta(distance_m=100, seconds=limit + 1, assumed_speed_kmh=20))


def test_same_announcement_allowed_again_after_cooldown() -> None:
    """El mismo aviso se bloquea durante 2 minutos y después se puede repetir."""
    now = datetime.now(UTC)
    trip = Trip.schedule(
        route_id=uuid4(),
        driver_id=uuid4(),
        vehicle_id=uuid4(),
        capacity=10,
        departure=now + timedelta(minutes=30),
        now=now,
    )
    trip.announce(AnnouncementKind.LAST_TRIP, now=now)
    with pytest.raises(BusinessRuleViolation):
        trip.announce(AnnouncementKind.LAST_TRIP, now=now + timedelta(minutes=1))
    trip.announce(AnnouncementKind.LAST_TRIP, now=now + timedelta(minutes=3))


# ---------------------------------------------------------------------------
# Salida de la ruta favorita
# ---------------------------------------------------------------------------


def test_route_followers_are_told_when_bus_departs(client: TestClient, world: World) -> None:
    """Quien sigue la ruta recibe "Salió la ruta"; quien reservó recibe solo "Tu bus ya salió"."""
    fan = follower(client, world)
    # El estudiante con reserva también tiene la ruta en favoritas: no debe recibir dos avisos.
    client.post(f"{API}/riders/me/favourites", headers=auth(world.student), json={"route_id": world.route_id})
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, world, trip_id)
    start(client, world, trip_id)

    departed = inbox(client, fan, "ROUTE_DEPARTED")
    assert len(departed) == 1
    assert departed[0]["title"] == "Salió la ruta Sur - UCE"
    assert departed[0]["data"]["trip_id"] == trip_id
    assert inbox(client, world.student, "ROUTE_DEPARTED") == []
    assert len(inbox(client, world.student, "TRIP_STARTED")) == 1


# ---------------------------------------------------------------------------
# Bus por llegar a la parada
# ---------------------------------------------------------------------------


def test_student_is_told_once_when_bus_is_close(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, world, trip_id)
    start(client, world, trip_id)

    # Lejos: todavía no hay aviso.
    send_position(client, world, trip_id, FAR_FROM_STOP)
    assert inbox(client, world.student, "BUS_APPROACHING") == []

    # Cerca: llega el aviso con el nombre de la parada.
    send_position(client, world, trip_id, NEAR_STOP)
    alerts = inbox(client, world.student, "BUS_APPROACHING")
    assert len(alerts) == 1
    assert alerts[0]["title"] == "Tu bus está a 1 min"
    assert "El Ejido" in alerts[0]["body"]
    assert alerts[0]["data"] == {"trip_id": trip_id, "stop_id": world.stop_ids[1]}

    # Más posiciones cerca no repiten el aviso.
    send_position(client, world, trip_id, NEAR_STOP)
    assert len(inbox(client, world.student, "BUS_APPROACHING")) == 1


def test_student_on_board_is_not_told(client: TestClient, world: World) -> None:
    """Quien ya subió al bus no necesita el aviso de llegada."""
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, world, trip_id)
    start(client, world, trip_id)
    r = client.post(f"{API}/trips/{trip_id}/passengers/{world.student_id}/board", headers=auth(world.driver))
    assert r.status_code == 200, r.text

    send_position(client, world, trip_id, NEAR_STOP)
    assert inbox(client, world.student, "BUS_APPROACHING") == []


# ---------------------------------------------------------------------------
# Estado del bus
# ---------------------------------------------------------------------------


def test_bus_status_rules_and_live_broadcast(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    url = f"{API}/trips/{trip_id}/bus-status"

    # Antes de iniciar solo se puede marcar "Saliendo".
    assert client.put(url, headers=auth(world.driver), json={"status": "FULL"}).status_code == 409
    r = client.put(url, headers=auth(world.driver), json={"status": "DEPARTING"})
    assert r.status_code == 200, r.text
    assert r.json()["bus_status"] == "DEPARTING"

    start(client, world, trip_id)
    with client.websocket_connect(f"{API}/tracking/trips/{trip_id}/live?token={world.student}") as ws:
        r = client.put(url, headers=auth(world.driver), json={"status": "FULL"})
        assert r.status_code == 200, r.text
        message = ws.receive_json()
        assert message["type"] == "bus_status"
        assert message["data"]["status"] == "FULL"

    # El estudiante lo ve también en el detalle del viaje.
    r = client.get(f"{API}/trips/{trip_id}", headers=auth(world.student))
    assert r.json()["bus_status"] == "FULL"
    assert r.json()["bus_status_at"] is not None


def test_only_assigned_driver_changes_bus_status(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    _, _, other_driver = create_driver(
        client, world.admin, "otro.conductor@uce.edu.ec", valid_cedula("171003407"), "LIC-99999"
    )
    url = f"{API}/trips/{trip_id}/bus-status"
    assert client.put(url, headers=auth(other_driver), json={"status": "DEPARTING"}).status_code == 403
    assert client.put(url, headers=auth(world.student), json={"status": "DEPARTING"}).status_code == 403


# ---------------------------------------------------------------------------
# Avisos del conductor
# ---------------------------------------------------------------------------


def test_departing_soon_reaches_passengers_and_followers(client: TestClient, world: World) -> None:
    fan = follower(client, world)
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, world, trip_id)

    r = announce(client, world, trip_id, kind="DEPARTING_SOON")
    assert r.status_code == 200, r.text
    for token in (world.student, fan):
        notices = inbox(client, token, "DRIVER_ANNOUNCEMENT")
        assert len(notices) == 1
        assert notices[0]["title"] == "Tu bus sale en 5 minutos"
        assert notices[0]["data"]["announcement"] == "DEPARTING_SOON"

    # Repetirlo enseguida se bloquea; tras iniciar el viaje ya no aplica.
    assert announce(client, world, trip_id, kind="DEPARTING_SOON").status_code == 409


def test_delay_needs_minutes_and_includes_reason(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, world, trip_id)
    start(client, world, trip_id)

    assert announce(client, world, trip_id, kind="DELAYED").status_code == 422
    r = announce(client, world, trip_id, kind="DELAYED", delay_minutes=15, reason="Choque en Av. América")
    assert r.status_code == 200, r.text
    notice = inbox(client, world.student, "DRIVER_ANNOUNCEMENT")[0]
    assert notice["title"] == "Retraso en la ruta Sur - UCE"
    assert notice["body"] == "El bus va con unos 15 min de retraso: Choque en Av. América."


def test_announcements_follow_trip_status(client: TestClient, world: World) -> None:
    """Llegar a la UCE solo con el viaje en curso; la salida en 5 minutos solo antes de iniciar."""
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    assert announce(client, world, trip_id, kind="ARRIVED_UCE").status_code == 409
    start(client, world, trip_id)
    assert announce(client, world, trip_id, kind="DEPARTING_SOON").status_code == 409
    assert announce(client, world, trip_id, kind="ARRIVED_UCE").status_code == 200


def test_students_cannot_announce(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    r = client.post(f"{API}/trips/{trip_id}/announcements", headers=auth(world.student), json={"kind": "LAST_TRIP"})
    assert r.status_code == 403
