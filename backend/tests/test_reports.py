"""Pruebas del panel y los reportes del administrador ("Admin/Panel" y "Admin/Reportes")."""

import csv
import io
import re
import zlib
from datetime import UTC, date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.contexts.reports.api.pdf import report_to_pdf
from app.contexts.reports.application.services import ReportService
from app.contexts.reports.domain.model import (
    LOCAL_TZ,
    CompletedTrip,
    DailyCount,
    PeriodReport,
    ReportPeriod,
    day_range_utc,
    local_today,
    percentage,
    trend,
)
from tests.conftest import World, auth, pass_pre_trip_check, register_student, schedule_trip

# Prefijo de la API.
API = "/api/v1"


# ---------------------------------------------------------------------------
# Ports falsos: cifras fijas para probar solo las reglas de cálculo
# ---------------------------------------------------------------------------


class FakeTrips:
    """Viajes terminados en memoria; filtra por rango igual que la consulta real."""

    def __init__(self, completed: list[CompletedTrip]) -> None:
        self._completed = completed

    def scheduled_between(self, start: datetime, end: datetime) -> int:
        return len(self.completed_between(start, end))

    def vehicles_on_route(self) -> int:
        return 0

    def completed_between(self, start: datetime, end: datetime) -> list[CompletedTrip]:
        return [t for t in self._completed if start <= t.scheduled_departure < end]

    def passengers_between(self, start: datetime, end: datetime) -> int:
        return 0


class Zero:
    """Las demás cifras en cero (no se usan en estas pruebas)."""

    def vehicles_in_operation(self) -> int:
        return 0

    def active_users(self) -> int:
        return 0

    def active_alerts(self) -> int:
        return 0

    def latest_active_alert(self):
        return None

    def average_between(self, start: datetime, end: datetime) -> tuple[float | None, int]:
        return None, 0


def local(day: date, hour: int, minute: int = 0) -> datetime:
    """Instante en hora de Ecuador."""
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=LOCAL_TZ)


def trip(scheduled: datetime, delay_minutes: int = 0) -> CompletedTrip:
    """Viaje terminado que arrancó con ese retraso."""
    return CompletedTrip(scheduled_departure=scheduled, started_at=scheduled + timedelta(minutes=delay_minutes))


def service(completed: list[CompletedTrip]) -> ReportService:
    zero = Zero()
    return ReportService(trips=FakeTrips(completed), fleet=zero, users=zero, safety=zero, ratings=zero)


# Viernes 18 de diciembre de 2026 a las 12:00 en Quito.
NOW = local(date(2026, 12, 18), 12).astimezone(UTC)
TODAY = date(2026, 12, 18)


# ---------------------------------------------------------------------------
# Reglas
# ---------------------------------------------------------------------------


def test_days_are_counted_in_ecuador_time() -> None:
    """A las 21:00 en Quito ya es el día siguiente en UTC, pero el reporte cuenta el día de Quito."""
    late = local(TODAY, 21)
    assert late.astimezone(UTC).date() == TODAY + timedelta(days=1)
    assert local_today(late.astimezone(UTC)) == TODAY
    start, end = day_range_utc(TODAY, TODAY)
    assert start <= late < end


def test_percentage_and_trend_without_data_are_none() -> None:
    assert percentage(0, 0) is None
    assert trend(5, 0) is None
    assert trend(112, 100) == 12.0
    assert trend(50, 100) == -50.0


def test_week_report_groups_by_day_and_measures_punctuality() -> None:
    completed = [
        trip(local(TODAY, 7), delay_minutes=2),  # puntual
        trip(local(TODAY, 21), delay_minutes=5),  # puntual (justo en la tolerancia)
        trip(local(TODAY - timedelta(days=2), 7), delay_minutes=12),  # tarde
        trip(local(TODAY - timedelta(days=7), 7)),  # semana anterior
        trip(local(TODAY - timedelta(days=8), 7)),  # semana anterior
    ]
    report = service(completed).period_report(ReportPeriod.WEEK, NOW)

    assert (report.first_day, report.last_day) == (TODAY - timedelta(days=6), TODAY)
    assert len(report.trips_per_day) == 7
    by_day = {d.day: d.trips for d in report.trips_per_day}
    assert by_day[TODAY] == 2
    assert by_day[TODAY - timedelta(days=2)] == 1
    assert by_day[TODAY - timedelta(days=1)] == 0
    assert report.total_trips == 3
    assert report.punctuality_pct == 66.7
    # 3 viajes esta semana frente a 2 la anterior.
    assert report.trend_pct == 50.0


def test_month_report_covers_thirty_days() -> None:
    report = service([]).period_report(ReportPeriod.MONTH, NOW)
    assert len(report.trips_per_day) == 30
    assert report.first_day == TODAY - timedelta(days=29)
    assert (report.total_trips, report.punctuality_pct, report.trend_pct) == (0, None, None)


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------


@pytest.fixture
def not_near_midnight() -> None:
    """Las pruebas de la API programan viajes a 10 minutos; cerca de la medianoche de Quito
    caerían en el día siguiente y fuera de "hoy"."""
    if datetime.now(LOCAL_TZ).hour == 23 and datetime.now(LOCAL_TZ).minute >= 40:
        pytest.skip("Muy cerca de la medianoche en Ecuador")


