"""recibos de expo

Guarda los tickets que devuelve Expo al aceptar cada notificación push, para pedir después
su recibo (si llegó de verdad al teléfono).

Revisión: 0022
Revisa: 0021
Creada: 2026-12-21 10:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0022"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0021"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [notifications] Tickets de Expo pendientes de revisar su recibo.
    op.create_table(
        "notifications_push_tickets",
        sa.Column("ticket_id", sa.String(length=64), nullable=False),
        sa.Column("token", sa.String(length=255), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("ticket_id"),
    )
    op.create_index(
        op.f("ix_notifications_push_tickets_sent_at"), "notifications_push_tickets", ["sent_at"], unique=False
    )


def downgrade() -> None:
    """Revierte el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index(op.f("ix_notifications_push_tickets_sent_at"), table_name="notifications_push_tickets")
    op.drop_table("notifications_push_tickets")
