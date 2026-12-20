"""Pruebas de las alertas automáticas de la flota (pantalla "Admin/Alertas")."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.contexts.monitoring.application.services import GpsWatchdog
from app.contexts.monitoring.domain.model import AlertKind, VehicleAlert, silent_minutes
from app.contexts.monitoring.infrastructure.adapters import TripsActiveTrips
from app.contexts.monitoring.infrastructure.repository import SqlAlchemyVehicleAlertRepository
from app.shared.domain.errors import BusinessRuleViolation
from app.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork
from tests.conftest import World, auth, pass_pre_trip_check, schedule_trip

# Prefijo de la API.
API = "/api/v1"
# Un punto de la Av. Patria, en Quito.
AV_PATRIA = {"latitude": -0.2065, "longitude": -78.4950}


# ---------------------------------------------------------------------------
# Ayudantes
# ---------------------------------------------------------------------------


def start(client: TestClient, w: World) -> str:
    """Programa e inicia un viaje."""
    trip_id = schedule_trip(client, w, minutes_ahead=10)
    client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    pass_pre_trip_check(client, w.driver, trip_id)
    assert client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver)).status_code == 200
    return trip_id


def position(client: TestClient, w: World, trip_id: str, **extra) -> None:
    """El celular del conductor envía una posición (con velocidad o batería)."""
    r = client.post(
        f"{API}/tracking/trips/{trip_id}/positions", headers=auth(w.driver), json={"location": AV_PATRIA, **extra}
    )
    assert r.status_code == 201, r.text


def alerts(client: TestClient, w: World, **params) -> list[dict]:
    """Alertas que ve la central."""
    r = client.get(f"{API}/monitoring/alerts", headers=auth(w.admin), params=params)
    assert r.status_code == 200, r.text
    return r.json()


def sweep(client: TestClient, minutes_later: float) -> None:
    """Ejecuta la revisión del GPS como si hubieran pasado esos minutos."""
    session = client.app.state.database.session_factory()
    try:
        GpsWatchdog(
            SqlAlchemyVehicleAlertRepository(session),
            TripsActiveTrips(session),
            SqlAlchemyUnitOfWork(session, client.app.state.event_bus),
        ).sweep(datetime.now(UTC) + timedelta(minutes=minutes_later))
    finally:
        session.close()


def admin_inbox(client: TestClient, w: World) -> list[dict]:
    """Avisos de alertas automáticas en la bandeja del administrador."""
    items = client.get(f"{API}/notifications/me", headers=auth(w.admin)).json()["items"]
    return [item for item in items if item["kind"] == "VEHICLE_ALERT"]


def new_alert(kind: AlertKind, value: float) -> VehicleAlert:
    return VehicleAlert.raise_new(vehicle_id=uuid4(), trip_id=None, kind=kind, value=value)


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


def test_open_alert_keeps_the_worst_value() -> None:
    speeding = new_alert(AlertKind.SPEEDING, 60)
    speeding.observe(72)
    speeding.observe(55)
    assert speeding.value == 72
    battery = new_alert(AlertKind.LOW_BATTERY, 18)
    battery.observe(12)
    battery.observe(16)
    assert battery.value == 12


def test_alert_cannot_be_resolved_twice() -> None:
    alert = new_alert(AlertKind.SPEEDING, 60)
    alert.resolve_by(uuid4(), "Hablé con el conductor")
    assert not alert.resolved_automatically
    with pytest.raises(BusinessRuleViolation):
        alert.resolve_by(uuid4())


def test_gps_silence_threshold() -> None:
    now = datetime.now(UTC)
    assert silent_minutes(now - timedelta(minutes=4, seconds=59), now) is None
    assert silent_minutes(now - timedelta(minutes=12), now) == 12.0


# ---------------------------------------------------------------------------
# Exceso de velocidad
# ---------------------------------------------------------------------------


def test_speeding_alert_lifecycle(client: TestClient, world: World) -> None:
    trip_id = start(client, world)

    position(client, world, trip_id, speed_kmh=40)
    assert alerts(client, world) == []

    position(client, world, trip_id, speed_kmh=64)
    position(client, world, trip_id, speed_kmh=70)
    opened = alerts(client, world, status="OPEN")
    assert len(opened) == 1
    alert = opened[0]
    assert alert["kind"] == "SPEEDING"
    assert alert["value"] == 70
    assert alert["unit"] == "km/h"
    assert alert["title"].endswith("· exceso de velocidad")
    assert alert["vehicle_plate"] is not None
    assert alert["trip_id"] == trip_id
    assert alert["location"] == AV_PATRIA

    # La central recibe un solo aviso, aunque la velocidad siguió alta.
    notices = admin_inbox(client, world)
    assert len(notices) == 1
    assert notices[0]["title"] == "Exceso de velocidad"
    assert notices[0]["data"]["alert_id"] == alert["id"]

    # A 48 km/h todavía no se cierra (margen para no abrir y cerrar sin parar); a 40 sí.
    position(client, world, trip_id, speed_kmh=48)
    assert len(alerts(client, world, status="OPEN")) == 1
    position(client, world, trip_id, speed_kmh=40)
    assert alerts(client, world, status="OPEN") == []
    resolved = alerts(client, world, status="RESOLVED")[0]
    assert resolved["resolved_automatically"] is True
    assert resolved["resolved_at"] is not None


def test_new_speeding_after_resolved_opens_another_alert(client: TestClient, world: World) -> None:
    trip_id = start(client, world)
    position(client, world, trip_id, speed_kmh=65)
    position(client, world, trip_id, speed_kmh=30)
    position(client, world, trip_id, speed_kmh=66)
    assert len(alerts(client, world, kind="SPEEDING")) == 2
    assert len(admin_inbox(client, world)) == 2


# ---------------------------------------------------------------------------
# Batería baja
# ---------------------------------------------------------------------------


def test_low_battery_alert(client: TestClient, world: World) -> None:
    trip_id = start(client, world)
    position(client, world, trip_id, battery_pct=15)
    position(client, world, trip_id, battery_pct=12)
    opened = alerts(client, world, status="OPEN")
    assert [(a["kind"], a["value"]) for a in opened] == [("LOW_BATTERY", 12)]

    # Al cargar hasta 25 % sigue abierta; desde 30 % se cierra sola.
    position(client, world, trip_id, battery_pct=25)
    assert len(alerts(client, world, status="OPEN")) == 1
    position(client, world, trip_id, battery_pct=35)
    assert alerts(client, world, status="OPEN") == []


# ---------------------------------------------------------------------------
# GPS sin señal
# ---------------------------------------------------------------------------


def test_gps_lost_when_bus_stops_sending(client: TestClient, world: World) -> None:
    trip_id = start(client, world)
    position(client, world, trip_id, speed_kmh=30)

    # A los 3 minutos todavía no hay alerta; a los 6 sí.
    sweep(client, 3)
    assert alerts(client, world) == []
    sweep(client, 6)
    sweep(client, 9)
    opened = alerts(client, world, status="OPEN")
    assert len(opened) == 1
    assert opened[0]["kind"] == "GPS_LOST"
    assert 8.9 <= opened[0]["value"] <= 9.1
    assert opened[0]["location"] == AV_PATRIA
    assert [n["title"] for n in admin_inbox(client, world)] == ["GPS sin señal"]

    # Vuelve a llegar una posición: la alerta se cierra sola.
    position(client, world, trip_id, speed_kmh=30)
    assert alerts(client, world, status="OPEN") == []


def test_gps_alert_closes_when_trip_ends(client: TestClient, world: World) -> None:
    """Un bus que nunca envió posición también genera la alerta; al terminar el viaje se cierra."""
    trip_id = start(client, world)
    sweep(client, 6)
    assert alerts(client, world, status="OPEN")[0]["location"] is None

    assert client.post(f"{API}/trips/{trip_id}/complete", headers=auth(world.driver)).status_code == 200
    sweep(client, 7)
    assert alerts(client, world, status="OPEN") == []


# ---------------------------------------------------------------------------
# Central
# ---------------------------------------------------------------------------


def test_admin_resolves_alert(client: TestClient, world: World) -> None:
    trip_id = start(client, world)
    position(client, world, trip_id, speed_kmh=80)
    alert_id = alerts(client, world)[0]["id"]

    url = f"{API}/monitoring/alerts/{alert_id}/resolve"
    r = client.post(url, headers=auth(world.admin), json={"note": "Llamé al conductor, ya redujo"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] == "RESOLVED"
    assert body["resolved_automatically"] is False
    assert body["resolution_note"] == "Llamé al conductor, ya redujo"
    assert client.post(url, headers=auth(world.admin), json={}).status_code == 409
    assert client.get(f"{API}/monitoring/alerts/{alert_id}", headers=auth(world.admin)).json()["status"] == "RESOLVED"
    assert client.get(f"{API}/monitoring/alerts/{uuid4()}", headers=auth(world.admin)).status_code == 404


def test_only_admins_see_alerts(client: TestClient, world: World) -> None:
    for token in (world.driver, world.student):
        assert client.get(f"{API}/monitoring/alerts", headers=auth(token)).status_code == 403
