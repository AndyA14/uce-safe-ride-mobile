"""Pruebas de recuperar la contraseña (pantalla "Auth/Recuperar contraseña")."""

import logging
from collections.abc import Iterator
from datetime import timedelta
from urllib.parse import parse_qs, urlparse
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.contexts.identity.application.ports import PasswordResetMail
from app.contexts.identity.domain.model import (
    MAX_RESET_REQUESTS,
    PASSWORD_RESET_TTL,
    PasswordReset,
    hash_reset_token,
)
from app.contexts.identity.infrastructure.mailer import LogPasswordResetMailer, build_message
from app.main import create_app
from app.shared.config import Settings
from app.shared.domain.errors import InvalidValue
from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD, auth, login, register_student, running

# Prefijo de la API.
API = "/api/v1"
# Correo y contraseña del estudiante de las pruebas.
EMAIL = "andres.aucancela@uce.edu.ec"
OLD_PASSWORD = "Clave12345"
NEW_PASSWORD = "NuevaClave2026"


class FakeMailer:
    """Guarda los correos en una lista en lugar de enviarlos."""

    def __init__(self) -> None:
        self.sent: list[PasswordResetMail] = []

    def send(self, mail: PasswordResetMail) -> None:
        self.sent.append(mail)


@pytest.fixture
def mailer() -> FakeMailer:
    """Envío de correos falso compartido por la app y la prueba."""
    return FakeMailer()


@pytest.fixture
def client(mailer: FakeMailer, database_url: str) -> Iterator[TestClient]:
    """Igual que el ``client`` de conftest, pero con el envío de correos simulado."""
    settings = Settings(
        database_url=database_url,
        jwt_secret_key="test-secret-key-with-at-least-32-bytes!!",
        bootstrap_admin_email=ADMIN_EMAIL,
        bootstrap_admin_password=ADMIN_PASSWORD,
        password_reset_url="ucesaferide://restablecer-contrasena",
        _env_file=None,
    )
    with running(create_app(settings, mailer=mailer)) as test_client:
        yield test_client


def forgot(client: TestClient, email: str = EMAIL):
    """Pide el enlace de recuperación."""
    return client.post(f"{API}/auth/password/forgot", json={"email": email})


def token_of(mail: PasswordResetMail) -> str:
    """Saca el token del enlace del correo."""
    return parse_qs(urlparse(mail.link).query)["token"][0]


def reset(client: TestClient, token: str, password: str = NEW_PASSWORD):
    """Elige una contraseña nueva con el token."""
    return client.post(f"{API}/auth/password/reset", json={"token": token, "new_password": password})


def can_login(client: TestClient, password: str) -> bool:
    """Si el estudiante puede iniciar sesión con esa contraseña."""
    r = client.post(f"{API}/auth/login", json={"email": EMAIL, "password": password})
    return r.status_code == 200


# ---------------------------------------------------------------------------
# Dominio y correo
# ---------------------------------------------------------------------------


def test_only_the_token_hash_is_stored() -> None:
    reset_link, token = PasswordReset.issue(uuid4())
    assert reset_link.token_hash == hash_reset_token(token)
    assert token not in reset_link.token_hash


def test_link_expires_after_fifteen_minutes() -> None:
    reset_link, _ = PasswordReset.issue(uuid4())
    almost = reset_link.created_at + PASSWORD_RESET_TTL - timedelta(seconds=1)
    assert reset_link.is_usable(almost)
    with pytest.raises(InvalidValue):
        reset_link.use(reset_link.created_at + PASSWORD_RESET_TTL)


def test_email_has_link_and_expiry() -> None:
    mail = PasswordResetMail(to=EMAIL, full_name="Andrés", link="ucesaferide://x?token=abc", expires_in_minutes=15)
    message = build_message(mail, "UCE Safe Ride <no-reply@uce.edu.ec>")
    body = message.get_content()
    assert message["To"] == EMAIL
    assert "ucesaferide://x?token=abc" in body
    assert "15 minutos" in body


