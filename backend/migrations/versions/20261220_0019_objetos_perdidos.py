"""objetos perdidos

Crea los reportes de objetos perdidos de los estudiantes y el registro de objetos
encontrados en los buses.

Revisión: 0019
Revisa: 0018
Creada: 2026-12-20 20:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0019"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0018"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [support] Lo que reportan perdido los estudiantes.
    op.create_table(
        "support_lost_items",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("category", sa.String(length=20), nullable=False),
        sa.Column("description", sa.String(length=300), nullable=False),
        sa.Column("lost_on", sa.Date(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=True),
        sa.Column("route_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=10), nullable=False),
        sa.Column("reported_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("found_item_id", sa.Uuid(), nullable=True),
        sa.Column("pickup_place", sa.String(length=150), nullable=True),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_support_lost_items_student_id"), "support_lost_items", ["student_id"])
    op.create_index(op.f("ix_support_lost_items_status"), "support_lost_items", ["status"])
    # [support] Lo que se encontró en los buses.
    op.create_table(
        "support_found_items",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("category", sa.String(length=20), nullable=False),
        sa.Column("description", sa.String(length=300), nullable=False),
        sa.Column("found_on", sa.Date(), nullable=False),
        sa.Column("registered_by", sa.Uuid(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=10), nullable=False),
        sa.Column("registered_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("report_id", sa.Uuid(), nullable=True),
        sa.Column("returned_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_support_found_items_category"), "support_found_items", ["category"])
    op.create_index(op.f("ix_support_found_items_status"), "support_found_items", ["status"])


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index(op.f("ix_support_found_items_status"), table_name="support_found_items")
    op.drop_index(op.f("ix_support_found_items_category"), table_name="support_found_items")
    op.drop_table("support_found_items")
    op.drop_index(op.f("ix_support_lost_items_status"), table_name="support_lost_items")
    op.drop_index(op.f("ix_support_lost_items_student_id"), table_name="support_lost_items")
    op.drop_table("support_lost_items")
