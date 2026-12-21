import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.background_jobs import (
    gps_watchdog_loop,
    push_receipts_loop,
    reminders_loop,
    schedules_loop,
    stale_trips_loop,
)
from app.contexts.conduct.api.router import router as conduct_router
from app.contexts.devices.api.router import router as devices_router
from app.contexts.fleet.api.router import drivers_router, vehicles_router
from app.contexts.identity.api.router import auth_router, users_router
from app.contexts.identity.api.security_router import router as security_router
from app.contexts.identity.application.ports import PasswordResetMailer
from app.contexts.identity.application.services import IdentityService
from app.contexts.identity.infrastructure.account_status import is_account_active
from app.contexts.identity.infrastructure.mailer import LogPasswordResetMailer, SmtpPasswordResetMailer
from app.contexts.identity.infrastructure.repository import SqlAlchemyRefreshTokenRepository, SqlAlchemyUserRepository
from app.contexts.inspections.api.router import router as inspections_router
from app.contexts.monitoring.api.risk_zones_router import router as risk_zones_router
from app.contexts.monitoring.api.router import router as monitoring_router
from app.contexts.notifications.api.router import router as notifications_router
from app.contexts.notifications.api.templates_router import router as templates_router
from app.contexts.notifications.application.ports import PushGateway
from app.contexts.notifications.domain.push_receipts import PushTicket
from app.contexts.notifications.infrastructure.expo_push import ExpoPushClient
from app.contexts.notifications.infrastructure.push_dispatcher import (
    BackgroundPushDispatcher,
    DisabledPushDispatcher,
)
from app.contexts.notifications.infrastructure.repository import (
    SqlAlchemyPushDeviceRepository,
    SqlAlchemyPushTicketRepository,
)
from app.contexts.ratings.api.router import router as ratings_router
from app.contexts.reports.api.router import driver_router as driver_summary_router
from app.contexts.reports.api.router import router as reports_router
from app.contexts.riders.api.router import router as riders_router
from app.contexts.safety.api.router import router as safety_router
from app.contexts.safety.api.sharing_router import router as safety_sharing_router
from app.contexts.safety.application.ports import ContactMessenger
from app.contexts.safety.infrastructure.messenger import LogContactMessenger
from app.contexts.support.api.lost_and_found_router import router as lost_and_found_router
from app.contexts.support.api.router import router as support_router
from app.contexts.tracking.api.router import router as tracking_router
from app.contexts.tracking.infrastructure.live_hub import LiveTripHub
from app.contexts.transit.api.router import routes_router, stops_router
from app.contexts.trips.api.router import router as trips_router
from app.contexts.trips.api.schedules_router import router as schedules_router
from app.event_handlers import register_event_handlers
from app.shared.api.errors import register_error_handlers
from app.shared.config import Settings, get_settings
from app.shared.infrastructure.database import Database
from app.shared.infrastructure.event_bus import InMemoryEventBus
from app.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork
from app.shared.security.passwords import BcryptPasswordHasher
from app.shared.security.tokens import JwtTokenService

logger = logging.getLogger(__name__)

API_PREFIX = "/api/v1"
DEFAULT_SECRET = Settings.model_fields["jwt_secret_key"].default
# Contraseñas que llegaron a publicarse en el repositorio (.env.example).
KNOWN_EXAMPLE_PASSWORDS = frozenset({"CambiaEstaClave123"})
MIN_BOOTSTRAP_PASSWORD_LENGTH = 12

