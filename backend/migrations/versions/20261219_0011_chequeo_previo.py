"""chequeo previo

Crea la tabla de chequeos previos del bus: sensores revisados solos y revisión visual del
conductor (frenos, luces y llantas) antes de cada viaje.

Revisión: 0011
Revisa: 0010
Creada: 2026-12-19 20:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0011"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0010"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [inspections] Chequeos: viaje, bus, conductor, sensores, fallas, nota, resultado y fecha.
    op.create_table(
        "inspections_pre_trip_checks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=False),
        sa.Column("vehicle_id", sa.Uuid(), nullable=False),
        sa.Column("driver_id", sa.Uuid(), nullable=False),
        sa.Column("sensors", sa.JSON(), nullable=False),
        sa.Column("failed_items", sa.JSON(), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("result", sa.String(length=10), nullable=False),
        sa.Column("performed_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_pre_trip_checks_trip_performed", "inspections_pre_trip_checks", ["trip_id", "performed_at"])
    op.create_index(
        "ix_pre_trip_checks_vehicle_performed", "inspections_pre_trip_checks", ["vehicle_id", "performed_at"]
    )


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index("ix_pre_trip_checks_vehicle_performed", table_name="inspections_pre_trip_checks")
    op.drop_index("ix_pre_trip_checks_trip_performed", table_name="inspections_pre_trip_checks")
    op.drop_table("inspections_pre_trip_checks")
