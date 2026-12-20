"""Simula el GPS de un bus que recorre una de las rutas de prueba.

Envía la posición a la API igual que lo haría el equipo instalado en el bus
(``POST /devices/telemetry/location`` con su clave), así que cambiar a hardware real
no requiere tocar el backend.

    python -m scripts.gps_simulator --device-key <clave> --route "Sur - UCE"

La clave sale del script de datos de prueba (``scripts.seed_demo``) o de
``POST /devices/{id}/rotate-key``; también se puede pasar en GPS_DEVICE_KEY.
Para que las posiciones lleguen al mapa en vivo, el bus debe tener un viaje en curso.
"""

import argparse
import math
import os
import sys
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from itertools import pairwise

import httpx

from scripts.seed_demo import ROUTES, STOPS

API = "/api/v1"
EARTH_RADIUS_M = 6_371_000


class SimulatorError(RuntimeError):
    pass


@dataclass(frozen=True)
class Fix:
    latitude: float
    longitude: float
    heading: float


def distance_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Distancia en metros entre dos puntos (latitud, longitud), fórmula del haversine."""
    lat1, lng1, lat2, lng2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lng2 - lng1) / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(h))


def bearing_deg(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Rumbo de ``a`` hacia ``b`` en grados (0 = norte, 90 = este), en el rango [0, 360)."""
    lat1, lng1, lat2, lng2 = map(math.radians, (*a, *b))
    y = math.sin(lng2 - lng1) * math.cos(lat2)
    x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(lng2 - lng1)
    return math.degrees(math.atan2(y, x)) % 360


def route_path(name: str) -> list[tuple[float, float]]:
    """Coordenadas de las paradas de una ruta de prueba, en orden."""
    coordinates = {stop["name"]: (stop["latitude"], stop["longitude"]) for stop in STOPS}
    for route in ROUTES:
        if route["name"] == name:
            return [coordinates[stop] for stop in route["stops"]]
    names = ", ".join(f'"{route["name"]}"' for route in ROUTES)
    raise SimulatorError(f'No existe la ruta de prueba "{name}". Rutas disponibles: {names}')


def track(path: list[tuple[float, float]], step_m: float) -> Iterator[Fix]:
    """Puntos separados ``step_m`` metros a lo largo del recorrido, de la primera a la última parada.

    Une las paradas en línea recta: alcanza para ver al bus avanzar en el mapa.
    """
    if step_m <= 0:
        raise ValueError("El paso debe ser mayor que cero")
    heading = bearing_deg(path[0], path[1]) if len(path) > 1 else 0.0
    yield Fix(*path[0], heading)
    for start, end in pairwise(path):
        length = distance_m(start, end)
        if length == 0:
            continue
        heading = bearing_deg(start, end)
        steps = max(1, math.ceil(length / step_m))
        for index in range(1, steps + 1):
            fraction = index / steps
            yield Fix(
                start[0] + (end[0] - start[0]) * fraction,
                start[1] + (end[1] - start[1]) * fraction,
                heading,
            )


class GpsDevice:
    """El equipo GPS del bus: habla con la API usando solo su clave."""

    def __init__(self, client: httpx.Client, device_key: str) -> None:
        self._client = client
        self._headers = {"X-Device-Key": device_key}

    def _post(self, path: str, payload: dict | None = None) -> httpx.Response:
        response = self._client.post(API + path, headers=self._headers, json=payload)
        if response.status_code in (401, 403):
            raise SimulatorError(f"La API rechazó la clave del GPS ({response.status_code}): {response.text}")
        if 400 <= response.status_code < 500:
            raise SimulatorError(f"POST {path} respondió {response.status_code}: {response.text}")
        response.raise_for_status()
        return response

    def heartbeat(self) -> None:
        self._post("/devices/telemetry/heartbeat")

    def report(self, fix: Fix, speed_kmh: float, battery_pct: int) -> dict:
        payload = {
            "location": {"latitude": round(fix.latitude, 6), "longitude": round(fix.longitude, 6)},
            "speed_kmh": speed_kmh,
            "heading": round(fix.heading, 1),
            "battery_pct": battery_pct,
        }
        return self._post("/devices/telemetry/location", payload).json()


