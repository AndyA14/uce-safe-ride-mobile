"""Repositorios SQLAlchemy del contexto de conducta."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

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
from app.contexts.conduct.infrastructure.orm import AppealRecord, PassengerReportRecord, SuspensionRecord
from app.shared.domain.time import as_utc


def _utc(value: datetime | None) -> datetime | None:
    """Fecha opcional normalizada a UTC."""
    return as_utc(value) if value else None


def _report(r: PassengerReportRecord) -> PassengerReport:
    return PassengerReport(
        id=r.id,
        student_id=r.student_id,
        reporter_id=r.reporter_id,
        trip_id=r.trip_id,
        route_id=r.route_id,
        vehicle_id=r.vehicle_id,
        reason=ReportReason(r.reason),
        note=r.note,
        ai_suggestion=ReportReason(r.ai_suggestion) if r.ai_suggestion else None,
        ai_confidence=AiConfidence(r.ai_confidence) if r.ai_confidence else None,
        boarding_denied=r.boarding_denied,
        reported_at=as_utc(r.reported_at),
        status=ReportStatus(r.status),
        reviewed_by=r.reviewed_by,
        reviewed_at=_utc(r.reviewed_at),
        resolution_note=r.resolution_note,
    )


class SqlAlchemyPassengerReportRepository(PassengerReportRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, report: PassengerReport) -> None:
        r = self._session.get(PassengerReportRecord, report.id)
        if r is None:
            r = PassengerReportRecord(
                id=report.id,
                student_id=report.student_id,
                reporter_id=report.reporter_id,
                trip_id=report.trip_id,
                route_id=report.route_id,
                vehicle_id=report.vehicle_id,
                reason=report.reason.value,
                note=report.note,
                ai_suggestion=report.ai_suggestion.value if report.ai_suggestion else None,
                ai_confidence=report.ai_confidence.value if report.ai_confidence else None,
                boarding_denied=report.boarding_denied,
                reported_at=report.reported_at,
            )
            self._session.add(r)
        r.status = report.status.value
        r.reviewed_by = report.reviewed_by
        r.reviewed_at = report.reviewed_at
        r.resolution_note = report.resolution_note

    def get(self, report_id: UUID) -> PassengerReport | None:
        r = self._session.get(PassengerReportRecord, report_id)
        return _report(r) if r else None

    def find(self, trip_id: UUID, student_id: UUID) -> PassengerReport | None:
        r = self._session.scalar(
            select(PassengerReportRecord).where(
                PassengerReportRecord.trip_id == trip_id, PassengerReportRecord.student_id == student_id
            )
        )
        return _report(r) if r else None

    def list(self, status: ReportStatus | None) -> list[PassengerReport]:
        query = select(PassengerReportRecord).order_by(PassengerReportRecord.reported_at.desc())
        if status is not None:
            query = query.where(PassengerReportRecord.status == status.value)
        return [_report(r) for r in self._session.scalars(query)]

    def count_of_student(self, student_id: UUID) -> int:
        query = select(func.count(PassengerReportRecord.id)).where(PassengerReportRecord.student_id == student_id)
        return self._session.scalar(query) or 0

    def count_pending(self) -> int:
        query = select(func.count(PassengerReportRecord.id)).where(
            PassengerReportRecord.status == ReportStatus.PENDING.value
        )
        return self._session.scalar(query) or 0


def _suspension(r: SuspensionRecord) -> Suspension:
    return Suspension(
        id=r.id,
        student_id=r.student_id,
        report_id=r.report_id,
        reason=ReportReason(r.reason),
        days=r.days,
        decided_by=r.decided_by,
        starts_at=as_utc(r.starts_at),
        lifted_at=_utc(r.lifted_at),
    )


def _active(now: datetime):
    """Condición SQL de suspensión vigente."""
    return (
        SuspensionRecord.lifted_at.is_(None),
        SuspensionRecord.starts_at <= now,
        SuspensionRecord.ends_at > now,
    )


class SqlAlchemySuspensionRepository(SuspensionRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, suspension: Suspension) -> None:
        r = self._session.get(SuspensionRecord, suspension.id)
        if r is None:
            r = SuspensionRecord(
                id=suspension.id,
                student_id=suspension.student_id,
                report_id=suspension.report_id,
                reason=suspension.reason.value,
                days=suspension.days,
                decided_by=suspension.decided_by,
                starts_at=suspension.starts_at,
                ends_at=suspension.ends_at,
            )
            self._session.add(r)
        r.lifted_at = suspension.lifted_at

    def get(self, suspension_id: UUID) -> Suspension | None:
        r = self._session.get(SuspensionRecord, suspension_id)
        return _suspension(r) if r else None

    def active_of(self, student_id: UUID, now: datetime) -> Suspension | None:
        r = self._session.scalar(
            select(SuspensionRecord)
            .where(SuspensionRecord.student_id == student_id, *_active(now))
            .order_by(SuspensionRecord.ends_at.desc())
        )
        return _suspension(r) if r else None

    def count_active(self, now: datetime) -> int:
        query = select(func.count(func.distinct(SuspensionRecord.student_id))).where(*_active(now))
        return self._session.scalar(query) or 0


def _appeal(r: AppealRecord) -> Appeal:
    return Appeal(
        id=r.id,
        suspension_id=r.suspension_id,
        student_id=r.student_id,
        text=r.text,
        submitted_at=as_utc(r.submitted_at),
        status=AppealStatus(r.status),
        resolved_by=r.resolved_by,
        resolved_at=_utc(r.resolved_at),
        response=r.response,
    )


class SqlAlchemyAppealRepository(AppealRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, appeal: Appeal) -> None:
        r = self._session.get(AppealRecord, appeal.id)
        if r is None:
            r = AppealRecord(
                id=appeal.id,
                suspension_id=appeal.suspension_id,
                student_id=appeal.student_id,
                text=appeal.text,
                submitted_at=appeal.submitted_at,
            )
            self._session.add(r)
        r.status = appeal.status.value
        r.resolved_by = appeal.resolved_by
        r.resolved_at = appeal.resolved_at
        r.response = appeal.response

    def get(self, appeal_id: UUID) -> Appeal | None:
        r = self._session.get(AppealRecord, appeal_id)
        return _appeal(r) if r else None

    def of_suspension(self, suspension_id: UUID) -> Appeal | None:
        r = self._session.scalar(select(AppealRecord).where(AppealRecord.suspension_id == suspension_id))
        return _appeal(r) if r else None

    def list(self, status: AppealStatus | None) -> list[Appeal]:
        query = select(AppealRecord).order_by(AppealRecord.submitted_at)
        if status is not None:
            query = query.where(AppealRecord.status == status.value)
        return [_appeal(r) for r in self._session.scalars(query)]
