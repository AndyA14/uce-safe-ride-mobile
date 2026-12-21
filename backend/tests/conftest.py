import os
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from app.main import create_app
from app.shared.config import Settings

ADMIN_EMAIL = "admin@uce.edu.ec"
ADMIN_PASSWORD = "Admin12345"

# Base de las pruebas: SQLite en memoria por defecto. En CI, TEST_DATABASE_URL apunta a un
# PostgreSQL de prueba, el mismo motor que se usa en producción.
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "sqlite://")


def valid_cedula(prefix: str = "171003406") -> str:
    total = 0
    for index, char in enumerate(prefix):
        product = int(char) * (2 if index % 2 == 0 else 1)
        total += product - 9 if product > 9 else product
    return prefix + str((10 - total % 10) % 10)


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _empty_postgres(url: str) -> None:
    """Borra todo lo que dejó la prueba anterior (tablas, tipos e índices)."""
    engine = create_engine(url)
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    engine.dispose()


@pytest.fixture
def database_url() -> str:
    """URL de una base vacía para la prueba.

    SQLite en memoria ya empieza vacía en cada prueba; PostgreSQL se reutiliza y se vacía antes.
    """
    if not TEST_DATABASE_URL.startswith("sqlite"):
        _empty_postgres(TEST_DATABASE_URL)
    return TEST_DATABASE_URL


@contextmanager
def running(app: FastAPI) -> Iterator[TestClient]:
    """Arranca la app para la prueba y cierra sus conexiones al terminar.

    Sin cerrarlas, cada prueba dejaría conexiones abiertas en PostgreSQL hasta agotar el límite.
    """
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.state.database.engine.dispose()


@pytest.fixture
def client(database_url: str) -> Iterator[TestClient]:
    settings = Settings(
        database_url=database_url,
        jwt_secret_key="test-secret-key-with-at-least-32-bytes!!",
        bootstrap_admin_email=ADMIN_EMAIL,
        bootstrap_admin_password=ADMIN_PASSWORD,
        _env_file=None,
    )
    with running(create_app(settings)) as test_client:
        yield test_client


def login(client: TestClient, email: str, password: str) -> str:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


@dataclass
class World:
    admin: str
    route_id: str
    stop_ids: list[str]
    vehicle_id: str
    driver_id: str
    driver_user_id: str
    driver: str
    student: str
    student_id: str


def register_student(client: TestClient, email: str, name: str = "Estudiante Prueba") -> tuple[str, str]:
    response = client.post("/api/v1/auth/register", json={"email": email, "full_name": name, "password": "Clave12345"})
    assert response.status_code == 201, response.text
    return login(client, email, "Clave12345"), response.json()["id"]


def create_driver(client: TestClient, admin: str, email: str, cedula: str, license_number: str) -> tuple[str, str, str]:
    user = client.post(
        "/api/v1/users",
        headers=auth(admin),
        json={"email": email, "full_name": "Conductor Prueba", "password": "Clave12345", "role": "DRIVER"},
    )
    assert user.status_code == 201, user.text
    driver = client.post(
        "/api/v1/drivers",
        headers=auth(admin),
        json={
            "user_id": user.json()["id"],
            "full_name": "Conductor Prueba",
            "national_id": cedula,
            "license_number": license_number,
            "license_expires_on": str(date.today() + timedelta(days=365)),
        },
    )
    assert driver.status_code == 201, driver.text
    return driver.json()["id"], user.json()["id"], login(client, email, "Clave12345")


@pytest.fixture
def world(client: TestClient) -> World:
    admin = login(client, ADMIN_EMAIL, ADMIN_PASSWORD)
    stops = []
    for name, lat, lng in [
        ("Terminal Quitumbe", -0.2985, -78.5562),
        ("El Ejido", -0.2085, -78.4995),
        ("UCE Ciudadela", -0.1990, -78.5040),
    ]:
        r = client.post(
            "/api/v1/stops",
            headers=auth(admin),
            json={"name": name, "location": {"latitude": lat, "longitude": lng}},
        )
        assert r.status_code == 201, r.text
        stops.append(r.json()["id"])
    route = client.post(
        "/api/v1/routes",
        headers=auth(admin),
        json={"name": "Sur - UCE", "origin": "Quitumbe", "destination": "UCE", "stop_ids": stops},
    )
    assert route.status_code == 201, route.text
    vehicle = client.post("/api/v1/vehicles", headers=auth(admin), json={"plate": "PBA-1234", "capacity": 2})
    assert vehicle.status_code == 201, vehicle.text
    driver_id, driver_user_id, driver = create_driver(
        client, admin, "conductor@uce.edu.ec", valid_cedula(), "LIC-12345"
    )
    student, student_id = register_student(client, "ana.perez@uce.edu.ec", "Ana Pérez")
    return World(
        admin=admin,
        route_id=route.json()["id"],
        stop_ids=stops,
        vehicle_id=vehicle.json()["id"],
        driver_id=driver_id,
        driver_user_id=driver_user_id,
        driver=driver,
        student=student,
        student_id=student_id,
    )


def schedule_trip(client: TestClient, w: World, minutes_ahead: int = 30, departure: datetime | None = None) -> str:
    departure = departure or datetime.now(UTC) + timedelta(minutes=minutes_ahead)
    response = client.post(
        "/api/v1/trips",
        headers=auth(w.admin),
        json={
            "route_id": w.route_id,
            "driver_id": w.driver_id,
            "vehicle_id": w.vehicle_id,
            "departure": departure.isoformat(),
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def pass_pre_trip_check(client: TestClient, driver_token: str, trip_id: str) -> None:
    """El conductor hace el chequeo previo sin fallas (requisito para iniciar el viaje)."""
    response = client.post(
        f"/api/v1/inspections/trips/{trip_id}",
        headers=auth(driver_token),
        json={"brakes_ok": True, "lights_ok": True, "tires_ok": True},
    )
    assert response.status_code == 201, response.text
