import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Uuid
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
