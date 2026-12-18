"""avisos de llegada

Crea la tabla que registra a qué estudiantes ya se avisó que su bus está por llegar a su
parada, para enviar ese aviso una sola vez por viaje.

Revisión: 0005
Revisa: 0004
Creada: 2026-12-18 15:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0005"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0004"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [tracking] Avisos "tu bus está por llegar": viaje, ruta, estudiante, parada, llegada
    # estimada y fecha. El índice único evita avisar dos veces al mismo estudiante en un viaje.
    op.create_table(
        "tracking_arrival_alerts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("stop_id", sa.Uuid(), nullable=False),
        sa.Column("eta_seconds", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("trip_id", "student_id", name="uq_arrival_alert_trip_student"),
    )


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_table("tracking_arrival_alerts")
