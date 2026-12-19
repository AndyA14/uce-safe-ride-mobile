"""Inyección de dependencias de la API de calificaciones."""

from typing import Annotated

from fastapi import Depends

from app.contexts.ratings.application.services import RatingService
from app.contexts.ratings.infrastructure.adapters import FleetDriverDirectory, TripsRideHistory
from app.contexts.ratings.infrastructure.repository import SqlAlchemyRatingRepository
from app.shared.api.dependencies import UowDep


def get_rating_service(uow: UowDep) -> RatingService:
    """Arma el servicio de calificaciones con la sesión de la petición."""
    return RatingService(
        ratings=SqlAlchemyRatingRepository(uow.session),
        rides=TripsRideHistory(uow.session),
        drivers=FleetDriverDirectory(uow.session),
        uow=uow,
    )


# Atajo para inyectar el servicio en los endpoints.
RatingServiceDep = Annotated[RatingService, Depends(get_rating_service)]
