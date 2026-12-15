"""Carga datos de prueba para la demo y para el equipo de la app móvil.

Usa la API HTTP como cualquier cliente, así que sirve igual en local que en un servidor
desplegado. Se puede ejecutar varias veces: lo que ya existe no se vuelve a crear.

    python -m scripts.seed_demo --base-url http://localhost:8000

Las credenciales del administrador se toman de BOOTSTRAP_ADMIN_EMAIL y
BOOTSTRAP_ADMIN_PASSWORD (.env) o de --admin-email y --admin-password.
"""

import argparse
import sys
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta, timezone
from typing import Any

import httpx

API = "/api/v1"
QUITO = timezone(timedelta(hours=-5), "America/Guayaquil")
DEFAULT_PASSWORD = "SafeRideDemo2026"

# Coordenadas aproximadas de puntos conocidos de Quito.
STOPS = [
    {"name": "Terminal Quitumbe", "latitude": -0.2980, "longitude": -78.5560, "reference": "Andén de buses urbanos"},
    {"name": "El Recreo", "latitude": -0.2524, "longitude": -78.5226, "reference": "Estación del Trolebús"},
    {"name": "El Ejido", "latitude": -0.2085, "longitude": -78.4975, "reference": "Av. 10 de Agosto y Patria"},
    {"name": "Terminal Carcelén", "latitude": -0.0943, "longitude": -78.4729, "reference": "Andén de buses urbanos"},
    {"name": "La Ofelia", "latitude": -0.1121, "longitude": -78.4929, "reference": "Estación de la Ecovía"},
    {"name": "La Y", "latitude": -0.1753, "longitude": -78.4858, "reference": "Av. 10 de Agosto y Av. América"},
    {
        "name": "UCE Ciudad Universitaria",
        "latitude": -0.2003,
        "longitude": -78.5034,
        "reference": "Puerta de la Av. América",
    },
]

ROUTES = [
    {
        "name": "Sur - UCE",
        "origin": "Terminal Quitumbe",
        "destination": "UCE Ciudad Universitaria",
        "description": "Recorrido por la Av. Maldonado y la 10 de Agosto",
        "stops": ["Terminal Quitumbe", "El Recreo", "El Ejido", "UCE Ciudad Universitaria"],
    },
    {
        "name": "Norte - UCE",
        "origin": "Terminal Carcelén",
        "destination": "UCE Ciudad Universitaria",
        "description": "Recorrido por la Av. Galo Plaza Lasso y la Av. América",
        "stops": ["Terminal Carcelén", "La Ofelia", "La Y", "UCE Ciudad Universitaria"],
    },
]

VEHICLES = [
    {"plate": "PCA-1234", "kind": "BUS", "capacity": 40, "model": "Bus urbano de 40 asientos"},
    {"plate": "PCB-5678", "kind": "MINIBUS", "capacity": 25, "model": "Minibús de 25 asientos"},
]

DRIVERS = [
    {
        "email": "conductor1@uce.edu.ec",
        "full_name": "Carlos Andrade",
        "cedula_prefix": "171234567",
        "license_number": "QDEMO-0001",
        "phone": "0991234567",
    },
    {
        "email": "conductor2@uce.edu.ec",
        "full_name": "María Guerrero",
        "cedula_prefix": "170987654",
        "license_number": "QDEMO-0002",
        "phone": "0997654321",
    },
]

STUDENTS = [
    {"email": "estudiante1@uce.edu.ec", "full_name": "Ana Torres"},
    {"email": "estudiante2@uce.edu.ec", "full_name": "Luis Paredes"},
    {"email": "estudiante3@uce.edu.ec", "full_name": "Sofía Cevallos"},
]

# Cada ruta tiene su bus y su conductor (mismo índice) y sale a estas horas de Quito.
DEPARTURES = [time(6, 30), time(13, 0)]


class SeedError(RuntimeError):
    pass


@dataclass
class SeedReport:
    created: dict[str, int] = field(default_factory=dict)
    device_keys: dict[str, str] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    def count(self, kind: str) -> None:
        self.created[kind] = self.created.get(kind, 0) + 1


def cedula(prefix: str) -> str:
    """Completa una cédula ecuatoriana válida (dígito verificador módulo 10)."""
    total = 0
    for index, char in enumerate(prefix):
        product = int(char) * (2 if index % 2 == 0 else 1)
        total += product - 9 if product > 9 else product
    return prefix + str((10 - total % 10) % 10)


