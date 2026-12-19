"""Tablas del contexto de calificaciones."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, SmallInteger, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.shared.infrastructure.database import Base


class TripRatingRecord(Base):
    """Calificación de un estudiante a un viaje."""

    __tablename__ = "ratings_trip_ratings"
    __table_args__ = (
        # Un estudiante califica cada viaje una sola vez, aunque envíe dos veces a la vez.
        UniqueConstraint("trip_id", "student_id", name="uq_rating_trip_student"),
        # Nota del conductor y sus últimas calificaciones.
        Index("ix_ratings_driver_created", "driver_id", "created_at"),
    )

    # Identificador de la calificación.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Viaje, estudiante que califica, conductor, ruta y bus del viaje.
    trip_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    driver_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    route_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    vehicle_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    # Estrellas de 1 a 5.
    stars: Mapped[int] = mapped_column(SmallInteger)
    # Comentario para el conductor (nulo si no escribió nada).
    comment: Mapped[str | None] = mapped_column(Text)
    # Fecha de la calificación.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    # Lo que destacó, una fila por cada cosa (así se cuentan con GROUP BY).
    highlights: Mapped[list["RatingHighlightRecord"]] = relationship(cascade="all, delete-orphan", lazy="selectin")


class RatingHighlightRecord(Base):
    """Cada cosa que el estudiante destacó en una calificación (Highlight)."""

    __tablename__ = "ratings_highlights"

    # Calificación a la que pertenece y lo que destacó; juntos forman la clave.
    rating_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("ratings_trip_ratings.id", ondelete="CASCADE"), primary_key=True
    )
    highlight: Mapped[str] = mapped_column(String(20), primary_key=True)
