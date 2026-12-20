"""Plantillas de avisos (pantallas *Admin/Plantillas* y *Editar plantilla*).

La central puede cambiar el texto de los avisos automáticos que reciben los estudiantes
("Tu bus está a {minutos} min") sin tocar el código. Cada plantilla tiene un borrador que se
edita, se previsualiza y se prueba, y una versión publicada que es la que se envía. Si un
aviso no tiene versión publicada, se usa el texto de siempre, escrito en el código.
"""

import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from app.contexts.notifications.domain.model import NotificationKind
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.time import utc_now

# Largo máximo para que el aviso se vea completo en la pantalla bloqueada.
MAX_TITLE = 65
MAX_BODY = 180

# Cómo se escribe una variable dentro del texto: {ruta}.
_VARIABLE = re.compile(r"\{([^{}]*)\}")


@dataclass(frozen=True)
class Variable:
    name: str
    description: str
    # Valor de ejemplo para la vista previa y el envío de prueba.
    example: str


# Variables disponibles en todas las plantillas.
_RUTA = Variable("ruta", "Nombre de la ruta", "Norte – La Prensa")
_PARADA = Variable("parada", "Parada del estudiante", "La Y")
_MINUTOS = Variable("minutos", "Minutos que faltan", "4")
_HORA = Variable("hora", "Hora de salida o de paso", "06:40")
_MOTIVO = Variable("motivo", "Motivo de la cancelación", "Falla mecánica")
_SENTIDO = Variable("sentido", "Hacia dónde va el bus", "rumbo a la UCE")


@dataclass(frozen=True)
class TemplateSpec:
    """Aviso que se puede personalizar: su nombre, variables y texto de siempre."""

    kind: NotificationKind
    name: str
    variables: tuple[Variable, ...]
    default_title: str
    default_body: str


# Avisos para estudiantes que la central puede personalizar.
TEMPLATE_SPECS: dict[NotificationKind, TemplateSpec] = {
    spec.kind: spec
    for spec in (
        TemplateSpec(
            NotificationKind.BUS_APPROACHING,
            "Bus por llegar",
            (_RUTA, _PARADA, _MINUTOS),
            "Tu bus está a {minutos} min",
            "El bus de la ruta {ruta} llega a {parada} en unos {minutos} min. Acércate a la parada.",
        ),
        TemplateSpec(
            NotificationKind.TRIP_STARTED,
            "Salida del bus",
            (_RUTA,),
            "Tu bus ya salió",
            "El viaje de la ruta {ruta} empezó. Sigue su ubicación en el mapa.",
        ),
        TemplateSpec(
            NotificationKind.ROUTE_DEPARTED,
            "Salida de ruta favorita",
            (_RUTA,),
            "Salió la ruta {ruta}",
            "Un bus de tu ruta favorita está en camino. Sigue su ubicación en el mapa.",
        ),
        TemplateSpec(
            NotificationKind.SEAT_RESERVED,
            "Reserva confirmada",
            (_RUTA, _HORA),
            "Reserva confirmada",
            "Tu asiento en la ruta {ruta} está reservado para {hora}.",
        ),
        TemplateSpec(
            NotificationKind.TRIP_CANCELLED,
            "Viaje cancelado",
            (_RUTA, _MOTIVO),
            "Viaje cancelado",
            "El viaje de la ruta {ruta} se canceló: {motivo}",
        ),
        TemplateSpec(
            NotificationKind.TRIP_REMINDER,
            "Recordatorio de viaje",
            (_RUTA, _PARADA, _HORA, _SENTIDO),
            "Tu bus sale pronto",
            "La ruta {ruta} pasa por {parada} a las {hora} ({sentido}). Reserva tu asiento.",
        ),
        TemplateSpec(
            NotificationKind.RATE_TRIP,
            "Calificar el viaje",
            (_RUTA,),
            "¿Cómo estuvo tu viaje?",
            "Califica tu viaje en la ruta {ruta}: tu opinión ayuda a mejorar el servicio.",
        ),
    )
}


