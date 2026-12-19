"""Esquemas de entrada y salida de la API de calificaciones."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contexts.ratings.domain.model import (
    MAX_COMMENT_LENGTH,
    MAX_STARS,
    MIN_STARS,
    DriverRatingSummary,
    Highlight,
    TripRating,
)


class RateTripIn(BaseModel):
    """Lo que envía la pantalla "Califica tu viaje"."""

    stars: int = Field(ge=MIN_STARS, le=MAX_STARS, examples=[4])
    # Lo que destaca (opcional); los repetidos se ignoran.
    highlights: list[Highlight] = Field(default_factory=list, max_length=len(Highlight))
    # "Comentario para el conductor" (opcional).
    comment: str | None = Field(default=None, max_length=MAX_COMMENT_LENGTH)


class RatingOut(BaseModel):
    """Calificación propia del estudiante."""

    id: UUID
    trip_id: UUID
    driver_id: UUID
    stars: int
    # Texto bajo las estrellas ("Muy bueno").
    label: str
    highlights: list[Highlight]
    comment: str | None
    created_at: datetime

    @classmethod
    def from_domain(cls, r: TripRating) -> "RatingOut":
        return cls(
            id=r.id,
            trip_id=r.trip_id,
            driver_id=r.driver_id,
            stars=r.stars,
            label=r.label,
            highlights=list(r.highlights),
            comment=r.comment,
            created_at=r.created_at,
        )


class ReceivedRatingOut(BaseModel):
    """Calificación vista por el conductor o el administrador.

    No dice qué estudiante la escribió: así nadie teme represalias por una nota baja.
    """

    trip_id: UUID
    stars: int
    highlights: list[Highlight]
    comment: str | None
    created_at: datetime

    @classmethod
    def from_domain(cls, r: TripRating) -> "ReceivedRatingOut":
        return cls(
            trip_id=r.trip_id,
            stars=r.stars,
            highlights=list(r.highlights),
            comment=r.comment,
            created_at=r.created_at,
        )


class DriverRatingsOut(BaseModel):
    """Nota de un conductor ("Perfil del conductor")."""

    driver_id: UUID
    count: int
    # Promedio con un decimal (null si todavía no tiene calificaciones).
    average: float | None
    # Calificaciones por estrella, de 5 a 1; las claves son texto porque JSON no admite números.
    distribution: dict[str, int]
    # Veces que destacaron cada cosa.
    highlights: dict[Highlight, int]
    # Comentarios recientes: solo para el propio conductor y los administradores.
    recent: list[ReceivedRatingOut]

    @classmethod
    def from_domain(cls, summary: DriverRatingSummary, recent: list[TripRating]) -> "DriverRatingsOut":
        return cls(
            driver_id=summary.driver_id,
            count=summary.count,
            average=summary.average,
            distribution={str(stars): n for stars, n in summary.distribution.items()},
            highlights=summary.highlights,
            recent=[ReceivedRatingOut.from_domain(r) for r in recent],
        )
