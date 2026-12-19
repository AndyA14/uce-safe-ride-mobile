"""Endpoints de calificaciones (prefijo /api/v1/ratings)."""

from uuid import UUID

from fastapi import APIRouter, status

from app.contexts.ratings.api.dependencies import RatingServiceDep
from app.contexts.ratings.api.schemas import DriverRatingsOut, RateTripIn, RatingOut
from app.shared.api.dependencies import CurrentUser, DriverUser, StudentUser

router = APIRouter(prefix="/ratings", tags=["ratings"])


# ---------- Estudiante ----------
@router.post("/trips/{trip_id}", response_model=RatingOut, status_code=status.HTTP_201_CREATED)
def rate_trip(trip_id: UUID, payload: RateTripIn, user: StudentUser, service: RatingServiceDep) -> RatingOut:
    """Califica un viaje que el estudiante hizo (subió al bus y su viaje terminó).

    409 si no hizo el viaje, ya lo calificó o pasaron más de 7 días.
    """
    rating = service.rate(user.user_id, trip_id, payload.stars, payload.highlights, payload.comment)
    return RatingOut.from_domain(rating)


@router.get("/trips/{trip_id}/me", response_model=RatingOut)
def my_trip_rating(trip_id: UUID, user: StudentUser, service: RatingServiceDep) -> RatingOut:
    """Calificación que el estudiante dio a ese viaje; 404 si todavía no lo calificó."""
    return RatingOut.from_domain(service.my_rating(user.user_id, trip_id))


# ---------- Nota del conductor ----------
# Va antes de /drivers/{driver_id} para que "me" no se lea como un id.
@router.get("/drivers/me", response_model=DriverRatingsOut)
def my_driver_ratings(user: DriverUser, service: RatingServiceDep) -> DriverRatingsOut:
    """Nota del conductor que consulta, con sus comentarios recientes (sin el nombre del estudiante)."""
    return DriverRatingsOut.from_domain(*service.my_summary(user))


@router.get("/drivers/{driver_id}", response_model=DriverRatingsOut)
def driver_ratings(driver_id: UUID, user: CurrentUser, service: RatingServiceDep) -> DriverRatingsOut:
    """Nota de un conductor. Los comentarios solo vienen para administradores y el propio conductor."""
    return DriverRatingsOut.from_domain(*service.driver_summary(user, driver_id))
