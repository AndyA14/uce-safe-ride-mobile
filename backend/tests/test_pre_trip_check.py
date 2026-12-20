"""Pruebas del chequeo previo del bus (pantalla "Conductor/Chequeo previo")."""

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.contexts.inspections.domain.model import (
    CHECK_VALIDITY,
    CheckResult,
    PreTripCheck,
    SensorStatus,
    VisualItem,
    sensor_status,
)
from app.contexts.inspections.infrastructure.orm import PreTripCheckRecord
from app.shared.domain.errors import InvalidValue
from tests.conftest import World, auth, pass_pre_trip_check, schedule_trip

# Prefijo de la API.
API = "/api/v1"
# Revisión visual sin fallas.
ALL_OK = {"brakes_ok": True, "lights_ok": True, "tires_ok": True}


# ---------------------------------------------------------------------------
# Ayudantes
# ---------------------------------------------------------------------------


def check(client: TestClient, w: World, trip_id: str, **answers):
    """El conductor envía la revisión visual."""
    return client.post(f"{API}/inspections/trips/{trip_id}", headers=auth(w.driver), json={**ALL_OK, **answers})


def status_of(client: TestClient, token: str, trip_id: str) -> dict:
    r = client.get(f"{API}/inspections/trips/{trip_id}", headers=auth(token))
    assert r.status_code == 200, r.text
    return r.json()


def start(client: TestClient, w: World, trip_id: str):
    client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    return client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver))


def install(client: TestClient, w: World, kind: str, serial: str) -> str:
    """Registra un equipo IoT en el bus y devuelve su clave."""
    r = client.post(
        f"{API}/devices",
        headers=auth(w.admin),
        json={"serial_number": serial, "kind": kind, "vehicle_id": w.vehicle_id},
    )
    assert r.status_code == 201, r.text
    return r.json()["api_key"]


def admin_inbox(client: TestClient, w: World) -> list[dict]:
    items = client.get(f"{API}/notifications/me", headers=auth(w.admin)).json()["items"]
    return [item for item in items if item["kind"] == "PRE_TRIP_CHECK_FAILED"]


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


def test_sensor_status_rules() -> None:
    now = datetime.now(UTC)
    assert sensor_status([], now) == (SensorStatus.NOT_INSTALLED, None)
    assert sensor_status([None], now) == (SensorStatus.OFFLINE, None)
    old = now - timedelta(minutes=11)
    assert sensor_status([old], now) == (SensorStatus.OFFLINE, old)
    # Con dos cámaras basta que una esté al día.
    recent = now - timedelta(minutes=2)
    assert sensor_status([old, recent], now) == (SensorStatus.OK, recent)


def test_check_expires_after_validity() -> None:
    performed = datetime.now(UTC) - CHECK_VALIDITY - timedelta(seconds=1)
    c = PreTripCheck.perform(
        trip_id=uuid4(), vehicle_id=uuid4(), driver_id=uuid4(), sensors=[], failed_items=set(), now=performed
    )
    assert c.result is CheckResult.APPROVED
    assert not c.allows_departure()
    assert c.allows_departure(performed + CHECK_VALIDITY)


def test_note_length_is_limited() -> None:
    with pytest.raises(InvalidValue):
        PreTripCheck.perform(
            trip_id=uuid4(),
            vehicle_id=uuid4(),
            driver_id=uuid4(),
            sensors=[],
            failed_items={VisualItem.LIGHTS},
            note="x" * 501,
        )


# ---------------------------------------------------------------------------
# Iniciar el viaje
# ---------------------------------------------------------------------------


