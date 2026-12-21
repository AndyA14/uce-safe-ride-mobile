"""Pruebas de paradas cercanas y de la sección "Para ti"."""

from fastapi.testclient import TestClient

from tests.conftest import World, auth, schedule_trip

# Prefijo de la API.
API = "/api/v1"
# Un punto a unos 80 m de la parada El Ejido del mundo de pruebas.
NEAR_EJIDO = {"lat": -0.2090, "lng": -78.4990}


def test_nearby_stops_sorted_with_walk_time_and_routes(client: TestClient, world: World) -> None:
    near = client.get(f"{API}/stops/nearby", headers=auth(world.student), params=NEAR_EJIDO).json()
    assert [n["stop"]["name"] for n in near] == ["El Ejido"]
    assert near[0]["distance_m"] < 100
    assert near[0]["walk_minutes"] == 1
    assert [r["id"] for r in near[0]["routes"]] == [world.route_id]

    wider = client.get(f"{API}/stops/nearby", headers=auth(world.student), params={**NEAR_EJIDO, "radius_m": 3000})
    names = [n["stop"]["name"] for n in wider.json()]
    assert names[:2] == ["El Ejido", "UCE Ciudadela"]
    distances = [n["distance_m"] for n in wider.json()]
    assert distances == sorted(distances)
    # Desde la UCE el orden se invierte: primero la parada de la UCE.
    near_uce = {"lat": -0.1992, "lng": -78.5041, "radius_m": 3000}
    from_uce = client.get(f"{API}/stops/nearby", headers=auth(world.student), params=near_uce).json()
    assert [n["stop"]["name"] for n in from_uce][:2] == ["UCE Ciudadela", "El Ejido"]


def test_stops_without_routes_are_not_suggested(client: TestClient, world: World) -> None:
    lonely = {"name": "Parada sin rutas", "location": {"latitude": -0.2091, "longitude": -78.4991}}
    assert client.post(f"{API}/stops", headers=auth(world.admin), json=lonely).status_code == 201
    near = client.get(f"{API}/stops/nearby", headers=auth(world.student), params=NEAR_EJIDO).json()
    assert "Parada sin rutas" not in [n["stop"]["name"] for n in near]
    bad = client.get(f"{API}/stops/nearby", headers=auth(world.student), params={"lat": 91, "lng": 0})
    assert bad.status_code == 422


def test_for_you_shows_next_departure_of_favourite_route(client: TestClient, world: World) -> None:
    # Sin favoritas, sin historial y sin ubicación no hay nada que sugerir.
    assert client.get(f"{API}/riders/me/for-you", headers=auth(world.student)).json() == []

    later = schedule_trip(client, world, minutes_ahead=180)
    sooner = schedule_trip(client, world, minutes_ahead=40)
    fav = client.post(
        f"{API}/riders/me/favourites", headers=auth(world.student), json={"route_id": world.route_id, "alias": "Casa"}
    )
    assert fav.status_code == 201, fav.text

    cards = client.get(f"{API}/riders/me/for-you", headers=auth(world.student)).json()
    # Una sola tarjeta por ruta: la salida más próxima.
    assert [c["trip_id"] for c in cards] == [sooner]
    assert later not in [c["trip_id"] for c in cards]
    assert cards[0]["reason"] == "FAVOURITE"
    assert cards[0]["reason_text"] == "Tu ruta favorita «Casa»"
    assert cards[0]["available_seats"] > 0


def test_for_you_uses_location_when_given(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=40)
    cards = client.get(f"{API}/riders/me/for-you", headers=auth(world.student), params=NEAR_EJIDO).json()
    assert [c["trip_id"] for c in cards] == [trip_id]
    assert cards[0]["reason"] == "NEARBY"
    assert cards[0]["reason_text"] == "Pasa por El Ejido, a 1 min de ti"
    assert cards[0]["stop_id"] == world.stop_ids[1]
    # Lejos de todas las paradas no se sugiere nada.
    far = client.get(f"{API}/riders/me/for-you", headers=auth(world.student), params={"lat": -2.0, "lng": -79.9})
    assert far.json() == []


def test_favourite_wins_over_nearby_and_only_students(client: TestClient, world: World) -> None:
    schedule_trip(client, world, minutes_ahead=40)
    client.post(f"{API}/riders/me/favourites", headers=auth(world.student), json={"route_id": world.route_id})
    cards = client.get(f"{API}/riders/me/for-you", headers=auth(world.student), params=NEAR_EJIDO).json()
    assert [c["reason"] for c in cards] == ["FAVOURITE"]
    assert client.get(f"{API}/riders/me/for-you", headers=auth(world.driver)).status_code == 403


def test_frequent_routes_need_two_trips() -> None:
    """Prueba del servicio sin base: el motivo "frecuente" pide al menos dos viajes."""
    from datetime import UTC, datetime
    from types import SimpleNamespace
    from uuid import uuid4

    from app.contexts.riders.application.for_you import Departure, ForYouService

    often, once = uuid4(), uuid4()
    usage = [SimpleNamespace(route_id=often, trips=6), SimpleNamespace(route_id=once, trips=1)]
    profile = SimpleNamespace(favourites=[], most_used_routes=lambda limit: usage)
    riders = SimpleNamespace(profile=lambda _student: profile)
    when = datetime(2027, 1, 4, 12, tzinfo=UTC)
    departures = SimpleNamespace(
        next_with_seats=lambda ids, _hours: {
            r: Departure(trip_id=uuid4(), route_id=r, route_name="R", departure=when, available_seats=3) for r in ids
        }
    )
    service = ForYouService(riders, departures, SimpleNamespace(near=lambda *_: []))
    cards = service.suggestions(uuid4())
    assert [(c.departure.route_id, c.reason) for c in cards] == [(often, "FREQUENT")]
    assert cards[0].reason_text == "Viajas seguido en esta ruta (6 viajes)"
