"""Endpoints de *Ayuda y soporte* (prefijo /api/v1/support)."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from app.contexts.support.application.services import REQUESTER_ROLES, STAFF_ROLES, SupportService
from app.contexts.support.domain.faq import search_faq
from app.contexts.support.domain.model import (
    MESSAGE_RANGE,
    SUBJECT_RANGE,
    SupportTicket,
    TicketCategory,
    TicketStatus,
)
from app.contexts.support.infrastructure.adapters import IdentityNames
from app.contexts.support.infrastructure.repository import SqlAlchemySupportTicketRepository
from app.shared.api.dependencies import StaffReader, UowDep, require_roles
from app.shared.security.tokens import TokenClaims

router = APIRouter(prefix="/support", tags=["support"])

# Estudiantes y conductores escriben a la central; el personal (admin y Soporte) responde.
Requester = Annotated[TokenClaims, Depends(require_roles(*REQUESTER_ROLES))]
Participant = Annotated[TokenClaims, Depends(require_roles(*REQUESTER_ROLES, *STAFF_ROLES))]


def get_support_service(uow: UowDep) -> SupportService:
    """Arma el servicio con la sesión de la petición."""
    return SupportService(SqlAlchemySupportTicketRepository(uow.session), uow)


def get_names(uow: UowDep) -> IdentityNames:
    return IdentityNames(uow.session)


# Atajos para inyectar el servicio y los nombres.
SupportServiceDep = Annotated[SupportService, Depends(get_support_service)]
NamesDep = Annotated[IdentityNames, Depends(get_names)]


class FaqOut(BaseModel):
    section: str
    question: str
    answer: str


class TicketIn(BaseModel):
    category: TicketCategory
    subject: str = Field(min_length=SUBJECT_RANGE[0], max_length=SUBJECT_RANGE[1])
    message: str = Field(min_length=MESSAGE_RANGE[0], max_length=MESSAGE_RANGE[1])
    trip_id: UUID | None = None


class MessageIn(BaseModel):
    message: str = Field(min_length=MESSAGE_RANGE[0], max_length=MESSAGE_RANGE[1])


class MessageOut(BaseModel):
    id: UUID
    from_staff: bool
    # "Central UCE" para los mensajes del personal; el nombre de quien escribió para los suyos.
    author_name: str
    body: str
    sent_at: datetime


class TicketSummaryOut(BaseModel):
    id: UUID
    category: TicketCategory
    category_label: str
    subject: str
    status: TicketStatus
    trip_id: UUID | None
    requester_id: UUID
    requester_name: str | None
    requester_role: str | None
    # Mensajes sin leer para quien consulta.
    unread: int
    last_message: str
    last_message_at: datetime
    created_at: datetime


class TicketOut(TicketSummaryOut):
    messages: list[MessageOut]
    closed_at: datetime | None


def _summary_fields(ticket: SupportTicket, staff_view: bool, names: dict[UUID, tuple[str, str]]) -> dict:
    """Campos comunes a la lista y al detalle, vistos por la central o por quien escribió."""
    name, role = names.get(ticket.requester_id, (None, None))
    return {
        "id": ticket.id,
        "category": ticket.category,
        "category_label": ticket.category.label,
        "subject": ticket.subject,
        "status": ticket.status,
        "trip_id": ticket.trip_id,
        "requester_id": ticket.requester_id,
        "requester_name": name,
        "requester_role": role,
        "unread": ticket.unread_for_staff() if staff_view else ticket.unread_for_requester(),
        "last_message": ticket.messages[-1].body[:120],
        "last_message_at": ticket.last_message_at,
        "created_at": ticket.created_at,
    }


def _detail(ticket: SupportTicket, staff_view: bool, names: IdentityNames) -> TicketOut:
    known = names.of({ticket.requester_id})
    requester_name = known.get(ticket.requester_id, ("", ""))[0]
    return TicketOut(
        **_summary_fields(ticket, staff_view, known),
        messages=[
            MessageOut(
                id=m.id,
                from_staff=m.from_staff,
                author_name="Central UCE" if m.from_staff else requester_name,
                body=m.body,
                sent_at=m.sent_at,
            )
            for m in ticket.messages
        ],
        closed_at=ticket.closed_at,
    )


@router.get("/faq", response_model=list[FaqOut])
def faq(q: str | None = None) -> list[FaqOut]:
    """Preguntas frecuentes; ``q`` busca por palabras (sin importar tildes)."""
    return [FaqOut(section=e.section, question=e.question, answer=e.answer) for e in search_faq(q)]


@router.post("/tickets", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
def open_ticket(payload: TicketIn, user: Requester, service: SupportServiceDep, names: NamesDep) -> TicketOut:
    """Escribe a la central (hasta 3 conversaciones abiertas a la vez)."""
    ticket = service.open(user.user_id, payload.category, payload.subject, payload.message, payload.trip_id)
    return _detail(ticket, staff_view=False, names=names)


@router.get("/tickets/me", response_model=list[TicketSummaryOut])
def my_tickets(user: Requester, service: SupportServiceDep) -> list[TicketSummaryOut]:
    """Mis conversaciones, la más reciente primero, con los mensajes sin leer."""
    return [TicketSummaryOut(**_summary_fields(t, False, {})) for t in service.mine(user.user_id)]


@router.get("/tickets", response_model=list[TicketSummaryOut])
def inbox(
    _: StaffReader,
    service: SupportServiceDep,
    names: NamesDep,
    status_filter: Annotated[TicketStatus | None, Query(alias="status")] = None,
    category: TicketCategory | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
) -> list[TicketSummaryOut]:
    """Bandeja de la central: primero lo que espera respuesta."""
    tickets = service.inbox(status_filter, category, limit)
    known = names.of({t.requester_id for t in tickets})
    return [TicketSummaryOut(**_summary_fields(t, True, known)) for t in tickets]


@router.get("/tickets/{ticket_id}", response_model=TicketOut)
def view_ticket(ticket_id: UUID, user: Participant, service: SupportServiceDep, names: NamesDep) -> TicketOut:
    """Conversación completa; al abrirla se marcan como leídos los mensajes del otro lado."""
    ticket = service.view(ticket_id, user.user_id, user.role)
    return _detail(ticket, staff_view=user.role in STAFF_ROLES, names=names)


@router.post("/tickets/{ticket_id}/messages", response_model=TicketOut)
def reply(
    ticket_id: UUID, payload: MessageIn, user: Participant, service: SupportServiceDep, names: NamesDep
) -> TicketOut:
    """Agrega un mensaje. Si responde la central, quien escribió recibe un aviso."""
    ticket = service.reply(ticket_id, user.user_id, user.role, payload.message)
    return _detail(ticket, staff_view=user.role in STAFF_ROLES, names=names)


@router.post("/tickets/{ticket_id}/close", response_model=TicketOut)
def close(ticket_id: UUID, user: Participant, service: SupportServiceDep, names: NamesDep) -> TicketOut:
    """Da la conversación por resuelta; después ya no recibe mensajes."""
    ticket = service.close(ticket_id, user.user_id, user.role)
    return _detail(ticket, staff_view=user.role in STAFF_ROLES, names=names)
