"""Pruebas de las migraciones de Alembic.

Comprueban que las migraciones crean exactamente el esquema que describen los modelos ORM,
que se pueden deshacer, y que una base creada antes de Alembic se actualiza sin errores.

Por defecto usan SQLite en memoria. Si existe la variable ``TEST_DATABASE_URL`` (en CI apunta
a un PostgreSQL de prueba) se ejecutan contra esa base, que se deja vacía al terminar.
"""

import os
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import inspect, select, text

import app.infrastructure_models  # noqa: F401  (registra todas las tablas en Base.metadata)
from app.shared.infrastructure.database import (
    ALEMBIC_VERSION_TABLE,
    BASELINE_REVISION,
    Base,
    Database,
    alembic_config,
)

# Base sobre la que se prueban las migraciones: PostgreSQL en CI o SQLite en memoria en local.
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "sqlite://")


def _head_revision() -> str:
    """Devuelve la última revisión definida en la carpeta migrations/."""
    return ScriptDirectory.from_config(alembic_config()).get_current_head()


def _current_revision(database: Database) -> str | None:
    """Devuelve la revisión aplicada en la base (lo que guarda la tabla alembic_version)."""
    with database.engine.connect() as connection:
        return MigrationContext.configure(connection).get_current_revision()


def _app_tables(database: Database) -> set[str]:
    """Devuelve los nombres de las tablas de la aplicación (sin la tabla de Alembic)."""
    with database.engine.connect() as connection:
        return set(inspect(connection).get_table_names()) - {ALEMBIC_VERSION_TABLE}


@pytest.fixture
def database() -> Iterator[Database]:
    """Base vacía para cada prueba; al terminar se borran todas sus tablas."""
    db = Database(TEST_DATABASE_URL)
    yield db
    # Limpieza: en SQLite en memoria no haría falta, pero en PostgreSQL la base se reutiliza
    # entre pruebas y debe quedar vacía.
    Base.metadata.drop_all(db.engine)
    with db.engine.begin() as connection:
        connection.execute(text(f"DROP TABLE IF EXISTS {ALEMBIC_VERSION_TABLE}"))
    db.engine.dispose()


def test_there_is_a_single_head() -> None:
    """Solo debe haber una "última" migración.

    Si dos ramas crean migraciones a partir de la misma revisión, Alembic tendría dos cabezas
    y ``upgrade head`` fallaría. Esta prueba avisa en el PR para fusionarlas antes del merge.
    """
    heads = ScriptDirectory.from_config(alembic_config()).get_heads()
    assert len(heads) == 1, f"Hay varias cabezas de migración: {heads}. Fusiónalas con 'alembic merge'."


def test_migrations_create_the_same_schema_as_the_models(database: Database) -> None:
    """Tras aplicar las migraciones no debe haber diferencias con los modelos ORM.

    Si alguien cambia un modelo (agrega una columna, un índice...) y olvida crear la
    migración, esta prueba falla y muestra qué cambios faltan.
    """
    database.migrate()

    with database.engine.connect() as connection:
        context = MigrationContext.configure(connection, opts={"compare_type": True})
        differences = compare_metadata(context, Base.metadata)

    assert differences == [], (
        "Los modelos tienen cambios sin migración. Crea una con "
        f"'alembic revision --autogenerate -m \"...\"'. Diferencias: {differences}"
    )
    assert _current_revision(database) == _head_revision()


def test_migrations_can_be_undone_and_applied_again(database: Database) -> None:
    """``downgrade base`` borra todas las tablas y ``upgrade head`` las vuelve a crear."""
    database.migrate()
    tables_after_upgrade = _app_tables(database)

    with database.engine.begin() as connection:
        command.downgrade(alembic_config(connection), "base")
    assert _app_tables(database) == set()
    assert _current_revision(database) is None

    database.migrate()
    assert _app_tables(database) == tables_after_upgrade


def test_database_created_before_alembic_is_stamped_and_upgraded(database: Database) -> None:
    """Una base creada con ``create_all`` (versión anterior) se actualiza sin recrear tablas.

    Simula la base local de un compañero que ya tenía datos: se marca con la revisión
    inicial y luego se aplican las migraciones posteriores.
    """
    # Reproduce la base que dejaba la versión anterior: las tablas de la revisión inicial
    # (no las de los modelos actuales, que pueden tener tablas nuevas) y sin alembic_version.
    with database.engine.begin() as connection:
        command.upgrade(alembic_config(connection), BASELINE_REVISION)
        connection.execute(text(f"DROP TABLE {ALEMBIC_VERSION_TABLE}"))
    assert _current_revision(database) is None

    database.migrate()

    assert _current_revision(database) == _head_revision()
    # La revisión inicial debe seguir existiendo: es la que se usa para sellar estas bases.
    assert ScriptDirectory.from_config(alembic_config()).get_revision(BASELINE_REVISION) is not None


