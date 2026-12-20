"""Inyección de dependencias de la API de reportes."""

from typing import Annotated

from fastapi import Depends

from app.contexts.reports.application.services import ReportService
from app.contexts.reports.infrastructure.adapters import (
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
