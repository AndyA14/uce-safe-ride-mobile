"""Casos de uso de los reportes de pasajeros, las suspensiones y las apelaciones."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.contexts.conduct.application.ports import PeopleDirectory, TripPassengers
from app.contexts.conduct.domain.model import (
    AiConfidence,
    Appeal,
    AppealStatus,
    PassengerReport,
    ReportReason,
    ReportStatus,
    Suspension,
)
from app.contexts.conduct.domain.repository import (
    AppealRepository,
    PassengerReportRepository,
    SuspensionRepository,
)
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import AlreadyExists, BusinessRuleViolation, NotFound, PermissionDenied
from app.shared.domain.time import utc_now


@dataclass(frozen=True)
class PassengerCard:
    """Tarjeta superior de "Reportar pasajero": "Pedro Lema · Ruta Norte · asiento 9"."""

    student_id: UUID
    name: str
    route_name: str
    seat: int | None
    previous_reports: int
    # Fin de la suspensión vigente, si tiene.
    suspended_until: datetime | None


@dataclass(frozen=True)
class ReportDetails:
    """Reporte con los nombres que muestra el panel de Seguridad."""

    report: PassengerReport
    student_name: str
    driver_name: str
    plate: str
    # Cuántos reportes tiene el estudiante en total (1 = "primer reporte").
    student_reports: int


@dataclass(frozen=True)
class AccountStatus:
    """Pantalla "Tu cuenta" del estudiante."""

    suspension: Suspension | None
    report: PassengerReport | None
    plate: str | None
    appeal: Appeal | None


class ConductService:
    def __init__(
        self,
        reports: PassengerReportRepository,
        suspensions: SuspensionRepository,
        appeals: AppealRepository,
        trips: TripPassengers,
        people: PeopleDirectory,
        uow: UnitOfWork,
    ) -> None:
        self._reports = reports
        self._suspensions = suspensions
        self._appeals = appeals
        self._trips = trips
        self._people = people
        self._uow = uow

    # ---------- Conductor ----------
    def passenger_card(self, driver_user_id: UUID, trip_id: UUID, student_id: UUID) -> PassengerCard:
        """Datos del pasajero antes de decidir si sube."""
        context = self._driver_trip(driver_user_id, trip_id)
        self._ensure_passenger(trip_id, student_id)
        suspension = self._suspensions.active_of(student_id, utc_now())
        return PassengerCard(
            student_id=student_id,
            name=self._people.name_of(student_id) or "Estudiante",
            route_name=context.route_name,
            seat=self._trips.seat_of(trip_id, student_id),
            previous_reports=self._reports.count_of_student(student_id),
            suspended_until=suspension.ends_at if suspension else None,
        )

    def report(
        self,
        driver_user_id: UUID,
        trip_id: UUID,
        student_id: UUID,
        reason: ReportReason,
        note: str | None,
        ai_suggestion: ReportReason | None,
        ai_confidence: AiConfidence | None,
        boarding_denied: bool,
    ) -> PassengerReport:
        """El conductor reporta a un pasajero de su viaje (uno por pasajero y viaje)."""
        context = self._driver_trip(driver_user_id, trip_id)
        self._ensure_passenger(trip_id, student_id)
        if self._reports.find(trip_id, student_id) is not None:
            raise AlreadyExists("Ya reportaste a este pasajero en este viaje")
        report = PassengerReport.file(
            student_id=student_id,
            reporter_id=driver_user_id,
            trip_id=trip_id,
            route_id=context.route_id,
            vehicle_id=context.vehicle_id,
            reason=reason,
            note=note,
            ai_suggestion=ai_suggestion,
            ai_confidence=ai_confidence,
            boarding_denied=boarding_denied,
        )
        self._reports.save(report)
        self._uow.track(report)
        self._uow.commit()
        return report

    # ---------- Seguridad (administrador) ----------
    def overview(self) -> tuple[int, int]:
        """(reportes por revisar, estudiantes con suspensión activa)."""
        return self._reports.count_pending(), self._suspensions.count_active(utc_now())

    def reports(self, status: ReportStatus | None) -> list[ReportDetails]:
        return [self.details(r) for r in self._reports.list(status)]

    def details(self, report: PassengerReport) -> ReportDetails:
        return ReportDetails(
            report=report,
            student_name=self._people.name_of(report.student_id) or "Estudiante",
            driver_name=self._people.name_of(report.reporter_id) or "Conductor",
            plate=self._people.plate_of(report.vehicle_id) or "",
            student_reports=self._reports.count_of_student(report.student_id),
        )

    def warn(self, admin_id: UUID, report_id: UUID, note: str | None) -> PassengerReport:
        report = self._report(report_id)
        report.warn(admin_id, note, utc_now())
        return self._close(report)

    def suspend(self, admin_id: UUID, report_id: UUID, days: int, note: str | None) -> PassengerReport:
        report = self._report(report_id)
        now = utc_now()
        if self._suspensions.active_of(report.student_id, now) is not None:
            raise BusinessRuleViolation("El estudiante ya tiene una suspensión activa")
        suspension = report.suspend(admin_id, days, note, now)
        self._suspensions.save(suspension)
        self._uow.track(suspension)
        return self._close(report)

    def dismiss(self, admin_id: UUID, report_id: UUID, note: str | None) -> PassengerReport:
        report = self._report(report_id)
        report.dismiss(admin_id, note, utc_now())
        return self._close(report)

    def appeals(self, status: AppealStatus | None) -> list[Appeal]:
        return self._appeals.list(status)

    def resolve_appeal(self, admin_id: UUID, appeal_id: UUID, accepted: bool, response: str | None) -> Appeal:
        """Acepta (levanta la suspensión) o rechaza una apelación."""
        appeal = self._appeals.get(appeal_id)
        if appeal is None:
            raise NotFound("Apelación no encontrada")
        suspension = self._suspensions.get(appeal.suspension_id)
        if suspension is None:
            raise NotFound("Suspensión no encontrada")
        appeal.resolve(suspension, accepted, admin_id, response, utc_now())
        self._appeals.save(appeal)
        self._suspensions.save(suspension)
        self._uow.track(appeal)
        self._uow.commit()
        return appeal

    # ---------- Estudiante ----------
    def my_status(self, student_id: UUID) -> AccountStatus:
        """Suspensión vigente con el reporte que la originó y la apelación, si la hay."""
        suspension = self._suspensions.active_of(student_id, utc_now())
        if suspension is None:
            return AccountStatus(suspension=None, report=None, plate=None, appeal=None)
        report = self._reports.get(suspension.report_id)
        return AccountStatus(
            suspension=suspension,
            report=report,
            plate=self._people.plate_of(report.vehicle_id) if report else None,
            appeal=self._appeals.of_suspension(suspension.id),
        )

    def appeal(self, student_id: UUID, text: str) -> Appeal:
        """Apela la suspensión vigente (una sola vez)."""
        now = utc_now()
        suspension = self._suspensions.active_of(student_id, now)
        if suspension is None:
            raise BusinessRuleViolation("No tienes una suspensión activa")
        if self._appeals.of_suspension(suspension.id) is not None:
            raise AlreadyExists("Ya apelaste esta suspensión")
        appeal = Appeal.submit(suspension, text, now)
        self._appeals.save(appeal)
        self._uow.track(appeal)
        self._uow.commit()
        return appeal

    # ---------- Ayudas ----------
    def _driver_trip(self, driver_user_id: UUID, trip_id: UUID):
        context = self._trips.trip_context(trip_id)
        if context is None:
            raise NotFound("Viaje no encontrado")
        if context.driver_user_id != driver_user_id:
            raise PermissionDenied("Solo el conductor asignado puede reportar pasajeros de este viaje")
        return context

    def _ensure_passenger(self, trip_id: UUID, student_id: UUID) -> None:
        if not self._trips.has_reservation(trip_id, student_id):
            raise NotFound("Ese estudiante no tiene reserva en este viaje")

    def _report(self, report_id: UUID) -> PassengerReport:
        report = self._reports.get(report_id)
        if report is None:
            raise NotFound("Reporte no encontrado")
        return report

    def _close(self, report: PassengerReport) -> PassengerReport:
        self._reports.save(report)
        self._uow.track(report)
        self._uow.commit()
        return report
