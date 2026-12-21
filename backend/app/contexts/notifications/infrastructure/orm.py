import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Index, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.database import Base


class NotificationRecord(Base):
    __tablename__ = "notifications_notifications"
    __table_args__ = (Index("ix_notifications_recipient_created", "recipient_id", "created_at"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    recipient_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    kind: Mapped[str] = mapped_column(String(30))
    title: Mapped[str] = mapped_column(String(120))
    body: Mapped[str] = mapped_column(Text)
    data: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class PushDeviceRecord(Base):
    """Tabla de los teléfonos registrados para recibir notificaciones push."""

    __tablename__ = "notifications_push_devices"

    # Identificador del dispositivo (lo usa la app para darse de baja al cerrar sesión).
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Usuario dueño del teléfono; indexado porque se buscan los tokens de cada usuario.
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    # Token de Expo. Único: un mismo teléfono no puede estar registrado dos veces.
    token: Mapped[str] = mapped_column(String(255), unique=True)
    # "android" o "ios".
    platform: Mapped[str] = mapped_column(String(10))
    # Primer registro del token y último registro (al abrir la app o iniciar sesión).
    registered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class PushTicketRecord(Base):
    """Tickets de Expo pendientes de revisar su recibo."""

    __tablename__ = "notifications_push_tickets"

    # Id del ticket que devolvió Expo.
    ticket_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # Token del teléfono al que iba la notificación.
    token: Mapped[str] = mapped_column(String(255))
    # Cuándo se envió; indexado porque se buscan los que tienen más de 15 minutos.
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


class MessageTemplateRecord(Base):
    """Plantilla de un tipo de aviso: borrador y versión publicada."""

    __tablename__ = "notifications_templates"

    # Tipo de aviso (BUS_APPROACHING, TRIP_STARTED...): una plantilla por tipo.
    kind: Mapped[str] = mapped_column(String(40), primary_key=True)
    draft_title: Mapped[str] = mapped_column(String(65))
    draft_body: Mapped[str] = mapped_column(String(180))
    # Texto que se envía; vacío si nunca se publicó (se usa el texto de siempre).
    published_title: Mapped[str | None] = mapped_column(String(65))
    published_body: Mapped[str | None] = mapped_column(String(180))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Quién la cambió por última vez y cuándo.
    updated_by: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
