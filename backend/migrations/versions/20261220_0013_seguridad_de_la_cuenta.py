"""seguridad de la cuenta

Crea la tabla de intentos fallidos de inicio de sesión (bloqueo tras 5 intentos) y la de
tokens de renovación de las sesiones (solo el hash de cada token).

Revisión: 0013
Revisa: 0012
Creada: 2026-12-20 01:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0013"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0012"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [identity] Intentos fallidos por correo: cantidad, ventana y bloqueo.
    op.create_table(
        "identity_login_throttles",
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("failed_count", sa.Integer(), nullable=False),
        sa.Column("window_started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("locked_until", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("email"),
    )
    # [identity] Tokens de renovación: usuario, sesión, hash, vencimiento, canje y corte.
    op.create_table(
        "identity_refresh_tokens",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("family_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["identity_users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index("ix_refresh_tokens_family", "identity_refresh_tokens", ["family_id"])
    op.create_index("ix_refresh_tokens_user", "identity_refresh_tokens", ["user_id"])


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index("ix_refresh_tokens_user", table_name="identity_refresh_tokens")
    op.drop_index("ix_refresh_tokens_family", table_name="identity_refresh_tokens")
    op.drop_table("identity_refresh_tokens")
    op.drop_table("identity_login_throttles")