def finish_trip(client: TestClient, w: World) -> str:
    """Viaje completo con el estudiante a bordo, calificado con 4 estrellas."""
    trip_id = schedule_trip(client, w, minutes_ahead=10)
    client.post(f"{API}/trips/{trip_id}/reservations", headers=auth(w.student), json={})
    client.put(f"{API}/drivers/me/availability", headers=auth(w.driver), json={"online": True})
    pass_pre_trip_check(client, w.driver, trip_id)
    assert client.post(f"{API}/trips/{trip_id}/start", headers=auth(w.driver)).status_code == 200
    assert client.post(f"{API}/trips/{trip_id}/board", headers=auth(w.student)).status_code == 200
    assert client.post(f"{API}/trips/{trip_id}/complete", headers=auth(w.driver)).status_code == 200
    assert client.post(f"{API}/ratings/trips/{trip_id}", headers=auth(w.student), json={"stars": 4}).status_code == 201
    return trip_id


@pytest.mark.usefixtures("not_near_midnight")
def test_dashboard_counts(client: TestClient, world: World) -> None:
    trip_id = schedule_trip(client, world, minutes_ahead=10)
    client.put(f"{API}/drivers/me/availability", headers=auth(world.driver), json={"online": True})
    pass_pre_trip_check(client, world.driver, trip_id)
    assert client.post(f"{API}/trips/{trip_id}/start", headers=auth(world.driver)).status_code == 200
    r = client.post(f"{API}/safety/incidents", headers=auth(world.student), json={"kind": "SOS"})
    assert r.status_code == 201, r.text

    body = client.get(f"{API}/reports/dashboard", headers=auth(world.admin)).json()
    assert body["trips_today"] == 1
    assert (body["buses_on_route"], body["buses_total"]) == (1, 1)
    # Administrador, conductor y estudiante.
    assert body["active_users"] == 3
    assert body["active_alerts"] == 1
    assert body["latest_alert"]["kind"] == "SOS"


def test_dashboard_without_activity(client: TestClient, world: World) -> None:
    body = client.get(f"{API}/reports/dashboard", headers=auth(world.admin)).json()
    assert (body["trips_today"], body["buses_on_route"], body["active_alerts"]) == (0, 0, 0)
    assert body["latest_alert"] is None


@pytest.mark.usefixtures("not_near_midnight")
def test_week_summary_and_csv(client: TestClient, world: World) -> None:
    finish_trip(client, world)

    body = client.get(f"{API}/reports/summary", headers=auth(world.admin)).json()
    assert body["period"] == "WEEK"
    assert body["total_trips"] == 1
    assert body["trips_per_day"][-1]["trips"] == 1
    assert body["punctuality_pct"] == 100.0
    assert (body["satisfaction"], body["ratings_count"]) == (4.0, 1)
    assert body["passengers"] == 1

    r = client.get(f"{API}/reports/summary.csv?period=MONTH", headers=auth(world.admin))
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")
    assert "attachment" in r.headers["content-disposition"]
    rows = list(csv.reader(io.StringIO(r.text.lstrip("\ufeff"))))
    indicators = {row[0]: row[1] for row in rows[1:9]}
    assert indicators["viajes"] == "1"
    assert indicators["satisfaccion"] == "4.0"
    # Encabezado de los días más 30 días.
    assert rows.index(["dia", "viajes"]) == len(rows) - 31


def test_only_admins_see_reports(client: TestClient, world: World) -> None:
    other, _ = register_student(client, "curioso@uce.edu.ec")
    for path in ("/reports/dashboard", "/reports/summary", "/reports/summary.csv", "/reports/summary.pdf"):
        assert client.get(f"{API}{path}", headers=auth(other)).status_code == 403
        assert client.get(f"{API}{path}", headers=auth(world.driver)).status_code == 403
    assert client.get(f"{API}/reports/summary?period=YEAR", headers=auth(world.admin)).status_code == 422


def pdf_text(content: bytes) -> str:
    """Texto de las páginas del PDF.

    Lee cada flujo con su largo exacto (``/Length``): buscar "endstream" fallaría cuando los
    bytes comprimidos contienen esa secuencia por casualidad. Luego descomprime y junta lo
    que va entre paréntesis en las órdenes de texto.
    """
    text = []
    for match in re.finditer(rb"/Length (\d+)[^>]*>>\s*stream\r?\n", content):
        start = match.end()
        data = content[start : start + int(match.group(1))]
        try:
            data = zlib.decompress(data)
        except zlib.error:
            pass
        text += [chunk.decode("latin-1") for chunk in re.findall(rb"\((.*?)\) ?Tj", data)]
    return " ".join(text)


@pytest.mark.usefixtures("not_near_midnight")
def test_summary_pdf(client: TestClient, world: World) -> None:
    finish_trip(client, world)
    r = client.get(f"{API}/reports/summary.pdf?period=MONTH", headers=auth(world.admin))
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/pdf"
    assert r.headers["content-disposition"].endswith('.pdf"')
    assert r.content.startswith(b"%PDF")
    text = pdf_text(r.content)
    assert "Reporte mensual" in text
    assert "Satisfacción promedio" in text
    assert "4 / 5" in text


def test_pdf_without_data_says_so() -> None:
    days = [DailyCount(TODAY - timedelta(days=offset), 0) for offset in range(6, -1, -1)]
    report = PeriodReport(
        period=ReportPeriod.WEEK,
        first_day=days[0].day,
        last_day=TODAY,
        trips_per_day=days,
        total_trips=0,
        trend_pct=None,
        punctuality_pct=None,
        satisfaction=None,
        ratings_count=0,
        passengers=0,
    )
    text = pdf_text(report_to_pdf(report, datetime.now(UTC)))
    # Sin viajes no se muestra un 0 % engañoso.
    assert text.count("Sin datos") == 3
    assert "Reporte semanal" in text
