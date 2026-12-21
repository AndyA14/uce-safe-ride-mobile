"""Objetos perdidos (pantalla *Ayuda y soporte* → "Objetos perdidos").

Dos registros que la central une:
- El estudiante reporta lo que perdió (qué es, en qué viaje o ruta y qué día).
- El conductor o la central registran lo que encontraron en el bus.

La central ve los objetos encontrados que se parecen a cada reporte (misma categoría y
fechas cercanas), une el reporte con el objeto e indica dónde retirarlo. El estudiante recibe
un aviso. Al entregarlo, ambos quedan como devueltos.
"""

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from enum import StrEnum
from uuid import UUID

from app.contexts.support.domain.events import LostItemFound, LostItemSearchClosed
from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import BusinessRuleViolation, InvalidValue
from app.shared.domain.time import utc_now

# Largo de la descripción y del lugar de retiro.
DESCRIPTION_RANGE = (5, 300)
PICKUP_RANGE = (5, 150)
# Hasta cuántos días atrás se puede reportar una pérdida.
MAX_REPORT_AGE = timedelta(days=30)
# Diferencia de días entre la pérdida y el hallazgo para sugerirlo como coincidencia.
MATCH_WINDOW = timedelta(days=3)


class ItemCategory(StrEnum):
    PHONE = "PHONE"
    WALLET = "WALLET"
    BAG = "BAG"
    DOCUMENTS = "DOCUMENTS"
    KEYS = "KEYS"
    CLOTHING = "CLOTHING"
    ELECTRONICS = "ELECTRONICS"
    OTHER = "OTHER"

    @property
    def label(self) -> str:
        return {
            "PHONE": "Celular",
            "WALLET": "Billetera",
            "BAG": "Mochila o bolso",
            "DOCUMENTS": "Documentos o carné",
            "KEYS": "Llaves",
            "CLOTHING": "Ropa",
            "ELECTRONICS": "Otro aparato electrónico",
            "OTHER": "Otro",
        }[self.value]


class LostStatus(StrEnum):
    SEARCHING = "SEARCHING"
    # Apareció: espera que el estudiante lo retire.
    FOUND = "FOUND"
    RETURNED = "RETURNED"
    # Lo cerró el estudiante (ya no lo busca) o la central (no apareció).
    CLOSED = "CLOSED"


class FoundStatus(StrEnum):
    # Guardado en la oficina, sin dueño identificado.
    STORED = "STORED"
    # Unido a un reporte: espera que su dueño lo retire.
    CLAIMED = "CLAIMED"
    RETURNED = "RETURNED"


@dataclass(kw_only=True, eq=False)
class FoundItem(AggregateRoot):
    """Objeto que alguien encontró en un bus."""

    category: ItemCategory
    description: str
    found_on: date
    registered_by: UUID
    trip_id: UUID | None = None
    status: FoundStatus = FoundStatus.STORED
    registered_at: datetime = field(default_factory=utc_now)
    # Reporte con el que la central lo unió.
    report_id: UUID | None = None
    returned_at: datetime | None = None

    @classmethod
    def register(
        cls,
        category: ItemCategory,
        description: str,
        found_on: date,
        registered_by: UUID,
        trip_id: UUID | None,
        today: date,
    ) -> "FoundItem":
        if found_on > today:
            raise InvalidValue("La fecha del hallazgo no puede ser futura")
        return cls(
            category=category,
            description=_clean(description, DESCRIPTION_RANGE, "La descripción"),
            found_on=found_on,
            registered_by=registered_by,
            trip_id=trip_id,
        )


@dataclass(kw_only=True, eq=False)
class LostItemReport(AggregateRoot):
    """Lo que un estudiante perdió."""

    student_id: UUID
    category: ItemCategory
    description: str
    lost_on: date
    trip_id: UUID | None = None
    route_id: UUID | None = None
    status: LostStatus = LostStatus.SEARCHING
    reported_at: datetime = field(default_factory=utc_now)
    found_item_id: UUID | None = None
    pickup_place: str | None = None
    closed_at: datetime | None = None

    @classmethod
    def report(
        cls,
        student_id: UUID,
        category: ItemCategory,
        description: str,
        lost_on: date,
        trip_id: UUID | None,
        route_id: UUID | None,
        today: date,
    ) -> "LostItemReport":
        if lost_on > today:
            raise InvalidValue("La fecha de la pérdida no puede ser futura")
        if today - lost_on > MAX_REPORT_AGE:
            raise InvalidValue("Solo se reportan pérdidas de los últimos 30 días")
        return cls(
            student_id=student_id,
            category=category,
            description=_clean(description, DESCRIPTION_RANGE, "La descripción"),
            lost_on=lost_on,
            trip_id=trip_id,
            route_id=route_id,
        )

    def could_be(self, item: FoundItem) -> bool:
        """El objeto encontrado se parece a lo perdido: sin dueño, misma categoría y fechas cercanas."""
        return (
            item.status is FoundStatus.STORED
            and item.category is self.category
            and abs(item.found_on - self.lost_on) <= MATCH_WINDOW
        )

    def match(self, item: FoundItem, pickup_place: str) -> None:
        """La central reconoce el objeto: queda apartado para el estudiante."""
        if self.status is not LostStatus.SEARCHING:
            raise BusinessRuleViolation("Este reporte ya no está en búsqueda")
        if item.status is not FoundStatus.STORED:
            raise BusinessRuleViolation("Ese objeto ya tiene dueño")
        place = _clean(pickup_place, PICKUP_RANGE, "El lugar de retiro")
        self.status = LostStatus.FOUND
        self.found_item_id = item.id
        self.pickup_place = place
        item.status = FoundStatus.CLAIMED
        item.report_id = self.id
        self.record(
            LostItemFound(
                report_id=self.id, student_id=self.student_id, description=self.description, pickup_place=place
            )
        )

    def mark_returned(self, item: FoundItem, now: datetime) -> None:
        """El estudiante retiró su objeto."""
        if self.status is not LostStatus.FOUND or item.id != self.found_item_id:
            raise BusinessRuleViolation("El objeto no está apartado para este reporte")
        self.status = LostStatus.RETURNED
        self.closed_at = now
        item.status = FoundStatus.RETURNED
        item.returned_at = now

    def close(self, by_staff: bool, now: datetime) -> None:
        """El estudiante ya no lo busca, o la central da por terminada la búsqueda."""
        if self.status is not LostStatus.SEARCHING:
            raise BusinessRuleViolation("Solo se cierra un reporte que sigue en búsqueda")
        self.status = LostStatus.CLOSED
        self.closed_at = now
        if by_staff:
            self.record(
                LostItemSearchClosed(report_id=self.id, student_id=self.student_id, description=self.description)
            )


def _clean(text: str, limits: tuple[int, int], what: str) -> str:
    text = " ".join(text.split())
    low, high = limits
    if not low <= len(text) <= high:
        raise InvalidValue(f"{what} debe tener entre {low} y {high} caracteres")
    return text
