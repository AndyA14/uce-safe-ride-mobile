from typing import Protocol

from app.shared.domain.entity import AggregateRoot


class UnitOfWork(Protocol):
    """Confirma una transacción y publica los eventos de los agregados modificados."""

    def track(self, aggregate: AggregateRoot) -> None: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