def departures(days: int, now: datetime) -> list[datetime]:
    """Horas de salida desde mañana (hora de Quito) durante ``days`` días."""
    first_day = now.astimezone(QUITO).date() + timedelta(days=1)
    return [
        datetime.combine(first_day + timedelta(days=offset), at, tzinfo=QUITO)
        for offset in range(days)
        for at in DEPARTURES
    ]


class Seeder:
    def __init__(self, client: httpx.Client, admin_email: str, admin_password: str, password: str) -> None:
        self._client = client
        self._password = password
        self.report = SeedReport()
        self._headers: dict[str, str] = {}
        self._headers = {"Authorization": f"Bearer {self._login(admin_email, admin_password)}"}

    # ---------- HTTP ----------
    def _request(self, method: str, path: str, expected: tuple[int, ...] = (200, 201), **kwargs: Any) -> httpx.Response:
        response = self._client.request(method, API + path, headers=self._headers, **kwargs)
        if response.status_code not in expected:
            raise SeedError(f"{method} {path} respondió {response.status_code}: {response.text}")
        return response

    def _login(self, email: str, password: str) -> str:
        response = self._request("POST", "/auth/login", json={"email": email, "password": password})
        return response.json()["access_token"]

    # ---------- Datos ----------
    def stops(self) -> dict[str, str]:
        stops = self._request("GET", "/stops", params={"include_inactive": True}).json()
        existing = {s["name"]: s["id"] for s in stops}
        for stop in STOPS:
            if stop["name"] in existing:
                continue
            payload = {
                "name": stop["name"],
                "location": {"latitude": stop["latitude"], "longitude": stop["longitude"]},
                "reference": stop["reference"],
            }
            existing[stop["name"]] = self._request("POST", "/stops", json=payload).json()["id"]
            self.report.count("paradas")
        return existing

    def routes(self, stop_ids: dict[str, str]) -> list[str]:
        routes = self._request("GET", "/routes", params={"include_inactive": True}).json()
        existing = {r["name"]: r["id"] for r in routes}
        ids = []
        for route in ROUTES:
            if route["name"] not in existing:
                payload = {key: route[key] for key in ("name", "origin", "destination", "description")}
                payload["stop_ids"] = [stop_ids[name] for name in route["stops"]]
                existing[route["name"]] = self._request("POST", "/routes", json=payload).json()["id"]
                self.report.count("rutas")
            ids.append(existing[route["name"]])
        return ids

    def vehicles(self) -> list[str]:
        existing = {v["plate"]: v["id"] for v in self._request("GET", "/vehicles").json()}
        ids = []
        for vehicle in VEHICLES:
            if vehicle["plate"] not in existing:
                existing[vehicle["plate"]] = self._request("POST", "/vehicles", json=vehicle).json()["id"]
                self.report.count("buses")
            ids.append(existing[vehicle["plate"]])
        return ids

    def drivers(self) -> list[str]:
        users = {u["email"]: u["id"] for u in self._request("GET", "/users").json()}
        drivers = {d["user_id"]: d["id"] for d in self._request("GET", "/drivers").json()}
        ids = []
        for driver in DRIVERS:
            user_id = users.get(driver["email"])
            if user_id is None:
                payload = {
                    "email": driver["email"],
                    "full_name": driver["full_name"],
                    "password": self._password,
                    "role": "DRIVER",
                }
                user_id = self._request("POST", "/users", json=payload).json()["id"]
                self.report.count("cuentas de conductor")
            if user_id not in drivers:
                payload = {
                    "user_id": user_id,
                    "full_name": driver["full_name"],
                    "national_id": cedula(driver["cedula_prefix"]),
                    "license_number": driver["license_number"],
                    "license_expires_on": str(date.today() + timedelta(days=3 * 365)),
                    "phone": driver["phone"],
                }
                drivers[user_id] = self._request("POST", "/drivers", json=payload).json()["id"]
                self.report.count("conductores")
            ids.append(drivers[user_id])
        return ids

    def students(self) -> None:
        for student in STUDENTS:
            payload = {**student, "password": self._password}
            response = self._request("POST", "/auth/register", expected=(201, 409), json=payload)
            if response.status_code == 201:
                self.report.count("estudiantes")

    def devices(self, vehicle_ids: list[str], rotate_keys: bool) -> None:
        existing = {d["serial_number"]: d["id"] for d in self._request("GET", "/devices").json()}
        for vehicle, vehicle_id in zip(VEHICLES, vehicle_ids, strict=True):
            serial = f"GPS-{vehicle['plate']}"
            if serial not in existing:
                payload = {"serial_number": serial, "kind": "GPS_TRACKER", "vehicle_id": vehicle_id}
                self.report.device_keys[serial] = self._request("POST", "/devices", json=payload).json()["api_key"]
                self.report.count("GPS")
            elif rotate_keys:
                response = self._request("POST", f"/devices/{existing[serial]}/rotate-key")
                self.report.device_keys[serial] = response.json()["api_key"]

    def trips(self, route_ids: list[str], driver_ids: list[str], vehicle_ids: list[str], when: list[datetime]) -> None:
        for route_id, driver_id, vehicle_id in zip(route_ids, driver_ids, vehicle_ids, strict=True):
            for departure in when:
                window = {
                    "route_id": route_id,
                    "departure_from": (departure - timedelta(minutes=1)).astimezone(UTC).isoformat(),
                    "departure_to": (departure + timedelta(minutes=1)).astimezone(UTC).isoformat(),
                }
                if self._request("GET", "/trips", params=window).json():
                    continue
                payload = {
                    "route_id": route_id,
                    "driver_id": driver_id,
                    "vehicle_id": vehicle_id,
                    "departure": departure.isoformat(),
                }
                response = self._request("POST", "/trips", expected=(201, 409), json=payload)
                if response.status_code == 201:
                    self.report.count("viajes")
                else:
                    self.report.warnings.append(f"Viaje de {departure:%d/%m %H:%M} omitido: {response.json()}")

    def run(self, days: int, rotate_keys: bool, now: datetime) -> SeedReport:
        stop_ids = self.stops()
        route_ids = self.routes(stop_ids)
        vehicle_ids = self.vehicles()
        driver_ids = self.drivers()
        self.students()
        self.devices(vehicle_ids, rotate_keys)
        self.trips(route_ids, driver_ids, vehicle_ids, departures(days, now))
        return self.report


