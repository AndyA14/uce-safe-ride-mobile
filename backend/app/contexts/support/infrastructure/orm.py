"""Tablas del contexto de soporte."""

import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, Text, Uuid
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


class LostItemRecord(Base):
    """Objetos que reportaron perdidos los estudiantes."""

    __tablename__ = "support_lost_items"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    # PHONE, WALLET, BAG, DOCUMENTS, KEYS, CLOTHING, ELECTRONICS u OTHER.
    category: Mapped[str] = mapped_column(String(20))
    description: Mapped[str] = mapped_column(String(300))
    lost_on: Mapped[date] = mapped_column(Date)
    trip_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    route_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    # SEARCHING, FOUND, RETURNED o CLOSED.
    status: Mapped[str] = mapped_column(String(10), index=True)
    reported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Objeto encontrado con el que se unió y dónde retirarlo.
    found_item_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    pickup_place: Mapped[str | None] = mapped_column(String(150))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class FoundItemRecord(Base):
    """Objetos encontrados en los buses."""

    __tablename__ = "support_found_items"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    category: Mapped[str] = mapped_column(String(20), index=True)
    description: Mapped[str] = mapped_column(String(300))
    found_on: Mapped[date] = mapped_column(Date)
    # Conductor o personal de la central que lo registró.
    registered_by: Mapped[uuid.UUID] = mapped_column(Uuid)
    trip_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    # STORED, CLAIMED o RETURNED.
    status: Mapped[str] = mapped_column(String(10), index=True)
    registered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    report_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    returned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
