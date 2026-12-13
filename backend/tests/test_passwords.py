from fastapi.testclient import TestClient

from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD, auth, login

API = "/api/v1"

# 60 caracteres pero 84 bytes en UTF-8: pasa el límite de caracteres del esquema, no el de bcrypt.
LONG_ACCENTED = "Contraseña" + "ñ" * 50
assert len(LONG_ACCENTED) <= 72 < len(LONG_ACCENTED.encode("utf-8"))


def test_register_with_password_over_72_bytes_returns_422(client: TestClient) -> None:
    r = client.post(
        f"{API}/auth/register",
        json={"email": "maria.nunez@uce.edu.ec", "full_name": "María Núñez", "password": LONG_ACCENTED},
    )
    assert r.status_code == 422, r.text
    assert "72 bytes" in r.json()["detail"]


def test_change_password_over_72_bytes_returns_422(client: TestClient) -> None:
    admin = login(client, ADMIN_EMAIL, ADMIN_PASSWORD)
    r = client.post(
        f"{API}/auth/me/password",
        headers=auth(admin),
        json={"current_password": ADMIN_PASSWORD, "new_password": LONG_ACCENTED},
    )
    assert r.status_code == 422, r.text
    # La contraseña anterior sigue funcionando.
    login(client, ADMIN_EMAIL, ADMIN_PASSWORD)


def test_accented_password_within_72_bytes_works(client: TestClient) -> None:
    password = "Ñandú-Pingüino-Árbol"
    r = client.post(
        f"{API}/auth/register",
        json={"email": "jose.pena@uce.edu.ec", "full_name": "José Peña", "password": password},
    )
    assert r.status_code == 201, r.text
    login(client, "jose.pena@uce.edu.ec", password)


def test_login_with_password_over_72_bytes_is_rejected_not_500(client: TestClient) -> None:
    r = client.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": LONG_ACCENTED})
    assert r.status_code == 401, r.text
