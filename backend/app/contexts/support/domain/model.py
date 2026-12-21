"""Conversaciones con la central (pantalla *Ayuda y soporte* → "Escribir a la central").

Un estudiante o conductor abre una conversación con un tema y su primer mensaje. El
personal de la central (administradores y Soporte) responde desde el panel. Cada lado ve si
tiene mensajes sin leer. La central la cierra cuando queda resuelta; quien escribió también
puede cerrarla. Una conversación cerrada no recibe más mensajes: se abre otra.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from app.contexts.support.domain.events import SupportReplied, SupportTicketClosed, SupportTicketOpened
from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.time import utc_now

# Largo del tema y de cada mensaje.
SUBJECT_RANGE = (5, 100)
MESSAGE_RANGE = (1, 2000)
# Conversaciones abiertas a la vez por persona (evita llenar la bandeja de la central).
MAX_OPEN_TICKETS = 3


class TicketCategory(StrEnum):
    TRIP = "TRIP"
    RESERVATION = "RESERVATION"
    ACCOUNT = "ACCOUNT"
    APP = "APP"
    SUGGESTION = "SUGGESTION"
    OTHER = "OTHER"

    @property
    def label(self) -> str:
        return {
            "TRIP": "Viajes y buses",
            "RESERVATION": "Reservas y boletos",
            "ACCOUNT": "Mi cuenta",
            "APP": "Problemas con la app",
            "SUGGESTION": "Sugerencias",
            "OTHER": "Otro",
        }[self.value]


class TicketStatus(StrEnum):
    # Espera respuesta de la central.
    OPEN = "OPEN"
    # La central respondió; espera a quien escribió (o que se cierre).
    ANSWERED = "ANSWERED"
    CLOSED = "CLOSED"


@dataclass(frozen=True, kw_only=True)
class SupportMessage:
    id: UUID = field(default_factory=uuid4)
    author_id: UUID
    # True si lo escribió la central.
    from_staff: bool
    body: str
    sent_at: datetime


@dataclass(kw_only=True, eq=False)
class SupportTicket(AggregateRoot):
    requester_id: UUID
    category: TicketCategory
    subject: str
    # Viaje del que se habla, si aplica.
    trip_id: UUID | None = None
    status: TicketStatus = TicketStatus.OPEN
    messages: list[SupportMessage] = field(default_factory=list)
    created_at: datetime = field(default_factory=utc_now)
    # Hasta cuándo leyó cada lado (para los "sin leer").
    requester_read_at: datetime | None = None
    staff_read_at: datetime | None = None
    closed_at: datetime | None = None
    closed_by: UUID | None = None

    @classmethod
    def open(
        cls,
        requester_id: UUID,
        category: TicketCategory,
        subject: str,
        body: str,
        trip_id: UUID | None,
        now: datetime,
    ) -> "SupportTicket":
        subject = _clean(subject, SUBJECT_RANGE, "El tema")
        ticket = cls(
            requester_id=requester_id,
            category=category,
            subject=subject,
            trip_id=trip_id,
            created_at=now,
            requester_read_at=now,
        )
        ticket.messages.append(_message(requester_id, False, body, now))
        ticket.record(SupportTicketOpened(ticket_id=ticket.id, requester_id=requester_id, subject=subject))
        return ticket

    @property
    def last_message_at(self) -> datetime:
        return self.messages[-1].sent_at

    def unread_for_requester(self) -> int:
        """Mensajes de la central que quien escribió todavía no vio."""
        return _unread(self.messages, from_staff=True, since=self.requester_read_at)

    def unread_for_staff(self) -> int:
        """Mensajes de quien escribió que la central todavía no vio."""
        return _unread(self.messages, from_staff=False, since=self.staff_read_at)

    def reply_from_staff(self, staff_id: UUID, body: str, now: datetime) -> SupportMessage:
        self._ensure_open()
        message = _message(staff_id, True, body, now)
        self.messages.append(message)
        self.status = TicketStatus.ANSWERED
        # Quien responde ya leyó todo lo anterior.
        self.staff_read_at = now
        self.record(SupportReplied(ticket_id=self.id, requester_id=self.requester_id, subject=self.subject))
        return message

    def reply_from_requester(self, body: str, now: datetime) -> SupportMessage:
        self._ensure_open()
        message = _message(self.requester_id, False, body, now)
        self.messages.append(message)
        # Vuelve a la fila de la central.
        self.status = TicketStatus.OPEN
        self.requester_read_at = now
        return message

    def mark_read(self, by_staff: bool, now: datetime) -> None:
        if by_staff:
            self.staff_read_at = now
        else:
            self.requester_read_at = now

    def close(self, by: UUID, by_staff: bool, now: datetime) -> None:
        self._ensure_open()
        self.status = TicketStatus.CLOSED
        self.closed_at = now
        self.closed_by = by
        if by_staff:
            self.record(SupportTicketClosed(ticket_id=self.id, requester_id=self.requester_id, subject=self.subject))

    def _ensure_open(self) -> None:
        if self.status is TicketStatus.CLOSED:
            raise BusinessRuleViolation("La conversación está cerrada: abre una nueva si necesitas más ayuda")


def _message(author_id: UUID, from_staff: bool, body: str, now: datetime) -> SupportMessage:
    return SupportMessage(
        author_id=author_id,
        from_staff=from_staff,
        body=_clean(body, MESSAGE_RANGE, "El mensaje", collapse=False),
        sent_at=now,
    )


def _unread(messages: list[SupportMessage], *, from_staff: bool, since: datetime | None) -> int:
    return sum(1 for m in messages if m.from_staff is from_staff and (since is None or m.sent_at > since))


def _clean(text: str, limits: tuple[int, int], what: str, collapse: bool = True) -> str:
    """Quita espacios sobrantes y valida el largo."""
    text = " ".join(text.split()) if collapse else text.strip()
    low, high = limits
    if not low <= len(text) <= high:
        raise InvalidValue(f"{what} debe tener entre {low} y {high} caracteres")
    return text
