"""Inyección de dependencias de la API de monitoreo."""

from typing import Annotated

from fastapi import Depends

from app.contexts.monitoring.application.services import AlertService
from app.contexts.monitoring.infrastructure.adapters import FleetVehiclePlates
from app.contexts.monitoring.infrastructure.repository import SqlAlchemyVehicleAlertRepository
from app.shared.api.dependencies import UowDep


def get_alert_service(uow: UowDep) -> AlertService:
    """Arma el servicio de alertas con la sesión de la petición."""
    return AlertService(
        alerts=SqlAlchemyVehicleAlertRepository(uow.session),
        plates=FleetVehiclePlates(uow.session),
        uow=uow,
    )


# Atajo para inyectar el servicio en los endpoints.
AlertServiceDep = Annotated[AlertService, Depends(get_alert_service)]
