"""registro de accesos

Crea la tabla del registro de accesos: inicios de sesión exitosos y fallidos, bloqueos,
cierres de sesión y reusos de tokens de renovación (posible robo de sesión).

Revisión: 0016
Revisa: 0015
Creada: 2026-12-20 05:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0016"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0015"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [identity] Registro de accesos: evento, correo, cuenta, IP, navegador o app y fecha.
    op.create_table(
        "identity_access_log",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("event", sa.String(length=30), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=True),
        sa.Column("user_id", sa.Uuid(), nullable=True),
        sa.Column("ip", sa.String(length=45), nullable=True),
        sa.Column("user_agent", sa.String(length=200), nullable=True),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_identity_access_log_event"), "identity_access_log", ["event"])
    op.create_index(op.f("ix_identity_access_log_email"), "identity_access_log", ["email"])
    op.create_index(op.f("ix_identity_access_log_user_id"), "identity_access_log", ["user_id"])
    op.create_index(op.f("ix_identity_access_log_occurred_at"), "identity_access_log", ["occurred_at"])


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index(op.f("ix_identity_access_log_occurred_at"), table_name="identity_access_log")
    op.drop_index(op.f("ix_identity_access_log_user_id"), table_name="identity_access_log")
    op.drop_index(op.f("ix_identity_access_log_email"), table_name="identity_access_log")
    op.drop_index(op.f("ix_identity_access_log_event"), table_name="identity_access_log")
    op.drop_table("identity_access_log")
