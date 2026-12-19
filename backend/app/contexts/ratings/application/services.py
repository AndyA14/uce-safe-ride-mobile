"""Casos de uso de las calificaciones."""

from uuid import UUID

from app.contexts.ratings.application.ports import DriverDirectory, RideHistory
from app.contexts.ratings.domain.model import DriverRatingSummary, Highlight, TripRating
from app.contexts.ratings.domain.repository import RatingRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import BusinessRuleViolation, ConcurrentWriteConflict, NotFound, PermissionDenied
from app.shared.domain.roles import Role
from app.shared.security.tokens import TokenClaims

# Cuántos comentarios recientes se muestran al conductor y al administrador.
RECENT_RATINGS = 20


class RatingService:
    def __init__(
        self,
        ratings: RatingRepository,
        rides: RideHistory,
        drivers: DriverDirectory,
        uow: UnitOfWork,
    ) -> None:
        self._ratings = ratings
        self._rides = rides
        self._drivers = drivers
        self._uow = uow

    # ---------- Estudiante ----------
    def rate(
        self,
        student_id: UUID,
        trip_id: UUID,
        stars: int,
        highlights: list[Highlight],
        comment: str | None,
    ) -> TripRating:
        """El estudiante califica un viaje que hizo. Solo una vez por viaje."""
        ride = self._rides.ridden_trip(student_id, trip_id)
        if ride is None:
            raise BusinessRuleViolation("Solo puedes calificar un viaje que hiciste y ya terminó")
        if self._ratings.of_student_trip(student_id, trip_id) is not None:
            raise BusinessRuleViolation("Ya calificaste este viaje")
        rating = TripRating.submit(
            student_id=student_id, ride=ride, stars=stars, highlights=highlights, comment=comment
        )
        self._ratings.add(rating)
        self._uow.track(rating)
        try:
            self._uow.commit()
        except ConcurrentWriteConflict:
            # Llegaron dos envíos a la vez: la base solo guardó el primero.
            raise BusinessRuleViolation("Ya calificaste este viaje") from None
        return rating

    def my_rating(self, student_id: UUID, trip_id: UUID) -> TripRating:
        """Calificación que el estudiante dio a un viaje (para no mostrarle otra vez la pantalla)."""
        rating = self._ratings.of_student_trip(student_id, trip_id)
        if rating is None:
            raise NotFound("Todavía no calificaste este viaje")
        return rating

    # ---------- Nota del conductor ----------
    def driver_summary(self, actor: TokenClaims, driver_id: UUID) -> tuple[DriverRatingSummary, list[TripRating]]:
        """Nota de un conductor.

        Cualquier usuario ve el promedio y los destacados ("Perfil del conductor"). Los
        comentarios solo los ven el propio conductor y los administradores; para los demás la
        lista viene vacía.
        """
        if not self._drivers.exists(driver_id):
            raise NotFound("Conductor no encontrado")
        summary = self._ratings.summary_of_driver(driver_id)
        can_read_comments = actor.role == Role.ADMIN or self._drivers.driver_id_of_user(actor.user_id) == driver_id
        recent = self._ratings.recent_of_driver(driver_id, RECENT_RATINGS) if can_read_comments else []
        return summary, recent

    def my_summary(self, actor: TokenClaims) -> tuple[DriverRatingSummary, list[TripRating]]:
        """Nota del conductor que consulta, con sus comentarios recientes."""
        driver_id = self._drivers.driver_id_of_user(actor.user_id)
        if driver_id is None:
            raise PermissionDenied("Tu cuenta no tiene un perfil de conductor")
        return self.driver_summary(actor, driver_id)