def simulate(
    client: httpx.Client,
    device_key: str,
    route: str,
    *,
    speed_kmh: float = 30,
    interval_s: float = 5,
    loop: bool = False,
    battery_pct: int = 100,
    heartbeat_every: int = 12,
    max_reports: int | None = None,
    sleep: Callable[[float], None] = time.sleep,
    on_report: Callable[[dict], None] | None = None,
) -> int:
    """Recorre la ruta enviando una posición cada ``interval_s`` segundos. Devuelve cuántas envió.

    La batería baja un punto cada 20 posiciones (sin pasar de 5 %) y la señal de vida se envía
    al arrancar y cada ``heartbeat_every`` posiciones. Un error del servidor o de la red se avisa
    y se sigue con la siguiente posición, como haría el equipo real.
    """
    path = route_path(route)
    step_m = speed_kmh / 3.6 * interval_s
    device = GpsDevice(client, device_key)
    device.heartbeat()
    sent = 0
    while True:
        fixes = list(track(path, step_m))
        for index, fix in enumerate(fixes):
            if max_reports is not None and sent >= max_reports:
                return sent
            at_last_stop = index == len(fixes) - 1
            battery = max(min(battery_pct, 5), battery_pct - sent // 20)
            try:
                if sent and sent % heartbeat_every == 0:
                    device.heartbeat()
                position = device.report(fix, 0 if at_last_stop else speed_kmh, battery)
            except httpx.HTTPError as error:
                print(f"Aviso: no se pudo enviar la posición ({error}); se reintenta con la siguiente", file=sys.stderr)
            else:
                if on_report:
                    on_report(position)
            sent += 1
            sleep(interval_s)
        if not loop:
            return sent
        path = path[::-1]


def _print_position(position: dict) -> None:
    location = position["location"]
    trip = position["trip_id"] or "sin viaje en curso"
    print(f"{location['latitude']:.5f}, {location['longitude']:.5f} · {position['speed_kmh']} km/h · viaje: {trip}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Simula el GPS de un bus de UCE Safe Ride")
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--device-key", default=os.environ.get("GPS_DEVICE_KEY"), help="Clave del GPS")
    parser.add_argument("--route", default=ROUTES[0]["name"], choices=[route["name"] for route in ROUTES])
    parser.add_argument("--speed", type=float, default=30, help="Velocidad del bus en km/h (más de 50 genera alerta)")
    parser.add_argument("--interval", type=float, default=5, help="Segundos entre posiciones")
    parser.add_argument("--loop", action="store_true", help="Ir y volver sin parar (Ctrl+C para terminar)")
    parser.add_argument("--battery", type=int, default=100, help="Batería inicial del equipo, en %%")
    args = parser.parse_args(argv)

    if not args.device_key:
        parser.error("Falta la clave del GPS (--device-key o GPS_DEVICE_KEY)")
    if not 0 < args.speed <= 160:
        parser.error("La velocidad debe estar entre 1 y 160 km/h")
    if args.interval <= 0:
        parser.error("El intervalo debe ser mayor que cero")
    if not 0 <= args.battery <= 100:
        parser.error("La batería debe estar entre 0 y 100")
    try:
        with httpx.Client(base_url=args.base_url, timeout=10) as client:
            sent = simulate(
                client,
                args.device_key,
                args.route,
                speed_kmh=args.speed,
                interval_s=args.interval,
                loop=args.loop,
                battery_pct=args.battery,
                on_report=_print_position,
            )
    except SimulatorError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except httpx.HTTPError as error:
        print(f"Error: no se pudo conectar con la API ({error})", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nSimulación detenida.")
        return 0
    print(f"Recorrido terminado: {sent} posiciones enviadas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
