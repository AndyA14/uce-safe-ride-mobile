import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.database import Base


class UserRecord(Base):
    __tablename__ = "identity_users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150))
    password_hash: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(20), index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class PasswordResetRecord(Base):
    """Enlaces para recuperar la contraseña (solo se guarda la huella del token)."""

    __tablename__ = "identity_password_resets"
    __table_args__ = (
        # Límite de pedidos por cuenta y búsqueda de los enlaces abiertos de una cuenta.
        Index("ix_password_resets_user_created", "user_id", "created_at"),
    )

    # Identificador del enlace.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Cuenta a la que pertenece; si se borra la cuenta se borran sus enlaces.
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("identity_users.id", ondelete="CASCADE"))
    # Huella SHA-256 del token (64 caracteres hexadecimales); única para buscar el enlace.
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    # Cuándo se pidió y cuándo vence.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Cuándo se usó o se anuló (nulos mientras el enlace sigue abierto).
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class LoginThrottleRecord(Base):
    """Intentos fallidos de inicio de sesión por correo (exista o no la cuenta)."""

    __tablename__ = "identity_login_throttles"

    # Correo en minúsculas.
    email: Mapped[str] = mapped_column(String(254), primary_key=True)
    # Fallos en la ventana actual y desde cuándo se cuentan.
    failed_count: Mapped[int] = mapped_column(Integer, default=0)
    window_started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Hasta cuándo está bloqueado el correo.
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class RefreshTokenRecord(Base):
    """Tokens de renovación de las sesiones (solo el hash)."""

    __tablename__ = "identity_refresh_tokens"
    __table_args__ = (
        # Para cortar una sesión completa o todas las de un usuario.
        Index("ix_refresh_tokens_family", "family_id"),
        Index("ix_refresh_tokens_user", "user_id"),
    )

    # Identificador del token.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Dueño de la sesión.
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("identity_users.id", ondelete="CASCADE"))
    # Sesión (inicio de sesión) a la que pertenece.
    family_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    # SHA-256 del token (el token en claro nunca se guarda).
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    # Cuándo se creó y cuándo vence.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Cuándo se canjeó y cuándo se cortó.
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AccessLogRecord(Base):
    """Registro de accesos: inicios de sesión, bloqueos, cierres y robos de sesión detectados."""

    __tablename__ = "identity_access_log"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # LOGIN_SUCCEEDED, LOGIN_FAILED, LOGIN_BLOCKED, LOGOUT o SESSION_REUSE_DETECTED.
    event: Mapped[str] = mapped_column(String(30), index=True)
    # Correo usado en el intento y cuenta (si se conoce).
    email: Mapped[str | None] = mapped_column(String(254), index=True)
    user_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, index=True)
    # IP y navegador o app desde donde llegó.
    ip: Mapped[str | None] = mapped_column(String(45))
    user_agent: Mapped[str | None] = mapped_column(String(200))
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
