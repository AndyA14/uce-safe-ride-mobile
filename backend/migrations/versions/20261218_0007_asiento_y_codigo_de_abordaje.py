"""asiento y código de abordaje

Agrega a cada reserva su número de asiento y el código de 6 dígitos del boleto (el que va
en el QR). Las reservas activas que ya existían reciben asiento y código, y luego se crean
índices únicos parciales para que no se repitan dentro de un viaje.

Revisión: 0007
Revisa: 0006
Creada: 2026-12-18 18:00:00+00:00
"""

import secrets
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0007"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = "0006"
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Condición de reserva activa: la misma en PostgreSQL y SQLite.
ACTIVE = "status IN ('RESERVED', 'BOARDED')"
SEAT_INDEX = "uq_reservations_trip_seat_active"
CODE_INDEX = "uq_reservations_trip_code_active"


def _assign_seats_and_codes() -> None:
    """Da asiento (1, 2, 3... por orden de reserva) y código a las reservas activas existentes.

    Sin este paso las reservas hechas antes de la migración no tendrían boleto. Las ya
    terminadas (canceladas, completadas, no se presentó) quedan sin asiento ni código.
    """
    bind = op.get_bind()
    rows = bind.execute(
        sa.text(f"SELECT id, trip_id FROM trips_reservations WHERE {ACTIVE} ORDER BY trip_id, reserved_at, id")
    ).all()
    updates = []
    # Último asiento dado y códigos ya usados en cada viaje.
    seats: dict = {}
    codes: dict = {}
    for reservation_id, trip_id in rows:
        seats[trip_id] = seats.get(trip_id, 0) + 1
        used = codes.setdefault(trip_id, set())
        code = f"{secrets.randbelow(10**6):06d}"
        while code in used:
            code = f"{secrets.randbelow(10**6):06d}"
        used.add(code)
        updates.append({"id": reservation_id, "seat": seats[trip_id], "code": code})
    if updates:
        bind.execute(
            sa.text("UPDATE trips_reservations SET seat_number = :seat, boarding_code = :code WHERE id = :id"),
            updates,
        )


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [trips] Columnas nuevas; aceptan nulos para las reservas antiguas ya cerradas.
    op.add_column("trips_reservations", sa.Column("seat_number", sa.Integer(), nullable=True))
    op.add_column("trips_reservations", sa.Column("boarding_code", sa.String(length=6), nullable=True))
    _assign_seats_and_codes()
    # Asiento y código únicos entre las reservas activas de un viaje.
    for name, column in ((SEAT_INDEX, "seat_number"), (CODE_INDEX, "boarding_code")):
        op.create_index(
            name,
            "trips_reservations",
            ["trip_id", column],
            unique=True,
            postgresql_where=sa.text(ACTIVE),
            sqlite_where=sa.text(ACTIVE),
        )


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    op.drop_index(CODE_INDEX, table_name="trips_reservations")
    op.drop_index(SEAT_INDEX, table_name="trips_reservations")
    # SQLite necesita reconstruir la tabla para quitar columnas (modo batch).
    with op.batch_alter_table("trips_reservations") as batch:
        batch.drop_column("boarding_code")
        batch.drop_column("seat_number")
