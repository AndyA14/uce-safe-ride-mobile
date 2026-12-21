"""Tablas del contexto de soporte."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.infrastructure.database import Base


class SupportTicketRecord(Base):
    """Conversaciones con la central."""

    __tablename__ = "support_tickets"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    # Estudiante o conductor que escribió.
    requester_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    # TRIP, RESERVATION, ACCOUNT, APP, SUGGESTION u OTHER.
    category: Mapped[str] = mapped_column(String(20))
    subject: Mapped[str] = mapped_column(String(100))
    trip_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    # OPEN, ANSWERED o CLOSED.
    status: Mapped[str] = mapped_column(String(10), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Fecha del último mensaje, para ordenar la bandeja.
    last_message_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    # Hasta cuándo leyó cada lado.
    requester_read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    staff_read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    closed_by: Mapped[uuid.UUID | None] = mapped_column(Uuid)


class SupportMessageRecord(Base):
    """Mensajes de cada conversación."""

    __tablename__ = "support_messages"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    ticket_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("support_tickets.id", ondelete="CASCADE"), index=True)
    author_id: Mapped[uuid.UUID] = mapped_column(Uuid)
    # True si lo escribió la central.
    from_staff: Mapped[bool] = mapped_column(Boolean)
    body: Mapped[str] = mapped_column(Text)
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
