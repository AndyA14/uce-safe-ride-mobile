"""esquema inicial

Crea las 15 tablas de los 8 contextos tal como estaban con ``create_all``. Cada tabla
lleva como prefijo el nombre de su contexto (identity_, fleet_, transit_, ...). Las tablas
con claves foráneas se crean al final, después de las tablas a las que apuntan.

Revisión: 0001
Revisa: ninguna (es la primera migración)
Creada: 2026-12-13 20:59:10.508898+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# Identificador único de esta migración (Alembic lo usa para ordenarlas).
revision: str = "0001"
# Migración anterior de la que parte esta (None si es la primera).
down_revision: str | Sequence[str] | None = None
# Etiquetas de rama y dependencias extra (no se usan en este proyecto).
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Aplica el cambio del esquema (va de la versión anterior a esta)."""
    # [devices] Dispositivos IoT (GPS, cámara, sensor de velocidad). La clave del
    # dispositivo se guarda solo como hash (api_key_hash); vehicle_id es el bus donde está instalado.
    op.create_table(
        "devices_devices",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("serial_number", sa.String(length=64), nullable=False),
        sa.Column("kind", sa.String(length=20), nullable=False),
        sa.Column("api_key_hash", sa.String(length=64), nullable=False),
        sa.Column("vehicle_id", sa.Uuid(), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_devices_devices_api_key_hash"), "devices_devices", ["api_key_hash"], unique=True)
    op.create_index(op.f("ix_devices_devices_serial_number"), "devices_devices", ["serial_number"], unique=True)
    op.create_index(op.f("ix_devices_devices_vehicle_id"), "devices_devices", ["vehicle_id"], unique=False)

    # [fleet] Conductores: enlazados a su cuenta de usuario (user_id), con cédula
    # (national_id) y licencia únicas, y fecha de vencimiento de la licencia.
    op.create_table(
        "fleet_drivers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("national_id", sa.String(length=10), nullable=False),
        sa.Column("license_number", sa.String(length=30), nullable=False),
        sa.Column("license_expires_on", sa.Date(), nullable=False),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("license_number"),
        sa.UniqueConstraint("national_id"),
    )
    op.create_index(op.f("ix_fleet_drivers_status"), "fleet_drivers", ["status"], unique=False)
    op.create_index(op.f("ix_fleet_drivers_user_id"), "fleet_drivers", ["user_id"], unique=True)

    # [fleet] Buses de la flota: placa única, tipo, capacidad de pasajeros y estado.
    op.create_table(
        "fleet_vehicles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("plate", sa.String(length=10), nullable=False),
        sa.Column("kind", sa.String(length=20), nullable=False),
        sa.Column("capacity", sa.Integer(), nullable=False),
        sa.Column("model", sa.String(length=100), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_fleet_vehicles_plate"), "fleet_vehicles", ["plate"], unique=True)
    op.create_index(op.f("ix_fleet_vehicles_status"), "fleet_vehicles", ["status"], unique=False)

    # [identity] Cuentas de usuario: correo único, contraseña en hash bcrypt, rol
    # (STUDENT, DRIVER, ADMIN) y si la cuenta está activa.
    op.create_table(
        "identity_users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("password_hash", sa.String(length=100), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_identity_users_email"), "identity_users", ["email"], unique=True)
    op.create_index(op.f("ix_identity_users_role"), "identity_users", ["role"], unique=False)

    # [notifications] Bandeja de avisos de cada usuario. data guarda datos extra en
    # JSON; read_at queda vacío hasta que el usuario lo marca como leído.
    op.create_table(
        "notifications_notifications",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("recipient_id", sa.Uuid(), nullable=False),
        sa.Column("kind", sa.String(length=30), nullable=False),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("data", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_notifications_recipient_created",
        "notifications_notifications",
        ["recipient_id", "created_at"],
        unique=False,
    )

    # [riders] Perfil del estudiante (teléfono, facultad), uno por usuario.
    op.create_table(
        "riders_profiles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("faculty", sa.String(length=150), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_riders_profiles_user_id"), "riders_profiles", ["user_id"], unique=True)

    # [tracking] Historial de posiciones GPS de cada bus. recorded_at es la hora de
    # la lectura en el dispositivo y received_at la hora en que llegó al servidor.
    op.create_table(
        "tracking_positions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("vehicle_id", sa.Uuid(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("speed_kmh", sa.Float(), nullable=True),
        sa.Column("heading", sa.Float(), nullable=True),
        sa.Column("source", sa.String(length=20), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_positions_trip_time", "tracking_positions", ["trip_id", "recorded_at"], unique=False)
    op.create_index("ix_positions_vehicle_time", "tracking_positions", ["vehicle_id", "recorded_at"], unique=False)

    # [transit] Rutas del transporte: origen, destino y trazado (polyline) para el mapa.
    op.create_table(
        "transit_routes",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("origin", sa.String(length=120), nullable=False),
        sa.Column("destination", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("polyline", sa.Text(), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    # [transit] Paradas con sus coordenadas y una referencia para encontrarlas.
    op.create_table(
        "transit_stops",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("reference", sa.String(length=255), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_transit_stops_name"), "transit_stops", ["name"], unique=False)

    # [trips] Viajes programados: qué ruta, conductor y bus, a qué hora sale y en qué
    # estado está (SCHEDULED, IN_PROGRESS, COMPLETED, CANCELLED).
    op.create_table(
        "trips_trips",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("driver_id", sa.Uuid(), nullable=False),
        sa.Column("vehicle_id", sa.Uuid(), nullable=False),
        sa.Column("capacity", sa.Integer(), nullable=False),
        sa.Column("scheduled_departure", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("cancel_reason", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_trips_driver_status", "trips_trips", ["driver_id", "status"], unique=False)
    op.create_index("ix_trips_route_departure", "trips_trips", ["route_id", "scheduled_departure"], unique=False)
    op.create_index(op.f("ix_trips_trips_status"), "trips_trips", ["status"], unique=False)
    op.create_index("ix_trips_vehicle_status", "trips_trips", ["vehicle_id", "status"], unique=False)

    # [riders] Trayectos personalizados del estudiante (origen y destino propios).
    # Se borran junto con el perfil (ondelete CASCADE).
    op.create_table(
        "riders_custom_routes",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("profile_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("origin_lat", sa.Float(), nullable=False),
        sa.Column("origin_lng", sa.Float(), nullable=False),
        sa.Column("destination_lat", sa.Float(), nullable=False),
        sa.Column("destination_lng", sa.Float(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["profile_id"], ["riders_profiles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    # [riders] Rutas favoritas del estudiante, con un alias y su orden (position).
    op.create_table(
        "riders_favourites",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("profile_id", sa.Uuid(), nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("alias", sa.String(length=60), nullable=True),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["profile_id"], ["riders_profiles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("profile_id", "route_id", name="uq_favourite_route"),
    )
    # [riders] Cuántos viajes hizo el estudiante en cada ruta y cuándo fue el último.
    op.create_table(
        "riders_route_usage",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("profile_id", sa.Uuid(), nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("trips", sa.Integer(), nullable=False),
        sa.Column("last_used_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["profile_id"], ["riders_profiles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("profile_id", "route_id", name="uq_usage_route"),
    )
    # [transit] Paradas de cada ruta en orden (sequence). Tabla intermedia ruta-parada.
    op.create_table(
        "transit_route_stops",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("route_id", sa.Uuid(), nullable=False),
        sa.Column("stop_id", sa.Uuid(), nullable=False),
        sa.Column("sequence", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["route_id"], ["transit_routes.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["stop_id"],
            ["transit_stops.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("route_id", "stop_id", name="uq_route_stop"),
    )
    op.create_index(op.f("ix_transit_route_stops_route_id"), "transit_route_stops", ["route_id"], unique=False)

    # [trips] Reservas de asiento de los estudiantes en un viaje, con la parada donde
    # suben y las horas de reserva, abordaje y fin. Se borran junto con el viaje.
    op.create_table(
        "trips_reservations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("trip_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("stop_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("reserved_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("boarded_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["trip_id"], ["trips_trips.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_reservations_student_status", "trips_reservations", ["student_id", "status"], unique=False)
    op.create_index(op.f("ix_trips_reservations_trip_id"), "trips_reservations", ["trip_id"], unique=False)


def downgrade() -> None:
    """Deshace el cambio del esquema (vuelve a la versión anterior)."""
    # Se borran en orden inverso: primero las tablas con claves foráneas y después las
    # tablas a las que apuntan. Al borrar una tabla se borran también sus índices.
    op.drop_table("trips_reservations")
    op.drop_table("transit_route_stops")
    op.drop_table("riders_route_usage")
    op.drop_table("riders_favourites")
    op.drop_table("riders_custom_routes")
    op.drop_table("trips_trips")
    op.drop_table("transit_stops")
    op.drop_table("transit_routes")
    op.drop_table("tracking_positions")
    op.drop_table("riders_profiles")
    op.drop_table("notifications_notifications")
    op.drop_table("identity_users")
    op.drop_table("fleet_vehicles")
    op.drop_table("fleet_drivers")
    op.drop_table("devices_devices")
