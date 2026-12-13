import logging
from collections import defaultdict
from collections.abc import Callable, Iterable

from app.shared.domain.domain_event import DomainEvent

logger = logging.getLogger(__name__)

Handler = Callable[[DomainEvent], None]


class InMemoryEventBus:
    """Bus de eventos en proceso.

    Los manejadores se ejecutan después de confirmar la transacción que generó el
    evento; un fallo en un manejador se registra pero no revierte el caso de uso.
    Si más adelante se separan contextos en servicios, este bus se reemplaza por
    un broker (RabbitMQ/MQTT) sin tocar el dominio.
    """

    def __init__(self) -> None:
        self._handlers: dict[type[DomainEvent], list[Handler]] = defaultdict(list)

    def subscribe(self, event_type: type[DomainEvent], handler: Handler) -> None:
        self._handlers[event_type].append(handler)

    def publish(self, events: Iterable[DomainEvent]) -> None:
        for event in events:
            for handler in self._handlers.get(type(event), []):
                try:
                    handler(event)
                except Exception:
                    logger.exception("Fallo el manejador %s para %s", handler, type(event).__name__)
