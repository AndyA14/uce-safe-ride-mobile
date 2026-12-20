"""recordatorios de viaje

Crea la tabla de recordatorios de viaje de los estudiantes (ruta, parada, sentido, hora,
días de la semana y minutos de anticipación).

Revisión: 0014
Revisa: 0013
Creada: 2026-12-20 03:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0014"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0013"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [riders] Recordatorios: dueño, ruta, parada, sentido, hora, repetición y último aviso.
    op.create_table(
        "riders_trip_reminders",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("stop_id", sa.Uuid(), nullable=False),
        sa.Column("direction", sa.String(length=10), nullable=False),
        sa.Column("at", sa.Time(), nullable=False),
        sa.Column("repeat_weekly", sa.Boolean(), nullable=False),
        sa.Column("weekdays", sa.String(length=20), nullable=False),
        sa.Column("lead_minutes", sa.Integer(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_sent_on", sa.Date(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_riders_trip_reminders_owner_id"), "riders_trip_reminders", ["owner_id"])
    op.create_index(op.f("ix_riders_trip_reminders_active"), "riders_trip_reminders", ["active"])


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index(op.f("ix_riders_trip_reminders_active"), table_name="riders_trip_reminders")
    op.drop_index(op.f("ix_riders_trip_reminders_owner_id"), table_name="riders_trip_reminders")
    op.drop_table("riders_trip_reminders")
