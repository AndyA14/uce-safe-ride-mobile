"""Repositorio de calificaciones con SQLAlchemy."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.contexts.ratings.domain.model import MAX_STARS, MIN_STARS, DriverRatingSummary, Highlight, TripRating
from app.contexts.ratings.domain.repository import RatingRepository
from app.contexts.ratings.infrastructure.orm import RatingHighlightRecord, TripRatingRecord
from app.shared.domain.time import as_utc


def _to_domain(r: TripRatingRecord) -> TripRating:
    """Convierte una fila de la tabla en el objeto de dominio TripRating."""
    chosen = {h.highlight for h in r.highlights}
    return TripRating(
        id=r.id,
        trip_id=r.trip_id,
        student_id=r.student_id,
        driver_id=r.driver_id,
        route_id=r.route_id,
        vehicle_id=r.vehicle_id,
        stars=r.stars,
        # Mismo orden fijo que usa el dominio.
        highlights=tuple(h for h in Highlight if h.value in chosen),
        comment=r.comment,
        created_at=as_utc(r.created_at),
    )


class SqlAlchemyRatingRepository(RatingRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, rating: TripRating) -> None:
        self._session.add(
            TripRatingRecord(
                id=rating.id,
                trip_id=rating.trip_id,
                student_id=rating.student_id,
                driver_id=rating.driver_id,
                route_id=rating.route_id,
                vehicle_id=rating.vehicle_id,
                stars=rating.stars,
                comment=rating.comment,
                created_at=rating.created_at,
                highlights=[RatingHighlightRecord(highlight=h.value) for h in rating.highlights],
            )
        )

    def of_student_trip(self, student_id: UUID, trip_id: UUID) -> TripRating | None:
        row = self._session.scalar(
            select(TripRatingRecord).where(
                TripRatingRecord.student_id == student_id, TripRatingRecord.trip_id == trip_id
            )
        )
        return _to_domain(row) if row else None

    def summary_of_driver(self, driver_id: UUID) -> DriverRatingSummary:
        # Cantidad de calificaciones por estrella (las que no aparecen valen cero).
        per_star = dict(
            self._session.execute(
                select(TripRatingRecord.stars, func.count())
                .where(TripRatingRecord.driver_id == driver_id)
                .group_by(TripRatingRecord.stars)
            ).all()
        )
        distribution = {stars: per_star.get(stars, 0) for stars in range(MAX_STARS, MIN_STARS - 1, -1)}
        count = sum(distribution.values())
        total = sum(stars * n for stars, n in distribution.items())
        # Veces que destacaron cada cosa en las calificaciones del conductor.
        per_highlight = dict(
            self._session.execute(
                select(RatingHighlightRecord.highlight, func.count())
                .join(TripRatingRecord, TripRatingRecord.id == RatingHighlightRecord.rating_id)
                .where(TripRatingRecord.driver_id == driver_id)
                .group_by(RatingHighlightRecord.highlight)
            ).all()
        )
        return DriverRatingSummary(
            driver_id=driver_id,
            count=count,
            average=round(total / count, 1) if count else None,
            distribution=distribution,
            highlights={h: per_highlight.get(h.value, 0) for h in Highlight},
        )

    def recent_of_driver(self, driver_id: UUID, limit: int = 20) -> list[TripRating]:
        rows = self._session.scalars(
            select(TripRatingRecord)
            .where(TripRatingRecord.driver_id == driver_id)
            .order_by(TripRatingRecord.created_at.desc())
            .limit(limit)
        )
        return [_to_domain(r) for r in rows]