def test_log_mailer_hides_link_outside_development(caplog: pytest.LogCaptureFixture) -> None:
    mail = PasswordResetMail(to=EMAIL, full_name="Andrés", link="ucesaferide://x?token=secreto", expires_in_minutes=15)
    with caplog.at_level(logging.WARNING):
        LogPasswordResetMailer(show_link=False).send(mail)
    assert "secreto" not in caplog.text
    with caplog.at_level(logging.WARNING):
        LogPasswordResetMailer(show_link=True).send(mail)
    assert "secreto" in caplog.text


# ---------------------------------------------------------------------------
# Flujo completo
# ---------------------------------------------------------------------------


def test_student_recovers_access(client: TestClient, mailer: FakeMailer) -> None:
    register_student(client, EMAIL, "Andrés Aucancela")

    r = forgot(client)
    assert r.status_code == 202, r.text
    assert len(mailer.sent) == 1
    mail = mailer.sent[0]
    assert mail.to == EMAIL
    assert mail.full_name == "Andrés Aucancela"
    assert mail.link.startswith("ucesaferide://restablecer-contrasena?token=")
    assert mail.expires_in_minutes == 15

    assert reset(client, token_of(mail)).status_code == 204
    assert can_login(client, NEW_PASSWORD)
    assert not can_login(client, OLD_PASSWORD)

    # El enlace sirve una sola vez.
    again = reset(client, token_of(mail), "OtraClave2026")
    assert again.status_code == 422
    assert "Pide uno nuevo" in again.json()["detail"]


def test_unknown_email_gets_same_answer_and_no_mail(client: TestClient, mailer: FakeMailer) -> None:
    """La respuesta no revela si el correo está registrado."""
    register_student(client, EMAIL)
    known = forgot(client)
    unknown = forgot(client, "nadie@uce.edu.ec")
    assert unknown.status_code == known.status_code == 202
    assert unknown.json() == known.json()
    assert [m.to for m in mailer.sent] == [EMAIL]


def test_deactivated_account_gets_no_link(client: TestClient, mailer: FakeMailer) -> None:
    _, user_id = register_student(client, EMAIL)
    forgot(client)
    pending = token_of(mailer.sent[0])
    admin = login(client, ADMIN_EMAIL, ADMIN_PASSWORD)
    r = client.patch(f"{API}/users/{user_id}/status", headers=auth(admin), json={"is_active": False})
    assert r.status_code == 200, r.text

    assert forgot(client).status_code == 202
    assert len(mailer.sent) == 1
    # Un enlace pedido antes de desactivarla tampoco sirve.
    assert reset(client, pending).status_code == 422


def test_only_the_latest_link_works(client: TestClient, mailer: FakeMailer) -> None:
    register_student(client, EMAIL)
    forgot(client)
    forgot(client)
    first, second = (token_of(m) for m in mailer.sent)
    assert reset(client, first).status_code == 422
    assert reset(client, second).status_code == 204


def test_too_many_requests_are_ignored(client: TestClient, mailer: FakeMailer) -> None:
    """Se envían como máximo 3 enlaces cada 15 minutos; los pedidos de más no avisan nada."""
    register_student(client, EMAIL)
    for _ in range(MAX_RESET_REQUESTS + 2):
        assert forgot(client).status_code == 202
    assert len(mailer.sent) == MAX_RESET_REQUESTS


def test_invalid_reset_requests(client: TestClient, mailer: FakeMailer) -> None:
    register_student(client, EMAIL)
    forgot(client)
    token = token_of(mailer.sent[0])
    assert reset(client, "x" * 43).status_code == 422
    assert reset(client, token, "corta").status_code == 422
    assert forgot(client, "no-es-un-correo").status_code == 422
    # Los intentos fallidos no gastan el enlace.
    assert reset(client, token).status_code == 204
