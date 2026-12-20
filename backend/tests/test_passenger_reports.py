"""Pruebas de los reportes de pasajeros, las suspensiones y las apelaciones."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.contexts.conduct.domain.model import (
    AiConfidence,
    Appeal,
    PassengerReport,
    ReportReason,
    Suspension,
)
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from tests.conftest import World, auth, create_driver, register_student, schedule_trip, valid_cedula

# Prefijo de la API.
API = "/api/v1"
NOW = datetime(2026, 12, 17, 11, 31, tzinfo=UTC)
APPEAL_TEXT = "No estaba en estado etílico, tomaba un medicamento recetado por el médico."


def new_report(**data) -> PassengerReport:
    base = {
        "student_id": uuid4(),
        "reporter_id": uuid4(),
        "trip_id": uuid4(),
        "route_id": uuid4(),
        "vehicle_id": uuid4(),
        "reason": ReportReason.DRUNK,
    }
    return PassengerReport.file(**{**base, **data})


def inbox(client: TestClient, token: str, kind: str) -> list[dict]:
    items = client.get(f"{API}/notifications/me", headers=auth(token)).json()["items"]
    return [item for item in items if item["kind"] == kind]


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


def test_report_rules() -> None:
    with pytest.raises(InvalidValue):
        new_report(reason=ReportReason.OTHER)
    assert new_report(reason=ReportReason.OTHER, note="Fumaba dentro del bus").note == "Fumaba dentro del bus"
    # La sugerencia de la IA siempre va con su confianza.
    with pytest.raises(InvalidValue):
        new_report(ai_suggestion=ReportReason.DRUNK)
    report = new_report(ai_suggestion=ReportReason.DRUNK, ai_confidence=AiConfidence.MEDIUM)
    assert [type(e).__name__ for e in report.pull_events()] == ["PassengerReported"]
    report.dismiss(uuid4(), None, NOW)
    # Un reporte se revisa una sola vez.
    with pytest.raises(BusinessRuleViolation):
        report.warn(uuid4(), None, NOW)


def test_suspension_window_and_appeal() -> None:
    report = new_report()
    suspension = report.suspend(uuid4(), 7, "Primer reporte grave", NOW)
    assert suspension.ends_at == NOW + timedelta(days=7)
    assert suspension.is_active(NOW + timedelta(days=6, hours=23))
    assert not suspension.is_active(NOW + timedelta(days=7))
    with pytest.raises(InvalidValue):
        new_report().suspend(uuid4(), 31, None, NOW)

    with pytest.raises(InvalidValue):
        Appeal.submit(suspension, "Fue un error", NOW)
    appeal = Appeal.submit(suspension, APPEAL_TEXT, NOW + timedelta(hours=1))
    assert appeal.review_due_at == NOW + timedelta(hours=49)
    appeal.resolve(suspension, True, uuid4(), None, NOW + timedelta(hours=5))
    # Aceptarla levanta la suspensión.
    assert not suspension.is_active(NOW + timedelta(hours=6))
    with pytest.raises(BusinessRuleViolation):
        appeal.resolve(suspension, False, uuid4(), None, NOW + timedelta(hours=6))


def test_cannot_appeal_finished_suspension() -> None:
    suspension = Suspension(
        student_id=uuid4(), report_id=uuid4(), reason=ReportReason.DAMAGE, days=1, decided_by=uuid4(), starts_at=NOW
    )
    with pytest.raises(BusinessRuleViolation):
        Appeal.submit(suspension, APPEAL_TEXT, NOW + timedelta(days=2))


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------


@pytest.fixture
def reported(client: TestClient, world: World) -> tuple[str, str]:
    """Viaje con Ana reservada y reportada por estado etílico. Devuelve (viaje, reporte)."""
    trip_id = schedule_trip(client, world, minutes_ahead=30)
    assert client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(world.student), json={}).status_code == 201
    card = client.get(f"{API}/conduct/trips/{trip_id}/passengers/{world.student_id}", headers=auth(world.driver))
    assert card.status_code == 200, card.text
    assert card.json()["name"] == "Ana Pérez"
    assert card.json()["summary"].endswith("sin reportes previos")
    r = client.post(
        f"{API}/conduct/trips/{trip_id}/reports",
        headers=auth(world.driver),
        json={
            "student_id": world.student_id,
            "reason": "DRUNK",
            "ai_suggestion": "DRUNK",
            "ai_confidence": "MEDIUM",
            "boarding_denied": True,
        },
    )
    assert r.status_code == 201, r.text
    return trip_id, r.json()["id"]


def test_driver_reports_and_security_is_notified(client: TestClient, world: World, reported) -> None:
    trip_id, _ = reported
    reports = client.get(f"{API}/conduct/reports?status_filter=PENDING", headers=auth(world.admin)).json()
    assert len(reports) == 1
    assert reports[0]["title"] == "Ana Pérez · Estado etílico"
    assert reports[0]["detail"].startswith("Bus PBA-1234 · ")
    assert reports[0]["context"] == "IA: confianza media · primer reporte"
    assert client.get(f"{API}/conduct/overview", headers=auth(world.admin)).json() == {
        "pending_reports": 1,
        "active_suspensions": 0,
    }
    assert [n["title"] for n in inbox(client, world.admin, "PASSENGER_REPORTED")] == ["Nuevo reporte de pasajero"]
    # Uno por pasajero y viaje.
    again = {"student_id": world.student_id, "reason": "DAMAGE"}
    r = client.post(f"{API}/conduct/trips/{trip_id}/reports", headers=auth(world.driver), json=again)
    assert r.status_code == 409


def test_only_assigned_driver_reports_own_passengers(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=30)
    client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(world.student), json={})
    _, _, other = create_driver(client, world.admin, "otro.conductor@uce.edu.ec", valid_cedula("171234567"), "LIC-77")
    body = {"student_id": world.student_id, "reason": "AGGRESSION"}
    url = f"{API}/conduct/trips/{trip_id}/reports"
    assert client.post(url, headers=auth(other), json=body).status_code == 403
    luis, luis_id = register_student(client, "luis.mora@uce.edu.ec", "Luis Mora")
    stranger = {"student_id": luis_id, "reason": "AGGRESSION"}
    assert client.post(url, headers=auth(world.driver), json=stranger).status_code == 404
    assert client.post(url, headers=auth(luis), json=body).status_code == 403


def test_suspension_blocks_reservations_until_appeal_is_accepted(client: TestClient, world: World, reported) -> None:
    _, report_id = reported
    r = client.post(f"{API}/conduct/reports/{report_id}/suspend", headers=auth(world.admin), json={"days": 7})
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "SUSPENDED"
    assert client.get(f"{API}/conduct/overview", headers=auth(world.admin)).json()["active_suspensions"] == 1
    assert [n["title"] for n in inbox(client, world.student, "ACCOUNT_SUSPENDED")] == ["Tu cuenta está suspendida"]

    # Suspendida: ve rutas y horarios, pero no puede reservar.
    other_trip = schedule_trip(client, world, minutes_ahead=180)
    r = client.post(f"{API}/trips/{other_trip}/reservations", headers=auth(world.student), json={})
    assert r.status_code == 409
    assert "suspendida" in r.json()["detail"]

    status = client.get(f"{API}/conduct/me", headers=auth(world.student)).json()
    assert status["suspended"] is True
    assert status["headline"] == "Tu cuenta está suspendida 7 días"
    assert status["report_detail"].startswith("Estado etílico al abordar · Bus PBA-1234")
    assert status["can_appeal"] is True

    r = client.post(f"{API}/conduct/me/appeal", headers=auth(world.student), json={"text": APPEAL_TEXT})
    assert r.status_code == 201, r.text
    appeal_id = r.json()["id"]
    again = client.post(f"{API}/conduct/me/appeal", headers=auth(world.student), json={"text": APPEAL_TEXT})
    assert again.status_code == 409
    assert len(inbox(client, world.admin, "APPEAL_SUBMITTED")) == 1
    pending = client.get(f"{API}/conduct/appeals?status_filter=PENDING", headers=auth(world.admin)).json()
    assert [a["id"] for a in pending] == [appeal_id]

    url = f"{API}/conduct/appeals/{appeal_id}/resolve"
    assert client.post(url, headers=auth(world.admin), json={"accepted": True}).json()["status"] == "ACCEPTED"
    assert client.get(f"{API}/conduct/me", headers=auth(world.student)).json()["suspended"] is False
    assert client.get(f"{API}/conduct/overview", headers=auth(world.admin)).json()["active_suspensions"] == 0
    resolved = inbox(client, world.student, "APPEAL_RESOLVED")
    assert resolved[0]["data"]["accepted"] == "true"


def test_warn_and_dismiss(client: TestClient, world: World, reported) -> None:
    _, report_id = reported
    r = client.post(f"{API}/conduct/reports/{report_id}/warn", headers=auth(world.admin), json={"note": "Primera vez"})
    assert r.json()["status"] == "WARNED"
    assert len(inbox(client, world.student, "CONDUCT_WARNING")) == 1
    # Ya revisado: no se puede suspender después.
    url = f"{API}/conduct/reports/{report_id}/suspend"
    assert client.post(url, headers=auth(world.admin), json={"days": 3}).status_code == 409
    assert client.get(f"{API}/conduct/me", headers=auth(world.student)).json() == {
        "suspended": False,
        "ends_at": None,
        "days": None,
        "headline": None,
        "explanation": None,
        "report_title": None,
        "report_detail": None,
        "appeal": None,
        "can_appeal": False,
    }
    assert (
        client.post(f"{API}/conduct/me/appeal", headers=auth(world.student), json={"text": APPEAL_TEXT}).status_code
        == 409
    )


def test_conduct_permissions(client: TestClient, world: World) -> None:
    for path in ("/conduct/overview", "/conduct/reports", "/conduct/appeals"):
        assert client.get(f"{API}{path}", headers=auth(world.student)).status_code == 403
        assert client.get(f"{API}{path}", headers=auth(world.driver)).status_code == 403
    assert client.get(f"{API}/conduct/me", headers=auth(world.driver)).status_code == 403
    missing = f"{API}/conduct/reports/{uuid4()}/dismiss"
    assert client.post(missing, headers=auth(world.admin), json={}).status_code == 404