def seed(
    client: httpx.Client,
    admin_email: str,
    admin_password: str,
    *,
    password: str = DEFAULT_PASSWORD,
    days: int = 3,
    rotate_keys: bool = False,
    now: datetime | None = None,
) -> SeedReport:
    seeder = Seeder(client, admin_email, admin_password, password)
    return seeder.run(days, rotate_keys, now or datetime.now(UTC))


def _print_report(report: SeedReport, password: str) -> None:
    created = ", ".join(f"{n} {kind}" for kind, n in report.created.items()) or "nada (ya existía todo)"
    print(f"Creado: {created}")
    for warning in report.warnings:
        print(f"Aviso: {warning}")
    print(f"\nCuentas de prueba (contraseña: {password}):")
    for account in [*DRIVERS, *STUDENTS]:
        print(f"  {account['email']}")
    if report.device_keys:
        print("\nClaves de los GPS (se muestran una sola vez):")
        for serial, key in report.device_keys.items():
            print(f"  {serial}: {key}")
    else:
        print("\nLos GPS ya existían; usa --rotate-keys para obtener claves nuevas.")


def main(argv: list[str] | None = None) -> int:
    from app.shared.config import get_settings

    settings = get_settings()
    parser = argparse.ArgumentParser(description="Carga datos de prueba en la API de UCE Safe Ride")
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--admin-email", default=settings.bootstrap_admin_email)
    parser.add_argument("--admin-password", default=settings.bootstrap_admin_password)
    parser.add_argument("--password", default=DEFAULT_PASSWORD, help="Contraseña de las cuentas de prueba")
    parser.add_argument("--days", type=int, default=3, help="Días con viajes programados, desde mañana")
    parser.add_argument("--rotate-keys", action="store_true", help="Genera claves nuevas para los GPS existentes")
    args = parser.parse_args(argv)

    if not (args.admin_email and args.admin_password):
        parser.error("Faltan las credenciales del administrador (--admin-email y --admin-password)")
    try:
        with httpx.Client(base_url=args.base_url, timeout=30) as client:
            report = seed(
                client,
                args.admin_email,
                args.admin_password,
                password=args.password,
                days=args.days,
                rotate_keys=args.rotate_keys,
            )
    except (SeedError, httpx.HTTPError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    _print_report(report, args.password)
    return 0


if __name__ == "__main__":
    sys.exit(main())