ROUTERS = (
    auth_router,
    users_router,
    stops_router,
    routes_router,
    vehicles_router,
    drivers_router,
    trips_router,
    tracking_router,
    devices_router,
    riders_router,
    templates_router,
    notifications_router,
    # Incidencias y alertas SOS.
    safety_router,
    # Centro de seguridad: contactos de confianza y viaje compartido.
    safety_sharing_router,
    # Alertas automáticas de la flota.
    monitoring_router,
    # Chequeo previo del bus antes de cada viaje.
    inspections_router,
    # Calificaciones de los viajes y nota de los conductores.
    ratings_router,
    # Panel y reportes del administrador.
    reports_router,
    driver_summary_router,
    conduct_router,
    # Ayuda y soporte: conversaciones con la central y preguntas frecuentes.
    support_router,
    lost_and_found_router,
    # Horarios semanales y suscripciones.
    schedules_router,
    # Zonas de riesgo del mapa.
    risk_zones_router,
    security_router,
)


def _bootstrap_admin(app: FastAPI) -> None:
    settings: Settings = app.state.settings
    if not (settings.bootstrap_admin_email and settings.bootstrap_admin_password):
        return
    database: Database = app.state.database
    session = database.session_factory()
    try:
        service = IdentityService(
            users=SqlAlchemyUserRepository(session),
            uow=SqlAlchemyUnitOfWork(session, app.state.event_bus),
            hasher=BcryptPasswordHasher(),
            institutional_domain=settings.uce_email_domain,
            refresh_tokens=SqlAlchemyRefreshTokenRepository(session),
        )
        if service.ensure_bootstrap_admin(
            settings.bootstrap_admin_email, "Administrador", settings.bootstrap_admin_password
        ):
            logger.info("Administrador inicial creado: %s", settings.bootstrap_admin_email)
    finally:
        session.close()


def _build_push_gateway(settings: Settings, database: Database) -> PushGateway:
    """Crea el canal de notificaciones push según la configuración.

    Con PUSH_NOTIFICATIONS_ENABLED=false se usa uno que no envía nada (pruebas y desarrollo
    sin internet). Si no, se envía con Expo en segundo plano.
    """
    if not settings.push_notifications_enabled:
        return DisabledPushDispatcher()

    def keep_tickets(tickets: list[PushTicket]) -> None:
        """Guarda los tickets aceptados para revisar sus recibos después (en el hilo de envío)."""
        session = database.session_factory()
        try:
            SqlAlchemyPushTicketRepository(session).add_many(tickets)
            session.commit()
        finally:
            session.close()

    def forget_tokens(tokens: list[str]) -> None:
        """Borra los tokens que Expo rechazó. Corre en el hilo de envío, con su propia sesión."""
        session = database.session_factory()
        try:
            SqlAlchemyPushDeviceRepository(session).delete_tokens(tokens)
            session.commit()
        finally:
            session.close()

    client = ExpoPushClient(access_token=settings.expo_access_token, ticket_sink=keep_tickets)
    return BackgroundPushDispatcher(client, forget_tokens)


def _check_production_settings(settings: Settings) -> None:
    if settings.environment != "production":
        return
    if settings.jwt_secret_key == DEFAULT_SECRET:
        raise RuntimeError("Define JWT_SECRET_KEY antes de arrancar en producción")
    password = settings.bootstrap_admin_password
    if password and (password in KNOWN_EXAMPLE_PASSWORDS or len(password) < MIN_BOOTSTRAP_PASSWORD_LENGTH):
        raise RuntimeError(
            "BOOTSTRAP_ADMIN_PASSWORD es la de ejemplo o tiene menos de "
            f"{MIN_BOOTSTRAP_PASSWORD_LENGTH} caracteres; define una propia antes de arrancar en producción"
        )


def _build_mailer(settings: Settings) -> PasswordResetMailer:
    """Crea el envío de correos: SMTP si está configurado; si no, uno que solo escribe en el log."""
    if not settings.smtp_host:
        return LogPasswordResetMailer(show_link=settings.environment == "development")
    return SmtpPasswordResetMailer(
        host=settings.smtp_host,
        port=settings.smtp_port,
        sender=settings.mail_from,
        username=settings.smtp_username,
        password=settings.smtp_password,
        starttls=settings.smtp_starttls,
    )


