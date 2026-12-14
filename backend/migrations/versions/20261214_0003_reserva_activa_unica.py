"""reserva activa única

Agrega un índice único parcial para que cada estudiante tenga como máximo una reserva
activa (RESERVED o BOARDED), aunque lleguen dos reservas al mismo tiempo.

Revisión: 0003
Revisa: 0002
Creada: 2026-12-14 19:00:00+00:00
"""

from collections.abc import Sequence
from datetime import UTC, datetime

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0003"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0002"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

INDEX = "uq_reservations_active_student"
ACTIVE = "status IN ('RESERVED', 'BOARDED')"


def _close_duplicated_reservations() -> None:
    """Si un estudiante ya tiene varias reservas activas, deja solo la más reciente.

    Sin este paso el índice no se podría crear en bases con datos. Las demás se cierran
    como NO_SHOW (en la práctica son reservas de viajes vencidos que nunca arrancaron).
    """
    bind = op.get_bind()
    rows = bind.execute(
        sa.text(
            f"SELECT id, student_id FROM trips_reservations WHERE {ACTIVE} ORDER BY student_id, reserved_at DESC, id"
        )
    ).all()
    seen: set = set()
    duplicated = []
    for reservation_id, student_id in rows:
        if student_id in seen:
            duplicated.append(reservation_id)
        seen.add(student_id)
    if not duplicated:
        return
    update = sa.text("UPDATE trips_reservations SET status = 'NO_SHOW', finished_at = :now WHERE id = :id").bindparams(
        sa.bindparam("now", type_=sa.DateTime(timezone=True))
    )
    now = datetime.now(UTC)
    bind.execute(update, [{"id": reservation_id, "now": now} for reservation_id in duplicated])


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    _close_duplicated_reservations()
    # [trips] La condición del índice es la misma en PostgreSQL y SQLite.
    op.create_index(
        INDEX,
        "trips_reservations",
        ["student_id"],
        unique=True,
        postgresql_where=sa.text(ACTIVE),
        sqlite_where=sa.text(ACTIVE),
    )


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    # Las reservas cerradas por la limpieza no se reabren.
    op.drop_index(INDEX, table_name="trips_reservations")
