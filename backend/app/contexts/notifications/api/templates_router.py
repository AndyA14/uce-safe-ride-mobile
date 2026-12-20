"""Endpoints de *Admin/Plantillas* (prefijo /api/v1/notifications/templates)."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from app.contexts.notifications.application.services import NotificationService
from app.contexts.notifications.application.templates import TemplateService, TemplateView
from app.contexts.notifications.domain.model import NotificationKind
from app.contexts.notifications.domain.templates import MAX_BODY, MAX_TITLE, TemplateStatus
from app.contexts.notifications.infrastructure.repository import (
    SqlAlchemyMessageTemplateRepository,
    SqlAlchemyNotificationRepository,
    SqlAlchemyPushDeviceRepository,
)
from app.shared.api.dependencies import AdminUser, StaffReader, UowDep

router = APIRouter(prefix="/notifications/templates", tags=["notifications"])


def get_template_service(request: Request, uow: UowDep) -> TemplateService:
    """Arma el servicio; el aviso de prueba llega a la bandeja y al teléfono de quien prueba."""
    notifications = NotificationService(
        SqlAlchemyNotificationRepository(uow.session),
        uow,
        devices=SqlAlchemyPushDeviceRepository(uow.session),
        push=request.app.state.push,
    )
    return TemplateService(SqlAlchemyMessageTemplateRepository(uow.session), uow, send_test=notifications.send_one)


# Atajo para inyectar el servicio.
TemplateServiceDep = Annotated[TemplateService, Depends(get_template_service)]


class VariableOut(BaseModel):
    # Se escribe en el texto como {nombre}.
    name: str
    description: str
    example: str


class TemplateSummaryOut(BaseModel):
    kind: NotificationKind
    name: str
    # ACTIVE: se envía la versión publicada. DRAFT: se envía el texto de siempre.
    status: TemplateStatus
    has_unpublished_changes: bool
    # Texto que se está enviando hoy.
    current_title: str
    current_body: str
    updated_at: datetime | None


class TemplateOut(TemplateSummaryOut):
    variables: list[VariableOut]
    draft_title: str
    draft_body: str
    # Borrador con los valores de ejemplo.
    preview_title: str
    preview_body: str
    default_title: str
    default_body: str
    published_at: datetime | None
    updated_by: UUID | None


class TemplateIn(BaseModel):
    title: str = Field(max_length=MAX_TITLE)
    body: str = Field(max_length=MAX_BODY)


class PreviewOut(BaseModel):
    title: str
    body: str


def _summary_fields(view: TemplateView) -> dict:
    """Campos comunes a la lista y al detalle."""
    t, spec = view.template, view.spec
    active = view.status is TemplateStatus.ACTIVE
    return {
        "kind": spec.kind,
        "name": spec.name,
        "status": view.status,
        "has_unpublished_changes": t.has_unpublished_changes,
        "current_title": t.published_title if active else spec.default_title,
        "current_body": t.published_body if active else spec.default_body,
        # Una plantilla que nunca se editó no tiene autor ni fecha.
        "updated_at": t.updated_at if t.updated_by else None,
    }


def _detail(view: TemplateView) -> TemplateOut:
    t, spec = view.template, view.spec
    preview_title, preview_body = t.preview()
    return TemplateOut(
        **_summary_fields(view),
        variables=[VariableOut(name=v.name, description=v.description, example=v.example) for v in spec.variables],
        draft_title=t.draft_title,
        draft_body=t.draft_body,
        preview_title=preview_title,
        preview_body=preview_body,
        default_title=spec.default_title,
        default_body=spec.default_body,
        published_at=t.published_at,
        updated_by=t.updated_by,
    )


@router.get("", response_model=list[TemplateSummaryOut])
def list_templates(_: StaffReader, service: TemplateServiceDep) -> list[TemplateSummaryOut]:
    """Avisos a estudiantes cuyo texto se puede personalizar, con su estado."""
    return [TemplateSummaryOut(**_summary_fields(v)) for v in service.list()]


@router.get("/{kind}", response_model=TemplateOut)
def get_template(kind: NotificationKind, _: StaffReader, service: TemplateServiceDep) -> TemplateOut:
    """Plantilla con sus variables, el borrador, su vista previa y el texto de siempre."""
    return _detail(service.get(kind))


@router.put("/{kind}", response_model=TemplateOut)
def edit_template(
    kind: NotificationKind, payload: TemplateIn, admin: AdminUser, service: TemplateServiceDep
) -> TemplateOut:
    """Guarda el borrador. Lo que se envía no cambia hasta publicar."""
    return _detail(service.edit(kind, payload.title, payload.body, admin.user_id))


@router.post("/{kind}/preview", response_model=PreviewOut)
def preview_template(
    kind: NotificationKind, payload: TemplateIn, _: StaffReader, service: TemplateServiceDep
) -> PreviewOut:
    """Vista previa de un texto sin guardarlo, con valores de ejemplo."""
    title, body = service.preview(kind, payload.title, payload.body)
    return PreviewOut(title=title, body=body)


@router.post("/{kind}/test", response_model=PreviewOut)
def send_test(kind: NotificationKind, admin: AdminUser, service: TemplateServiceDep) -> PreviewOut:
    """Envía el borrador solo a quien lo prueba (bandeja y teléfono), marcado como prueba."""
    title, body = service.send_test(kind, admin.user_id)
    return PreviewOut(title=title, body=body)


@router.post("/{kind}/publish", response_model=TemplateOut)
def publish_template(kind: NotificationKind, admin: AdminUser, service: TemplateServiceDep) -> TemplateOut:
    """Desde ahora el aviso sale con el texto del borrador."""
    return _detail(service.publish(kind, admin.user_id))


@router.post("/{kind}/unpublish", response_model=TemplateOut)
def unpublish_template(kind: NotificationKind, admin: AdminUser, service: TemplateServiceDep) -> TemplateOut:
    """Vuelve al texto de siempre; el borrador se conserva."""
    return _detail(service.unpublish(kind, admin.user_id))
