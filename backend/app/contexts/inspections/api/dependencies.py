"""Inyección de dependencias de la API del chequeo previo."""

from typing import Annotated

from fastapi import Depends

from app.contexts.inspections.application.services import PreTripCheckService
from app.contexts.inspections.infrastructure.adapters import DevicesVehicleDevices, TripsCheckTrips
from app.contexts.inspections.infrastructure.repository import SqlAlchemyPreTripCheckRepository
from app.shared.api.dependencies import UowDep


def get_pre_trip_check_service(uow: UowDep) -> PreTripCheckService:
    """Arma el servicio con la sesión de la petición."""
    return PreTripCheckService(
        checks=SqlAlchemyPreTripCheckRepository(uow.session),
        trips=TripsCheckTrips(uow.session),
        devices=DevicesVehicleDevices(uow.session),
        uow=uow,
    )


# Atajo para inyectar el servicio en los endpoints.
PreTripCheckServiceDep = Annotated[PreTripCheckService, Depends(get_pre_trip_check_service)]
