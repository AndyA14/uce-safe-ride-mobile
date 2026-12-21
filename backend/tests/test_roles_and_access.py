"""Pruebas del rol Soporte, del resumen de roles y del registro de accesos."""

from fastapi.testclient import TestClient

from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD, World, auth, login, register_student

# Prefijo de la API.
API = "/api/v1"
SUPPORT_EMAIL = "soporte@uce.edu.ec"


def create_support(client: TestClient, admin: str) -> str:
    """Crea una cuenta de Soporte y devuelve su token."""
    r = client.post(
        f"{API}/users",
        headers=auth(admin),
        json={"email": SUPPORT_EMAIL, "full_name": "Mesa de Ayuda", "password": "Clave12345", "role": "SUPPORT"},
    )
    assert r.status_code == 201, r.text
    return login(client, SUPPORT_EMAIL, "Clave12345")


def access_events(client: TestClient, admin: str, **params) -> list[str]:
    r = client.get(f"{API}/security/access-log", headers=auth(admin), params=params)
    assert r.status_code == 200, r.text
    return [entry["event"] for entry in r.json()]


def test_support_reads_but_cannot_change(client: TestClient, world: World) -> None:
    support = create_support(client, world.admin)
    for path in (
        "/reports/dashboard",
        "/reports/summary.pdf",
        "/users",
        "/trips",
        "/monitoring/alerts",
        "/conduct/reports",
        "/security/roles",
    ):
        assert client.get(f"{API}{path}", headers=auth(support)).status_code == 200, path
    # Nada que modifique: crear cuentas, programar viajes o ver el registro de accesos.
    new_user = {"email": "x@uce.edu.ec", "full_name": "Otra Cuenta", "password": "Clave12345", "role": "ADMIN"}
    assert client.post(f"{API}/users", headers=auth(support), json=new_user).status_code == 403
    assert client.post(f"{API}/trips", headers=auth(support), json={}).status_code == 403
    assert client.get(f"{API}/security/access-log", headers=auth(support)).status_code == 403
    # Tampoco puede reservar como estudiante.
    assert client.get(f"{API}/conduct/me", headers=auth(support)).status_code == 403


def test_roles_overview(client: TestClient, world: World) -> None:
    create_support(client, world.admin)
    body = client.get(f"{API}/security/roles", headers=auth(world.admin)).json()
    roles = {r["role"]: r for r in body["roles"]}
    assert list(roles) == ["STUDENT", "DRIVER", "ADMIN", "SUPPORT"]
    assert roles["STUDENT"]["users"] == 1
    assert roles["SUPPORT"]["summary"] == "1 usuario · solo lectura"
    assert roles["STUDENT"]["permissions_count"] == len(roles["STUDENT"]["permissions"]) == 13
    # El administrador tiene todo lo de Soporte y más.
    support_codes = {p["code"] for p in roles["SUPPORT"]["permissions"]}
    assert support_codes < {p["code"] for p in roles["ADMIN"]["permissions"]}
    assert body["policies"]["summary"] == "JWT 15 min · bloqueo tras 5 intentos · solo @uce.edu.ec para estudiantes."
    assert client.get(f"{API}/security/roles", headers=auth(world.student)).status_code == 403


def test_access_log_records_logins_lockout_and_logout(client: TestClient, world: World) -> None:
    email = "rosa.vaca@uce.edu.ec"
    register_student(client, email, "Rosa Vaca")
    for _ in range(5):
        client.post(f"{API}/auth/login", json={"email": email, "password": "equivocada1"})
    # Bloqueada: el intento siguiente también queda anotado.
    assert client.post(f"{API}/auth/login", json={"email": email, "password": "Clave12345"}).status_code == 429
    events = access_events(client, world.admin, email=email)
    assert events == ["LOGIN_BLOCKED", "LOGIN_BLOCKED"] + ["LOGIN_FAILED"] * 4 + ["LOGIN_SUCCEEDED"]

    tokens = client.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    refresh = tokens.json()["refresh_token"]
    assert client.post(f"{API}/auth/logout", json={"refresh_token": refresh}).status_code == 204
    assert access_events(client, world.admin, event="LOGOUT") == ["LOGOUT"]

    entry = client.get(f"{API}/security/access-log", headers=auth(world.admin), params={"limit": 1}).json()[0]
    assert entry["ip"] == "testclient"
    assert entry["event_label"]


def test_reused_refresh_token_is_logged(client: TestClient, world: World) -> None:
    first = client.post(f"{API}/auth/login", json={"email": "ana.perez@uce.edu.ec", "password": "Clave12345"}).json()
    old = first["refresh_token"]
    assert client.post(f"{API}/auth/refresh", json={"refresh_token": old}).status_code == 200
    # Reusar el token ya canjeado corta la sesión y queda en el registro.
    assert client.post(f"{API}/auth/refresh", json={"refresh_token": old}).status_code == 401
    assert access_events(client, world.admin, event="SESSION_REUSE_DETECTED", user_id=world.student_id)
