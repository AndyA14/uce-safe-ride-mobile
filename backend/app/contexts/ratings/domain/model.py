"""Modelo de dominio de las calificaciones (pantalla "Estudiante/Calificar viaje").

Al terminar un viaje, el estudiante que lo hizo puede calificarlo una sola vez: de 1 a 5
estrellas, con lo que destacaría (puntual, conducción segura…) y un comentario opcional para
el conductor. Con todas las calificaciones se arma la nota del conductor.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.time import utc_now

# Rango de estrellas permitido.
MIN_STARS = 1
MAX_STARS = 5
# Largo máximo del comentario para el conductor.
MAX_COMMENT_LENGTH = 280
# Plazo para calificar desde que el estudiante terminó el viaje. Pasado este tiempo la
# experiencia ya no está fresca y la calificación pierde valor.
RATING_WINDOW = timedelta(days=7)

# Texto que muestra la app bajo las estrellas ("Muy bueno · 4 de 5").
STAR_LABELS = {1: "Malo", 2: "Regular", 3: "Bueno", 4: "Muy bueno", 5: "Excelente"}


class Highlight(StrEnum):
    """Lo que el estudiante destaca del viaje (botones de "¿Qué destacarías?")."""

    # "Puntual".
    PUNCTUAL = "PUNCTUAL"
    # "Conducción segura".
    SAFE_DRIVING = "SAFE_DRIVING"
    # "Amable".
    FRIENDLY = "FRIENDLY"
    # "Bus limpio".
    CLEAN_BUS = "CLEAN_BUS"


@dataclass(frozen=True)
class RiddenTrip:
    """Viaje que el estudiante realmente hizo, copiado del contexto trips.

    Solo existe si el estudiante subió al bus y su viaje terminó (se bajó o el conductor
    finalizó el viaje). Guarda lo que la calificación necesita conocer.
    """

    trip_id: UUID
    route_id: UUID
    vehicle_id: UUID
    # Conductor del viaje (perfil de fleet, no la cuenta de usuario).
    driver_id: UUID
    # Cuándo terminó el viaje para este estudiante.
    finished_at: datetime


@dataclass(kw_only=True, eq=False)
class TripRating(AggregateRoot):
    """Calificación de un estudiante a un viaje que hizo."""

    trip_id: UUID
    student_id: UUID
    driver_id: UUID
    route_id: UUID
    vehicle_id: UUID
    # Estrellas de 1 a 5.
    stars: int
    # Lo que destacó, sin repetidos y en orden fijo.
    highlights: tuple[Highlight, ...] = ()
    # Comentario para el conductor (None si no escribió nada).
    comment: str | None = None
    created_at: datetime = field(default_factory=utc_now)

    @classmethod
    def submit(
        cls,
        *,
        student_id: UUID,
        ride: RiddenTrip,
        stars: int,
        highlights: list[Highlight] | tuple[Highlight, ...] = (),
        comment: str | None = None,
        now: datetime | None = None,
    ) -> "TripRating":
        """Crea la calificación validando estrellas, comentario y plazo."""
        now = now or utc_now()
        if not MIN_STARS <= stars <= MAX_STARS:
            raise InvalidValue(f"La calificación va de {MIN_STARS} a {MAX_STARS} estrellas")
        comment = (comment or "").strip() or None
        if comment is not None and len(comment) > MAX_COMMENT_LENGTH:
            raise InvalidValue(f"El comentario admite hasta {MAX_COMMENT_LENGTH} caracteres")
        if now - ride.finished_at > RATING_WINDOW:
            raise BusinessRuleViolation(f"Solo puedes calificar un viaje durante {RATING_WINDOW.days} días")
        return cls(
            trip_id=ride.trip_id,
            student_id=student_id,
            driver_id=ride.driver_id,
            route_id=ride.route_id,
            vehicle_id=ride.vehicle_id,
            stars=stars,
            # Quita repetidos y deja siempre el mismo orden (el de la pantalla).
            highlights=tuple(h for h in Highlight if h in set(highlights)),
            comment=comment,
            created_at=now,
        )

    @property
    def label(self) -> str:
        """Texto de las estrellas ("Muy bueno")."""
        return STAR_LABELS[self.stars]


@dataclass(frozen=True)
class DriverRatingSummary:
    """Nota de un conductor ("Perfil del conductor" y panel del administrador)."""

    driver_id: UUID
    # Cantidad de calificaciones recibidas.
    count: int
    # Promedio de estrellas con un decimal (None si todavía no tiene calificaciones).
    average: float | None
    # Cuántas calificaciones hay de cada estrella: {5: 10, 4: 3, ...}; incluye las de cero.
    distribution: dict[int, int]
    # Cuántas veces destacaron cada cosa: {"PUNCTUAL": 8, ...}; incluye las de cero.
    highlights: dict[Highlight, int]
