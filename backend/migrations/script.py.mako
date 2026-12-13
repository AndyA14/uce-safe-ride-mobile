"""${message}

Revisión: ${up_revision}
Revisa: ${down_revision | comma,n}
Creada: ${create_date}
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
${imports if imports else ""}

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = ${repr(up_revision)}
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = ${repr(down_revision)}
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = ${repr(branch_labels)}
depends_on: str | Sequence[str] | None = ${repr(depends_on)}


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    ${downgrades if downgrades else "pass"}
