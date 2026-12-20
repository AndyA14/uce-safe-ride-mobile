"""Pruebas de las calificaciones ("Estudiante/Calificar viaje" y la nota del conductor)."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.contexts.ratings.domain.model import RATING_WINDOW, Highlight, RiddenTrip, TripRating
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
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


# ---------------------------------------------------------------------------
# Ayudantes
# ---------------------------------------------------------------------------


def ride(client: TestClient, w: World, students: tuple[str, ...] = ()) -> str:
    """Un viaje completo: los estudiantes reservan, suben, y el conductor lo finaliza."""
    tokens = students or (w.student,)
    trip_id = schedule_trip(client, w, minutes_ahead=10)
    for token in tokens:
        r = client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(token), json={})
        assert r.status_code == 201, r.text
    r = client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    assert r.status_code == 200, r.text
    pass_pre_trip_check(client, w.driver, trip_id)
    assert client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver)).status_code == 200
    for token in tokens:
        assert client.post(f"{API}/trips/{trip_id}/board", headers=auth(token)).status_code == 200
    assert client.post(f"{API}/trips/{trip_id}/complete", headers=auth(w.driver)).status_code == 200
    return trip_id


def rate(client: TestClient, trip_id: str, token: str, **body):
    """El estudiante envía la calificación."""
    return client.post(f"{API}/ratings/trips/{trip_id}", headers=auth(token), json=body)


def finished_ride(days_ago: float = 0) -> RiddenTrip:
    """Viaje terminado hace unos días (para pruebas del dominio)."""
    return RiddenTrip(
        trip_id=uuid4(),
        route_id=uuid4(),
        vehicle_id=uuid4(),
        driver_id=uuid4(),
        finished_at=datetime.now(UTC) - timedelta(days=days_ago),
    )


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("stars", [0, 6])
def test_stars_must_be_between_one_and_five(stars: int) -> None:
    with pytest.raises(InvalidValue):
        TripRating.submit(student_id=uuid4(), ride=finished_ride(), stars=stars)


def test_rating_closes_after_seven_days() -> None:
    TripRating.submit(student_id=uuid4(), ride=finished_ride(RATING_WINDOW.days - 1), stars=5)
    with pytest.raises(BusinessRuleViolation):
        TripRating.submit(student_id=uuid4(), ride=finished_ride(RATING_WINDOW.days + 1), stars=5)


def test_highlights_are_deduplicated_and_blank_comment_dropped() -> None:
    rating = TripRating.submit(
        student_id=uuid4(),
        ride=finished_ride(),
        stars=4,
        highlights=[Highlight.CLEAN_BUS, Highlight.PUNCTUAL, Highlight.CLEAN_BUS],
        comment="   ",
    )
    assert rating.highlights == (Highlight.PUNCTUAL, Highlight.CLEAN_BUS)
    assert rating.comment is None
    assert rating.label == "Muy bueno"


# ---------------------------------------------------------------------------
# Calificar un viaje
# ---------------------------------------------------------------------------


def test_student_rates_a_finished_trip(client: TestClient, world: World) -> None:
    trip_id = ride(client, world)
    r = rate(
        client,
        trip_id,
        world.student,
        stars=4,
        highlights=["PUNCTUAL", "SAFE_DRIVING"],
        comment="Gracias por esperar en la parada",
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["stars"] == 4
    assert body["label"] == "Muy bueno"
    assert body["highlights"] == ["PUNCTUAL", "SAFE_DRIVING"]
    assert body["driver_id"] == world.driver_id

    # Lo puede volver a consultar, pero no calificar dos veces.
    mine = client.get(f"{API}/ratings/trips/{trip_id}/me", headers=auth(world.student))
    assert mine.status_code == 200
    assert mine.json()["comment"] == "Gracias por esperar en la parada"
    again = rate(client, trip_id, world.student, stars=1)
    assert again.status_code == 409
    assert again.json()["detail"] == "Ya calificaste este viaje"


def test_student_who_alighted_can_rate_before_trip_ends(client: TestClient, world: World) -> None:
    """Quien ya se bajó puede calificar aunque el bus siga su ruta."""
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(world.student), json={})
    client.put(f"{API}/drivers/me/availability", headers=auth(world.driver), json={"online": True})
    pass_pre_trip_check(client, world.driver, trip_id)
    client.post(f"{API}/trips/{trip_id}/start", headers=auth(world.driver))
    client.post(f"{API}/trips/{trip_id}/board", headers=auth(world.student))

    # A bordo todavía no.
    assert rate(client, trip_id, world.student, stars=5).status_code == 409
    assert client.post(f"{API}/trips/{trip_id}/alight", headers=auth(world.student)).status_code == 200
    assert rate(client, trip_id, world.student, stars=5).status_code == 201


def test_cannot_rate_trip_not_taken(client: TestClient, world: World) -> None:
    """Quien no subió (no se presentó, o no reservó) no califica."""
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(world.student), json={})
    client.put(f"{API}/drivers/me/availability", headers=auth(world.driver), json={"online": True})
    pass_pre_trip_check(client, world.driver, trip_id)
    client.post(f"{API}/trips/{trip_id}/start", headers=auth(world.driver))
    client.post(f"{API}/trips/{trip_id}/complete", headers=auth(world.driver))

    r = rate(client, trip_id, world.student, stars=5)
    assert r.status_code == 409
    assert "hiciste" in r.json()["detail"]
    assert rate(client, str(uuid4()), world.student, stars=5).status_code == 409


def test_invalid_rating_body(client: TestClient, world: World) -> None:
    trip_id = ride(client, world)
    assert rate(client, trip_id, world.student, stars=6).status_code == 422
    assert rate(client, trip_id, world.student, stars=4, highlights=["RAPIDO"]).status_code == 422
    assert rate(client, trip_id, world.student, stars=4, comment="x" * 281).status_code == 422
    assert client.get(f"{API}/ratings/trips/{trip_id}/me", headers=auth(world.student)).status_code == 404


def test_only_students_rate(client: TestClient, world: World) -> None:
    trip_id = ride(client, world)
    assert rate(client, trip_id, world.driver, stars=5).status_code == 403
    assert rate(client, trip_id, world.admin, stars=5).status_code == 403


# ---------------------------------------------------------------------------
# Nota del conductor
# ---------------------------------------------------------------------------


def test_driver_summary_and_who_reads_comments(client: TestClient, world: World) -> None:
    other, _ = register_student(client, "segunda@uce.edu.ec")
    trip_id = ride(client, world, students=(world.student, other))
    rate(client, trip_id, world.student, stars=5, highlights=["PUNCTUAL", "FRIENDLY"], comment="Excelente")
    rate(client, trip_id, other, stars=4, highlights=["PUNCTUAL"])
    url = f"{API}/ratings/drivers/{world.driver_id}"

    # Un estudiante ve la nota pero no los comentarios.
    public = client.get(url, headers=auth(world.student)).json()
    assert public["count"] == 2
    assert public["average"] == 4.5
    assert public["distribution"] == {"5": 1, "4": 1, "3": 0, "2": 0, "1": 0}
    assert public["highlights"] == {"PUNCTUAL": 2, "SAFE_DRIVING": 0, "FRIENDLY": 1, "CLEAN_BUS": 0}
    assert public["recent"] == []

    # El administrador y el propio conductor sí ven los comentarios, sin saber quién los escribió.
    admin_view = client.get(url, headers=auth(world.admin)).json()
    assert len(admin_view["recent"]) == 2
    mine = client.get(f"{API}/ratings/drivers/me", headers=auth(world.driver))
    assert mine.status_code == 200, mine.text
    comments = [r["comment"] for r in mine.json()["recent"]]
    assert "Excelente" in comments
    assert world.student_id not in mine.text


def test_other_driver_cannot_read_comments(client: TestClient, world: World) -> None:
    trip_id = ride(client, world)
    rate(client, trip_id, world.student, stars=2, comment="Frenó muy brusco")
    _, _, other_driver = create_driver(
        client, world.admin, "otro.conductor@uce.edu.ec", valid_cedula("171003407"), "LIC-99999"
    )
    view = client.get(f"{API}/ratings/drivers/{world.driver_id}", headers=auth(other_driver)).json()
    assert view["count"] == 1
    assert view["recent"] == []


def test_driver_without_ratings_and_unknown_driver(client: TestClient, world: World) -> None:
    empty = client.get(f"{API}/ratings/drivers/{world.driver_id}", headers=auth(world.student)).json()
    assert (empty["count"], empty["average"]) == (0, None)
    assert client.get(f"{API}/ratings/drivers/{uuid4()}", headers=auth(world.student)).status_code == 404
    assert client.get(f"{API}/ratings/drivers/me", headers=auth(world.student)).status_code == 403
