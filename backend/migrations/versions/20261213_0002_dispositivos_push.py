"""dispositivos push

Crea la tabla donde se guardan los tokens de Expo de cada teléfono, para poder enviar
notificaciones push a los usuarios cuando reciben un aviso nuevo.

Revisión: 0002
Revisa: 0001
Creada: 2026-12-13 21:09:43.615219+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0002"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0001"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [notifications] Teléfonos registrados para recibir push: usuario dueño, token de Expo
    # (único, un teléfono no se registra dos veces), plataforma y fechas de registro.
    op.create_table(
        "notifications_push_devices",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("token", sa.String(length=255), nullable=False),
        sa.Column("platform", sa.String(length=10), nullable=False),
        sa.Column("registered_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token"),
    )
    # Índice para buscar rápido los teléfonos de un usuario al enviarle un aviso.
    op.create_index(
        op.f("ix_notifications_push_devices_user_id"), "notifications_push_devices", ["user_id"], unique=False
    )


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    # Al borrar la tabla también se borra su índice.
    op.drop_table("notifications_push_devices")