def spec_of(kind: NotificationKind) -> TemplateSpec:
    spec = TEMPLATE_SPECS.get(kind)
    if spec is None:
        raise InvalidValue("Ese aviso no tiene plantilla editable")
    return spec


def render(text: str, values: dict[str, str]) -> str:
    """Reemplaza cada {variable} por su valor (vacío si no llegó)."""
    return _VARIABLE.sub(lambda m: values.get(m.group(1), ""), text)


class TemplateStatus(StrEnum):
    # Nunca se publicó: se envía el texto de siempre.
    DRAFT = "DRAFT"
    # Hay una versión publicada y es la que se envía.
    ACTIVE = "ACTIVE"


@dataclass(kw_only=True, eq=False)
class MessageTemplate:
    """Plantilla de un tipo de aviso, con su borrador y su versión publicada."""

    kind: NotificationKind
    draft_title: str
    draft_body: str
    published_title: str | None = None
    published_body: str | None = None
    published_at: datetime | None = None
    updated_by: UUID | None = None
    updated_at: datetime = field(default_factory=utc_now)

    @classmethod
    def starting_from_default(cls, kind: NotificationKind) -> "MessageTemplate":
        """Plantilla nueva cuyo borrador arranca con el texto de siempre."""
        spec = spec_of(kind)
        return cls(kind=kind, draft_title=spec.default_title, draft_body=spec.default_body)

    @property
    def status(self) -> TemplateStatus:
        return TemplateStatus.ACTIVE if self.published_title is not None else TemplateStatus.DRAFT

    @property
    def has_unpublished_changes(self) -> bool:
        return (self.draft_title, self.draft_body) != (self.published_title, self.published_body)

    def edit(self, title: str, body: str, by: UUID, now: datetime | None = None) -> None:
        """Guarda el borrador; lo que se envía no cambia hasta publicar."""
        title, body = title.strip(), body.strip()
        _check_text(title, "título", MAX_TITLE, self.kind)
        _check_text(body, "mensaje", MAX_BODY, self.kind)
        self.draft_title, self.draft_body = title, body
        self.updated_by = by
        self.updated_at = now or utc_now()

    def publish(self, by: UUID, now: datetime | None = None) -> None:
        """Desde ahora los avisos salen con el texto del borrador."""
        if not self.has_unpublished_changes:
            raise BusinessRuleViolation("No hay cambios por publicar")
        now = now or utc_now()
        self.published_title, self.published_body = self.draft_title, self.draft_body
        self.published_at = now
        self.updated_by = by
        self.updated_at = now

    def unpublish(self, by: UUID, now: datetime | None = None) -> None:
        """Vuelve al texto de siempre (el borrador se conserva)."""
        if self.status is not TemplateStatus.ACTIVE:
            raise BusinessRuleViolation("La plantilla no está publicada")
        self.published_title = self.published_body = self.published_at = None
        self.updated_by = by
        self.updated_at = now or utc_now()

    def preview(self) -> tuple[str, str]:
        """Borrador con los valores de ejemplo: lo que verá el estudiante."""
        examples = {v.name: v.example for v in spec_of(self.kind).variables}
        return render(self.draft_title, examples), render(self.draft_body, examples)


def _check_text(text: str, what: str, limit: int, kind: NotificationKind) -> None:
    """El texto no puede estar vacío, ser muy largo ni usar variables que ese aviso no tiene."""
    if not text:
        raise InvalidValue(f"El {what} no puede estar vacío")
    if len(text) > limit:
        raise InvalidValue(f"El {what} admite hasta {limit} caracteres")
    allowed = {v.name for v in spec_of(kind).variables}
    unknown = sorted({name for name in _VARIABLE.findall(text) if name not in allowed})
    if unknown:
        names = ", ".join("{" + n + "}" for n in unknown)
        usable = ", ".join("{" + n + "}" for n in sorted(allowed))
        raise InvalidValue(f"Variable desconocida: {names}. Puedes usar {usable}")
