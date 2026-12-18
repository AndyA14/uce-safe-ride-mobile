"""incidencias y alertas SOS

Crea la tabla donde se guardan las incidencias que conductores y estudiantes envían a la
central de transporte UCE (tráfico, falla mecánica, accidente, alerta SOS...).

Revisión: 0004
Revisa: 0003
Creada: 2026-12-17 15:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0004"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0003"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [safety] Incidencias: quién reportó, tipo, descripción, ubicación, viaje del momento,
    # estado en la central y quién/cuándo la atendió, cerró o canceló.
    op.create_table(
        "safety_incidents",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("reporter_id", sa.Uuid(), nullable=False),
        sa.Column("reporter_role", sa.String(length=20), nullable=False),
        sa.Column("kind", sa.String(length=20), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("trip_id", sa.Uuid(), nullable=True),
        sa.Column("route_id", sa.Uuid(), nullable=True),
        sa.Column("vehicle_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("reported_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("acknowledged_by", sa.Uuid(), nullable=True),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("resolved_by", sa.Uuid(), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("resolution_note", sa.Text(), nullable=True),
        sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    # Panel de la central: filtra por estado y ordena por fecha.
    op.create_index("ix_safety_incidents_status_reported", "safety_incidents", ["status", "reported_at"])
    # "Mis reportes" y la búsqueda del SOS activo de un usuario.
    op.create_index("ix_safety_incidents_reporter_reported", "safety_incidents", ["reporter_id", "reported_at"])
    # Incidencias de un viaje concreto.
    op.create_index(op.f("ix_safety_incidents_trip_id"), "safety_incidents", ["trip_id"])


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index(op.f("ix_safety_incidents_trip_id"), table_name="safety_incidents")
    op.drop_index("ix_safety_incidents_reporter_reported", table_name="safety_incidents")
    op.drop_index("ix_safety_incidents_status_reported", table_name="safety_incidents")
    op.drop_table("safety_incidents")
