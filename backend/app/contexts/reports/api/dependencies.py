"""Inyección de dependencias de la API de reportes."""

from typing import Annotated

from fastapi import Depends

from app.contexts.reports.application.driver_day import DriverDayService
from app.contexts.reports.application.services import ReportService
from app.contexts.reports.infrastructure.adapters import (
    DriverDayAdapter,
    FleetStatsAdapter,
    IdentityUserStats,
    RatingsStats,
    SafetyAlertStats,
    TripsStats,
)
from app.shared.api.dependencies import UowDep


def get_report_service(uow: UowDep) -> ReportService:
    """Arma el servicio de reportes con la sesión de la petición."""
    session = uow.session
    return ReportService(
        trips=TripsStats(session),
        fleet=FleetStatsAdapter(session),
        users=IdentityUserStats(session),
        safety=SafetyAlertStats(session),
        ratings=RatingsStats(session),
    )


# Atajo para inyectar el servicio en los endpoints.
ReportServiceDep = Annotated[ReportService, Depends(get_report_service)]


def get_driver_day_service(uow: UowDep) -> DriverDayService:
    """Arma el servicio del resumen del día del conductor."""
    return DriverDayService(DriverDayAdapter(uow.session))


# Atajo para inyectar el servicio del resumen del conductor.
DriverDayServiceDep = Annotated[DriverDayService, Depends(get_driver_day_service)]
