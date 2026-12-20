"""Pruebas del boleto con asiento y del abordaje con QR o código de 6 dígitos.

Pantallas del prototipo: "Reserva confirmada" (boleto), "Conductor/Abordaje QR" y
"Contingencia/Cámara denegada" (validación manual con el código).
"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.contexts.trips.domain.model import (
    QR_PREFIX,
    Trip,
    new_boarding_code,
    parse_boarding_input,
    qr_payload,
)
from app.shared.domain.errors import InvalidValue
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


def reserve(client: TestClient, trip_id: str, token: str, stop_id: str | None = None) -> None:
    """Reserva un asiento en el viaje."""
    body = {"stop_id": stop_id} if stop_id else {}
    r = client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(token), json=body)
    assert r.status_code == 201, r.text


def ticket(client: TestClient, trip_id: str, token: str) -> dict:
    """Boleto del estudiante en el viaje."""
    r = client.get(f"{API}/trips/{trip_id}/ticket", headers=auth(token))
    assert r.status_code == 200, r.text
    return r.json()


def start(client: TestClient, w: World, trip_id: str) -> None:
    """El conductor se conecta e inicia el viaje."""
    r = client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    assert r.status_code == 200, r.text
    pass_pre_trip_check(client, w.driver, trip_id)
    r = client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver))
    assert r.status_code == 200, r.text


def board_by_code(client: TestClient, trip_id: str, token: str, code: str):
    """El conductor valida un boleto."""
    return client.post(f"{API}/trips/{trip_id}/board-by-code", headers=auth(token), json={"code": code})


def new_trip(capacity: int = 3) -> Trip:
    """Viaje del dominio sin pasar por la API (para pruebas unitarias)."""
    now = datetime.now(UTC)
    return Trip.schedule(
        route_id=uuid4(),
        driver_id=uuid4(),
        vehicle_id=uuid4(),
        capacity=capacity,
        departure=now + timedelta(minutes=30),
        now=now,
    )


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


def test_boarding_code_has_six_digits() -> None:
    for _ in range(50):
        code = new_boarding_code()
        assert len(code) == 6 and code.isdigit()


def test_parse_accepts_typed_code_and_qr() -> None:
    trip_id = uuid4()
    assert parse_boarding_input(" 012345 ") == (None, "012345")
    assert parse_boarding_input(qr_payload(trip_id, "987654")) == (trip_id, "987654")


@pytest.mark.parametrize("value", ["12345", "1234567", "abcdef", f"{QR_PREFIX}:no-es-uuid:123456", "OTRO:1:2"])
def test_parse_rejects_bad_input(value: str) -> None:
    with pytest.raises(InvalidValue):
        parse_boarding_input(value)


def test_seats_are_reused_after_cancelling() -> None:
    """Se da el asiento libre más bajo; uno liberado se vuelve a usar."""
    trip = new_trip()
    a, b, c = uuid4(), uuid4(), uuid4()
    assert trip.reserve(a, None, []).seat_number == 1
    assert trip.reserve(b, None, []).seat_number == 2
    trip.cancel_reservation(a)
    assert trip.reserve(c, None, []).seat_number == 1


def test_lower_capacity_moves_passengers_to_existing_seats() -> None:
    """Si el bus pierde asientos, quien tenía uno que ya no existe pasa a uno libre."""
    trip = new_trip(capacity=3)
    a, b, c = uuid4(), uuid4(), uuid4()
    trip.reserve(a, None, [])
    trip.reserve(b, None, [])
    trip.reserve(c, None, [])
    trip.cancel_reservation(a)  # queda libre el asiento 1
    trip.limit_capacity(2)
    seats = sorted(r.seat_number for r in trip.reservations if r.occupies_seat)
    assert seats == [1, 2]


# ---------------------------------------------------------------------------
# Boleto del estudiante
# ---------------------------------------------------------------------------


def test_ticket_shows_seat_stop_code_and_qr(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, trip_id, world.student, world.stop_ids[1])

    data = ticket(client, trip_id, world.student)
    assert data["seat_number"] == 1
    assert data["stop_id"] == world.stop_ids[1]
    assert data["status"] == "RESERVED"
    assert len(data["boarding_code"]) == 6
    assert data["qr_payload"] == f"{QR_PREFIX}:{trip_id}:{data['boarding_code']}"


def test_second_passenger_gets_next_seat(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    other, _ = register_student(client, "segundo@uce.edu.ec")
    reserve(client, trip_id, world.student)
    reserve(client, trip_id, other)
    assert ticket(client, trip_id, other)["seat_number"] == 2


def test_no_ticket_without_reservation(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    assert client.get(f"{API}/trips/{trip_id}/ticket", headers=auth(world.student)).status_code == 404


def test_driver_never_sees_boarding_codes(client: TestClient, world: World) -> None:
    """El código funciona como comprobante: no aparece en la lista de pasajeros."""
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, trip_id, world.student)
    r = client.get(f"{API}/trips/{trip_id}", headers=auth(world.driver))
    assert r.status_code == 200, r.text
    assert r.json()["reservations"][0]["seat_number"] == 1
    assert "boarding_code" not in r.text


# ---------------------------------------------------------------------------
# Abordaje con QR o código
# ---------------------------------------------------------------------------


def test_driver_boards_with_scanned_qr(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, trip_id, world.student)
    start(client, world, trip_id)

    r = board_by_code(client, trip_id, world.driver, ticket(client, trip_id, world.student)["qr_payload"])
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["reservation"]["student_id"] == world.student_id
    assert body["reservation"]["status"] == "BOARDED"
    assert body["reservation"]["seat_number"] == 1
    assert (body["boarded_count"], body["capacity"]) == (1, 2)

    # Escanear de nuevo el mismo boleto avisa que ya está a bordo.
    again = board_by_code(client, trip_id, world.driver, ticket(client, trip_id, world.student)["boarding_code"])
    assert again.status_code == 409


def test_driver_boards_with_typed_code(client: TestClient, world: World) -> None:
    """Sin cámara, el conductor teclea el código que aparece bajo el QR."""
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, trip_id, world.student)
    start(client, world, trip_id)
    code = ticket(client, trip_id, world.student)["boarding_code"]
    assert board_by_code(client, trip_id, world.driver, code).status_code == 200


def test_ticket_from_another_trip_is_rejected(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, trip_id, world.student)
    start(client, world, trip_id)
    code = ticket(client, trip_id, world.student)["boarding_code"]

    r = board_by_code(client, trip_id, world.driver, f"{QR_PREFIX}:{uuid4()}:{code}")
    assert r.status_code == 409
    assert "otro viaje" in r.json()["detail"]


def test_unknown_or_malformed_code(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, trip_id, world.student)
    start(client, world, trip_id)
    real = ticket(client, trip_id, world.student)["boarding_code"]
    wrong = "000000" if real != "000000" else "111111"
    assert board_by_code(client, trip_id, world.driver, wrong).status_code == 404
    assert board_by_code(client, trip_id, world.driver, "abcdef").status_code == 422


def test_cancelled_reservation_code_no_longer_works(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, trip_id, world.student)
    code = ticket(client, trip_id, world.student)["boarding_code"]
    assert client.delete(f"{API}/trips/{trip_id}/reservations/me", headers=auth(world.student)).status_code == 204
    start(client, world, trip_id)
    assert board_by_code(client, trip_id, world.driver, code).status_code == 404


def test_only_the_assigned_driver_validates(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    reserve(client, trip_id, world.student)
    start(client, world, trip_id)
    code = ticket(client, trip_id, world.student)["boarding_code"]
    _, _, other_driver = create_driver(
        client, world.admin, "otro.conductor@uce.edu.ec", valid_cedula("171003407"), "LIC-99999"
    )
    assert board_by_code(client, trip_id, other_driver, code).status_code == 403
    assert board_by_code(client, trip_id, world.student, code).status_code == 403


def test_walk_on_passenger_gets_a_seat(client: TestClient, world: World) -> None:
    """Quien sube sin reservar también recibe asiento (y boleto)."""
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    start(client, world, trip_id)
    r = client.post(f"{API}/trips/{trip_id}/passengers/{world.student_id}/board", headers=auth(world.driver))
    assert r.status_code == 200, r.text
    assert r.json()["seat_number"] == 1
    assert ticket(client, trip_id, world.student)["status"] == "BOARDED"
