"""estado del bus y avisos del conductor

Agrega al viaje el estado del bus que marca el conductor (Saliendo, En ruta, Casi lleno,
Lleno, En la UCE) y el último aviso que envió, para no repetirlo seguido.

Revisión: 0006
Revisa: 0005
Creada: 2026-12-18 16:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0006"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0005"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _columns() -> list[sa.Column]:
    """Columnas nuevas de trips_trips.

    Todas admiten nulos: los viajes existentes quedan sin estado ni aviso hasta que el
    conductor marque uno. Se crean en cada llamada porque una columna de SQLAlchemy solo
    puede pertenecer a una tabla.
    """
    return [
        sa.Column("bus_status", sa.String(length=20), nullable=True),
        sa.Column("bus_status_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_announcement", sa.String(length=20), nullable=True),
        sa.Column("last_announcement_at", sa.DateTime(timezone=True), nullable=True),
    ]


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [trips] Agregar columnas que aceptan nulos funciona igual en SQLite y PostgreSQL.
    for column in _columns():
        op.add_column("trips_trips", column)


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    # SQLite necesita reconstruir la tabla para quitar columnas (modo batch).
    with op.batch_alter_table("trips_trips") as batch:
        for column in reversed(_columns()):
            batch.drop_column(column.name)
