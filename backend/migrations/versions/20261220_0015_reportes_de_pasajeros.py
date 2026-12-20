"""reportes de pasajeros

Crea las tablas de reportes de pasajeros, suspensiones de cuentas y apelaciones.

Revisión: 0015
Revisa: 0014
Creada: 2026-12-20 04:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0015"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0014"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [conduct] Reportes de los conductores: uno por pasajero y viaje.
    op.create_table(
        "conduct_passenger_reports",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("reporter_id", sa.Uuid(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("vehicle_id", sa.Uuid(), nullable=False),
        sa.Column("reason", sa.String(length=20), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("ai_suggestion", sa.String(length=20), nullable=True),
        sa.Column("ai_confidence", sa.String(length=10), nullable=True),
        sa.Column("boarding_denied", sa.Boolean(), nullable=False),
        sa.Column("reported_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("reviewed_by", sa.Uuid(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("resolution_note", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("trip_id", "student_id", name="uq_conduct_report_trip_student"),
    )
    op.create_index(op.f("ix_conduct_passenger_reports_student_id"), "conduct_passenger_reports", ["student_id"])
    op.create_index(op.f("ix_conduct_passenger_reports_status"), "conduct_passenger_reports", ["status"])
    # [conduct] Suspensiones: una por reporte; el fin se guarda para buscar las vigentes.
    op.create_table(
        "conduct_suspensions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("report_id", sa.Uuid(), nullable=False),
        sa.Column("reason", sa.String(length=20), nullable=False),
        sa.Column("days", sa.Integer(), nullable=False),
        sa.Column("decided_by", sa.Uuid(), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("lifted_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("report_id"),
    )
    op.create_index(op.f("ix_conduct_suspensions_student_id"), "conduct_suspensions", ["student_id"])
    op.create_index(op.f("ix_conduct_suspensions_ends_at"), "conduct_suspensions", ["ends_at"])
    # [conduct] Apelaciones: una por suspensión.
    op.create_table(
        "conduct_appeals",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("suspension_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("resolved_by", sa.Uuid(), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("response", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("suspension_id"),
    )
    op.create_index(op.f("ix_conduct_appeals_status"), "conduct_appeals", ["status"])


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index(op.f("ix_conduct_appeals_status"), table_name="conduct_appeals")
    op.drop_table("conduct_appeals")
    op.drop_index(op.f("ix_conduct_suspensions_ends_at"), table_name="conduct_suspensions")
    op.drop_index(op.f("ix_conduct_suspensions_student_id"), table_name="conduct_suspensions")
    op.drop_table("conduct_suspensions")
    op.drop_index(op.f("ix_conduct_passenger_reports_status"), table_name="conduct_passenger_reports")
    op.drop_index(op.f("ix_conduct_passenger_reports_student_id"), table_name="conduct_passenger_reports")
    op.drop_table("conduct_passenger_reports")
