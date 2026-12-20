"""plantillas de avisos

Crea la tabla de plantillas: el texto que la central personaliza para los avisos
automáticos a los estudiantes, con su borrador y su versión publicada.

Revisión: 0017
Revisa: 0016
Creada: 2026-12-20 06:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0017"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0016"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [notifications] Una plantilla por tipo de aviso: borrador, versión publicada y autor.
    op.create_table(
        "notifications_templates",
        sa.Column("kind", sa.String(length=40), nullable=False),
        sa.Column("draft_title", sa.String(length=65), nullable=False),
        sa.Column("draft_body", sa.String(length=180), nullable=False),
        sa.Column("published_title", sa.String(length=65), nullable=True),
        sa.Column("published_body", sa.String(length=180), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("kind"),
    )


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_table("notifications_templates")
