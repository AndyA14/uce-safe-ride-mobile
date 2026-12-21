import pytest

from app.main import create_app
from app.shared.config import Settings

STRONG_SECRET = "test-secret-key-with-at-least-32-bytes!!"


def production_settings(**overrides) -> Settings:
    values = {
        "environment": "production",
        "database_url": "sqlite://",
        "jwt_secret_key": STRONG_SECRET,
        "bootstrap_admin_email": "admin@uce.edu.ec",
        "_env_file": None,
    }
    values.update(overrides)
    return Settings(**values)


@pytest.mark.parametrize("password", ["CambiaEstaClave123", "corta123"])
def test_production_rejects_example_or_short_admin_password(password: str) -> None:
    with pytest.raises(RuntimeError, match="BOOTSTRAP_ADMIN_PASSWORD"):
        create_app(production_settings(bootstrap_admin_password=password))


def test_production_rejects_default_jwt_secret() -> None:
    default_secret = Settings.model_fields["jwt_secret_key"].default
    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        create_app(production_settings(jwt_secret_key=default_secret, bootstrap_admin_password="Una-Clave-Larga-2026"))


def test_production_accepts_strong_or_missing_admin_password() -> None:
    create_app(production_settings(bootstrap_admin_password="Una-Clave-Larga-2026"))
    create_app(production_settings(bootstrap_admin_password=None))


def test_development_keeps_working_with_any_password() -> None:
    create_app(production_settings(environment="development", bootstrap_admin_password="CambiaEstaClave123"))


@pytest.mark.parametrize(
    "given",
    [
        "postgres://user:pass@host:5432/db",
        "postgresql://user:pass@host:5432/db",
        "postgresql+psycopg://user:pass@host:5432/db",
    ],
)
def test_database_url_from_cloud_services_uses_psycopg(given: str) -> None:
    """Render, Railway y Fly.io entregan "postgres://" o "postgresql://"; se usa psycopg 3."""
    settings = Settings(database_url=given, _env_file=None)
    assert settings.database_url == "postgresql+psycopg://user:pass@host:5432/db"


def test_sqlite_database_url_is_not_changed() -> None:
    assert Settings(database_url="sqlite:///./safe_ride.db", _env_file=None).database_url == "sqlite:///./safe_ride.db"
