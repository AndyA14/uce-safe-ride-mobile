"""Punto de entrada de Alembic: decide a qué base conectarse y qué tablas comparar.

Alembic ejecuta este archivo en dos situaciones:

1. Desde la terminal (``alembic upgrade head``, ``alembic revision ...``).
   En ese caso se crea un motor nuevo con la ``DATABASE_URL`` de la configuración.
2. Desde la propia API al arrancar (``Database.migrate``). La API ya tiene su motor
   abierto y lo pasa en ``config.attributes["connection"]``; se reutiliza esa conexión
   para que las pruebas con SQLite en memoria vean las mismas tablas que la API.
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import Connection

# Importar este módulo registra en ``Base.metadata`` las tablas de los 8 contextos.
import app.infrastructure_models  # noqa: F401
from app.shared.config import get_settings
from app.shared.infrastructure.database import Base, make_engine

# Objeto de configuración de Alembic (lee alembic.ini cuando se usa la terminal).
config = context.config

# Configura el logging según alembic.ini solo si se llamó desde la terminal
# (al arrancar la API no hay archivo y se respeta el logging de uvicorn).
if config.config_file_name is not None and not config.attributes.get("connection"):
    fileConfig(config.config_file_name)

# Esquema "deseado": el que describen los modelos ORM. ``--autogenerate`` lo compara
# con la base real para escribir las migraciones nuevas.
target_metadata = Base.metadata


def _database_url() -> str:
    """Devuelve la URL de la base: la indicada en Alembic o, si no hay, la de la API."""
    return config.get_main_option("sqlalchemy.url") or get_settings().database_url


def _configure_and_run(connection: Connection) -> None:
    """Configura el contexto de migración sobre una conexión abierta y aplica los cambios."""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        # Detecta también cambios de tipo de columna (por ejemplo String(50) -> String(100)).
        compare_type=True,
        # SQLite no sabe modificar columnas con ALTER; el modo "batch" copia la tabla
        # con el cambio aplicado. En PostgreSQL se usa ALTER normal.
        render_as_batch=connection.dialect.name == "sqlite",
    )
    # Cada migración se aplica dentro de una transacción: si falla, no queda a medias.
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_offline() -> None:
    """Modo sin conexión (``alembic upgrade head --sql``): imprime el SQL en vez de ejecutarlo."""
    context.configure(
        url=_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Modo normal: conecta a la base y ejecuta las migraciones pendientes."""
    # Conexión que entrega la API al arrancar (ver Database.migrate).
    connection: Connection | None = config.attributes.get("connection")
    if connection is not None:
        _configure_and_run(connection)
        return

    # Uso desde la terminal: motor propio con la misma configuración que la API.
    engine = make_engine(_database_url())
    try:
        with engine.connect() as new_connection:
            _configure_and_run(new_connection)
    finally:
        # Cierra las conexiones del motor temporal para no dejar la base bloqueada.
        engine.dispose()


# Alembic indica con ``is_offline_mode`` si se pidió solo generar el SQL.
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