def test_trip_cannot_start_without_check(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    r = start(client, world, trip_id)
    assert r.status_code == 409
    assert "chequeo previo" in r.json()["detail"]

    assert check(client, world, trip_id).status_code == 201
    assert start(client, world, trip_id).status_code == 200
    # Con el viaje en curso ya no se hace otro chequeo.
    assert check(client, world, trip_id).status_code == 409


def test_failed_check_blocks_start_and_notifies_central(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    r = check(client, world, trip_id, lights_ok=False, brakes_ok=False, note="Luz de freno quemada")
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["result"] == "REJECTED"
    assert body["failed_items"] == ["BRAKES", "LIGHTS"]
    assert body["allows_departure"] is False

    assert start(client, world, trip_id).status_code == 409
    notices = admin_inbox(client, world)
    assert len(notices) == 1
    assert notices[0]["title"] == "Bus no apto para salir"
    assert "frenos y luces" in notices[0]["body"]
    assert notices[0]["data"]["trip_id"] == trip_id

    # Después de corregir la falla, repite el chequeo: cuenta el último.
    assert check(client, world, trip_id).json()["result"] == "APPROVED"
    assert start(client, world, trip_id).status_code == 200


def test_expired_check_must_be_repeated(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    check_id = check(client, world, trip_id).json()["id"]
    # Se simula que el chequeo se hizo hace 61 minutos.
    with client.app.state.database.session_factory() as session:
        record = session.get(PreTripCheckRecord, UUID(check_id))
        record.performed_at = datetime.now(UTC) - CHECK_VALIDITY - timedelta(minutes=1)
        session.commit()
    r = start(client, world, trip_id)
    assert r.status_code == 409
    assert "venció" in r.json()["detail"]
    assert status_of(client, world.driver, trip_id)["can_start"] is False


# ---------------------------------------------------------------------------
# Sensores
# ---------------------------------------------------------------------------


def test_sensors_come_from_iot_devices(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    # Sin equipos instalados: solo cuenta la revisión visual.
    empty = status_of(client, world.driver, trip_id)
    assert {s["status"] for s in empty["sensors"]} == {"NOT_INSTALLED"}
    assert (empty["ready"], empty["total"]) == (0, 1)

    camera_key = install(client, world, "CAMERA", "CAM-0001")
    install(client, world, "SPEED_SENSOR", "SPD-0001")
    # La cámara da señal de vida; el sensor de velocidad nunca respondió.
    assert client.post(f"{API}/devices/telemetry/heartbeat", headers={"X-Device-Key": camera_key}).status_code == 204

    now = status_of(client, world.driver, trip_id)
    sensors = {s["kind"]: s for s in now["sensors"]}
    assert sensors["CAMERA"]["status"] == "OK"
    assert sensors["CAMERA"]["label"] == "Cámara de cabina"
    assert sensors["SPEED_SENSOR"]["status"] == "OFFLINE"
    assert sensors["GPS"]["status"] == "NOT_INSTALLED"
    assert (now["ready"], now["total"], now["can_start"]) == (1, 3, False)

    # Un sensor caído es advertencia: el chequeo se aprueba igual y el viaje puede salir.
    done = check(client, world, trip_id).json()
    assert done["result"] == "APPROVED"
    assert done["warnings"] == ["SPEED_SENSOR"]
    after = status_of(client, world.driver, trip_id)
    assert (after["ready"], after["total"], after["can_start"]) == (2, 3, True)
    assert after["latest_check"]["id"] == done["id"]


def test_heartbeat_rejects_unknown_key(client: TestClient) -> None:
    r = client.post(f"{API}/devices/telemetry/heartbeat", headers={"X-Device-Key": "clave-falsa"})
    assert r.status_code == 401


# ---------------------------------------------------------------------------
# Permisos e historial
# ---------------------------------------------------------------------------


def test_only_assigned_driver_performs_check(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    student = client.post(f"{API}/inspections/trips/{trip_id}", headers=auth(world.student), json=ALL_OK)
    assert student.status_code == 403
    assert client.get(f"{API}/inspections/trips/{trip_id}", headers=auth(world.student)).status_code == 403
    # La central puede ver el estado, pero no hacer el chequeo por el conductor.
    assert status_of(client, world.admin, trip_id)["latest_check"] is None
    assert client.post(f"{API}/inspections/trips/{trip_id}", headers=auth(world.admin), json=ALL_OK).status_code == 403
    assert client.get(f"{API}/inspections/trips/{uuid4()}", headers=auth(world.admin)).status_code == 404


def test_central_sees_check_history(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    check(client, world, trip_id, tires_ok=False)
    pass_pre_trip_check(client, world.driver, trip_id)

    history = client.get(f"{API}/inspections", headers=auth(world.admin)).json()
    assert [c["result"] for c in history] == ["APPROVED", "REJECTED"]
    rejected = client.get(f"{API}/inspections", headers=auth(world.admin), params={"result": "REJECTED"}).json()
    assert [c["failed_items"] for c in rejected] == [["TIRES"]]
    assert client.get(f"{API}/inspections", headers=auth(world.driver)).status_code == 403
