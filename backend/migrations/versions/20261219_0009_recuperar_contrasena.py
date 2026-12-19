"""recuperar contraseña

Crea la tabla de los enlaces para recuperar la contraseña. Solo guarda la huella SHA-256
del token que viaja por correo, nunca el token.

Revisión: 0009
Revisa: 0008
Creada: 2026-12-19 12:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0009"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0008"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [identity] Enlaces de recuperación: cuenta, huella del token, vigencia y si se usó o anuló.
    op.create_table(
        "identity_password_resets",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["identity_users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index("ix_password_resets_user_created", "identity_password_resets", ["user_id", "created_at"])


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index("ix_password_resets_user_created", table_name="identity_password_resets")
    op.drop_table("identity_password_resets")
