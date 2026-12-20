"""alertas automáticas

Crea la tabla de alertas automáticas de los buses (exceso de velocidad, GPS sin señal y
batería baja), con un índice único parcial: una sola alerta abierta por bus y tipo.

Revisión: 0010
Revisa: 0009
Creada: 2026-12-19 15:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0010"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0009"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Condición de alerta abierta para el índice único parcial (igual en PostgreSQL y SQLite).
OPEN = "status = 'OPEN'"


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [monitoring] Alertas: bus, viaje, tipo, estado, peor valor, ubicación y cierre.
    op.create_table(
        "monitoring_vehicle_alerts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("vehicle_id", sa.Uuid(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=True),
        sa.Column("kind", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("opened_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("resolved_by", sa.Uuid(), nullable=True),
        sa.Column("resolution_note", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "uq_vehicle_alerts_open_kind",
        "monitoring_vehicle_alerts",
        ["vehicle_id", "kind"],
        unique=True,
        postgresql_where=sa.text(OPEN),
        sqlite_where=sa.text(OPEN),
    )
    op.create_index("ix_vehicle_alerts_status_opened", "monitoring_vehicle_alerts", ["status", "opened_at"])


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index("ix_vehicle_alerts_status_opened", table_name="monitoring_vehicle_alerts")
    op.drop_index("uq_vehicle_alerts_open_kind", table_name="monitoring_vehicle_alerts")
    op.drop_table("monitoring_vehicle_alerts")
