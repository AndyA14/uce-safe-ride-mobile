"""zonas de riesgo

Crea las zonas de riesgo y agrega a las alertas automáticas la zona de las alertas
RISK_ZONE.

Revisión: 0021
Revisa: 0020
Creada: 2026-12-21 08:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0021"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0020"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [monitoring] Círculos del mapa con un nivel de riesgo.
    op.create_table(
        "monitoring_risk_zones",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("radius_m", sa.Integer(), nullable=False),
        sa.Column("level", sa.String(length=10), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_monitoring_risk_zones_active"), "monitoring_risk_zones", ["active"], unique=False)
    # [monitoring] Zona de las alertas RISK_ZONE.
    with op.batch_alter_table("monitoring_vehicle_alerts") as batch:
        batch.add_column(sa.Column("zone_id", sa.Uuid(), nullable=True))


def downgrade() -> None:
    """Revierte el cambio del esquema (vuelve a la versión anterior)."""
    with op.batch_alter_table("monitoring_vehicle_alerts") as batch:
        batch.drop_column("zone_id")
    op.drop_index(op.f("ix_monitoring_risk_zones_active"), table_name="monitoring_risk_zones")
    op.drop_table("monitoring_risk_zones")
