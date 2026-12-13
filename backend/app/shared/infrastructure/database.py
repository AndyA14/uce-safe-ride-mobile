"""Conexión a la base de datos y migraciones del esquema.

Este módulo es el único lugar que sabe cómo crear el motor de SQLAlchemy y cómo dejar
la base en la última versión del esquema. Los contextos solo reciben sesiones.
"""

import logging
from collections.abc import Iterator
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Registro de mensajes de este módulo (aparecen en la consola de uvicorn).
logger = logging.getLogger(__name__)

# Carpeta backend/: aquí están alembic.ini y la carpeta migrations/.
# database.py está en backend/app/shared/infrastructure/, por eso se sube 3 niveles.
BACKEND_DIR = Path(__file__).resolve().parents[3]

# Archivo de configuración de Alembic y carpeta con las migraciones.
ALEMBIC_INI = BACKEND_DIR / "alembic.ini"
MIGRATIONS_DIR = BACKEND_DIR / "migrations"

# Revisión de la migración inicial. Equivale al esquema que creaba ``create_all``
# antes de usar Alembic; se usa para "sellar" bases creadas con la versión anterior.
BASELINE_REVISION = "0001"

# Tabla donde Alembic guarda qué revisión tiene aplicada cada base.
ALEMBIC_VERSION_TABLE = "alembic_version"


class Base(DeclarativeBase):
    """Base declarativa común. Cada contexto define sus tablas con su propio prefijo."""


def make_engine(url: str) -> Engine:
    """Crea el motor de SQLAlchemy con las opciones adecuadas para cada base.

    - SQLite: permite usar la conexión desde varios hilos (FastAPI atiende peticiones en
      hilos distintos). Si la base es en memoria, ``StaticPool`` mantiene una única
      conexión; si no, cada conexión nueva vería una base vacía distinta.
    - PostgreSQL: ``pool_pre_ping`` comprueba la conexión antes de usarla para
      recuperarse si el servidor la cerró.
    """
    if url.startswith("sqlite"):
        kwargs: dict = {"connect_args": {"check_same_thread": False}}
        if ":memory:" in url or url == "sqlite://":
            kwargs["poolclass"] = StaticPool
        return create_engine(url, **kwargs)
    return create_engine(url, pool_pre_ping=True)


def alembic_config(connection: Connection | None = None) -> Config:
    """Arma la configuración de Alembic para usarla desde código (no desde la terminal).

    Si se pasa ``connection``, ``migrations/env.py`` la reutiliza en vez de abrir otra.
    Así las migraciones se aplican sobre la misma base que usa la API (imprescindible con
    SQLite en memoria, donde otra conexión vería una base vacía).
    """
    config = Config(str(ALEMBIC_INI))
    # Ruta absoluta para que funcione aunque la API se arranque desde otra carpeta.
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    if connection is not None:
        config.attributes["connection"] = connection
    return config


def _is_legacy_schema(connection: Connection) -> bool:
    """Indica si la base se creó con ``create_all`` (antes de Alembic).

    Esas bases ya tienen las tablas pero no la tabla ``alembic_version``. Si se intentara
    aplicar la migración inicial, fallaría porque las tablas ya existen.
    """
    tables = set(inspect(connection).get_table_names())
    has_app_tables = any(name != ALEMBIC_VERSION_TABLE for name in tables)
    return has_app_tables and ALEMBIC_VERSION_TABLE not in tables


class Database:
    """Motor y fábrica de sesiones de la API."""

    def __init__(self, url: str) -> None:
        # Motor compartido por toda la API (mantiene el pool de conexiones).
        self.engine = make_engine(url)
        # Fábrica de sesiones. ``expire_on_commit=False`` permite seguir leyendo los
        # objetos después del commit sin volver a consultar la base.
        self.session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)

    def migrate(self) -> None:
        """Deja la base en la última versión del esquema (``alembic upgrade head``).

        Si la base viene de la versión anterior del proyecto (creada con ``create_all``),
        primero se marca como que ya tiene la migración inicial, para no volver a crear
        las tablas, y después se aplican las migraciones posteriores.
        """
        # ``begin`` abre una transacción y hace commit al salir del bloque.
        with self.engine.begin() as connection:
            config = alembic_config(connection)
            if _is_legacy_schema(connection):
                logger.info("Base creada antes de Alembic: se marca con la revisión %s", BASELINE_REVISION)
                command.stamp(config, BASELINE_REVISION)
            command.upgrade(config, "head")

    def session(self) -> Iterator[Session]:
        """Entrega una sesión por petición y la cierra al terminar (dependencia de FastAPI)."""
        session = self.session_factory()
        try:
            yield session
        finally:
            session.close()
