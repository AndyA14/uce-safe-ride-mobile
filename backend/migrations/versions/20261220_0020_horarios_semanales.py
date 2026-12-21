"""horarios semanales

Crea los horarios semanales, el registro de qué viaje creó cada horario cada día y las
suscripciones de los estudiantes (reserva automática).

Revisión: 0020
Revisa: 0019
Creada: 2026-12-21 05:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0020"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0019"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [trips] Salidas que se repiten cada semana.
    op.create_table(
        "trips_weekly_schedules",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("driver_id", sa.Uuid(), nullable=False),
        sa.Column("vehicle_id", sa.Uuid(), nullable=False),
        sa.Column("weekdays", sa.String(length=13), nullable=False),
        sa.Column("departure_time", sa.Time(), nullable=False),
        sa.Column("capacity", sa.Integer(), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_trips_weekly_schedules_route_id"), "trips_weekly_schedules", ["route_id"])
    op.create_index(op.f("ix_trips_weekly_schedules_active"), "trips_weekly_schedules", ["active"])
    # [trips] Viaje creado por cada horario cada día (uno solo).
    op.create_table(
        "trips_schedule_runs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("schedule_id", sa.Uuid(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("schedule_id", "day", name="uq_trips_schedule_run_day"),
    )
    op.create_index(op.f("ix_trips_schedule_runs_schedule_id"), "trips_schedule_runs", ["schedule_id"])
    op.create_index(op.f("ix_trips_schedule_runs_trip_id"), "trips_schedule_runs", ["trip_id"])
    # [trips] Suscripciones de los estudiantes a los horarios.
    op.create_table(
        "trips_schedule_subscriptions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("schedule_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("stop_id", sa.Uuid(), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_trip_id", sa.Uuid(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("schedule_id", "student_id", name="uq_trips_subscription_student"),
    )
    op.create_index(
        op.f("ix_trips_schedule_subscriptions_schedule_id"), "trips_schedule_subscriptions", ["schedule_id"]
    )
    op.create_index(op.f("ix_trips_schedule_subscriptions_student_id"), "trips_schedule_subscriptions", ["student_id"])


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index(op.f("ix_trips_schedule_subscriptions_student_id"), table_name="trips_schedule_subscriptions")
    op.drop_index(op.f("ix_trips_schedule_subscriptions_schedule_id"), table_name="trips_schedule_subscriptions")
    op.drop_table("trips_schedule_subscriptions")
    op.drop_index(op.f("ix_trips_schedule_runs_trip_id"), table_name="trips_schedule_runs")
    op.drop_index(op.f("ix_trips_schedule_runs_schedule_id"), table_name="trips_schedule_runs")
    op.drop_table("trips_schedule_runs")
    op.drop_index(op.f("ix_trips_weekly_schedules_active"), table_name="trips_weekly_schedules")
    op.drop_index(op.f("ix_trips_weekly_schedules_route_id"), table_name="trips_weekly_schedules")
    op.drop_table("trips_weekly_schedules")
