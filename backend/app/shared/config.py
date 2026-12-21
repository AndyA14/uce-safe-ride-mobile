from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Prefijos con que los servicios en la nube (Render, Railway, Fly.io, Heroku) entregan la
# URL de PostgreSQL. SQLAlchemy no acepta "postgres://" y, con "postgresql://", buscaría
# psycopg2, que el proyecto no instala: se cambian por el driver psycopg 3.
_POSTGRES_PREFIXES = ("postgres://", "postgresql://")
_PSYCOPG_PREFIX = "postgresql+psycopg://"


class Settings(BaseSettings):
    """Configuración de la API, leída de variables de entorno o del archivo .env."""

    app_name: str = "UCE Safe Ride API"
    environment: str = "development"

    # Persistencia: SQLite para desarrollo local; PostgreSQL en Docker/producción.
    database_url: str = "sqlite:///./safe_ride.db"

    # Seguridad
    jwt_secret_key: str = "change-me-in-production-please-32-bytes"
    jwt_algorithm: str = "HS256"
    # Vida del token de acceso: sesiones cortas, como pide el prototipo.
    access_token_expire_minutes: int = 15
    # Vida del token de renovación: la app renueva la sesión sin pedir la contraseña.
    refresh_token_expire_days: int = 30
    uce_email_domain: str = "uce.edu.ec"

    # Administrador inicial (se crea al arrancar si no existe ningún ADMIN)
    bootstrap_admin_email: str | None = None
    bootstrap_admin_password: str | None = None

    # Notificaciones push con Expo. Desactivadas por defecto para no salir a internet en
    # pruebas; en el .env de desarrollo y en producción se activan.
    push_notifications_enabled: bool = False
    # Access token de Expo: solo hace falta si se activa "Enhanced push security" en expo.dev.
    expo_access_token: str | None = None

    # Correo saliente (recuperar contraseña). Sin SMTP_HOST no se envía ningún correo; en
    # desarrollo el enlace se escribe en el log para poder probar el flujo.
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    # STARTTLS en el puerto 587 (lo normal). En false la conexión va sin cifrar: solo para
    # servidores de prueba locales como Mailpit.
    smtp_starttls: bool = True
    # Remitente que verá el estudiante.
    mail_from: str = "UCE Safe Ride <no-reply@uce.edu.ec>"
    # Dirección que abre la app en la pantalla "Nueva contraseña"; se le agrega ?token=...
    password_reset_url: str = "ucesaferide://restablecer-contrasena"

    # Dirección base del enlace "Compartir viaje en vivo" (se le agrega "/<token>"). Por defecto
    # apunta al endpoint público de la API; en producción, a la página web que lo muestra.
    trip_share_url: str = "http://localhost:8000/api/v1/safety/shared"
    # Teléfono de la central de transporte que muestra el Centro de seguridad (vacío = no se muestra).
    central_phone: str | None = None

    # Cada cuántos segundos se buscan buses en viaje sin señal GPS (0 lo desactiva).
    gps_watchdog_interval_seconds: int = 60
    # Cada cuántos segundos se revisan los recordatorios de viaje (0 lo desactiva).
    reminder_check_interval_seconds: int = 60
    # Cada cuántos segundos se cierran los viajes programados que nunca iniciaron (0 lo desactiva).
    stale_trip_check_interval_seconds: int = 300
    # Cada cuánto se crean los viajes de los horarios semanales y se reserva a los suscritos (0 = apagado).
    schedule_check_interval_seconds: int = 300
    # Cada cuánto se piden a Expo los recibos de las notificaciones push (0 = apagado).
    push_receipt_check_interval_seconds: int = 900

    # CORS (lista separada por comas). La app móvil no lo necesita, el panel web sí.
    cors_origins: str = "*"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("database_url")
    @classmethod
    def _use_psycopg_driver(cls, url: str) -> str:
        for prefix in _POSTGRES_PREFIXES:
            if url.startswith(prefix):
                return _PSYCOPG_PREFIX + url.removeprefix(prefix)
        return url

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
