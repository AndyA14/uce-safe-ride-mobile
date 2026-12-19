"""calificaciones

Crea las tablas de las calificaciones de los viajes y de lo que cada estudiante destacó
(puntual, conducción segura, amable, bus limpio).

Revisión: 0008
Revisa: 0007
Creada: 2026-12-19 10:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0008"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0007"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [ratings] Una calificación por estudiante y viaje, con el conductor, la ruta y el bus.
    op.create_table(
        "ratings_trip_ratings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("driver_id", sa.Uuid(), nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("vehicle_id", sa.Uuid(), nullable=False),
        sa.Column("stars", sa.SmallInteger(), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("trip_id", "student_id", name="uq_rating_trip_student"),
    )
    op.create_index("ix_ratings_driver_created", "ratings_trip_ratings", ["driver_id", "created_at"])
    # [ratings] Lo que destacó cada calificación (una fila por cosa destacada).
    op.create_table(
        "ratings_highlights",
        sa.Column("rating_id", sa.Uuid(), nullable=False),
        sa.Column("highlight", sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(["rating_id"], ["ratings_trip_ratings.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("rating_id", "highlight"),
    )


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_table("ratings_highlights")
    op.drop_index("ix_ratings_driver_created", table_name="ratings_trip_ratings")
    op.drop_table("ratings_trip_ratings")
