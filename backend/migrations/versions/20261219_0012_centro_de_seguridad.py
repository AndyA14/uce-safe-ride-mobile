"""centro de seguridad

Crea las tablas de contactos de confianza de los estudiantes y de enlaces para compartir
el viaje en vivo (solo se guarda el hash del token de cada enlace).

Revisión: 0012
Revisa: 0011
Creada: 2026-12-19 23:00:00+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0012"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0011"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [safety] Contactos de confianza: dueño, nombre, celular, relación y aviso con SOS.
    op.create_table(
        "safety_trusted_contacts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("phone", sa.String(length=16), nullable=False),
        sa.Column("relationship", sa.String(length=30), nullable=True),
        sa.Column("notify_on_sos", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("owner_id", "phone", name="uq_trusted_contacts_owner_phone"),
    )
    op.create_index(op.f("ix_safety_trusted_contacts_owner_id"), "safety_trusted_contacts", ["owner_id"])
    # [safety] Enlaces de viaje compartido: dueño, viaje, hash del token, vencimiento y corte.
    op.create_table(
        "safety_trip_shares",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by_sos", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index("ix_trip_shares_owner_trip", "safety_trip_shares", ["owner_id", "trip_id"])


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index("ix_trip_shares_owner_trip", table_name="safety_trip_shares")
    op.drop_table("safety_trip_shares")
    op.drop_index(op.f("ix_safety_trusted_contacts_owner_id"), table_name="safety_trusted_contacts")
    op.drop_table("safety_trusted_contacts")
