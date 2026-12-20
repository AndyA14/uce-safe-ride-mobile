"""Endpoints del panel y los reportes del administrador (prefijo /api/v1/reports)."""

from datetime import date

from fastapi import APIRouter, Response

from app.contexts.reports.api.dependencies import DriverDayServiceDep, ReportServiceDep
from app.contexts.reports.api.export import report_to_csv
from app.contexts.reports.api.pdf import report_to_pdf
from app.contexts.reports.api.schemas import DashboardOut, DriverDayOut, PeriodReportOut
from app.contexts.reports.domain.model import ReportPeriod
from app.shared.api.dependencies import DriverUser, StaffReader
from app.shared.domain.time import utc_now

router = APIRouter(prefix="/reports", tags=["reports"])
# Resumen del día del conductor (prefijo /api/v1/drivers/me).
driver_router = APIRouter(prefix="/drivers/me", tags=["reports"])


@router.get("/dashboard", response_model=DashboardOut)
def dashboard(_: StaffReader, service: ReportServiceDep) -> DashboardOut:
    """Cifras del "Centro de control": viajes de hoy, buses en ruta, usuarios y alertas activas."""
    return DashboardOut.from_domain(service.dashboard())


@router.get("/summary", response_model=PeriodReportOut)
def summary(_: StaffReader, service: ReportServiceDep, period: ReportPeriod = ReportPeriod.WEEK) -> PeriodReportOut:
    """Viajes por día, tendencia, puntualidad y satisfacción de la semana o del mes."""
    return PeriodReportOut.from_domain(service.period_report(period))


@router.get(
    "/summary.csv",
    response_class=Response,
    responses={200: {"content": {"text/csv": {}}, "description": "Reporte en CSV"}},
)
def summary_csv(_: StaffReader, service: ReportServiceDep, period: ReportPeriod = ReportPeriod.WEEK) -> Response:
    """Descarga el mismo reporte en CSV."""
    report = service.period_report(period)
    filename = f"reporte-{report.first_day.isoformat()}-a-{report.last_day.isoformat()}.csv"
    return Response(
        # BOM al inicio: así Excel reconoce el UTF-8 y muestra bien las tildes.
        content="\ufeff" + report_to_csv(report),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get(
    "/summary.pdf",
    response_class=Response,
    responses={200: {"content": {"application/pdf": {}}, "description": "Reporte en PDF"}},
)
def summary_pdf(_: StaffReader, service: ReportServiceDep, period: ReportPeriod = ReportPeriod.WEEK) -> Response:
    """Descarga el reporte en PDF: indicadores, gráfico de viajes por día y tabla diaria."""
    report = service.period_report(period)
    filename = f"reporte-{report.first_day.isoformat()}-a-{report.last_day.isoformat()}.pdf"
    return Response(
        content=report_to_pdf(report, utc_now()),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@driver_router.get("/summary", response_model=DriverDayOut)
def my_day_summary(user: DriverUser, service: DriverDayServiceDep, day: date | None = None) -> DriverDayOut:
    """Resumen de la jornada: viajes, pasajeros, kilómetros, incidencias y viajes del día.

    ``day`` (AAAA-MM-DD) permite ver días anteriores, hasta 31 días atrás; por defecto, hoy.
    """
    return DriverDayOut.from_domain(service.summary(user.user_id, day))