def test_migrate_twice_is_harmless(database: Database) -> None:
    """Arrancar la API dos veces seguidas no debe fallar ni cambiar nada."""
    database.migrate()
    database.migrate()
    assert _current_revision(database) == _head_revision()


def test_active_reservation_index_keeps_only_the_latest_duplicate(database: Database) -> None:
    """La migración 0003 deja una sola reserva activa por estudiante antes de crear el índice.

    Simula una base con datos de antes del índice: un estudiante con reservas activas en dos
    viajes (una de un viaje vencido). La más reciente sigue activa y la otra pasa a NO_SHOW.
    """
    with database.engine.begin() as connection:
        command.upgrade(alembic_config(connection), "0002")

    trips = Base.metadata.tables["trips_trips"]
    reservations = Base.metadata.tables["trips_reservations"]
    now = datetime.now(UTC)
    student = uuid4()
    old_trip, new_trip = uuid4(), uuid4()
    old_reservation, new_reservation = uuid4(), uuid4()
    with database.engine.begin() as connection:
        for trip_id, departure in ((old_trip, now - timedelta(days=1)), (new_trip, now + timedelta(hours=1))):
            connection.execute(
                trips.insert().values(
                    id=trip_id,
                    route_id=uuid4(),
                    driver_id=uuid4(),
                    vehicle_id=uuid4(),
                    capacity=10,
                    scheduled_departure=departure,
                    status="SCHEDULED",
                    created_at=now,
                )
            )
        for reservation_id, trip_id, reserved_at in (
            (old_reservation, old_trip, now - timedelta(days=2)),
            (new_reservation, new_trip, now),
        ):
            connection.execute(
                reservations.insert().values(
                    id=reservation_id,
                    trip_id=trip_id,
                    student_id=student,
                    status="RESERVED",
                    reserved_at=reserved_at,
                )
            )

    database.migrate()

    with database.engine.connect() as connection:
        status = dict(connection.execute(select(reservations.c.id, reservations.c.status)).all())
    assert status == {old_reservation: "NO_SHOW", new_reservation: "RESERVED"}


def test_existing_active_reservations_get_seat_and_code(database: Database) -> None:
    """La migración 0007 da asiento y código a las reservas activas que ya existían.

    Los asientos se numeran por orden de reserva dentro de cada viaje; las reservas ya
    cerradas quedan sin asiento ni código.
    """
    with database.engine.begin() as connection:
        command.upgrade(alembic_config(connection), "0006")

    trips = Base.metadata.tables["trips_trips"]
    reservations = Base.metadata.tables["trips_reservations"]
    now = datetime.now(UTC)
    trip_id = uuid4()
    first, second, cancelled = uuid4(), uuid4(), uuid4()
    with database.engine.begin() as connection:
        connection.execute(
            trips.insert().values(
                id=trip_id,
                route_id=uuid4(),
                driver_id=uuid4(),
                vehicle_id=uuid4(),
                capacity=10,
                scheduled_departure=now + timedelta(hours=1),
                status="SCHEDULED",
                created_at=now,
            )
        )
        for reservation_id, status, minutes_ago in (
            (first, "RESERVED", 30),
            (second, "BOARDED", 10),
            (cancelled, "CANCELLED", 20),
        ):
            connection.execute(
                reservations.insert().values(
                    id=reservation_id,
                    trip_id=trip_id,
                    student_id=uuid4(),
                    status=status,
                    reserved_at=now - timedelta(minutes=minutes_ago),
                )
            )

    database.migrate()

    with database.engine.connect() as connection:
        rows = {
            r.id: (r.seat_number, r.boarding_code)
            for r in connection.execute(
                select(reservations.c.id, reservations.c.seat_number, reservations.c.boarding_code)
            )
        }
    assert rows[first][0] == 1
    assert rows[second][0] == 2
    assert rows[cancelled] == (None, None)
    for reservation_id in (first, second):
        code = rows[reservation_id][1]
        assert code is not None and len(code) == 6 and code.isdigit()
    assert rows[first][1] != rows[second][1]