def create_app(
    settings: Settings | None = None,
    push_gateway: PushGateway | None = None,
    mailer: PasswordResetMailer | None = None,
    messenger: ContactMessenger | None = None,
) -> FastAPI:
    """Arma la aplicación.

    ``push_gateway``, ``mailer`` y ``messenger`` permiten que las pruebas reemplacen el envío
    a Expo, el envío de correos y los mensajes a los contactos de confianza.
    """
    settings = settings or get_settings()
    _check_production_settings(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.live_hub.bind_loop(asyncio.get_running_loop())
        _bootstrap_admin(app)
        # Revisión periódica de buses sin señal GPS (alertas automáticas).
        # Y envío de los recordatorios de viaje que tocan cada minuto.
        # Y cierre de los viajes programados que nunca iniciaron.
        # Y los viajes de los horarios semanales con la reserva de los suscritos.
        jobs = []
        if settings.gps_watchdog_interval_seconds > 0:
            jobs.append(
                asyncio.create_task(
                    gps_watchdog_loop(app.state.database, app.state.event_bus, settings.gps_watchdog_interval_seconds)
                )
            )
        if settings.reminder_check_interval_seconds > 0:
            jobs.append(
                asyncio.create_task(
                    reminders_loop(app.state.database, app.state.event_bus, settings.reminder_check_interval_seconds)
                )
            )
        if settings.stale_trip_check_interval_seconds > 0:
            jobs.append(
                asyncio.create_task(
                    stale_trips_loop(
                        app.state.database, app.state.event_bus, settings.stale_trip_check_interval_seconds
                    )
                )
            )
        if settings.schedule_check_interval_seconds > 0:
            jobs.append(
                asyncio.create_task(
                    schedules_loop(app.state.database, app.state.event_bus, settings.schedule_check_interval_seconds)
                )
            )
        # Y los recibos de Expo (solo si el envío push está activo y sabe pedirlos).
        fetch_receipts = getattr(app.state.push, "receipts", None)
        if settings.push_receipt_check_interval_seconds > 0 and fetch_receipts is not None:
            jobs.append(
                asyncio.create_task(
                    push_receipts_loop(
                        app.state.database,
                        app.state.event_bus,
                        settings.push_receipt_check_interval_seconds,
                        fetch_receipts,
                    )
                )
            )
        yield
        for job in jobs:
            job.cancel()
        # Al apagar: espera los envíos push pendientes y cierra sus conexiones.
        app.state.push.close()

    app = FastAPI(
        title=settings.app_name,
        version="0.2.0",
        description="API del sistema de transporte estudiantil de la UCE (monolito modular con DDD).",
        lifespan=lifespan,
    )

    database = Database(settings.database_url)
    # Aplica las migraciones pendientes (crea las tablas si la base está vacía).
    database.migrate()
    event_bus = InMemoryEventBus()
    live_hub = LiveTripHub()
    push = push_gateway or _build_push_gateway(settings, database)

    app.state.settings = settings
    app.state.database = database
    app.state.event_bus = event_bus
    app.state.live_hub = live_hub
    app.state.push = push
    # Envío del correo para recuperar la contraseña.
    app.state.mailer = mailer or _build_mailer(settings)
    # Mensajes a los contactos de confianza (en este proyecto quedan en el log).
    contact_messenger = messenger or LogContactMessenger(show_text=settings.environment == "development")
    app.state.contact_messenger = contact_messenger
    app.state.token_service = JwtTokenService(
        secret=settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
        expire_minutes=settings.access_token_expire_minutes,
        issuer="uce-safe-ride",
    )
    app.state.account_status = is_account_active

    register_event_handlers(event_bus, database, live_hub, push, contact_messenger, settings.trip_share_url)
    register_error_handlers(app)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials="*" not in settings.cors_origin_list,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    for router in ROUTERS:
        app.include_router(router, prefix=API_PREFIX)

    @app.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
