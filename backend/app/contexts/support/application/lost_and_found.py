"""Casos de uso de objetos perdidos y encontrados."""

from collections.abc import Callable
from datetime import date, datetime
from uuid import UUID

from app.contexts.support.domain.lost_and_found import (
    FoundItem,
    FoundStatus,
    ItemCategory,
    LostItemReport,
    LostStatus,
)
from app.contexts.support.domain.repository import FoundItemRepository, LostItemRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import BusinessRuleViolation, NotFound
from app.shared.domain.time import LOCAL_TZ, utc_now


class LostAndFoundService:
    def __init__(
        self,
        reports: LostItemRepository,
        items: FoundItemRepository,
        uow: UnitOfWork,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._reports = reports
        self._items = items
        self._uow = uow
        self._clock = clock

    def _today(self) -> date:
        """Fecha de hoy en Quito (las fechas de pérdida y hallazgo son locales)."""
        return self._clock().astimezone(LOCAL_TZ).date()

    # ---- Estudiante ----
    def report_lost(
        self,
        student_id: UUID,
        category: ItemCategory,
        description: str,
        lost_on: date,
        trip_id: UUID | None = None,
        route_id: UUID | None = None,
    ) -> LostItemReport:
        report = LostItemReport.report(student_id, category, description, lost_on, trip_id, route_id, self._today())
        report.reported_at = self._clock()
        self._reports.add(report)
        self._uow.commit()
        return report

    def my_reports(self, student_id: UUID) -> list[LostItemReport]:
        return self._reports.of_student(student_id)

    def cancel(self, report_id: UUID, student_id: UUID) -> LostItemReport:
        """El estudiante ya no lo busca (por ejemplo, lo encontró en casa)."""
        report = self._report(report_id)
        if report.student_id != student_id:
            raise NotFound("Reporte no encontrado")
        report.close(by_staff=False, now=self._clock())
        self._save_report(report)
        return report

    # ---- Conductor y central ----
    def register_found(
        self,
        category: ItemCategory,
        description: str,
        found_on: date | None,
        registered_by: UUID,
        trip_id: UUID | None = None,
    ) -> FoundItem:
        today = self._today()
        item = FoundItem.register(category, description, found_on or today, registered_by, trip_id, today)
        item.registered_at = self._clock()
        self._items.add(item)
        self._uow.commit()
        return item

    def reports(self, status: LostStatus | None = None, limit: int = 100) -> list[LostItemReport]:
        return self._reports.list(status, limit)

    def found_items(self, status: FoundStatus | None = None, limit: int = 100) -> list[FoundItem]:
        return self._items.list(status, limit)

    def candidates(self, report_id: UUID) -> list[FoundItem]:
        """Objetos guardados que podrían ser lo perdido; primero los del mismo viaje y los más cercanos en fecha."""
        report = self._report(report_id)
        stored = [i for i in self._items.list(FoundStatus.STORED, limit=500) if report.could_be(i)]
        return sorted(
            stored,
            key=lambda i: (report.trip_id is None or i.trip_id != report.trip_id, abs(i.found_on - report.lost_on)),
        )

    def match(self, report_id: UUID, item_id: UUID, pickup_place: str) -> LostItemReport:
        report = self._report(report_id)
        item = self._item(item_id)
        if item.category is not report.category:
            raise BusinessRuleViolation("El objeto encontrado es de otra categoría")
        report.match(item, pickup_place)
        self._items.save(item)
        self._save_report(report)
        return report

    def mark_returned(self, report_id: UUID) -> LostItemReport:
        report = self._report(report_id)
        if report.found_item_id is None:
            raise BusinessRuleViolation("El objeto no está apartado para este reporte")
        item = self._item(report.found_item_id)
        report.mark_returned(item, self._clock())
        self._items.save(item)
        self._save_report(report)
        return report

    def close_search(self, report_id: UUID) -> LostItemReport:
        """La central da por terminada la búsqueda: el objeto no apareció."""
        report = self._report(report_id)
        report.close(by_staff=True, now=self._clock())
        self._save_report(report)
        return report

    def _report(self, report_id: UUID) -> LostItemReport:
        report = self._reports.get(report_id)
        if report is None:
            raise NotFound("Reporte no encontrado")
        return report

    def _item(self, item_id: UUID) -> FoundItem:
        item = self._items.get(item_id)
        if item is None:
            raise NotFound("Objeto no encontrado")
        return item

    def _save_report(self, report: LostItemReport) -> None:
        self._reports.save(report)
        self._uow.track(report)
        self._uow.commit()
