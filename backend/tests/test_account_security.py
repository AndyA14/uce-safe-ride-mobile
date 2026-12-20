"""Pruebas de la seguridad de la cuenta: bloqueo por intentos fallidos y renovación de sesión."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.contexts.identity.domain.sessions import (
    LOCKOUT_DURATION,
    MAX_FAILED_LOGINS,
    LoginThrottle,
)
from app.contexts.identity.infrastructure.orm import LoginThrottleRecord
from app.shared.domain.errors import TooManyAttempts
from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD, auth, register_student

# Prefijo de la API.
API = "/api/v1"
# Estudiante de las pruebas.
EMAIL = "sofia.vera@uce.edu.ec"
PASSWORD = "Clave12345"


# ---------------------------------------------------------------------------
# Ayudantes
# ---------------------------------------------------------------------------


def login(client: TestClient, password: str = PASSWORD, email: str = EMAIL):
    return client.post(f"{API}/auth/login", json={"email": email, "password": password})


def refresh(client: TestClient, token: str):
    return client.post(f"{API}/auth/refresh", json={"refresh_token": token})


@pytest.fixture
def student(client: TestClient) -> str:
    register_student(client, EMAIL, "Sofía Vera")
    return EMAIL


# ---------------------------------------------------------------------------
# Dominio
# ---------------------------------------------------------------------------


def test_throttle_locks_after_max_failures_in_window() -> None:
    now = datetime.now(UTC)
    throttle = LoginThrottle(email=EMAIL)
    for _ in range(MAX_FAILED_LOGINS - 1):
        assert throttle.register_failure(now) is False
    assert throttle.register_failure(now) is True
    with pytest.raises(TooManyAttempts) as error:
        throttle.ensure_not_locked(now)
    assert error.value.retry_after_seconds > 0
    # Pasado el bloqueo se puede volver a intentar.
    throttle.ensure_not_locked(now + LOCKOUT_DURATION)


def test_old_failures_do_not_count() -> None:
    start = datetime.now(UTC)
    throttle = LoginThrottle(email=EMAIL)
    for _ in range(MAX_FAILED_LOGINS - 1):
        throttle.register_failure(start)
    # El quinto fallo llega fuera de la ventana: empieza a contar de nuevo.
    assert throttle.register_failure(start + timedelta(minutes=16)) is False
    assert throttle.failed_count == 1


# ---------------------------------------------------------------------------
# Bloqueo
# ---------------------------------------------------------------------------


def test_lockout_after_five_wrong_passwords(client: TestClient, student: str) -> None:
    for _ in range(MAX_FAILED_LOGINS - 1):
        assert login(client, "Incorrecta1").status_code == 401
    fifth = login(client, "Incorrecta1")
    assert fifth.status_code == 429
    assert int(fifth.headers["Retry-After"]) > 0
    assert "15 min" in fifth.json()["detail"]
    # Bloqueado incluso con la contraseña correcta.
    assert login(client).status_code == 429


def test_success_clears_failures(client: TestClient, student: str) -> None:
    for _ in range(MAX_FAILED_LOGINS - 1):
        login(client, "Incorrecta1")
    assert login(client).status_code == 200
    # Los fallos anteriores se olvidaron: hace falta otra tanda completa para bloquear.
    for _ in range(MAX_FAILED_LOGINS - 1):
        assert login(client, "Incorrecta1").status_code == 401


def test_unknown_emails_are_throttled_too(client: TestClient) -> None:
    """Un correo que no existe se bloquea igual: así no se puede averiguar qué cuentas existen."""
    for _ in range(MAX_FAILED_LOGINS - 1):
        assert login(client, email="nadie@uce.edu.ec").status_code == 401
    assert login(client, email="nadie@uce.edu.ec").status_code == 429


def test_lock_expires(client: TestClient, student: str) -> None:
    for _ in range(MAX_FAILED_LOGINS):
        login(client, "Incorrecta1")
    # Se simula que el bloqueo terminó.
    with client.app.state.database.session_factory() as session:
        session.get(LoginThrottleRecord, EMAIL).locked_until = datetime.now(UTC) - timedelta(seconds=1)
        session.commit()
    assert login(client).status_code == 200


# ---------------------------------------------------------------------------
# Renovación de la sesión
# ---------------------------------------------------------------------------


def test_login_returns_short_access_and_refresh_token(client: TestClient, student: str) -> None:
    body = login(client).json()
    assert body["expires_in"] == 15 * 60
    assert body["refresh_expires_in"] == 30 * 24 * 3600
    assert len(body["refresh_token"]) > 20


def test_refresh_rotates_tokens(client: TestClient, student: str) -> None:
    first = login(client).json()
    r = refresh(client, first["refresh_token"])
    assert r.status_code == 200, r.text
    second = r.json()
    assert second["refresh_token"] != first["refresh_token"]
    assert client.get(f"{API}/auth/me", headers=auth(second["access_token"])).status_code == 200
    assert refresh(client, second["refresh_token"]).status_code == 200


def test_reused_refresh_token_kills_the_session(client: TestClient, student: str) -> None:
    first = login(client).json()["refresh_token"]
    second = refresh(client, first).json()["refresh_token"]
    # Alguien vuelve a usar el primero (ya canjeado): se corta toda la sesión.
    assert refresh(client, first).status_code == 401
    assert refresh(client, second).status_code == 401


def test_logout_revokes_only_that_session(client: TestClient, student: str) -> None:
    phone = login(client).json()["refresh_token"]
    tablet = login(client).json()["refresh_token"]
    assert client.post(f"{API}/auth/logout", json={"refresh_token": phone}).status_code == 204
    assert refresh(client, phone).status_code == 401
    assert refresh(client, tablet).status_code == 200
    # Cerrar con un token que ya no sirve no da error.
    assert client.post(f"{API}/auth/logout", json={"refresh_token": phone}).status_code == 204


def test_password_change_revokes_sessions(client: TestClient, student: str) -> None:
    session = login(client).json()
    r = client.post(
        f"{API}/auth/me/password",
        headers=auth(session["access_token"]),
        json={"current_password": PASSWORD, "new_password": "NuevaClave123"},
    )
    assert r.status_code == 204, r.text
    assert refresh(client, session["refresh_token"]).status_code == 401


def test_deactivated_user_cannot_refresh(client: TestClient, student: str) -> None:
    session = login(client).json()
    admin = login(client, ADMIN_PASSWORD, ADMIN_EMAIL).json()["access_token"]
    user_id = session["user"]["id"]
    r = client.patch(f"{API}/users/{user_id}/status", headers=auth(admin), json={"is_active": False})
    assert r.status_code == 200, r.text
    assert refresh(client, session["refresh_token"]).status_code == 401
    assert refresh(client, "x" * 40).status_code == 401
