from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.shared.domain.entity import AggregateRoot
from app.shared.domain.errors import ConcurrentWriteConflict
from app.shared.infrastructure.event_bus import InMemoryEventBus


class SqlAlchemyUnitOfWork:
    def __init__(self, session: Session, event_bus: InMemoryEventBus) -> None:
        self.session = session
        self._event_bus = event_bus
        self._tracked: list[AggregateRoot] = []

    def track(self, aggregate: AggregateRoot) -> None:
        if aggregate not in self._tracked:
            self._tracked.append(aggregate)

    def commit(self) -> None:
        try:
            self.session.commit()
        except IntegrityError as exc:
            self.rollback()
            raise ConcurrentWriteConflict("Otra operación simultánea cambió estos datos; intenta de nuevo") from exc
        events = [event for aggregate in self._tracked for event in aggregate.pull_events()]
        self._tracked.clear()
        self._event_bus.publish(events)

    def rollback(self) -> None:
        self.session.rollback()
        self._tracked.clear()
