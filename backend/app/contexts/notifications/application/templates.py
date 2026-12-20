"""Casos de uso de *Admin/Plantillas*: listar, editar, previsualizar, probar y publicar."""

from collections.abc import Callable
from dataclasses import dataclass
from uuid import UUID

from app.contexts.notifications.domain.model import NotificationKind
from app.contexts.notifications.domain.repository import MessageTemplateRepository
from app.contexts.notifications.domain.templates import (
    TEMPLATE_SPECS,
    MessageTemplate,
    TemplateSpec,
    TemplateStatus,
    spec_of,
)
from app.shared.application.unit_of_work import UnitOfWork

# Envía un aviso a una persona: (destinatario, tipo, título, mensaje).
TestSender = Callable[[UUID, NotificationKind, str, str], None]


@dataclass(frozen=True)
class TemplateView:
    """Plantilla tal como la ve la central (exista o no en la base)."""

    spec: TemplateSpec
    template: MessageTemplate

    @property
    def status(self) -> TemplateStatus:
        return self.template.status


class TemplateService:
    def __init__(
        self, templates: MessageTemplateRepository, uow: UnitOfWork, send_test: TestSender | None = None
    ) -> None:
        self._templates = templates
        self._uow = uow
        # Envío del aviso de prueba (bandeja y push de quien prueba).
        self._send_test = send_test

    def list(self) -> list[TemplateView]:
        """Todas las plantillas editables, en el orden del catálogo."""
        saved = {t.kind: t for t in self._templates.all()}
        return [
            TemplateView(spec, saved.get(kind) or MessageTemplate.starting_from_default(kind))
            for kind, spec in TEMPLATE_SPECS.items()
        ]

    def get(self, kind: NotificationKind) -> TemplateView:
        return TemplateView(spec_of(kind), self._load(kind))

    def edit(self, kind: NotificationKind, title: str, body: str, by: UUID) -> TemplateView:
        template = self._load(kind)
        template.edit(title, body, by)
        return self._save(template)

    def preview(self, kind: NotificationKind, title: str, body: str) -> tuple[str, str]:
        """Vista previa de un texto sin guardarlo (mientras se escribe)."""
        draft = MessageTemplate.starting_from_default(kind)
        draft.edit(title, body, by=UUID(int=0))
        return draft.preview()

    def send_test(self, kind: NotificationKind, to: UUID) -> tuple[str, str]:
        """Envía el borrador, con valores de ejemplo, solo a quien lo está probando."""
        title, body = self._load(kind).preview()
        title = f"[Prueba] {title}"
        if self._send_test is not None:
            self._send_test(to, kind, title, body)
        return title, body

    def publish(self, kind: NotificationKind, by: UUID) -> TemplateView:
        template = self._load(kind)
        template.publish(by)
        return self._save(template)

    def unpublish(self, kind: NotificationKind, by: UUID) -> TemplateView:
        template = self._load(kind)
        template.unpublish(by)
        return self._save(template)

    def _load(self, kind: NotificationKind) -> MessageTemplate:
        spec_of(kind)  # 422 si ese aviso no tiene plantilla.
        return self._templates.get(kind) or MessageTemplate.starting_from_default(kind)

    def _save(self, template: MessageTemplate) -> TemplateView:
        self._templates.save(template)
        self._uow.commit()
        return TemplateView(spec_of(template.kind), template)
